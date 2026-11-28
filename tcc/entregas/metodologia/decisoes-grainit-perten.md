# Decisões: Grainit (B1, B2) e Perten (B3, B4)

27/11/2026. Fonte: planilhas `*_sensAIfood_*_metadata.xlsx` em `raw/NIRS4FoodPFN_Cereal_Pilot/provenance/originals/` (`sensAIfood_Grainit.zip` e `sensAIfood_Perten.zip`, Zenodo 15838272).

## Harmonização da proteína (B1 a B4)

1. Converter o Grainit de "as is" para base seca.
2. Trocar o fator N de 6,25 para 5,6 em todas as bases.
3. Reportar as métricas de B1 e B2 separadas por tipo de referência (Infratec × química).

As duas conversões são multiplicativas, então a ordem não muda o resultado.

## 1. Base seca

A planilha do Grainit diz "Units for Protein: % as is". A da Perten diz "DB for all protein measurement supplied".

**Decisão:** proteína das quatro bases em base seca.
- Perten: nada muda.
- Grainit: PB_seca = PB_as_is × 100 / (100 − U), com U = umidade de cada amostra.
- Umidade: fica como está, em g/100 g do produto como recebido.

**Citar:**
- USDA GIPSA (2000). Protein Certification. *Federal Register* 65(214):66228–66230, doc. 00-28146. Dá a fórmula X = P(100 − PX)/88, que passa a proteína de trigo da base 12% para outra base PX. Usamos o caso geral P₂ = P₁(100 − M₂)/(100 − M₁) com M₂ = 0; o texto deve dizer que generalizamos.
- USDA AMS/FGIS (2024). *Moisture basis*, reunião do Grain Inspection Advisory Committee, maio de 2024. https://www.ams.usda.gov/about-ams/giac-may-2024-meeting/moisture. Base padrão no NIRT: trigo 12%, cevada e milho 0%, soja 13%. Afirma que proteína e umidade são inversamente proporcionais e que um resultado "as is" sem a umidade não pode ser normalizado.
- ISO 712-1:2024. *Cereals and cereal products — Determination of moisture content — Part 1: Reference method*. Define a umidade usada no denominador.
- Delwiche, S. R. (1995). Single wheat kernel analysis by near-infrared transmittance: protein content. *Cereal Chem.* 72(1):11–16. Precedente em NIR: ajusta a proteína de referência para base 12% usando a massa seca em estufa.

## 2. Fator nitrogênio → proteína

A Perten declara N × 6,25. O Grainit não declara o fator.

**Decisão:** usar 5,6 em todas as bases, multiplicando por 5,6 / 6,25. No Grainit, assumimos que o fator original era 6,25 e declaramos isso no texto.

**Por quê:** a proteína só é comparável entre bases no LOBO se o fator for o mesmo. Mariotti et al. propõem 5,6 como fator padrão no lugar de 6,25. Delwiche (1995) usou 5,7, o que mostra que o fator varia na literatura.

**Citar:** Mariotti, F.; Tomé, D.; Mirand, P. P. (2008). Converting nitrogen into protein: beyond 6.25 and Jones' factors. *Crit. Rev. Food Sci. Nutr.* 48(2):177–184.

## 3. Referência Infratec nas amostras italianas

A planilha do Grainit diz "Reference Method Protein: Infratec (Italy), Oven for the other countries". A umidade segue o mesmo padrão. Nas amostras italianas, o alvo é a leitura de outro NIR, e não uma análise química.

| Base | Itália (Infratec) | Química |
|---|---|---|
| B1 Cevada | 41 de 86 (2017) | 45 (França 2021) |
| B2 Trigo | 307 de 410 (2016, 2017, 2021) | 103 (França 2021, Rússia 2020) |

**Decisão:** manter todas as amostras, reportar as métricas também por tipo de referência e declarar como limitação. Sem as italianas, B1 cairia para 45 amostras e B2 para 103.

**Limitação:** país e tipo de referência coincidem. Uma diferença entre os grupos pode vir do país, do ano ou da referência.

**Citar:** Mahato et al. (2026). *Food Anal. Methods* 19:208, doi:10.1007/s12161-026-03123-7. Em 100 amostras de trigo, o Infratec teve correlação r = 0,99 com o Dumas, mas leu em média 1,56 ponto percentual a menos. O Infratec fica perto da química, com viés próprio.

## 4. Métodos trocados no Grainit

As três planilhas do Grainit dão "Oven" para proteína e "Kjeldahl" para umidade. A Perten dá o par usual: Kjeldahl para proteína, estufa para umidade.

**Decisão:** tratar como erro de digitação. O texto descreve a referência não italiana como Kjeldahl (proteína) e estufa (umidade) e registra que a planilha original traz os métodos trocados.

## 5. Outros achados da Perten

- **Trigo duro:** a planilha do Trigo Perten lista as variedades "Durum, Wheat, Canadian Hard R". Isso sustenta a tarefa duro × comum (B4, Espanha 2007).
- **País:** "The name of the country might correspond to the country where the grain was grown or where the spectral data was acquired." O país não indica origem, e por isso sai do benchmark.
