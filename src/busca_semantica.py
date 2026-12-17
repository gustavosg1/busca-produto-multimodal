"""Indexa o catálogo local e recupera produtos com MiniLM e Chroma."""

from __future__ import annotations

import hashlib
import json
import sqlite3
from contextlib import closing
from functools import lru_cache
from pathlib import Path

import chromadb
import numpy as np
from fastembed import TextEmbedding

from .busca import abrir_catalogo


RAIZ = Path(__file__).resolve().parents[1]
BANCO_EMBEDDINGS = RAIZ / "dados" / "catalogo" / "embeddings.sqlite"
CAMINHO_CHROMA = RAIZ / "dados" / "indice" / "produtos_chroma"
MODELO_EMBEDDINGS = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
DIMENSOES_EMBEDDINGS = 384
TAMANHO_LOTE = 64


def texto_produto(produto: sqlite3.Row) -> str:
    """Reúne os dados do catálogo para vetorizar um produto."""
    categorias = ", ".join(json.loads(produto["categorias_json"]))
    campos = [
        f"categorias: {categorias}",
        f"marca: {produto['marca']}" if produto["marca"] else "",
        f"descrição: {produto['descricao']}" if produto["descricao"] else "",
        f"detalhes: {produto['extra']}" if produto["extra"] else "",
        f"composição: {produto['composicao']}" if produto["composicao"] else "",
    ]
    return f"title: {produto['nome']} | text: " + "; ".join(campo for campo in campos if campo)


@lru_cache(maxsize=4)
def preparar_indice(
    banco_embeddings: Path = BANCO_EMBEDDINGS,
    caminho_chroma: Path = CAMINHO_CHROMA,
) -> tuple[TextEmbedding, chromadb.Collection]:
    """Reaproveita vetores salvos e cria o Chroma se ainda não existir."""
    with closing(abrir_catalogo()) as catalogo:
        produtos = catalogo.execute("""
            SELECT referencia, nome, descricao, extra, marca, composicao,
                   categorias_json, preco_inicial
            FROM produtos_busca ORDER BY referencia
        """).fetchall()
    registros = [(produto["referencia"], texto_produto(produto)) for produto in produtos]
    produtos_por_referencia = {produto["referencia"]: produto for produto in produtos}
    modelo = TextEmbedding(model_name=MODELO_EMBEDDINGS, cache_dir=str(RAIZ / ".modelos"))

    banco_embeddings.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(banco_embeddings)) as indice:
        indice.execute("""
            CREATE TABLE IF NOT EXISTS embeddings_produtos (
                referencia TEXT NOT NULL,
                modelo TEXT NOT NULL,
                dimensoes INTEGER NOT NULL,
                texto_hash TEXT NOT NULL,
                vetor BLOB NOT NULL,
                PRIMARY KEY (referencia, modelo, dimensoes)
            )
        """)
        indice.commit()
        hashes_salvos = dict(indice.execute(
            "SELECT referencia, texto_hash FROM embeddings_produtos WHERE modelo = ? AND dimensoes = ?",
            (MODELO_EMBEDDINGS, DIMENSOES_EMBEDDINGS),
        ))
        pendentes = [
            (referencia, texto, hashlib.sha256(texto.encode("utf-8")).hexdigest())
            for referencia, texto in registros
            if hashes_salvos.get(referencia) != hashlib.sha256(texto.encode("utf-8")).hexdigest()
        ]
        for inicio in range(0, len(pendentes), TAMANHO_LOTE):
            lote = pendentes[inicio:inicio + TAMANHO_LOTE]
            embeddings = list(modelo.embed([texto for _, texto, _ in lote], batch_size=32))
            if len(embeddings) != len(lote):
                raise RuntimeError("O MiniLM não devolveu um vetor por produto.")
            linhas = []
            for (referencia, _, texto_hash), embedding in zip(lote, embeddings):
                vetor = np.asarray(embedding, dtype="<f4")
                if vetor.size != DIMENSOES_EMBEDDINGS:
                    raise RuntimeError(f"Vetor com dimensão inesperada: {referencia}")
                linhas.append((referencia, MODELO_EMBEDDINGS, DIMENSOES_EMBEDDINGS,
                               texto_hash, vetor.tobytes()))
            indice.executemany("""
                INSERT INTO embeddings_produtos (referencia, modelo, dimensoes, texto_hash, vetor)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(referencia, modelo, dimensoes)
                DO UPDATE SET texto_hash = excluded.texto_hash, vetor = excluded.vetor
            """, linhas)
            indice.commit()
        vetores_salvos = {
            referencia: (texto_hash, vetor)
            for referencia, texto_hash, vetor in indice.execute(
                "SELECT referencia, texto_hash, vetor FROM embeddings_produtos WHERE modelo = ? AND dimensoes = ?",
                (MODELO_EMBEDDINGS, DIMENSOES_EMBEDDINGS),
            )
        }

    for referencia, texto in registros:
        if referencia not in vetores_salvos:
            raise RuntimeError(f"Falta o embedding do produto {referencia}.")
        if vetores_salvos[referencia][0] != hashlib.sha256(texto.encode("utf-8")).hexdigest():
            raise RuntimeError(f"O embedding do produto {referencia} está desatualizado.")

    caminho_chroma.mkdir(parents=True, exist_ok=True)
    cliente = chromadb.PersistentClient(path=str(caminho_chroma))
    colecao = cliente.get_or_create_collection(
        name="produtos_minilm_384",
        embedding_function=None,
        configuration={"hnsw": {"space": "cosine", "sync_threshold": 10000}},
        metadata={"modelo": MODELO_EMBEDDINGS, "dimensoes": DIMENSOES_EMBEDDINGS},
    )
    metadados = colecao.metadata or {}
    if metadados.get("modelo") != MODELO_EMBEDDINGS or metadados.get("dimensoes") != DIMENSOES_EMBEDDINGS:
        raise RuntimeError("O índice Chroma usa outro modelo de embeddings.")
    itens_chroma = colecao.get(include=["metadatas"])
    metadados_chroma = dict(zip(itens_chroma["ids"], itens_chroma["metadatas"] or []))
    obsoletos = list(set(metadados_chroma) - set(produtos_por_referencia))
    if obsoletos:
        colecao.delete(ids=obsoletos)
    pendentes_chroma = [
        referencia for referencia, _ in registros
        if referencia not in metadados_chroma
        or metadados_chroma[referencia].get("texto_hash") != vetores_salvos[referencia][0]
        or metadados_chroma[referencia].get("preco_inicial")
           != float(produtos_por_referencia[referencia]["preco_inicial"])
    ]
    textos = dict(registros)
    for inicio in range(0, len(pendentes_chroma), TAMANHO_LOTE):
        lote = pendentes_chroma[inicio:inicio + TAMANHO_LOTE]
        colecao.upsert(
            ids=lote,
            embeddings=[np.frombuffer(vetores_salvos[ref][1], dtype="<f4").tolist() for ref in lote],
            documents=[textos[ref] for ref in lote],
            metadatas=[{
                "nome": produtos_por_referencia[ref]["nome"],
                "preco_inicial": float(produtos_por_referencia[ref]["preco_inicial"]),
                "texto_hash": vetores_salvos[ref][0],
            } for ref in lote],
        )
    if colecao.count() != len(registros):
        raise RuntimeError("O índice Chroma não contém todos os produtos buscáveis.")
    return modelo, colecao


def buscar_produtos_semanticos(
    descricao_busca_pt: str,
    tipo_produto_es: str,
    preco_maximo_eur: float,
    limite: int = 5,
) -> list[dict]:
    """Filtra preço e tipo; ordena até cinco produtos por similaridade."""
    if not descricao_busca_pt.strip() or not tipo_produto_es.strip():
        raise ValueError("A descrição e o tipo de produto são necessários para buscar.")
    if preco_maximo_eur <= 0 or not 1 <= limite <= 50:
        raise ValueError("Preço ou quantidade de resultados inválidos.")
    modelo, colecao = preparar_indice()
    embeddings = list(modelo.embed([descricao_busca_pt]))
    if len(embeddings) != 1:
        raise RuntimeError("O MiniLM não devolveu um vetor para a descrição.")
    vetor = np.asarray(embeddings[0], dtype=np.float32)
    if vetor.size != DIMENSOES_EMBEDDINGS:
        raise RuntimeError("O vetor da busca tem dimensões incompatíveis com o catálogo.")
    resultados = colecao.query(
        query_embeddings=[vetor.tolist()],
        n_results=limite,
        where={"preco_inicial": {"$lte": float(preco_maximo_eur)}},
        where_document={"$contains": tipo_produto_es.strip().lower()},
        include=["distances"],
    )
    produtos = []
    with closing(abrir_catalogo()) as catalogo:
        for referencia, distancia in zip(resultados["ids"][0], resultados["distances"][0]):
            produto = catalogo.execute("""
                SELECT referencia, nome, descricao, imagem_url, preco_inicial, categorias_json
                FROM produtos_busca WHERE referencia = ?
            """, (referencia,)).fetchone()
            if produto is None or produto["preco_inicial"] > preco_maximo_eur:
                raise RuntimeError(f"Produto inconsistente no índice: {referencia}")
            produtos.append({
                "referencia": referencia,
                "nome": produto["nome"],
                "descricao": produto["descricao"],
                "imagem_url": produto["imagem_url"],
                "preco_inicial": produto["preco_inicial"],
                "categorias": json.loads(produto["categorias_json"]),
                "similaridade": round(1 - float(distancia), 3),
            })
    return produtos
