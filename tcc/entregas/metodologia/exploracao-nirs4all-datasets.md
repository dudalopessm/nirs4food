# Exploração de bases novas: nirs4all-datasets

Iniciado em 30/11/2026. Objetivo: ver se bases do catálogo https://github.com/GBeurier/nirs4all-datasets podem somar às tarefas do benchmark ou criar tarefas novas, com meta de ~10 bases por tarefa no leave-one-base-out.

- **Notebook:** `src/fine-tuning/notebooks/03_explorar_nirs4all_datasets.ipynb`, com saídas salvas. Não escreve em `raw/`, `benchmark/` nem `benchmark_generalizacao/`. O que baixa fica em `src/fine-tuning/data/externo/`.
- **Versão do catálogo:** commit `5713d23` (26/11/2026), fixado no notebook.
- **O que o catálogo é:** só metadados (`card.json`, `card.md`, `croissant.json`, manifesto de hashes). Os espectros ficam na fonte original e precisam ser baixados base por base.

## Divergências entre o pedido desta etapa e os documentos

1. `resumo-criterios-tarefas.md` não existe. Os critérios estão em `tarefas-base-sylvio.md` ("Critérios").
2. A classificação DON ≥ 1000 µg/kg saiu do benchmark (I20).
3. O Zenodo 15838272 é o depósito do Grainit. O da Perten é o 15838136 (`raw/.../metadata/datasets.csv`, linhas 3 e 5).

## Decisões da autora nesta etapa (30/11/2026)

| # | Decisão |
|---|---|
| E1 | Para as bases novas, o critério 1 deixa de exigir que o alvo seja composição, contaminante ou uma das três classificações. Tarefas novas podem ser exploradas. |
| E2 | Milho entra no escopo. |
| E3 | A licença da Perten (Zenodo 15838136) é CC-BY-4.0, como diz a API do Zenodo (consulta de 30/11/2026, guardada em `data/externo/zenodo_15838136.json`). O `metadata/datasets.csv` do pacote do Sylvio ("No open SPDX license is shown on the Zenodo record") está desatualizado ou errado nesse ponto. |
| E4 | ~~Os pares com alvos iguais nas bases Perten (seção "Achado") ficam registrados aqui. Como tratá-los no benchmark ainda não foi decidido.~~ Decidido pela E12 (saem dos dois lados). |
| E5 | **A janela 950–1650 nm (I11) é descartada.** Cada base usa a faixa NIR que tem. Origem da janela: ela não foi inventada pelo Claude. Vem do pacote do Sylvio (`raw/NIRS4FoodPFN_Cereal_Pilot/README.md`, "Recorte espectral", linhas 17–19: "A janela de análise comum é 950–1650 nm inclusive"), e a I11 a adotou. A justificativa escrita na I11 foi construída depois. Esta decisão ainda não foi passada para `decisoes-implementacao-tarefas-sylvio.md` (ver "Consequências para o benchmark atual"). |
| E6 | O filtro "é alimento" fica, por enquanto. |
| E7 | ~~(substituída por E16)~~ As bases novas não precisam ter a proteína convertida para base seca nem o fator trocado para 5,6. |
| E8 | O critério 2 aceita "rótulo declarado pela fonte, sem publicação", com ressalva registrada na ficha. |
| E9 | Fazer uma busca dirigida por bases fora do catálogo (Zenodo, Mendeley Data, artigos de dados), para umidade, proteína e tarefas novas. |
| E10 | No teste, o contexto do TabPFN vem só das bases de calibração. A base de teste não tem nenhuma parte rotulada usada como contexto. |

| E11 | **D1:** a umidade da Perten continua como recebida (g/100 g), como no benchmark atual. A linha "Reference for moisture: Dry Basis" das planilhas é lida como referente à proteína, que é o que o comentário ao lado diz. A ambiguidade vai declarada no texto. |
| E12 | **D4:** os pares com alvos iguais saem **dos dois lados**, como na I6. São 14 linhas: na Cevada Perten, `0039`, `0112`, `0066`, `0136`, `0067`, `0138`, `0068` e `0137`; no Trigo Perten, `0046` e `0133`; no milho Perten, `0013`, `0100`, `0030` e `0083`. Motivo: são alvos contínuos iguais até a 3ª casa (umidade e proteína ao mesmo tempo), o que é difícil de explicar sem ser a mesma amostra; não dá para saber qual lado é o verdadeiro (no par `0030`/`0083`, país e ano divergem); e tirar só um lado exigiria adivinhar. O par do trigo é o menos claro (espectros distantes, 3,91 × a mediana) e sai pela mesma regra. **Aplicar no benchmark atual cabe à outra sessão** (notebook 01; Cevada Perten 150 → 142, Trigo Perten 150 → 148). |
| E13 | **Q1:** sem a I11, o trecho visível sai cortando cada base no início da faixa NIR que a própria fonte declara (no card, no artigo ou no depósito). Sem declaração, vale "não encontrado", e a base fica pendente. |
| E14 | **Q3:** por enquanto, não há tamanho mínimo de base. As bases pequenas são declaradas como limitação. |
| E15 | **Q4:** o C9 (espectros acessíveis e licença que permita uso em pesquisa) passa a ser critério formal. |

| E16 | **Q2:** converter tudo. Na tarefa de proteína, todas as bases (atuais e novas) ficam em base seca com N × 5,6, como no benchmark atual. Uma base nova só entra na proteína se der para converter: precisa da umidade de cada amostra (ou de a proteína já estar em base seca) e do fator N declarado. Esta decisão substitui E7. |
| E17 | **C1:** o TCC trabalha só com NIR. É o escopo do ajuste fino, não um filtro desta etapa. |
| E18 | **C9:** dados disponibilizados publicamente pelos autores, sem licença formal, bastam para uso em pesquisa. Com isso, a base 3 (`ucph_wheat_kernel_nit`) fica como "usar com ressalvas" na proteína. |
| E19 | **Q5:** no milho da Eigenvector entra só o instrumento `m5` (80 espectros), escolhido antes de qualquer resultado, como o DON moído. Critério: é o primeiro listado pela fonte e o usado por Zang (Mendeley Data 2019, doi:10.17632/gzvzb6mws4.1) quando escolheu um só. `mp5` e `mp6` ficam para análises de generalização entre instrumentos. |

| E20 | **Q6:** todos os espectros vão para absorbância, A = −log₁₀(R), com R em fração, antes do benchmark. A conversão é determinística e não usa o alvo, então não vaza informação. Pelo teste da banda da água (abaixo), só o café (%R) precisava de conversão entre as bases da época. **Atualização (30/11/2026):** as fichas posteriores acrescentam três: o leite do Zenodo 8263430 (transmitância em %), o leite MEMS (refletância, E41) e o tomate (log₁₀(1/R) com R em %, então A = x + 2). |
| E21 | O milho Grainit (`Corn_sensAIfood_Grainit.csv`, no nosso zip) entra nas tarefas de umidade e de proteína, com as métricas separadas por tipo de referência (P10). |
| E22 | A E12 (sair dos dois lados) vale também para os pares com umidade e proteína idênticas nas bases Grainit: milho (16 linhas, 187 → 171), **Trigo Grainit** (IDs 17, 294, 27, 262, 214, 247, 220, 225, 272, 273, 302, 304, 312, 313; umidade 398 → 384, proteína 395 → 381) e **Cevada Grainit** (IDs 26, 32, 31, 51; 66 → 62). Na cevada, os 2 pares estão no limite do acaso; saem por consistência. As mudanças no benchmark atual ficam para a outra sessão (notebook 01), avisada por mensagem em 30/11/2026. **Correção de 30/11/2026:** os pares 25/132 (milho) e 302/304 (trigo) entraram depois. O teste anterior não os achou por erro numérico (ver "Achado: pares com umidade e proteína idênticas nas bases Grainit"). |
| E23 | **Q7:** rótulos previstos pelo próprio NIR do espectro (CRA-W "NIR XDS") saem, por serem circulares (C4). |
| E24 | **Q8:** o milho CRA-W sai: 546 espectros têm ID e ano diferentes nos dois arquivos (vínculo entre espectro e amostra quebrado). |
| E25 | **Q9:** no CRA-W, uma base por cereal, só com o NIRS5000 (referências de laboratório, mais amostras), escolhido antes de qualquer resultado, como na E19. O XDS do trigo e da cevada fica de fora; espelta e trigo duro, que só existem no XDS, usam o XDS. Fundamentação na literatura: ver "Por que uma base por laboratório × cereal (E19, E25)". |
| E26 | **Q10:** Córdoba entra só na umidade (proteína sem base nem fator declarados; E16 estrita). |
| E27 | **Q11:** as bases moídas de Córdoba (2, 7 e 12 amostras) não entram. |
| E28 | O trigo duro × trigo do CRA-W (XDS, só 2015, 2016 e 2019) entra como segunda base da classificação duro × comum. Ressalva: o arquivo "Wheat" não declara que é trigo comum (`Variety = unknown`). |
| E29 | Para ter tarefas de classificação com várias bases (exigidas pelo objetivo geral da contextualização v2: "em tarefas de regressão e de classificação"), a autora aceita **refazer os rótulos** das bases em classes genéricas comuns entre matrizes (ex.: "acima do limite × abaixo do limite"), com o limite de cada matriz tirado de norma ou regulamento. Isso resolve a restrição da E10. |
| E30 | **Q12:** o limite de umidade da classificação vem do Reg. (UE) n.º 1272/2009, Anexo I: trigo comum, trigo duro e cevada 14,5%; milho 13,5%. |
| E31 | **Revogada pela E52 (03/12/2026).** ~~**Q13:**~~ a classificação "umidade acima × abaixo do limite" (opção A) entra no benchmark. As 8 bases que passam no C5 (≥ 5 amostras por classe) são: Perten trigo, milho e cevada; Grainit trigo e milho; CRA-W trigo, cevada e trigo duro. |
| E32 | **Resolvida pela E54 (03/12/2026): a classificação do DON foi encerrada.** **Q14:** a revisão da I20 (DON acima do limite como classificação, agora junto com o milho com micotoxinas) vai para o orientador, como pendência. |
| E33 | **Q15:** a tarefa de açúcares fica restrita a **SST/°Brix de fruta** (manga, pêssego, ameixa, cucurbitáceas e maçã: 5 bases). Açúcar do marzipã, lactose do leite e extrato da cerveja ficam de fora dela, por serem grandezas diferentes. Busca de mais bases em andamento. |
| E34 | **Q16:** entram as duas tarefas de adição: regressão "% adicionada ou adulterante" (azeite, hambúrguer, mel, sêmolas) e classificação "sem adição × com adição" (hambúrguer, sêmolas, mel). |
| E35 | **Q17:** amilose/amido, tempo de armazenamento, acidez, vitamina C, firmeza e gordura ficam abertas, sem decisão; a busca continua para elas. |
| E36 | **Q18:** o tomate (Zenodo 10633732) entra como **uma base só**, com os 5 conjuntos (mesmo laboratório, instrumento e referência; mesma lógica da E19 e da E25). Os 2 frutos repetidos entre abas saem dos dois lados (650 → 646). |
| E37 | **Q19:** da maçã FT-NIR (Mendeley bbhnwymkx7), entra só o `apple2` (120 maçãs × 2 lados, eixo nos CSVs brutos, grupo = maçã). O `apple1` fica de fora, porque não tem eixo espectral. |
| E38 | **Q20:** da maçã ensacada (Mendeley psg85kd2md), entra só o espectro `after_removal_equator` (sem o saco, medido no dia da SST). |
| E39 | **Q21:** a uva 'Summer Black' (Mendeley wbvby5727y e nbxhnxjbpd) **fica de fora**. A planilha não tem comprimento de onda, e não há fonte para inferi-lo: não há artigo, a câmera não é identificada, e a planilha (641 bandas) é um recorte do cubo (728 bandas) sem dizer quais bandas ficaram. Volta se os autores informarem o eixo. Com isso, a SST fica com 7 bases e a firmeza com 1. |
| E40 | **Q22:** do leite MEMS (Zenodo 5525748), entra só o módulo **NIRONE 2.0 (SE20, 1550–1950 nm)**, escolhido antes de qualquer resultado. Motivos: cobre as bandas C–H de ordem baixa ligadas à gordura (Uusitalo et al., 2021, §3); tem menos ruído entre varreduras que o SE25; Uusitalo et al. (2021) não acham diferença significativa entre os módulos para gordura. O modo (refletância ou transmissão) fica para a Q23. **Correção de 30/11/2026:** a primeira versão desta linha dizia "transmissão", com base em Aernouts et al. (2011), mas o resumo desse artigo dá a refletância como melhor para gordura (ver a apuração da Q22). |
| E41 | **Q23:** do NIRONE 2.0, entra o modo **refletância** ("Reflection SE20"). **Fundamentação revista após ler o artigo inteiro (30/11/2026):** a literatura **não** separa os dois modos para gordura. Na Tabela 3 de Aernouts et al. (2011), a transmitância de 1000–2500 nm (RMSEP 0,043) e a refletância de 1000–1700 nm (0,047) ficam no mesmo grupo estatístico; a refletância deles só cobre até 1711 nm; e a conclusão recomenda a refletância pela montagem mais simples, não por exatidão. Uusitalo et al. (2021) também não acham diferença entre os modos do NIRONE 2.0 para gordura. O critério que sobra, sem usar desempenho, é o **ruído entre varreduras**, menor na refletância (0,0034 × 0,0080 em absorbância). A decisão anterior citava o resumo de Aernouts como se a refletância fosse melhor. **Confirmada pela autora em 01/12/2026:** fica a refletância, pelo menor ruído. Na escrita, Aernouts et al. (2011) e Uusitalo et al. (2021) sustentam que os modos se equivalem para gordura; o ruído é medição nossa (notebook, seção 25), porque Aernouts não compara o ruído dos modos (só cita a razão sinal-ruído para cortar faixas). |
| E42 | **Q24 (01/12/2026):** a manga **sai**, junto com a Hayati. Munawar et al. (2019): 120 de 186 linhas estão em blocos de espectros idênticos com SST diferente, então o vínculo entre espectro e fruto está quebrado (mesmo caso da E24). Hayati: mesmos espectros, rótulos de acidez e vitamina C incompatíveis (C6). Acidez e vitamina C ficam sem base. |
| E43 | **Q25 (01/12/2026):** quando a fonte não declara o início do NIR, o corte do visível é **780 nm**, pela ISO 20473:2007, Tabela 1 (cláusula 2): visível 380–780 nm; infravermelho próximo (IR-A) 780–1400 nm. Conferido no texto da norma. Complementa a E13 (que continua valendo quando a fonte declara). Primeira aplicação: cucurbitáceas, 96 canais de 780 a 1065 nm; a SST passa a 6 bases. |
| E44 | **Substituída pela E53 (03/12/2026): a grade passa a seguir Reiter et al. (2026) e permite "None".** **Q26 (01/12/2026):** a grade de pré-processamento da CV **não inclui "sem pré-processamento"**; só tratamentos que removem uma constante por espectro (SNV, MSC, derivadas). Com isso, o pêssego já centrado fica idêntico ao bruto depois do tratamento (notebook 03, §27d: diferença ≤ 3 × 10⁻¹⁵) e **entra**, com as ressalvas da E8 (sem instrumento nem método de referência). A SST fica com 6 bases. **Escopo:** vale para a grade de pré-processamento da seleção de modelo do benchmark (TabPFN, PLS, Ridge e PLS-DA na comparação). Não muda o PLS-DA de triagem da ação 5, que segue a I18 (só centragem, fixada antes do resultado) e não usa o pêssego; também não muda a medida de complexidade da ação 4. |
| E45 | **Marzipã (01/12/2026):** entra o **NIRSystems 6500 com copo** (450–2448 nm; 780–2448 nm depois da E43), escolhido antes de qualquer resultado pelo uso corrente da base: é o conjunto distribuído como `Marzipan` no pacote R ChemoSpec (Hanson, "Interfacing ChemoSpec to PLS", 2021: "the data recorded on the NIRSystems 6500 instrument", 450–2448 nm, 32 espectros) e um dos dois usados por Genkawa et al. (2015), *Appl. Spectrosc.* 69(12), doi:10.1366/15-07905 (6500 e Bomem MB 160). Os outros quatro set-ups ficam para análises entre instrumentos, como na E19. |
| E46 | **DON = 0 no milho (01/12/2026):** as 3 amostras com DON = 0 (de 259) **saem**. O depósito tem valores positivos a partir de 0,2 µg/kg, então não há limite de reporte visível, e a regra do LOQ/2 do Trigo DON (1,95 µg/kg, `decisoes-don.md` §2) não se aplica. A exclusão não exige inventar um limite e é a mesma análise de sensibilidade já prevista no `decisoes-don.md`. Fica 256 amostras. |
| E47 | **Umidade acima de 30% no trigo duro CRA-W (01/12/2026):** os 20 valores entre 42,4 e 59,3% (de 170 no arquivo `WheatDurum_..._Moist_170_XDS`; referência "Moisture Dickey John (raw)", safras 2022–2024) **saem**, junto com os 20 zeros (I7), e ficam 130. Fundamento: (1) a distribuição tem um vazio de 23,4 a 42,4%, sem nenhum valor intermediário, o mesmo padrão do trigo XDS (seção 11.4), o que indica outra grandeza ou outra escala misturada na coluna; (2) 19 dos 20 passam de 45%, o limite superior da faixa de medida dos medidores de bancada da Dickey-John (GAC 2500-INTL: "Moisture range 5 to 45% (grain dependent)", ficha técnica do fabricante; o modelo usado pelo CRA-W não é declarado). **Correção:** umidade acima de 30% não é impossível em grão de trigo; na maturidade fisiológica o grão tem 30–40% (Calderini et al., 2000, *Agron. J.* 92:895, média de 37%). A exclusão se apoia no vazio da distribuição e na faixa do medidor, e não na fisiologia. |
| E48 | **Pitaia (01/12/2026, confirmada pela autora):** entra como uma base em **tempo de armazenamento** (dia 0–25), **SST** (7ª base) e **acidez titulável** (1ª base). Fonte: `matriz do NIR com resposta_ com Inidice_de_maturacao.xlsx`, aba `Sheet1` (notebook 03, §30). A acidez desta planilha bate com a Tabela 1 de da Silva Ferreira et al. (2023): mínimo 0,09 e máximo 0,47 por dia, médias 0,35/0,22/0,15/0,11. **Unidade não declarada:** nem a Tabela 1 nem os métodos dão a unidade da acidez (só "Nielsen (2017), NaOH 0,1 M"); entra como rótulo declarado pela fonte com unidade desconhecida (E8). Com uma única base de acidez, isso não afeta comparação; se surgir outra base, a unidade precisa ser resolvida antes de juntar. A coluna `TTA` da planilha irmã (70,5–92,7) tem o mesmo máximo da umidade da Tabela 1 (92,65), mas o mínimo (70,5) fica abaixo do da tabela (78,61); como não tem rótulo confiável, a umidade da pitaia fica de fora. |
| E49 | **Confirmada pela autora em 01/12/2026: o DON declara o início do NIR e fica em 1100–2499,5 nm.** A fonte da base Trigo DON (Zenodo 20931697) remete a Nadeak, D. L.; Rennhofer, P.; Anlanger, M.; Sulyok, M.; Krska, R.; Freitag, S. (2026), *Model Population Analysis to Optimize Near-Infrared-Based Screening of Deoxynivalenol in Wheat*, ChemRxiv, doi:10.26434/chemrxiv.15006267/v1. Métodos: "Foss DS2500 … Vis-NIR benchtop spectrometer … (400 – 2499.5 nm, 0.5 nm spectral resolution)" e "Prior to outlier identification, spectra were truncated to the NIR range (1100-2499.5 nm)". Pela **E13** (cortar no início do NIR declarado pela fonte), o DON fica em **1100–2499,5 nm (2800 canais)**, e não 780–2499,5 nm: a E43 (780 nm) só vale quando a fonte não declara. A I24 aplicou 780 nm dizendo que o DON não declara o início do NIR. **Outro ponto:** Almoujahed et al. (2025), citado na I11 e no `decisoes-don.md` §1, é outro conjunto de dados (95 amostras da Lituânia e da Bélgica, espectrômetro Tec5 de 305–1700 nm, cortado para 400–1650 nm por ruído nas bordas desse sensor); o corte deles não diz nada sobre o DS2500 da nossa base. |
| E50 | **DON, intacto × moído (01/12/2026, delegada pela autora):** fica o **moído** na análise principal e o intacto como secundária, reportada sempre ao lado. Lido o preprint completo de Nadeak et al. (2026): o intacto rende pouco mais (F1 0,64 × 0,62 nas médias marginais; efeito da moagem entre os menores dos 7 fatores, χ² 477), mas o moído ocupa os 9 primeiros lugares da Tabela S1, e o estudo é só de classificação. Trocar agora, depois de a ação 5 (moído) e a ação 4 (N3 dos dois) já terem sido vistas, abriria a crítica de escolha guiada pelo resultado. Limitação: no moído, o moinho (Perten LabMill na Áustria, Romer RAS na França) se confunde com o país. Detalhes em `decisoes-don.md` §1. |
| E51 | **Marzipã na umidade (02/12/2026, decisão da autora):** com o instrumento escolhido (E45, NIRSystems 6500 com copo, 780–2448 nm), o marzipã entra na regressão de umidade, e a tarefa passa de 17 para **18 bases**. Ressalvas: rótulo declarado sem método conhecido (E8; artigo pago, não lido); 32 amostras em 9 receitas (grupo = receita); umidade de 6,8 a 18,6% w/w. O açúcar do marzipã continua fora da SST (E33). |
| E52 | **Parecer do orientador (02/12/2026): a classificação "umidade acima do limite legal" sai.** Ela é derivada da regressão de umidade nas mesmas bases, e o orientador disse: "se está altamente correlacionada com outra variável, melhor não ter uma tarefa relacionada". Revoga a E31. A E30 (limites do Reg. (UE) 1272/2009) fica só como registro. Com isso, nenhuma classificação chega a 6 bases. |
| E53 | **Grade de pré-processamento conforme Reiter et al. (2026), Tabela 1 (03/12/2026, decisão da autora; substitui a E44 e corresponde à I29).** A Fase 1 inclui "None", e o TabPFN-Raw roda no espectro bruto. **Consequência para o pêssego:** a E44 só incluiu o pêssego porque a grade sem "None" tornava o espectro centrado idêntico ao bruto. Com "None", esse argumento deixa de valer. Na pipeline "None" e no TabPFN-Raw, o pêssego entra centrado, e as outras bases entram brutas. As pipelines com SNV, EMSC ou derivada continuam sem diferença. **Pendente de decisão da autora:** (a) tirar o pêssego da SST, que fica com 6 bases e continua testável; ou (b) manter o pêssego e declarar que, nas pipelines sem correção, ele difere das outras bases. Não há como recuperar o espectro bruto, porque a média por espectro não foi publicada. |
| E54 | **Parecer do orientador (02/12/2026): a classificação DON ≥ limite legal fica encerrada de vez**, sem a avaliação com os anos juntos. Fica documentada para a reunião com o Sylvio (I30). Resolve a E32. A regressão do DON (Trigo DON e milho) continua descritiva, com 2 bases. |
| E56 | **O pêssego sai da SST (03/12/2026, decisão da autora; resolve a pendência da E53).** O espectro publicado (nirpyresearch, `peach_spectra_brix.csv`) já vem centrado por espectro, e a média de cada espectro não foi publicada, então não há como recuperar o bruto. Com a grade de Reiter et al. (2026), que tem "None" na Fase 1 e o TabPFN-Raw (I29), o pêssego entraria centrado e as outras bases entrariam brutas. O modelo veria uma diferença que vem da distribuição do dado, e não da fruta. Na regressão com leave-one-base-out, isso afetaria tanto o teste no pêssego quanto o contexto quando ele está na calibração. A E44 o admitia só porque a grade antiga apagava essa diferença. A SST fica com **6 bases** e continua testável. |
| E57 | **Leite em transmitância (Zenodo 8263430) entra na gordura (03/12/2026; ficha no notebook 03b, seção 1).** O arquivo foi baixado e conferido pela primeira vez: a ficha anterior ("Base 10") era só do card, do depósito e do artigo. 1224 espectros de 41 vacas (grupo = vaca), sem espectros idênticos. **Eixo:** o CSV não traz comprimentos de onda; pelo artigo (Diaz-Olivares et al., 2023, *Data in Brief* 51:109767), são 256 pixels de 960 a 1690 nm a 2,86 nm/pixel, ou seja, λ = 960 + 2,863·(i − 1) nm. **Escala:** `Trans_Tot` é transmitância em %; em %T a banda da água em 1450 nm é vale (−1,00) e em A = −log₁₀(T/100) é pico (+2,34), então converte (E20). A absorbância chega a 5,06 em 1450 nm (T ≈ 0,001%), região de pouca luz; fica (I13). **Alvo:** gordura em % m/m, referência CombiFoss FT+ por ISO 9622 (infravermelho médio, P10). A proteína continua fora (E16). |
| E58 | **Pão (UCPH/ERDA) entra no tempo de armazenamento (03/12/2026; notebook 03b, seção 2).** `bread.mat`, objeto `NIRbread`: 324 espectros × 142 canais, 1008,8–1693,6 nm (passo 4,86 nm), sem espectros idênticos. Desenho completo: 3 tipos (Control, Ez1, Ez2) × 6 dias × 2 pães × 3 posições × 3 réplicas. **Alvo:** dias de armazenamento reais, pelo `classlookup` do arquivo: 1, 4, 7, 10, 14 e 21 (o código 1–6 não é o dia). **Grupo:** o pão (tipo × dia × pão, 36 grupos de 9 espectros), porque cada pão é medido em 9 pontos. **Escala:** absorbância. O espectro médio tem picos em ~1210 e ~1530 nm e vales em ~1130 e ~1330 nm; o contraste com ombros fixos em 1300/1600 nm sai pequeno porque a banda da água no miolo úmido é larga. **Licença:** nenhuma declarada; dados públicos dos autores bastam (E18). Citar Amigo et al. (2016), *Food Chem.* 208:318–325, como pede o ReadMe. |
| E59 | **Arroz (Sampaio et al., 2017) entra na amilose, com ressalvas (03/12/2026; notebook 03b, seção 3).** Arquivo `mmc3.mat` do suplemento (Elsevier), CC-BY. **Eixo corrigido:** as colunas estão em número de onda decrescente, e o `xaxis` vem crescente; com o eixo como está, a banda da água não aparece (1450 nm: −0,05), e invertido aparece (1450: +0,19; 1940: +0,24). A tarefa usa o eixo invertido em nm: 800,6–2781,6 nm, 1154 canais, todo acima de 780 nm. Absorbância. **Amostras:** `Xcal` + `Xtest` = 313 espectros, já sem os outliers que os autores tiraram por PCA (P2); o `SpectraTotal` (372) não é usado. **Grupo = valor de amilose:** não há ID, e cada amostra tem 2 espectros com a mesma amilose (média da duplicata). Agrupar pelo valor nunca separa os 2 espectros de uma amostra; no máximo junta amostras com a mesma amilose (split mais conservador). **Partição dos autores não é usada:** 52 valores de amilose aparecem na calibração e no teste deles, sinal de que espectros da mesma amostra ficaram dos dois lados (vazamento; Kapoor & Narayanan, 2023, L1.4). **Saem 5 espectros** (P3, como E24): espectros idênticos com amilose diferente (linhas 153/238: 17,3 × 17,9; 64, 65/212: 21,25 × 22,9). Ficam 308. Uma amostra tem amilose 0 (possível em arroz ceroso); fica (I13). Referência: iodo, ISO 6647-2. |
| E60 | **Abacate (Dryad 10.5061/dryad.98sf7m0rj) sai (03/12/2026; notebook 03b, seção 4).** O Dryad recusa o download sem login; o mesmo arquivo está no Zenodo 11202437, com SHA-256 igual ao digest do Dryad. O README chama os dados de absorbância, mas `Felix_2nd_ave.xlsx` tem valores de −0,0008 a 0,0016, 20% negativos e média por canal oscilando em torno de zero, o padrão de um espectro derivado (o nome é compatível com segunda derivada). Uma derivada não volta à absorbância, e a grade de Reiter ("None" e TabPFN-Raw) veria um dado já transformado. Mesma lógica da E56 (pêssego). O tempo de armazenamento fica com 2 bases (pão e pitaia). |
| E55 | **Parecer do orientador (02/12/2026): tarefas com menos de 6 bases podem ter teste estatístico**, pelo desempenho global (juntando as tarefas) ou por outros testes. Elas deixam de ser "só descritivas", e o teste será escolhido depois dos baselines. |


## Placar atual (03/12/2026, depois de E60)

Única contagem vigente. As outras tabelas de contagem do documento são históricas.

| Tarefa | Tipo | Bases | Quais | Situação das fichas |
|---|---|---|---|---|
| Umidade | regressão | **18** | benchmark atual e novas (Bases 1–9, Busca E9); marzipã incluído pela E51 | fichadas |
| Proteína | regressão | 11 | benchmark atual e novas convertíveis (E16) | fichadas |
| ~~Umidade acima do limite~~ | classificação | — | saiu pelo parecer do orientador (E52) | — |
| SST/°Brix de fruta | regressão | **6** | tomate (E36), maçã FT-NIR (E37), maçã ensacada (E38), cucurbitáceas (E43), ameixa, pitaia (E48); manga (E42) e pêssego (E56) fora | fichadas em 01/12/2026 |
| % adicionada ou adulterante | regressão | 4 | azeite, hambúrguer, mel, sêmolas (E34) | fichadas |
| Gordura | regressão | 4 | cacau, leite em transmitância (E57), leite MEMS (E40, E41), milho Eigenvector (óleo) | fichadas; leite em transmitância conferido no arquivo em 03/12/2026 |
| Sem adição × com adição | classificação | 3 | hambúrguer, sêmolas, mel (E34) | fichadas |
| Tempo de armazenamento | regressão | 2 | pão (E58), pitaia (E48); abacate fora (E60) | fichadas |
| Duro × comum | classificação | 2 | Perten, CRA-W (E28) | fichadas |
| DON | regressão | 2 | Trigo DON, milho com micotoxinas; a classificação foi encerrada (E54) | fichadas |
| Amilose/amido | regressão | 2 | arroz (E59), milho Eigenvector | fichadas |
| Acidez | regressão | 1 | pitaia (E48; acidez titulável 0,09–0,47, unidade não declarada); a manga sai (E42) | pitaia fichada em 01/12/2026 |
| Firmeza, zearalenona | regressão | 1 cada | ameixa; milho com micotoxinas | — |
| Vitamina C | regressão | 0 | a manga sai (E42) | — |

**A aplicar no benchmark:** a grade de pré-processamento de Reiter et al. (2026), com "None" (E53/I29), e os baselines da I28.

**Downloads:** `src/fine-tuning/notebooks/00_baixar_dados.ipynb` baixa e confere todas as bases do placar; o pacote do Sylvio (`data/raw/`) é copiado à mão.

**Pendências:** a classificação do DON fica para a reunião com o Sylvio (E54).

### Teste da escala espectral (E20)

Os metadados não dizem a escala. As planilhas da sensAIfood só trazem a geometria ("diffuse reflectance"), e os notebooks de exemplo rotulam o eixo como "Reflectance". Como teste físico, a água absorve forte perto de 1450 nm e de 1940 nm: em absorbância, o espectro médio tem um **pico** ali; em refletância, um **vale**. O contraste é a média no centro da banda menos a média dos dois ombros (1300/1600 nm e 1850/2050 nm). Notebook 03, seção 12.

| Base | Valores | Contraste 1450 nm | Contraste 1940 nm | Escala |
|---|---|---|---|---|
| **Controle:** cacau, log(1/R) declarado | 0,44–1,51 | +0,164 | +0,275 | absorbância |
| **Controle:** café, %R | 0,4–56,1 | −12,07 | −6,59 | refletância (%) |
| Perten cevada / milho / trigo | −0,08–0,93 | +0,16 / +0,25 / +0,25 | — | absorbância |
| Grainit cevada / milho / trigo | 0,14–1,31 | +0,13 / +0,28 / +0,22 | — | absorbância |
| Eigenvector `m5` | 0,03–0,88 | +0,179 | +0,179 | absorbância |
| Noz | 0,19–1,68 | +0,280 | +0,243 | absorbância |

Os controles se comportam como esperado, então o teste separa as duas escalas. O rótulo "Reflectance" dos notebooks de exemplo da sensAIfood se refere ao modo de medida, não à unidade. Os valores negativos da Perten (mínimo −0,077) são possíveis em absorbância, depois da correção pela referência; em refletância, não.

### Consequências dessas decisões

- **Benchmark atual (E5).** Sem o recorte, o DON passa de 1401 para 4200 canais (400–2499,5 nm) e as sêmolas de 198 para 228 (901,5–1700,8 nm); Grainit e Perten não mudam. Só que 400–780 nm é visível, não NIR. Com "só NIR", o DON precisa de um corte no início da faixa NIR (Q1, resolvida pela E13). A troca exige refazer as tarefas no notebook 01, rodar de novo o 02 e atualizar a I11. É trabalho da outra sessão.
- **Proteína (E7 com E10; resolvido pela E16, que converte tudo para base seca com N × 5,6).** O contexto vem só das outras bases, então o modelo prevê valores absolutos numa base que não viu. Proteína "as is" e em base seca diferem por 100/(100 − U), cerca de 1,13 com 12% de umidade. Misturar as duas convenções numa tarefa vira um viés sistemático de ~13% na base de teste. A questão Q2 pergunta se E7 vale também para as bases atuais ou se o alvo de cada base mantém só a convenção registrada.
- **Classificação (E10).** Com o contexto só das bases de calibração, a base de teste precisa usar o mesmo conjunto de classes das bases de calibração. A tarefa "identidade" (variedade, tipo de café, espécie), em que cada base tem as suas próprias classes, fica inviável. Só sobra classificação com rótulo comum entre bases (ex.: adulterado × puro).
- **Faixa do alvo (E10).** Uma base de teste com alvo fora da faixa das bases de calibração exige extrapolação (ex.: café em secagem até 52,5% de umidade, contra no máximo ~32% nos grãos). Isso não exclui a base, mas a parte fora da faixa deve ser reportada à parte, como no subconjunto de extrapolação de Reiter et al. (2026, seção 2.6).

## Triagem do catálogo

Notebook, seção 1. São 241 bases, 151 com fonte NIR. Depois dos filtros "tem NIR" e "é alimento" (E1, E2), sobram **24 candidatas** (tabela em 1.1).

- Nenhuma base tem DON, micotoxina, sêmola, fibra adicionada ou duro × comum.
- A única que cita o sensAIfood é a `perten_cereals_nir`.

## Base 1: `perten_cereals_nir`

Notebook, seção 2.

- **É o nosso zip.** O SHA-256 do `sensAIfood_Perten.zip` e dos 7 arquivos internos é igual ao do `raw/.../provenance/originals/sensAIfood_Perten.zip` (`datasets/perten_cereals_nir/raw/raw_manifest.csv` do catálogo).
- **Cevada e trigo:** descartados, porque são as nossas Cevada Perten e Trigo Perten (critério 4).
- **Milho (`Corn_sensAIfood_Perten.csv`): usar com ressalvas.** Está no nosso zip, mas o pacote do Sylvio não o usou. São 150 amostras de grão inteiro, medidas no Perten DA7200 (131) e no DA7250 (10); 9 não têm instrumento registrado. A faixa é 950–1650 nm, com passo de 5 nm (141 canais).
  - **Referência:** Kjeldahl para proteína e estufa para umidade. A proteína está em base seca, com N × 6,25 (planilha `Corn_sensAIfood_Perten_metadata.xlsx`).
  - **Qualidade:** nenhuma umidade ou proteína é zero. 9 amostras não têm instrumento, país nem ano, e 51 não têm país.
  - **Pares suspeitos:** dois pares parecem a mesma amostra (ver "Achado").

| Critério | Milho Perten | Motivo |
|---|---|---|
| 1 | passa | regressão de umidade e de proteína; milho está no escopo (E2) |
| 2 | passa com ressalva | a base da umidade é ambígua (dúvida D1); o par `0030`/`0083` tem país e ano diferentes |
| 3 | não se aplica | regressão |
| 4 | passa, com os pares suspeitos agrupados | não tem ID nem espectro igual a nenhum do trigo ou da cevada |
| 5 | passa | mesmo caso da Cevada e do Trigo Perten, que vêm do mesmo zip e já são bases separadas |

Esta tabela usa a numeração antiga (critérios 1 a 5 de `tarefas-base-sylvio.md`), anterior à lista C1–C10 deste documento: critério 1 = C3, 2 = C4, 3 = C5, 4 = C6, 5 = C7.

## Base 2: `ohpl_wheat_nir`

Notebook, seção 3. Fonte: pacote R OHPL (`github.com/nanxstats/OHPL`, `data/wheat.rda`, SHA-256 `e79f76cf…`), lido com o próprio R (R 4.6.2, `Rscript`, instalado em 30/11/2026 para a usuária) e exportado para CSV em `data/externo/ohpl_wheat_nir/`.

- **É o conjunto de trigo de Kalivas (1997)**, *Chemom. Intell. Lab. Syst.* 37(2):255–259, doi:10.1016/S0169-7439(97)00038-5. São 100 amostras, 1100–2500 nm com passo de 2 nm (701 canais), em log(1/R) (`man/wheat.Rd`). Os números batem com o card (proteína 7,75–14,28; 11,41 ± 1,11).
- **O pacote só tem a proteína.** O resumo de Kalivas fala de "protein and moisture content", mas a lista `wheat` traz só `x` e `protein`.
- **Não encontrados:** instrumento, método de referência, base da proteína (as is, seca ou 12–14%) e fator N. O texto completo é pago.
- **Licença:** GPL-3 para o pacote. A licença dos dados originais não foi encontrada.
- **Qualidade:** nada faltando, nenhum espectro idêntico. Os 15 pares com a mesma proteína são o esperado por acaso (cerca de 13), e os espectros desses pares estão longe uns dos outros.
- **Vazamento:** nenhum com as nossas bases.

| C1 | C2 | C3 | C4 | C6 | C7 | C9 | E16 |
|---|---|---|---|---|---|---|---|
| passa | passa | passa | não verificável | passa | passa | passa com ressalva | **não verificável** |

**Parecer após ler o artigo (`papers/kalivas-dataset.pdf`): descartar da tarefa de proteína.**

- O artigo não diz o instrumento, o método de referência, a base da proteína nem o fator N. A seção 2 (p. 256) só diz "100 wheat samples with specified protein and moisture content", "diffuse reflectance as log(1/R) from 1100 to 2500 nm in 2 nm intervals".
- Os dados vieram da Bran+Luebbe (Dr. H. Prüfer), que deu "permission for release of the spectra" (p. 259, agradecimentos). O artigo diz que estão "available for general use" (resumo). Isso resolve o C9.
- A distribuição original era o FTP `sun.mcs.clarkson.edu/pub/hopkepk/data`, que não existe mais. Lá estava a umidade, que o pacote OHPL não traz.
- "Three samples are duplicated in the calibration set" (p. 256, Tabela 1, nota b) quer dizer que as amostras 10, 43 e 97 foram usadas duas vezes na calibração do autor. Não são linhas repetidas no arquivo (confirmado: nenhum espectro idêntico).
- **E16 não passa:** sem a base e o fator, a proteína não pode ser convertida para base seca com N × 5,6.

| C1 | C2 | C3 | C4 | C6 | C7 | C9 | E16 |
|---|---|---|---|---|---|---|---|
| passa | passa | passa | passa com ressalva (rótulo declarado, sem método) | passa | passa | passa | **não passa** |

## Base 3: `ucph_wheat_kernel_nit`

Notebook, seção 4. Fonte: zip do ERDA/UCPH (`Wheat kernels .zip`, SHA-256 `2b2042e5…`), com `NITSingleSeed.mat` e um ReadMe.

- **É a proteína de grãos individuais de trigo.** O `.mat` não dá nome ao Y. O ReadMe cita Pedersen et al. (2002), *Appl. Spectrosc.* 56(9):1206–1214, doi:10.1366/000370202760295467, cujo resumo diz "calibration for protein content". Os números batem com o card (6,77–16,95; 9,958 ± 1,604).
- **NIT** (transmitância), 850–1048 nm, passo de 2 nm, 100 canais. Modelo do instrumento: não encontrado.
- **Amostras:** 523 grãos. A calibração tem 415 grãos, de 43 variedades ou misturas, de 2 locais na Dinamarca. A validação tem 108, de 11 variedades, de 1 local, medidos ~2 meses depois. O arquivo não traz a variedade de cada grão.
- **Qualidade:** nada faltando, nenhum espectro idêntico. Os pares de espectros mais próximos têm proteínas diferentes, então não são o mesmo grão.
- **Não encontrados:** método de referência, base e fator da proteína, licença (o ReadMe não declara licença; o card marca `NOASSERTION`).

| C1 | C2 | C3 | C4 | C6 | C7 | C9 | E16 |
|---|---|---|---|---|---|---|---|
| passa | passa | passa | passa com ressalva | passa | passa | **não verificável** | **não verificável** |

**Parecer após ler o artigo (`papers/pedersen-et-al-2002-…-(eisc).pdf`): usar com ressalvas, se a licença (C9) for aceita.**

O que o artigo diz (p. 1209, "Spectra Recordings" e "Protein Determination in Single Kernels"):

- **Instrumento:** Infratec 1255 Food and Feed Analyzer (Tecator), transmitância de 850 a 1050 nm. Cada espectro é a média de 3 leituras do mesmo grão; o arquivo já traz a média (uma linha por grão).
- **Referência:** Kjeldahl modificado (AACC 46-12) em cada grão. A umidade foi medida no SKCS 4100 (Perten), "necessary for calculation of protein content in dry matter".
- **Base e fator:** **base seca**, com **N × 5,7** ("The protein content is reported as 5.7 times the total nitrogen content"; incerteza "0.16% (percent protein content in dry matter)"). A conversão para a E16 é só trocar o fator: × 5,6/5,7.
- **Ressalva na base seca:** o próprio artigo atribui a proteína mais alta do conjunto de teste a "a certain loss of moisture during the additional storage period" (p. 1209, "Protein Content"). Em base seca, a perda de umidade não deveria mudar a proteína, então a frase contradiz a base declarada. Vale a declaração explícita ("in dry matter"), e a contradição vai como limitação.
- **Tabela I do artigo:** calibração 415 grãos, média 10,0%, de 6,8 a 15,2%; teste 108 grãos, média 9,8%, de 7,0 a 17,0%. Bate com o arquivo (6,77–16,95).
- **Licença:** o artigo diz que os dados foram "made available on the World Wide Web (… www.models.kvl.dk)" (p. 1208), mas não dá licença. O C9 continua dependendo de uma decisão: aceitar "disponibilizado publicamente pelos autores, sem licença formal" como suficiente para uso em pesquisa?

| C1 | C2 | C3 | C4 | C6 | C7 | C9 | E16 |
|---|---|---|---|---|---|---|---|
| passa | passa | passa | passa (Kjeldahl por grão, documentado) | passa | passa | passa (E18) | passa (× 5,6/5,7) |

**Diferenças de domínio a declarar:** proteína de um grão contra a do lote; NIT de 850–1050 nm, sem sobreposição com a faixa de 1100–2500 nm de outras bases.

## Base 4: `corn_eigenvector_nir`

Notebook, seção 5. Fonte: `https://www.eigenvector.com/data/Corn/corn.mat` (SHA-256 `e28fd4be…`).

- **O que é:** 80 amostras de milho, cada uma medida em 3 espectrômetros NIR ("m5", "mp5", "mp6", modelos não informados), de 1100 a 2498 nm com passo de 2 nm (700 canais). Alvos: umidade (9,4–11,0), óleo (3,1–3,8), proteína (7,7–9,7) e amido (62,8–66,5).
- **Origem e licença:** "originally taken at Cargill. Many thanks for Mike Blackburn for letting us distribute it" (campo `information` do `.mat`). Há permissão de distribuição, mas não licença formal.
- **Não encontrados:** método de referência, unidades, base e fator N. O `.mat` só traz os rótulos; a página da Eigenvector e os artigos que usam a base repetem a mesma descrição.
- **Indício, não declaração:** os 4 alvos somam ~87%, e o amido (64,7%) é o amido típico em base seca (~72%) × 0,9. Isso sugere que tudo está como recebido, com ~10% de umidade. Não serve para a E16, que pede a base declarada.
- **Qualidade:** nada faltando, nenhum espectro idêntico em nenhum instrumento, nenhuma amostra com os 4 alvos iguais.

| | C1 | C2 | C3 | C4 | C6 | C7 | C9 | E11 / E16 |
|---|---|---|---|---|---|---|---|---|
| Umidade | passa | passa | passa | passa com ressalva | passa | passa (3 instrumentos = 1 base) | passa com ressalva | ressalva: base não declarada, faixa plausível como recebida |
| Proteína | passa | passa | passa | passa com ressalva | passa | passa | passa com ressalva | **não passa** (sem base nem fator) |

**Decisão proposta:** umidade, usar com ressalvas; proteína, descartar. Óleo e amido contam para as tarefas novas.

**Questão Q5 (como entram os 3 instrumentos):** as 80 amostras ficam todas. A escolha é de **qual instrumento**, e cada um mediu as mesmas 80. Os modelos dos instrumentos **não foram encontrados**: o `.mat`, a página da Eigenvector e os artigos que usam a base só dizem "3 different NIR spectrometers" (m5, mp5, mp6). Opções: (a) um instrumento só, escolhido antes de qualquer resultado, como foi feito com o DON moído; ou (b) os 240 espectros, agrupados por amostra. A (b) aumenta os dados, mas dá peso triplo a essa base na calibração. A recomendação é (a), pelo precedente do DON.

## Base 5: `dryad_walnut_moisture_nir_manual`

Notebook, seção 6. Depósito: Dryad doi:10.5061/dryad.xksn02vfp (CC0). O Dryad exige login para baixar, então o arquivo veio do espelho no Zenodo (record 4609414), e o SHA-256 bate com o declarado pelo Dryad (`dd3f21a5…`). Artigo: Peng, D. et al. (2021). Nondestructive detection of moisture content in walnut kernel by near-infrared diffuse reflectance spectroscopy. *J. Spectrosc.* 2021:9986940, doi:10.1155/2021/9986940 (acesso aberto).

- **O que é:** amêndoa de noz moída e peneirada (10 mesh), 136 amostras. FOSS NIRS DS2500, 780–2498 nm, passo de 2 nm (860 canais), média de 3 leituras.
- **Referência:** estufa, pela norma GB/T 14489.1–2008, medida logo depois do espectro (artigo, seção 2.2).
- **Unidade trocada:** o cabeçalho diz "moisture content/%", mas os valores vão de 0,01195 a 0,09915. O artigo dá 1,20–9,92% (média 5,55%), então o arquivo traz **fração**, e é preciso multiplicar por 100. A base (como recebida ou seca) não está escrita.
- **Estrutura:** **origem única** (Aksu, Xinjiang). A variação de umidade foi **criada em laboratório**, por absorção de água num recipiente fechado a 20 °C (Dryad, "methods"). Não há IDs de amostra nem de lote.
- **Duplicata provável:** as colunas 120 e 121 têm a mesma umidade (0,07235), são vizinhas mútuas e formam o par mais próximo da base (0,08 × a mediana). Saem os dois lados (E12), e a base fica com 134. Os outros 11 pares com a mesma umidade têm espectros distantes e são coincidência.

| C1 | C2 | C3 | C4 | C6 | C7 | C9 | E11 |
|---|---|---|---|---|---|---|---|
| passa | passa | passa | passa | passa | passa | passa (CC0) | passa com ressalva (base não escrita; × 100) |

**Decisão proposta:** usar com ressalvas. Declarar no texto: (1) umidade condicionada artificialmente numa origem só; (2) produto moído, contra grão inteiro nos cereais; (3) faixa de 1,2–9,9%, quase toda abaixo da dos cereais, então, como base de teste, boa parte é extrapolação (A2).

## Base 6: `mendeley_cocoa_beans_moisture_fat_nir`

Notebook, seção 7. Depósito: Mendeley Data doi:10.17632/7734j4fd98.1 (CC-BY-4.0). Artigo: *Data in Brief* 29:105251 (2020), doi:10.1016/j.dib.2020.105251, "Data analysis on near infrared spectroscopy as a part of technology adoption for cocoa farmer in Aceh Province, Indonesia". Contribuidores no Mendeley: agussabti, A. A. Munawar, Rahmaddiansyah, P. Satriyo. **Conferir a lista de autores no PDF antes de citar.**

- **Download:** o servidor do Mendeley devolveu HTTP 502 no download automático (30/11/2026). A autora baixou o `.xlsx` à mão, e o SHA-256 bate com o da API do Mendeley (`5942a74f…`).
- **Arquivo:** 72 linhas (`sample Num` 1–72), 1557 canais de 999,9 a 2500,2 nm (passo irregular, 0,3 a 2,4 nm), `Moisture Content (%)` e `Fat Content (%)`. Não há coluna de lote nem de dias de fermentação. Nada faltando.
- **Espectros copiados:** há **dois pares de espectros idênticos com alvos diferentes**: amostras 9 e 58 (umidade/gordura 8,59/41,25 × 8,21/40,63) e 24 e 43 (9,29/39,91 × 11,99/41,70). Dois lotes não dão espectros idênticos bit a bit, então um espectro foi copiado para a linha errada. Não dá para saber qual lado está certo: saem os 4 (I6, E12), e a base fica com **68**.
- **O que é** (artigo, "Specifications Table"): 72 lotes de 50 g de amêndoas de cacau **inteiras**, de agricultores de Pidie Jaya (Aceh, Indonésia), fermentadas por 3, 5 ou 7 dias "in order to obtain different moisture content (MC) and fat content (FC)".
- **Instrumento:** "self-developed portable near infrared spectroscopy (FTIR PSD i15)", log(1/R), 1000–2500 nm, 32 varreduras.
- **Referência:** umidade por gravimetria, em duplicata, com média. Gordura por Soxhlet (n-hexano, 95 °C, 6 h), em duplicata. A base das duas (como recebida ou seca) não é dita no trecho lido.
- **Tarefas:** umidade (6,74–12,08%) soma à umidade; gordura (35,3–45,8%) conta para a tarefa nova de gordura.
- **Ressalva:** instrumento construído pelos autores, sem modelo comercial.

| C1 | C2 | C3 | C4 | C6 | C7 | C9 | E11 |
|---|---|---|---|---|---|---|---|
| passa | passa | passa | passa | passa | passa | passa (CC-BY-4.0) | passa com ressalva (base não dita) |

**Decisão proposta:** umidade, usar com ressalvas (68 amostras); gordura, contar para a tarefa nova.

## Base 7: `mendeley_coffee_drying_ftnir_moisture`

Notebook, seção 8. Depósito: Mendeley Data doi:10.17632/7c6gx7rr6d.1 (CC-BY-4.0); arquivos `FTNIR_Data.xlsx` e `Moisture_values.xlsx`, com SHA-256 conferido contra a API. Artigo: Ordoñez-Lozano, S.; Collazos-Escobar, G. A.; Bahamón-Monje, A. F.; Gutiérrez-Guzmán, N. (2025). Monitoring moisture content in parchment coffee beans during drying using Fourier transform near infrared (FT-NIR) spectroscopy. *Data in Brief* 59:111436, doi:10.1016/j.dib.2025.111436.

- **O que é:** café em pergaminho do Huila (Colômbia), despolpado, fermentado por 24 h e seco num secador mecânico a 40 °C. "Moisture content gravimetrically monitored at various drying times" (artigo, seção 4).
- **Instrumento:** PerkinElmer Spectrum Two N, InGaAs, refletância difusa com acessório rotativo, 12000–4000 cm⁻¹ (833–2500 nm), intervalo de 4 cm⁻¹, resolução de 8 cm⁻¹, 64 varreduras.
- **Referência:** estufa a 105 °C por ~24 h, norma colombiana NTC 2325, **base úmida** (8,5–52,5%).
- **Grupos:** 20 amostras (M 1 … M 20), com várias leituras cada, em pontos diferentes da superfície. As leituras da mesma amostra ficam no mesmo grupo (P1).
- **Inconsistências:**
  1. Os espectros têm `M 21` (3 leituras), sem umidade: sai, e sobram 73 espectros, o mesmo número do card.
  2. O artigo diz "three replicates", mas há de 1 a 5 leituras por amostra.
  3. A umidade volta a ~51% em `M 10` e `M 18`, o que sugere mais de uma corrida de secagem; nem o artigo nem a planilha registram isso.
- **Escala espectral:** os valores vão de 0,4 a 56, em escala de %R. Outras bases estão em log(1/R) (questão Q6).

| C1 | C2 | C3 | C4 | C6 | C7 | C9 | E11 |
|---|---|---|---|---|---|---|---|
| passa | passa | passa | passa | passa | passa (agrupado por amostra) | passa (CC-BY-4.0) | passa (base úmida) |

**Decisão proposta:** usar com ressalvas. Declarar: só 20 grupos; pontos de uma cinética de secagem do mesmo café, não lotes independentes; umidade até 52,5%, muito acima dos cereais (extrapolação como base de teste, A2).

**Questão Q6 (escala espectral):** as bases chegam em escalas diferentes: log(1/R) (cacau, noz, Kalivas), %R (café) e outras ainda a conferir (Perten, Grainit, milho da Eigenvector). Converter tudo para absorbância, A = −log₁₀(R), com R em fração, antes do benchmark? Ou deixar cada base na escala original, como a grade (I4)? A conversão é determinística e não usa o alvo, então não vaza informação.

## Base 8: milho Grainit (no nosso próprio zip)

O `provenance/originals/sensAIfood_Grainit.zip` tem também `Corn_sensAIfood_Grainit.csv` e `Corn_sensAIfood_Grainit_metadata.xlsx`, que o pacote do Sylvio não usou (o mesmo aconteceu com o milho da Perten). Não está no catálogo do nirs4all.

- **O que é:** 187 amostras de milho em grão, AuroraNIR, 950–1650 nm, passo de 2 nm (351 canais), absorbância (teste E20). Itália 2016 (112), Itália 2017 (59), França 2021 (16). Sem zeros, sem IDs repetidos, sem espectros idênticos.
- **Referência** (planilha): "Infratec (Italy), Oven for the other countries" (proteína) e "Infratec (Italy), Kjeldahl for the other countries" (umidade). São os mesmos métodos trocados das outras planilhas Grainit (`decisoes-grainit-perten.md` §4), e **171 das 187 amostras têm como referência a leitura de outro NIR** (P10).
- **Unidades:** proteína "% as is"; "Reference for moisture: % as is". A umidade como recebida é **explícita** aqui. A proteína converte para base seca com a umidade de cada amostra; o fator não é declarado e se assume 6,25, como no resto do Grainit (`decisoes-grainit-perten.md` §2). Então a E16 passa, com a mesma ressalva do Grainit atual.
- **Faixas:** umidade de ~15 a 38,3% (mediana 20,3%, milho recém-colhido); proteína de ~6 a 8,7% como recebida.
- **Pares com alvos iguais:** ver o achado abaixo. Pela E12, saem 16 linhas, e a base fica com 171.

| C1 | C2 | C3 | C4 | C6 | C7 | C9 | E11 / E16 |
|---|---|---|---|---|---|---|---|
| passa | passa (E2) | passa | passa com ressalva (Infratec em 171) | passa | passa | passa (Zenodo 15838272: CC-BY-4.0, API consultada em 30/11/2026) | passa (umidade como recebida declarada; proteína convertível) |

**Decisão proposta:** usar com ressalvas, em umidade e em proteína, com as métricas separadas por tipo de referência (P10). Licença: o Zenodo 15838272 ("2) sensAIfood … (Grainit set)") é CC-BY-4.0, como o da Perten. Isso também vale para as bases Grainit atuais, e o aviso de "uso restrito" do card do benchmark está errado para elas.

## Base 9: `ucph_marzipan_multi_instrument_spectroscopy`

Notebook, seção 9. Fonte: `Marzipan.zip` do ERDA/UCPH (SHA-256 `acd8949a…`). Artigo: Christensen, J.; Nørgaard, L.; Heimdal, H.; Pedersen, J. G.; Engelsen, S. B. (2004). Rapid spectroscopic analysis of marzipan — comparative instrumentation. *J. Near Infrared Spectrosc.* 12(1):63–75, doi:10.1255/jnirs.408 (pago; não lido).

- **Amostras:** 32 = **9 receitas** (a–i) com 2 a 5 lotes cada ("First character refers to recipe (marzipan type), second refers to batch number", `sampleinfo` do `.mat`). Os lotes da mesma receita têm alvos quase iguais (ex.: receita a, açúcar 32,7–34,9), então o **grupo é a receita** (9 grupos).
- **Alvos:** umidade (6,8–18,6) e açúcar (32,7–68,7), em "w/w %" (`info` do `.mat`).
- **Instrumentos:** as mesmas 32 amostras em 5 set-ups NIR: NIRSystems 6500 com copo (450–2448 nm), NIRSystems 6500 com sonda (850–2048), Infraprover II FT-NIR (1051–2148), Bomem MB160 FT-NIR (850–2443) e Infratec 1255 NIT (850–1048). Há ainda um filtro com 19 comprimentos de onda (só 15 amostras) e um MIR, que sai por C1.
- **Não encontrados:** métodos de referência da umidade e do açúcar (estão no artigo pago).
- **Licença:** não declarada; dados publicados pelos autores (E18).

| C1 | C2 | C3 | C4 | C6 | C7 | C9 | E11 |
|---|---|---|---|---|---|---|---|
| passa (só NIR) | passa | passa | passa com ressalva (E8: rótulo declarado, método desconhecido; ver atualização abaixo) | passa | passa (grupo = receita) | passa (E18) | não verificável |

**Atualização (30/11/2026):** o PDF do artigo não está acessível (pago). Pela E8, umidade e açúcar entram como "rótulo declarado pela fonte" ("w/w %", `info` do `.mat`), com a ressalva de método desconhecido. Tarefas: umidade e açúcar (nova). Instrumento escolhido pela E45: NIRSystems 6500 com copo. Ressalva: com 9 grupos, a base é pequena como base de teste.

## Base 10: `zenodo_milk_composition_transmittance_nir`

Notebook, seção 10. Depósito: Zenodo 8263430 (CC-BY-4.0). Artigo: "Near-infrared spectra dataset of milk composition in transmittance mode", *Data in Brief* 51:109767 (2023), doi:10.1016/j.dib.2023.109767.

- **O que é:** 1224 amostras de leite cru de **41 vacas** (grupo = vaca), ordenha robotizada, 8 semanas de 2017, fazenda Hooibeekhoeve (Geel, Bélgica). Espectrômetro InGaAs de 256 pixels (Carl Zeiss 1.7-256), 960–1690 nm, transmitância normalizada em %.
- **Referência:** ISO 9622 (analisador de leite por infravermelho médio) e ISO 13366-2 (células). É outro método espectroscópico (P10).
- **Unidades:** por massa de leite líquido, **sem sólidos totais**.

**Decisão proposta:** **descartar da proteína** pela E16 (não converte para base seca). Gordura e lactose ficam para as tarefas novas.

## Busca E9: depósitos sensAIfood 3) e 4)

A API do Zenodo (busca "sensAIfood", 30/11/2026) acha 4 depósitos de dados, todos CC-BY-4.0: 1) Perten (15838136), 2) Grainit (15838272), **3) CRA-W (16108496)** e **4) Universidade de Córdoba (16759587)**. Há também um depósito de código de 2026 (24101518, "Harvest-year-blocked validation of a near-infrared wheat protein calibration…", MIT), ainda não lido. Os dois zips novos estão em `data/externo/sensaifood_*`, com MD5 conferido contra o Zenodo. Notebook 03, seção 11.

### Conjunto 3) CRA-W (Bélgica)

19 arquivos em 3 pastas (Moisture, Moisture_and_Protein, Protein), dois instrumentos: Foss XDS XM-1000 (400–2498 nm, 1050 canais) e Foss NIRSystem 5000 (1100–2498 nm, 700 canais). Cereais: trigo, trigo duro, cevada, espelta e milho, de 1992 a 2024.

**1. Os mesmos espectros aparecem em vários arquivos.** Os arquivos foram juntados pelo espectro (linhas idênticas até 1e-6). Exemplo: 2568 espectros estão em `Wheat_Moist_3305_NIRS5000` e em `Wheat_Protein_5046_NIRS5000`. A unidade de análise é o espectro, não o arquivo.

**2. Rótulos circulares.** Em parte dos arquivos XDS, a referência é a **predição do próprio XDS**: "Protein NIR XDS (DM 5.7)", "Prot_N_XDS_DM625", "Moisture NIR XDS (raw)". O rótulo foi calculado a partir do mesmo espectro que o modelo vai receber, então qualquer modelo parece bom por construção. Proposta: **esses rótulos saem** (C4).

**3. O mesmo espectro com dois rótulos.** 768 espectros têm duas umidades e 177 têm duas proteínas, em arquivos diferentes. Por par de arquivos, todos os casos são o mesmo espectro com uma referência de laboratório num arquivo (Dickey John, Dumas) e a predição do XDS no outro. Não é erro de cópia: são dois métodos na mesma amostra. Ficando só os de laboratório, o conflito some.

**4. Milho CRA-W: o vínculo entre espectro e amostra está quebrado.** Os 546 espectros em comum entre `Maize_Moist_585` e `Maize_Protein_549` têm **ID e ano diferentes** nos dois arquivos (ex.: o mesmo espectro é `Maize_3_0585`, de 1996, num arquivo, e `Maize_4_0549`, de 2010, no outro). Não dá para saber qual arquivo está certo. Proposta: **descartar o milho CRA-W** (I6).

**5. Bases depois de juntar e tirar os rótulos circulares:**

| Cereal | Instrumento | Umidade (lab.) | Proteína (lab.) | Umidade e proteína | Anos |
|---|---|---|---|---|---|
| Trigo | NIRS5000 | 3305 ("Moisture Ika (raw)") | 5046 (Kjeldahl, DM, N × 5,7) | 2568 | 1992–2018 |
| Cevada | NIRS5000 | 985 (Ika) | 2096 (Kjeldahl, DM, N × 5,7) | 911 | 1992–2018 |
| Trigo | XDS | 500 (Dickey John) | 231 (Dumas, DM, N × 5,7) | 0 | 2014–2019 |
| Trigo duro | XDS | 150 (Dickey John) | 125 (Dumas, DM, N × 5,7) | 0 | 2015–2024 |
| Cevada | XDS | 337 (Dickey John) | 0 | 0 | 2016–2019 |
| Espelta | XDS | 198 (Dickey John) | 45 (Dumas sobre farinha integral, DM, N × 5,7) | 0 | 2014–2019 |
| Milho | NIRS5000 | — (descartado) | — | — | — |

- **"DM 5.7" é base seca com N × 5,7** (ex.: "Protein Kjeldahl (DM 5.7)"). A E16 passa: converter × 5,6/5,7.
- **"Ika", "Dickey John" e "Cyclotec" são nomes de método ou de equipamento**, com "(raw)". A planilha não diz o princípio de medida nem a base; "raw" sugere como recebida, mas isso não está escrito.
- **Valores impossíveis:** trigo XDS (Dickey John) com 77 umidades acima de 30%, até 54,1, e nenhuma entre 25 e 30% (corrigido de 53 em 30/11/2026, notebook 03, seção 11.4; a distribuição em dois blocos sugere outra grandeza misturada na coluna; como o trigo usa o NIRS5000 pela E25, a correção não muda nenhuma decisão); trigo duro XDS com 20 zeros e máximo de 59,3; espelta com proteína NIR XDS até 44% (sai por E-circular de qualquer jeito). Pela I7/I13, zeros e valores impossíveis saem.

**6. Trigo duro × comum (classificação).** O CRA-W tem trigo duro (`Variety = durum`) e trigo (`Variety = unknown`) no mesmo XDS. Os anos só se sobrepõem em 2015 (52 duro × 48 trigo), 2016 (25 × 261) e 2019 (11 × 235). Restrito a esses anos, seria uma **segunda base para o duro × comum**, com o ano controlado, como na Espanha 2007 da Perten. Ressalva: o arquivo "Wheat" não diz que é trigo comum (`Variety = unknown`).

### Conjunto 4) Universidade de Córdoba (Espanha)

Versão v2 ("removed duplicated samples and zero valued columns"). Kjeldahl para proteína, estufa para umidade, "Reference for moisture: as-is"; proteína em "% protein", **sem base nem fator declarados**.

| Arquivo | Amostras | Instrumento | Observação |
|---|---|---|---|
| Barley v2 | 178 | NIRS5000, 1100–2498 nm | **26 linhas com umidade < 6% e proteína < 6% ao mesmo tempo** (ex.: 1,8/3,3, repetido em 3 IDs). Impossível para cevada; pela I7, saem (fica com 152) |
| Maize v2 | 141 | NIRS5000 | sem problema aparente |
| Wheat v2 | 149 | NIRS5000 | sem problema aparente |
| BarleyGround, WheatGround, Wheat2 | 7, 12, 2 | NIRSystem 6500, 400–2498 nm | pequenas demais para qualquer métrica; anos diferentes das de grão (não são as mesmas amostras moídas) |

Nenhum espectro em comum com o CRA-W.

### O que isso daria (se as propostas forem aceitas)

| Tarefa | Antes | Novas | Total |
|---|---|---|---|
| Umidade | 10 | CRA-W trigo, cevada, espelta, trigo duro; Córdoba trigo, cevada, milho | **17** |
| Proteína | 7 | CRA-W trigo, cevada, trigo duro, espelta (45); Córdoba trigo, cevada, milho (se aceito o fator) | **até 14** |
| Duro × comum | 1 | CRA-W trigo duro × trigo (XDS, 2015/2016/2019) | **2** |

### Questões para a autora

- **Q7.** Rótulos previstos pelo próprio NIR do espectro (CRA-W "NIR XDS") saem? (Proposta: sim, porque são circulares.)
- **Q8.** O milho CRA-W sai, com o vínculo entre espectro e amostra quebrado? (Proposta: sim.)
- **Q9.** No CRA-W, trigo e cevada aparecem em dois instrumentos com amostras diferentes. Uma base por laboratório × cereal, com o instrumento escolhido antes (NIRS5000, que tem as referências de laboratório e mais amostras, como na E19)? Ou duas bases?
- **Q10.** Córdoba: a proteína não tem base nem fator declarados. Seguir o precedente do Grainit (assumir 6,25 e "as is", converter com a umidade de cada amostra) ou ser estrita com a E16 e deixar Córdoba só na umidade?
- **Q11.** As bases de 2, 7 e 12 amostras (Córdoba moídas) entram? A E14 não fixa mínimo, mas com 2 amostras nenhuma métrica é calculável.

## Por que uma base por laboratório × cereal (E19, E25)

1. **Os testes entre bases pedem bases independentes.** A comparação planejada (Wilcoxon pareado, Friedman e post-hoc) trata cada base como uma observação. Demšar (2006), na seção sobre o teste de Wilcoxon, diz que ele é aplicável "to any data (as long as the observations, i.e. the data sets, are independent)". O mesmo artigo apoia o uso desses testes porque "running the algorithms on multiple data sets naturally gives a sample of independent measurements". Duas bases do mesmo laboratório, cereal e região, medidas em dois instrumentos, não são observações independentes: compartilham a referência química, a origem das amostras e, possivelmente, as próprias amostras. Contá-las como duas bases infla o N do teste.
   - Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. *J. Mach. Learn. Res.* 7:1–30. https://www.jmlr.org/papers/volume7/demsar06a/demsar06a.pdf (lido em 30/11/2026).
2. **Vazamento no leave-one-base-out.** Se as mesmas amostras estão em duas bases (como no milho da Eigenvector, E19), deixar uma de fora e calibrar com a outra põe o alvo do teste dentro da calibração. É a dependência entre treino e teste que Kapoor & Narayanan (2023) catalogam como vazamento, e que Roberts et al. (2017) mandam tratar com blocos (os dois já citados na metodologia). No CRA-W, não há como verificar se o XDS e o NIRS5000 mediram as mesmas amostras (as grades são diferentes), e escolher um instrumento elimina a dúvida.
3. **Escolha antes de qualquer resultado.** O instrumento é fixado por um critério que não usa desempenho (referência de laboratório e tamanho), como o grão moído no DON (`decisoes-don.md` §1) e o `m5` na E19.

## Classificação no catálogo

O catálogo tem classificações de alimento, mas cada base tem as suas próprias classes: variedade de abacate (2 bases, classes diferentes), cultivar de manga, tipo de café, classe de pepino-do-mar, sistema de produção e frescor de frango, enzima no pão e classe de adulteração de mel. Pela E10, o modelo não vê classes da base de teste no contexto, então uma tarefa de classificação precisa de **classes comuns a várias bases**. Nenhum par de bases do catálogo compartilha classes, a não ser que a classe seja reformulada como binária e genérica (ex.: "adulterado × puro", "fresco × armazenado"). Nessa forma, cada formulação teria no máximo 1 ou 2 bases no catálogo. O duro × comum é a única classificação com mais de uma base (Perten e CRA-W, E28).

## As 10 bases restantes do catálogo (triagem, 30/11/2026)

### Mel: `nirpy_honey_adulteration_nir_aquagram`

- **Fonte:** `Honey2021.csv` do repositório `github.com/nevernervous78/nirpyresearch` (SHA-256 `7127fdec…`), licença **MIT** (arquivo `LICENSE` do repositório, "Copyright (c) 2020 Daniel Pelliccia - Nirpy Research"). Não há artigo; o catálogo aponta para um post de blog (nirpyresearch.com, "aquagrams").
- **Eixo trocado no cabeçalho:** a linha de nomes diz "Wavenumber (nm)" e traz 14730,82 … 1314,72, que são **cm⁻¹**; a primeira linha de dados ("Wavelengh (c-1)") traz 679 … 7610, que são **nm** (1e7/14730,82 = 678,8). A faixa vai de 679 a 7610 nm e passa do NIR. Pela C1/E13, só entra o trecho de 780 a 2500 nm.
- **Amostras:** 165 espectros com nomes livres, ex.: "1.5% GLU (G) a". O número é a % de adulterante; JMAF = xarope de milho (HFCS), RS = xarope de arroz, GLU = glicose; (G) e (M) parecem dois méis de origem; a letra final (a, b, c…) é a réplica, que vai para o mesmo grupo.
- **Mel puro:** cerca de **6 grupos** ("100% HONEY (G)", "P", "PP", "PPP", "PP2", "PP3"). Passa no C5 por pouco na classificação "sem adição × com adição".
- **Rótulos sujos:** "> 10%", códigos sem % ("A JMAF", "A3 JMAF"), espaços inconsistentes. A % precisa ser extraída do nome, com regra fixada antes; os casos ambíguos saem.
- **Referência:** misturas gravimétricas de laboratório (pelo desenho); sem documentação além do blog. C4 passa com ressalva (E8).
- **Tarefas:** "sem adição × com adição" (classificação) e "% adicionada ou adulterante" (regressão).
- **Regra de extração aplicada** (notebook 03, seção 17, fixada antes de qualquer modelo): só nomes no formato `<n>% <GLU|RS|JMAF> (<G|M>)` ou `100% HONEY …`. Ficam 109 espectros de mistura (1–10%) e 21 de mel puro (6 grupos). Saem 5 espectros de adulterante puro (`100% GLU`, `100% RS`) e 30 de nomes ambíguos (`>10%`, `A JMAF`, `A3 JMAF`, `A PP 1% JMAF` e parecidos). Faixa NIR depois do corte da E13: 787–2500 nm, 112 canais.

### Outras 9

| Base | Fonte e licença | O que é | Tarefa | Situação |
|---|---|---|---|---|
| `mendeley_cucurbitaceae_fruits_visnir` | Mendeley k55b8mvs84, CC-BY-4.0 (card) | 300 frutos de 6 cucurbitáceas, Vis-NIR 381–1065 nm; teor de água 88,3–96,8% e SST 2,65–10,8% | umidade e açúcares/SST | depois do corte NIR (E13) sobra ~780–1065 nm; a água de frutos frescos (~92%) fica muito longe dos grãos (~7–38%); método de referência a buscar |
| `data_in_brief_rice_amylose_transflection_nir_matio` | Sampaio et al. (2017), *Data in Brief* 15:389, doi:10.1016/j.dib.2017.09.077, CC-BY | arroz moído (168 amostras + 11 padrões IRRI), Bruker MPA, 12000–4000 cm⁻¹, **2 espectros por amostra** (agrupar); amilose pela ISO 6647-2 | amilose/amido (nova) | bem documentada; a tarefa teria 2 bases (arroz e amido do milho Eigenvector, sem método) |
| `mendeley_intact_mango_raw_nir` | Mendeley b9d6s7hr33, CC-BY-4.0 (card) | 186 mangas de 4 cultivares, 1000–2500 nm; SST 7,9–25,5 °Brix | açúcares/SST | mesmo grupo do cacau (Aceh), mesmo instrumento portátil provável; método de referência a buscar |
| `mendeley_intact_mango_ta_vitc_raw_nir` | Mendeley ph57ynng46 (Hayati et al., 2020) | 58 mangas Kent; acidez total e vitamina C | acidez, vitamina C (novas, 1 base cada) | checar se as 58 estão dentro das 186 da base anterior (C6) |
| `nirpy_peach_brix_nir` | nirpyresearch, MIT | 50 pêssegos, 1100–2298 nm, Brix 11,2–20 | açúcares/SST | sem artigo nem método; E8 |
| `nirpy_plums_brix_firmness_nir` | nirpyresearch, MIT | 40 ameixas, 1102–2300 nm, Brix 19,7–23,5, firmeza | açúcares/SST | sem artigo nem método; faixa de Brix estreita |
| `ohpl_beer_nir` | pacote OHPL (GPL-3); `man/beer.Rd`, seção `\references`: Nørgaard et al. (2000), *Appl. Spectrosc.* 54(3):413–419, doi:10.1366/0003702001949500 (a primeira leitura só viu a descrição e não achou a referência) | 60 cervejas, cubeta de quartzo de 30 mm, 1100–2250 nm; extrato original | açúcares/extrato | transmitância de líquido; extrato original (°P) não é SST |
| `dryad_avocado_felix_handheld_nir_manual` | Dryad 10.5061/dryad.98sf7m0rj, CC0 | abacates do Havaí, Felix F-750, 729–975 nm; variedade; dias à temperatura ambiente | "tempo de armazenamento" (nova) | depois do corte NIR sobra ~780–975 nm; a variedade sai por E10 |
| `ucph_bread_staling_enzyme_nir` | UCPH/ERDA, sem licença (E18) | 324 espectros de pão, 1009–1694 nm; enzima, dia de armazenamento, posição | "tempo de armazenamento" (nova) | com o abacate, seriam 2 bases de matrizes muito diferentes |

### Contagem das tarefas novas com o que já se conhece

*Histórico (antes de E33–E41). O estado atual está em "Placar atual", logo depois das decisões.*

| Tarefa | Bases candidatas | Comentário |
|---|---|---|
| **Açúcares/SST/Brix** (regressão) | manga, pêssego, ameixa, cucurbitáceas, maçã (Mendeley, fora do catálogo), marzipã (açúcar), leite (lactose), cerveja (extrato) | 5 de SST em fruta (manga, pêssego, ameixa, cucurbitáceas, maçã); com as outras, até 8, mas "açúcar" de marzipã, lactose e extrato de cerveja não são SST. É a família mais promissora para chegar a ~10, com mais busca |
| **% adicionada ou adulterante** (regressão) | azeite, hambúrguer, mel, sêmolas | 4 |
| **Sem adição × com adição** (classificação) | hambúrguer, sêmolas, mel | 3 |
| Amilose/amido | arroz, milho Eigenvector | 2 |
| Tempo de armazenamento | abacate, pão | 2 |
| Gordura | cacau, leite, milho Eigenvector (óleo) | 3 |
| Acidez, vitamina C, firmeza | 1 cada | inviáveis |

## Busca de tarefas novas fora do catálogo (iniciada em 30/11/2026)

Buscas na web por bases NIR de alimento abertas, por família de alvo: micotoxinas, açúcares/SST e matéria seca em frutas, gordura e adulteração. O índice `github.com/FuSiry/Open-Nirs-Datasets` foi descartado: é só uma imagem com link do Baidu.

### Milho com micotoxinas (DON e zearalenona): Zenodo 17380740

- **Depósito:** "Raw Near-Infrared spectral data of maize samples contaminated with mycotoxins", CC-BY-4.0, 17/10/2025, `data.csv` (MD5 conferido). Colunas: `sample`, `DON`, `ZON` e 228 canais de 901,8 a 1700,7 nm. 259 amostras.
- **Artigo:** Zabotto Evangelista, M.; Nadeak, D. L.; Krska, R. et al. (2025). A portable 3D-printed near-infrared spectrometer to screen maize for deoxynivalenol and zearalenone contamination. bioRxiv, doi:10.1101/2025.10.23.684207 (CC-BY-4.0).
- **Amostras:** milho moído, ~300 g cada, "collected over two years from diverse European regions", fornecido pelo Agrana Research and Innovation Center (Tulln, Áustria).
- **Referência:** LC-MS/MS pelo método de Varga et al. (2012), no laboratório da Agrana; precisão intermediária relativa de 10% (DON) e 15% (ZON). Unidade µg/kg. É o DON sozinho, não a soma com formas acetiladas.
- **Instrumento:** protótipo portátil impresso em 3D com o módulo InnoSpectra NIR-M-R3, 32 varreduras. Cada amostra tem 5 subamostras × 5 rotações = 25 espectros; o arquivo tem 1 linha por amostra (provavelmente a média; conferir).
- **Faixas:** DON de 0 a 5383 µg/kg (mediana 491); ZON de 3,3 a 1102,5 µg/kg.
- **Pontos a resolver:** (1) ~~há DON = 0, e o artigo não dá o LOQ~~ resolvido pela E46: as 3 amostras com DON = 0 saem (256 ficam); (2) **mesmo grupo da nossa base Trigo DON** (Nadeak, Krska, BOKU), mas outra matriz (milho), outras amostras e outro instrumento; o risco de vazamento é só de campanha.
- **O que daria:** **segunda base da regressão de DON** (hoje só o Trigo DON) e uma tarefa nova de zearalenona (1 base).

### Outras candidatas achadas (a fichar; a maçã bbhnwymkx7 já foi fichada, E37)

| Fonte | O que é | Tarefa | Primeira leitura |
|---|---|---|---|
| Mendeley `bbhnwymkx7` | maçã, NIR, SST | açúcares/SST (nova) | conferir faixa e referência |
| Mendeley `46htwnp833` (Anderson et al., 2020) | manga, matéria seca, absorbância 309–1149 nm, base grande | matéria seca (nova); com a umidade, se convertida (MS = 100 − U) | metade da faixa é visível; pela E13, só a parte NIR fica |
| Mendeley `ctgg7k4m5g` | azeite puro e adulterado; índice de peróxido | adulteração (classificação binária) e peróxido (novas) | conferir se é NIR ou MIR |
| Zenodo 8362947 (SpectroFood) | maçã, brócolis, alho-poró etc., 430–900 nm | — | quase tudo visível; NIR só de 780 a 900 nm |
| Zenodo 18877376 | frutas, resíduo de pesticida, Vis-NIR | resíduo (nova) | conferir faixa e rótulo |

### Busca no Zenodo (API, "NIR adulteration", "near-infrared adulteration", "NIR spectra adulterated", só datasets; 30/11/2026)

| Zenodo | O que é | Situação |
|---|---|---|
| 20931697 | "Near-Infrared spectral data of wheat samples contaminated with deoxynivalenol" (Nadeak et al., 2026, CC-BY-4.0) | **É a fonte da nossa base Trigo DON**: o MD5 de `nirs_intact.xlsx` e de `nirs_milled.xlsx` é igual ao de `provenance/originals/wheat_DON_nirs_*.xlsx`. Não é base nova, mas confirma a origem e a licença (CC-BY-4.0) |
| 15576646 | azeite puro (EVOO, VOO, OO) e adulterado com óleos de linhaça, girassol, sementes e gergelim; NIR; CC-BY-4.0 | candidata ao **adulterado × puro**; fichado abaixo (não passa no C5; entra na regressão da %) |
| 21639596 | hambúrguer bovino com níveis de proteína vegetal; microNIR portátil, 908–1676 nm, e imagem hiperespectral; CC-BY-4.0; artigo em *Food Control* (doi:10.1016/j.foodcont.2025.111793); zip de 8 GB | candidata a uma classificação de **nível de adição**, com a fibra das sêmolas (rótulo genérico "sem adição × com adição", E29); fichado abaixo |
| 23354571 | milho-verde, NIR, transferência de calibração, matéria seca | sem arquivos listados na API (acesso restrito ou outro registro); a conferir |
| 21642062 | bebidas vegetais, MIR e NIR (Áustria e Croácia) | só o código nesta versão; os dados estão na V1; a conferir |
| 21441551 | café verde adulterado | **imagens**, não espectros: sai |
| 11202437 | abacate do Havaí (Felix e OO) | parece ser o mesmo conjunto das duas bases de abacate do catálogo (variedade); sai por E10 |

### Ficha: azeite adulterado (Zenodo 15576646)

- **Arquivo:** `OliveOil_NIR_Dataset.xlsx` (MD5 conferido), CC-BY-4.0, autores Montero-García, Melendreras, Soldado e Costa-Fernández (2025). Nenhum artigo associado no registro.
- **Conteúdo:** 48 linhas, cada uma com a porcentagem de EVOO, linhaça (FO), gergelim (SESO), girassol (SO) e "seeds" (SEO), e 124 canais de 908,1 a 1670,0 nm (valores de 0,91 a 1,04; escala não declarada). Sem NaN, sem espectros idênticos.
- **Composição:** 1 EVOO puro; 4 óleos adulterantes puros (0% de azeite); 43 misturas com 70–98% de EVOO.
- **Divergência:** a descrição do Zenodo fala em amostras puras de EVOO, VOO e OO; o arquivo só tem a coluna de EVOO e 1 amostra pura.
- **Puro × adulterado:** a classe "puro" tem 1 amostra, então **não passa no C5**.
- **O que serve:** uma **regressão da % de adulterante** (0–30%, nas 43 misturas e no EVOO puro), que somaria com o mel do catálogo (`adulteration_percent_value`). Os 4 óleos puros não são azeite e saem.
- **Ressalvas:** misturas feitas em laboratório a partir de um único EVOO; instrumento e escala não declarados.

### Ficha: hambúrguer com proteína vegetal (Zenodo 21639596)

- **Arquivo:** `Burger_Dataset/microNIR/All_data.csv` (1,5 MB), extraído do zip de 8 GB por leitura parcial via HTTP Range (função `extrair_de_zip_remoto`, notebook 03, seção 16), sem baixar o resto. CC-BY-4.0.
- **Artigo:** León-Ecay, S.; López-Maestresalas, A.; Arazuri, S.; Insausti, K. (2026). Rapid detection of pea, soybean and chickpea protein in beef patties using chemometrics: comparing hand-held NIR and NIR hyperspectral imaging. *Food Control* 181:111793, doi:10.1016/j.foodcont.2025.111793.
- **Desenho** (README do zip): 240 hambúrgueres de carne Ternera de Navarra (Espanha), coletados de 22/01 a 05/02/2025. São 60 controles de carne pura e 180 com proteína de ervilha, soja ou grão-de-bico (60 de cada), em 6 níveis (1 a 6% m/m), com 10 réplicas independentes por nível.
- **Espectros:** microNIR portátil (número de série M1-0000317), 908,1–1676,2 nm, 125 canais, absorbância ("absorbance spectra", README; teste da banda da água: pico). São 5 leituras por hambúrguer, 1200 espectros no total. Uma linha extra vem toda em NaN e sai. Sem espectros idênticos.
- **Rótulos no arquivo:** `sample_protein` (1 = controle, 2 = ervilha, 3 = soja, 4 = grão-de-bico; o README não diz, mas o artigo de dados diz: León-Ecay et al., 2026, *Data in Brief* 69:113304, doi:10.1016/j.dib.2026.113304, lido) e `sample_percentage` (0–6). Grupo = hambúrguer (`sample_code` sem o sufixo da leitura).
- **O que serve:**
  - **"sem adição × com adição"** (60 × 180 hambúrgueres): passa no C5 e soma com a fibra das sêmolas (E29).
  - **% de ingrediente adicionado** (0–6%, regressão): soma com o azeite e o mel numa tarefa de "% adicionada ou adulterante".
- **Ressalvas:** um único lote de carne e um período de duas semanas; as formulações foram feitas em laboratório.

### Tarefas novas que essas fichas formam

| Tarefa | Rótulo comum | Bases | C5 |
|---|---|---|---|
| Classificação "sem adição × com adição" | `sem_adicao` / `com_adicao` | hambúrguer (60 × 180); sêmolas (3 blocos × 60 blocos; exceção do C5); mel (6 grupos puros × misturas; regra da seção 17 do notebook); azeite não passa (1 puro) | 3 (E34) |
| Regressão "% adicionada ou adulterante" | % m/m do ingrediente estranho | azeite (0–30), hambúrguer (0–6), mel (1–10, regra da seção 17), sêmolas (0/3,5/7, hoje classificação) | — (4 bases, E34) |

### Busca dirigida para as tarefas abertas (E33, E35; 30/11/2026)

API do Zenodo (consultas por família de alvo, só datasets; notebook 03, seção 18) e busca na web restrita ao Mendeley Data. Triagem pelos metadados; os dados ainda não foram baixados.

| Fonte | O que é | Licença | Tarefa | Observação |
|---|---|---|---|---|
| Zenodo 10633732 | tomate (processamento, cereja, coquetel, médio, variedades crioulas), NIR em refletância difusa; SST, frutose, glicose, ácidos cítrico, málico e glutâmico; dados do artigo no *J. Food Eng.* (2019) | CC-BY-SA-4.0 | **SST** e **acidez** | planilha única de 3 MB |
| Mendeley psg85kd2md | maçã 'Venus Golden', 130 frutos, 1000–2500 nm (1557 canais), 3 condições de leitura (através do saco de papel, base, e depois de tirar o saco); SST = média de 2 leituras; L\*a\*b\* | CC-BY-4.0 | **SST** | usar só os espectros sem o saco (C6: as 3 condições são a mesma maçã); datada de outubro de 2026 |
| Mendeley bbhnwymkx7 | maçã, FT-NIR 4000–12000 cm⁻¹; SST por refratometria. A descrição fala em 1037 pontos, que é a pasta `apple1`; a pasta que entrou (`apple2`, E37) tem 8296 pontos | CC-BY-4.0 | **SST** | laboratório e grade diferentes da anterior; sem artigo associado |
| Mendeley nbxhnxjbpd | uva 'Summer Black', 2100 bagas, hiperespectral 424,5–992,4 nm; SST, pH, firmeza, cor | CC-BY-4.0 | ~~**SST**, **firmeza**~~ | **fora (E39)**: sem comprimento de onda |
| Zenodo 23977402 | pitaia de polpa vermelha, NIR, nariz eletrônico e imagens nos dias 0, 7, 14, 21 e 25 de armazenamento; artigo em *Sci. Hortic.* (2024), doi:10.1016/j.scienta.2024.113605 | CC-BY-4.0 | **tempo de armazenamento** | zip de 2 GB; o README do próprio depósito aponta limites de proveniência. **O DOI ligado é de um artigo de classificação por visão computacional** (da Silva Ferreira et al., 2024, conferido no Crossref), não de NIR. O artigo de NIR do mesmo grupo é da Silva Ferreira et al. (2023), *Sci. Hortic.* 310:111784, doi:10.1016/j.scienta.2022.111784 (lido): NIRscan Nano, 900–1700 nm em absorbância, dias 0, 7, 14, 21 e 25, duas temperaturas; SST por refratômetro, **acidez titulável**, umidade por gravimetria e pH. O artigo diz "Data will be made available on request", então o vínculo com o depósito é provável (mesmos dias), mas não confirmado. Se o depósito trouxer esses alvos, a pitaia soma também à SST e à acidez; a conferir quando baixar |
| Zenodo 5525748 | leite cru em espectrômetros NIR MEMS (Fabry-Pérot), "on-farm" | CC-BY-4.0 | **gordura** | fichado abaixo (E40, E41) |
| Zenodo 22772884 | peito de frango moído, 400–2498 nm; pH, cor, capacidade de retenção de água, classe PSE/normal/pálido/DFD; artigo em *J. Spectrosc.* (2018), doi:10.1155/2018/8949741 | CC-BY-4.0 | classes próprias (E29 exigiria refazer) | 158 amostras |
| Zenodo 17522066 (páprica), 13331169 (origem de morango), 19374386, 12787580 | — | — | — | sem alvo de composição, só classes de origem, ou sem dados: saem |

**Contagem atualizada das tarefas abertas** (*histórico, antes de E36–E41; ver "Placar atual"*)**:**

| Tarefa | Bases | Quais |
|---|---|---|
| SST/°Brix de fruta | **8** | manga, pêssego, ameixa, cucurbitáceas, maçã (bbhnwymkx7), maçã ensacada (psg85kd2md), tomate, uva |
| Acidez | 2 | manga (Hayati), tomate |
| Tempo de armazenamento | 3 | abacate, pão, pitaia |
| Firmeza | 2 | ameixa, uva |
| Gordura | 4 | cacau, leite (Zenodo 8263430), leite MEMS (a confirmar), milho Eigenvector (óleo) |
| Amilose/amido | 2 | arroz, milho Eigenvector |
| Vitamina C | 1 | manga |

### Fichas das bases novas de SST e do leite MEMS (30/11/2026)

Dados baixados e conferidos (checksum contra o repositório). Código: notebook 03, seções 21 a 25.

#### Tomate (Zenodo 10633732)

| Item | Situação | Fonte |
|---|---|---|
| Arquivo e licença | uma planilha (MD5 conferido); **CC-BY-SA-4.0** (*share-alike*: o que for derivado e distribuído precisa manter a licença) | API do Zenodo |
| Artigo | Ibáñez, G.; Cebolla-Cornejo, J.; Martí, R.; Roselló, S.; Valcárcel, M. (2019). *J. Food Eng.* 263:237–242, doi:10.1016/j.jfoodeng.2019.07.004. Versão aceita aberta no repositório da UJI (hdl:10234/183798, CC-BY-NC-ND), lida | artigo, §2 |
| Amostras | **650 linhas** (648 frutos distintos; 2 aparecem em duas abas), 1 linha por fruto (média de 4 pontos do equador). São 5 conjuntos: tomate de processamento de Navarra e de Extremadura (8 variedades, regimes de água e adubo), cereja/coquetel (32 variedades, mercado), tomate médio (25 variedades, mercado) e variedades crioulas "Moruno" (11 acessos, Albacete) | artigo §2.1; abas |
| Instrumento | Ocean Optics portátil, InGaAs, 902–2094 nm, passo de 6,8 nm (174 canais; num ponto o passo é de 13,9 nm, falta um canal), sonda de fibra, refletância difusa, referência de teflon | artigo §2.2 |
| Escala | os valores vão de −1,8 a −1,0. 10^(−x) dá 5,4 a 86,6: são **log₁₀(1/R) com R em %**, então A = x + 2 (inferência; o artigo só diz "log [1/R]"). A banda da água forma pico (+0,046 em 1450 nm), coerente com absorbância | notebook 03, §21 |
| Referência | SST por refratômetro digital (Atago PAL) no suco; açúcares e ácidos (cítrico, málico, glutâmico) por eletroforese capilar; g/kg de peso fresco | artigo §2.3 |
| Faixa de SST | 2,95–9,15 °Brix | abas |
| Grupos | sem coluna de variedade: o grupo é o fruto (P1 sem ressalva, porque cada linha é um fruto) | abas |
| Duplicatas | **2 frutos aparecem em duas abas** (cereja/coquetel e tomate médio) com espectro e os 6 alvos idênticos; pela P3, saem os dois lados (650 → 646). As abas "General model" são a união das específicas | notebook 03, §21 |
| Divergência | os nomes das abas de processamento não batem com o artigo: a aba "N" tem 168 linhas, e o artigo dá 180 para Navarra (§2.1) | abas × artigo |

**Uma base ou cinco?** Os 5 conjuntos têm o mesmo laboratório, instrumento e referência. Pelo mesmo raciocínio da E19 e da E25 (testes entre bases pedem bases independentes), a proposta é **uma base**. **Acidez:** o tomate dá ácidos individuais (cítrico, málico) por eletroforese, não acidez titulável como a manga; não é o mesmo alvo.

**Proposta:** usar na SST, com ressalvas (licença SA; a escala é inferida).

#### Maçã ensacada 'Venus Golden' (Mendeley psg85kd2md v2)

| Item | Situação | Fonte |
|---|---|---|
| Arquivo e licença | zip de 34 MB (SHA-256 conferido), CC-BY-4.0, DOI 10.17632/psg85kd2md.2 | API do Mendeley |
| Artigo | em preparação para *Spectrochim. Acta A* (README); Ren, Y.; Jia, D.; Li, R.; Zhao, L.; Zhang, Q.; Li, Q.; Gao, Y. (Qingdao Agricultural University) | README |
| Instrumento | Antaris II FT-NIR, esfera integradora, 4000–10000 cm⁻¹ (1000–2500 nm), 1557 canais, resolução 8 cm⁻¹, 32 varreduras, **log(1/R)** declarado; banda da água em pico (+0,39) | README; notebook |
| Amostras | 130 maçãs; 3 espectros por maçã (através do saco, no equador e no fundo; e no equador depois de tirar o saco) | README |
| Referência | SST = média de 2 leituras de refratômetro, °Brix, medida em 31/10/2026, até 2 dias depois dos espectros feitos através do saco | DATA_DICTIONARY; README |
| Faixa | 10,7–17,75 °Brix | notebook |
| Qualidade | sem NaN, sem espectros idênticos; a diferença entre as 2 leituras de SST chega a 4,1 °Brix (mediana 0,4) | notebook |

**Proposta:** usar só `after_removal_equator` (sem o saco, medido no mesmo dia da SST). Os espectros através do saco são a mesma maçã (C6) e põem o papel na frente do fruto.

#### Maçã FT-NIR (Mendeley bbhnwymkx7 v1)

| Item | Situação | Fonte |
|---|---|---|
| Arquivos e licença | CC-BY-4.0; duas pastas (SHA-256 conferido): `apple1` (`apple.mat`, 381 × 1037; `applessc.xlsx`) e `apple2` (`apple.mat`, 240 × 8296; `applessc.xlsx`; `苹果SSC.xlsx`), mais 240 CSVs brutos e arquivos OPUS (`.0`) | API do Mendeley |
| Artigo | nenhum; a descrição cita uma rede "deep residual shrinkage" com codificação CWT-DWT | descrição |
| apple2 | **120 maçãs × 2 lados** (`n0`, `n1`), cada lado com a sua SST (diferença mediana de 0,5 °Brix entre os lados, máxima de 2,7). Eixo nos CSVs brutos: 3999,8–11998,6 cm⁻¹ (833–2500 nm), 8296 pontos; a linha 1 do `.mat` é idêntica ao `001n0.csv`. Banda da água em pico (+0,24): absorbância | notebook 03, §23 |
| apple1 | 381 espectros × 1037 pontos, SST 7,8–17,1; **sem arquivo de eixo** (a descrição só diz "4000–12000 cm⁻¹, 1037 pontos") e sem estrutura de pares; nenhum espectro igual ao apple2 | notebook |
| Referência | "conventional refractometric method", sem marca nem número de leituras | descrição |

**Proposta:** usar **só o apple2** (eixo conhecido, grupo = maçã, P1). O apple1 fica fora, porque o eixo teria de ser adivinhado. Uma base por depósito (E25).

#### Uva 'Summer Black' (Mendeley wbvby5727y v2, com os cubos em nbxhnxjbpd)

| Item | Situação | Fonte |
|---|---|---|
| Achado | o depósito nbxhnxjbpd ("SummerBlack-HSI2") só tem cubos hiperespectrais (~9 GB), polígonos das ROIs e um script; **as referências estão no depósito irmão wbvby5727y** ("SummerBlack-HSI", `data_all.xlsx`, SHA-256 conferido, CC-BY-4.0, DOI 10.17632/wbvby5727y.2) | API do Mendeley |
| Conteúdo | 2100 bagas; refletância média da ROI em 641 bandas; SST 14,7 ± 3,5 °Brix, pH, firmeza (N) e diferença de cor | `data_all.xlsx` |
| Eixo | **as colunas são índices de banda (1 a 641), sem comprimento de onda.** A descrição dá 424,52–992,35 nm; um eixo linear daria 0,887 nm por banda (inferência não verificável; os `.npz` também não trazem o eixo) | descrição; notebook |
| NIR útil | depois da E13, ~780–992 nm (~240 bandas, detector de silício) | — |
| Grupos | sem coluna de cacho, planta ou data; as pastas dos cubos indicam 5 datas de colheita | pastas do nbxhnxjbpd |
| Artigo | nenhum | — |

**Decisão (E39): fica de fora.** O eixo não tem fonte (ver a apuração da Q21).

#### Leite cru em espectrômetros MEMS (Zenodo 5525748)

| Item | Situação | Fonte |
|---|---|---|
| Arquivos e licença | 6 zips de espectros e 1 de notas (MD5 conferido), CC-BY-4.0; artigo: Uusitalo et al. (2021), *Foods* 10(11):2686, doi:10.3390/foods10112686 (o registro do Zenodo não cita a revista) | API do Zenodo; artigo |
| Instrumentos | 4 arquivos por amostra, cada um com 20 varreduras: SE14 transmissão 1100–1350 nm; SE20 transmissão e SE20 refletância 1550–1950 nm; SE25 transmissão 2000–2450 nm (passo de 2 nm). São **as mesmas amostras em 4 configurações** (C7: uma base). Anomalias: uma varredura truncada (N590, SE20 transmissão, sai) e um arquivo `N599_532` com duas vacas juntas (sai inteiro, porque não diz qual bloco é de qual vaca) | zips; notebook 03, §25 |
| Escala | transmitância/refletância (o SE20 cai de 0,27 em 1600 nm para 0,04 em 1940 nm, vale da água); pela E20, A = −log₁₀ T. O SE14 passa de 1 (até 1,49): é relativo a uma referência não descrita | notebook 03, §25 |
| Referência | laboratório Valio (Seinäjoki): gordura, proteína, lactose, sólidos totais (% m/m), ureia e células. A planilha não diz o método; o artigo diz **ISO 9622** (infravermelho médio, P10) | `SmartFarm_Valio_reference_data.xls`; Uusitalo et al. (2021), §2.2 |
| Amostras | 302 referências, **297 casadas** com espectros, em 6 ordenhas de 16 a 19/09/2019; **71 vacas**, 1 a 6 ordenhas cada (grupo = vaca, P1) | notebook |
| Faixas | gordura 1,71–7,70%; proteína 2,99–5,07%; lactose 4,09–5,10%; sólidos totais 10,3–18,4% | notebook |

**Decisão (E40, E41):** usar na **gordura**, só com o **NIRONE 2.0 em refletância** ("Reflection SE20"), escolhido antes de qualquer resultado. Os **sólidos totais** permitem levar a proteína para base seca, mas a E16 usa N × 5,6, e o fator do laboratório não é dito.

#### Manga (Mendeley b9d6s7hr33 v1; e ph57ynng46, Hayati)

| Item | Situação | Fonte |
|---|---|---|
| Arquivo e licença | planilha `RawData` (SHA-256 conferido), CC-BY-4.0 | API do Mendeley |
| Artigo | Munawar, A. A.; Kusumiyati; Wahyuni, D. (2019). *Data in Brief* 27:104789, doi:10.1016/j.dib.2019.104789 (lido em parte: tabela de especificações e métodos) | artigo |
| Instrumento | Thermo Nicolet Antaris II FT-NIR, esfera integradora, 1000–2500 nm (1557 canais), 64 varreduras, **log(1/R)** declarado; **6 pontos por fruto, com a média registrada**. Banda da água em pico (+0,49) | artigo; notebook 03, §27 |
| Referência | SST por refratômetro portátil (Krüss HRO32), °Brix; AT por titulação automática (NaOH 0,1 N até pH 8,1); vitamina C por titulação; Universidade de Göttingen (Alemanha) | artigo |
| Amostras | 186 mangas de 4 cultivares (Kent 85, Palmer 54, Kweni 29, Cengkir 18); SST 7,9–25,5 °Brix | planilha |
| **Achado** | **55 grupos de espectros idênticos, 120 das 186 linhas, sempre com SST diferente dentro do grupo.** São blocos colados: na Kent e na Palmer, as linhas 61–87 repetem 115–141 e 93–110 repetem 160–177 (105–110 de novo em 181–186); na Kweni, linhas vizinhas. Como cada espectro é a média de 6 pontos de um fruto, dois frutos não podem ter o mesmo espectro: o vínculo entre espectro e fruto está quebrado, e não há como saber qual linha de cada grupo é a certa | notebook 03, §27a |
| Hayati (ph57ynng46) | os 58 espectros são **idênticos** a espectros de mangas Kent da Munawar (linhas 48–159), mas a AT e a vitamina C não têm correlação com as do outro depósito (r = −0,18 e 0,00). Pelo menos um dos rótulos está errado. Sem artigo | notebook 03, §27b |

**Decisão (E42):** a manga sai, pelo mesmo motivo da E24 (milho CRA-W): vínculo entre espectro e amostra quebrado em 65% das linhas. A Hayati sai junto (C6 e rótulos incompatíveis). Com isso, **acidez e vitamina C ficam sem base**.

#### Cucurbitáceas (Mendeley k55b8mvs84 v1)

| Item | Situação | Fonte |
|---|---|---|
| Arquivo e licença | planilha com abas "Calibration Set" (200) e "Prediction Set" (100) (SHA-256 conferido), CC-BY-4.0 | API do Mendeley |
| Artigo | Kusumiyati; Hadiwijaya, Y.; Putri, I. E.; Munawar, A. A. (2021). *Data in Brief* 39:107458, doi:10.1016/j.dib.2021.107458 (lido em parte: tabela de especificações e métodos). O artigo trata da versão "enhanced"; o depósito bruto é o k55b8mvs84, citado no artigo | artigo |
| Instrumento | NirVana AG410 portátil (Integrated Spectronics), **Vis/NIR 381–1065 nm**, resolução 3 nm (229 canais), absorbância declarada; 6 leituras por fruto, com a média | artigo |
| Referência | SST por refratômetro digital (Atago), %Brix; teor de água por secagem em estufa a 60 °C | artigo |
| Amostras | 300 frutos, 50 de cada: abobrinha, melão-de-são-caetano, bucha, melão, chuchu e pepino; Sumedang e Bandung (Indonésia) | artigo; planilha |
| Faixa de SST | 2,65–10,8; o **melão** vai de 6,6 a 10,8 e as outras cinco ficam em 2,7–5,0. Boa parte da variância do alvo é diferença entre espécies | notebook 03, §27c |
| **Faixa NIR** | o artigo não diz onde o NIR começa. Pela **E43** (ISO 20473), corte em 780 nm: ficam 96 canais (780–1065 nm, detector de silício) | artigo; notebook; ISO 20473 |
| Qualidade | sem NaN, sem espectros repetidos | notebook |

**Decisão (E43):** entra como uma base (mesmo laboratório, instrumento e referência; E36), com corte em 780 nm.

#### Pêssego (nirpyresearch, `peach_spectra_brix.csv`)

| Item | Situação | Fonte |
|---|---|---|
| Arquivo e licença | CSV no GitHub, commit `5732a44` (14/08/2020), SHA-256 fixado no notebook; MIT | GitHub |
| Origem | blog NIRPY Research (Pelliccia, 14/06/2018): "50 NIR spectra of fresh peaches", 1100–2300 nm, passo de 2 nm (600 pontos; o último canal é 2298 nm). **Sem artigo, instrumento, modo de medida nem método de referência** | blog |
| Escala | **cada espectro tem média zero** (centrado depois da medida; o desvio-padrão por espectro vai de 0,48 a 0,66, então não é SNV). A forma é de absorbância (pico da água: +0,73 em 1450 nm, +0,54 em 1940 nm), mas o nível absoluto se perdeu, e o bruto não está no depósito | notebook 03, §27 |
| Amostras | 50; Brix 11,2–20,0 (uma casa decimal) | CSV |

**Decisão (E44):** entra com ressalvas (E8: rótulo declarado pela fonte, sem publicação). O centramento some com o pré-processamento da grade (SNV, MSC, derivadas), que não tem opção "sem pré-processamento".

#### Ameixa (nirpyresearch, `NIRplums_brix_firmness.csv`)

| Item | Situação | Fonte |
|---|---|---|
| Arquivo e licença | CSV no GitHub, commit `5b73186` (14/08/2020), SHA-256 fixado no notebook; MIT | GitHub |
| Origem | sem post no blog que descreva os dados; eixo 1102–2300 nm, passo de 2 nm, segundo o card do catálogo. **Sem artigo, instrumento nem método de referência** | card; GitHub |
| Escala | a banda da água forma **vale** (−0,29 em 1450 nm, −0,14 em 1940 nm): refletância ou razão de intensidades; 9% dos pontos passam de 1, então a referência não é um branco de 100%. Pela E20, A = −log₁₀(x) | notebook 03, §27 |
| Amostras | 40; Brix 19,65–23,5 (**dp 0,96**, faixa estreita); firmeza 2,85–4,85 (unidade não declarada) | CSV |

**Proposta:** usar com ressalvas (E8; faixa estreita; escala inferida). A firmeza fica como base única.

#### Pitaia (Zenodo 23977402, ficha de 01/12/2026)

| Item | Situação | Fonte |
|---|---|---|
| Arquivo e licença | zip de 1,98 GB (MD5 do Zenodo e SHA-256 do depósito conferidos); só as 41 planilhas e relatórios de NIR foram extraídos, para `data/externo/zenodo_pitaia/extraido/`. CC-BY-4.0 | API do Zenodo; notebook 03, §30 |
| Artigo | o depósito liga da Silva Ferreira et al. (2024), de visão computacional. O NIR corresponde a da Silva Ferreira et al. (2023), *Sci. Hortic.* 310:111784 (lido): NIRscan Nano, 900–1700 nm, dias 0, 7, 14, 21 e 25, 15 e 25 °C; SST por refratômetro, acidez titulável, umidade por gravimetria, pH | artigo; README |
| Planilha usada | `matriz do NIR com resposta_ com Inidice_de_maturacao.xlsx`, aba `Sheet1` (SHA-256 `a1f12280…`, igual ao `file_manifest.tsv`) | notebook 03, §30 |
| Espectros | 140 frutos × 228 canais (902–1701 nm), **absorbância** (contraste +0,56 em 1450 nm); cada linha é a média de 5 leituras; sem NaN, sem espectros repetidos. Sem visível para cortar | notebook 03, §30 |
| Desenho | ID = temperatura e dia (`T15t21`); números `PIT` recomeçam por grupo, então cada fruto aparece uma vez. Dia 0: 30; dia 7: 15 + 15 (15 e 25 °C); dia 14: 15 + 25; dias 21 e 25: 20 cada, **só a 15 °C**. Dia e temperatura se confundem no fim | notebook 03, §30 |
| Alvos na mesma linha | dia (0–25); SST (`ss`, 8,45–14,7); acidez titulável (`TTA`, 0,09–0,47; a unidade não está na planilha); pH; `PHE`. A coluna sem nome é o SLI = SST/AT | notebook 03, §30 |
| Problema | na planilha irmã (`matriz do NIR com resposta.xlsx`), mesmos espectros e mesma SST, mas a coluna `TTA` traz outra grandeza (70–92, r = −0,15 com a acidez). Provavelmente a umidade, mas sem rótulo: **a umidade fica de fora** | notebook 03, §30 |
| Ressalva do depósito | não há ligação verificada entre foto, nariz eletrônico e NIR. Não afeta: só o NIR é usado, e alvos e espectros estão na mesma linha da planilha dos autores | README |

**Decisão (E48):** entra como uma base em três tarefas: **tempo de armazenamento** (dia), **SST** (7ª base) e **acidez** (1ª base, descritiva). Ressalvas: unidade da acidez não declarada no artigo (E8); dia confundido com temperatura nos dias 21 e 25.

#### Contagem depois das fichas

*Histórico (antes de E39–E41). Ver "Placar atual".*

| Tarefa | Bases | Mudança |
|---|---|---|
| SST/°Brix de fruta | 8 | tomate, maçã ensacada e maçã FT-NIR confirmadas; uva com ressalva forte (eixo) |
| Gordura | 4 | leite MEMS confirmado (escolher o módulo) |
| Acidez | 1 | o tomate dá ácidos individuais, não acidez titulável; só a manga fica |
| Firmeza | 2 | uva (N) com ressalva; ameixa |

#### Questões

- **Q18.** Tomate: uma base só, com os 5 conjuntos (proposta), ou mais de uma?
- **Q19.** Maçã FT-NIR: usar só o apple2 e deixar o apple1 (sem eixo) de fora?
- **Q20.** Maçã ensacada: usar só o espectro sem o saco?
- **Q21.** Uva: aceitar o eixo linear inferido (424,52–992,35 nm em 641 bandas) ou deixar de fora até os autores darem o eixo?
  - **Apuração (30/11/2026):** não há artigo associado aos dois depósitos (wbvby5727y e nbxhnxjbpd), e a página do Mendeley não diz qual é a câmera. Os `.npz` só guardam `data`, `vmin` e `scale` (lido por HTTP Range, sem baixar os cubos). O cabeçalho do `data.npy` dá um cubo de **1449 × 960 × 728 bandas**, mas a planilha tem **641**: a planilha é um recorte, e o depósito não diz quais bandas ficaram. Para dar um comprimento de onda a cada coluna, seria preciso inferir duas coisas sem fonte: o eixo da câmera e o recorte. **Recomendação: deixar a uva de fora** até os autores (Liu, Guo, Wei, Li, Feng; financiamento CARS-29) informarem o eixo.
- **Q22.** Leite MEMS: qual módulo, SE25 ou SE20 transmissão?
  - **Apuração (30/11/2026):** artigo lido: Uusitalo, S. et al. (2021). Evaluation of MEMS NIR spectrometers for on-farm analysis of raw milk composition. *Foods* 10(11):2686, doi:10.3390/foods10112686 (aberto, CC-BY). Os 4 módulos medem **as mesmas amostras ao mesmo tempo** na mesma cubeta de 1,5 mm (§2.1–2.2), então o número de amostras é igual em todos (297 casadas aqui; 299 no artigo, de 71 vacas). Referência: Valio, **ISO 9622** (infravermelho médio, P10). Para gordura, o artigo diz que "no significant difference in the RMSECV values between the spectrometers was found", e que só o NIRONE 1.4 fica pior no RMSEP, porque "it does not overlap with the lower-order fat absorption bands in the higher NIR range" (§3). Sobre refletância × transmitância, o artigo diz que a diferença no NIRONE 2.0 "was only significant for lactose" e cita Aernouts et al. (2011) para a lactose.
  - **Aernouts et al. (2011), resumo conferido no PubMed (PMID 22032354):** em leite cru, a refletância deu predições "very accurate" de gordura e proteína bruta (R² > 0,95) e ruins de lactose (R² < 0,75); a transmitância deu gordura e proteína com R² > 0,90 e lactose com R² = 0,88, ou seja, "lower accuracy for fat and crude protein than the reflectance mode". **Correção:** a primeira versão desta apuração dizia que a transmitância é melhor no leite em geral; para gordura, o resumo diz o contrário.
  - **Aernouts et al. (2011), artigo inteiro (`papers/aernouts-milk-dataset.pdf`, lido em 30/11/2026):** o resumo simplifica. A refletância foi medida só até 1711 nm (Zeiss Corona, InGaAs de 944,5 a 1710,9 nm); a transmitância, de 350 a 2500 nm, com caminho de 1 mm. Na Tabela 3 (gordura), o melhor modelo é transmitância de 1000–2500 nm (RMSEP 0,043, RPD 17,7), "not […] significantly better" que a refletância de 1000–1700 nm (0,047, RPD 17,2): mesmo grupo "a" no teste de Tukey. A conclusão recomenda a refletância de 1000–1700 nm porque "combine[s] a very high accuracy for fat and CP prediction with a simple measurement configuration". **Para gordura, a literatura não separa os dois modos**, e para a faixa de 1711–1950 nm em refletância o artigo não tem dado.
  - Ruído entre as 20 varreduras (desvio-padrão em absorbância, mediana das amostras; notebook 03): SE14 0,0029; SE20 transmissão 0,0080; SE20 refletância 0,0034; SE25 0,0105.
  - **Recomendação revista: NIRONE 2.0 (SE20), em refletância.** Cobre as bandas C–H de ordem baixa que Uusitalo et al. (2021) ligam à gordura; ~~a refletância é o modo com melhor predição de gordura em leite cru em Aernouts et al. (2011)~~ (corrigido: os dois modos empatam para gordura, ver acima); tem o menor ruído entre os módulos de 1550–1950 nm (0,0034 × 0,0080 da transmissão). Contra: a outra base de leite (Zenodo 8263430) é de transmitância, e a sobreposição de faixa (1550–1690 nm) vale para os dois modos do SE20. Como Uusitalo et al. (2021) não acham diferença significativa para gordura entre os módulos, a escolha não depende do desempenho publicado nesta base. **Pendente:** a autora escolheu o SE20 (E40); o modo (refletância ou transmissão) é a Q23.
- **Q23.** Leite MEMS, NIRONE 2.0: refletância (menos ruído; para gordura, a literatura não separa os modos) ou transmissão (mesmo modo da outra base de leite)? Respondida pela E41 (refletância, pelo menor ruído), confirmada em 01/12/2026 depois da leitura completa de Aernouts et al. (2011).
- **Q24.** Manga (Munawar e Hayati): sair, como o milho CRA-W (E24)? A alternativa seria tirar só as 120 linhas dos blocos repetidos (sobram 66), mas o padrão de blocos colados põe em dúvida o resto da planilha. Respondida pela E42 (sai).
- **Q25.** Cucurbitáceas: o artigo não declara o início do NIR. Manter pendente (E13 estrita) ou adotar um corte fixo de 780 nm com fonte geral (ex.: a norma ISO 20473, que põe o infravermelho próximo a partir de 0,78 µm; a conferir no texto da norma), valendo para todas as bases Vis-NIR sem declaração? Respondida pela E43 (780 nm; norma conferida).
- **Q26.** Pêssego: o espectro já vem centrado (média zero por espectro) e o bruto não existe. Aceitar assim, com ressalva, ou deixar de fora porque as outras bases entram sem pré-processamento? **Nota de 01/12/2026:** centrar = subtrair de cada espectro uma constante (a sua média). SNV, MSC e derivadas (Savitzky-Golay) removem essa constante de qualquer forma, então com eles o pêssego fica igual a um espectro bruto. Só faz diferença se a grade de pré-processamento da CV incluir "sem pré-processamento": aí o pêssego chega com nível diferente das outras bases por causa do tratamento, e não do fruto. Respondida pela E44 (sem "bruto" na grade; o pêssego entra).

### Famílias de tarefa novas com mais chance

1. **Micotoxinas (DON, ZON, fumonisinas, aflatoxinas) em cereais:** a literatura é grande (revisões de Levasseur-Garcia, 2018; Freitag et al., 2022), mas poucas bases são abertas. Achadas: Trigo DON (nossa) e milho com DON/ZON.
2. **Açúcares/SST e matéria seca em frutas:** muitas bases abertas (manga, maçã, pêssego, ameixa, além das do catálogo); provavelmente a família que mais fácil chega a ~10.
3. **Gordura:** cacau, leite e milho (óleo) até agora.
4. **Adulteração binária (puro × adulterado):** virou "sem adição × com adição" (E34: hambúrguer, sêmolas, mel). O azeite do Zenodo não passa no C5 (1 puro); o do Mendeley (`ctgg7k4m5g`) nunca foi conferido.

## Classificação com rótulos refeitos (E29)

### Opção A: umidade acima do limite de comercialização

Rótulo comum: `acima_limite` / `abaixo_limite`, com o limite de umidade de cada cereal. O alvo usa a umidade que já está nas bases (as exclusões de E12, E22, I6 e I7 aplicadas; no CRA-W, umidades acima de 30% excluídas pela E47).

**Fonte do limite:** Regulamento (UE) n.º 1272/2009, Anexo I, Parte I ("Minimum quality requirements"), linha "A. Maximum moisture content": trigo duro 14,5%, trigo comum 14,5%, cevada 14,5%, milho 13,5% (versão consolidada de 01/10/2016, legislation.gov.uk, lida em 30/11/2026). É o requisito mínimo para a intervenção pública da UE, não um limite sanitário.

- **Por que essa fonte e não o Codex:** o Codex dá 14,5% para trigo e trigo duro (CXS 199-1995, §3.2.1) e 15,5% para milho (CXS 153-1985, §3.2.1), mas não tem norma de cevada. O regulamento da UE cobre os quatro cereais numa fonte só. O milho difere entre as duas (13,5% × 15,5%); a escolha da fonte é uma decisão (Q12).
- **Espelta:** não está em nenhuma das duas fontes.

| Base | n | Limite (UE) | Acima | Abaixo | C5 (≥ 5 por classe) |
|---|---|---|---|---|---|
| Perten trigo | 148 | 14,5 | 25 | 123 | passa |
| Perten milho | 146 | 13,5 | 53 | 93 | passa |
| Perten cevada | 142 | 14,5 | 50 | 92 | passa |
| Grainit trigo | 384 | 14,5 | 10 | 374 | passa |
| Grainit milho | 171 | 13,5 | 160 | 11 | passa |
| Grainit cevada | 62 | 14,5 | 1 | 61 | não passa |
| Eigenvector milho | 80 | 13,5 | 0 | 80 | não passa |
| CRA-W trigo (NIRS5000) | 3305 | 14,5 | 501 | 2804 | passa |
| CRA-W cevada (NIRS5000) | 985 | 14,5 | 109 | 876 | passa |
| CRA-W trigo duro (XDS) | 130 | 14,5 | 39 | 91 | passa |
| Córdoba trigo / milho / cevada | 149 / 141 / 152 | — | 0 / 0 / 0 | — | não passa |

**8 bases passam.** Notebook 03, seção 13.

**Ressalvas:**

1. A classificação é derivada do alvo da regressão de umidade nas mesmas bases. Os resultados das duas tarefas não são independentes, e isso precisa ser dito.
2. Rótulos perto do limite herdam o erro da referência; no Grainit italiano, a referência é o Infratec.
3. O desbalanceamento varia muito (Grainit trigo: 10 × 374; Grainit milho: 160 × 11). A balanced accuracy e o recall por classe dão conta disso.

### Opção B: micotoxina acima do limite legal

Rótulo comum: `acima_limite` / `abaixo_limite` da UE para a micotoxina e a matriz.

- **Trigo DON:** DON ≥ 1000 µg/kg (Reg. (UE) 2023/915, item 1.4.1, na redação do Reg. (UE) 2024/1022: "Unprocessed cereal grains except products listed in 1.4.2 and 1.4.3"), 120 × 284. Saiu do benchmark pela regra da ação 5 (I20); voltar exigiria rever a I20 com o orientador. **Atenção:** o trigo **duro** está no item 1.4.2, com limite de **1500**; se a base Trigo DON tiver trigo duro, o limite muda para essas amostras (conferir em `decisoes-don.md`).
- **Milho (Zenodo 17380740):** DON ≥ 1500 µg/kg (item 1.4.2, "Unprocessed durum wheat grains and unprocessed maize grains", na redação do Reg. (UE) 2024/1022; a versão original do 2023/915 dava 1750) ou zearalenona ≥ 350 µg/kg (Reg. (UE) 2023/915, item 1.5.2, "Unprocessed maize grains"). Os dois conferidos no texto oficial (`papers/ue-2024-1022.pdf`, `papers/ue-milho.pdf`). Os limites valem para grão não processado; as amostras foram moídas só para a análise.

Somam 2 bases.

### Outras

- **Duro × comum:** 2 bases (Perten e CRA-W, E28).
- **Fibra:** 1 base (sêmolas).
- **Adulterado × puro:** substituída por "sem adição × com adição" (E34; 3 bases).

### Questões

- **Q12.** Classificação da umidade: usar o Reg. (UE) 1272/2009 para todos os cereais (milho 13,5%) ou o Codex (milho 15,5%; sem cevada)?
- **Q13.** A opção A entra como tarefa de classificação do benchmark?
- **Q14.** Rever a I20 com o orientador para a opção B?

## O que falta explorar

*Histórico (lista feita antes das fichas). Todas as bases desta tabela já foram triadas ou fichadas; o que ainda falta está em "Placar atual" > "Pendências".*

**Catálogo nirs4all (candidatas de alimento ainda não fichadas):**

| Base | Alvo | Tarefa |
|---|---|---|
| `mendeley_cucurbitaceae_fruits_visnir` | teor de água, SST | umidade (frutas frescas, 381–1065 nm) e açúcares |
| `data_in_brief_rice_amylose_transflection_nir_matio` | amilose | nova (amido/amilose) |
| `mendeley_intact_mango_raw_nir` | SST, AT, vitamina C | nova (açúcares) |
| `mendeley_intact_mango_ta_vitc_raw_nir` | AT, vitamina C | nova; checar se é o mesmo conjunto de mangas (C6) |
| `nirpy_peach_brix_nir` | Brix | nova (açúcares) |
| `nirpy_plums_brix_firmness_nir` | Brix | nova (açúcares) |
| `ohpl_beer_nir` | extrato original | nova (açúcares/extrato) |
| `nirpy_honey_adulteration_nir_aquagram` | % de adulteração | nova (só 1 base) |
| `dryad_avocado_felix_handheld_nir_manual`, `ucph_bread_staling_enzyme_nir` | dias de armazenamento | nova (só 2 bases) |

As classificações de identidade (variedade, tipo, espécie) saíram por E10. A CGL saiu por C2.

**Fora do catálogo (E9):** os outros depósitos da série sensAIfood (os conjuntos "3)" e "4) … University of Cordoba set", Zenodo 16759587, com trigo, cevada e milho em grão e moídos, Foss NIRSystems 6500 e 5000). São os candidatos mais fortes para umidade e proteína. Depois, uma busca dirigida no Zenodo, no Mendeley Data e em artigos de dados.

## Achado: pares com umidade e proteína idênticas nas bases Grainit

Mesmo teste da Perten, agora com igualdade exata e com o número esperado por acaso estimado por permutação: a proteína é embaralhada em relação à umidade 200 vezes, o que mantém as duas distribuições e quebra os pares reais. Notebook 03, seção 19. A Cevada Grainit é testada depois da I6, e o Trigo Grainit depois da I7.

| Base | Pares idênticos | Esperado por acaso (média) | p95 do acaso |
|---|---|---|---|
| Milho Grainit (novo) | **8** | 0,80 | 2 |
| **Trigo Grainit (benchmark)** | **7** | 0,55 | 2 |
| Cevada Grainit (benchmark) | 2 | 0,56 | 2 |

**Correção (30/11/2026):** a primeira versão deste teste achou 7 pares no milho e 6 no trigo. Ela calculava a distância entre os alvos com `pairwise_distances` do sklearn, que usa ‖a‖² + ‖b‖² − 2a·b e dá 3,4·10⁻⁷ (e não 0) para dois pontos idênticos; com tolerância de 10⁻⁹, dois pares exatos escaparam (25/132 no milho e 302/304 no trigo, com valores iguais no CSV). A versão do notebook compara cada alvo pela diferença absoluta. Os testes da Perten, da Eigenvector e do cacau usam tolerância de 0,01 e 0,005 e não foram afetados.

Pares:

- **Milho:** 25/132, 53/126, 65/161, 67/166, 89/123, 92/170, 99/138 (todos Itália 2016 × Itália 2017) e 83/97 (Itália 2016).
- **Trigo:** 17/294 (Itália 2016 × Itália 2021), 27/262, 214/247, 220/225 (Itália 2016), 272/273 (Itália 2017), 302/304 (Itália 2021) e 312/313 (França 2021).
- **Cevada:** 26/32 e 31/51 (Itália 2017).

Leitura:

- **Milho e trigo estão muito acima do acaso.** Os espectros desses pares não são próximos (2 a 18 × a mediana do vizinho mais próximo), então não é a mesma leitura duplicada. Pode ser a mesma amostra física lida de novo em outra ocasião (no milho, quase todos os pares cruzam 2016 com 2017), ou a referência copiada para a linha errada. Nos dois casos, o rótulo de pelo menos um lado não é confiável.
- **Na cevada, 2 pares ficam no limite do acaso (p95 = 2).** Não dá para distinguir de coincidência.
- **Ressalva do teste:** a permutação desfaz a correlação entre umidade e proteína, que é fraca nessas bases. Se ela existir, o número esperado por acaso fica um pouco maior.

**Proposta, para decisão da autora:** aplicar a E12 (sair dos dois lados) no milho Grainit (16 linhas) e no **Trigo Grainit do benchmark atual** (14 linhas: umidade 398 → 384, proteína 395 → 381; quem muda o benchmark é a outra sessão). Na Cevada Grainit, decidir entre aplicar a mesma regra por consistência (66 → 62) ou manter, porque o resultado é compatível com o acaso.

## Achados laterais da busca (para E9)

- **A série sensAIfood tem outros depósitos.** O Zenodo 16759587 é "4) sensAIfood cereal NIR data (wheat, maze, barley) and reference protein and moisture (University of Cordoba set)": cevada (grão e moída), trigo (grão e moído) e milho, Foss NIRSystems 6500 (400–2500 nm) e 5000 (1100–2500 nm). O nosso Perten é o "1)". Os conjuntos 3) e 4) foram fichados na seção "Busca E9". Grão e moído da mesma amostra contam como uma tarefa (C6).
- **A CGL não é alimento.** A página da Eigenvector a descreve como "Full three-component mixture design DOE for prediction of casein, glucose, lactate and moisture" (https://eigenvector.com/resources/data-sets/). É uma mistura de laboratório, e sai por C2.
- **O milho da Eigenvector** foi medido na Cargill, em 3 instrumentos (m5, mp5, mp6), e tem umidade, óleo, proteína e amido (mesma página; Mendeley 10.17632/gzvzb6mws4.1).

## Achado: pares com alvos iguais nas bases Perten

Notebook, seção 2.4. A checagem anterior só procurava espectros idênticos. Uma amostra física lida duas vezes (o copo enchido de novo) dá espectros parecidos, mas não iguais, com o mesmo valor de referência, porque a análise química é feita uma vez. A busca procurou pares com umidade e proteína iguais, com diferença < 0,01 nas duas. A distância está em múltiplos da mediana da distância de cada espectro ao vizinho mais próximo na mesma base.

| Base | Par | País/ano | Umidade | Proteína | Distância / mediana | Vizinhos mútuos |
|---|---|---|---|---|---|---|
| Milho Perten | `CornWholePerten0013` / `0100` | US 2006 / US 2006 | 8,640 | 9,582 | 0,47 | sim |
| Milho Perten | `CornWholePerten0030` / `0083` | ausente 2007 / US 2006 | 16,73 | 6,545 | 0,06 | sim |
| Trigo Perten | `WheatWholePerten0046` / `0133` | Suécia 2008 / Suécia 2008 | 14,71 | 9,900 | 3,91 | não |
| Cevada Perten | `BarleyWholePerten0039` / `0112` | Croácia / Croácia (ano 0) | 10,62 | 13,057 | 1,71 | não |
| Cevada Perten | `BarleyWholePerten0066` / `0136` | US / US (ano 0) | 9,66 | 12,763 | 2,60 | não |
| Cevada Perten | `BarleyWholePerten0067` / `0138` | US / US (ano 0) | 9,51 | 13,836 | 2,20 | não |
| Cevada Perten | `BarleyWholePerten0068` / `0137` | US / US (ano 0) | 7,75 | 15,035 | 2,10 | não |

- **Milho.** Os dois pares são muito prováveis repetições. `0030`/`0083` é o par mais próximo da base inteira, mas tem país e ano diferentes, como as duplicatas da Cevada Grainit (I6).
- **Cevada.** Dois alvos contínuos iguais até a 3ª casa, em 4 pares, é difícil de explicar por acaso. Os IDs também seguem um padrão (66–68 com 136–138). Os espectros não são vizinhos, o que é compatível com outra subamostra no copo ou com outra sessão de leitura.
- **Trigo.** Um par, com espectros distantes. É o caso menos claro.
- **Impacto no benchmark atual:** em `reg_*_cevada_perten` e `reg_*_trigo_perten`, cada linha é um grupo sozinho. Se os pares forem a mesma amostra, as duas leituras podem cair em lados opostos da CV de seleção de modelo. No leave-one-base-out, a base inteira fica de fora, então o teste externo não é afetado.
- **Planilhas:** as três dizem "No duplicated in provided data".

## Mensagem para a outra sessão (benchmark atual)

Colar na sessão que cuida dos notebooks 01 e 02. Nada disto foi aplicado ao benchmark; a sessão de exploração só lê `data/raw/`.

> Decisões da autora de 30/11/2026, registradas em `tcc/entregas/metodologia/exploracao-nirs4all-datasets.md` (E5, E12, E13, E16, E20, E22). Elas mudam o benchmark atual e precisam entrar no notebook 01 (e no 02, que confere os recibos SHA-256), na I11 e nos documentos de metodologia:
>
> 1. **Remover pares com umidade e proteína idênticas, dos dois lados (como na I6):**
>    - Cevada Perten: `BarleyWholePerten0039`, `0112`, `0066`, `0136`, `0067`, `0138`, `0068`, `0137` (150 → 142).
>    - Trigo Perten: `WheatWholePerten0046`, `0133` (150 → 148; são de Suécia 2008, então o duro × comum, que é só Espanha 2007, não muda).
>    - Trigo Grainit: IDs 17, 294, 27, 262, 214, 247, 220, 225, 272, 273, 302, 304, 312, 313 (umidade 398 → 384; proteína 395 → 381). **Atenção:** 302 e 304 foram acrescentados depois da primeira versão desta mensagem.
>    - Cevada Grainit: IDs 26, 32, 31, 51 (66 → 62; dois pares no limite do acaso, removidos por consistência).
>    - Evidência e teste de permutação: seções "Achado: pares com alvos iguais nas bases Perten" e "Achado: pares com umidade e proteína idênticas nas bases Grainit".
> 2. **I11 descartada (E5):** sem a janela 950–1650 nm. Cada base usa a faixa NIR que tem, a partir do início da faixa NIR declarada pela fonte (E13). Muda o DON (hoje 1401 canais; a faixa completa é 400–2499,5 nm, com visível abaixo de ~780 nm) e as sêmolas (198 → 228 canais). Grainit e Perten não mudam.
> 3. **Espectros em absorbância (E20):** Grainit, Perten e DON já estão em absorbância pelo teste da banda da água (confirmar no DON e nas sêmolas). Nada muda neles, mas a regra precisa ficar escrita.
> 4. **Licenças:** Zenodo 15838272 (Grainit) e 15838136 (Perten) são CC-BY-4.0 pela API do Zenodo (30/11/2026). O aviso de "uso restrito" no `README.md` do benchmark está errado para essas bases.
> 5. **Umidade da Perten fica como recebida (E11)**, como já está.
> 6. **Substituído pela E53 (03/12/2026): a grade segue Reiter et al. (2026), com "None".** ~~Grade de pré-processamento sem "bruto" (E44, 01/12/2026):~~ na seleção de modelo por CV, todo modelo recebe um tratamento que remove uma constante por espectro (SNV, MSC ou derivada de Savitzky-Golay); a opção "sem pré-processamento" não entra na grade. Vale para o TabPFN (ICL e ajuste fino) e para os modelos de comparação (PLS, Ridge, PLS-DA). Motivo: o pêssego (nirpyresearch) já vem centrado por espectro, e esses tratamentos tornam o centrado idêntico ao bruto (notebook 03, §27d).

## Critérios de decisão das bases (lista completa, para revisão)

Reúne tudo o que hoje decide se uma base entra e como entra. "Origem" diz onde a regra está escrita.

**Elegibilidade: a base entra ou não**

| # | Critério | Origem | Situação |
|---|---|---|---|
| C1 | Só NIR; MIR, Raman, UV-Vis e TIR ficam fora | escopo do TCC (E17) | vale; o trecho visível sai no início da faixa NIR declarada pela fonte (E13) |
| C2 | É alimento | tema do TCC; E6 | vale, por enquanto |
| C3 | Aderência: qualquer alvo, desde que a tarefa possa ter várias bases | critério 1 de `tarefas-base-sylvio.md`, alterado por E1 | com E10, a classificação exige classes comuns entre as bases |
| C4 | Rótulo confiável: conferido na fonte original ou declarado pela fonte sem publicação | critério 2; E8 | vale; ressalva na ficha |
| C5 | Pelo menos 5 amostras por classe, contadas por grupo | critério 3 | vale; exceção da classe 0% das sêmolas |
| C6 | Sem redundância: a mesma amostra física medida de duas formas conta como uma tarefa; arquivo igual a uma base nossa é descartado | critério 4 | vale |
| C7 | Uma base por tarefa, para a base inteira poder ficar de fora; vários instrumentos com as mesmas amostras contam como uma base | critério 5 | vale |
| C8 | Ano, espectrômetro, espécie, preparo, marca e país não são tarefas do benchmark principal (só de generalização) | critério 6 (orientador, 26/11) | vale |
| C9 | Espectros acessíveis e licença que permita uso em pesquisa | prompt desta etapa, item 5; E15 | critério formal |
| C10 | A tarefa precisa chegar a ~10 bases para os testes entre bases (Wilcoxon, Friedman) | prompt desta etapa | é uma meta para a tarefa, não um filtro por base |

**Preparação: como a base entra**

| # | Regra | Origem |
|---|---|---|
| P1 | Repetições da mesma amostra ficam no mesmo grupo do split | "Cuidados no split"; Roberts et al. (2017) |
| P2 | Outliers: só sai o que os autores marcaram ou o que é impossível (ex.: umidade 0) | I13, I7 |
| P3 | Duplicatas (inclusive pares com alvos iguais) saem dos dois lados | I6, E12 |
| P4 | Grade espectral nativa, sem interpolar | I4 |
| P5 | Faixa: a faixa NIR que a base tem, a partir do início declarado pela fonte | E5 (substitui I11), E13 |
| P6 | Unidades: umidade como recebida (g/100 g); proteína em base seca com N × 5,6 em todas as bases | `decisoes-grainit-perten.md`; E16 |
| P7 | DON em µg/kg; censurados em LOQ/2 na regressão | `decisoes-don.md` |
| P8 | Partições originais não são usadas | "Esquema de avaliação" |
| P9 | Rótulo de classe em texto que não parece número | I14 |
| P10 | Referência de outro método espectroscópico (outro NIR, como o Infratec, ou MIR, como a ISO 9622 no leite) é aceita, e as métricas são reportadas por tipo de referência. Não vale para rótulo previsto pelo **mesmo** espectro que o modelo recebe (E23, circular) | `decisoes-grainit-perten.md` §3; E23 |

**Avaliação: o que limita a base de teste**

| # | Regra | Origem |
|---|---|---|
| A1 | Contexto só das bases de calibração | E10 |
| A2 | A parte da base de teste com alvo fora da faixa da calibração é reportada à parte | Reiter et al. (2026) §2.6; I13 |
| A3 | Não há limiar de saturação | critério 6 |

**Retirados nesta etapa:** janela 950–1650 nm (E5) e exigência de tipo de alvo (E1). A dispensa da conversão da proteína (E7) foi revertida pela E16.

**Pontos para revisar**

- ~~Q1~~ (resolvida, E13). Com E5, o corte do visível é fixo em 780 nm ou fica no início da faixa NIR declarada pela fonte? Isso afeta o DON (400–2499,5 nm) e bases Vis-NIR como a do arroz (801–2782 nm) e as de frutas.
- ~~Q2~~ (resolvida, E16). E7 vale só para as bases novas, ou o benchmark atual também deixa a conversão? Com E10, misturar proteína "as is" e em base seca na mesma tarefa causa um viés de ~13% (ver "Consequências").
- ~~Q3~~ (resolvida, E14). Não há tamanho mínimo de base. O café em secagem tem 20 amostras e o marzipã 32. Como base de teste, isso dá métricas com muita variância. Definir um mínimo ou aceitar e declarar?
- ~~Q4~~ (resolvida, E15). C9 (acesso e licença) não está nos critérios 1–6. Formalizar?

## Filtros que restringiam mais do que o necessário (antes de E1, E5, E7, E8)

Depois de E1, estes são os filtros que mais cortam bases, em ordem de impacto:

1. **Janela 950–1650 nm (I11).** É o filtro mais forte. Das 24 candidatas, 8 cobrem a janela; com **1100–1650 nm**, 19 cobrem (notebook, 1.2). Todas as bases atuais cobrem 1100–1650. O que se perde são 150 nm, que correspondem a 30 dos 141 canais da Perten e a 75 dos 351 do Grainit (região do 2º sobretom de O–H e N–H). Alternativa: uma janela por tarefa, igual à interseção das bases daquela tarefa. Para isso, I11 teria que deixar de ser uma regra global.
2. **"É alimento".** Não está escrito em nenhum critério: vem do tema. Sem ele, água tem 47 bases e nitrogênio 42, quase todas de folha e de solo.
3. **Harmonização da proteína em base seca, com N × 5,6.** Exige a umidade de cada amostra e o fator. O leite (proteína em g/100 g de leite líquido, sem sólidos totais no card) não converte para base seca.
4. **Critério 2 ("conferido na fonte original").** Várias bases (nirpy, Eigenvector, OHPL) não têm artigo, só a página da fonte. Proposta: um nível "rótulo declarado pela fonte, sem publicação", aceito com ressalva.
5. **Critério 5 com bases de vários instrumentos.** O milho da Eigenvector tem as mesmas 80 amostras em 3 instrumentos e conta como uma base só. Isso é correto, não é um excesso de restrição, mas reduz a contagem.

## Tarefas possíveis

*Histórico (primeira contagem, antes das fichas e das decisões E16–E41). Várias bases desta tabela saíram depois: o leite e o trigo OHPL da proteína (E16), a CGL (C2) e a identidade (E10). Ver "Placar atual".*

Contagem: as bases atuais mais as candidatas do catálogo, sem janela comum (E5). É aproximada (classificação do alvo por nome; notebook, 1.3), e cada base ainda precisa da ficha completa.

| Tarefa | Bases | Quais (novas) | Chance de chegar a ~10 | Interesse para a pergunta de pesquisa | Risco principal |
|---|---|---|---|---|---|
| **Umidade multi-matriz** | **~12** | milho Perten, milho Eigenvector, noz, cacau, café em secagem, marzipã, frutas cucurbitáceas, CGL (se for alimento) | alta | alto: testa a transferência entre matrizes | base úmida × seca; faixas muito diferentes (café em secagem: 8,5–52,5% em base úmida; milho Eigenvector: 9,4–11,0%); unidade trocada na noz (ver abaixo) |
| **Proteína / nitrogênio** | **~9** | milho Perten, milho Eigenvector, trigo OHPL, leite, trigo UCPH (se `Y_reference` for proteína) | média | alto | o leite não converte para base seca; a proteína do leite (2,6–4,3%) fica longe da dos grãos (~8–17%) |
| Açúcares / SST / extrato | ~8 | manga, pêssego, ameixa, cerveja, marzipã, lactose do leite, frutas cucurbitáceas, CGL | média, com busca externa (E9) | médio | unidades diferentes (°Brix, % m/m, extrato original) |
| Identidade (variedade, tipo, adulteração) | ~7, com rótulos diferentes em cada base | abacate (2), café, mel, frango, pepino-do-mar, pão | inviável por E10 (classes diferentes entre bases) | médio | cada base tem o seu próprio conjunto de classes |
| Gordura / óleo | 3 | milho Eigenvector, cacau, leite | muito baixa | — | — |
| Amido / amilose | 2 | milho Eigenvector, arroz | muito baixa | — | — |

Faixas tiradas da tabela "Variables" de cada `card.md` do catálogo. **Unidade trocada na noz:** o alvo se chama `moisture_content_percent`, mas vai de 0,012 a 0,099 (`dryad_walnut_moisture_nir_manual/card.md`). É fração, não porcentagem, e precisa ser conferido na fonte antes de harmonizar.

**Recomendação.** Concentrar em umidade e proteína ampliadas, que são as que podem chegar a ~10, depois que as fichas confirmarem as contagens. As tarefas novas de composição só ficam viáveis com bases de fora do catálogo. O catálogo não é exaustivo: Zenodo, Mendeley Data e artigos de dados podem ter mais bases de Brix e de gordura, e uma busca dirigida seria o próximo passo, se for de interesse.

**Opção que muda a pergunta (registrar, não adotar sem o orientador):** usar bases que não são de alimento (folha e solo, para água e nitrogênio) só como dados extras de ajuste fino, nunca como teste. Isso aumenta muito o volume, mas deixa a pergunta mais perto de "pré-treino com dados de outros domínios", que está fora de escopo.

## Dúvidas pendentes

- ~~D1~~ (resolvida, E11). **Base da umidade na Perten.** As três planilhas dizem "Reference for moisture: Dry Basis", com o comentário "DB For all protein measurement supplied". `decisoes-grainit-perten.md` assume a umidade como recebida. Isso vale também para as tarefas de umidade da Perten que já estão no benchmark. Não é verificável só com os dados.
- ~~D2. Janela espectral.~~ Resolvida por E5: I11 descartada.
- ~~D3. Contexto do TabPFN no teste.~~ Resolvida por E10: só das bases de calibração. Consequência: a tarefa "identidade" fica inviável.
- ~~D4~~ (resolvida, E12). **Pares com alvos iguais.** As opções são agrupar os pares no split, remover os dois lados (como I6) ou não fazer nada. A decisão afeta o benchmark atual (Cevada e Trigo Perten) e o milho.

## Referências

Todas as obras citadas neste documento. Artigos conferidos no Crossref (e Aernouts et al., 2011, também no PubMed), depósitos de dados conferidos no DataCite, em 30/11/2026. Demšar (2006) e Reiter et al. (2026) não têm registro no Crossref e vêm da própria publicação. Status de leitura: **lido** (texto lido nesta etapa), **lido em parte** (seções indicadas), **PDF em `papers/`** (obtido, consultado só nos trechos citados), **não lido** (só metadados e resumo). Registros do Zenodo só triados pela API, sem ficha (ex.: 23354571, 21642062, 21441551, 11202437, 8362947, 18877376, 17522066, 13331169, 19374386, 12787580, 24101518), aparecem só pelo número no texto.

### Artigos e preprints

- Aernouts, B.; Polshin, E.; Lammertyn, J.; Saeys, W. (2011). Visible and near-infrared spectroscopic analysis of raw milk for cow health monitoring: Reflectance or transmittance? *Journal of Dairy Science* 94(11):5315–5329. doi:10.3168/jds.2011-4354. PMID 22032354 (lido; `papers/aernouts-milk-dataset.pdf`).
- Agussabti; Rahmaddiansyah; Satriyo, P.; Munawar, A. A. (2020). Data analysis on near infrared spectroscopy as a part of technology adoption for cocoa farmer in Aceh Province, Indonesia. *Data in Brief* 29:105251. doi:10.1016/j.dib.2020.105251 (lido em parte: "Specifications Table").
- Barbon, S.; Costa Barbon, A. P. A. da; Mantovani, R. G.; Barbin, D. F. (2018). Machine learning applied to near-infrared spectra for chicken meat classification. *Journal of Spectroscopy* 2018:8949741. doi:10.1155/2018/8949741 (PDF em `papers/Machine_Learning_Applied_to_Near-Infrared_Spectra_.pdf`).
- Christensen, J.; Nørgaard, L.; Heimdal, H.; Pedersen, J. G.; Engelsen, S. B. (2004). Rapid spectroscopic analysis of marzipan — comparative instrumentation. *Journal of Near Infrared Spectroscopy* 12(1):63–75. doi:10.1255/jnirs.408 (pago; não lido).
- da Silva Ferreira, M. V.; Barbon Junior, S.; Turrisi da Costa, V. G.; Barbin, D. F.; Lucena Barbosa Jr, J. (2024). Deep computer vision system and explainable artificial intelligence applied for classification of dragon fruit (*Hylocereus* spp.). *Scientia Horticulturae* 338:113605. doi:10.1016/j.scienta.2024.113605 (não lido; é o artigo ligado pelo depósito da pitaia, mas é de visão computacional; o arquivo `papers/pitaya-dataset.pdf` é o de 2023, abaixo).
- da Silva Ferreira, M. V.; de Moraes, I. A.; Passos, R. V. L.; Barbin, D. F.; Barbosa Jr, J. L. (2023). Determination of pitaya quality using portable NIR spectroscopy and innovative low-cost electronic nose. *Scientia Horticulturae* 310:111784. doi:10.1016/j.scienta.2022.111784 (lido; `papers/pitaya-dataset.pdf`).
- Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. *Journal of Machine Learning Research* 7:1–30. https://www.jmlr.org/papers/volume7/demsar06a/demsar06a.pdf (lido).
- Diaz-Olivares, J. A.; van Nuenen, A.; Gote, M. J.; Fonseca Díaz, V.; Saeys, W.; Adriaens, I.; Aernouts, B. (2023). Near-infrared spectra dataset of milk composition in transmittance mode. *Data in Brief* 51:109767. doi:10.1016/j.dib.2023.109767 (lido em parte: métodos e descrição dos dados).
- Freitag, S.; Sulyok, M.; Logan, N.; Elliott, C. T.; Krska, R. (2022). The potential and applicability of infrared spectroscopic methods for the rapid screening and routine analysis of mycotoxins in food crops. *Comprehensive Reviews in Food Science and Food Safety* 21(6):5199–5224. doi:10.1111/1541-4337.13054 (PDF em `papers/Comp Rev Food Sci Food Safe - 2022 - Freitag - The potential and applicability of infrared spectroscopic methods for the.pdf`).
- Ibáñez, G.; Cebolla-Cornejo, J.; Martí, R.; Roselló, S.; Valcárcel, M. (2019). Non-destructive determination of taste-related compounds in tomato using NIR spectra. *Journal of Food Engineering* 263:237–242. doi:10.1016/j.jfoodeng.2019.07.004. Versão aceita aberta: hdl:10234/183798 (lido em parte: §2 e início do §3).
- Kalivas, J. H. (1997). Two data sets of near infrared spectra. *Chemometrics and Intelligent Laboratory Systems* 37(2):255–259. doi:10.1016/S0169-7439(97)00038-5 (lido; `papers/kalivas-dataset.pdf`).
- Kapoor, S.; Narayanan, A. (2023). Leakage and the reproducibility crisis in machine-learning-based science. *Patterns* 4(9):100804. doi:10.1016/j.patter.2023.100804 (citado como em `decisoes-implementacao-tarefas-sylvio.md`; PDF em `papers/kapoor-leakage.pdf`).
- Kusumiyati; Hadiwijaya, Y.; Putri, I. E.; Munawar, A. A. (2021). Enhanced visible/near-infrared spectroscopic data for prediction of quality attributes in Cucurbitaceae commodities. *Data in Brief* 39:107458. doi:10.1016/j.dib.2021.107458 (lido em parte: especificações e métodos).
- León-Ecay, S.; López-Maestresalas, A.; Arazuri, S.; Insausti, K. (2026). Rapid detection of pea, soybean and chickpea protein in beef patties using chemometrics: comparing hand-held NIR and NIR hyperspectral imaging. *Food Control* 181:111793. doi:10.1016/j.foodcont.2025.111793 (não lido).
- León-Ecay, S.; Insausti, K.; Arazuri, S.; López-Molina, C.; López-Maestresalas, A. (2026). Dataset of near-infrared hyperspectral images and 2D point-based spectra of beef patties with plant-based proteins added. *Data in Brief* 69:113304. doi:10.1016/j.dib.2026.113304 (lido; `papers/leon-hamburguer-dataset.pdf`).
- Levasseur-Garcia, C. (2018). Updated overview of infrared spectroscopy methods for detecting mycotoxins on cereals (corn, wheat, and barley). *Toxins* 10(1):38. doi:10.3390/toxins10010038 (PDF em `papers/lavasseur-micotoxins.pdf`).
- Munawar, A. A.; Kusumiyati; Wahyuni, D. (2019). Near infrared spectroscopic data for rapid and simultaneous prediction of quality attributes in intact mango fruits. *Data in Brief* 27:104789. doi:10.1016/j.dib.2019.104789 (lido em parte: especificações e métodos).
- Nørgaard, L.; Saudland, A.; Wagner, J.; Nielsen, J. P.; Munck, L.; Engelsen, S. B. (2000). Interval partial least-squares regression (iPLS): a comparative chemometric study with an example from near-infrared spectroscopy. *Applied Spectroscopy* 54(3):413–419. doi:10.1366/0003702001949500 (origem da base de cerveja, segundo `man/beer.Rd` do OHPL; PDF em `papers/nørgaard-et-al-2000-interval-partial-least-squares-regression-(ipls)-a-comparative-chemometric-study-with-an-example.pdf`; resumo conferido: 60 cervejas, extrato original).
- Ordoñez-Lozano, S.; Collazos-Escobar, G. A.; Bahamón-Monje, A. F.; Gutiérrez-Guzmán, N. (2025). Monitoring moisture content in parchment coffee beans during drying using Fourier transform near infrared (FT-NIR) spectroscopy: a dataset for calibrating chemometric-based models for moisture prediction. *Data in Brief* 59:111436. doi:10.1016/j.dib.2025.111436 (lido em parte: seção 4).
- Pedersen, D. K.; Martens, H.; Nielsen, J. P.; Engelsen, S. B. (2002). Near-infrared absorption and scattering separated by extended inverted signal correction (EISC): analysis of near-infrared transmittance spectra of single wheat seeds. *Applied Spectroscopy* 56(9):1206–1214. doi:10.1366/000370202760295467 (lido; `papers/`).
- Peng, D.; Liu, Y.; Yang, J.; Bi, Y.; Chen, J. (2021). Nondestructive detection of moisture content in walnut kernel by near-infrared diffuse reflectance spectroscopy. *Journal of Spectroscopy* 2021:9986940. doi:10.1155/2021/9986940 (lido em parte: seção 2).
- Reiter et al. (2026). Tabular foundation models for robust calibration of near-infrared chemical sensing data. arXiv:2605.21544. Autores: Reiter, R.; Cornet, D.; Michel, F.; Rouan, L.; Beurier, G. (PDF em `papers/reiter-tabpfn-em-nir.pdf`; conferidas as seções 2.1 e 2.6, citadas aqui).
- Roberts, D. R.; Bahn, V.; Ciuti, S.; Boyce, M. S.; Elith, J.; Guillera-Arroita, G.; Hauenstein, S.; Lahoz-Monfort, J. J.; Schröder, B.; Thuiller, W.; Warton, D. I.; Wintle, B. A.; Hartig, F.; Dormann, C. F. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography* 40(8):913–929. doi:10.1111/ecog.02881 (citado como em `tarefas-base-sylvio.md`; PDF em `papers/Robertsetal2017-Cross-validationcleanfigure.pdf`).
- Sampaio, P.; Soares, A.; Castanho, A.; Almeida, A.; Oliveira, J.; Brites, C. (2017). Dataset of near-infrared spectroscopy measurement for amylose determination using PLS algorithms. *Data in Brief* 15:389–396. doi:10.1016/j.dib.2017.09.077 (PDF em `papers/sampaio-data-pls.pdf`).
- Uusitalo, S.; Diaz-Olivares, J.; Sumen, J.; Hietala, E.; Adriaens, I.; Saeys, W.; Utriainen, M.; Frondelius, L.; Pastell, M.; Aernouts, B. (2021). Evaluation of MEMS NIR spectrometers for on-farm analysis of raw milk composition. *Foods* 10(11):2686. doi:10.3390/foods10112686 (lido em parte: §2 e resultados de gordura).
- Varga, E.; Glauner, T.; Köppen, R.; Mayer, K.; Sulyok, M.; Schuhmacher, R. et al. (2012). Stable isotope dilution assay for the accurate determination of mycotoxins in maize by UHPLC-MS/MS. *Analytical and Bioanalytical Chemistry* 402:2675–2686. doi:10.1007/s00216-012-5757-5 (PDF em `papers/vargas-micotoxinas-milho.pdf`; autores completos: Varga, E.; Glauner, T.; Köppen, R.; Mayer, K.; Sulyok, M.; Schuhmacher, R.; Krska, R.; Berthiller, F.).
- Zabotto Evangelista, M.; Nadeak, D. L.; Krska, R.; Aldrigue, J. T.; Rossiti, B. C. O.; Demattê, J. A. M.; Dias Melo, B. M.; Freitag, S.; Panhoza Tse, M. L. (2025). A portable 3D-printed near-infrared spectrometer to screen maize for deoxynivalenol and zearalenone contamination. *bioRxiv*. doi:10.1101/2025.10.23.684207 (preprint, CC-BY-4.0; lido em parte: métodos e referências).

### Normas e regulamentos

- Codex Alimentarius. CXS 153-1985: Standard for Maize (Corn), §3.2.1.
- Codex Alimentarius. CXS 199-1995: Standard for Wheat and Durum Wheat, §3.2.1.
- Calderini, D. F.; Abeledo, L. G.; Slafer, G. A. (2000). Physiological maturity in wheat based on kernel water and dry matter. *Agronomy Journal* 92(5):895–901. doi:10.2134/agronj2000.925895x (só o resumo; E47).
- DICKEY-john. GAC® 2500-INTL, ficha técnica ("Moisture range: 5 to 45% (grain dependent)"). dickey-john.com, consultada em 01/12/2026 (E47).
- Genkawa, T.; Shinzawa, H.; Kato, H.; Ishikawa, D.; Murayama, K.; Komiyama, M.; Ozaki, Y. (2015). Baseline correction of diffuse reflection near-infrared spectra using searching region standard normal variate (SRSNV). *Applied Spectroscopy* 69(12). doi:10.1366/15-07905 (só o resumo e o trecho indexado; E45).
- Hanson, B. A. (2021). Interfacing ChemoSpec to PLS. Blog do ChemoSpec, republicado em r-bloggers.com, 08/02/2021 (E45).
- ISO 20473:2007. Optics and photonics — Spectral bands. Cláusula 2, Tabela 1: VIS 380–780 nm; NIR (IR-A) 780–1400 nm. Conferida na amostra oficial (cdn.standards.iteh.ai/samples/39482) em 01/12/2026 (E43).
- ISO 9622:2013. Milk and liquid milk products — Guidelines for the application of mid-infrared spectrometry (como citada em Uusitalo et al., 2021, ref. 13).
- Regulamento (UE) n.º 1272/2009 da Comissão, Anexo I, Parte I ("Minimum quality requirements"), linha "A. Maximum moisture content". Versão consolidada de 01/10/2016, legislation.gov.uk (lida em 30/11/2026).
- Regulamento (UE) 2023/915 da Comissão, de 25 de abril de 2023, relativo aos teores máximos de certos contaminantes nos alimentos. Item 1.5.2: zearalenona em milho não processado, 350 µg/kg (texto oficial conferido; `papers/ue-milho.pdf`).
- Regulamento (UE) 2024/1022 da Comissão, de 8 de abril de 2024, que altera o Regulamento (UE) 2023/915 no que diz respeito aos teores máximos de desoxinivalenol nos alimentos. Itens 1.4.1 (cereais não processados, exceto 1.4.2 e 1.4.3: 1000 µg/kg) e 1.4.2 (trigo duro e milho não processados: 1500 µg/kg) (texto oficial conferido; `papers/ue-2024-1022.pdf`).

### Depósitos de dados

- Abacate (Havaí, Felix F-750). Dryad. doi:10.5061/dryad.98sf7m0rj (CC0; só o card do catálogo).
- Frango (peito moído; pH, cor, classes PSE/DFD). Zenodo 22772884 (só os metadados).
- Pitaia (NIR, nariz eletrônico e imagens; dias 0–25). Zenodo 23977402 (baixado e conferido em 01/12/2026; notebook 03, §30).
- Noz, espelho do Dryad. Zenodo 4609414 (arquivo idêntico ao do Dryad pelo SHA-256).

- Agussabti, A. (2020). NIR spectral data and actual quality measurement of intact cocoa bean samples. Mendeley Data. doi:10.17632/7734j4fd98.1.
- Anderson, N. (2020). Mango DMC and spectra Anderson et al. 2020. Mendeley Data. doi:10.17632/46htwnp833.1.
- Diaz-Olivares, J. A.; van Nuenen, A.; Gote, M. J.; Fonseca Diaz, V.; Saeys, W.; Adriaens, I.; Aernouts, B. (2023). Near-infrared spectra dataset of milk composition in transmittance mode. Zenodo. doi:10.5281/zenodo.8263430.
- Hadiwijaya, Y. (2021). Dataset of Vis-NIR spectra for intact cucurbitaceae fruits. Mendeley Data. doi:10.17632/k55b8mvs84.1 (SHA-256 conferido).
- Hayati, R. (2020). Enhanced spectra dataset of NIRS in intact mangos. Mendeley Data. doi:10.17632/ph57ynng46.1 (SHA-256 conferido; espectros idênticos aos da Munawar).
- Ibañez, G.; Cebolla-Cornejo, J.; Martí, R.; Roselló, S.; Valcárcel, M. (2019). Non-destructive determination of taste-related compounds in tomato using NIR spectra. Zenodo. doi:10.5281/zenodo.10633732.
- León-Ecay, S.; Insausti, K.; Arazuri, S.; López-Molina, C.; López-Maestresalas, A. (2026). Dataset of near-infrared spectra for beef patties enriched with plant-based proteins: point-based vs hyperspectral imaging. Zenodo. doi:10.5281/zenodo.21639596.
- Liu, Y.; Guo, Y.; Wei, S.; Li, Y.; Feng, J. (2026). SummerBlack-HSI. Mendeley Data v2. doi:10.17632/wbvby5727y.2 (fora, E39).
- Montero-García, J. A.; Melendreras, C.; Soldado, A.; Costa-Fernández, J. M. (2025). Raw near-infrared (NIR) spectral data obtained from the analysis of pure olive oil samples and samples of olive oil adulterated with sunflower, sesame, flaxseed, and other seed oils. Zenodo. doi:10.5281/zenodo.15576646.
- Munawar, A. A. (2019). Dataset of NIR spectrum for intact mango fruits. Mendeley Data. doi:10.17632/b9d6s7hr33.1 (SHA-256 conferido; 55 grupos de espectros idênticos, ver a ficha).
- Nadeak, D. L.; Anlanger, M.; Rennhofer, P.; Sulyok, M.; Freitag, S. (2026). Near-infrared spectral data of wheat samples contaminated with deoxynivalenol. Zenodo. doi:10.5281/zenodo.20931697.
- Ordoñez Lozano, K. S.; Collazos-Escobar, G. A.; Bahamón Monje, A. F.; Gutiérrez Guzmán, N. (2024). Fourier transform near infrared (FT-NIR) spectral monitoring of parchment coffee beans during drying. Mendeley Data. doi:10.17632/7c6gx7rr6d.1.
- Peng, D. (2021). Spectra of walnut kernel for moisture content measurement. Dryad v2. doi:10.5061/dryad.xksn02vfp (espelho no Zenodo, record 4609414).
- Ren, Y. (2026). Near-infrared spectra, SSC and colour measurements of paper-bagged Venus Golden apples with reproducible maturity classification code. Mendeley Data v2. doi:10.17632/psg85kd2md.2.
- sensAIfood (IG19145) (2025). 1) sensAIfood cereal NIR data (wheat, corn, barley) and reference protein and moisture (Perten set). Zenodo. doi:10.5281/zenodo.15838136.
- sensAIfood (IG19145) (2025). 2) sensAIfood cereal NIR data (wheat, corn, barley) and reference protein and moisture (Grainit set). Zenodo. doi:10.5281/zenodo.15838272.
- sensAIfood (IG19145) (2025). 3) sensAIfood cereal NIR data (wheat, maze, barley, spelt) and reference protein and moisture (CRA-W set). Zenodo. doi:10.5281/zenodo.16108496.
- sensAIfood (IG19145) (2025). 4) sensAIfood cereal NIR data (wheat, maze, barley) and reference protein and moisture (University of Cordoba set). Zenodo. doi:10.5281/zenodo.16759587.
- Uusitalo, S.; Diaz-Olivares, J.; Sumen, J.; Hietala, E.; Adriaens, I.; Saeys, W.; Utriainen, M.; Frondelius, L.; Pastell, M.; Aernouts, B. (2021). Evaluation of MEMS NIR spectrometers for on-farm analysis of raw milk composition. Zenodo. doi:10.5281/zenodo.5525748.
- Zabotto Evangelista, M.; Nadeak, D. L.; Krska, R.; Aldrigue, J. T.; Demattê, J.; Dias Melo, B. M.; Freitag, S.; Panhoza Tse, M. L. (2025). Raw near-infrared spectral data of maize samples contaminated with mycotoxins. Zenodo. doi:10.5281/zenodo.17380740.
- Zang, H. (2019). Data for: Data mean and ratio of absorbance to concentration methods: a novel optimization strategy for near infrared modeling. Mendeley Data. doi:10.17632/gzvzb6mws4.1.
- Zhao, W. (赵婉旭) (2026). NIR spectral dataset and soluble solids content of apples. Mendeley Data. doi:10.17632/bbhnwymkx7.1.

### Fontes sem DOI

- Beurier, G. nirs4all-datasets. GitHub, https://github.com/GBeurier/nirs4all-datasets, commit `5713d2336070284de3d16c1e04d702482ff3d2c7`.
- Eigenvector Research. Corn data set. https://www.eigenvector.com/data/Corn/corn.mat; página de conjuntos de dados: https://eigenvector.com/resources/data-sets/.
- Pacote R OHPL (GPL-3). https://github.com/nanxstats/OHPL (`data/wheat.rda`, `man/beer.Rd`).
- Pelliccia, D. nirpyresearch (MIT). https://github.com/nevernervous78/nirpyresearch (`data/Honey2021.csv`; `data/peach_spectra_brix.csv` no commit `5732a44`; `data/NIRplums_brix_firmness.csv` no commit `5b73186`).
- Pelliccia, D. (2018). Partial least squares regression in Python. NIRPY Research, 14/06/2018. https://nirpyresearch.com/partial-least-squares-regression-python/ (descrição da base do pêssego).
- University of Copenhagen (UCPH), repositório ERDA: `Marzipan.zip` (https://sid.erda.dk/share_redirect/AY8wS3D8Kn/Marzipan.zip) e `Wheat kernels .zip` (https://sid.erda.dk/share_redirect/dLQ6VHNshw/Wheat%20kernels%20.zip).
