"""Componentes de entrada da interface."""

from __future__ import annotations

import streamlit as st


def receber_entradas() -> tuple[str, bytes] | None:
    """Exibe foto e texto; devolve os dados somente após o clique em buscar."""
    foto = st.file_uploader(
        "Foto de referência", type=["jpg", "jpeg", "png", "webp"]
    )
    texto = st.text_area(
        "Descrição do produto",
        placeholder="Ex.: Quero uma mochila parecida para notebook, resistente e até 30 euros.",
    )
    if foto:
        st.image(foto, caption="Foto enviada", width=240)

    clicou = st.button("Buscar produtos", disabled=not foto or not texto.strip())
    if clicou and foto:
        return texto.strip(), foto.getvalue()
    return None
