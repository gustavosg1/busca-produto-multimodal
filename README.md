# Busca multimodal de produtos

Protótipo do trabalho final da disciplina, desenvolvido a partir das Tarefas 1 a 4.

## Definição do projeto

**Problema:** uma pessoa tem a foto de um produto ou de algo parecido com o que deseja, mas pode não saber seu nome ou os termos certos para encontrá-lo. Além da aparência, ela pode ter requisitos como preço, material ou finalidade de uso.

**Usuário:** pessoa que procura produtos de diferentes categorias em um catálogo.

**Entradas:**

1. Foto de um produto de referência, enviada pela interface.
2. Descrição em texto do que a pessoa procura, incluindo finalidade de uso e outras necessidades.
3. Preço máximo em euros.

**Processamento.** O Qwen descreve os detalhes visíveis do produto na primeira chamada. Na segunda, combina a descrição da foto com o pedido escrito e gera a consulta em português. O MiniLM transforma a consulta em um vetor e o Chroma busca os produtos mais próximos, com filtros de preço e tipo. A interface mostra a descrição da foto e a consulta de busca.

**Resultado esperado:** até cinco produtos encontrados na base de dados, com foto, descrição original, preço a partir de e similaridade. Se não houver resultados dentro do limite, a interface informa isso sem inventar produtos.

**Exemplo:** foto de uma mochila + texto “Quero uma mochila compacta para transportar um notebook” + preço máximo de €25. A foto contribui com detalhes visíveis; o texto informa a finalidade e o campo numérico limita o preço.

**Limite do protótipo:** a busca cobre apenas os produtos cadastrados na base usada pelo aplicativo. Preço, estoque e demais especificações virão dos registros da base, não de suposições feitas a partir da foto. Tamanhos e cores de variantes não serão usados como filtros.

## Catálogo SQLite

O repositório inclui um snapshot do catálogo NBN com um registro por produto principal em `dados/catalogo/produtos_principais.json` e a base pronta em `dados/catalogo/catalogo.sqlite`. Para reconstruir o SQLite a partir do JSON, sem chave da API:

```bash
python scripts/criar_catalogo_sqlite.py
```

O banco contém nome, descrição, marca, categorias, URL da imagem principal, preço inicial agregado e estoque total agregado. Tamanho, cor e demais dados de variantes não são armazenados. A view `produtos_busca` inclui somente produtos ativos com preço disponível, para que os resultados exibíveis tenham preço. O valor é um preço **a partir de**, calculado como o menor `price1` das variantes do produto no snapshot; o preço de uma opção específica pode ser diferente.

O snapshot foi obtido em 15/12/2026. A base contém 1.518 produtos principais; 1.465 estão ativos e têm preço para busca. As imagens são referenciadas por URL e exigem acesso à internet para serem mostradas.

Os nomes e as descrições permanecem no idioma original do fornecedor. O modelo de embeddings é multilíngue, por isso a descrição de busca em português pode recuperar os produtos do catálogo. O arquivo `dados/catalogo/embeddings.sqlite` guarda os vetores pré-calculados; se ele não estiver presente, a aplicação os gera localmente. O Chroma é criado automaticamente em `dados/indice/produtos_chroma` e pode ser reconstruído a partir desses vetores.

## Executar o protótipo

Requer Python 3.10 ou superior, acesso à internet para a chamada ao Qwen, para as fotos dos produtos e para baixar o MiniLM no primeiro uso, além de uma chave Groq própria. No PowerShell:

```powershell
git clone https://github.com/gustavosg1/busca-produto-multimodal.git
cd busca-produto-multimodal
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Abra `.env` e preencha `GROQ_API_KEY` com sua chave. Esse arquivo é ignorado pelo Git. Inicie a interface:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app/main.py
```

Acesse `http://localhost:8501`. No macOS ou Linux, use `.venv/bin/python` nos comandos do ambiente e `cp .env.example .env` para criar o arquivo.

A interface recebe foto, descrição e preço máximo. `src/modelo.py` redimensiona a foto para até 1024 pixels e faz as duas chamadas ao Qwen. `src/busca_semantica.py` carrega o MiniLM, prepara o índice Chroma quando necessário e aplica o orçamento informado à busca. `src/fluxo.py` liga essas etapas. Na primeira execução, preparar o modelo ou gerar vetores ausentes pode levar alguns minutos.

Para reproduzir o caso da touca, use `dados/exemplos/Touca1.png` e o pedido do [caso 10](avaliacao/casos.json). Com €0,10, a busca exibiu [zero resultados](avaliacao/capturas/touca-sem-resultado.png). Com €7,50, retornou [cinco opções](avaliacao/capturas/touca-apos-ajuste.png). O [formulário usado no teste](avaliacao/capturas/touca-formulario.png) avisa ao receber um [arquivo acima de 8 MB](avaliacao/capturas/erro-tamanho-foto.png).

O [`notebook/busca_multimodal.ipynb`](notebook/busca_multimodal.ipynb) reúne os experimentos de indexação e resolução da imagem e demonstra a busca com os dois prompts do programa. Use o kernel **Python (Master IA .venv)**. O notebook usa fotos locais em `dados/exemplos/`.

Para repetir a avaliação com a chave e o ambiente configurados, rode `.\.venv\Scripts\python.exe -m avaliacao.executar`. Cada busca completa faz duas chamadas ao Qwen.

A aplicação limita cada resposta do Qwen a 480 tokens para compatibilidade com a cota de saída observada na Groq. Os dez testes documentados usaram os mesmos prompts e limite de 1.024 tokens por resposta.

## Prompts do Qwen

O prompt [`descrever_foto.md`](prompts/descrever_foto.md) orienta a descrição visual. O [`descricao_busca_pt.md`](prompts/descricao_busca_pt.md) recebe essa descrição e o pedido para preparar a consulta. O código carrega os prompts do Qwen por meio de `src/prompts.py`. O MiniLM recebe diretamente os textos do catálogo e a consulta de busca em `src/busca_semantica.py`.

Após editar os prompts, reinicie a aplicação para carregar as mudanças. Se o texto de um produto do catálogo mudar, a preparação do índice gera um novo vetor para ele.

A [comparação das duas instruções de descrição visual](avaliacao/comparacao_prompts.json) registra as versões, respostas, tokens e tempos para três fotos com resolução máxima de 1024 pixels. A versão detalhada é a usada na aplicação.

## Pastas

- `app/`: `main.py` inicia o Streamlit; `formulario.py` recebe os três campos; `resultados.py` exibe a descrição e os cinco produtos.
- `src/`: integração com Qwen, indexação local, busca semântica e orquestração.
- `prompts/`: instruções das chamadas ao Qwen, em Markdown.
- `notebook/`: experimento de resolução da imagem e uso de tokens do Qwen.
- `dados/catalogo/`: snapshot JSON e base SQLite de produtos usada nas buscas.
- `dados/exemplos/`: amostras públicas ou sintéticas para demonstração.
- `dados/privados/`: entradas locais não versionadas.
- `dados/indice/`: índice Chroma gerado automaticamente e ignorado pelo Git.
- `avaliacao/`: casos de teste, respostas esperadas e [resultados das 10 buscas com duas chamadas](avaliacao/resultados.md). O executor atualiza `resultados.md` e `resultados.json`.
