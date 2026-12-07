# Decisões: baseline de Reiter et al. (2026) (D1 a D8)

07/12/2026. Código: `src/fine-tuning/notebooks/baseline_reiter.py`, `rodar_tudo.py` e `analise_estatistica.py`, versão do pacote 2026-12-07. Referência: Reiter, R. et al. (2026). *Tabular foundation models for robust calibration of near-infrared chemical sensing data*. arXiv:2605.21544 (`papers/reiter-tabpfn-em-nir.pdf`).

Esta versão muda resultados em relação ao pacote anterior (D1 a D4). Por isso todo o baseline roda de novo, numa máquina só, e nenhum par da versão anterior entra na análise.

## Mudam resultados

### D1. Filtro gaussiano: padrão do nirs4all (`order=2, sigma=1`)

O artigo lista "Gaussian smoothing" como opção extra dos modelos lineares (§2.3, Tabela 1), sem parâmetros. O Reiter roda tudo no nirs4all (§2.2), e o padrão de `nirs4all.operators.transforms.Gaussian` é `order=2, sigma=1`, que é a segunda derivada do kernel gaussiano, e não uma suavização pura. A versão anterior usava `order=0`.

**Decisão:** usar o padrão do nirs4all, escrito explicitamente no código. Afeta só PLS e Ridge (Fase 1 da grade dos lineares).

**Registrar no texto:** o artigo chama a opção de suavização, mas o operador padrão do pacote que ele usa é uma derivada; seguimos o pacote.

### D2. Espectros acima do limite do TabPFN vão inteiros

O TabPFN 2.5 declara 2000 colunas como limite do pré-treino (`MAX_NUMBER_OF_FEATURES`), e o 3.5 declara 20000. Só a `reg_sst_maca_ftnir_mendeley` (8296 canais) passa do limite do 2.5. A versão anterior subamostrava para 2000 canais igualmente espaçados.

**Decisão:** não subamostrar. Acima do limite, o TabPFN recebe `ignore_pretraining_limits=True`, como faz o wrapper `TabPFNNIRSRegressor` do próprio nirs4all. O artigo tem conjuntos de até 4200 canais e não descreve subamostragem.

**Observação:** o TabPFN usa no máximo 500 colunas sorteadas por estimador (`max_features_per_estimator=500`, padrão do pacote). Com `n_estimators=1` na CV, a escolha de pipeline do TabPFN-opt se baseia num sorteio de 500 canais sempre que o espectro tem mais que isso. É o comportamento padrão do TabPFN e vale igualmente para o artigo.

### D3. Modo determinístico e sem TF32

O artigo diz "fixed random seeds and deterministic settings when supported by the underlying libraries" (§2.8). A versão anterior só fixava as sementes. Na GPU, várias somas paralelas mudam de ordem a cada execução, e em ponto flutuante a ordem muda o resultado. Na CNN, essas diferenças se acumulam ao longo das épocas e podem mudar o trial escolhido pelo Optuna.

**Decisão:** `torch.use_deterministic_algorithms(True, warn_only=True)`, `cudnn.deterministic=True`, `cudnn.benchmark=False`, `CUBLAS_WORKSPACE_CONFIG=:4096:8` e TF32 desligado no cuDNN e no matmul. Placas a partir da série RTX 30 usam TF32 nas convoluções por padrão; a série GTX 16 não tem TF32. Com TF32 desligado, todas fazem as contas em float32. A configuração aplicada fica gravada no `ambiente.json`.

**Limite:** garante repetição exata na mesma máquina. Placas de arquiteturas diferentes ainda podem diferir no fim da casa decimal (kernels diferentes), e o CatBoost em GPU não garante determinismo. Por isso todos os pares de uma análise saem de uma máquina só.

**Citar:** PyTorch. *Reproducibility*. https://pytorch.org/docs/stable/notes/randomness.html

### D4. TabPFN em float32

Por padrão (`inference_precision="auto"`), o TabPFN usa precisão mista na GPU. A documentação do pacote estima diferença relativa de ~1e-3 nas predições em relação a float32, e ela depende da placa. Na seleção do TabPFN-opt, pipelines quase empatadas na CV poderiam trocar de posição por esse ruído, e isso muda o RMSEP de teste.

**Decisão:** `inference_precision=torch.float32`. O artigo rodou o TabPFN em CPU (§2.8), que já usa float32. A GPU é mantida porque é mais rápida; o custo do float32 é mais tempo e mais memória da placa.

## Não mudam resultados (execução)

### D5. Threads por processo

Com N processos em paralelo, cada um recebe `núcleos // N` threads (BLAS, PyTorch e CatBoost). Antes, cada processo usava todos os núcleos, e com 4 processos havia 4 vezes mais threads que núcleos.

### D6. Memória do CatBoost na GPU

`gpu_ram_part = 0,8 / N`. O padrão do CatBoost (0,95) reserva quase toda a placa em cada processo; no Windows, a memória de vídeo que falta passa a ser RAM do sistema pelo PCIe, sem erro, só lentidão. O parâmetro só limita a memória reservada, não o treino.

### D7. Índices dos lotes da CNN

A permutação de cada época continua sorteada na CPU, com a mesma semente e a mesma sequência, e vai para a GPU uma vez por época. Antes, um pedaço ia a cada lote, e cada cópia fazia a CPU esperar a GPU. O treino é idêntico.

## Análise estatística

### D8. Duas análises, uma por versão do TabPFN

O artigo compara 6 modelos de regressão e 5 de classificação com o TabPFN 2.5. Rodamos também o 3.5.

**Decisão:** análise principal igual à do artigo (TabPFN 2.5) e uma secundária com o 3.5 no lugar do 2.5. Não juntamos as duas versões numa análise só: cada modelo a mais aumenta a distância crítica e muda o rank de todos. Fora isso, `analise_estatistica.py` segue a §2.7 (média por base, rank por base, Friedman, Nemenyi; versões com e sem CNN como na Tabela 4; vitórias por base como na Tabela 2) e recalcula o iRMSEP a partir dos RMSEP.

**Fórmula do Nemenyi:** CD = q_α·√(k(k+1)/(6B)), com q_α da amplitude estudentizada dividida por √2 (Demšar, 2006, `papers/demsar-ml.pdf`). Os ranks médios da Tabela 4 do artigo implicam B = 40 (ou 20 com empates) na regressão e B = 12 (ou 6) na classificação. Com essa fórmula, a CD seria 1,19 (ou 1,69) e 1,76 (ou 2,49); o artigo reporta 1,520 e 2,345. Não conseguimos reproduzir a CD do artigo a partir dos ranks publicados e usamos a fórmula de Demšar.

**Citar:** Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. *JMLR* 7:1–30.

**Cautela:** a classificação tem 6 configs em 5 bases. Com tão poucas bases, o Friedman tem pouco poder; o artigo pede a mesma cautela com 12 conjuntos.
