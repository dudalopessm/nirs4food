# Seleção de tarefas: pacote de cereais

Atualizado em 27/11/2026 com o retorno do orientador e em 28/11/2026 com a volta da umidade do Trigo Perten ao benchmark (decisão I10 de `decisoes-implementacao-tarefas-sylvio.md`). As decisões sobre o DON estão em `decisoes-don.md` e as da proteína em `decisoes-grainit-perten.md`.

## Bases e tarefas

Seis bases entram no leave-one-base-out. As três sêmolas contam como uma base só, porque vêm da mesma planilha, do mesmo instrumento e do mesmo experimento.

| Base | Regressão | Classificação |
|---|---|---|
| Cevada Grainit | umidade, proteína | — |
| Trigo Grainit | umidade, proteína | — |
| Cevada Perten | umidade, proteína | — |
| Trigo Perten | umidade, proteína | trigo duro × comum (Espanha 2007: 22 duro, 35 comum)¹ |
| Trigo DON | DON (Box-Cox) | DON ≥ 1000 µg/kg |
| Sêmolas | — | nível de adição de fibra (0 / 3,5 / 7%) |

¹ O tipo de trigo muda o limite legal de DON: 1000 µg/kg para grãos não processados em geral e 1500 µg/kg para trigo duro (Regulamento (UE) 2024/1022, itens 1.4.1 e 1.4.2).

- **Regressão:** 5 bases. Ajuste em 4, teste em 1. Métricas: MAE, RMSE e R², como na contextualização.
- **Classificação:** 3 bases (Trigo Perten, Trigo DON e Sêmolas). Ajuste em 2, teste em 1.

## O que mudou em relação à versão anterior

- **País saiu de todas as bases.** O orientador tirou país do benchmark principal. Na Perten, o país pode ser o local de cultivo ou o de aquisição do espectro, então não é origem confirmada.
- **Fibra virou classificação.** São só três níveis. O alvo se chama "nível de adição de fibra", e 0% significa sem fibra adicionada, não ausência de fibra natural. O resumo original do experimento descreve três sêmolas e dez fibras adicionadas a 3,5% e 7% (Unicamp, 2018: https://sistemas-prp.unicamp.br/inscricao-congresso/resumos/2018P13660A28388O4802.pdf).
- **DON ganhou regressão**, com transformação Box-Cox e λ estimado no treino (Box & Cox, 1964, J. R. Stat. Soc. B 26(2):211–252, doi:10.1111/j.2517-6161.1964.tb00553.x), e usa o espectro do grão moído. Ver `decisoes-don.md`.

## Critérios

Uma tarefa entra no benchmark principal se passar nos critérios 1 a 5 e não estiver na lista do critério 6. A regra vale igual para teste e para ajuste fino.

1. **Aderência ao objetivo.** Regressão de composição ou de contaminante. Classificação de DON, de autenticidade do trigo ou de adição de fibra.
2. **Rótulo confiável.** Conferido nas planilhas originais, em tabelas cruzadas dos metadados e numa busca por espectros idênticos.
3. **Pelo menos 5 amostras por classe** (contadas por grupo quando o split é agrupado). É o mínimo para que cada um dos 5 folds de teste da CV estratificada tenha ao menos um exemplo de cada classe, o que é necessário porque as métricas são calculadas por fold. Exceção: nas sêmolas, a classe 0% tem 3 grupos. Ali as métricas são agregadas sobre as predições fora-do-fold (ver "Cuidados no split"), e basta que a classe esteja em todos os folds de treino, o que vale com 3 grupos e 5 folds.
4. **Sem redundância.** O DON intacto e o moído são as mesmas 408 amostras e contam como uma tarefa.
5. **Uma base por tarefa.** Assim a base inteira pode ficar de fora no teste.
6. **Fora do benchmark principal por orientação.** Ano, espectrômetro, espécie, preparo, marca e país saem do benchmark principal (decisão do orientador, 26/11/2026). A umidade do Trigo Perten fica no benchmark: a mensagem do orientador não a cita, e a exclusão tinha sido atribuída a ele por engano (I10). Os rótulos ficam para as análises de generalização. Não há limiar de saturação. Para essas tarefas, e também para a umidade do Trigo Perten, reporto como descrição a medida N3 na classificação e a S3 na regressão (erro do 1-NN em leave-one-out), calculada excluindo a própria amostra e todas as suas repetições (ação 4).

## Cuidados no split

- **Trigo DON:** agrupar por amostra física, porque intacto e moído são as mesmas amostras.
- **Sêmolas:** agrupar por bloco. Cada bloco é uma formulação (marca × fibra × nível) com 20 espectros. São 63 blocos: 21 por marca, sendo 1 sem fibra e 20 com fibra (10 fibras × 2 níveis). Os 20 espectros de um bloco vêm da mesma formulação e não são independentes entre si, então ficam sempre do mesmo lado do split. Isso segue a recomendação de usar CV em blocos sempre que há dependência entre observações, mesmo quando ela não aparece nos resíduos (Roberts et al., 2017, Ecography 40(8):913–929, doi:10.1111/ecog.02881).
- **Classe 0% nas sêmolas:** com o agrupamento, ela tem só 3 grupos (um por marca), contra 30 em cada nível com fibra. As sêmolas usam os mesmos 5 folds agrupados das outras tarefas, mas a balanced accuracy, o macro-F1 e o recall por classe são calculados sobre as predições fora-do-fold juntas, e não fold a fold. Assim os 3 grupos entram no cálculo mesmo quando um fold fica sem nenhum. Forman & Scholz (2010, SIGKDD Explor. 12(1):49–57, doi:10.1145/1882471.1882479) mostram que, com desbalanceamento e folds sem positivos, somar os acertos e erros de todos os folds é o único cálculo sem viés entre os que testaram, e a média por fold é viesada. A limitação vai declarada no texto.

## Esquema de avaliação

Decidido em 27/11/2026.

- **Teste externo:** leave-one-base-out. A base deixada de fora é o teste e nunca entra na seleção de modelo nem no pré-processamento.
- **Seleção de modelo:** CV estratificada e agrupada com 5 folds, feita nas bases de calibração juntas. Os grupos seguem "Cuidados no split", e as repetições nunca ficam dos dois lados. A estratificação é pela classe na classificação. Hiperparâmetros, pré-processamento, λ da Box-Cox e número de épocas do ajuste fino são escolhidos só aí. Depois, o modelo é reajustado em toda a calibração e avaliado uma única vez na base de teste.
- **Sem SPXY nem partições originais.** O SPXY (Galvão et al., 2005, Talanta 67:736–740) foi feito para alvo contínuo. Ele não estratifica por classe e escolhe amostra por amostra, então separaria as repetições. Como o teste externo já é a base inteira deixada de fora, uma partição dentro da base não é necessária.
- **Por que juntar as bases na CV, em vez de usar leave-one-base-out também por dentro:** Gulrajani & Lopez-Paz (2021, *In Search of Lost Domain Generalization*, ICLR; arXiv:2007.01434) comparam três formas de seleção de modelo em generalização de domínio: validação nos domínios de treino (validação de cada domínio de treino juntada), leave-one-domain-out e oráculo no domínio de teste. A validação nos domínios de treino superou o leave-one-domain-out em vários datasets e algoritmos (seção 5.1, "Claim 3", e Tabela 3). Os autores ressalvam que isso não prova que seja a forma certa de ajustar hiperparâmetros. Além disso, na classificação só restam 2 bases de calibração, o que daria uma CV interna de 2 folds.

## O que precisa ser feito no código

Nada disso foi executado ainda. Os dados estão em `src/fine-tuning/data/`:

- `raw/NIRS4FoodPFN_Cereal_Pilot/`: o pacote original do Sylvio. É a fonte de verdade e não deve ser alterado. O `README.md` dele explica o formato.
  - `datasets/`: uma pasta por base, com `samples.csv` (metadados e alvos) e os espectros.
  - `tasks/`: as tarefas já montadas pelo pacote, com o recorte 950–1650 nm.
  - `metadata/`: catálogos de tarefas, rótulos por amostra e alvos de regressão.
  - `provenance/originals/`: as planilhas originais.

Correspondência entre base e pasta em `raw/.../datasets/`:

| Base | Pasta |
|---|---|
| Cevada Grainit | `sensaifood_grainit_barley` |
| Trigo Grainit | `sensaifood_grainit_wheat` |
| Cevada Perten | `sensaifood_perten_barley` |
| Trigo Perten | `sensaifood_perten_wheat` |
| Trigo DON | `wheat_don_intact_milled` |
| Sêmolas | `dados_nir_farinha_renata`, `dados_nir_farinha_sm`, `dados_nir_farinha_venturelli` |

| # | Ação | Por quê |
|---|---|---|
| 0 | Recriar as regressões de umidade e proteína das bases Grainit e Perten, inclusive a umidade do Trigo Perten (I10) | São as tarefas de regressão do benchmark. |
| 1 | Criar a tarefa de nível de fibra das sêmolas. O rótulo sai do ID das amostras (ex.: `R_Q80_35_1` = 3,5%) e o grupo é o bloco de 20 espectros | Ainda não existe. |
| 2 | Criar a tarefa duro × comum a partir da coluna `Variety` (`Durum` × `Wheat`) do Trigo Perten, só Espanha 2007 | Ainda não existe. |
| 3 | Criar a regressão e a classificação (≥ 1000 µg/kg) do DON a partir do espectro moído e da coluna `Deoxynivalenol`, sem os 4 outliers e com os censurados em 1,95 µg/kg na regressão | Alvos definidos em `decisoes-don.md`. |
| 4 | Calcular, nas tarefas que saem do benchmark, a medida de complexidade N3: a taxa de erro do 1-NN em leave-one-out (Ho & Basu, 2002, IEEE TPAMI 24(3):289–300, doi:10.1109/34.990132; revisão em Lorena et al., 2019, ACM Comput. Surv. 52(5):1–34, doi:10.1145/3347711). Nas tarefas de regressão (o DON com espectro intacto e a umidade do Trigo Perten, que voltou ao benchmark, mas tem a S3 calculada como descrição, I10), usar a medida equivalente S3: o erro quadrático médio do 1-NN, S3 = (1/n) Σ (NN(xᵢ) − yᵢ)² (Lorena et al., 2018, Mach. Learn. 107:209–246, doi:10.1007/s10994-017-5681-1). Ao deixar uma amostra de fora, deixar também todas as suas repetições, como na CV em blocos (Roberts et al., 2017) | Pedido do orientador. Sem excluir as repetições, o vizinho pode ser a própria amostra repetida e o erro fica subestimado. O valor entra só como descrição, sem limiar. |
| 5 | Rodar PLS/PLS-DA no DON dentro de cada ano e na fibra, com o mesmo split agrupado. A tarefa fica se superar o acaso: teste de permutação dos rótulos com 1000 permutações, p = (nº de permutações com desempenho ≥ o real + 1)/1001 < 0,05 (Ojala & Garriga, 2010, JMLR 11:1833–1863; Lindgren et al., 1996, J. Chemom. 10:521–532). Nas sêmolas, permutar o rótulo por bloco, não por espectro: os blocos são trocados inteiros (whole-block exchangeability; Winkler et al., 2014, NeuroImage 92:381–397, doi:10.1016/j.neuroimage.2014.01.060) | Pedido do orientador. A regra foi definida antes de rodar. |
| 6 | Criar, separadas das tarefas do benchmark, as tarefas de ano, espectrômetro, espécie, preparo, marca, país e a versão do DON com espectro intacto (a umidade do Trigo Perten está no benchmark, I10) | Ficam fora do benchmark, mas os rótulos servem para as análises de generalização. |
| 7 | Harmonizar a proteína: base seca e fator 5,6 (ver `decisoes-grainit-perten.md`) | Sem isso, as escalas da Grainit e da Perten não são comparáveis. |

## Detalhes para montar as tarefas

**Formato de saída:** CSV.

**Legenda do ID das sêmolas.** Conferida na aba `Nomenclatura` de `provenance/originals/Dados_NIR_farinha.xlsx`:

| Pedaço do ID | Significado |
|---|---|
| `R`, `SM`, `V` | Marca da farinha (Renata, SM, Venturelli) |
| `SEMOLINA` | Farinha pura, sem fibra adicionada (nível 0%) |
| `Q80`, `QC90`, `QC200`, `WC90`, `WC200`, `S20`, `S50`, `SC150`, `SC200`, `SC750` | Tipo de fibra (10 tipos) |
| `35`, `7` | Nível de fibra: 3,5% e 7% |
| `1` a `20` | Número do espectro dentro do bloco |

Exemplo: `R_Q80_35_2` é farinha Renata com fibra Q80 a 3,5%, espectro 2. O bloco é o ID sem o número final (`R_Q80_35`). Cada marca tem 21 blocos de 20 espectros (420 por marca, 1260 no total). A planilha chama os números de 1 a 20 de "amostras", sem dizer se são preparações separadas ou leituras repetidas da mesma preparação. O agrupamento por bloco não depende disso (ver "Cuidados no split"). A aba `Fibras` (200 espectros de fibra pura, `Q80_P_1` etc.) não entra no pacote nem nas tarefas.

**DON dentro do ano.** O alvo é a mesma classificação DON ≥ 1000 µg/kg, rodada separadamente em cada ano. Contagem no raw (`datasets/wheat_don_intact_milled/samples.csv`, coluna `Deoxynivalenol`, já sem os 4 outliers de `decisoes-don.md`). Os anos não são separados por país: 2021 tem 10 amostras da Áustria e 116 da França.

| Ano | Amostras | ≥ 1000 | < 1000 | Passa no critério 3 (≥ 5 por classe)? |
|---|---|---|---|---|
| 2019 | 10 | 1 | 9 | não |
| 2020 | 9 | 0 | 9 | não |
| 2021 | 126 | 17 | 109 | sim |
| 2022 | 175 | 90 | 85 | sim |
| 2023 | 38 | 5 | 33 | sim |
| 2024 | 46 | 7 | 39 | sim |

O PLS-DA da ação 5 roda em 2021, 2022, 2023 e 2024. 2019 e 2020 ficam de fora pelo critério 3.

**O que o resultado decide.** Leitura da mensagem do orientador ("uma última avaliação com PLS/PLS-DA antes da exclusão definitiva"): o DON dentro do ano e a fibra eram tarefas candidatas à exclusão, por terem sinal perto do acaso. Avaliar dentro do ano tira a confusão entre ano e DON, já que 2022 concentra 90 das 120 amostras acima de 1000. Se o PLS-DA superar o acaso na maioria dos anos avaliados, a classificação do DON fica no benchmark. Se não superar, ela sai de vez. Na fibra vale o mesmo, com uma única avaliação.
