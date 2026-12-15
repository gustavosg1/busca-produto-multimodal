"""Interface inicial para busca multimodal no catálogo local."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.fluxo import executar_busca  # noqa: E402


st.set_page_config(page_title="Busca multimodal de produtos", layout="wide")
st.title("Busca multimodal de produtos")
st.write("Envie uma foto e descreva o produto que procura.")

foto = st.file_uploader("Foto de referência", type=["jpg", "jpeg", "png", "webp"])
texto = st.text_area(
    "Descrição do produto",
    placeholder="Ex.: Quero uma mochila parecida para notebook, resistente e até 30 euros.",
)
if foto:
    st.image(foto, caption="Foto enviada", width=240)

if st.button("Buscar produtos", disabled=not foto or not texto.strip()):
    try:
        with st.spinner("Analisando a foto e buscando produtos..."):
            resultado = executar_busca(texto, foto.getvalue())
    except (ValueError, FileNotFoundError, RuntimeError) as erro:
        st.error(str(erro))
    except Exception:
        st.error("Não foi possível concluir a busca. Confira a conexão e tente novamente.")
    else:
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
