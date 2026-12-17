"""Componentes de entrada da interface."""

from __future__ import annotations

import streamlit as st

from src.modelo import TAMANHO_MAX_IMAGEM


def receber_entradas() -> tuple[str, bytes, float] | None:
    """Recebe foto, descrição e preço máximo para a busca."""
    foto = st.file_uploader(
        "Foto de referência",
        type=["jpg", "jpeg", "png", "webp"],
        max_upload_size=TAMANHO_MAX_IMAGEM // (1024 * 1024),
    )
    texto = st.text_area(
        "Descrição do produto",
        placeholder="Ex.: Quero uma mochila compacta para transportar um notebook.",
    )
    preco_maximo = st.number_input(
        "Preço máximo (€)", min_value=0.01, value=25.0, step=1.0, format="%.2f"
    )
    if foto:
        st.image(foto, caption="Foto enviada", width=240)

    clicou = st.button("Buscar 5 produtos", disabled=not foto or not texto.strip())
    if clicou and foto:
        return texto.strip(), foto.getvalue(), float(preco_maximo)
    return None
