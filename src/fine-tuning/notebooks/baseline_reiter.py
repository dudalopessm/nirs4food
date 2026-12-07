"""Baseline de Reiter et al. (2026) sobre data/benchmark_v2 (notebook 05).

Uso:  python baseline_reiter.py --modelo PLS [--configs a,b] [--saida DIR] [--trials-cnn N]
Modelos: PLS (PLS ou PLS-DA, conforme o tipo), Ridge, TabPFN-Raw, TabPFN-opt, CatBoost, CNN-1D.
Cada linha de resultado é gravada assim que sai; pares (config, modelo, versão) já presentes são pulados.

Marcações: [R] Reiter et al. (2026), [N] nirs4all 1.6.1, [D] decisão da autora. As decisões numeradas (D1, D2, ...)
estão em tcc/entregas/metodologia/decisoes-baseline.md.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import platform
import sys
import time
import traceback
import warnings
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
os.environ.setdefault("TABPFN_NO_BROWSER", "1")
# [R §2.8] "deterministic settings when supported": o cuBLAS só tem ordem de soma fixa com este workspace,
# e a variável precisa existir antes de o PyTorch criar o contexto CUDA [D, decisoes-baseline.md D3]
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")

RAIZ = Path(__file__).resolve().parent.parent
BENCH = RAIZ / "data/benchmark_v2"
SAIDA_PADRAO = RAIZ / "data/resultados/baseline_reiter"
SEMENTE = 0
# Muda a cada alteração que muda resultados. O rodar_tudo.py não continua uma saída gravada por outra versão.
VERSAO_PACOTE = "2026-12-07"
# Recursos por processo, definidos pelo rodar_tudo.py quando há N processos em paralelo [D5, D6].
# Com 1 processo: todos os núcleos e 80% da memória da GPU para o CatBoost (o padrão dele, 95%, não deixa folga).
THREADS = int(os.environ.get("BASELINE_THREADS", os.cpu_count() or 1))
GPU_RAM_PART = float(os.environ.get("BASELINE_GPU_RAM_PART", 0.8))


def configurar_torch():
    """Modo determinístico e sem TF32 [D3]; threads do processo [D5]. Chamar antes de qualquer conta no PyTorch.

    - use_deterministic_algorithms: só algoritmos com ordem de soma fixa (warn_only: avisa, em vez de parar, se
      alguma operação não tiver versão determinística).
    - cudnn.deterministic / benchmark=False: o cuDNN não escolhe o algoritmo de convolução por tempo medido.
    - TF32 desligado: placas a partir da série RTX 30 usam TF32 nas convoluções por padrão; a série GTX 16 não tem
      TF32. Desligado, todas fazem as contas em float32.
    Garante repetição exata na mesma máquina; placas de arquiteturas diferentes ainda podem diferir no fim da casa
    decimal, por isso todos os pares de uma análise saem de uma máquina só.
    """
    import torch
    torch.use_deterministic_algorithms(True, warn_only=True)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.set_num_threads(THREADS)

from sklearn.cross_decomposition import PLSRegression
from sklearn.decomposition import PCA
from sklearn.linear_model import Ridge
from sklearn.metrics import balanced_accuracy_score
from sklearn.preprocessing import MinMaxScaler, StandardScaler

from nirs4all.operators.splitters import SPXYGFold
from nirs4all.operators.models.sklearn import PLSDA
from nirs4all.operators.transforms import (ASLSBaseline, AreaNormalization, ExtendedMultiplicativeScatterCorrection, Gaussian,
                                           Haar, OSC, SavitzkyGolay, StandardNormalVariate)

MODELOS_ORDEM = ["PLS", "Ridge", "TabPFN-Raw", "TabPFN-opt", "CatBoost", "CNN-1D"]
VERSOES_TABPFN = ["2.5", "3.5"]
# Limite de canais do pré-treino (InferenceConfig.MAX_NUMBER_OF_FEATURES). Acima dele o espectro vai inteiro, sem
# subamostrar, com ignore_pretraining_limits=True, como no wrapper TabPFN do nirs4all [N; D2]
LIMITE_FEATURES = {"2.5": 2000, "3.5": 20000}
CKPT = {("2.5", "reg"): "tabpfn-v2.5-regressor-v2.5_real.ckpt", ("2.5", "cls"): "tabpfn-v2.5-classifier-v2.5_real.ckpt"}

# ----------------------------------------------------------------------------------------------------------------
# Grades [R, Tabela 1]. Ordem: linha de base/derivada -> espalhamento -> representação -> escala.
# ----------------------------------------------------------------------------------------------------------------
BASE_A = ["None", "ASLS", "SG(11,2,1)", "SG(15,2,1)", "SG(21,2,1)", "SG(15,3,2)", "SG(21,3,2)"]
BASE_B = BASE_A + ["Gaussian"]
ESPALH = ["None", "SNV", "EMSC"]
REPR_A = ["None", "PCA0.25", "OSC"]
REPR_B = ["None", "Haar", "AreaNorm", "OSC"]
ESCALA_B = ["None", "StandardScaler", "MinMaxScaler"]
GRADE = {"A": dict(fase1=[(b, e) for b in BASE_A for e in ESPALH], repr=REPR_A, escala=["None"]),
         "B": dict(fase1=[(b, e) for b in BASE_B for e in ESPALH], repr=REPR_B, escala=ESCALA_B)}
GRADE_DO_MODELO = {"PLS": "B", "Ridge": "B", "TabPFN-opt": "A", "CatBoost": "A", "CNN-1D": "A"}


def nome_pipeline(p):
    return " > ".join(p)


def passo_sem_estado(nome):
    """Passos que agem espectro a espectro (não aprendem nada do treino): podem ser aplicados a todas as amostras."""
    if nome == "None":
        return None
    if nome == "ASLS":
        return ASLSBaseline(lam=1e6, p=0.01, max_iter=50, tol=1e-3)
    if nome.startswith("SG("):
        w, p, d = (int(v) for v in nome[3:-1].split(","))
        return SavitzkyGolay(window_length=w, polyorder=p, deriv=d, delta=1.0)
    if nome == "Gaussian":
        # Padrão do nirs4all, explícito: order=2 é a 2ª derivada do kernel gaussiano. O artigo diz "Gaussian
        # smoothing" sem parâmetros; o Reiter usa o nirs4all, então seguimos o padrão dele [N; D1]
        return Gaussian(order=2, sigma=1)
    if nome == "SNV":
        return StandardNormalVariate()
    if nome == "Haar":
        return Haar()
    if nome == "AreaNorm":
        return AreaNormalization(method="sum")
    raise KeyError(nome)


def janela_valida(nome, p):
    if nome.startswith("SG("):
        w = int(nome[3:-1].split(",")[0])
        return w <= p
    return True


class Cache:
    """Guarda o resultado dos passos sem estado por config (todas as amostras de uma vez)."""

    def __init__(self, X):
        self.X = X
        self.memo = {}

    def base(self, nome):
        if nome not in self.memo:
            t = passo_sem_estado(nome)
            self.memo[nome] = self.X if t is None else np.asarray(t.fit_transform(self.X), float)
        return self.memo[nome]


def y_para_osc(y, tipo):
    """OSC usa y. Na classificação, y vira 0/1 (binário) ou one-hot (multiclasse) [D, registro B]."""
    if tipo == "regressão":
        return np.asarray(y, float)
    classes = np.unique(y)
    if len(classes) == 2:
        return (np.asarray(y) == classes[1]).astype(float)
    return (np.asarray(y)[:, None] == classes[None, :]).astype(float)


def transformar(pipe, cache, idx_tr, idx_te, y_tr, tipo):
    """Aplica a pipeline: passos com estado (EMSC, PCA, OSC, escaladores) ajustados só em idx_tr."""
    b, e = pipe[0], pipe[1]
    r = pipe[2] if len(pipe) > 2 else "None"
    s = pipe[3] if len(pipe) > 3 else "None"
    Xb = cache.base(b)
    Xtr, Xte = Xb[idx_tr], Xb[idx_te]
    if e == "SNV":
        t = StandardNormalVariate(); Xtr, Xte = t.fit_transform(Xtr), t.transform(Xte)
    elif e == "EMSC":
        t = ExtendedMultiplicativeScatterCorrection(degree=2); t.fit(Xtr); Xtr, Xte = t.transform(Xtr), t.transform(Xte)
    if r == "PCA0.25":
        p = Xtr.shape[1]
        k = min(math.floor(0.25 * p), len(Xtr) - 1, p)
        t = PCA(n_components=k, random_state=SEMENTE).fit(Xtr); Xtr, Xte = t.transform(Xtr), t.transform(Xte)
    elif r == "OSC":
        t = OSC(n_components=1, scale=True, method="dosc").fit(Xtr, y_para_osc(y_tr, tipo)); Xtr, Xte = t.transform(Xtr), t.transform(Xte)
    elif r in ("Haar", "AreaNorm"):
        t = passo_sem_estado(r); Xtr, Xte = t.fit_transform(Xtr), t.transform(Xte)
    if s == "StandardScaler":
        t = StandardScaler().fit(Xtr); Xtr, Xte = t.transform(Xtr), t.transform(Xte)
    elif s == "MinMaxScaler":
        t = MinMaxScaler().fit(Xtr); Xtr, Xte = t.transform(Xtr), t.transform(Xte)
    Xtr, Xte = np.asarray(Xtr, float), np.asarray(Xte, float)
    if not (np.isfinite(Xtr).all() and np.isfinite(Xte).all()):
        raise ValueError("pipeline gerou valores não finitos")
    return Xtr, Xte


# ----------------------------------------------------------------------------------------------------------------
# Splits [R §2.1, §2.4]
# ----------------------------------------------------------------------------------------------------------------
def codificar(y):
    classes, cod = np.unique(y, return_inverse=True)
    return classes, cod


def split_externo(X, y, grupos, tipo, part_fonte):
    if part_fonte is not None:
        cal = np.where(part_fonte == "calibracao")[0]; te = np.where(part_fonte == "teste")[0]
        return cal, te, "partição publicada pela fonte"
    if tipo == "regressão":
        sp = SPXYGFold(n_splits=1, test_size=0.30, metric="euclidean", y_metric="euclidean", aggregation="mean", random_state=SEMENTE)
        cal, te = next(sp.split(X, y, groups=grupos))
        return np.sort(cal), np.sort(te), "SPXYGFold 70/30 (regressão)"
    # Classificação: SPXY sem y dentro de cada classe, testes juntados [D]
    cal, te = [], []
    for c in np.unique(y):
        i = np.where(y == c)[0]
        sp = SPXYGFold(n_splits=1, test_size=0.30, metric="euclidean", y_metric=None, aggregation="mean", random_state=SEMENTE)
        a, b = next(sp.split(X[i], None, groups=grupos[i]))
        cal += list(i[a]); te += list(i[b])
    return np.sort(cal), np.sort(te), "SPXYGFold 70/30 dentro de cada classe (classificação)"


def folds_cv(X, y, grupos, tipo):
    sp = SPXYGFold(n_splits=3, metric="euclidean", y_metric="euclidean" if tipo == "regressão" else "hamming",
                   aggregation="mean", random_state=SEMENTE)
    yy = y if tipo == "regressão" else codificar(y)[1].astype(float)
    return [(np.sort(a), np.sort(b)) for a, b in sp.split(X, yy, groups=grupos)]


# ----------------------------------------------------------------------------------------------------------------
# Métricas
# ----------------------------------------------------------------------------------------------------------------
def rmse(a, b):
    return float(np.sqrt(np.mean((np.asarray(a, float) - np.asarray(b, float)) ** 2)))


def score(y, yp, tipo):
    return rmse(y, yp) if tipo == "regressão" else float(balanced_accuracy_score(y, yp))


def melhor(a, b, tipo):
    """True se a é estritamente melhor que b (empate fica com o primeiro da ordem) [D]."""
    return a < b if tipo == "regressão" else a > b


# ----------------------------------------------------------------------------------------------------------------
# Modelos
# ----------------------------------------------------------------------------------------------------------------
class EscalaY:
    """MinMaxScaler no alvo de regressão, ajustado no treino [N]; as predições voltam à escala original."""

    def __init__(self, y):
        self.s = MinMaxScaler().fit(np.asarray(y, float).reshape(-1, 1))

    def ida(self, y):
        return self.s.transform(np.asarray(y, float).reshape(-1, 1)).ravel()

    def volta(self, y):
        return self.s.inverse_transform(np.asarray(y, float).reshape(-1, 1)).ravel()


def pls_todas_k(Xtr, ytr_cod, Xte, kmax):
    """Predições do PLSRegression(scale=True) para k = 1..kmax com um só ajuste.

    O NIPALS do sklearn extrai os componentes em sequência, então os k primeiros de um ajuste com kmax componentes
    são os de um ajuste com k; a predição com k sai de W_k (P_kᵀ W_k)⁻¹ Q_kᵀ. Conferido contra o PLSRegression
    (diferença < 1e-13; registro B).
    """
    m = PLSRegression(n_components=kmax, scale=True).fit(Xtr, ytr_cod)
    W, P, Q = m.x_weights_, m.x_loadings_, m.y_loadings_
    Z = (Xte - m._x_mean) / m._x_std
    saidas = []
    for k in range(1, kmax + 1):
        R = W[:, :k] @ np.linalg.pinv(P[:, :k].T @ W[:, :k])
        saidas.append(Z @ (R @ Q[:, :k].T) * m._y_std + m._y_mean)
    return saidas


def plsda_cod(y_tr):
    classes = np.unique(y_tr)
    if len(classes) == 2:
        return classes, (y_tr == classes[1]).astype(float)
    return classes, (y_tr[:, None] == classes[None, :]).astype(float)


def plsda_decodificar(saida, classes):
    if len(classes) == 2:
        return classes[(np.asarray(saida).ravel() > 0.5).astype(int)]
    return classes[np.argmax(saida, axis=1)]


def tabpfn_estimador(versao, tipo, n_est, p):
    """TabPFN com o espectro inteiro e inferência em float32 [D2, D4].

    float32: o padrão "auto" usa precisão mista na GPU, que muda as predições em ~1e-3 relativo e depende da placa;
    na seleção do TabPFN-opt, pipelines quase empatadas na CV poderiam trocar de posição por esse ruído. O artigo
    rodou o TabPFN em CPU, que já é float32.
    """
    import torch
    from tabpfn import TabPFNClassifier, TabPFNRegressor
    from tabpfn.constants import ModelVersion
    kw = dict(n_estimators=n_est, random_state=SEMENTE, inference_precision=torch.float32)
    if p > LIMITE_FEATURES[versao]:
        kw["ignore_pretraining_limits"] = True
    cls = TabPFNRegressor if tipo == "regressão" else TabPFNClassifier
    if versao == "2.5":
        return cls(model_path=CKPT[(versao, "reg" if tipo == "regressão" else "cls")], **kw)
    return cls.create_default_for_version(ModelVersion.V3_5, **kw)


def catboost_estimador(tipo, iters):
    import torch
    from catboost import CatBoostClassifier, CatBoostRegressor
    kw = dict(iterations=iters, random_seed=SEMENTE, verbose=0, thread_count=THREADS)
    if torch.cuda.is_available():
        # gpu_ram_part só limita a memória reservada; não muda o treino [D6]
        kw.update(task_type="GPU", gpu_ram_part=GPU_RAM_PART)
    return (CatBoostRegressor if tipo == "regressão" else CatBoostClassifier)(**kw)


# ---- CNN-1D [R, Tabela 3; N] -----------------------------------------------------------------------------------
ESPACO_CNN = dict(
    filtros=[4, 8, 16, 32, 64, 128, 256], kernels=[3, 5, 7, 9, 11, 13, 15], strides=[1, 2, 3, 4, 5],
    ativ=["relu", "selu", "elu", "swish"], norm=["BatchNormalization", "LayerNormalization"])


def sortear_cnn(trial):
    E = ESPACO_CNN
    p = {"spatial_dropout": trial.suggest_float("spatial_dropout", 0.01, 0.50),
         "dropout_rate": trial.suggest_float("dropout_rate", 0.01, 0.50)}
    for n in ("filters1", "filters2", "filters3", "dense_units"):
        p[n] = trial.suggest_categorical(n, E["filtros"])
    for i in (1, 2, 3):
        p[f"kernel_size{i}"] = trial.suggest_categorical(f"kernel_size{i}", E["kernels"])
        p[f"strides{i}"] = trial.suggest_categorical(f"strides{i}", E["strides"])
    for n in ("activation1", "activation2", "activation3", "dense_activation"):
        p[n] = trial.suggest_categorical(n, E["ativ"])
    for n in ("normalization_method1", "normalization_method2"):
        p[n] = trial.suggest_categorical(n, E["norm"])
    return p


def cnn_valida(params, p):
    from nirs4all.operators.models.pytorch.nicon import _validate_nicon_length
    k = tuple(params[f"kernel_size{i}"] for i in (1, 2, 3)); s = tuple(params[f"strides{i}"] for i in (1, 2, 3))
    try:
        _validate_nicon_length((1, p), k, s)
    except Exception:
        return False
    L = p
    for ki, si in zip(k, s):
        L = math.floor((L - ki) / si + 1)
        if L < 1:
            return False
    return True


def cnn_treinar(params, Xtr, ytr, Xva, yva, tipo, n_classes, early_stopping):
    """Adam lr=1e-3, 100 épocas, lote 32, embaralhando [N]. Com validação: early stopping (paciência 10, melhores pesos)."""
    import torch
    from torch import nn
    from nirs4all.operators.models.pytorch.nicon import customizable_nicon, customizable_nicon_classification
    torch.manual_seed(SEMENTE); np.random.seed(SEMENTE)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    p = Xtr.shape[1]
    modelo = (customizable_nicon((1, p), params=params) if tipo == "regressão"
              else customizable_nicon_classification((1, p), num_classes=n_classes, params=params)).to(dev)
    binario = tipo != "regressão" and n_classes <= 2
    if tipo == "regressão":
        perda = nn.MSELoss()
    elif binario:
        perda = nn.BCELoss()
    else:
        nll = nn.NLLLoss(); perda = lambda out, alvo: nll(torch.log(out.clamp_min(1e-12)), alvo)
    def tens(X):
        return torch.tensor(X, dtype=torch.float32, device=dev).unsqueeze(1)
    def alvo_t(y):
        if tipo == "regressão" or binario:
            return torch.tensor(y, dtype=torch.float32, device=dev).view(-1, 1)
        return torch.tensor(y, dtype=torch.long, device=dev)
    Xt, yt = tens(Xtr), alvo_t(ytr)
    opt = torch.optim.Adam(modelo.parameters(), lr=1e-3)
    g = torch.Generator(device="cpu"); g.manual_seed(SEMENTE)
    melhor_perda, melhor_estado, sem_melhora = np.inf, None, 0
    if early_stopping:
        Xv, yv = tens(Xva), alvo_t(yva)
    tem_bn = any(isinstance(m, nn.BatchNorm1d) for m in modelo.modules())
    for _ in range(100):
        modelo.train()
        # A permutação é sorteada na CPU (mesma sequência de antes) e vai para a GPU uma vez por época. Copiar um
        # pedaço a cada lote fazia a CPU esperar a GPU terminar o lote anterior [D7]
        ordem = torch.randperm(len(Xt), generator=g).to(dev)
        for i in range(0, len(Xt), 32):
            j = ordem[i:i + 32]
            if len(j) < 2 and tem_bn:
                continue        # BatchNorm não treina com lote de 1 amostra
            opt.zero_grad(); l = perda(modelo(Xt[j]), yt[j]); l.backward(); opt.step()
        if early_stopping:
            modelo.eval()
            with torch.no_grad():
                lv = float(perda(modelo(Xv), yv))
            if lv < melhor_perda - 0:
                melhor_perda, sem_melhora = lv, 0
                melhor_estado = {k: v.detach().clone() for k, v in modelo.state_dict().items()}
            else:
                sem_melhora += 1
                if sem_melhora >= 10:
                    break
    if early_stopping and melhor_estado is not None:
        modelo.load_state_dict(melhor_estado)
    modelo.eval()
    return modelo


def cnn_prever(modelo, X, tipo, n_classes):
    import torch
    dev = next(modelo.parameters()).device
    with torch.no_grad():
        out = modelo(torch.tensor(X, dtype=torch.float32, device=dev).unsqueeze(1)).cpu().numpy()
    if tipo == "regressão":
        return out.ravel(), None
    if n_classes <= 2:
        p1 = out.ravel(); return (p1 > 0.5).astype(int), np.column_stack([1 - p1, p1])
    return out.argmax(1), out


# ----------------------------------------------------------------------------------------------------------------
# Avaliação de uma pipeline na CV
# ----------------------------------------------------------------------------------------------------------------
class Avaliador:
    def __init__(self, modelo, versao, tipo, cache, cal, folds, y, n_trials_cnn, registros, ctx):
        self.modelo, self.versao, self.tipo = modelo, versao, tipo
        self.cache, self.cal, self.folds, self.y = cache, cal, folds, y
        self.n_trials_cnn, self.registros, self.ctx = n_trials_cnn, registros, ctx
        self.memo = {}
        self.classes = np.unique(y) if tipo != "regressão" else None

    def _dados_fold(self, pipe):
        """Transforma cada fold (índices relativos à calibração) uma vez por pipeline."""
        out = []
        for a, b in self.folds:
            itr, ite = self.cal[a], self.cal[b]
            Xtr, Xte = transformar(pipe, self.cache, itr, ite, self.y[itr], self.tipo)
            out.append((Xtr, self.y[itr], Xte, self.y[ite]))
        return out

    def registrar(self, fase, pipe, hp, sc_folds):
        self.registros.append({**self.ctx, "fase": fase, "pipeline": nome_pipeline(pipe), "hiperparametros": json.dumps(hp),
                               **{f"fold{i + 1}": s for i, s in enumerate(sc_folds)}, "media": float(np.mean(sc_folds))})

    def avaliar(self, pipe, fase):
        """Devolve (score médio, hiperparâmetros) ou None se a pipeline for inválida."""
        chave = nome_pipeline(pipe)
        if chave in self.memo:          # mesma pipeline já avaliada (ex.: "None" da Fase 2 = pipeline da Fase 1)
            return self.memo[chave]
        p0 = self.cache.X.shape[1]
        if not janela_valida(pipe[0], p0):
            self.registros.append({**self.ctx, "fase": fase, "pipeline": chave, "hiperparametros": "", "media": np.nan,
                                   "observacao": "inválida: janela do SavGol maior que o nº de canais"})
            self.memo[chave] = None
            return None
        try:
            dados = self._dados_fold(pipe)
            res = getattr(self, "_" + self.modelo.replace("-", "_"))(pipe, fase, dados)
        except Exception as e:
            self.registros.append({**self.ctx, "fase": fase, "pipeline": chave, "hiperparametros": "", "media": np.nan,
                                   "observacao": f"inválida: {type(e).__name__}: {str(e)[:200]}"})
            res = None
        self.memo[chave] = res
        return res

    # ---- PLS / PLS-DA: k de 1 a 30, busca exaustiva [R]
    def _PLS(self, pipe, fase, dados):
        kmax = min(30, min(len(d[0]) for d in dados) - 1, min(d[0].shape[1] for d in dados))
        por_k = np.zeros((kmax, len(dados)))
        for f, (Xtr, ytr, Xte, yte) in enumerate(dados):
            if self.tipo == "regressão":
                ey = EscalaY(ytr)
                for k, yp in enumerate(pls_todas_k(Xtr, ey.ida(ytr), Xte, kmax)):
                    por_k[k, f] = rmse(yte, ey.volta(yp))
            else:
                classes, cod = plsda_cod(ytr)
                for k, s in enumerate(pls_todas_k(Xtr, cod, Xte, kmax)):
                    por_k[k, f] = balanced_accuracy_score(yte, plsda_decodificar(s, classes))
        for k in range(kmax):
            self.registrar(fase, pipe, {"n_components": k + 1}, list(por_k[k]))
        medias = por_k.mean(1)
        kb = int(np.argmin(medias) if self.tipo == "regressão" else np.argmax(medias))   # argmin/argmax: empate -> menor k
        return float(medias[kb]), {"n_components": kb + 1}

    # ---- Ridge: α log-uniforme em [1e-4, 1e2], Optuna TPE, 30 trials [R; N]
    def _Ridge(self, pipe, fase, dados):
        import optuna
        optuna.logging.set_verbosity(optuna.logging.WARNING)
        escalas = [EscalaY(d[1]) for d in dados]

        def objetivo(trial):
            a = trial.suggest_float("alpha", 1e-4, 1e2, log=True)
            sc = [rmse(yte, ey.volta(Ridge(alpha=a).fit(Xtr, ey.ida(ytr)).predict(Xte))) for (Xtr, ytr, Xte, yte), ey in zip(dados, escalas)]
            self.registrar(fase, pipe, {"alpha": a}, sc)
            return float(np.mean(sc))
        est = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(seed=SEMENTE))
        est.optimize(objetivo, n_trials=30)
        return float(est.best_value), {"alpha": est.best_params["alpha"]}

    # ---- TabPFN-opt: n_estimators = 1 na CV, sem busca [R]
    def _TabPFN_opt(self, pipe, fase, dados):
        sc, canais = [], None
        for Xtr, ytr, Xte, yte in dados:
            m = tabpfn_estimador(self.versao, self.tipo, 1, Xtr.shape[1])
            if self.tipo == "regressão":
                ey = EscalaY(ytr); m.fit(Xtr, ey.ida(ytr)); sc.append(rmse(yte, ey.volta(m.predict(Xte))))
            else:
                m.fit(Xtr, ytr); sc.append(float(balanced_accuracy_score(yte, m.predict(Xte))))
            canais = Xtr.shape[1]
        self.registrar(fase, pipe, {"canais_tabpfn": canais}, sc)
        return float(np.mean(sc)), {}

    # ---- CatBoost: 200 iterações na CV, sem busca [R]
    def _CatBoost(self, pipe, fase, dados):
        sc = []
        for Xtr, ytr, Xte, yte in dados:
            m = catboost_estimador(self.tipo, 200)
            if self.tipo == "regressão":
                ey = EscalaY(ytr); m.fit(Xtr, ey.ida(ytr)); sc.append(rmse(yte, ey.volta(m.predict(Xte))))
            else:
                m.fit(Xtr, ytr); sc.append(float(balanced_accuracy_score(yte, np.asarray(m.predict(Xte)).ravel())))
        self.registrar(fase, pipe, {}, sc)
        return float(np.mean(sc)), {}

    # ---- CNN-1D: Optuna TPE, 30 trials válidos por pipeline [R]
    def _CNN_1D(self, pipe, fase, dados):
        import optuna
        optuna.logging.set_verbosity(optuna.logging.WARNING)
        p = dados[0][0].shape[1]
        n_cls = len(self.classes) if self.classes is not None else 1

        def objetivo(trial):
            prm = sortear_cnn(trial)
            if not cnn_valida(prm, p):
                raise optuna.TrialPruned()      # [R §6.2] configuração inválida: descarta e sorteia outra
            sc = []
            for Xtr, ytr, Xte, yte in dados:
                if self.tipo == "regressão":
                    ey = EscalaY(ytr)
                    m = cnn_treinar(prm, Xtr, ey.ida(ytr), Xte, ey.ida(yte), self.tipo, 1, True)
                    sc.append(rmse(yte, ey.volta(cnn_prever(m, Xte, self.tipo, 1)[0])))
                else:
                    cl = {c: i for i, c in enumerate(self.classes)}
                    ytr_i, yte_i = np.array([cl[c] for c in ytr]), np.array([cl[c] for c in yte])
                    m = cnn_treinar(prm, Xtr, ytr_i, Xte, yte_i, self.tipo, n_cls, True)
                    sc.append(float(balanced_accuracy_score(yte_i, cnn_prever(m, Xte, self.tipo, n_cls)[0])))
            self.registrar(fase, pipe, prm, sc)
            return float(np.mean(sc))
        est = optuna.create_study(direction="minimize" if self.tipo == "regressão" else "maximize",
                                  sampler=optuna.samplers.TPESampler(seed=SEMENTE))
        validos, tentativas = 0, 0
        while validos < self.n_trials_cnn and tentativas < 50 * self.n_trials_cnn:
            est.optimize(objetivo, n_trials=1)
            tentativas += 1
            validos = sum(t.state == optuna.trial.TrialState.COMPLETE for t in est.trials)
        if validos == 0:
            raise ValueError(f"nenhuma configuração da CNN é válida para {p} canais ({tentativas} sorteios)")
        return float(est.best_value), dict(est.best_params)


# ----------------------------------------------------------------------------------------------------------------
# Reajuste final e teste
# ----------------------------------------------------------------------------------------------------------------
def ajustar_e_prever(modelo, versao, tipo, pipe, hp, cache, cal, te, y):
    """Reajusta o vencedor na calibração inteira e prevê o teste uma única vez. Devolve (pred, proba, info)."""
    Xtr, Xte = transformar(pipe, cache, cal, te, y[cal], tipo)
    ytr = y[cal]
    info = {}
    classes = np.unique(ytr) if tipo != "regressão" else None
    if modelo == "PLS":
        if tipo == "regressão":
            ey = EscalaY(ytr)
            m = PLSRegression(n_components=hp["n_components"], scale=True).fit(Xtr, ey.ida(ytr))
            return ey.volta(m.predict(Xte)), None, info
        m = PLSDA(n_components=hp["n_components"]).fit(Xtr, ytr)
        return m.predict(Xte), (m.classes_, m.predict_proba(Xte)), info
    if modelo == "Ridge":
        ey = EscalaY(ytr)
        return ey.volta(Ridge(alpha=hp["alpha"]).fit(Xtr, ey.ida(ytr)).predict(Xte)), None, info
    if modelo in ("TabPFN-opt", "TabPFN-Raw"):
        info = {"canais_tabpfn": Xtr.shape[1], "acima_limite_pretreino": Xtr.shape[1] > LIMITE_FEATURES[versao]}
        m = tabpfn_estimador(versao, tipo, 16, Xtr.shape[1])
        if tipo == "regressão":
            ey = EscalaY(ytr); m.fit(Xtr, ey.ida(ytr)); return ey.volta(m.predict(Xte)), None, info
        m.fit(Xtr, ytr); return m.predict(Xte), (m.classes_, m.predict_proba(Xte)), info
    if modelo == "CatBoost":
        m = catboost_estimador(tipo, 500)
        if tipo == "regressão":
            ey = EscalaY(ytr); m.fit(Xtr, ey.ida(ytr)); return ey.volta(m.predict(Xte)), None, info
        m.fit(Xtr, ytr); return np.asarray(m.predict(Xte)).ravel(), (np.asarray(m.classes_), m.predict_proba(Xte)), info
    if modelo == "CNN-1D":
        if tipo == "regressão":
            ey = EscalaY(ytr)
            m = cnn_treinar(hp, Xtr, ey.ida(ytr), None, None, tipo, 1, False)
            return ey.volta(cnn_prever(m, Xte, tipo, 1)[0]), None, info
        cl = {c: i for i, c in enumerate(classes)}
        m = cnn_treinar(hp, Xtr, np.array([cl[c] for c in ytr]), None, None, tipo, len(classes), False)
        pred, proba = cnn_prever(m, Xte, tipo, len(classes))
        return classes[pred], (classes, proba), info
    raise KeyError(modelo)


# ----------------------------------------------------------------------------------------------------------------
# Outliers espectrais e extrapolação [R §2.6; N: XOutlierFilter(method="pca_leverage")]
# ----------------------------------------------------------------------------------------------------------------
def outliers_t2(X, cal, te):
    Z = StandardNormalVariate().fit_transform(X)
    pca_full = PCA(random_state=SEMENTE).fit(Z[cal])
    k = int(np.searchsorted(np.cumsum(pca_full.explained_variance_ratio_), 0.95) + 1)
    pca = PCA(n_components=k, random_state=SEMENTE).fit(Z[cal])
    t2 = lambda M: np.sum(pca.transform(M) ** 2 / pca.explained_variance_, axis=1)
    lim = np.percentile(t2(Z[cal]), 95)
    return t2(Z[te]) > lim, k


# ----------------------------------------------------------------------------------------------------------------
# Execução por config
# ----------------------------------------------------------------------------------------------------------------
def carregar(cfg):
    t = json.loads((BENCH / cfg / "task.json").read_text(encoding="utf-8"))
    d = pd.read_csv(BENCH / cfg / "data.csv", dtype={"sample_id": str, "group_id": str, "particao_fonte": str}, low_memory=False)
    nm = [c for c in d.columns if c.startswith("nm_")]
    X = d[nm].to_numpy(float)
    y = d.alvo.to_numpy(float) if t["tipo"] == "regressão" else d.alvo.astype(str).to_numpy()
    part = None
    if "particao_fonte" in d.columns and d.particao_fonte.isin(["calibracao", "teste"]).all():
        part = d.particao_fonte.to_numpy()
    return t, d, X, y, part


def listar_configs():
    lst = []
    for p in sorted(BENCH.iterdir()):
        if (p / "task.json").exists():
            t = json.loads((p / "task.json").read_text(encoding="utf-8"))
            lst.append((t["n_amostras"] * t["n_canais"], t["config"], t["tipo"]))
    return [(c, tp) for _, c, tp in sorted(lst)]


def preparar_split(cfg, saida):
    """Split externo e folds, gravados em splits/ na primeira vez e relidos depois (iguais para todos os modelos)."""
    t, d, X, y, part = carregar(cfg)
    arq = saida / "splits" / f"{cfg}.json"
    if arq.exists():
        s = json.loads(arq.read_text(encoding="utf-8"))
        pos = {sid: i for i, sid in enumerate(d.sample_id)}
        cal = np.array([pos[i] for i in s["calibracao"]]); te = np.array([pos[i] for i in s["teste"]])
        folds = [(np.array(f["treino_pos"]), np.array(f["validacao_pos"])) for f in s["folds"]]
        return t, d, X, y, cal, te, folds, s["origem_split"]
    grupos = d.group_id.to_numpy()
    if t["tipo"] == "classificação":
        mist = d.groupby("group_id").alvo.nunique()
        assert (mist == 1).all(), f"{cfg}: grupo com mais de uma classe"
    cal, te, origem = split_externo(X, y, grupos, t["tipo"], part)
    assert not set(grupos[cal]) & set(grupos[te]), f"{cfg}: grupo dos dois lados do split externo"
    folds = folds_cv(X[cal], y[cal], grupos[cal], t["tipo"])
    for a, b in folds:
        assert not set(grupos[cal][a]) & set(grupos[cal][b])
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text(json.dumps({"config": cfg, "origem_split": origem,
                               "calibracao": d.sample_id.iloc[cal].tolist(), "teste": d.sample_id.iloc[te].tolist(),
                               "folds": [{"treino": d.sample_id.iloc[cal[a]].tolist(), "validacao": d.sample_id.iloc[cal[b]].tolist(),
                                          "treino_pos": a.tolist(), "validacao_pos": b.tolist()} for a, b in folds]},
                              ensure_ascii=False), encoding="utf-8")
    return t, d, X, y, cal, te, folds, origem


def selecionar(av, grade, tipo, prefixo=""):
    """Fase 1, top-3, Fase 2. Devolve (score, pipeline, hp)."""
    G = GRADE[grade]
    fase1 = []
    for pipe in G["fase1"]:
        r = av.avaliar(pipe, "1")
        if r is not None:
            fase1.append((r[0], pipe, r[1]))
    if not fase1:
        raise ValueError("nenhuma pipeline válida na Fase 1")
    ordem = sorted(range(len(fase1)), key=lambda i: (fase1[i][0] if tipo == "regressão" else -fase1[i][0], i))
    top3 = [fase1[i][1] for i in ordem[:3]]
    candidatos = list(fase1)
    for pipe in top3:
        for r_ in G["repr"]:
            for s_ in G["escala"]:
                p2 = (*pipe, r_, s_)
                if r_ == "None" and s_ == "None":
                    p_eq = pipe
                    r = av.avaliar(p_eq, "2")
                else:
                    r = av.avaliar(p2, "2")
                if r is not None:
                    candidatos.append((r[0], p2, r[1]))
    best = candidatos[0]
    for c in candidatos[1:]:
        if melhor(c[0], best[0], tipo):
            best = c
    return best


def ja_feitos(saida):
    f = saida / "resultados.csv"
    if not f.exists():
        return set()
    r = pd.read_csv(f, dtype=str)
    return set(zip(r.config, r.modelo, r.versao.fillna("")))


def anexar(arq, linhas):
    if not linhas:
        return
    df = pd.DataFrame(linhas)
    if arq.exists():
        cols = pd.read_csv(arq, nrows=0).columns.tolist()
        for c in df.columns:
            if c not in cols:
                cols.append(c)
        if cols != pd.read_csv(arq, nrows=0).columns.tolist():      # coluna nova: regrava o cabeçalho
            antigo = pd.read_csv(arq, dtype=str)
            pd.concat([antigo, df.astype(str)], ignore_index=True)[cols].to_csv(arq, index=False)
            return
        df.reindex(columns=cols).to_csv(arq, mode="a", header=False, index=False)
    else:
        df.to_csv(arq, index=False)


def pls_ref(saida, cfg):
    f = saida / "resultados.csv"
    if not f.exists():
        return None
    r = pd.read_csv(f)
    r = r[(r.config == cfg) & (r.modelo.isin(["PLS"])) & (r.status == "ok")]
    return None if r.empty else r.iloc[0]


def rodar_par(cfg, modelo, versao, saida, n_trials_cnn):
    t0 = time.time()
    t, d, X, y, cal, te, folds, origem = preparar_split(cfg, saida)
    tipo = t["tipo"]
    nome_modelo = ("PLS-DA" if tipo == "classificação" else "PLS") if modelo == "PLS" else modelo
    ctx = {"config": cfg, "modelo": nome_modelo, "versao": versao}
    linha = {**ctx, "tarefa": t["tarefa"], "base": t["base"], "tipo": tipo, "n_calibracao": len(cal), "n_teste": len(te),
             "origem_split": origem}
    registros, pred_linhas = [], []
    try:
        cache = Cache(X)
        if modelo == "TabPFN-Raw":       # [R §3.1] espectro bruto, sem CV, n_estimators = 16
            pipe, hp, sc = ("None", "None"), {}, np.nan
        else:
            av = Avaliador(modelo, versao, tipo, cache, cal, folds, y, n_trials_cnn, registros, ctx)
            sc, pipe, hp = selecionar(av, GRADE_DO_MODELO[modelo], tipo)
        pred, proba, info = ajustar_e_prever(modelo, versao, tipo, pipe, hp, cache, cal, te, y)
        yte = y[te]
        out, k_pca = outliers_t2(X, cal, te)
        lo, hi = (np.min(y[cal]), np.max(y[cal])) if tipo == "regressão" else (None, None)
        extr = ((yte < lo) | (yte > hi)) if tipo == "regressão" else np.zeros(len(te), bool)
        linha.update({"pipeline": nome_pipeline(pipe), "hiperparametros": json.dumps(hp), **info,
                      "n_outliers": int(out.sum()), "pca_k_outliers": k_pca, "n_extrapolacao": int(extr.sum())})
        if tipo == "regressão":
            linha.update({"rmsecv": sc, "rmsep": rmse(yte, pred),
                          "rmsep_outliers": rmse(yte[out], pred[out]) if out.any() else np.nan,
                          "rmsep_extrapolacao": rmse(yte[extr], pred[extr]) if extr.any() else np.nan})
            ref = linha if nome_modelo == "PLS" else pls_ref(saida, cfg)
            for suf in ("", "_outliers", "_extrapolacao"):
                rp = ref.get(f"rmsep{suf}") if ref is not None else np.nan
                rm = linha[f"rmsep{suf}"]
                linha[f"irmsep{suf}"] = 100 * (rp - rm) / rp if (rp is not None and np.isfinite(rp) and rp > 0 and np.isfinite(rm)) else np.nan
        else:
            linha.update({"acc_cv": sc, "accp": float(balanced_accuracy_score(yte, pred)),
                          "accp_outliers": float(balanced_accuracy_score(yte[out], pred[out])) if out.any() else np.nan})
        linha.update({"status": "ok", "motivo": ""})
        for i, idx in enumerate(te):
            pl = {**ctx, "sample_id": d.sample_id.iloc[idx], "group_id": d.group_id.iloc[idx], "real": yte[i], "previsto": pred[i],
                  "outlier_t2": bool(out[i]), "extrapolacao": bool(extr[i])}
            if proba is not None:
                pl["probabilidades"] = json.dumps({str(c): float(v) for c, v in zip(proba[0], proba[1][i])})
            pred_linhas.append(pl)
    except Exception as e:
        linha.update({"status": "sem_resultado", "motivo": f"{type(e).__name__}: {str(e)[:300]}"})
        traceback.print_exc()
    linha["tempo_s"] = round(time.time() - t0, 1)
    linha["fim"] = datetime.now().isoformat(timespec="seconds")
    # Grava junto: CV, predições e resultado do par (o resultado por último, para a retomada não pular par incompleto)
    anexar(saida / "cv_todas_configuracoes.csv", registros)
    anexar(saida / "predicoes.csv", pred_linhas)
    anexar(saida / "resultados.csv", [linha])
    print(f"[{datetime.now():%H:%M:%S}] {cfg} | {nome_modelo} {versao} | {linha['status']} | "
          f"{linha.get('rmsep', linha.get('accp', ''))} | {linha['tempo_s']}s {linha.get('motivo', '')}", flush=True)
    return linha


def registrar_ambiente(saida, modelo, evento):
    import torch
    f = saida / "ambiente.json"
    amb = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if "versoes" not in amb:
        import catboost, optuna, sklearn, tabpfn, nirs4all
        amb["versoes"] = {"python": sys.version, "numpy": np.__version__, "pandas": pd.__version__, "sklearn": sklearn.__version__,
                          "torch": torch.__version__, "tabpfn": tabpfn.__version__, "nirs4all": nirs4all.__version__,
                          "catboost": catboost.__version__, "optuna": optuna.__version__}
        amb["hardware"] = {"plataforma": platform.platform(), "cpu_threads": os.cpu_count(),
                           "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None}
        amb["semente"] = SEMENTE
        amb["versao_pacote"] = VERSAO_PACOTE
        amb["checkpoints_tabpfn"] = {"2.5": "v2.5_real (regressor e classificador)", "3.5": "tabpfn-v3.5-20260909.safetensors (padrão)"}
        amb["determinismo"] = {"use_deterministic_algorithms": torch.are_deterministic_algorithms_enabled(),
                               "cudnn_deterministic": torch.backends.cudnn.deterministic,
                               "cudnn_benchmark": torch.backends.cudnn.benchmark,
                               "tf32_cudnn": torch.backends.cudnn.allow_tf32, "tf32_matmul": torch.backends.cuda.matmul.allow_tf32,
                               "CUBLAS_WORKSPACE_CONFIG": os.environ.get("CUBLAS_WORKSPACE_CONFIG")}
        amb["tabpfn_inference_precision"] = "float32"
        amb["execucoes"] = []
    amb["execucoes"].append({"modelo": modelo, "evento": evento, "quando": datetime.now().isoformat(timespec="seconds"),
                             "threads": THREADS, "gpu_ram_part_catboost": GPU_RAM_PART})
    f.write_text(json.dumps(amb, ensure_ascii=False, indent=2), encoding="utf-8")


def rodar_modelo(modelo, saida, configs=None, n_trials_cnn=30, versoes=None):
    configurar_torch()
    saida.mkdir(parents=True, exist_ok=True)
    feitos = ja_feitos(saida)
    lista = [(c, tp) for c, tp in listar_configs() if configs is None or c in configs]
    versoes_m = (versoes or VERSOES_TABPFN) if modelo.startswith("TabPFN") else [""]
    registrar_ambiente(saida, modelo, "início")
    for versao in versoes_m:
        for cfg, tipo in lista:
            if modelo == "Ridge" and tipo == "classificação":
                continue
            nome = ("PLS-DA" if tipo == "classificação" else "PLS") if modelo == "PLS" else modelo
            if (cfg, nome, versao) in feitos:
                continue
            rodar_par(cfg, modelo, versao, saida, n_trials_cnn)
    registrar_ambiente(saida, modelo, "fim")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--modelo", required=True, choices=MODELOS_ORDEM)
    ap.add_argument("--configs", default=None)
    ap.add_argument("--saida", default=str(SAIDA_PADRAO))
    ap.add_argument("--trials-cnn", type=int, default=30)
    ap.add_argument("--versoes", default=None)
    a = ap.parse_args()
    rodar_modelo(a.modelo, Path(a.saida), a.configs.split(",") if a.configs else None, a.trials_cnn,
                 a.versoes.split(",") if a.versoes else None)
