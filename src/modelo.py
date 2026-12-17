"""Converte foto e pedido em uma consulta de busca validada."""

from __future__ import annotations

import base64
import math
import os
from io import BytesIO
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, ConfigDict, Field

from .prompts import ler_prompt


RAIZ = Path(__file__).resolve().parents[1]
MODELO_PADRAO = "qwen/qwen3.8-27b"
TAMANHO_MAX_IMAGEM = 8 * 1024 * 1024

PROMPT_FOTO_PT = ler_prompt("descrever_foto")
PROMPT_BUSCA_PT = ler_prompt("descricao_busca_pt")


class ConsultaVetorial(BaseModel):
    __doc__ = PROMPT_BUSCA_PT["esquema"]
    model_config = ConfigDict(extra="forbid")

    descricao_busca_pt: str = Field(description=PROMPT_BUSCA_PT["descricao_busca_pt"])
    tipo_produto_es: str = Field(description=PROMPT_BUSCA_PT["tipo_produto_es"])


class DescricaoBusca(BaseModel):
    """Descrição visual, consulta e orçamento usados pela aplicação."""

    model_config = ConfigDict(extra="forbid")

    detalhe_foto_pt: str
    descricao_busca_pt: str
    tipo_produto_es: str
    preco_maximo_eur: float


def _url_imagem(imagem: bytes | str | Path) -> str:
    """Aceita URL HTTPS ou imagem JPEG, PNG ou WebP local/em bytes."""
    if isinstance(imagem, str) and imagem.startswith("https://"):
        return imagem
    if isinstance(imagem, (str, Path)):
        imagem = Path(imagem).read_bytes()
    if not isinstance(imagem, bytes) or not imagem:
        raise ValueError("Informe uma imagem local, uma URL HTTPS ou bytes de imagem.")
    if len(imagem) > TAMANHO_MAX_IMAGEM:
        raise ValueError("A imagem deve ter no máximo 8 MB.")
    if imagem.startswith(b"\xff\xd8\xff"):
        mime = "image/jpeg"
    elif imagem.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "image/png"
    elif imagem.startswith(b"RIFF") and imagem[8:12] == b"WEBP":
        mime = "image/webp"
    else:
        raise ValueError("Use uma imagem JPEG, PNG ou WebP.")
    codificada = base64.b64encode(imagem).decode("ascii")
    return f"data:{mime};base64,{codificada}"


def carregar_modelo() -> ChatGroq:
    """Prepara o cliente Groq para as chamadas ao Qwen."""
    load_dotenv(RAIZ / ".env")
    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("Configure GROQ_API_KEY no arquivo .env ou no ambiente.")
    return ChatGroq(
        model=MODELO_PADRAO,
        temperature=0,
        max_tokens=1024,
        timeout=60,
        max_retries=2,
    )


def analisar_pedido_multimodal(
    texto: str, imagem: bytes, preco_maximo_eur: float, modelo: ChatGroq | None = None
) -> DescricaoBusca:
    """Descreve a foto e combina a descrição com o pedido em duas chamadas."""
    if not texto or not texto.strip():
        raise ValueError("Escreva uma descrição do produto antes de buscar.")
    if not math.isfinite(preco_maximo_eur) or preco_maximo_eur <= 0:
        raise ValueError("Informe um preço máximo positivo em euros.")
    if not imagem or len(imagem) > TAMANHO_MAX_IMAGEM:
        raise ValueError("Envie uma foto de até 8 MB.")

    try:
        with Image.open(BytesIO(imagem)) as arquivo:
            foto = arquivo.convert("RGB")
    except (UnidentifiedImageError, OSError) as erro:
        raise ValueError("Envie uma imagem JPEG, PNG ou WebP válida.") from erro
    foto.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
    buffer = BytesIO()
    foto.save(buffer, format="JPEG", quality=85)
    url_imagem = _url_imagem(buffer.getvalue())

    if modelo is None:
        modelo = carregar_modelo()

    resposta_foto = modelo.invoke([
        SystemMessage(content=PROMPT_FOTO_PT["sistema"]),
        HumanMessage(content=[
            {"type": "text", "text": PROMPT_FOTO_PT["usuario"]},
            {"type": "image_url", "image_url": {"url": url_imagem}},
        ]),
    ])
    if not isinstance(resposta_foto.content, str) or not resposta_foto.content.strip():
        raise ValueError("O modelo não conseguiu descrever o produto da foto.")
    descricao_foto = resposta_foto.content.strip()

    modelo_consulta = modelo.with_structured_output(
        ConsultaVetorial, method="json_schema", strict=True
    )
    mensagem_consulta = PROMPT_BUSCA_PT["usuario"].format(
        descricao_foto=descricao_foto, pedido=texto.strip()
    )
    resposta_consulta = modelo_consulta.invoke([
        SystemMessage(content=PROMPT_BUSCA_PT["sistema"]),
        HumanMessage(content=mensagem_consulta),
    ])
    consulta = ConsultaVetorial.model_validate(resposta_consulta)
    descricao_busca = consulta.descricao_busca_pt.strip()
    tipo_produto = consulta.tipo_produto_es.strip()
    if not descricao_busca:
        raise ValueError("O modelo não conseguiu combinar a descrição da foto e o pedido.")
    if len(tipo_produto.split()) != 1:
        raise ValueError("O modelo não identificou um tipo de produto único.")

    return DescricaoBusca(
        detalhe_foto_pt=descricao_foto,
        descricao_busca_pt=descricao_busca,
        tipo_produto_es=tipo_produto,
        preco_maximo_eur=preco_maximo_eur,
    )
