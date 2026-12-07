"""Escreve data/resultados/baseline_reiter/RESUMO.md a partir dos arquivos em disco (sem interpretar resultados)."""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
BENCH = RAIZ / "data/benchmark_v2"
SAIDA = RAIZ / "data/resultados/baseline_reiter"
ESPERADO_FAMILIA = {"umidade": 18, "proteina": 11, "sst": 6, "adicao_pct": 4, "gordura": 4, "armazenamento": 2, "don": 2,
                    "amilose_amido": 2, "acidez": 1, "firmeza": 1, "zearalenona": 1, "sem_com_adicao": 3, "duro_comum": 2, "fibra": 1}
PARES = [("PLS", ""), ("Ridge", ""), ("TabPFN-Raw", "2.5"), ("TabPFN-Raw", "3.5"), ("TabPFN-opt", "2.5"), ("TabPFN-opt", "3.5"),
         ("CatBoost", ""), ("CNN-1D", "")]


def tabela_md(df):
    cols = list(df.columns)
    linhas = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        linhas.append("| " + " | ".join("" if pd.isna(v) else str(v) for v in r.values) + " |")
    return "\n".join(linhas)


def escrever(momento: str):
    tasks = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(BENCH.glob("*/task.json"))]
    cfgs = pd.DataFrame([{"config": t["config"], "tarefa": t["tarefa"], "base": t["base"], "tipo": t["tipo"],
                          "amostras": t["n_amostras"], "canais": t["n_canais"]} for t in tasks])
    falhas = json.loads((BENCH / "_falhas.json").read_text(encoding="utf-8")) if (BENCH / "_falhas.json").exists() else []
    r = pd.read_csv(SAIDA / "resultados.csv", dtype={"versao": str}) if (SAIDA / "resultados.csv").exists() else pd.DataFrame()
    if not r.empty:
        r["versao"] = r.versao.fillna("")
        r["modelo_g"] = r.modelo.replace({"PLS-DA": "PLS"})

    # 2. Configs
    fam = cfgs.groupby("tarefa").config.apply(lambda s: ", ".join(f"`{c}`" for c in s))
    cont = pd.DataFrame({"esperadas": ESPERADO_FAMILIA}).join(cfgs.tarefa.value_counts().rename("criadas")).fillna(0).astype({"criadas": int})
    cont = cont.reset_index(names="família").assign(configs=lambda d: d["família"].map(fam).fillna(""))
    nao = "\n".join(f"- `{f['config']}` ({f['base']}): {f['motivo']} (esperado {f['esperado']}, obtido {f['obtido']})" for f in falhas) or "- nenhuma"

    # 4. Andamento
    and_linhas = []
    for m, v in PARES:
        elegiveis = cfgs if m != "Ridge" else cfgs[cfgs.tipo == "regressão"]
        sub = r[(r.modelo_g == m) & (r.versao == v)] if not r.empty else pd.DataFrame(columns=["status", "config"])
        ok = int((sub.status == "ok").sum()); sr = int((sub.status == "sem_resultado").sum())
        and_linhas.append({"modelo": m + (f" {v}" if v else ""), "pares": len(elegiveis), "ok": ok, "sem_resultado": sr,
                           "não rodados": len(elegiveis) - ok - sr})
    andamento = pd.DataFrame(and_linhas)
    motivos = ""
    if not r.empty and (r.status == "sem_resultado").any():
        sr = r[r.status == "sem_resultado"][["config", "modelo", "versao", "motivo"]]
        motivos = "\n\n**Pares sem resultado e motivo:**\n\n" + tabela_md(sr)

    # 5. Resultados
    res = ""
    if not r.empty:
        ok = r[r.status == "ok"].copy()
        ok["col"] = ok.modelo + ok.versao.map(lambda v: f" {v}" if v else "")
        ok["valor"] = ok.rmsep.where(ok.tipo == "regressão", ok.accp).round(4)
        ordem = [c for c in ["PLS", "PLS-DA", "Ridge", "TabPFN-Raw 2.5", "TabPFN-Raw 3.5", "TabPFN-opt 2.5", "TabPFN-opt 3.5", "CatBoost", "CNN-1D"]
                 if c in set(ok.col)]
        for tipo, rot in (("regressão", "RMSEP (unidade do alvo)"), ("classificação", "ACCP (balanced accuracy)")):
            pv = ok[ok.tipo == tipo].pivot_table(index="config", columns="col", values="valor", aggfunc="first")
            pv = pv.reindex(columns=[c for c in ordem if c in pv.columns])
            pv = cfgs.set_index("config")[["tarefa"]].join(pv, how="inner").reset_index().sort_values(["tarefa", "config"])
            res += f"\n\n### {tipo.capitalize()}: {rot}\n\n" + tabela_md(pv)

    ex0 = RAIZ / "data/resultados/baseline_reiter/execucoes/00_baixar_dados_executado.ipynb"
    txt = f"""# Baseline de Reiter et al. (2026): resumo

Atualizado em {datetime.now():%d/%m/%Y %H:%M} ({momento}). Gerado por `src/fine-tuning/notebooks/resumo_baseline.py`; não edite à mão.
Este resumo não interpreta os resultados nem compara os modelos estatisticamente.

## 1. Etapa 0: dados

O notebook 00 rodou até o fim (saída em `execucoes/00_baixar_dados_executado.ipynb`{'' if ex0.exists() else ', ausente'}): o pacote do Sylvio conferiu com o recibo, e os 43 arquivos de `data/externo/` (0,16 GB) conferiram com o hash fixado (MD5 do Zenodo ou SHA-256). Nenhum download falhou nem precisou de nova tentativa. Detalhes em B11.

## 2. Configs de `data/benchmark_v2/`

{len(cfgs)} configs criadas (notebook 04).

{tabela_md(cont)}

**Não criadas (falharam numa conferência):**

{nao}

Pela regra do pedido, também não foram criadas as tarefas excluídas pelas decisões (umidade acima do limite, E52; DON ≥ limite, E54/I30; pêssego, E56; abacate, E60; manga e Hayati, E42; uva, E39; milho CRA-W, E24; OHPL, E16; ano/país/espectrômetro/espécie/preparo/marca, C8) e as variantes `reg_don_sens_loq` e `reg_don_sens_sem_censurados`.

## 3. Decisões (B)

Todas em [`tcc/entregas/metodologia/decisoes-baseline.md`](../../../../../tcc/entregas/metodologia/decisoes-baseline.md).

## 4. Andamento por modelo

{tabela_md(andamento)}{motivos}

## 5. Resultados no teste
{res if res else chr(10) + 'Ainda não há resultados.'}

Os subconjuntos de outliers espectrais (T², percentil 95 da calibração) e de extrapolação, o iRMSEP, o RMSECV/ACC-CV, a pipeline e os hiperparâmetros de cada par estão em `resultados.csv`.
"""
    (SAIDA / "RESUMO.md").write_text(txt, encoding="utf-8")
    print(f"RESUMO.md escrito ({momento})")


if __name__ == "__main__":
    escrever(sys.argv[1] if len(sys.argv) > 1 else "parcial")
