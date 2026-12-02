# Decisões de implementação: tarefas do pacote do Sylvio

Registro das decisões de *como* as tarefas são montadas a partir de `src/fine-tuning/data/raw/NIRS4FoodPFN_Cereal_Pilot/`. O *quê* (tarefas, alvos, exclusões, grupos) está em `tarefas-base-sylvio.md`, `decisoes-don.md` e `decisoes-grainit-perten.md`.

## Tarefas do benchmark

São 11 tarefas: as de `tarefas-base-sylvio.md` ("Bases e tarefas"), incluindo a umidade do Trigo Perten (decisão I10), com as contagens que ficam depois das decisões I6, I7 e I23. Eram 12 até a classificação `cls_don_1000` sair pela ação 5 (I20). Ela continua na tabela, riscada, porque segue sendo criada, agora em `benchmark_generalizacao/`. As tarefas da ação 6 (ano, país, espectrômetro, espécie, preparo, marca, DON intacto) estão em `benchmark_generalizacao/` (I15).

| Config (I5) | Base | Tarefa | Tipo | Alvo (coluna no raw) | Amostras | Grupo do split |
|---|---|---|---|---|---|---|
| `reg_umidade_cevada_grainit` | Cevada Grainit | umidade | regressão | `Moisture` | 62 | amostra |
| `reg_proteina_cevada_grainit` | Cevada Grainit | proteína | regressão | `Protein` em base seca × 5,6/6,25 | 62 | amostra |
| `reg_umidade_trigo_grainit` | Trigo Grainit | umidade | regressão | `Moisture` | 384 | amostra |
| `reg_proteina_trigo_grainit` | Trigo Grainit | proteína | regressão | `Protein` em base seca × 5,6/6,25 | 381 | amostra |
| `reg_umidade_cevada_perten` | Cevada Perten | umidade | regressão | `Moisture` | 142 | amostra |
| `reg_proteina_cevada_perten` | Cevada Perten | proteína | regressão | `Protein` × 5,6/6,25 (já em base seca) | 142 | amostra |
| `reg_umidade_trigo_perten` | Trigo Perten | umidade | regressão | `Moisture` | 148 | amostra |
| `reg_proteina_trigo_perten` | Trigo Perten | proteína | regressão | `Protein` × 5,6/6,25 (já em base seca) | 148 | amostra |
| `cls_duro_comum_trigo_perten` | Trigo Perten | duro × comum | classificação | `Variety`: `Durum` × `Wheat`, só Espanha 2007 | 57 (22 / 35) | amostra |
| `reg_don` | Trigo DON | DON | regressão | `Deoxynivalenol`, censurados = 1,95 µg/kg | 404 | `sample_id` |
| ~~`cls_don_1000`~~ (saiu, I20) | Trigo DON | DON ≥ 1000 µg/kg | classificação | `Deoxynivalenol` ≥ 1000; rótulos `acima_1000` / `abaixo_1000` | 404 (120 / 284) | `sample_id` |
| `cls_fibra_semolas` | Sêmolas | nível de adição de fibra | classificação | `0%` / `3.5%` / `7%`, tirado de `original_id` | 1260 (60 / 600 / 600) | bloco (63) |

Sensibilidade do DON (`decisoes-don.md` §2, decisão I8): `reg_don_sens_loq` (censurados = 3,9, 404 amostras) e `reg_don_sens_sem_censurados` (375 amostras). As três configs de regressão do DON têm a coluna `censurado`.

"Amostra" quer dizer que cada linha é um grupo sozinho: no raw do Grainit e da Perten não há ID repetido nem espectro repetido (depois de I6), e os pares com alvos idênticos saem pela I23.

Canais por tarefa (I24): Grainit 351 e Perten 141 (950–1650 nm, a faixa do instrumento), Trigo DON 2800 (1100–2499,5 nm) e sêmolas 228 (901,5–1700,8 nm).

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
| I9 | 28/11/2026 | As sêmolas ficam com uma linha por espectro (1260 linhas) e grupo por bloco. Não se tira a média dos 20 espectros de cada bloco. | Segue o que já está decidido em `tarefas-base-sylvio.md` ("Cuidados no split"), cujas regras de métrica e de permutação foram feitas para os blocos de 20 espectros. |
| I10 | 28/11/2026 | A umidade do Trigo Perten entra no benchmark (`reg_umidade_trigo_perten`, 150 amostras). | A exclusão estava atribuída ao orientador, mas a mensagem dele não a cita. Ver "Umidade do Trigo Perten: um mal-entendido". |
| I11 | 28/11/2026 | **Substituída pela I24 em 01/12/2026.** Todas as tarefas usam o recorte 950–1650 nm (`sources/*_950_1650nm.csv`), não a faixa completa. | Ver "Faixa espectral". |
| I12 | 28/11/2026 | Nesta etapa só são criadas as 12 tarefas do benchmark. A ação 6 (tarefas de generalização) fica para depois. As ações 4 e 5 (N3/S3 e PLS/PLS-DA) vêm depois que as tarefas estiverem prontas. | Os rótulos da ação 6 continuam no raw, então nada se perde. A ação 5 usa tarefas do benchmark (DON dentro do ano, fibra). |
| I13 | 28/11/2026 | Não se remove nenhum outlier além dos já definidos: os 4 do DON (marcados e removidos pelos autores da base, `decisoes-don.md` §3) e os valores impossíveis (zeros, I7). Amostras atípicas mas possíveis, como a `370` do Trigo Grainit (achado A2), ficam. | Segue Reiter et al. (2026, arXiv:2605.21544, seção 2.1): "No explicit removal of outliers was performed during dataset construction or model evaluation". Uma exclusão sem critério definido antes de ver os resultados seria uma escolha a posteriori. As análises de robustez do mesmo artigo (seção 2.6: outliers espectrais por T² de Hotelling só no teste e extrapolação do alvo fora da faixa da calibração) podem entrar na etapa de avaliação sem mudar as tarefas. |
| I14 | 28/11/2026 | Os rótulos das classificações são texto que não parece número: fibra `0%`, `3.5%`, `7%`; DON `acima_1000` (DON ≥ 1000 µg/kg) e `abaixo_1000` (inclui os censurados); duro × comum `duro`, `comum`. | CSV não guarda tipo. Com `0`/`3.5`/`7` e `0`/`1`, o `datasets` (e o pandas) leram o `alvo` como número, e a fibra passaria por regressão (a classificação foi a decisão da autora com o orientador). Declarar `ClassLabel` no card exigiria listar todas as colunas espectrais e só corrigiria o `datasets`. |
| I15 | 28/11/2026 | As tarefas da ação 6 ficam num dataset separado, `src/fine-tuning/data/benchmark_generalizacao/`, no mesmo formato do benchmark (I5), criadas na seção 7 do notebook 01. São 20 configs: ano e país em 5 bases (Grainit cevada/trigo, Perten cevada/trigo, DON), espectrômetro nas 2 Perten, espécie cevada × trigo na Grainit e na Perten, preparo intacto × moído no DON, marca nas sêmolas e as 4 tarefas do DON com espectro intacto. Valem as mesmas exclusões do benchmark (I6, os 4 outliers do DON). Ano e país do DON usam o espectro moído. Rótulos de ano viram `ano_2021` etc. (I14). A umidade do Trigo Perten não é repetida, porque já está no benchmark (I10). | Escolha da autora entre as opções apresentadas. A espécie junta duas bases do mesmo instrumento, fora do critério 5 de propósito, porque é assim que o rótulo existe. A Grainit não tem tarefa de espectrômetro, porque o campo é constante (`metadata/excluded_class_candidates.csv`). |
| I16 | 28/11/2026 | Na Cevada Perten, `Year = 0` (48 amostras) é ano ausente. Essas amostras saem só da tarefa de ano (`cls_ano_cevada_perten`: 102). | Nenhum ano real é 0. Mesmo tratamento dos zeros do Trigo Grainit (I7). Escolha da autora. |
| I17 | 28/11/2026 | Nas tarefas da ação 6, as classes raras ficam: Norway (1), `Perten_DA7250` (1) e 2014 (1), no Trigo Perten. | As tarefas são descritivas, sem limiar (critério 6), e o N3 em leave-one-out funciona com 1 amostra (que sempre conta como erro). Escolha da autora. |
| I18 | 28/11/2026 | Ação 5: PLS-DA = PLS2 sobre os rótulos em one-hot, só com centragem na média, classe = maior valor previsto. Split `StratifiedGroupKFold` de 5 folds por `group_id`. Nº de componentes entre 1 e 15, escolhido por CV agrupada interna em cada fold de treino (maior balanced accuracy; no empate, o menor). Métrica: balanced accuracy sobre as predições fora-do-fold juntas, no DON e na fibra. Permutação por grupo, refazendo folds e escolha de componentes em cada uma. DON fica se superar o acaso em 3 ou 4 dos 4 anos. | Os documentos não definiam métrica nem modelo. A balanced accuracy não premia chutar a classe majoritária (DON 2021: 17 × 109). A agregação fora-do-fold segue "Cuidados no split" (Forman & Scholz, 2010). Escolha da autora. Código em `02_pls_permutacao_complexidade.ipynb`, rodado em 30/11/2026 (resultado em `tarefas-base-sylvio.md`, "Resultado da ação 5"). |
| I19 | 28/11/2026 | Ação 4: antes do 1-NN, cada canal espectral vai para [0, 1] (min–max dentro da tarefa; canal constante vira 0). Na S3, o alvo também vai para [0, 1]. Distância euclidiana, a mesma no N3 e na S3. N3 e S3 excluem todas as linhas do mesmo `group_id`. Tarefas: as 20 da ação 6 e `reg_umidade_trigo_perten`. | Segue Lorena et al. (2018, Mach. Learn. 107:209–246; PDF em `papers/lorena-data-complexity-meta-features.pdf`), fim da §3: "Data should be normalized between [0, 1] before the application of these measures […]. Normalization is required for all measures that compute some distance between examples". Nos experimentos (§4), as saídas também são normalizadas para [0, 1]. O artigo usa a distância euclidiana em S1 e S2 e não a especifica na S3. Conferido no PDF em 28/11/2026; a autora escolheu seguir o artigo. Substitui a versão anterior desta decisão (canais sem normalizar). |
| I20 | 30/11/2026 | A classificação DON ≥ 1000 µg/kg (`cls_don_1000`, espectro moído) sai do benchmark. A tarefa continua sendo criada pelo notebook 01, sem mudar nenhum dado, mas em `benchmark_generalizacao/cls_don_1000`. O benchmark fica com 11 tarefas, e a classificação com 2 bases (Trigo Perten e Sêmolas). No notebook 02, o DON dentro do ano lê a tarefa de lá, e ela ganha a medida do vizinho mais próximo (ação 4), como as outras que saíram. | Resultado da ação 5: o PLS-DA superou o acaso em 2 dos 4 anos (2021 e 2022), e a regra fixada antes de rodar pedia 3 ou 4. A autora decidiu seguir a regra. A tarefa é mantida em `benchmark_generalizacao/` em vez de apagada para que o notebook 02 continue reproduzível. A alternativa de avaliar os anos juntos, controlando o ano, foi registrada como pendência para o orientador (`tarefas-base-sylvio.md`, "Pendências para o orientador"). **Revisão de 01/12/2026:** o resultado acima é da faixa 950–1650 nm (I11). Com a I24, a ação 5 é refeita na faixa nova (DON de 1100 a 2499,5 nm; sêmolas de 901,5 a 1700,8 nm), com a mesma regra e o mesmo procedimento (I18), e **o resultado novo substitui este** (decisão da autora). O motivo para refazer é a mudança na definição da tarefa, decidida por razões que não dependem do resultado. Os CSVs de 30/11 estão guardados em `data/resultados/2026-11-30_faixa_950_1650nm/`. |
| I21 | 30/11/2026 | Ação 4: ao lado de cada N3 e S3 vai o valor esperado com um vizinho sorteado ao acaso (1 − Σ p_c² na classificação; 2·Var(y), com y em [0, 1], na regressão) e a razão entre os dois (`valor_sobre_acaso`). A conta ignora a exclusão das repetições. | O valor sozinho depende do número de classes e da distribuição do alvo, e não dá para comparar tarefas. Exemplo: a S3 do DON (0,008) parece menor que a da umidade (0,035), mas é 73% do acaso, contra 38% da umidade. A medida em si não muda. Escolha da autora. |
| I22 | 30/11/2026 | Ação 5, análises adicionais, que não mudam a decisão: (a) recall por classe e matriz de confusão, a partir das mesmas predições fora-do-fold; (b) na fibra, um segundo teste de permutação, com os blocos trocando de rótulo só dentro da mesma marca (*exchangeability blocks*, Winkler et al., 2014). | (a) A BA é uma média de recalls e esconde a classe 0% da fibra, que nunca é prevista. (b) A marca domina o espectro das sêmolas (N3 da marca 0,036), e a permutação fixada, entre marcas, pode deixar a distribuição nula larga demais. Ambas foram feitas depois de ver o resultado, por isso são só sensibilidade. Escolha da autora. |
| I23 | 01/12/2026 | Saem, dos dois lados, os pares com umidade e proteína idênticas: Cevada Grainit `26`/`32` e `31`/`51` (66 → 62); Trigo Grainit `17`/`294`, `27`/`262`, `214`/`247`, `220`/`225`, `272`/`273`, `302`/`304` e `312`/`313` (umidade 398 → 384, proteína 395 → 381); Cevada Perten `0039`/`0112`, `0066`/`0136`, `0067`/`0138` e `0068`/`0137` (150 → 142); Trigo Perten `0046`/`0133` (150 → 148). O duro × comum não muda (o par do trigo é da Suécia 2008). O notebook 01 confere que os dois alvos são iguais em cada par antes de tirar. | Vem da exploração de bases novas (`exploracao-nirs4all-datasets.md`, E12 e E22, com a evidência e o teste de permutação nas seções "Achado: pares…"). Dois alvos contínuos iguais ao mesmo tempo são difíceis de explicar sem ser a mesma amostra, e não dá para saber qual lado tem os metadados certos. Mesma lógica da I6. Conferido no raw em 01/12/2026. Decisão da autora. |
| I24 | 01/12/2026 | **Substitui a I11.** Cada tarefa usa a faixa completa da sua base (`sources/*_full.csv`), a partir do início do NIR que a fonte declara; quando a fonte não declara, a partir de 780 nm. Trigo DON: 400–2499,5 nm → **1100–2499,5 nm** (1401 → 2800 canais), o NIR declarado pelos autores. Sêmolas: 901,5–1700,8 nm (198 → 228 canais). Grainit e Perten não mudam (950–1650 nm é a faixa do instrumento). | Exploração, E5 (a janela 950–1650 nm veio do pacote do Sylvio, e a justificativa da I11 foi construída depois), E13 (cortar no início do NIR declarado pela fonte) e E43 (sem declaração, 780 nm, pela ISO 20473:2007, Tabela 1: visível 380–780 nm, IR-A 780–1400 nm). O DON declara: Nadeak et al. (2026, ChemRxiv, doi:10.26434/chemrxiv.15006267/v1), fonte da base, dizem que "spectra were truncated to the NIR range (1100-2499.5 nm)" (exploração, E49). É a mesma faixa em que eles identificaram os 4 outliers que removemos (`decisoes-don.md` §3). As sêmolas não têm fonte publicada que declare a faixa, mas começam em 901,5 nm, então nem o corte de 780 nm tira nada delas. Com isso, a ação 5 é refeita (ver I20) e a ação 4 recalculada. **Correção do mesmo dia:** a primeira versão desta decisão cortava o DON em 780 nm, dizendo que a fonte não declarava o início do NIR; o preprint mostrou que declara, e o corte passou a 1100 nm antes de qualquer execução. Decisão da autora. |
| I25 | 01/12/2026 | Todos os espectros das tarefas estão em absorbância. Nenhum precisou de conversão. | Exploração, E20 (todo espectro vai para absorbância antes do benchmark). Teste da banda da água (o mesmo da E20): a média no centro da banda menos a média dos ombros é positiva (pico, absorbância) em todas as bases. Grainit e Perten: conferido na exploração. Trigo DON, conferido em 01/12/2026 na faixa completa: moído +0,211 em 1450 nm e +0,191 em 1940 nm; intacto +0,233 e +0,129. Sêmolas (só 1450 nm, a faixa acaba em 1700): Renata +0,177, SM +0,127, Venturelli +0,173. |
| I26 | 01/12/2026 | Grainit (Zenodo 15838272), Perten (Zenodo 15838136) e Trigo DON (Zenodo 20931697) são CC-BY-4.0. As sêmolas não foram publicadas e não têm licença. O card do benchmark diz isso, e o dataset continua privado por causa das sêmolas. | Exploração, E3 e item 4 da mensagem para esta sessão: a API do Zenodo mostra CC-BY-4.0, e o "LicenseRef-not-cleared" do `metadata/datasets.csv` do raw está desatualizado. O depósito do DON foi identificado na exploração como a fonte da base (MD5 igual ao dos originais). |
| I27 | 01/12/2026 | Na seleção de modelo do benchmark, a grade de pré-processamento não tem "sem pré-processamento". Todo modelo recebe SNV, MSC ou derivada de Savitzky-Golay, e isso vale para o TabPFN (contexto e ajuste fino) e para os modelos de comparação (PLS, Ridge, PLS-DA). **Não muda** o PLS-DA de triagem da ação 5, que segue a I18 (só centragem, fixada antes do resultado), nem a medida de complexidade da ação 4. | Exploração, E44: uma base nova (pêssego) já vem centrada por espectro, e esses tratamentos deixam o centrado idêntico ao bruto. O escopo (só a seleção de modelo) foi confirmado pela autora em 01/12/2026. Ainda não há código: a seleção de modelo do benchmark não foi implementada. |

### Umidade do Trigo Perten: um mal-entendido (I10)

- **O que estava escrito:** o critério 6 de `tarefas-base-sylvio.md` diz que "a umidade do Trigo Perten sai do benchmark principal (decisão do orientador, 26/11/2026)", e as ações 0, 4 e 6 seguem essa regra.
- **O que se verificou:** a mensagem do orientador que trata das tarefas cita ano, espécie, marca e país, mas não a umidade do Trigo Perten. Também não há registro do motivo em nenhum outro arquivo do projeto, nem no histórico do git. Uma hipótese, não confirmada: a tarefa pode ter saído pela regra de "tarefa já resolvida" (r² ≥ 0,90 com um único comprimento de onda), que a autora havia proposto ao orientador. O próprio critério 6, porém, diz que "não há limiar de saturação".
- **Decisão:** incluir a tarefa. São 150 amostras, alvo `Moisture`, sem zeros.
- **Corrigido em 28/11/2026** em `tarefas-base-sylvio.md`: tabela de bases, critério 6 e ações 0, 4 e 6. A S3 continua sendo calculada nessa tarefa, só como descrição (I19).

### Faixa espectral (I11, substituída pela I24)

*Histórico. A I11 foi descartada em 01/12/2026 (I24). Os argumentos abaixo eram a justificativa da janela comum; a exploração de bases novas mostrou que a janela veio do pacote do Sylvio (`README.md` do raw, "Recorte espectral") e que a justificativa foi construída depois (exploração, E5).*

- **O que muda:** a escolha só afeta duas bases. No Grainit e na Perten, o arquivo completo e o recorte são iguais (950–1650 nm).

  | Base | Recorte 950–1650 nm | Faixa completa |
  |---|---|---|
  | Trigo DON | 1401 canais | 400–2499,5 nm, 4200 canais |
  | Sêmolas | 198 canais | 901,5–1700,8 nm, 228 canais |

- **Por quê:**
  1. **É a única faixa que todas as bases cobrem.** O AuroraNIR do Grainit mede de 950 a 1650 nm (planilhas `*_sensAIfood_Grainit_metadata.xlsx`, campo "Wavelength Range"), e a Perten também (`metadata/spectral_windows.csv`). Com o recorte, todas as tarefas cobrem a mesma região física. O que varia entre as bases é a grade (2, 5, 0,5 nm e irregular), e é a isso que o modelo deve ficar agnóstico (I4). Com a faixa completa, o DON e as sêmolas trariam regiões que nenhuma outra base de teste tem.
  2. **Há precedente em transferência entre instrumentos.** Yang et al. (2023) transferem calibrações de um espectrômetro de bancada (FOSS 6500, 400–2498 nm) para o mesmo AuroraNIR do Grainit (950–1650 nm). O resumo cita uma etapa de "trimming" dos espectros; falta conferir no texto completo como ela foi feita.
  3. **O recorte de faixa é prática comum.** Na própria referência do DON (Almoujahed et al., 2025, arquivo `papers/muhammad-predicao-don-trigo-usando-ml.pdf`), o espectro foi cortado para 400–1650 nm antes da modelagem, nesse caso para tirar as bordas ruidosas do sensor. **Correção de 01/12/2026 (exploração, E49):** este argumento estava errado. Almoujahed et al. (2025) não é a referência da nossa base, e sim outro conjunto de dados (95 amostras da Lituânia e da Bélgica, espectrômetro Tec5 de 305–1700 nm). O corte deles vale para aquele sensor, não para o Foss DS2500 da base Trigo DON, cuja fonte é Nadeak et al. (2026).
  4. **É coerente com os documentos e o pacote.** `decisoes-don.md` descreve a base como "1401 canais em 950–1650 nm", e o pacote do Sylvio padroniza essa janela ("Recorte espectral" no `README.md` do raw).
- **O que se perde:** a parte visível e o NIR acima de 1650 nm no DON. A análise com a faixa completa pode entrar como análise secundária, se for de interesse.
- **Citar:**
  - Yang, X. et al. (2023). Forage calibration transfer from laboratory to portable near infrared spectrometers. *J. Near Infrared Spectrosc.* (conferir volume e páginas).
  - Almoujahed, M. B. et al. (2025). *Prediction of Deoxynivalenol contamination in wheat kernels and flour based on visible near-infrared spectroscopy, feature selection and machine learning modelling*. PubMed 39805244 (já citado em `decisoes-don.md`). Outro conjunto de dados, não a base Trigo DON (ver a correção no argumento 3).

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

### A2. Umidade de 4,11% no Trigo Grainit

- **O quê:** a amostra `370` (Rússia 2020) tem `Moisture = 4.11`. É a única abaixo de 8,4% na base. A seguinte é 8,42, e as outras da Rússia 2020 ficam entre 8,4 e 15. Está abaixo de toda a umidade das outras bases (o mínimo é 6,37%, na Cevada Perten).
- **Onde:** `datasets/sensaifood_grainit_wheat/samples.csv`.
- **Decisão:** fica (I13). Como a umidade dela entra na base seca, a proteína dessa amostra também depende desse valor.
- **No texto:** registrar como amostra atípica mantida. Quando o Trigo Grainit for a base de teste, ela cai no subconjunto de extrapolação (alvo fora da faixa da calibração).

### A3. País e ano coincidem na Cevada Grainit

- **O quê:** depois de tirar as duplicatas (I6), as 35 amostras da França são todas de 2021 e as 31 da Itália são todas de 2017.
- **Onde:** `datasets/sensaifood_grainit_barley/samples.csv`. O notebook 01 confere isso com um assert (seção 7.7).
- **Decisão:** nada a fazer nas tarefas. `cls_pais_cevada_grainit` e `cls_ano_cevada_grainit` são a mesma partição com nomes diferentes.
- **No texto:** registrar que, nessa base, não dá para separar o efeito de país do efeito de ano. O N3 das duas tarefas vai sair igual.
