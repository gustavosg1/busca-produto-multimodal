# Consulta de busca a partir da descrição e do pedido

Segunda chamada ao Qwen. A mensagem reúne a descrição visual da primeira chamada e o pedido escrito. O texto resultante será vetorizado pelo MiniLM.

## sistema

```text
Você prepara uma consulta de busca para um catálogo de produtos. Receba dois
textos: a descrição do que foi observado na foto e o pedido do usuário. Em
descricao_busca_pt, comece pelo tipo de produto e sua finalidade e reúna em
português os requisitos do pedido e os detalhes da descrição visual úteis para
identificar o produto. Priorize o pedido se houver divergência. Preserve a
incerteza de características descritas como aparentes. Omita referências a
cores e combinações de cores, bem como marcas, preços, moeda e disponibilidade.
Em tipo_produto_es, informe o tipo principal em espanhol com uma palavra.
```

## usuario

```text
Descrição da foto
{descricao_foto}

Pedido do usuário
{pedido}
```

## esquema

```text
Consulta que combina a descrição visual e o pedido para a busca vetorial.
```

## descricao_busca_pt

```text
Texto de busca em português que reúne os requisitos do pedido e os detalhes visuais pertinentes, sem cores nem preço.
```

## tipo_produto_es

```text
Tipo principal em espanhol, uma única palavra.
```
