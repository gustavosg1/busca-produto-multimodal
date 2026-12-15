# Busca multimodal de produtos

Protótipo do trabalho final da disciplina, desenvolvido a partir das Tarefas 1 a 4.

## Definição do projeto

**Problema:** uma pessoa tem a foto de um produto ou de algo parecido com o que deseja, mas pode não saber seu nome ou os termos certos para encontrá-lo. Além da aparência, ela pode ter requisitos como preço, tamanho, material ou finalidade de uso.

**Usuário:** pessoa que procura produtos de diferentes categorias em um catálogo.

**Entradas obrigatórias:**

1. Foto de um produto de referência, enviada ou capturada pela interface.
2. Descrição em texto do que a pessoa procura, incluindo necessidades ou restrições, como orçamento, tamanho, material ou uso pretendido.

**Processamento:** um modelo multimodal interpreta a foto e o texto e gera uma consulta de busca estruturada, com categoria provável, atributos visuais e restrições informadas pelo usuário. A consulta é validada antes de pesquisar a base de produtos. A interface mostra o que foi entendido para que a pessoa possa conferir a busca.

**Resultado esperado:** produtos encontrados na base de dados, com foto, características e uma explicação breve de como correspondem à foto e ao texto. Se não houver resultados compatíveis, a interface informa isso sem inventar produtos.

**Exemplo:** foto de um tênis branco + texto “Quero um modelo parecido, tamanho 42, para corrida e até R$ 300”. A foto contribui com as características visíveis; o texto fornece filtros que a imagem não revela.

**Limite do protótipo:** a busca cobre apenas os produtos cadastrados na base de demonstração. Preço, estoque, tamanho e demais especificações virão dos registros da base, não de suposições feitas a partir da foto. O formato e a origem da base serão definidos na etapa de dados.

O código, as dependências fixadas e as instruções para executar a aplicação serão adicionados nas próximas etapas. Esta estrutura ainda não é uma aplicação executável.

## Pastas

- `app/`: interface interativa.
- `src/`: lógica de processamento, integração com modelos e validação.
- `prompts/`: prompts versionados.
- `dados/catalogo/`: base de produtos usada nas buscas.
- `dados/exemplos/`: amostras públicas ou sintéticas para demonstração.
- `dados/privados/`: entradas locais não versionadas.
- `dados/indice/`: índice gerado, caso o contexto documental use RAG.
- `avaliacao/`: casos de teste, respostas esperadas e resultados.
- `relatorio/capturas/`: capturas de tela para o relatório final.
- `logs/`: registros locais de uso, latência e custo.
