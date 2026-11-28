# Prompt 2: explorar novas bases no nirs4all-datasets

## Contexto do projeto
TCC em Ciência da Computação, com meta de submeter um paper ao IJCNN. Tema: "Aprendizado Fundacional para Espectroscopia no Infravermelho", aplicado a alimentos (trigo, cevada, sêmolas). Preciso de rigor científico: nada deve ser inferido sem verificação.

## Pergunta de pesquisa
O ajuste fino do TabPFN-3.5 em um conjunto de bases de espectros NIR de alimentos melhora a predição em bases que não participaram do ajuste, em comparação com (a) o mesmo modelo só com aprendizado em contexto e (b) métodos de referência da quimiometria (PLS+Ridge, PLS-DA)?

## Fonte da verdade
As decisões e os critérios estão em `tcc/entregas/metodologia/`: `resumo-criterios-tarefas.md`, `decisoes-don.md` e `decisoes-grainit-perten.md`. Leia os três antes de começar. As tarefas atuais já foram criadas na etapa anterior; o registro de decisões dessa etapa diz onde estão e em que formato. Se este prompt e os documentos divergirem, os documentos vencem; me avise da divergência.

## Decisões já tomadas
- Só NIR (sem MIR/Raman).
- Avaliação leave-one-base-out: ajusta em várias bases e testa numa base inteira deixada de fora. Um modelo fine-tunado por tarefa, com meta de ~10 bases por tarefa para testes estatísticos entre bases (Wilcoxon pareado, Friedman + post-hoc).
- Métricas: MAE, RMSE e R² na regressão; balanced accuracy, macro-F1 e recall por classe na classificação.
- Protocolo de referência: Reiter et al. (2026). Seleção de modelo só na calibração, com CV estratificada e agrupada de 5 folds nas bases de calibração juntas. Sem SPXY e sem partições originais: o teste externo é a base deixada de fora (ver "Esquema de avaliação" em `resumo-criterios-tarefas.md`).
- Fora de escopo: pré-treino, priors sintéticos, outros modelos fundacionais tabulares.
- Ano, espectrômetro, espécie, preparo, marca e país saem do benchmark principal (ficam só para análises de generalização).
- Proteína é comparada em base seca e com fator N × 5,6. A umidade fica como recebida (g/100 g).
- DON: o alvo é o DON (não a soma com formas acetiladas), em µg/kg. Classificação no limite de 1000 µg/kg (1500 µg/kg para trigo duro, Reg. (UE) 2024/1022) e regressão com Box-Cox estimada no treino.

## O que já temos
| Base | Regressão | Classificação |
|---|---|---|
| Cevada Grainit | umidade, proteína | — |
| Trigo Grainit | umidade, proteína | — |
| Cevada Perten | umidade, proteína | — |
| Trigo Perten | proteína | trigo duro × comum (Espanha 2007) |
| Trigo DON | DON (Box-Cox) | DON ≥ 1000 µg/kg |
| Sêmolas (3 marcas = 1 base) | — | nível de adição de fibra (0 / 3,5 / 7%) |

Hoje, por tarefa: umidade 3 bases, proteína 4, DON (regressão e classificação) 1, nível de fibra 1, duro × comum 1. Confira esses números nas tarefas criadas antes de somar.

## Critérios (os mesmos de `resumo-criterios-tarefas.md`, aplicados às bases novas)
1. **Aderência:** regressão de composição ou de contaminante; classificação de DON, de autenticidade do trigo ou de adição de fibra.
2. **Rótulo confiável:** conferido na fonte original (planilha, artigo ou depósito).
3. **Pelo menos 5 amostras por classe**, contadas por grupo quando há repetições.
4. **Sem redundância:** a mesma amostra física medida de duas formas (ex.: intacto e moído) conta como uma tarefa.
5. **Uma base por tarefa**, para a base inteira poder ficar de fora.
6. Não há limiar de saturação. Se a tarefa só servir para generalização (ano, país etc.), diga isso em vez de avaliar.

## O que preciso de você
Me ajude a navegar https://github.com/GBeurier/nirs4all-datasets base por base. Para cada base, levante:
1. Alimento, alvo(s) e tarefa (regressão/classificação), e a qual das nossas tarefas ela se soma (ou se seria nova).
2. Instrumento, faixa espectral, resolução, número de amostras e de variáveis. Se a faixa não cobrir 950–1650 nm, diga.
3. Método de referência do rótulo (química ou outro NIR, como no Infratec do Grainit) e se há repetições da mesma amostra (precisam ficar no mesmo grupo).
4. Unidades e convenções que afetam a harmonização: proteína em base seca ou "as is" e com que umidade; fator N declarado; DON em µg/kg ou mg/kg, total ou só DON; limite de reporte e censurados.
5. Licença, citação e documentação. Partições originais só como informação: não serão usadas.
6. Risco de vazamento: a mesma amostra, campanha ou depósito aparecer em mais de uma base, incluindo as nossas (ex.: sensAIfood/Zenodo 15838272, Nadeak et al. 2026).
7. Qualidade e limitações: dados faltantes, outliers marcados, metadados inconsistentes ou trocados.
8. Situação em cada critério (1 a 5): passa / não passa / não verificável, com o motivo.

Depois, agrupe por tarefa, some com as nossas e diga, por tarefa, quantas bases elegíveis existem, quanto falta para ~10 e quais tarefas são inviáveis. Proponha uma tabela final (usar / usar com ressalvas / descartar) com justificativa, e liste as dúvidas que dependem de mim ou do meu orientador.

## Regras
- Uma base por vez; me mostre o resultado antes de seguir.
- Não invente metadados: se não estiver no repositório ou na publicação original, escreva "não encontrado".
- Cite o caminho (arquivo e linha, ou URL e seção) de onde veio cada informação.
- Somente leitura e análise: não modifique o repositório externo, `raw/`, as tarefas criadas nem os documentos de metodologia.
- Seja conciso; não faça perguntas que não mudem a decisão.
