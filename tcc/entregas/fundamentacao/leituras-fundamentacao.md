# Leituras para a Fundamentação (E2)

Base: citações da contextualização-v2. Instrução da E2: para cada conceito, definição, histórico, avanços recentes e exemplos.
Conferência: os arXiv foram checados na API do arXiv em 26/11/2026; Deryck et al. foi checado na ScienceDirect. Os demais são publicações conhecidas e não foram reabertos.

## Prioridade 1: núcleo do trabalho (ler inteiro)

**2.x Modelos fundacionais tabulares / TabPFN**
1. HOLLMANN et al. (2025), *Accurate predictions on small data with a tabular foundation model*, Nature 637. Define o TabPFN, o pré-treino em dados sintéticos, o ICL e o ajuste fino. É a base do método.
2. PRIOR LABS TEAM (2026), *TabPFN-3.5: Technical Report*, arXiv:2609.17895. Traz os limites (1M amostras, 6k variáveis) e as mudanças em relação ao 2.5. ⚠ No arXiv, o primeiro autor é Benjamin Jäger: verificar como citar a autoria.
3. PRIOR LABS (2026), documentação *Fine-tuning*. Fonte do procedimento de ajuste fino e do alerta de sobreajuste em bases com menos de 1k amostras.

**2.x Trabalhos relacionados (lacuna)**
4. REITER et al. (2026), *Tabular foundation models for robust calibration of near-infrared chemical sensing data*, arXiv:2605.21544. É o trabalho mais próximo (TabPFN-2.5 em NIR) e o baseline da lacuna.
5. BARKOV et al. (2026), *From field-scale to large-scale spectral libraries: tabular foundation models in soil spectroscopy*, arXiv:2608.00608. Mostra TFM em espectroscopia de solos e propõe o ajuste fino como próximo passo.
6. PAN et al. (2026), arXiv:2608.02157. Adapta a representação do espectro para o TabPFN (Raman). ⚠ **O título na referência está errado.** O título real é *RamanPFN: A physics-guided spectral foundation framework for in-context learning across diverse Raman applications*.
7. BEURIER et al. (2026), *Reframing preprocessing selection as model-internal calibration in NIR spectroscopy*, arXiv:2605.13587. É o benchmark de PLS/Ridge com pré-processamento, usado como referência dos métodos clássicos. Hoje só aparece em trecho riscado: decidir se a citação fica.

## Prioridade 2: conceitos de base (ler as seções relevantes)

**2.x Dados tabulares e aprendizado profundo**
8. BORISOV et al. (2024), *Deep neural networks and tabular data: a survey*, IEEE TNNLS 35(6). Dá a definição e o histórico do DL em tabelas.
9. SHWARTZ-ZIV; ARMON (2022), *Tabular data: deep learning is not all you need*, Information Fusion 81. É a evidência de que GBDT ≥ DL em tabelas.
10. van BREUGEL; van der SCHAAR (2024), *Position: why tabular foundation models should be a research priority*, ICML (PMLR 235). Sustenta a motivação para TFMs.
11. BOMMASANI et al. (2021), *On the opportunities and risks of foundation models*, arXiv:2108.07258. Define "modelo fundacional".

**2.x Espectroscopia NIR e quimiometria**
12. PASQUINI (2018), *Near infrared spectroscopy: a mature analytical technique with new perspectives*, Anal. Chim. Acta 1026. Cobre a física (sobretons e bandas sobrepostas) e o histórico.
13. DERYCK et al. (2026), *A step-by-step tutorial to local PLS analyses for NIR spectroscopic data analysis*, Anal. Chim. Acta 1401. Cobre o PLS e as variantes locais.

**2.x NIR aplicada a alimentos**
14. FODOR et al. (2024), *The role of NIR spectroscopy in food quality assurance: a review of the past two decades*, Foods 13(21). Dá o panorama e os exemplos de aplicação.

## Lacunas na fundamentação (inferido, não citado na contextualização; confirmar antes de usar)
- PFN/ICL: Müller et al., *Transformers can do Bayesian inference*, ICLR 2022; Hollmann et al., *TabPFN*, ICLR 2023. São necessárias para o histórico do TabPFN.
- PLS: Wold, Sjöström e Eriksson, *PLS-regression: a basic tool of chemometrics*, Chemom. Intell. Lab. Syst. 58 (2001).
- Pré-processamento NIR: Rinnan, van den Berg e Engelsen, *Review of the most common pre-processing techniques for near-infrared spectra*, TrAC 28 (2009). O objetivo específico 3 depende disso.
- NIR para DON em trigo/cevada: falta uma referência que sustente a justificativa social (buscar uma revisão).

Fora da fundamentação: Wazlawick, FAO, UN, UE 2024/1022 e os softwares nirs4all/nirs4all-datasets entram na metodologia ou na justificativa, não nos conceitos.
