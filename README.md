# Busca multimodal de produtos

Protótipo do trabalho final da disciplina, desenvolvido a partir das Tarefas 1 a 4.

## Definição do projeto

**Problema:** uma pessoa tem a foto de um produto ou de algo parecido com o que deseja, mas pode não saber seu nome ou os termos certos para encontrá-lo. Além da aparência, ela pode ter requisitos como preço, material ou finalidade de uso.

**Usuário:** pessoa que procura produtos de diferentes categorias em um catálogo.

**Entradas obrigatórias:**

1. Foto de um produto de referência, enviada ou capturada pela interface.
2. Descrição em texto do que a pessoa procura, incluindo necessidades ou restrições, como orçamento, material ou uso pretendido.

**Processamento:** um modelo multimodal interpreta a foto e o texto e gera uma consulta de busca estruturada, com categoria provável, atributos visuais e restrições informadas pelo usuário. Os termos textuais da consulta são traduzidos para espanhol antes da pesquisa, pois o catálogo está no idioma original. A consulta é validada antes de pesquisar a base de produtos. A interface mostra o que foi entendido para que a pessoa possa conferir a busca.

**Resultado esperado:** produtos encontrados na base de dados, com foto, características e uma explicação breve de como correspondem à foto e ao texto. Se não houver resultados compatíveis, a interface informa isso sem inventar produtos.

**Exemplo:** foto de uma mochila + texto “Quero uma parecida para levar notebook, de material resistente e até 30 euros”. A foto contribui com as características visíveis; o texto informa a finalidade e o orçamento.

**Limite do protótipo:** a busca cobre apenas os produtos cadastrados na base usada pelo aplicativo. Preço, estoque e demais especificações virão dos registros da base, não de suposições feitas a partir da foto. Tamanhos e cores de variantes não serão usados como filtros.

## Catálogo SQLite

O repositório inclui um snapshot do catálogo NBN com um registro por produto principal em `dados/catalogo/produtos_principais.json` e a base pronta em `dados/catalogo/catalogo.sqlite`. Para reconstruir o SQLite a partir do JSON, sem chave da API:

```bash
python scripts/criar_catalogo_sqlite.py
```

O banco contém nome, descrição, marca, categorias, URL da imagem principal, preço inicial agregado e estoque total agregado. Tamanho, cor e demais dados de variantes não são armazenados. A view `produtos_busca` inclui somente produtos ativos com preço disponível, para que os resultados exibíveis tenham preço. O valor é um preço **a partir de**, calculado como o menor `price1` das variantes do produto no snapshot; o preço de uma opção específica pode ser diferente.

O snapshot foi obtido em 15/12/2026. A base contém 1.518 produtos principais; 1.465 estão ativos e têm preço para busca. As imagens são referenciadas por URL e exigem acesso à internet para serem mostradas.

Os nomes e as descrições permanecem no idioma original do fornecedor (espanhol). A tradução será aplicada somente aos termos usados na busca, durante a execução da aplicação; o catálogo não precisa ser traduzido nem de uma chave da API NBN para funcionar localmente.

## Executar o protótipo

Requer Python 3.10 ou superior, acesso à internet para a chamada ao Qwen e uma chave Groq própria. Na raiz do projeto, no PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Crie um arquivo `.env` na raiz do projeto com `GROQ_API_KEY=sua_chave`. Esse arquivo é ignorado pelo Git. Inicie a interface:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app/main.py
```

A interface exige uma foto e um texto. `src/modelo.py` envia ambos ao Qwen pela API Groq e recebe uma consulta estruturada com a tradução do pedido e termos de busca em espanhol. `src/busca.py` pesquisa a view `produtos_busca` no SQLite, filtra o preço quando há um orçamento em euros e ordena os resultados por correspondência de termos. A busca é local; o modelo não executa SQL nem inventa produtos.

Para testar cada etapa separadamente, abra [`notebook/busca_multimodal.ipynb`](notebook/busca_multimodal.ipynb). Use o ambiente `.venv` como kernel. O notebook inclui uma foto de exemplo referenciada por URL; você pode substituí-la por um arquivo local.

## Pastas

- `app/`: `main.py` inicia o Streamlit; `formulario.py` recebe foto e texto; `resultados.py` exibe a consulta e os produtos.
- `src/`: lógica de processamento, integração com modelos e validação.
- `prompts/`: prompts versionados.
- `notebook/`: teste passo a passo da análise multimodal e da busca.
- `dados/catalogo/`: snapshot JSON e base SQLite de produtos usada nas buscas.
- `dados/exemplos/`: amostras públicas ou sintéticas para demonstração.
- `dados/privados/`: entradas locais não versionadas.
- `dados/indice/`: índice gerado, caso o contexto documental use RAG.
- `avaliacao/`: casos de teste, respostas esperadas e resultados.
- `relatorio/capturas/`: capturas de tela para o relatório final.
- `logs/`: registros locais de uso, latência e custo.
