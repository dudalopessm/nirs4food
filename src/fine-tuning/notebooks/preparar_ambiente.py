"""Confere o ambiente antes da execução longa: GPU visível, checkpoints do TabPFN baixados e um ajuste curto de cada modelo.

Falhar aqui custa segundos; falhar no meio da cadeia custaria horas. Usa as mesmas funções de baseline_reiter.py,
então confere a configuração real: modo determinístico, TabPFN em float32, espectro acima do limite do pré-treino
sem subamostrar e CatBoost com gpu_ram_part.
"""
import os
import sys

os.environ.setdefault("TABPFN_NO_BROWSER", "1")

import numpy as np

import baseline_reiter as br

br.configurar_torch()
import torch

if not torch.cuda.is_available():
    sys.exit("ERRO: o PyTorch não enxerga a GPU. Atualize o driver da NVIDIA e rode o instalar_e_rodar.bat de novo.")
print(f"GPU: {torch.cuda.get_device_name(0)} | {torch.cuda.get_device_properties(0).total_memory / 2**30:.1f} GB | torch {torch.__version__}")
# Um cálculo de verdade: uma placa nova demais para o PyTorch instalado só falha aqui, não no is_available()
(torch.ones(256, 256, device="cuda") @ torch.ones(256, 256, device="cuda")).sum().item()
print(f"Determinístico: {torch.are_deterministic_algorithms_enabled()} | TF32: {torch.backends.cudnn.allow_tf32} | threads: {br.THREADS}")

rng = np.random.default_rng(0)
X, y = rng.normal(size=(40, 10)), rng.normal(size=40)
yc = (y > 0).astype(int)
# Os mesmos checkpoints que baseline_reiter.py usa; o primeiro uso baixa cada um para o cache do TabPFN
for versao in br.VERSOES_TABPFN:
    for tipo, alvo in (("regressão", y), ("classificação", yc)):
        est = br.tabpfn_estimador(versao, tipo, 1, X.shape[1])
        est.fit(X, alvo)
        est.predict(X[:5])
        print(f"TabPFN {versao} {tipo}: ok")
# Espectro acima do limite do 2.5 (a maçã FT-NIR tem 8296 canais): tem de rodar inteiro, sem subamostrar
Xl = rng.normal(size=(40, br.LIMITE_FEATURES["2.5"] + 100))
br.tabpfn_estimador("2.5", "regressão", 1, Xl.shape[1]).fit(Xl, y).predict(Xl[:5])
print(f"TabPFN 2.5 com {Xl.shape[1]} canais: ok")

br.catboost_estimador("regressão", 5).fit(X, y)
print(f"CatBoost na GPU (gpu_ram_part={br.GPU_RAM_PART}): ok")
print("AMBIENTE_OK")
