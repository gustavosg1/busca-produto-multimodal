"""Lê os textos enviados aos modelos a partir dos arquivos Markdown."""

from __future__ import annotations

import re
from pathlib import Path


PASTA_PROMPTS = Path(__file__).resolve().parents[1] / "prompts"
BLOCOS_PROMPT = re.compile(
    r"^## ([a-z0-9_]+)[ \t]*\n(?:[ \t]*\n)*```text[ \t]*\n(.*?)\n```[ \t]*$",
    re.MULTILINE | re.DOTALL,
)


def ler_prompt(nome: str) -> dict[str, str]:
    """Retorna o conteúdo exato dos blocos de texto, por título de seção."""
    arquivo = PASTA_PROMPTS / f"{nome}.md"
    blocos = BLOCOS_PROMPT.findall(arquivo.read_text(encoding="utf-8"))
    secoes = dict(blocos)
    if not secoes or len(secoes) != len(blocos):
        raise ValueError(f"O prompt {arquivo.name} precisa de blocos de texto com títulos únicos.")
    return secoes
