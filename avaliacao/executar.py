"""Executa as buscas de avaliação com o mesmo fluxo da aplicação Streamlit."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from time import perf_counter
from urllib.parse import quote

from langchain_core.callbacks import get_usage_metadata_callback

from src.busca_semantica import MODELO_EMBEDDINGS, preparar_indice
from src.fluxo import executar_busca
from src.modelo import MODELO_PADRAO


PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parent
BASE_RESULTADOS = PASTA / "resultados"
PROMPTS_QWEN = ("prompts/descrever_foto.md", "prompts/descricao_busca_pt.md")


def executar_caso(caso: dict) -> dict:
    foto = (RAIZ / caso["foto"]).read_bytes()
    saida = None
    erro = None
    with get_usage_metadata_callback() as uso:
        inicio = perf_counter()
        try:
            saida = executar_busca(caso["descricao"], foto, caso["preco_maximo_eur"])
        except Exception as falha:
            erro = type(falha).__name__
            status_http = getattr(falha, "status_code", None)
            if status_http is not None:
                erro += f" (HTTP {status_http})"
        segundos = perf_counter() - inicio

    tokens = None
    if uso.usage_metadata:
        tokens = {
            campo: sum(modelo[campo] for modelo in uso.usage_metadata.values())
            for campo in ("input_tokens", "output_tokens", "total_tokens")
        }
    return {
        "entradas": caso,
        "saida": saida,
        "tokens_qwen": tokens,
        "tempo_processamento_s": round(segundos, 3),
        "erro": erro,
    }


def texto(valor: str) -> str:
    valor = re.sub(r"<br\s*/?>", " ", valor, flags=re.IGNORECASE)
    return escape(" ".join(valor.split()), quote=False).replace("|", "&#124;")


def decimal(valor: float, casas: int = 2) -> str:
    return f"{valor:.{casas}f}".replace(".", ",")


def gerar_markdown(execucao: dict) -> str:
    linhas = [
        "# Avaliação da busca multimodal",
        "",
        f"Execução iniciada em {execucao['inicio_utc']} com `{execucao['modelo_qwen']}` e o MiniLM multilíngue.",
        "Cada caso usa uma foto, um pedido em português e um preço máximo em euros.",
        "A primeira chamada ao Qwen usa [descrever_foto.md](../prompts/descrever_foto.md). A segunda combina a descrição com o pedido usando [descricao_busca_pt.md](../prompts/descricao_busca_pt.md).",
        "",
        "Os tokens de entrada, de saída e totais somam as duas respostas da API Groq.",
        "O tempo cobre o preparo da imagem, as duas chamadas ao Qwen, o embedding e a busca no catálogo.",
        f"O carregamento inicial do modelo e do índice levou {decimal(execucao['preparo_s'])} s e foi medido à parte.",
        "A exibição da interface e o carregamento das fotos do catálogo ficam fora desse tempo.",
        "",
        "Para repetir os casos a partir da raiz do projeto, no ambiente com as dependências e a chave Groq configuradas, rode `python -m avaliacao.executar`.",
        f"Os dados brutos da execução ficam em [{BASE_RESULTADOS.name}.json]({BASE_RESULTADOS.name}.json).",
        "",
        "## Resumo dos testes",
        "",
        "| Caso | Limite (€) | Opções | Tokens de entrada | Tokens de saída | Tokens totais | Tempo (s) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for registro in execucao["casos"]:
        caso = registro["entradas"]
        saida = registro["saida"]
        tokens = registro["tokens_qwen"] or {}
        quantidade = len(saida["produtos"]) if saida is not None else "Erro"
        linhas.append(
            f"| [{caso['id']}. {caso['titulo']}](#caso-{caso['id']}) | {decimal(caso['preco_maximo_eur'])} | "
            f"{quantidade} | {tokens.get('input_tokens', '—')} | {tokens.get('output_tokens', '—')} | "
            f"{tokens.get('total_tokens', '—')} | {decimal(registro['tempo_processamento_s'], 3)} |"
        )

    for registro in execucao["casos"]:
        caso = registro["entradas"]
        saida = registro["saida"]
        nome_foto = Path(caso["foto"]).name
        caminho_foto = "../" + quote(caso["foto"])
        linhas.extend([
            "",
            f"## Caso {caso['id']}",
            "",
            f"**{caso['titulo']}**",
            "",
            f'<img src="{caminho_foto}" alt="{escape(nome_foto)}" width="150">',
            "",
            f"**Foto enviada** [{nome_foto}]({caminho_foto})",
            "",
            f"**Descrição enviada** {texto(caso['descricao'])}",
            "",
            f"**Preço máximo** € {decimal(caso['preco_maximo_eur'])}",
            "",
            f"**Resultado esperado** {texto(caso['esperado'])}",
            "",
        ])
        if saida is None:
            linhas.append(f"**Saída** A busca encerrou com `{registro['erro']}`.")
            continue

        consulta = saida["consulta"]
        linhas.extend([
            f"**Descrição gerada pelo Qwen** {texto(consulta['descricao_busca_pt'])}",
            "",
            f"**Descrição da foto** {texto(consulta['detalhe_foto_pt'])}",
            "",
            f"**Tipo usado no filtro** `{consulta['tipo_produto_es']}`",
            "",
        ])
        if not saida["produtos"]:
            linhas.append("**Saída** Nenhum produto encontrado dentro do preço máximo para esse tipo de produto.")
            continue

        linhas.extend([
            "| Posição | Produto | Descrição no catálogo | Preço a partir de (€) | Similaridade | Foto |",
            "| ---: | --- | --- | ---: | ---: | --- |",
        ])
        for posicao, produto in enumerate(saida["produtos"], start=1):
            url = escape(produto["imagem_url"] or "", quote=True)
            foto = f'<a href="{url}"><img src="{url}" alt="Foto do produto" width="105"></a>' if url else "Indisponível"
            linhas.append(
                f"| {posicao} | {texto(produto['nome'])} `{produto['referencia']}` | "
                f"{texto(produto['descricao'] or 'Sem descrição no catálogo')} | "
                f"{decimal(produto['preco_inicial'], 3)} | {decimal(produto['similaridade'], 3)} | {foto} |"
            )
    return "\n".join(linhas) + "\n"


def salvar_resultados(execucao: dict) -> None:
    caminho_json = BASE_RESULTADOS.with_suffix(".json")
    temporario = caminho_json.with_suffix(".json.tmp")
    temporario.write_text(json.dumps(execucao, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporario.replace(caminho_json)
    BASE_RESULTADOS.with_suffix(".md").write_text(gerar_markdown(execucao), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retomar", action="store_true", help="Reexecuta apenas os casos pendentes, incompletos ou alterados.")
    args = parser.parse_args()
    casos = json.loads((PASTA / "casos.json").read_text(encoding="utf-8"))
    inicio = perf_counter()
    preparar_indice()
    execucao = {
        "inicio_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "modelo_qwen": MODELO_PADRAO,
        "modelo_embeddings": MODELO_EMBEDDINGS,
        "prompts_sha256": {
            nome: hashlib.sha256((RAIZ / nome).read_text(encoding="utf-8").encode("utf-8")).hexdigest()
            for nome in PROMPTS_QWEN
        },
        "preparo_s": round(perf_counter() - inicio, 3),
        "casos": [],
    }
    registros = {}
    caminho_anterior = BASE_RESULTADOS.with_suffix(".json")
    if args.retomar and caminho_anterior.is_file():
        anterior = json.loads(caminho_anterior.read_text(encoding="utf-8"))
        if (
            anterior["modelo_qwen"] == MODELO_PADRAO
            and anterior["modelo_embeddings"] == MODELO_EMBEDDINGS
            and anterior.get("prompts_sha256") == execucao["prompts_sha256"]
        ):
            execucao["inicio_utc"] = anterior["inicio_utc"]
            execucao["preparo_s"] = anterior["preparo_s"]
            registros = {registro["entradas"]["id"]: registro for registro in anterior["casos"]}

    for caso in casos:
        registro = registros.get(caso["id"])
        if not registro or registro["erro"] or not registro["tokens_qwen"] or registro["entradas"] != caso:
            registro = executar_caso(caso)
        registros[caso["id"]] = registro
        execucao["casos"] = [registros[item["id"]] for item in casos if item["id"] in registros]
        salvar_resultados(execucao)
        if registro["erro"]:
            resumo = registro["erro"]
        else:
            resumo = f"{len(registro['saida']['produtos'])} produto(s)"
        total = (registro["tokens_qwen"] or {}).get("total_tokens", "indisponível")
        print(f"Caso {caso['id']} | {resumo} | tokens {total} | {registro['tempo_processamento_s']:.3f} s", flush=True)


if __name__ == "__main__":
    main()
