# Snapshot do catálogo NBN

- Fonte: API NBN em `https://nbnsl.eu/api/productos` e `https://nbnsl.eu/api/precios`.
- Data da extração: 15/12/2026.
- `produtos_principais.json`: um registro por produto, sem variantes.
- `catalogo.sqlite`: a mesma coleção preparada para busca local.
- `produtos`: 1.518 produtos principais, incluindo registros inativos ou sem preço.
- `produtos_busca`: view com 1.465 produtos ativos e com preço disponível.

Nomes e descrições são mantidos no idioma original do fornecedor (espanhol). A aplicação traduzirá os termos de busca para espanhol no momento da consulta, sem modificar os registros do catálogo.

`preco_inicial` é o menor `price1` encontrado entre as variantes do produto na extração. Ele deve ser apresentado como **preço a partir de**; não representa necessariamente o preço de toda cor ou tamanho. `estoque_total` soma o estoque das variantes quando a API informa a referência do produto. Os registros de variantes não foram armazenados.

Recrie o SQLite a partir do JSON com `python scripts/criar_catalogo_sqlite.py` na raiz do projeto. Nenhuma chave de API é necessária para isso.
