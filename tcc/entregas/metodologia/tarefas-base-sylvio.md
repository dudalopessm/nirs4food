# Seleção de tarefas: pacote de cereais

Atualizado em 27/11/2026 com o retorno do orientador, em 28/11/2026 com a volta da umidade do Trigo Perten ao benchmark (decisão I10 de `decisoes-implementacao-tarefas-sylvio.md`) em 30/11/2026 com os resultados das ações 4 e 5: a classificação DON ≥ 1000 µg/kg saiu do benchmark (decisão I20). Em 01/12/2026 entraram as decisões I23 a I27, vindas da exploração de bases novas: saem os pares com alvos iguais na Grainit e na Perten, a janela 950–1650 nm é descartada (o DON passa a 1100–2499,5 nm e as sêmolas a 901,5–1700,8 nm), e as ações 4 e 5 são refeitas. Em 03/12/2026 entrou o parecer do orientador de 02/12/2026 (I28 a I30): a classificação DON ≥ 1000 µg/kg é encerrada de vez, a grade de pré-processamento passa a seguir Reiter et al. (2026), com "None" permitido, e os baselines ficam definidos. As decisões sobre o DON estão em `decisoes-don.md` e as da proteína em `decisoes-grainit-perten.md`.

## Bases e tarefas

Seis bases entram no leave-one-base-out. As três sêmolas contam como uma base só, porque vêm da mesma planilha, do mesmo instrumento e do mesmo experimento.

| Base | Regressão | Classificação |
|---|---|---|
| Cevada Grainit | umidade, proteína | — |
| Trigo Grainit | umidade, proteína | — |
| Cevada Perten | umidade, proteína | — |
| Trigo Perten | umidade, proteína | trigo duro × comum (Espanha 2007: 22 duro, 35 comum)¹ |
| Trigo DON | DON (Box-Cox) | — (DON ≥ 1000 µg/kg saiu pela ação 5)² |
| Sêmolas | — | nível de adição de fibra (0 / 3,5 / 7%) |

¹ O tipo de trigo muda o limite legal de DON: 1000 µg/kg para grãos não processados em geral e 1500 µg/kg para trigo duro (Regulamento (UE) 2024/1022, itens 1.4.1 e 1.4.2).

² O PLS-DA superou o acaso em 1 dos 4 anos na faixa atual, 1100–2499,5 nm (2 dos 4 na faixa antiga, 950–1650 nm), e a regra fixada antes de rodar pedia 3 (ver "Resultado da ação 5"). A tarefa continua criada, fora do benchmark, em `benchmark_generalizacao/` (decisão I20).

- **Regressão:** 5 bases. Ajuste em 4, teste em 1. Métricas: MAE, RMSE e R², como na contextualização.
- **Classificação:** 2 bases (Trigo Perten e Sêmolas). Ajuste em 1, teste em 1. Antes da ação 5 eram 3 (com o Trigo DON); ver "Pendências para o orientador".

## O que mudou em relação à versão anterior

- **País saiu de todas as bases.** O orientador tirou país do benchmark principal. Na Perten, o país pode ser o local de cultivo ou o de aquisição do espectro, então não é origem confirmada.
- **Fibra virou classificação.** São só três níveis. O alvo se chama "nível de adição de fibra", e 0% significa sem fibra adicionada, não ausência de fibra natural. O resumo original do experimento descreve três sêmolas e dez fibras adicionadas a 3,5% e 7% (Unicamp, 2018: https://sistemas-prp.unicamp.br/inscricao-congresso/resumos/2018P13660A28388O4802.pdf).
- **DON ganhou regressão**, com transformação Box-Cox e λ estimado no treino (Box & Cox, 1964, J. R. Stat. Soc. B 26(2):211–252, doi:10.1111/j.2517-6161.1964.tb00553.x), e usa o espectro do grão moído. Ver `decisoes-don.md`.

## Critérios

Uma tarefa entra no benchmark principal se passar nos critérios 1 a 5 e não estiver na lista do critério 6. A regra vale igual para teste e para ajuste fino.

1. **Aderência ao objetivo.** Regressão de composição ou de contaminante. Classificação de DON, de autenticidade do trigo ou de adição de fibra.
2. **Rótulo confiável.** Conferido nas planilhas originais, em tabelas cruzadas dos metadados e numa busca por espectros idênticos.
3. **Pelo menos 5 amostras por classe** (contadas por grupo quando o split é agrupado). Foi escolhido como o mínimo para que cada um dos 5 folds de teste da CV estratificada tenha ao menos um exemplo de cada classe, o que é necessário porque as métricas são calculadas por fold. Com 3 folds (I31), o mínimo seria 3, mas o critério continua em 5 para não mudar as tarefas já definidas. Exceção: nas sêmolas, a classe 0% tem 3 grupos. Ali as métricas são agregadas sobre as predições fora-do-fold (ver "Cuidados no split"), e basta que a classe esteja em todos os folds de treino, o que vale com 3 grupos e 5 folds.
4. **Sem redundância.** O DON intacto e o moído são as mesmas 408 amostras e contam como uma tarefa.
5. **Uma base por tarefa.** Assim a base inteira pode ficar de fora no teste.
6. **Fora do benchmark principal por orientação.** Ano, espectrômetro, espécie, preparo, marca e país saem do benchmark principal (decisão do orientador, 26/11/2026). A umidade do Trigo Perten fica no benchmark: a mensagem do orientador não a cita, e a exclusão tinha sido atribuída a ele por engano (I10). Os rótulos ficam para as análises de generalização. A classificação DON ≥ 1000 µg/kg saiu depois, pela ação 5 (I20), e recebe o mesmo tratamento. Não há limiar de saturação. Para essas tarefas, e também para a umidade do Trigo Perten, reporto como descrição a medida N3 na classificação e a S3 na regressão (erro do 1-NN em leave-one-out), calculada excluindo a própria amostra e todas as suas repetições (ação 4).

## Cuidados no split

- **Trigo DON:** agrupar por amostra física, porque intacto e moído são as mesmas amostras.
- **Sêmolas:** agrupar por bloco. Cada bloco é uma formulação (marca × fibra × nível) com 20 espectros. São 63 blocos: 21 por marca, sendo 1 sem fibra e 20 com fibra (10 fibras × 2 níveis). Os 20 espectros de um bloco vêm da mesma formulação e não são independentes entre si, então ficam sempre do mesmo lado do split. Isso segue a recomendação de usar CV em blocos sempre que há dependência entre observações, mesmo quando ela não aparece nos resíduos (Roberts et al., 2017, Ecography 40(8):913–929, doi:10.1111/ecog.02881).
- **Classe 0% nas sêmolas:** com o agrupamento, ela tem só 3 grupos (um por marca), contra 30 em cada nível com fibra. As sêmolas usam os mesmos 3 folds agrupados (I31) das outras tarefas, mas a balanced accuracy, o macro-F1 e o recall por classe são calculados sobre as predições fora-do-fold juntas, e não fold a fold. Assim os 3 grupos entram no cálculo mesmo quando um fold fica sem nenhum. Forman & Scholz (2010, SIGKDD Explor. 12(1):49–57, doi:10.1145/1882471.1882479) mostram que, com desbalanceamento e folds sem positivos, somar os acertos e erros de todos os folds é o único cálculo sem viés entre os que testaram, e a média por fold é viesada. A limitação vai declarada no texto.

## Esquema de avaliação

Decidido em 27/11/2026.

- **Teste externo:** leave-one-base-out. A base deixada de fora é o teste e nunca entra na seleção de modelo nem no pré-processamento.
- **Seleção de modelo:** CV estratificada e agrupada com 3 folds, como em Reiter et al. (2026) (I31; eram 5 até 03/12/2026), feita nas bases de calibração juntas. Os grupos seguem "Cuidados no split", e as repetições nunca ficam dos dois lados. A estratificação é pela classe na classificação. Hiperparâmetros, pré-processamento, λ da Box-Cox e número de épocas do ajuste fino são escolhidos só aí. Depois, o modelo é reajustado em toda a calibração e avaliado uma única vez na base de teste.
- **Pré-processamento na seleção de modelo (I29, substitui a I27):** a grade segue a Tabela 1 de Reiter et al. (2026, arXiv:2605.21544), em duas fases, e inclui "None" na correção de sinal. O TabPFN também roda no espectro bruto (TabPFN-Raw). Isso não vale para o PLS-DA de triagem da ação 5 (I18, só centragem) nem para a medida da ação 4.
- **Baselines (I28):** só os modelos e as configurações de Reiter et al. (2026). Nenhum modelo fora do artigo é rodado. Ver `decisoes-implementacao-tarefas-sylvio.md`, I28.
- **Testes estatísticos (I30):** tarefas com menos de 6 bases também podem ser testadas, pelo desempenho global (juntando as tarefas) ou por outros testes, segundo o orientador (02/12/2026). O teste exato fica para depois dos baselines.
- **Sem SPXY nem partições originais.** O SPXY (Galvão et al., 2005, Talanta 67:736–740) foi feito para alvo contínuo. Ele não estratifica por classe e escolhe amostra por amostra, então separaria as repetições. Como o teste externo já é a base inteira deixada de fora, uma partição dentro da base não é necessária.
- **Por que juntar as bases na CV, em vez de usar leave-one-base-out também por dentro:** Gulrajani & Lopez-Paz (2021, *In Search of Lost Domain Generalization*, ICLR; arXiv:2007.01434) comparam três formas de seleção de modelo em generalização de domínio: validação nos domínios de treino (validação de cada domínio de treino juntada), leave-one-domain-out e oráculo no domínio de teste. A validação nos domínios de treino superou o leave-one-domain-out em vários datasets e algoritmos (seção 5.1, "Claim 3", e Tabela 3). Os autores ressalvam que isso não prova que seja a forma certa de ajustar hiperparâmetros. Além disso, na classificação só resta 1 base de calibração (eram 2 antes da saída do DON, I20), o que nem permitiria uma CV leave-one-base-out interna.

## O que precisa ser feito no código

**Situação em 30/11/2026:** todas as ações foram executadas. As ações 0 a 3, 6 e 7 estão no notebook `src/fine-tuning/notebooks/01_criar_tarefas.ipynb`, e as ações 4 e 5 no `02_pls_permutacao_complexidade.ipynb`. Os resultados estão nas seções "Resultado da ação 5" e "Resultado da ação 4", no fim deste arquivo. Os dados estão em `src/fine-tuning/data/`:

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

## Resultado da ação 5 (rodado em 01/12/2026)

Notebook `02_pls_permutacao_complexidade.ipynb`, seções 2.3 a 2.6, com as tarefas das decisões I23 a I26: DON em 1100–2499,5 nm (2800 canais) e sêmolas em 901,5–1700,8 nm (228 canais). Arquivos em `src/fine-tuning/data/resultados/`: `acao5_pls_permutacao.csv`, `acao5_distribuicoes_nulas.csv`, `acao5_recall_por_classe.csv` e `acao5_sensibilidade_fibra_*.csv`. Implementação na decisão I18. **Este resultado substitui o de 30/11/2026** (faixa 950–1650 nm, I11), pela revisão da I20. O de 30/11 está no fim desta seção e em `src/fine-tuning/data/resultados/2026-11-30_faixa_950_1650nm/`.

**Como ler o teste.** O PLS-DA é avaliado com os rótulos verdadeiros. Depois, os rótulos são embaralhados mil vezes e o procedimento inteiro é refeito a cada vez (folds e escolha do número de componentes). As 1000 balanced accuracies (BA) dos rótulos embaralhados mostram até onde o modelo chega sem sinal nenhum. O p é a fração delas que empatou com a BA real ou a superou: p = (nº ≥ real + 1)/1001.

| Tarefa | Amostras (≥ 1000 / < 1000; ou blocos) | BA real | BA nula média | BA nula p95 | p | Supera o acaso? |
|---|---|---|---|---|---|---|
| DON 2021 | 126 (17 / 109) | 0,613 | 0,500 | 0,550 | 0,004 | sim |
| DON 2022 | 175 (90 / 85) | 0,571 | 0,503 | 0,577 | 0,074 | não |
| DON 2023 | 38 (5 / 33) | 0,409 | 0,499 | 0,655 | 0,966 | não |
| DON 2024 | 46 (7 / 39) | 0,579 | 0,498 | 0,638 | 0,149 | não |
| Fibra | 1260 (63 blocos) | 0,431 | 0,329 | 0,408 | 0,014 | sim |

Nº de componentes escolhido em cada fold: 2021 12 4 15 5 10; 2022 4 7 3 8 10; 2023 15 10 1 8 13; 2024 8 11 9 12 15; fibra 13 11 13 14 12.

**Decisão (pela regra fixada antes de rodar):**

- **DON ≥ 1000 µg/kg continua fora do benchmark.** Superou o acaso em 1 dos 4 anos, e a regra pedia 3 ou 4. A tarefa continua criada, fora do benchmark, em `benchmark_generalizacao/cls_don_1000` (I20).
- **A fibra continua no benchmark.**

**Recall por classe** (seção 2.5). A BA é a média dos recalls das classes, e a média esconde o que acontece em cada uma:

| Tarefa | Recall de cada classe |
|---|---|
| DON 2021 | ≥ 1000: 0,24 (4 de 17); < 1000: 0,99 |
| DON 2022 | ≥ 1000: 0,60; < 1000: 0,54 |
| DON 2023 | ≥ 1000: 0,00 (0 de 5); < 1000: 0,82 |
| DON 2024 | ≥ 1000: 0,29 (2 de 7); < 1000: 0,87 |
| Fibra | 0%: **0,00** (nunca prevista); 3,5%: 0,56; 7%: 0,73 |

**Sensibilidade da fibra: permutação dentro de cada marca** (seção 2.6, análise feita depois de ver o resultado da primeira rodada, que não muda a decisão). O espectro das sêmolas é dominado pela marca (ver "Resultado da ação 4"). Na permutação fixada, os blocos trocam de rótulo entre marcas, e uma marca pode ficar, por acaso, com mais blocos de um nível. O PLS-DA aproveita isso, e a distribuição nula fica mais larga, o que torna o teste conservador. Na permutação dentro da marca (*exchangeability blocks*, Winkler et al., 2014), cada marca mantém 1 bloco a 0%, 10 a 3,5% e 10 a 7%, como nos dados reais. A BA nula média cai de 0,329 para 0,300, o p95 de 0,408 para 0,376, e o p de 0,014 para **0,006**. A conclusão não depende do jeito de permutar.

**Comparação com a rodada de 30/11/2026** (faixa 950–1650 nm, substituída):

| Tarefa | BA (p) em 30/11, 950–1650 nm | BA (p) em 01/12, faixa nova | Mudou a conclusão? |
|---|---|---|---|
| DON 2021 | 0,642 (0,001) | 0,613 (0,004) | não, supera nas duas |
| DON 2022 | 0,617 (0,009) | 0,571 (0,074) | **sim**, deixou de superar |
| DON 2023 | 0,455 (0,700) | 0,409 (0,966) | não |
| DON 2024 | 0,566 (0,174) | 0,579 (0,149) | não |
| Fibra | 0,434 (0,009) | 0,431 (0,014) | não, supera nas duas |
| Fibra, dentro da marca | 0,434 (0,004) | 0,431 (0,006) | não |

A decisão foi a mesma nas duas rodadas: o DON sai (2 de 4 em 30/11, 1 de 4 agora) e a fibra fica.

**Limitações a declarar no texto:**

- **O resultado do DON depende da faixa espectral.** Em 2022, o único ano com classes equilibradas (90 × 85), a BA caiu de 0,617 para 0,571 ao trocar 950–1650 nm por 1100–2499,5 nm, e o p passou de 0,009 para 0,074. Com a regra de 3 em 4 anos, a decisão não mudaria em nenhuma das duas faixas, mas o sinal do DON dentro do ano é fraco e instável.
- **Poder do teste nos anos pequenos do DON.** 2023 e 2024 têm 5 e 7 amostras acima de 1000. Em 2023, cada fold de treino fica com 4 positivos, e só por acaso a BA chega a 0,655 (p95 nulo). A regra da maioria dos anos acabou exigindo resultado de anos com pouco poder estatístico. A decisão foi mantida, porque a regra foi fixada antes, e a limitação vai declarada.
- **No espectro moído, o moinho se confunde com o país** (Perten LabMill na Áustria, Romer RAS na França; `decisoes-don.md` §1). Nos anos com amostras dos dois países (2021: 10 da Áustria e 116 da França), parte do que o modelo vê pode ser o moinho.
- **Na fibra, o sinal vem só da separação entre 3,5% e 7%.** O PLS-DA nunca prevê 0%: a classe tem 3 blocos (60 espectros) contra 1200 espectros com fibra. A tarefa fica, mas o texto deve dizer que a classe 0% não é detectada pelo PLS-DA.

## Resultado da ação 4 (rodado em 01/12/2026)

Notebook `02_pls_permutacao_complexidade.ipynb`, seção 3, nas tarefas das decisões I23 e I24. Arquivo `src/fine-tuning/data/resultados/acao4_complexidade.csv`. Implementação na decisão I19. Substitui o cálculo de 30/11 (guardado em `2026-11-30_faixa_950_1650nm/`), que está na última coluna da tabela.

**O que a medida diz.** Para cada amostra, procura-se a amostra de espectro mais parecido, deixando de fora as repetições dela, e confere-se se o alvo do vizinho também é parecido. Na classificação, o resultado é a fração de vizinhos de outra classe (N3). Na regressão, é o erro quadrático médio entre o alvo da amostra e o do vizinho, com o alvo na escala [0, 1] (S3). Como o valor depende do número de classes e da distribuição do alvo, ele vem ao lado do erro esperado com um vizinho sorteado ao acaso (I21): 1 − Σ p_c² na classificação e 2·Var(y) na regressão. A razão entre os dois é perto de 0 quando a tarefa é trivial e perto de 1 quando o espectro do vizinho não diz nada sobre o alvo.

| Tarefa | Medida | Amostras | Valor | Acaso | Valor/acaso | Valor/acaso em 30/11 |
|---|---|---|---|---|---|---|
| `cls_especie_grainit` | N3 | 458 | 0,000 | 0,234 | 0,00 | 0,00 |
| `cls_preparo_trigo_don` | N3 | 808 | 0,000 | 0,500 | 0,00 | 0,00 |
| `cls_marca_semolas` | N3 | 1260 | 0,039 | 0,667 | 0,06 | 0,05 |
| `cls_pais_trigo_don` | N3 | 404 | 0,032 | 0,409 | 0,08 | 0,25 |
| `cls_especie_perten` | N3 | 290 | 0,041 | 0,500 | 0,08 | 0,08 |
| `cls_ano_cevada_grainit` | N3 | 62 | 0,097 | 0,492 | 0,20 | 0,18 |
| `cls_pais_cevada_grainit` | N3 | 62 | 0,097 | 0,492 | 0,20 | 0,18 |
| `cls_ano_cevada_perten` | N3 | 102 | 0,176 | 0,769 | 0,23 | 0,23 |
| `cls_pais_trigo_grainit` | N3 | 396 | 0,114 | 0,413 | 0,28 | 0,27 |
| `cls_espectrometro_trigo_perten` | N3 | 148 | 0,027 | 0,091 | 0,30 | 0,18 |
| `cls_ano_trigo_grainit` | N3 | 396 | 0,154 | 0,511 | 0,30 | 0,27 |
| `cls_ano_trigo_don` | N3 | 404 | 0,215 | 0,692 | 0,31 | 0,40 |
| `cls_pais_trigo_perten` | N3 | 148 | 0,250 | 0,742 | 0,34 | 0,32 |
| `cls_ano_trigo_perten` | N3 | 148 | 0,250 | 0,727 | 0,34 | 0,33 |
| `cls_pais_cevada_perten` | N3 | 142 | 0,289 | 0,753 | 0,38 | 0,36 |
| `reg_umidade_trigo_perten` | S3 | 148 | 0,036 | 0,091 | 0,39 | 0,38 |
| `cls_espectrometro_cevada_perten` | N3 | 142 | 0,127 | 0,252 | 0,50 | 0,40 |
| `reg_don_intacto` | S3 | 404 | 0,0075 | 0,0117 | 0,64 | 0,73 |
| `reg_don_intacto_sens_loq` | S3 | 404 | 0,0075 | 0,0117 | 0,64 | 0,73 |
| `reg_don_intacto_sens_sem_censurados` | S3 | 375 | 0,0079 | 0,0120 | 0,65 | 0,74 |
| `cls_don_1000_intacto` | N3 | 404 | 0,314 | 0,418 | 0,75 | 0,84 |
| `cls_don_1000` (moído; fora do benchmark, I20) | N3 | 404 | 0,356 | 0,418 | 0,85 | 0,86 |

**O que registrar no texto:**

- **Ano e país da Cevada Grainit têm o mesmo valor.** Era o esperado pelo achado A3 (`decisoes-implementacao-tarefas-sylvio.md`): depois de I6 e I23, as duas tarefas são a mesma partição.
- **No espectro do DON, o país ficou quase trivial na faixa nova** (0,08, contra 0,25 em 950–1650 nm), e o ano também ficou mais fácil (0,31, contra 0,40). O DON continua perto do acaso (0,85 no moído, 0,75 no intacto). O espectro carrega muito mais a marca da origem do que a do contaminante. Uma explicação compatível é o moinho, que se confunde com o país (`decisoes-don.md` §1). Isso reforça o motivo da avaliação do DON dentro de cada ano na ação 5.
- **A S3 do DON só pode ser lida ao lado do valor ao acaso.** O alvo vai de 1,95 a 16 080 µg/kg (mediana 501), e na escala [0, 1] quase todos os valores ficam perto de 0. A S3 parece pequena (0,0075), mas é 64% do acaso. A umidade tem S3 maior (0,036) e é mais fácil (39%). As variantes de sensibilidade do DON quase não diferem, porque a troca de 1,95 por 3,9 desaparece numa escala que vai até 16 080.
- **Nas sêmolas, a marca é quase trivial (0,06), enquanto a fibra é difícil** (BA 0,43 na ação 5). O espectro varia mais entre marcas do que entre níveis de fibra.
- **O espectrômetro da Perten ficou mais difícil depois da I23** (0,18 → 0,30 no trigo; 0,40 → 0,50 na cevada). A I23 tirou 2 dos 8 espectros do DA7300 no trigo e 6 dos 16 do DA72xx na cevada. Com classes tão pequenas, cada espectro pesa muito na medida.

## Pendências para o orientador

**Respondidas em 02/12/2026 (I30):** o item 1 está encerrado. O orientador mandou remover o DON como classificação e documentar para levar ao Sylvio, porque a dificuldade pode vir do moinho ou de outro processo, e não do DON. Os itens 2 e 3 continuam abertos e vão para a reunião com o Sylvio, junto com o DON.

1. ~~**Avaliar o DON ≥ 1000 com os anos juntos, controlando o ano.**~~ Encerrado (I30). Registro abaixo, para a conversa com o Sylvio. A proposta é um único PLS-DA com todos os anos, permutando os rótulos só dentro de cada ano (*exchangeability blocks*, Winkler et al., 2014). Cada permutação mantém a proporção de positivos de cada ano (2022 com metade, 2021 com 13% etc.). Assim, a vantagem de reconhecer o ano aparece igual no resultado real e nas permutações e se cancela, e o que sobra é o sinal do DON. Com os 120 positivos num teste só, o poder é bem maior que nos anos pequenos separados.
   - **Por que levar:** a regra da maioria dos anos dependeu de 2023 e 2024, que têm 5 e 7 positivos e quase não tinham como superar o acaso. Na faixa 950–1650 nm (30/11), o sinal apareceu nos dois anos com poder (2021 e 2022). Na faixa atual, 1100–2499,5 nm (01/12), só em 2021: 2022 ficou em p = 0,074.
   - **Contra:** o sinal dentro do ano é fraco e muda com a faixa espectral, e o espectro do DON reconhece o país quase sem erro (ação 4: 0,08 do acaso), o que pode ser o moinho. Um teste com os anos juntos também precisaria controlar o país.
   - **Cuidado:** a proposta surgiu depois de ver o resultado. Se for adotada, entra como desvio do plano, registrado com a data e o motivo, e não substitui a regra em silêncio. Ainda não foi implementada.
2. **A classificação fica com 2 bases** (Trigo Perten, duro × comum, e Sêmolas, fibra). O leave-one-base-out vira "ajusta em 1, testa em 1", com dois alvos diferentes. Vale confirmar se a classificação continua fazendo sentido nesse formato.
3. **Fibra:** a tarefa fica, mas a classe 0% nunca é prevista pelo PLS-DA. Confirmar se a tarefa fica com as 3 classes ou se vale discutir outra formulação. Qualquer mudança aqui também seria decidida depois de ver o resultado.
