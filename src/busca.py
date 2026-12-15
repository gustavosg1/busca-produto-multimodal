"""Pesquisa local dos produtos usando os termos em espanhol gerados pelo modelo."""

from __future__ import annotations

import json
import re
import sqlite3
import unicodedata
from contextlib import closing
from pathlib import Path

from .modelo import ConsultaBusca


BANCO_PADRAO = Path(__file__).resolve().parents[1] / "dados" / "catalogo" / "catalogo.sqlite"
PALAVRAS_COMUNS = {
    "a", "al", "con", "de", "del", "el", "en", "la", "las", "lo", "los",
    "o", "para", "por", "un", "una", "y",
}


def _tokens(texto: str) -> set[str]:
    simples = unicodedata.normalize("NFKD", texto.casefold())
    simples = "".join(c for c in simples if not unicodedata.combining(c))
    palavras = re.findall(r"[a-z0-9]+", simples)
    resultado = set()
    for palavra in palavras:
        if palavra in PALAVRAS_COMUNS or len(palavra) < 3:
            continue
        if palavra.endswith("es") and len(palavra) > 5:
            palavra = palavra[:-2]
        elif palavra.endswith("s") and len(palavra) > 4:
            palavra = palavra[:-1]
        resultado.add(palavra)
    return resultado


def _pontuar(produto: sqlite3.Row, tipo: set[str], termos: set[str]) -> tuple[int, bool]:
    titulo = _tokens(produto["nome"] or "")
    categorias = _tokens(produto["categorias_json"] or "")
    descricao = _tokens(produto["descricao"] or "")
    extra = _tokens(produto["extra"] or "")
    marca = _tokens(produto["marca"] or "")
    todos = titulo | categorias | descricao | extra | marca
    acerto_tipo = bool(tipo & todos)
    pontos = 0
    for termo in tipo:
        pontos += 10 if termo in titulo else 0
        pontos += 7 if termo in categorias else 0
        pontos += 5 if termo in descricao else 0
        pontos += 3 if termo in extra else 0
    for termo in termos - tipo:
        pontos += 5 if termo in titulo else 0
        pontos += 3 if termo in categorias else 0
        pontos += 2 if termo in descricao else 0
        pontos += 1 if termo in extra or termo in marca else 0
    return pontos, acerto_tipo


def buscar_produtos(
    consulta: ConsultaBusca, limite: int = 8, banco: Path = BANCO_PADRAO
) -> list[dict]:
    """Aplica preço no SQLite e ordena candidatos por termos de busca."""
    if not 1 <= limite <= 50:
        raise ValueError("O limite deve estar entre 1 e 50.")
    if not banco.is_file():
        raise FileNotFoundError(f"Catálogo SQLite não encontrado: {banco}")
    tipo = _tokens(consulta.tipo_produto_es)
    termos = set(tipo)
    for termo in consulta.termos_busca_es:
        termos.update(_tokens(termo))
    if not termos:
        raise ValueError("A consulta não contém termos úteis para buscar produtos.")

    with closing(sqlite3.connect(banco)) as conexao:
        conexao.row_factory = sqlite3.Row
        candidatos = conexao.execute(
            """SELECT referencia, nome, descricao, extra, marca, categorias_json,
                      imagem_url, preco_inicial, estoque_total
               FROM produtos_busca
               WHERE (? IS NULL OR preco_inicial <= ?)""",
            (consulta.preco_maximo, consulta.preco_maximo),
        ).fetchall()

    classificados = []
    for produto in candidatos:
        pontos, acerto_tipo = _pontuar(produto, tipo, termos)
        if pontos > 0:
            classificados.append((acerto_tipo, pontos, produto))
    if tipo:
        classificados = [item for item in classificados if item[0]]
    classificados.sort(key=lambda item: (-item[1], item[2]["preco_inicial"], item[2]["nome"]))

    return [
        {
            "referencia": produto["referencia"],
            "nome": produto["nome"],
            "descricao": produto["descricao"],
            "marca": produto["marca"],
            "categorias": json.loads(produto["categorias_json"]),
            "imagem_url": produto["imagem_url"],
            "preco_inicial": produto["preco_inicial"],
            "estoque_total": produto["estoque_total"],
            "pontuacao": pontos,
        }
        for _, pontos, produto in classificados[:limite]
    ]
