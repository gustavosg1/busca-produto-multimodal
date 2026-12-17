"""Orquestra a análise multimodal e a busca semântica no catálogo."""

from __future__ import annotations

from .busca_semantica import buscar_produtos_semanticos
from .modelo import analisar_pedido_multimodal, carregar_modelo


def executar_busca(texto: str, imagem: bytes, preco_maximo_eur: float, limite: int = 5) -> dict:
    """Combina as três entradas e retorna os produtos mais próximos."""
    modelo = carregar_modelo()
    consulta = analisar_pedido_multimodal(texto, imagem, preco_maximo_eur, modelo=modelo)
    produtos = buscar_produtos_semanticos(
        consulta.descricao_busca_pt,
        consulta.tipo_produto_es,
        preco_maximo_eur,
        limite=limite,
    )
    return {"consulta": consulta.model_dump(), "produtos": produtos}
