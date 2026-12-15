"""Orquestra a análise multimodal e a pesquisa no catálogo."""

from __future__ import annotations

from pathlib import Path

from .busca import buscar_produtos
from .modelo import analisar_pedido


def executar_busca(texto: str, imagem: bytes | str | Path, limite: int = 8) -> dict:
    """Executa Qwen primeiro e consulta o SQLite com termos em espanhol."""
    consulta = analisar_pedido(texto, imagem)
    produtos = buscar_produtos(consulta, limite=limite)
    return {"consulta": consulta.model_dump(), "produtos": produtos}
