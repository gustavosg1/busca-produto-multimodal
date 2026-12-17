"""Componentes de saída da interface."""

from __future__ import annotations

import streamlit as st


def mostrar_resultados(resultado: dict) -> None:
    """Mostra a descrição combinada e até cinco produtos do catálogo."""
    consulta = resultado["consulta"]
    st.subheader("Descrição usada na busca")
    st.write(consulta["descricao_busca_pt"])
    st.markdown("**Descrição da foto**")
    st.write(consulta["detalhe_foto_pt"])
    st.caption(
        f"Tipo identificado: {consulta['tipo_produto_es']} · "
        f"Preço máximo: € {consulta['preco_maximo_eur']:.2f}"
    )

    produtos = resultado["produtos"]
    st.subheader(f"Opções de produtos ({len(produtos)})")
    if not produtos:
        st.info("Nenhum produto encontrado dentro do preço máximo para esse tipo de produto.")
    for posicao, produto in enumerate(produtos, start=1):
        mostrar_produto(produto, posicao)


def mostrar_produto(produto: dict, posicao: int) -> None:
    """Exibe uma das opções com foto, descrição e preço do catálogo."""
    imagem_coluna, detalhes_coluna = st.columns([1, 4])
    with imagem_coluna:
        if produto["imagem_url"]:
            st.image(produto["imagem_url"], width=180)
        else:
            st.caption("Foto indisponível")
    with detalhes_coluna:
        st.subheader(f"{posicao}. {produto['nome']}")
        st.caption(f"Referência: {produto['referencia']}")
        st.write(produto["descricao"] or "")
        st.caption(
            f"Preço a partir de € {produto['preco_inicial']:.2f} · "
            f"Similaridade: {produto['similaridade']:.3f}"
        )
    st.divider()
