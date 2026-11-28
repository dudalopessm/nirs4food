"""Checagem do vizinho mais próximo nos blocos de 20 espectros das sêmolas.

Janela 950–1650 nm com SNV em cada espectro. Para cada marca, calcula com que frequência o vizinho espectral mais próximo
(distância euclidiana, excluindo o próprio espectro) cai no mesmo bloco, e
compara com o esperado ao acaso (19 dos 419 outros espectros são do mesmo bloco).
Também compara a distância mediana dentro do bloco com a distância entre blocos.
Só lê o raw; não altera nada.
"""
import re
from pathlib import Path
import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[4] / "src/fine-tuning/data/raw/NIRS4FoodPFN_Cereal_Pilot/datasets"

for marca in ["renata", "sm", "venturelli"]:
    base = RAW / f"dados_nir_farinha_{marca}"
    X = pd.read_csv(base / "sources/X_950_1650nm.csv", encoding="utf-8-sig")
    meta = pd.read_csv(base / "samples.csv", encoding="utf-8-sig")
    X = X.merge(meta[["sample_id", "original_id"]], on="sample_id")
    bloco = X["original_id"].str.upper().map(lambda s: re.sub(r"_\d+$", "", s)).to_numpy()
    M = X.drop(columns=["observation_id", "sample_id", "original_id"]).to_numpy(float)
    M = (M - M.mean(1, keepdims=True)) / M.std(1, keepdims=True)  # SNV
    D = np.sqrt(((M[:, None, :] - M[None, :, :]) ** 2).sum(-1))
    np.fill_diagonal(D, np.inf)
    nn = D.argmin(1)
    acerto = (bloco[nn] == bloco).mean()
    mesmo = bloco[:, None] == bloco[None, :]
    np.fill_diagonal(mesmo, False)
    fin = np.isfinite(D)
    dentro, entre = np.median(D[mesmo]), np.median(D[~mesmo & fin])
    acaso = 19 / (len(M) - 1)
    print(f"{marca}: n={len(M)} blocos={len(set(bloco))} vizinho no mesmo bloco={acerto:.1%} "
          f"(acaso {acaso:.1%}); distância mediana dentro={dentro:.4f} entre={entre:.4f}")
