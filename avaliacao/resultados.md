# Avaliação da busca multimodal

Execução iniciada em 2026-12-17T01:41:43+00:00 com `qwen/qwen3.8-27b` e o MiniLM multilíngue.
Cada caso usa uma foto, um pedido em português e um preço máximo em euros.
A primeira chamada ao Qwen usa [descrever_foto.md](../prompts/descrever_foto.md). A segunda combina a descrição com o pedido usando [descricao_busca_pt.md](../prompts/descricao_busca_pt.md).

Os tokens de entrada, de saída e totais somam as duas respostas da API Groq.
As medições desta rodada foram feitas com limite de 1.024 tokens por resposta do Qwen.
O tempo cobre o preparo da imagem, as duas chamadas ao Qwen, o embedding e a busca no catálogo.
O carregamento inicial do modelo e do índice levou 4,58 s e foi medido à parte.
A exibição da interface e o carregamento das fotos do catálogo ficam fora desse tempo.

Para repetir os casos a partir da raiz do projeto, no ambiente com as dependências e a chave Groq configuradas, rode `python -m avaliacao.executar`.
Os dados brutos da execução ficam em [resultados.json](resultados.json).

## Resumo dos testes

| Caso | Limite (€) | Opções | Tokens de entrada | Tokens de saída | Tokens totais | Tempo (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [01. Jaqueta mais leve](#caso-01) | 80,00 | 5 | 1954 | 397 | 2351 | 2,436 |
| [02. Bolsa para feira de livros](#caso-02) | 3,40 | 5 | 2393 | 328 | 2721 | 15,704 |
| [03. Bolsa para um dia na praia](#caso-03) | 12,75 | 5 | 2441 | 334 | 2775 | 23,177 |
| [04. Boné para assistir a uma regata](#caso-04) | 6,35 | 4 | 2121 | 544 | 2665 | 18,406 |
| [05. Calça para dança e metrô](#caso-05) | 19,90 | 1 | 1913 | 319 | 2232 | 26,837 |
| [06. Mala para uma viagem de trem](#caso-06) | 49,40 | 0 | 2446 | 363 | 2809 | 29,201 |
| [07. Mochila para levar notebook ao coworking](#caso-07) | 22,60 | 5 | 2510 | 459 | 2969 | 26,346 |
| [08. Mochila para caminhada](#caso-08) | 31,20 | 5 | 2534 | 460 | 2994 | 31,150 |
| [09. Polo para a equipe de um café](#caso-09) | 10,50 | 5 | 2023 | 458 | 2481 | 25,912 |
| [10. Touca para festival de inverno](#caso-10) | 7,50 | 5 | 1965 | 400 | 2365 | 8,325 |

## Avaliação dos resultados

As dez buscas retornaram **40 opções**, todas dentro dos respectivos orçamentos. Em **6 dos 10 casos**, pelo menos uma opção atendeu ao critério. As tentativas concluídas usaram **26.362 tokens** e tiveram mediana de **24,54 s**.

| Caso | Avaliação | Evidência |
| --- | --- | --- |
| 01. Jaqueta mais leve | Atendeu | A JN1132, na segunda posição, é um corta-vento leve com capuz e bolsos laterais. |
| 02. Bolsa para feira de livros | Atendeu | A PASSAU (JY164), em primeiro lugar, é de algodão reciclado e tem alças longas para uso no ombro. |
| 03. Bolsa para um dia na praia | Parcial | A Carry (MF901) tem alças para o ombro e mede 43 × 43 × 12 cm. A descrição é de uma bolsa de uso geral. O segundo resultado foi a jaqueta Windy, cuja descrição menciona uma bolsa de transporte. |
| 04. Boné para assistir a uma regata | Atendeu | O primeiro boné (MB6246) tem aba e fecho ajustável. A lista também trouxe uma bolsa de ombro (JY58). |
| 05. Calça para dança e metrô | Não atendeu | O único resultado foi uma saia com short interno (MF604). A calça JN779, a €17,60, tem cordão e bolsos. O filtro literal usa pantalón em minúsculas, enquanto a descrição da JN779 começa por Pantalón. |
| 06. Mala para uma viagem de trem | Sem opções no limite | As duas malas com rodas identificadas no catálogo custam €50,708 (MISSION, 1812215) e €58,793 (HASHTAG, 1815010), acima dos €49,40 informados. |
| 07. Mochila para levar notebook ao coworking | Atendeu | A URBAN (1813058), em primeiro lugar, tem compartimento acolchoado para notebook e bolso frontal com zíper. |
| 08. Mochila para caminhada | Parcial | A CRAFT (1814006) e a ATTENTION (1812199) têm alças acolchoadas. O bolso para garrafa ficou sem confirmação nas descrições. A primeira opção foi uma capa de chuva para mochila. |
| 09. Polo para a equipe de um café | Atendeu | A JN719, em primeiro lugar, é uma polo de manga curta de tecido respirável e de secagem rápida. Um cabide ficou em terceiro. |
| 10. Touca para festival de inverno | Atendeu | A MB7102, em primeiro lugar, é uma touca de tricô de €3,75 com faixa interna de polar. O pompom ficou sem confirmação na descrição. A lista também trouxe um par de luvas. |

## Tentativas adicionais e limitações observadas

As métricas do resumo correspondem às tentativas que produziram as saídas exibidas. Os casos abaixo foram repetidos porque o programa encontrou um erro ao ler a resposta estruturada do Qwen. Os tempos excluem a pausa entre tentativas.

| Caso | Erro | Tokens informados | Tempo (s) |
| --- | --- | ---: | ---: |
| 02 | OutputParserException | 2.719 | 8,68 |
| 03 | OutputParserException | 2.775 | 26,22 |
| 04 | OutputParserException | 2.553 | 21,66 |

Incluindo as três tentativas com erro, a API informou **34.409 tokens**.

No teste da polo, a consulta gerada incluiu referências a branco e vermelho apesar da instrução para omitir cores. Também apareceram itens de outros tipos nos testes da bolsa de praia, da mochila de caminhada, da polo e da touca.

Na conferência das fotos, 38 de 39 URLs carregaram. A imagem do cabide MFH08 retornou HTTP 403.

## Caso 01

**Jaqueta mais leve**

<img src="../dados/exemplos/Jaqueta1.png" alt="Jaqueta1.png" width="150">

**Foto enviada** [Jaqueta1.png](../dados/exemplos/Jaqueta1.png)

**Descrição enviada** Quero uma jaqueta nesse estilo, porém não tão pesada quanto essa, quero dizer, para temperaturas menores.

**Preço máximo** € 80,00

**Resultado esperado** Pelo menos uma jaqueta com indicação de ser leve ou adequada para meia-estação, mantendo o estilo da foto quando possível.

**Descrição gerada pelo Qwen** Jaqueta corta-vento leve para temperaturas amenas, com capuz integrado, fecho frontal por zíper central, mangas longas com punhos retos e dois bolsos frontais verticais com zíper. O modelo apresenta corte reto, comprimento na altura do quadril e padrão de canaletas horizontais no corpo, mangas e capuz, com acabamento brilhante e superfície lisa.

**Descrição da foto** Trata-se de um casaco corta-vento acolchoado, de cor preta, com acabamento brilhante e superfície lisa que reflete a luz. O modelo apresenta um corte reto e comprimento que atinge a altura do quadril. **Detalhes visíveis:** * **Capuz:** O casaco possui um capuz integrado, estruturado e acolchoado, que se encaixa sobre a cabeça. * **Fechamento:** O fecho frontal é feito por um zíper central, que percorre toda a extensão da peça, do punho inferior até a base do capuz. * **Padrão e Textura:** A peça é caracterizada por um padrão de canaletas horizontais (costuras de acolchoamento) que se estendem pelo corpo, pelas mangas e pelo capuz, criando um efeito de volume e segmentação. * **Mangas:** As mangas são longas, seguem o mesmo padrão de canaletas horizontais e terminam em punhos retos, sem botões ou elásticos aparentes. * **Bolsos:** Na parte frontal, na altura da cintura, há dois bolsos verticais, cada um com seu próprio zíper. * **Acessórios e Inscrições:** Não são visíveis logotipos, etiquetas externas ou inscrições legíveis na superfície do casaco.

**Tipo usado no filtro** `Chaqueta`

| Posição | Produto | Descrição no catálogo | Preço a partir de (€) | Similaridade | Foto |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | Men\'s 3-in-1-Jacket `JN1154` | Chaqueta funcional 3 en 1: se puede llevar de 3 maneras diferentes, chaqueta interior de forro polar versátil, fácil de quitar con cremallera Chaqueta exterior: tejido resistente al agua y al viento (columna de agua de 5000 mm) Transpirable y permeable al vapor de agua (5.000 g/m²/24h), costuras selladas Cremallera frontal debajo del panel repelente al agua y a la suciedad con protección para la barbilla 2 bolsillos laterales con cremallera, 1 bolsillo interior, todas las cremalleras son impermeables Detalles reflectantes de moda en la manga y en la espalda Cremallera decorativa en la parte trasera Chaqueta interior polar: Chaqueta polar de fácil cuidado con aspecto melange con borde en contraste, a juego con la chaqueta exterior 2 bolsillos laterales, cuello alto JN1153: cintura ligera | 48,050 | 0,591 | <a href="https://images-folder.com/daiber/artfarbe/43493/JN1154_black_black.png"><img src="https://images-folder.com/daiber/artfarbe/43493/JN1154_black_black.png" alt="Foto do produto" width="105"></a> |
| 2 | Men\'s Promo Jacket `JN1132` | Windbreaker para la promoción y el ocio Luz, tejido de poliéster recubierto, repelente de viento y agua ( columna de agua de 600 mm) Cord en el timón, 2 bolsillos laterales Hood con cordón integrado en cuello Cuffs elásticos La chaqueta se puede guardar fácilmente en bolsillo lateral Cómodo de llevar alrededor de la cintura con una banda elástica JN1131: cintura | 8,600 | 0,581 | <a href="https://images-folder.com/daiber/artfarbe/41665/JN1132_black.png"><img src="https://images-folder.com/daiber/artfarbe/41665/JN1132_black.png" alt="Foto do produto" width="105"></a> |
| 3 | Ladies\' Promo Jacket `JN1131` | Windbreaker para la promoción y el ocio Luz, tejido de poliéster recubierto, repelente de viento y agua ( columna de agua de 600 mm) Cord en el timón, 2 bolsillos laterales Hood con cordón integrado en cuello Cuffs elásticos La chaqueta se puede guardar fácilmente en bolsillo lateral Cómodo de llevar alrededor de la cintura con una banda elástica JN1131: cintura | 8,600 | 0,568 | <a href="https://images-folder.com/daiber/artfarbe/41656/JN1131_black.png"><img src="https://images-folder.com/daiber/artfarbe/41656/JN1131_black.png" alt="Foto do produto" width="105"></a> |
| 4 | Men\'s Sports Zip Hoody `JN532` | Moderna chaqueta con capucha hecha de 100 % poliéster reciclado para deportes y tiempo libre. Felpa francesa de fácil cuidado. Capucha ajustable 2 bolsillos laterales con cremallera 2 bolsillos interiores Cremalleras YKK JN531: cintura ligera | 23,700 | 0,562 | <a href="https://images-folder.com/daiber/artfarbe/54683/JN532_black.png"><img src="https://images-folder.com/daiber/artfarbe/54683/JN532_black.png" alt="Foto do produto" width="105"></a> |
| 5 | Ladies\' Sports Zip Hoody `JN531` | Moderna chaqueta con capucha hecha de 100 % poliéster reciclado para deportes y tiempo libre. Felpa francesa de fácil cuidado. Capucha ajustable 2 bolsillos laterales con cremallera 2 bolsillos interiores Cremalleras: YKK JN531: cintura ligera | 23,700 | 0,559 | <a href="https://images-folder.com/daiber/artfarbe/54680/JN531_black.png"><img src="https://images-folder.com/daiber/artfarbe/54680/JN531_black.png" alt="Foto do produto" width="105"></a> |

## Caso 02

**Bolsa para feira de livros**

<img src="../dados/exemplos/Bolsa1.jpg" alt="Bolsa1.jpg" width="150">

**Foto enviada** [Bolsa1.jpg](../dados/exemplos/Bolsa1.jpg)

**Descrição enviada** Quero levar dois livros e um caderno para uma feira. Prefiro uma bolsa reutilizável que eu possa pendurar no ombro enquanto folheio os livros nas bancas.

**Preço máximo** € 3,40

**Resultado esperado** Pelo menos uma bolsa reutilizável com alças que permitem carregá-la no ombro.

**Descrição gerada pelo Qwen** Bolsa tote bag reutilizável para transporte de livros e cadernos, com formato retangular, material de tecido resistente com textura lisa e acabamento fosco, duas alças longas para uso no ombro, borda superior reforçada com barra horizontal, costuras retas e bem definidas nas laterais e na base, sem bolsos externos, fechos, zíperes ou acessórios visíveis, superfície frontal lisa e sem estampas, logotipos ou inscrições.

**Descrição da foto** O produto é uma bolsa tipo tote bag, de formato retangular e cor preta sólida. O material aparenta ser um tecido resistente, com textura lisa e acabamento fosco, sem brilho. A bolsa possui duas alças longas, também pretas, que se estendem para cima a partir da borda superior, permitindo o uso no ombro ou na mão. As alças são fixadas diretamente ao corpo da bolsa, sem reforços visíveis adicionais. Na lateral esquerda, próximo à base, há uma pequena etiqueta retangular costurada, de cor escura com detalhes em tom avermelhado ou laranja, embora o texto nela impresso não seja legível. A borda superior da bolsa é reforçada com uma barra horizontal, e as laterais e a base apresentam costuras retas e bem definidas. Não há bolsos externos, fechos, zíperes ou outros acessórios visíveis. A superfície frontal é lisa e sem estampas, logotipos ou inscrições.

**Tipo usado no filtro** `bolsa`

| Posição | Produto | Descrição no catálogo | Preço a partir de (€) | Similaridade | Foto |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | PASSAU `JY164` | La bolsa RE-COTTON Passau consta de material 100% reciclado y es particularmente adecuada como una bolsa de compras sostenible. Gracias a las largas manijas, la bolsa Passau también se puede llevar especialmente cómodamente sobre el hombro, lo que lo convierte en una opción ideal para ferias y compras. La bolsa lleva una etiqueta de algodón en el exterior. | 0,900 | 0,685 | <a href="https://images-folder.com/joytex/164_Passau.png"><img src="https://images-folder.com/joytex/164_Passau.png" alt="Foto do produto" width="105"></a> |
| 2 | PORTO `JY16` | La bolsa de Oporto es una bolsa de compras de tamaño mediano con un dobladillo inferior y lateral, que sirve como una alternativa resistente a las lágrimas a las bolsas de papel convencionales. Se caracteriza por una fusión de material particularmente duradera, que consiste en tejido no tejido dentro y papel kraft en el exterior. Esta bolsa estable ofrece suficiente espacio para compras pesadas y es idealmente adecuado como medio publicitario, especialmente si se desea un aspecto natural y sensación, sin tener que hacer sin usar comodidad y longevidad. Una característica especial de la bolsa de Oporto es el "efectowow", creado por la combinación refinada de materiales. | 1,920 | 0,671 | <a href="https://images-folder.com/joytex/16_Porto.png"><img src="https://images-folder.com/joytex/16_Porto.png" alt="Foto do produto" width="105"></a> |
| 3 | GENF `JY123` | Ginebra es una bolsa de cinturón de hombro y recuerda la clásica bolsa de carteros en forma y ejecución. Consiste en una fusión material particularmente duradera con papel kraft no tejido y reciclado fuera. Los pliegues inferiores y laterales de la bolsa están hechos de material negro no tejido. La bolsa estable Ginebra es un buen compañero para ferias y eventos. Para libros y documentos el transportista ideal. La lujosa bolsa de papel es el medio de publicidad ideal para empresas en la industria de papel e impresión y todos los amantes de este material. Lo especial de esta bolsa es el "efecto dewow" creado por la combinación de material refinado. Una bolsa de papel resistente a las lágrimas. | 2,220 | 0,668 | <a href="https://images-folder.com/joytex/123_Genf.png"><img src="https://images-folder.com/joytex/123_Genf.png" alt="Foto do produto" width="105"></a> |
| 4 | BEDFORD `JY11` | La bolsa Bedford es una robusta bolsa de compras con dobladillos de fondo y lateral y sirve como una alternativa resistente a las lágrimas a las bolsas de papel convencionales. Le debe su longevidad a una combinación especial de materiales: tejido no tejido en el interior y papel de kraft en el exterior. Esta bolsa es perfecta para grandes compras y es un medio de publicidad ideal si se pone énfasis en apariencia natural y se siente sin sacrificar el uso comodidad y durabilidad. Una característica sobresaliente de la bolsa Bedford es el "efectowow" creado por la combinación inteligente de materiales. | 2,110 | 0,665 | <a href="https://images-folder.com/joytex/11_Bedford.png"><img src="https://images-folder.com/joytex/11_Bedford.png" alt="Foto do produto" width="105"></a> |
| 5 | Carry `MF901` | Bolsa tejida de algodón pesado, cortada con partes laterales, práctica y compacta, correas adecuadas para llevar en la mano o al hombro, costuras cruzadas en las correas para mayor durabilidad, dimensiones de la bolsa 43 x 43 x 12 cm, correas 70 x 2,5 cm | 2,913 | 0,656 | <a href="https://images-folder.com/malfini/901_01_c~w400.png"><img src="https://images-folder.com/malfini/901_01_c~w400.png" alt="Foto do produto" width="105"></a> |

## Caso 03

**Bolsa para um dia na praia**

<img src="../dados/exemplos/Bolsa2.jpg" alt="Bolsa2.jpg" width="150">

**Foto enviada** [Bolsa2.jpg](../dados/exemplos/Bolsa2.jpg)

**Descrição enviada** Quero levar uma toalha e uma muda de roupa para a praia. Procuro uma bolsa espaçosa que deixe tudo à mão quando eu estiver na areia.

**Preço máximo** € 12,75

**Resultado esperado** Pelo menos uma bolsa indicada para praia, com espaço para toalha e roupa.

**Descrição gerada pelo Qwen** Bolsa de mão espaçosa para praia, com estrutura rígida e formato retangular, alças longas de corda trançada para uso no ombro, design minimalista sem bolsos externos ou fechos, ideal para transportar toalha e roupa.

**Descrição da foto** Este é um saco de mão (tote bag) de formato retangular e estrutura rígida, com base quadrada. O corpo principal do saco é feito de um tecido de cor azul-marinho, com uma textura que aparenta ser de lona ou algodão resistente, apresentando um acabamento fosco. Na parte inferior, há uma faixa horizontal de tecido cinza-escuro que envolve a base do saco, criando um contraste de cores e adicionando uma camada de reforço visual. As alças são feitas de corda trançada de cor off-white ou creme, com um acabamento texturizado e robusto. Elas são fixadas ao corpo do saco por meio de argolas metálicas prateadas, que parecem ser de metal polido. As alças são longas o suficiente para serem carregadas no ombro. A imagem também inclui detalhes ampliados que confirmam a textura do tecido azul-marinho, a costura que une a faixa cinza à parte superior, e o detalhe da argola metálica onde a corda é presa. Não há bolsos externos, fechos, zíperes ou inscrições visíveis na superfície do saco. O design é minimalista, focando na combinação de materiais e cores.

**Tipo usado no filtro** `bolsa`

| Posição | Produto | Descrição no catálogo | Preço a partir de (€) | Similaridade | Foto |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | DUBLIN `JY73` | Dublín es una bolsa de correa de hombro diseñada específicamente para las necesidades de viajes de negocios espontáneos, ferias y eventos. Fabricado en un pesado y resistente al lagrima OEKO-TEX® Premium PP Non-Woven, ofrece no sólo un gran compartimento principal que es ideal para acomodar almohadillas DIN A4, sino también un cinturón de carga suave y largo para el máximo confort. La bofetada útil facilita el acceso rápido a los contenidos, mientras que las atractivas combinaciones de negro/colorblocking dan a la bolsa una identidad visual distintiva. Por lo tanto, Dublín es más que una bolsa, es una declaración de moda, que también sirve como un medio publicitario eficaz para un gran número de organizaciones y organizadores. | 1,970 | 0,629 | <a href="https://images-folder.com/joytex/73_Dublin.png"><img src="https://images-folder.com/joytex/73_Dublin.png" alt="Foto do produto" width="105"></a> |
| 2 | Windy `MF524` | tejido ligero resistente al viento, cremallera en espiral de longitud completa, capucha oculta en el cuello, capucha y dobladillo inferior ajustables mediante cordón elástico, bolsillos ribeteados, se pliega en una pequeña bolsa separada para facilitar su transporte. | 7,513 | 0,625 | <a href="https://images-folder.com/malfini/524_01_c~w400.png"><img src="https://images-folder.com/malfini/524_01_c~w400.png" alt="Foto do produto" width="105"></a> |
| 3 | HALFAR® shoulder bag REFLEX `1812205` | gran compartimento principal; bolsa plana con elementos organizadores; Bolsillo con cremallera en la solapa; correa de hombro ajustable con hombrera cosida; Tela para el cuerpo en amarillo neón brillante con rayas reflectantes Scotchlite de 3M | 11,249 | 0,605 | <a href="https://images-folder.com/halfar/1812205-32.jpg"><img src="https://images-folder.com/halfar/1812205-32.jpg" alt="Foto do produto" width="105"></a> |
| 4 | Carry `MF901` | Bolsa tejida de algodón pesado, cortada con partes laterales, práctica y compacta, correas adecuadas para llevar en la mano o al hombro, costuras cruzadas en las correas para mayor durabilidad, dimensiones de la bolsa 43 x 43 x 12 cm, correas 70 x 2,5 cm | 2,913 | 0,601 | <a href="https://images-folder.com/malfini/901_01_c~w400.png"><img src="https://images-folder.com/malfini/901_01_c~w400.png" alt="Foto do produto" width="105"></a> |
| 5 | HALFAR® shoulder bag LOOM `1816066` | gran compartimento principal con cremallera, respaldo acolchado y cierre de metal; base acolchada; bolsa plana; bolsillo con cremallera en la espalda; correa de hombro ajustable; accesorios metálicos de alta calidad | 12,110 | 0,600 | <a href="https://images-folder.com/halfar/1816066-704.jpg"><img src="https://images-folder.com/halfar/1816066-704.jpg" alt="Foto do produto" width="105"></a> |

## Caso 04

**Boné para assistir a uma regata**

<img src="../dados/exemplos/Bone1.png" alt="Bone1.png" width="150">

**Foto enviada** [Bone1.png](../dados/exemplos/Bone1.png)

**Descrição enviada** Vou assistir a uma regata da margem e passar várias horas no sol. Quero um boné com ajuste firme para os momentos de vento.

**Preço máximo** € 6,35

**Resultado esperado** Pelo menos um boné com aba e fecho ajustável.

**Descrição gerada pelo Qwen** Boné de aba curva para proteção solar em atividades ao ar livre, com ajuste firme para resistir ao vento. Estrutura clássica com múltiplos painéis costurados, furos de ventilação bordados e acabamento minimalista sem logotipos. Material aparente de algodão ou mistura sintética com textura fosca.

**Descrição da foto** O produto é um boné de aba curva, predominantemente branco. **Corpo e Estrutura:** * O corpo do boné é estruturado, com uma forma arredondada e abaulada. * É composto por múltiplos painéis costurados, formando uma estrutura clássica. As costuras que unem os painéis são visíveis e seguem a curvatura da peça. * No topo, há um pequeno botão ou remate central, também branco, que cobre o ponto de encontro dos painéis. * Em cada painel frontal, observa-se um pequeno furo de ventilação, circular e bordado, posicionado acima da linha da aba. **Aba (Bordado):** * A aba é curva e projetada para frente. * A parte superior da aba é branca, combinando com o corpo do boné. * A borda inferior da aba é destacada por uma fina linha de costura ou viés de cor azul-marinho (ou preto muito escuro), que segue todo o contorno curvo da aba. * A parte inferior da aba, visível na extremidade, parece ser da mesma cor branca do restante, mas com uma textura ligeiramente diferente, possivelmente um forro ou acabamento interno. **Material e Acabamento:** * O material aparente é um tecido de trama visível, semelhante a algodão ou uma mistura sintética, com um acabamento fosco e levemente texturizado. * Não há logotipos, inscrições ou outros adornos visíveis na superfície frontal ou lateral do boné. * O acabamento geral é limpo e minimalista, com costuras bem definidas. **Posição e Visibilidade:** * O boné está posicionado de perfil, mostrando claramente a lateral esquerda e a aba. * A parte traseira e a faixa de ajuste (se houver) não são visíveis nesta perspectiva. * A imagem inferior, que é um close-up, confirma os detalhes da aba, a linha azul-marinho na borda e a textura do tecido branco.

**Tipo usado no filtro** `gorra`

| Posição | Produto | Descrição no catálogo | Preço a partir de (€) | Similaridade | Foto |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | 6 Panel Mesh Cap `MB6246` | Elegante gorra de 6 paneles hecha de malla suave 6 líneas de costura decorativas en la visera Paneles frontales laminados 6 orificios de ventilación bordados Agradable de llevar gracias a la banda de rizo de secado rápido Ajuste de tamaño mediante un cierre tipo \'click &amp; snap\' | 4,950 | 0,632 | <a href="https://images-folder.com/daiber/artfarbe/60875/MB6246_black_black.png"><img src="https://images-folder.com/daiber/artfarbe/60875/MB6246_black_black.png" alt="Foto do produto" width="105"></a> |
| 2 | Sunshine `MFP31` | gorra de seis paneles de algodón, peso ligero, orificios de ventilación bordados, talla ajustable con cierre de velcro, etiqueta desprendible, La etiqueta del producto cambia. Los productos con etiqueta y variante LABEL FREE pueden aparecer en un mismo envío. Tal ocurrencia no será considerada como motivo de queja. | 1,350 | 0,550 | <a href="https://images-folder.com/malfini/p31_00_c~w400.png"><img src="https://images-folder.com/malfini/p31_00_c~w400.png" alt="Foto do produto" width="105"></a> |
| 3 | 6 Panel Micro-Edge Sports Cap `MB6156` | Gorra deportiva de 6 paneles fabricada en microfibra para todas las condiciones climáticas. Repelente al viento y al agua. Transpirable Ribetes en contraste alrededor de la gorra 4 inserciones de malla para ventilación. perfil bajo Banda para el sudor de rizo de secado rápido Nuevo cierre de gancho y bucle. | 4,200 | 0,522 | <a href="https://images-folder.com/daiber/artfarbe/36912/MB6156_black_light-grey.png"><img src="https://images-folder.com/daiber/artfarbe/36912/MB6156_black_light-grey.png" alt="Foto do produto" width="105"></a> |
| 4 | FRANKFURT `JY58` | Frankfurt es una bolsa de correa de hombro con una larga y suave correa de carga y un gran compartimento principal, hecho de 100% OEKO-TEX® certificado PP de material no tejido. Ideal para viajes de negocios espontáneos, ferias y eventos, sirve como un medio de publicidad perfecto para expositores, academias y organizadores de conferencias. El bolsillo de hombro barato ofrece, además de facilitar, también características prácticas como cierres de velcro y un soporte de pluma de 6 veces. | 1,760 | 0,284 | <a href="https://images-folder.com/joytex/58_Frankfurt.png"><img src="https://images-folder.com/joytex/58_Frankfurt.png" alt="Foto do produto" width="105"></a> |

## Caso 05

**Calça para dança e metrô**

<img src="../dados/exemplos/Cal%C3%A7a1.png" alt="Calça1.png" width="150">

**Foto enviada** [Calça1.png](../dados/exemplos/Cal%C3%A7a1.png)

**Descrição enviada** Quero uma calça confortável para me alongar antes da aula de dança e voltar de metrô. Preciso de um cós que fique firme e de um bolso para guardar a chave.

**Preço máximo** € 19,90

**Resultado esperado** Pelo menos uma calça esportiva ou jogger com cós elástico ou ajustável e bolso.

**Descrição gerada pelo Qwen** Calça de corte reto para alongamento e deslocamento urbano, com tecido liso de toque macio, possivelmente material esportivo ou de malha. Deve possuir cintura elástica larga com cordão de ajuste para fixação firme e bolso lateral com zíper para armazenamento de pequenos itens.

**Descrição da foto** O produto é uma calça de corte reto, na cor preta, com aparência de tecido liso e de toque macio, possivelmente um material esportivo ou de malha. **Detalhes visíveis:** * **Cintura:** A cintura é elástica e larga, projetada para um ajuste confortável. No centro frontal, há um cordão de ajuste fino, também preto, que forma um laço. * **Bolsos:** Na parte lateral da perna esquerda (à direita na imagem), é visível um bolso vertical com zíper. O puxador do zíper é metálico e de cor prateada, contrastando com o tecido preto. * **Corte e Acabamento:** A calça possui um caimento reto e ajustado ao corpo, sem ser justo. As barras das pernas são retas e simples, sem punhos ou recortes adicionais. * **Textura e Padrão:** O tecido apresenta uma textura uniforme e lisa, sem nenhum padrão, estampa ou logotipo visível. O acabamento geral é limpo e minimalista.

**Tipo usado no filtro** `pantalón`

| Posição | Produto | Descrição no catálogo | Preço a partir de (€) | Similaridade | Foto |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | Two in one `MF604` | 2 en 1 - falda con pantalón corto cosido, tejido elástico para una mejor estabilidad dimensional, ideal para actividades deportivas y de ocio, corte corto en forma de "A", cinturilla elástica ancha, ajustable con cordón, puede encontrar el color final 39 en el n.º de producto. 6X4 en la sección OUTLET | 6,838 | 0,501 | <a href="https://images-folder.com/malfini/604_00_c~w400.png"><img src="https://images-folder.com/malfini/604_00_c~w400.png" alt="Foto do produto" width="105"></a> |

## Caso 06

**Mala para uma viagem de trem**

<img src="../dados/exemplos/Mala1.jpg" alt="Mala1.jpg" width="150">

**Foto enviada** [Mala1.jpg](../dados/exemplos/Mala1.jpg)

**Descrição enviada** Vou viajar de trem por dois dias. Quero uma mala fácil de puxar pelo corredor e com um bolso externo para pegar o bilhete e o carregador sem abrir o compartimento das roupas.

**Preço máximo** € 49,40

**Resultado esperado** Pelo menos uma mala ou bolsa de viagem com rodas e bolso externo.

**Descrição gerada pelo Qwen** Mala de viagem tipo trolley vertical, com alça telescópica para fácil manuseio em corredores e bolso externo para acesso rápido a itens como bilhete e carregador. Corpo em tecido com textura visível, laterais e base com painéis rígidos para reforço estrutural, alça de mão superior e alças laterais verticais. Acabamento funcional e robusto, focado em durabilidade.

**Descrição da foto** O produto é uma mala de viagem tipo trolley, de formato vertical e arredondado, predominantemente na cor preta. O corpo principal é confeccionado em tecido com textura visível, enquanto as laterais e a base apresentam painéis de material liso e mais rígido, possivelmente para reforço estrutural. Na parte superior, há uma alça de mão fixa, feita de tecido preto, e um sistema de alça telescópica metálica, também preta, que se estende para cima, terminando em um punho ergonômico. Na lateral da mala, são visíveis duas alças de transporte verticais, costuradas ao tecido, com detalhes reflexivos ou de acabamento claro nas extremidades superiores. A base da mala é reforçada com painéis de material liso, e é possível observar pequenos pés ou apoios na parte inferior, projetados para proteger a base quando a mala está em pé. As costuras são aparentes e reforçadas, especialmente nas junções entre os diferentes materiais. Não há inscrições legíveis ou logotipos visíveis nas partes mostradas. O acabamento geral é funcional e robusto, com foco em durabilidade e praticidade para transporte.

**Tipo usado no filtro** `maleta`

**Saída** Nenhum produto encontrado dentro do preço máximo para esse tipo de produto.

## Caso 07

**Mochila para levar notebook ao coworking**

<img src="../dados/exemplos/Mochila1.jpg" alt="Mochila1.jpg" width="150">

**Foto enviada** [Mochila1.jpg](../dados/exemplos/Mochila1.jpg)

**Descrição enviada** No trajeto até o coworking, quero uma mochila compacta que proteja o notebook num compartimento acolchoado e deixe o cartão do metrô à mão.

**Preço máximo** € 22,60

**Resultado esperado** Pelo menos uma mochila com compartimento acolchoado para notebook e bolso externo de fácil acesso.

**Descrição gerada pelo Qwen** Mochila compacta para transporte de notebook, com compartimento acolchoado para proteger o dispositivo e bolso frontal acessível para guardar cartão de metrô. Formato retangular com cantos arredondados, confeccionada em tecido sintético com textura de trama visível e acabamento fosco. Possui alça de mão curta trançada no topo e alça de ombro larga na lateral, conectada a um painel interno possivelmente acolchoado. Inclui bolso vertical na face frontal com fecho de zíper e puxador de tecido.

**Descrição da foto** O produto é uma mochila de formato retangular com cantos arredondados, confeccionada em tecido sintético com textura de trama visível e acabamento fosco. A cor predominante é o azul-marinho, que cobre a maior parte do corpo, enquanto faixas horizontais de cor vermelha vibrante se localizam na parte superior e na base da mochila. Na parte superior, há uma alça de mão curta, feita de fita de tecido azul-marinho trançado, costurada firmemente ao topo. Na lateral direita, é visível uma alça de ombro larga, também em tecido azul-marinho, que se conecta a um painel interno de cor preta, possivelmente acolchoado, que segue a curvatura da lateral. Na face frontal, há um bolso vertical com fecho de zíper preto. O zíper possui um puxador de tecido preto em forma de laço, com um pequeno anel metálico prateado na extremidade superior. A costura que delimita o bolso é reta e segue a linha do zíper. As imagens ampliadas confirmam a textura do tecido, mostrando uma trama fina e uniforme. A costura entre as faixas vermelhas e azuis é limpa e precisa. A alça de mão, vista de perto, revela a estrutura trançada da fita. A lateral preta apresenta uma superfície lisa e levemente brilhante, contrastando com o tecido principal. Não há inscrições, logotipos ou outros acessórios visíveis nas partes mostradas.

**Tipo usado no filtro** `mochila`

| Posição | Produto | Descrição no catálogo | Preço a partir de (€) | Similaridade | Foto |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | HALFAR® notebook backpack URBAN `1813058` | mochila para portátil joven con corte geométrico y moderno; combinación de tejido melange y cuero artificial aterciopelado; compartimento principal con compartimento acolchado para portátil; bolsa frontal con cremallera y dos bolsillos planos; cremalleras bidireccionales; correas acolchadas para los hombros y la espalda | 17,570 | 0,609 | <a href="https://images-folder.com/halfar/1813058-54.jpg"><img src="https://images-folder.com/halfar/1813058-54.jpg" alt="Foto do produto" width="105"></a> |
| 2 | HALFAR® backpack METRO `1819202` | atractiva mochila de ocio con cierre enrollable, hebilla metálica de primera calidad y asas cosidas; expansión de volumen; compartimento principal con compartimento acolchado para equipo; gran bolsillo frontal con cremallera; dos bolsillos laterales; gran compartimento lateral con cremallera en la parte trasera; sistema de transporte bien acolchado | 14,994 | 0,601 | <a href="https://images-folder.com/halfar/1819202-1.jpg"><img src="https://images-folder.com/halfar/1819202-1.jpg" alt="Foto do produto" width="105"></a> |
| 3 | HALFAR® notebook backpack DAILY `1818016` | Encantadora mochila de forma rectangular; material superior de RPET; espacioso compartimento principal con cremallera de 2 vías; compartimento acolchado para portátil; compartimento plano en el interior; hebillas laterales para una apertura cómoda; se pueden conectar hebillas a presión para formar un asa; gran bolsillo frontal con cremallera; dos compartimentos laterales, p.e. para botellas de agua; sistema de transporte acolchado; asas con puños con botones a presión | 17,241 | 0,599 | <a href="https://images-folder.com/halfar/1818016-1.jpg"><img src="https://images-folder.com/halfar/1818016-1.jpg" alt="Foto do produto" width="105"></a> |
| 4 | HALFAR® notebook backpack STAGE `1816089` | mochila moderna con rayas en contraste; Transportista HFL para su logotipo; gran compartimento principal con cremallera bidireccional; compartimento acolchado para portátil; bolsillos; bucles para bolígrafos; gran bolsillo frontal con cremallera, espalda y tirantes acolchados; asas con puños con botones a presión | 14,021 | 0,596 | <a href="https://images-folder.com/halfar/1816089-1.jpg"><img src="https://images-folder.com/halfar/1816089-1.jpg" alt="Foto do produto" width="105"></a> |
| 5 | HALFAR® notebook backpack FASHION `1812198` | mochila antivuelco con innovador sistema de cierre; compartimento principal grande con bolsillo colgante con cremallera; compartimento acolchado para portátil; 2 bolsillos delanteros con cremallera; espalda y correas acolchadas; manejar | 16,163 | 0,584 | <a href="https://images-folder.com/halfar/1812198-722.jpg"><img src="https://images-folder.com/halfar/1812198-722.jpg" alt="Foto do produto" width="105"></a> |

## Caso 08

**Mochila para caminhada**

<img src="../dados/exemplos/Mochila2.jpg" alt="Mochila2.jpg" width="150">

**Foto enviada** [Mochila2.jpg](../dados/exemplos/Mochila2.jpg)

**Descrição enviada** Vou fazer uma caminhada de um dia e levar uma garrafa e um casaco dobrado. Quero alças confortáveis e um jeito de pegar a garrafa sem abrir o compartimento principal.

**Preço máximo** € 31,20

**Resultado esperado** Pelo menos uma mochila com alças acolchoadas ou anatômicas e bolso externo adequado para uma garrafa.

**Descrição gerada pelo Qwen** Mochila para caminhada de um dia, com alças acolchoadas para conforto e bolsos laterais em malha para acesso rápido à garrafa sem abrir o compartimento principal, formato retangular com cantos arredondados, tecido sintético com textura de trama visível, abertura principal com zíper de dois puxadores, bolso externo frontal superior com zíper, painel central com três faixas horizontais costuradas e base reforçada.

**Descrição da foto** Trata-se de uma mochila de formato retangular com cantos arredondados, confeccionada em tecido sintético de cor preta, com textura de trama visível e acabamento levemente fosco. **Detalhes visíveis (de cima para baixo):** * **Parte Superior:** No topo, há uma alça de mão acolchoada, preta, fixada ao corpo da mochila por duas bases de tecido. Logo abaixo da alça, localiza-se a abertura principal, protegida por um zíper com dois puxadores metálicos de cor prateada, em formato de gota ou lágrima. * **Frente:** A face frontal apresenta um bolso externo superior, também com zíper e dois puxadores metálicos prateados idênticos aos do compartimento principal. Abaixo deste bolso, destaca-se um painel central de tecido liso, que se projeta levemente para frente, contendo três faixas horizontais marcadas por costuras em fio de cor clara (branco ou cinza claro). * **Laterais:** Em ambos os lados da mochila, são visíveis bolsos laterais construídos em material de malha (tela) preta, de estrutura aberta e flexível. * **Base:** A parte inferior da mochila é reforçada com costuras que seguem a curvatura do fundo, conferindo estabilidade à peça. As imagens de detalhe confirmam a textura do tecido principal, o brilho metálico dos puxadores dos zíperes e a estrutura da malha dos bolsos laterais.

**Tipo usado no filtro** `Mochila`

| Posição | Produto | Descrição no catálogo | Preço a partir de (€) | Similaridade | Foto |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | HALFAR® rain cover REFLEX `1816512` | Innovadora funda impermeable para mochilas, tamaño universal, ajustable individualmente gracias a cordón elástico con tope; ideal para mochilas con un volumen de embalaje de hasta 26 litros; fijación longitudinal y transversal para una sujeción segura; amarillo neón con rayas reflectantes; Se pliega y se puede guardar para ahorrar espacio. *no EPP | 3,689 | 0,629 | <a href="https://images-folder.com/halfar/1816512-32.jpg"><img src="https://images-folder.com/halfar/1816512-32.jpg" alt="Foto do produto" width="105"></a> |
| 2 | HALFAR® multi bag CRAFT `1814006` | cómoda bolsa de viaje deportiva con función de mochila; espacioso compartimento principal con cremallera de 2 vías; compartimento grande con solapa lateral/cubierta con cremallera de 2 vías y compartimento plano adicional con cremallera; asas laterales con puños de agarre; correa para el hombro desmontable y de longitud ajustable con hombrera cosida; correas de mochila ocultas, acolchadas y de longitud ajustable; manejar | 23,730 | 0,590 | <a href="https://images-folder.com/halfar/1814006-638.jpg"><img src="https://images-folder.com/halfar/1814006-638.jpg" alt="Foto do produto" width="105"></a> |
| 3 | HALFAR® monostrap TREND `1816080` | mochila moderna de una sola correa; compartimento principal con cremallera bidireccional; bolsa plana en el interior; compartimento con cremallera en la espalda; correa para el hombro acolchada y ajustable que se puede usar a ambos lados; bucle de transporte | 4,613 | 0,589 | <a href="https://images-folder.com/halfar/X1816080-3.webp"><img src="https://images-folder.com/halfar/X1816080-3.webp" alt="Foto do produto" width="105"></a> |
| 4 | HALFAR® combi bag ATTENTION `1812199` | cómodo bolso/mochila de negocios con detalles sofisticados; compartimento principal grande y acolchado con soporte para portátil; montantes inferiores; bolsillo frontal con cremallera y elementos organizadores; bolsa frontal plana; 2 asas acolchadas; correa para el hombro extraíble y ajustable; correas de mochila retráctiles y acolchadas; correa de pecho ajustable en altura | 24,024 | 0,587 | <a href="https://images-folder.com/halfar/1812199-722.jpg"><img src="https://images-folder.com/halfar/1812199-722.jpg" alt="Foto do produto" width="105"></a> |
| 5 | Easygo `MF922` | Mochila de tejido de algodón de peso medio, cierre con cordón, 2 cordones de poliéster en color concha, refuerzo de las esquinas con doble material y anillas metálicas, bolsillo interior con cremallera de 20 x 23 cm, dimensiones de la mochila 47 x 37 cm | 2,487 | 0,585 | <a href="https://images-folder.com/malfini/922_00_c~w400.png"><img src="https://images-folder.com/malfini/922_00_c~w400.png" alt="Foto do produto" width="105"></a> |

## Caso 09

**Polo para a equipe de um café**

<img src="../dados/exemplos/Polo1.png" alt="Polo1.png" width="150">

**Foto enviada** [Polo1.png](../dados/exemplos/Polo1.png)

**Descrição enviada** Preciso de uma polo para a equipe de um café num evento ao ar livre. Prefiro manga curta e um tecido que respire ou seque rápido entre os turnos.

**Preço máximo** € 10,50

**Resultado esperado** Pelo menos uma polo de manga curta com indicação de tecido respirável, funcional para esporte ou de secagem rápida.

**Descrição gerada pelo Qwen** Camisa polo de manga curta para equipe de café em evento ao ar livre, com tecido respirável ou de secagem rápida, textura de malha com padrão de listras verticais finas e discretas, colarinho polo com abertura de três botões, faixa horizontal branca sobre os ombros delimitada por fina linha vermelha, punhos em ribana e barra inferior reta sem bolsos ou logotipos.

**Descrição da foto** O produto é uma camisa polo de manga curta, predominantemente azul. O tecido apresenta uma textura de malha com um padrão de listras verticais finas e discretas, visível em todo o corpo da peça. **Colarinho e Gola:** * O colarinho é do tipo polo, com a parte externa na cor azul, combinando com o corpo da camisa. * A parte interna do colarinho é branca. * Nas bordas laterais do colarinho, há uma faixa branca com uma fina linha vermelha no centro. * A gola possui uma abertura com três botões azuis, que parecem ser do mesmo material da camisa. * Na parte interna do pescoço, é visível uma etiqueta de tecido, de cor escura (preta ou cinza-escuro), com inscrições brancas que não são totalmente legíveis. **Ombros e Mangas:** * Sobre os ombros, há uma faixa horizontal branca que se estende da costura do ombro até a parte superior da manga. Esta faixa é delimitada por uma fina linha vermelha na borda inferior. * As mangas são curtas e terminam em um punho com acabamento em ribana (ou canelado) na mesma cor azul do corpo da camisa. **Corpo e Acabamento:** * O corpo da camisa é reto e de comprimento padrão. * A barra inferior é reta e possui um acabamento simples, com uma costura visível. * Não há bolsos, logotipos ou outros detalhes visíveis na frente do corpo da camisa.

**Tipo usado no filtro** `polo`

| Posição | Produto | Descrição no catálogo | Preço a partir de (€) | Similaridade | Foto |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | Ladies\' Active Polo `JN719` | Camiseta de poliéster funcional para promoción, deportes y ocio Respirable, humectante y de secado rápido cuello de polo afilado, cinta de cuello, tono de botones en tono Tear off!®-label JN719: 5 botones, ligeramente cinturados JN720: 3 botones | 6,300 | 0,556 | <a href="https://images-folder.com/daiber/artfarbe/43158/JN719_acid-yellow.png"><img src="https://images-folder.com/daiber/artfarbe/43158/JN719_acid-yellow.png" alt="Foto do produto" width="105"></a> |
| 2 | Men\'s Active Polo `JN720` | Camiseta de poliéster funcional para promoción, deportes y ocio Respirable, humectante y de secado rápido cuello de polo afilado, cinta de cuello, tono de botones en tono Tear off!®-label JN719: 5 botones, ligeramente cinturados JN720: 3 botones | 6,300 | 0,550 | <a href="https://images-folder.com/daiber/artfarbe/43083/JN720_acid-yellow.png"><img src="https://images-folder.com/daiber/artfarbe/43083/JN720_acid-yellow.png" alt="Foto do produto" width="105"></a> |
| 3 | Hanger RIMECK `MFH08` | Percha clásica de madera para camisetas, polos, sudaderas y chaquetas. Durable y práctico. | 4,375 | 0,545 | [Foto indisponível (HTTP 403)](https://images-folder.com/malfini/h08_01_c~w400.png) |
| 4 | Men\'s Polo `JN1304` | Polo clásico con cuello y puños en contraste en piqué de algodón peinado ring-spun Cuello y puños de polo de punto. Aberturas laterales y cinta en el cuello en color de contraste. JN1303: 5 botones, entallado JN1304: 4 botones | 9,850 | 0,529 | <a href="https://images-folder.com/daiber/artfarbe/60951/JN1304_black_anthracite-melange.png"><img src="https://images-folder.com/daiber/artfarbe/60951/JN1304_black_anthracite-melange.png" alt="Foto do produto" width="105"></a> |
| 5 | Ladies\' Polo `JN1303` | Polo clásico con cuello y puños en contraste en piqué de algodón peinado ring-spun Cuello y puños de polo de punto. Aberturas laterales y cinta en el cuello en color de contraste. JN1303: 5 botones, entallado JN1304: 4 botones | 9,850 | 0,527 | <a href="https://images-folder.com/daiber/artfarbe/60952/JN1303_black_anthracite-melange.png"><img src="https://images-folder.com/daiber/artfarbe/60952/JN1303_black_anthracite-melange.png" alt="Foto do produto" width="105"></a> |

## Caso 10

**Touca para festival de inverno**

<img src="../dados/exemplos/Touca1.png" alt="Touca1.png" width="150">

**Foto enviada** [Touca1.png](../dados/exemplos/Touca1.png)

**Descrição enviada** Para um festival de inverno, quero uma touca de tricô que cubra as orelhas quando venta.

**Preço máximo** € 7,50

**Resultado esperado** Pelo menos uma touca de tricô para o frio, de preferência com pompom e barra dobrada como na foto.

**Descrição gerada pelo Qwen** Touca de tricô para proteção contra o vento e frio, com formato cônico e arredondado, aba dobrada na parte inferior e pompom volumoso no topo. Textura de tricô grossa e proeminente, com design de listras horizontais e transições irregulares entre as cores. A etiqueta lateral é descrita como aparente.

**Descrição da foto** O produto é um gorro de lã tricotado, de formato cônico e arredondado, com uma abas dobrada na parte inferior. O gorro apresenta um design de listras horizontais em três cores: a base, que corresponde à aba, é de um azul royal intenso; a faixa do meio é de um verde-água vibrante; e a parte superior, que se estende até a base do pompom, é branca. A textura do tricô é grossa e proeminente, com pontos que criam uma superfície tridimensional e aconchegante. As transições entre as cores são feitas de forma irregular, com o fio de uma cor se sobrepondo levemente à outra, criando um efeito de borda ondulada e artesanal. No topo do gorro, há um pompom volumoso e felpudo. O pompom é multicolorido, composto por fios das mesmas cores do gorro (azul, verde e branco), entrelaçados de forma aleatória, o que lhe confere um aspecto fofo e texturizado. Na lateral direita da aba azul, é visível uma pequena etiqueta retangular preta, costurada ao tecido. A etiqueta possui uma inscrição em letras brancas, que parece ser o nome da marca, embora não seja totalmente legível. O acabamento geral do produto é o de um item de malha, com uma aparência macia e quente.

**Tipo usado no filtro** `gorro`

| Posição | Produto | Descrição no catálogo | Preço a partir de (€) | Similaridade | Foto |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | Knitted Hat `MB7102` | gorro afilado en el patrón de costilla clásico Agradable de usar gracias a la banda de polar en el interior Color negro también disponible sin rayas contrastantes | 3,750 | 0,573 | <a href="https://images-folder.com/daiber/artfarbe/41846/MB7102_black_black.png"><img src="https://images-folder.com/daiber/artfarbe/41846/MB7102_black_black.png" alt="Foto do produto" width="105"></a> |
| 2 | Practic `MF519` | 2 en 1 - gorro y bufanda, tejido aislante, ajustable mediante cordón en 01 color en un lado, costuras decorativas, acabado antipilling en el lado exterior | 1,975 | 0,552 | <a href="https://images-folder.com/malfini/519_00_c~w400.png"><img src="https://images-folder.com/malfini/519_00_c~w400.png" alt="Foto do produto" width="105"></a> |
| 3 | Melange Gloves Basic `MB7980` | Elegantes guantes de punto confeccionados con hilos jaspeados en punto jersey con puños de dos capas Puños con moderno diseño acanalado. Disponible como conjunto con bufanda y gorro. | 5,650 | 0,531 | <a href="https://images-folder.com/daiber/artfarbe/40446/MB7980_black.png"><img src="https://images-folder.com/daiber/artfarbe/40446/MB7980_black.png" alt="Foto do produto" width="105"></a> |
| 4 | HV Practic `MF5V9` | 2 en 1 - gorro y bufanda, tejido aislante fluorescente, ajustable mediante cordón en 01 color en un lado, acabado antipilling en el lado exterior | 2,550 | 0,508 | <a href="https://images-folder.com/malfini/5v9_97_c~w400.png"><img src="https://images-folder.com/malfini/5v9_97_c~w400.png" alt="Foto do produto" width="105"></a> |
| 5 | Rib-Beanie `MB503` | Tight-fitting gorro de punto con borde acanalado Tamaño: S/M | 2,700 | 0,471 | <a href="https://images-folder.com/daiber/artfarbe/36643/MB503_black.png"><img src="https://images-folder.com/daiber/artfarbe/36643/MB503_black.png" alt="Foto do produto" width="105"></a> |
