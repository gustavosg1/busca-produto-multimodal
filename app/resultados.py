"""Componentes de saída da interface."""

from __future__ import annotations

import streamlit as st


def mostrar_resultados(resultado: dict) -> None:
    """Mostra a consulta traduzida e os produtos reais do catálogo."""
    consulta = resultado["consulta"]
    st.subheader("Consulta em espanhol")
    st.write(consulta["texto_usuario_es"])
    st.caption(
        f"Produto: {consulta['tipo_produto_es']} · "
        f"Termos: {', '.join(consulta['termos_busca_es'])}"
    )
    if consulta["preco_maximo"] is not None:
        st.caption(f"Preço máximo: € {consulta['preco_maximo']:.2f}")

    produtos = resultado["produtos"]
    st.subheader(f"Resultados ({len(produtos)})")
    if not produtos:
        st.info("Nenhum produto encontrado no catálogo para essa consulta.")
    for produto in produtos:
        mostrar_produto(produto)


def mostrar_produto(produto: dict) -> None:
    """Exibe um produto com foto, descrição original e preço inicial."""
    imagem_coluna, detalhes_coluna = st.columns([1, 4])
    with imagem_coluna:
        st.image(produto["imagem_url"], width=160)
    with detalhes_coluna:
        st.markdown(f"**{produto['nome']}** · {produto['referencia']}")
        st.write(produto["descricao"] or "")
        st.caption(
            f"Desde € {produto['preco_inicial']:.2f} · "
            f"{', '.join(produto['categorias'])}"
        )
    st.divider()
