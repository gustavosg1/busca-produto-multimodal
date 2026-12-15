"""Cria a base SQLite de produtos principais a partir de um snapshot compacto."""

from __future__ import annotations

import argparse
import json
import os
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]
ENTRADA_PADRAO = RAIZ / "dados" / "catalogo" / "produtos_principais.json"
SAIDA_PADRAO = RAIZ / "dados" / "catalogo" / "catalogo.sqlite"


def criar_banco(entrada: Path, saida: Path) -> tuple[int, int]:
    """Lê o snapshot e devolve produtos totais e produtos buscáveis com preço."""
    produtos = json.loads(entrada.read_text(encoding="utf-8"))
    if not isinstance(produtos, list):
        raise ValueError("O catálogo deve conter uma lista de produtos.")

    saida.parent.mkdir(parents=True, exist_ok=True)
    descritor, temporario = tempfile.mkstemp(suffix=".sqlite", dir=saida.parent)
    os.close(descritor)
    try:
        with closing(sqlite3.connect(temporario)) as conexao, conexao:
            conexao.execute(
                """
                CREATE TABLE produtos (
                    referencia TEXT PRIMARY KEY,
                    nome TEXT NOT NULL,
                    descricao TEXT,
                    extra TEXT,
                    marca TEXT,
                    composicao TEXT,
                    categorias_json TEXT NOT NULL,
                    imagem_url TEXT,
                    preco_inicial REAL,
                    estoque_total INTEGER,
                    ativo INTEGER NOT NULL,
                    data_modificacao TEXT
                )
                """
            )
            conexao.executemany(
                """
                INSERT INTO produtos VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        produto["referencia"],
                        produto["nome"],
                        produto.get("descricao"),
                        produto.get("extra"),
                        produto.get("marca"),
                        produto.get("composicao"),
                        json.dumps(produto.get("categorias", []), ensure_ascii=False),
                        produto.get("imagem_url"),
                        produto.get("preco_inicial"),
                        produto.get("estoque_total"),
                        int(bool(produto.get("ativo", True))),
                        produto.get("data_modificacao"),
                    )
                    for produto in produtos
                ],
            )
            conexao.execute("CREATE INDEX idx_produtos_ativo ON produtos(ativo)")
            conexao.execute("CREATE INDEX idx_produtos_preco ON produtos(preco_inicial)")
            conexao.execute(
                """
                CREATE VIEW produtos_busca AS
                SELECT * FROM produtos
                WHERE ativo = 1 AND preco_inicial IS NOT NULL AND preco_inicial > 0
                """
            )
            quantidade = conexao.execute("SELECT COUNT(*) FROM produtos").fetchone()[0]
            buscaveis = conexao.execute("SELECT COUNT(*) FROM produtos_busca").fetchone()[0]
        os.replace(temporario, saida)
    finally:
        Path(temporario).unlink(missing_ok=True)
    return quantidade, buscaveis


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrada", type=Path, default=ENTRADA_PADRAO)
    parser.add_argument("--saida", type=Path, default=SAIDA_PADRAO)
    args = parser.parse_args()
    total, buscaveis = criar_banco(args.entrada, args.saida)
    print(
        f"SQLite criado em {args.saida}: {total} produtos principais, "
        f"{buscaveis} ativos com preço para busca."
    )
