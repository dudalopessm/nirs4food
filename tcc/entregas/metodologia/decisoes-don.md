# Decisões metodológicas: base Trigo DON

Registro de 27/11/2026. Base: `wheat_don_intact_milled` (408 amostras físicas no raw, 404 depois de tirar os outliers da seção 3, cada uma medida como grão intacto e moído, 1401 canais em 950–1650 nm).

## 1. Fonte espectral

**Decisão:** usar o espectro do grão moído (`Xmilled`) na análise principal. O intacto (`Xintact`) entra só como análise secundária.

**Por quê:** a farinha moída previu DON melhor que o grão inteiro nas mesmas amostras (R² = 0,94 na farinha). A escolha foi fixada antes de qualquer experimento, para não selecionar a fonte pelo resultado no teste.

**Cuidado:** intacto e moído são as mesmas amostras, então o split é agrupado por `sample_id` e as duas fontes usam os mesmos folds.

**Citar:** Almoujahed et al. (2025), *Prediction of Deoxynivalenol contamination in wheat kernels and flour based on visible near-infrared spectroscopy, feature selection and machine learning modelling*. PubMed 39805244.

## 1b. Rótulo: DON

**Decisão:** usar o DON (coluna `Deoxynivalenol` do `samples.csv`) como alvo, tanto na classificação ≥ 1000 µg/kg quanto na regressão com transformação Box-Cox.

**Por quê:** o limite legal da UE vale para o DON sozinho. O Regulamento (UE) 2024/1022 fixa 1000 µg/kg para grãos de cereais não processados (item 1.4.1) e 1500 µg/kg para trigo duro (item 1.4.2). No considerando 3, a Comissão diz que avaliou fixar limites para a soma de DON e suas formas acetiladas e modificadas, mas que não há dados suficientes nem método de rotina para isso. A regressão usa o mesmo alvo da classificação, por coerência.

**Transformação na regressão:** Box-Cox, y(λ) = (y^λ − 1)/λ para λ ≠ 0 e log y para λ = 0, com λ estimado por máxima verossimilhança só nos dados de treino de cada fold. O log é um caso particular, e o λ vem dos dados, e não de uma escolha nossa. A transformação exige y > 0, o que vale com os censurados em 1,95 µg/kg. As métricas são reportadas na escala original (µg/kg), depois da transformação inversa. Citar: Box & Cox, 1964, J. R. Stat. Soc. B 26(2):211–252, doi:10.1111/j.2517-6161.1964.tb00553.x.

**Citar:** Regulamento (UE) 2024/1022 da Comissão, de 8 de abril de 2024, que altera o Regulamento (UE) 2023/915 quanto aos teores máximos de desoxinivalenol nos alimentos. JO L, 2024/1022, 9.4.2024. ELI: http://data.europa.eu/eli/reg/2024/1022/oj

## 2. Valores abaixo do limite de quantificação

**Situação:** Depois de tirar os outliers, 29 das 404 amostras (7,2%) têm DON reportado como `<3.9` µg/kg, um dado censurado à esquerda.

**Decisão:**
- **Classificação (≥ 1000 µg/kg):** as 29 amostras entram como "abaixo", sem nenhum tratamento.
- **Regressão (Box-Cox):** substituir por LOQ/2 = 1,95 µg/kg (medium bound).
- **Sensibilidade:** repetir com LOQ = 3,9 (upper bound) e com as 29 amostras excluídas. O lower bound (0) não é possível, porque a Box-Cox exige valores positivos.
- **Métricas:** também reportar as métricas só nas amostras não censuradas.

**Por quê:** a substituição por LOQ/2 é a convenção padrão para dados censurados em contaminantes de alimentos. Com 7,2% de censura, o impacto esperado é pequeno, e a análise de sensibilidade demonstra isso.

**Citar:**
- Feraldi et al. (2023), *Evaluation of Statistical Treatment of Left-Censored Contamination Data: Example involving Deoxynivalenol Occurrence in Pasta and Pasta Substitute Products*, Toxins 15, 521. doi:10.3390/toxins15090521
- EFSA (2010), *Management of left-censored data in dietary exposure assessment of chemical substances*, EFSA Journal 8(3):1557. doi:10.2903/j.efsa.2010.1557

## 3. Outliers espectrais

**Decisão:** remover as 4 amostras marcadas como outliers no depósito (99022, 99098, 99631 e AT5-8185-05), como fizeram os autores (Nadeak et al., 2026, que as identificaram por T² de Hotelling e distância ortogonal em 1100–2499,5 nm com 3 componentes principais). A base fica com 404 amostras.

**Impacto:** 4 de 408 amostras (1%). Só uma está acima de 1000 µg/kg (99098, 2022), então os positivos passam de 121 para 120. Das outras, 99022 é de 2022, 99631 é de 2020 e AT5-8185-05 (França, 2021) é um dos censurados. Nenhum ano muda de situação no critério 3.

## Suposições

Estes pontos se apoiam no preprint da base (Nadeak et al., 2026, doi:10.26434/chemrxiv.15006267/v1) e são declarados no texto:

- **Unidade:** µg/kg. O preprint classifica as amostras pelo "EC limit of 1000 μg/kg DON".
- **Tipo de trigo:** o preprint descreve "404 naturally mycotoxin-contaminated winter wheat samples" e aplica o limite de trigo não processado em geral ("reduced the threshold of DON in unprocessed wheat from 1250 μg/kg to 1000 μg/kg in 2024"), e não o de trigo duro (1500 µg/kg, item 1.4.2 do Regulamento (UE) 2024/1022). Por isso, o trigo é tratado como comum. O preprint não diz isso com todas as letras.
- **Incerteza:** "The uncertainty level of DON of this method was determined at 30% at all range of concentrations" (preprint, citando o método LC-MS/MS de Sulyok et al., 2020, Anal. Bioanal. Chem. 412:2607–2620, doi:10.1007/s00216-020-02489-9). Rótulos perto de 1000 µg/kg ficam incertos, o que vai declarado no texto.
- **3,9 µg/kg:** nem o preprint nem a base dizem se é LOD ou LOQ. No texto, é chamado de "limite de reporte", e a substituição por metade desse valor segue a EFSA (2010).
- **Número de amostras:** a base tem 408 amostras (291 da Áustria e 117 da França), e o preprint fala em 404 (291 e 113). O depósito no Zenodo marca 4 amostras como outliers espectrais, pintadas de vermelho nas planilhas (99022, 99098 e 99631, da Áustria, e AT5-8185-05, da França), e o preprint diz que removeu 4 outliers. Sem elas sobram 404, mas na divisão 288 e 116, que também não bate com o preprint. Fonte: card da base no Hugging Face (food-ai-nexus/wheat-deoxynivalenol-nir-austria-france, seção Limitations). A discrepância vai declarada no texto.
