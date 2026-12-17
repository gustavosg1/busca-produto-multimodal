"""Ponto de entrada da interface Streamlit."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st  # noqa: E402
from groq import RateLimitError  # noqa: E402

from app.formulario import receber_entradas  # noqa: E402
from app.resultados import mostrar_resultados  # noqa: E402
from src.fluxo import executar_busca  # noqa: E402


def main() -> None:
    st.set_page_config(page_title="Busca multimodal de produtos", layout="wide")
    st.title("Busca multimodal de produtos")
    st.write("Envie uma foto, descreva o produto e informe o preço máximo.")

    entradas = receber_entradas()
    if entradas is None:
        return

    texto, foto, preco_maximo = entradas
    try:
        with st.spinner("Analisando a foto e buscando cinco produtos..."):
            resultado = executar_busca(texto, foto, preco_maximo)
    except RateLimitError:
        st.error("Limite de uso da Groq atingido. Tente novamente quando a cota for renovada.")
    except (ValueError, FileNotFoundError, RuntimeError) as erro:
        st.error(str(erro))
    except Exception:
        st.error("Não foi possível concluir a busca. Confira a conexão e tente novamente.")
    else:
        mostrar_resultados(resultado)


if __name__ == "__main__":
    main()
