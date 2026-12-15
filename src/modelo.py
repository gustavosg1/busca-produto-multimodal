"""Converte foto e pedido em português numa consulta de produtos em espanhol."""

from __future__ import annotations

import base64
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from pydantic import BaseModel, ConfigDict, Field


RAIZ = Path(__file__).resolve().parents[1]
MODELO_PADRAO = "qwen/qwen3.8-27b"
TAMANHO_MAX_IMAGEM = 8 * 1024 * 1024

CAMINHO_PROMPT = RAIZ / "prompts" / "consulta_es.txt"


class ConsultaBusca(BaseModel):
    """Saída estruturada do Qwen usada para pesquisar o catálogo."""

    model_config = ConfigDict(extra="forbid")

    resumo_imagem_es: str = Field(description="Descrição breve apenas do que é visível na foto, em espanhol.")
    texto_usuario_es: str = Field(description="Tradução fiel do pedido inteiro do usuário para espanhol.")
    tipo_produto_es: str = Field(description="Tipo principal de produto desejado, em espanhol.")
    termos_busca_es: list[str] = Field(description="De 1 a 8 termos curtos de busca em espanhol, incluindo sinônimos úteis.")
    preco_maximo: float | None = Field(description="Orçamento máximo numérico informado pelo usuário, ou null.")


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


def analisar_pedido(texto: str, imagem: bytes | str | Path) -> ConsultaBusca:
    """Envia as duas entradas ao Qwen e devolve a consulta traduzida."""
    if not texto or not texto.strip():
        raise ValueError("Escreva o que procura antes de iniciar a busca.")
    load_dotenv(RAIZ / ".env")
    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("Configure GROQ_API_KEY no arquivo .env ou no ambiente.")

    mensagem = HumanMessage(
        content=[
            {"type": "text", "text": texto.strip()},
            {"type": "image_url", "image_url": {"url": _url_imagem(imagem)}},
        ]
    )
    modelo = ChatGroq(
        model=MODELO_PADRAO,
        temperature=0,
        max_tokens=1024,
        timeout=60,
        max_retries=2,
    )
    estruturado = modelo.with_structured_output(
        ConsultaBusca, method="json_schema", strict=True
    )
    instrucoes = CAMINHO_PROMPT.read_text(encoding="utf-8")
    consulta = estruturado.invoke([SystemMessage(content=instrucoes), mensagem])
    if not isinstance(consulta, ConsultaBusca):
        consulta = ConsultaBusca.model_validate(consulta)
    if not consulta.tipo_produto_es.strip() and not consulta.termos_busca_es:
        raise ValueError("Não foi possível identificar um produto na foto e no texto.")
    if consulta.preco_maximo is not None and consulta.preco_maximo <= 0:
        raise ValueError("O preço máximo identificado precisa ser positivo.")
    return consulta
