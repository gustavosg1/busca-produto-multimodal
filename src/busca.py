"""Acesso ao catálogo SQLite de produtos."""

from __future__ import annotations

import sqlite3
from pathlib import Path


BANCO_PADRAO = Path(__file__).resolve().parents[1] / "dados" / "catalogo" / "catalogo.sqlite"


def abrir_catalogo(banco: Path = BANCO_PADRAO) -> sqlite3.Connection:
    """Abre o catálogo SQLite para consultar e reutilizar no notebook."""
    if not banco.is_file():
        raise FileNotFoundError(f"Catálogo SQLite não encontrado: {banco}")
    conexao = sqlite3.connect(banco)
    conexao.row_factory = sqlite3.Row
    return conexao
