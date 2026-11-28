# Decisões de implementação: tarefas do pacote do Sylvio

Registro das decisões de *como* as tarefas são montadas a partir de `src/fine-tuning/data/raw/NIRS4FoodPFN_Cereal_Pilot/`. O *quê* (tarefas, alvos, exclusões, grupos) está em `tarefas-base-sylvio.md`, `decisoes-don.md` e `decisoes-grainit-perten.md`.

## Tarefas do benchmark

São 12 tarefas: as 11 de `tarefas-base-sylvio.md` ("Bases e tarefas") mais a umidade do Trigo Perten (decisão I10), com as contagens que ficam depois das decisões I6 e I7. As tarefas da ação 6 (ano, país, espectrômetro, espécie, preparo, marca, DON intacto) ficam para depois (decisão I12).

| Config (I5) | Base | Tarefa | Tipo | Alvo (coluna no raw) | Amostras | Grupo do split |
|---|---|---|---|---|---|---|
| `reg_umidade_cevada_grainit` | Cevada Grainit | umidade | regressão | `Moisture` | 66 | amostra |
| `reg_proteina_cevada_grainit` | Cevada Grainit | proteína | regressão | `Protein` em base seca × 5,6/6,25 | 66 | amostra |
| `reg_umidade_trigo_grainit` | Trigo Grainit | umidade | regressão | `Moisture` | 398 | amostra |
| `reg_proteina_trigo_grainit` | Trigo Grainit | proteína | regressão | `Protein` em base seca × 5,6/6,25 | 395 | amostra |
| `reg_umidade_cevada_perten` | Cevada Perten | umidade | regressão | `Moisture` | 150 | amostra |
| `reg_proteina_cevada_perten` | Cevada Perten | proteína | regressão | `Protein` × 5,6/6,25 (já em base seca) | 150 | amostra |
| `reg_umidade_trigo_perten` | Trigo Perten | umidade | regressão | `Moisture` | 150 | amostra |
| `reg_proteina_trigo_perten` | Trigo Perten | proteína | regressão | `Protein` × 5,6/6,25 (já em base seca) | 150 | amostra |
| `cls_duro_comum_trigo_perten` | Trigo Perten | duro × comum | classificação | `Variety`: `Durum` × `Wheat`, só Espanha 2007 | 57 (22 / 35) | amostra |
| `reg_don` | Trigo DON | DON | regressão | `Deoxynivalenol`, censurados = 1,95 µg/kg | 404 | `sample_id` |
| `cls_don_1000` | Trigo DON | DON ≥ 1000 µg/kg | classificação | `Deoxynivalenol` ≥ 1000 | 404 (120 / 284) | `sample_id` |
| `cls_fibra_semolas` | Sêmolas | nível de adição de fibra | classificação | 0 / 3,5 / 7%, tirado de `original_id` | 1260 (60 / 600 / 600) | bloco (63) |

Sensibilidade do DON (`decisoes-don.md` §2, decisão I8): `reg_don_sens_loq` (censurados = 3,9, 404 amostras) e `reg_don_sens_sem_censurados` (375 amostras). As três configs de regressão do DON têm a coluna `censurado`.

"Amostra" quer dizer que cada linha é um grupo sozinho: no raw do Grainit e da Perten não há ID repetido nem espectro repetido (depois de I6).

### Por que o duro × comum usa só Espanha 2007

`tarefas-base-sylvio.md` (ação 2) fixa o recorte, mas não registra o motivo. O que o raw mostra (`datasets/sensaifood_perten_wheat/samples.csv`, cruzamento de `Country`, `Year`, `Variety` e `Spectrometer`):

| País e ano | `Durum` | `Wheat` | `Canadian Hard R` | Espectrômetro |
|---|---|---|---|---|
| Espanha 2007 | 22 | 35 | 0 | Perten_DA7200 |
| Canadá 2002 | 0 | 0 | 29 | Perten_DA7200 |
| outros 5 países e anos | 0 | 64 | 0 | DA7200, DA7250, DA7300 |

Todos os 22 duros estão em Espanha 2007. Com as 150 amostras, a classe "duro" coincidiria com "Espanha, 2007", e o modelo poderia separar país e ano em vez de tipo de trigo. Dentro de Espanha 2007, país, ano e espectrômetro são os mesmos para as duas classes, então o que sobra para separá-las é o tipo de trigo. `Canadian Hard R` não aparece nesse recorte. *(Motivo deduzido do raw e confirmado pela autora em 28/11/2026.)*

**Por que não basta tirar as colunas de país e ano.** O modelo já não recebe essas colunas, só o espectro. O problema é que o espectro carrega a marca da origem e da sessão de medição (safra, armazenamento, condições da leitura). Com as 150 amostras, todos os duros teriam a "assinatura" de Espanha 2007, e o modelo poderia acertar reconhecendo essa assinatura, sem aprender nada sobre o tipo de trigo. Isso é *shortcut learning*. Geirhos et al. (2020) descrevem um classificador de pneumonia que aprendeu a reconhecer o hospital de origem da imagem, e um sistema de triagem de currículos que continuou enviesado por gênero mesmo depois que os nomes foram retirados, porque inferia o gênero por outras pistas, como o nome da faculdade. Tirar a coluna não tira a pista; restringir a Espanha 2007 tira, porque as duas classes passam a ter a mesma origem.

- **Citar:** Geirhos, R. et al. (2020). Shortcut learning in deep neural networks. *Nat. Mach. Intell.* 2:665–673. doi:10.1038/s42256-020-00257-z. arXiv:2004.07780.

### Classes da fibra

Pela legenda da aba `Nomenclatura` (`provenance/originals/Dados_NIR_farinha.xlsx`, transcrita em `tarefas-base-sylvio.md`):

| Classe | Pedaço do ID | Espectros | Blocos |
|---|---|---|---|
| 0% (sem fibra adicionada; não quer dizer ausência de fibra natural) | `SEMOLINA` | 60 | 3 |
| 3,5% | `35` | 600 | 30 |
| 7% | `7` | 600 | 30 |

## Decisões

| # | Data | Decisão | Motivo |
|---|---|---|---|
| I1 | 28/11/2026 | Todo o código fica em `src/`. | Separar o código do texto do TCC. |
| I2 | 28/11/2026 | As decisões de implementação ficam registradas neste arquivo. | Para levar depois ao texto da metodologia. |
| I3 | 28/11/2026 | O ambiente Python é criado pela autora. | Decisão da autora. |
| I4 | 28/11/2026 | Cada tarefa mantém a grade espectral nativa do seu instrumento, sem interpolar nem reamostrar. A lista de comprimentos de onda vai nos metadados da tarefa. | O objetivo é que o modelo ajustado seja agnóstico à grade, então as tarefas preservam a heterogeneidade real entre instrumentos. Reiter et al. (2026, arXiv:2605.21544) modelam cada dataset NIR na própria grade (125 a 4200 variáveis) e não descrevem interpolação. O TabPFN-3.5 recomenda até 6 mil features (Prior Labs, 2026, arXiv:2609.17895, Fig. 1). |
| I5 | 28/11/2026 | As tarefas seguem o padrão de datasets do Hugging Face, num repositório em `src/fine-tuning/data/benchmark/`. O `README.md` é o dataset card, há uma config por tarefa (nomes na tabela acima) e uma única split `full`. Cada config tem uma pasta com `data.csv` e `task.json`. | Decisão da autora. É o padrão de distribuição de dados para ajuste fino. A split é única porque o teste é a base deixada de fora e os folds são calculados depois. Não se usa `all`, que na biblioteca `datasets` quer dizer "todas as splits". |
| I6 | 28/11/2026 | Na Cevada Grainit, sair as 20 linhas dos 10 pares duplicados (IDs 14–23 e 54–63). A base fica com 66 amostras: 31 Infratec e 35 química. | Ver "Duplicatas na Cevada Grainit". |
| I7 | 28/11/2026 | No Trigo Grainit, `0` em `Moisture` ou `Protein` é valor faltante. A amostra sai só da tarefa afetada: umidade 398 (Infratec 295) e proteína 395 (Infratec 292). | Ver "Zeros no Trigo Grainit". |
| I8 | 28/11/2026 | As variantes de sensibilidade do DON (`decisoes-don.md` §2) viram configs separadas: `reg_don` (principal), `reg_don_sens_loq` e `reg_don_sens_sem_censurados`. Todas trazem as colunas `censurado` e `don_reportado` (o texto original, ex.: `<3.9`). | A regra de substituição fica só no código que cria as tarefas, e cada variante pode ser conferida pelas contagens. A coluna `censurado` permite calcular as métricas só nas amostras não censuradas. |
| I9 | 28/11/2026 | As sêmolas ficam com uma linha por espectro (1260 linhas) e grupo por bloco. Não se tira a média dos 20 espectros de cada bloco. | Segue o que já está decidido em `tarefas-base-sylvio.md` ("Cuidados no split"), cujas regras de métrica e de permutação foram feitas para os blocos de 20 espectros. || I10 | 28/11/2026 | A umidade do Trigo Perten entra no benchmark (`reg_umidade_trigo_perten`, 150 amostras). | Ver "Umidade do Trigo Perten: um mal-entendido". |
| I11 | 28/11/2026 | Todas as tarefas usam o recorte 950–1650 nm (`sources/*_950_1650nm.csv`), não a faixa completa. | Ver "Faixa espectral". |
| I12 | 28/11/2026 | Nesta etapa só são criadas as 12 tarefas do benchmark. A ação 6 (tarefas de generalização) fica para depois. As ações 4 e 5 (N3/S3 e PLS/PLS-DA) vêm depois que as tarefas estiverem prontas. | Os rótulos da ação 6 continuam no raw, então nada se perde. A ação 5 usa tarefas do benchmark (DON dentro do ano, fibra). |

### Umidade do Trigo Perten: um mal-entendido (I10)

- **O que estava escrito:** o critério 6 de `tarefas-base-sylvio.md` diz que "a umidade do Trigo Perten sai do benchmark principal (decisão do orientador, 26/11/2026)", e as ações 0, 4 e 6 seguem essa regra.
- **O que se verificou:** a mensagem do orientador que trata das tarefas cita ano, espécie, marca e país, mas não a umidade do Trigo Perten. Também não há registro do motivo em nenhum outro arquivo do projeto, nem no histórico do git. Uma hipótese, não confirmada: a tarefa pode ter saído pela regra de "tarefa já resolvida" (r² ≥ 0,90 com um único comprimento de onda), que a autora havia proposto ao orientador. O próprio critério 6, porém, diz que "não há limiar de saturação".
- **Decisão:** incluir a tarefa. São 150 amostras, alvo `Moisture`, sem zeros.
- **Pendente:** a autora corrige o critério 6 e as ações 0, 4 e 6 de `tarefas-base-sylvio.md`.

### Faixa espectral (I11)

- **O que muda:** a escolha só afeta duas bases. No Grainit e na Perten, o arquivo completo e o recorte são iguais (950–1650 nm).

  | Base | Recorte 950–1650 nm | Faixa completa |
  |---|---|---|
  | Trigo DON | 1401 canais | 400–2499,5 nm, 4200 canais |
  | Sêmolas | 198 canais | 901,5–1700,8 nm, 228 canais |

- **Por quê:**
  1. **É a única faixa que todas as bases cobrem.** O AuroraNIR do Grainit mede de 950 a 1650 nm (planilhas `*_sensAIfood_Grainit_metadata.xlsx`, campo "Wavelength Range"), e a Perten também (`metadata/spectral_windows.csv`). Com o recorte, todas as tarefas cobrem a mesma região física. O que varia entre as bases é a grade (2, 5, 0,5 nm e irregular), e é a isso que o modelo deve ficar agnóstico (I4). Com a faixa completa, o DON e as sêmolas trariam regiões que nenhuma outra base de teste tem.
  2. **Há precedente em transferência entre instrumentos.** Yang et al. (2023) transferem calibrações de um espectrômetro de bancada (FOSS 6500, 400–2498 nm) para o mesmo AuroraNIR do Grainit (950–1650 nm). O resumo cita uma etapa de "trimming" dos espectros; falta conferir no texto completo como ela foi feita.
  3. **O recorte de faixa é prática comum.** Na própria referência do DON (Almoujahed et al., 2025, arquivo `papers/muhammad-predicao-don-trigo-usando-ml.pdf`), o espectro foi cortado para 400–1650 nm antes da modelagem, nesse caso para tirar as bordas ruidosas do sensor.
  4. **É coerente com os documentos e o pacote.** `decisoes-don.md` descreve a base como "1401 canais em 950–1650 nm", e o pacote do Sylvio padroniza essa janela ("Recorte espectral" no `README.md` do raw).
- **O que se perde:** a parte visível e o NIR acima de 1650 nm no DON. A análise com a faixa completa pode entrar como análise secundária, se for de interesse.
- **Citar:**
  - Yang, X. et al. (2023). Forage calibration transfer from laboratory to portable near infrared spectrometers. *J. Near Infrared Spectrosc.* (conferir volume e páginas).
  - Almoujahed, M. B. et al. (2025). *Prediction of Deoxynivalenol contamination in wheat kernels and flour based on visible near-infrared spectroscopy, feature selection and machine learning modelling*. PubMed 39805244 (já citado em `decisoes-don.md`).

### Duplicatas na Cevada Grainit (I6)

- **Achado:** os IDs 14–23 (`Country = Italy`, `Year = 2017`) e 54–63 (`Country = France`, `Year = 2021`) formam 10 pares com os 351 canais do espectro, `Moisture` e `Protein` idênticos. Só país e ano mudam. A duplicação já está no CSV original do Zenodo (`provenance/originals/sensAIfood_Grainit.zip`, `Barley_sensAIfood_Grainit.csv`).
- **Por que sair:**
  1. **Vazamento:** uma cópia pode ficar no treino e a outra na validação da CV, e então o modelo é avaliado numa resposta que já viu. Duplicatas são um tipo catalogado de vazamento, o L1.4 "Duplicates in datasets" da taxonomia de Kapoor & Narayanan (2023), que pedem que o estudo declare se há duplicatas e como foram tratadas. Barz & Denzler (2020) mostram o efeito: no CIFAR-10, uma ResNet-110 errou 0% nas imagens de teste com duplicata no treino, contra 5,3% no teste inteiro. No N3/S3 (ação 4), o vizinho mais próximo de uma cópia seria a outra, a distância zero.
  2. **Rótulo de origem ambíguo:** não dá para saber qual cópia tem o país, o ano e, portanto, o tipo de referência (Infratec × química, `decisoes-grainit-perten.md` §3) corretos. Isso fere o critério 2 (rótulo confiável). Tirar só um lado exigiria adivinhar qual é o verdadeiro.
- **Precedente em NIR:** Deryck et al. (2026) usam uma versão "curated (duplicates removed)" do dataset que analisam.
- **Citar:**
  - Kapoor, S.; Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. *Patterns* 4(9):100804. doi:10.1016/j.patter.2023.100804 (taxonomia na seção 2.4).
  - Barz, B.; Denzler, J. (2020). Do we train on test data? Purging CIFAR of near-duplicates. *J. Imaging* 6(6):41. arXiv:1902.00423.
  - Deryck, A. et al. (2026). A step-by-step tutorial to local partial least squares analyses for near-infrared spectroscopic data analysis. *Anal. Chim. Acta* 1401:345242.

### Zeros no Trigo Grainit (I7)

- **Achado:** em Itália 2016, `Moisture = 0` em 12 amostras e `Protein = 0` em 7 (4 têm os dois). Em 8 amostras, a proteína é válida mas a umidade é 0.
- **O que a fonte diz:** nada. A planilha original (`Wheat_sensAIfood_Grainit_metadata.xlsx`) e o notebook de exemplo do Zenodo não mencionam zeros nem valores faltantes. Só o pacote do Sylvio registra, em `metadata/datasets.csv` (coluna `avisos`): "Zero-valued reference measurements are preserved as reported; no imputation or row filtering was applied."
- **Por que sair:**
  1. Umidade ou proteína igual a 0 é fisicamente impossível em grão de trigo. Nas outras amostras da base, os valores vão de cerca de 9 a 17%. É um valor de referência errado, que Pasquini (2018, seção sobre outliers) classifica como outlier ("wrong concentration or property value attributed by the reference analytical laboratory") e manda eliminar antes de calibrar.
  2. A base seca (`decisoes-grainit-perten.md` §1) exige a umidade. Com U = 0, a fórmula PB × 100/(100 − U) devolve a proteína "as is" sem nenhum erro, só com o valor errado. O USDA AMS/FGIS (2024), já citado em `decisoes-grainit-perten.md`, afirma que um resultado "as is" sem a umidade não pode ser normalizado. Por isso as 8 amostras com proteína válida e umidade 0 também saem da proteína.
- **Citar:** Pasquini, C. (2018). Near infrared spectroscopy: A mature analytical technique with new perspectives – A review. *Anal. Chim. Acta* 1026:8–36. Seção sobre outliers.

## Achados no raw

Achados da exploração do raw que não mudam nenhuma tarefa, mas que devem ser declarados no texto.

### A1. Par de espectros idênticos nas sêmolas

- **O quê:** `R_Q80_7_16` e `R_Q80_7_17` (`dados_nir_farinha_renata:000056` e `:000057`) têm espectros idênticos em todos os canais, tanto em `X_full.csv` quanto em `X_950_1650nm.csv`.
- **Onde:** `datasets/dados_nir_farinha_renata/sources/`.
- **Decisão:** nada a fazer. O par fica nos dados, e o texto justifica por que ele não vaza.
- **Impacto:** nenhum no split. Os dois espectros são do mesmo bloco (`R_Q80_7`), e o bloco fica sempre inteiro do mesmo lado. É o único par idêntico nas 1260 sêmolas.
- **No texto:** registrar que existe um par de espectros idênticos dentro de um bloco, possivelmente uma leitura duplicada, e que o agrupamento por bloco impede que ele vaze entre treino e validação.
