"""Análise estatística do baseline (Reiter et al., 2026, §2.5 a §2.7) a partir de data/resultados/baseline_reiter/resultados.csv.

Uso:  python analise_estatistica.py [--saida DIR] [--alfa 0.05]

O que calcula, separado em regressão (RMSEP, menor é melhor) e classificação (ACCP, maior é melhor):
1. iRMSEP por config, recalculado aqui a partir dos RMSEP (todos, outliers T² e extrapolação), com o PLS da mesma
   config como referência [R eq. 6]. Não usa o iRMSEP gravado pelo baseline, que depende da ordem em que os
   modelos rodaram. Na classificação, o ganho relativo de ACCP sobre o PLS-DA, na mesma fórmula.
2. Agregação por base: média do escore de cada modelo nas configs da base [R §2.7].
3. Rank por base (1 = melhor; empate leva a média dos postos) e rank médio.
4. Teste de Friedman sobre as bases.
5. Nemenyi: distância crítica CD = q_alfa * sqrt(k(k+1)/(6B)), com q_alfa = q_estudentizado(1-alfa, k, inf)/sqrt(2),
   e p-valor de cada par (Demšar, 2006).
6. Duas versões, como na Tabela 4 do artigo: "com CNN" (configs em que todos os modelos têm resultado) e
   "sem CNN" (a CNN sai, e vale a interseção dos demais).
7. Vitórias, empates e derrotas por base para cada par, como na Tabela 2 (taxa de vitória = V/(V+D),
   taxa de não derrota = (V+E)/(V+E+D)).
8. Rank médio no subconjunto de outliers espectrais contra o rank em todas as amostras (Fig. 5 do artigo).
9. Diagrama de distância crítica em PNG.

Análise principal: os modelos do artigo, com o TabPFN 2.5. Secundária: a mesma, com o TabPFN 3.5 no lugar do 2.5
(não juntamos os dois: cada modelo a mais aumenta a CD e muda o rank de todos) [decisoes-baseline.md D8].
Este script só calcula; não interpreta.
"""
from __future__ import annotations

import argparse
import math
from datetime import datetime
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import friedmanchisquare, studentized_range

RAIZ = Path(__file__).resolve().parent.parent
SAIDA_RESULTADOS = RAIZ / "data/resultados/baseline_reiter"

MODELOS = {
    "regressão": ["PLS", "Ridge", "TabPFN-Raw {v}", "TabPFN-opt {v}", "CatBoost", "CNN-1D"],
    "classificação": ["PLS-DA", "TabPFN-Raw {v}", "TabPFN-opt {v}", "CatBoost", "CNN-1D"],
}
REFERENCIA = {"regressão": "PLS", "classificação": "PLS-DA"}
ESCORE = {"regressão": "rmsep", "classificação": "accp"}
ESCORE_OUTLIERS = {"regressão": "rmsep_outliers", "classificação": "accp_outliers"}
MENOR_MELHOR = {"regressão": True, "classificação": False}
ANALISES = {"principal": "2.5", "secundaria": "3.5"}


# ----------------------------------------------------------------------------------------------------------------
# Leitura
# ----------------------------------------------------------------------------------------------------------------
def ler_resultados(arq: Path) -> pd.DataFrame:
    r = pd.read_csv(arq, dtype={"versao": str}, low_memory=False)
    r["versao"] = r.versao.fillna("")
    r = r[r.status == "ok"].copy()
    r["rotulo"] = r.modelo + r.versao.map(lambda v: f" {v}" if v else "")
    return r


def matriz(r: pd.DataFrame, tipo: str, coluna: str, modelos: list[str]) -> pd.DataFrame:
    """Tabela config x modelo com o escore; inclui a base de cada config."""
    sub = r[(r.tipo == tipo) & r.rotulo.isin(modelos)]
    m = sub.pivot_table(index="config", columns="rotulo", values=coluna, aggfunc="first")
    m = m.reindex(columns=[c for c in modelos if c in m.columns])
    bases = sub.drop_duplicates("config").set_index("config").base
    return m.join(bases)


# ----------------------------------------------------------------------------------------------------------------
# Estatística
# ----------------------------------------------------------------------------------------------------------------
def por_base(m: pd.DataFrame, modelos: list[str]) -> pd.DataFrame:
    """Interseção estrita (configs com todos os modelos) e média por base [R §2.7]."""
    completo = m.dropna(subset=modelos)
    return completo.groupby("base")[modelos].mean()


def ranks(agregado: pd.DataFrame, menor_melhor: bool) -> pd.DataFrame:
    return agregado.rank(axis=1, method="average", ascending=menor_melhor)


def nemenyi(rank_medio: pd.Series, B: int, alfa: float) -> tuple[float, pd.DataFrame]:
    """CD e p-valores de Nemenyi (Demšar, 2006). Com k modelos e B bases, a diferença de ranks médios dividida por
    sqrt(k(k+1)/(6B)) e multiplicada por sqrt(2) segue a amplitude estudentizada com k grupos e gl infinito."""
    k = len(rank_medio)
    ep = math.sqrt(k * (k + 1) / (6 * B))
    cd = studentized_range.ppf(1 - alfa, k, math.inf) / math.sqrt(2) * ep
    nomes = list(rank_medio.index)
    p = pd.DataFrame(np.nan, index=nomes, columns=nomes)
    for a, b in combinations(nomes, 2):
        z = abs(rank_medio[a] - rank_medio[b]) / ep
        p.loc[a, b] = p.loc[b, a] = float(studentized_range.sf(z * math.sqrt(2), k, math.inf))
    return cd, p


def vitorias(m: pd.DataFrame, modelos: list[str], menor_melhor: bool) -> pd.DataFrame:
    """Por par, nas bases em que os dois têm resultado (média das configs em comum) [R Tabela 2]."""
    linhas = []
    for a, b in combinations(modelos, 2):
        ag = m.dropna(subset=[a, b]).groupby("base")[[a, b]].mean()
        melhor_a = ag[a] < ag[b] if menor_melhor else ag[a] > ag[b]
        empate = np.isclose(ag[a], ag[b], rtol=0, atol=1e-12)
        v, e = int((melhor_a & ~empate).sum()), int(empate.sum())
        d = len(ag) - v - e
        linhas.append({"modelo_A": a, "modelo_B": b, "vitorias": v, "empates": e, "derrotas": d,
                       "taxa_vitoria": v / (v + d) if v + d else np.nan,
                       "taxa_nao_derrota": (v + e) / len(ag) if len(ag) else np.nan, "bases": len(ag)})
    return pd.DataFrame(linhas)


def ganho_relativo(m: pd.DataFrame, modelos: list[str], ref: str, menor_melhor: bool) -> pd.DataFrame:
    """iRMSEP = 100 (ref - cmp)/ref na regressão [R eq. 6]; na classificação, 100 (cmp - ref)/ref."""
    out = pd.DataFrame(index=m.index)
    for c in modelos:
        if c == ref or c not in m.columns or ref not in m.columns:
            continue
        out[c] = 100 * ((m[ref] - m[c]) if menor_melhor else (m[c] - m[ref])) / m[ref]
    return out


# ----------------------------------------------------------------------------------------------------------------
# Diagrama de distância crítica
# ----------------------------------------------------------------------------------------------------------------
def grupos_nao_significativos(rank_medio: pd.Series, cd: float) -> list[list[str]]:
    """Grupos maximais de modelos consecutivos (em rank) cuja amplitude não passa da CD."""
    s = rank_medio.sort_values()
    nomes, valores = list(s.index), list(s.values)
    grupos = []
    for i in range(len(nomes)):
        j = i
        while j + 1 < len(nomes) and valores[j + 1] - valores[i] <= cd:
            j += 1
        if j > i and not any(i >= g0 and j <= g1 for g0, g1 in grupos):
            grupos.append((i, j))
    return [nomes[g0:g1 + 1] for g0, g1 in grupos]


def diagrama_cd(rank_medio: pd.Series, cd: float, titulo: str, arq: Path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    s = rank_medio.sort_values()
    k = len(s)
    lo, hi = 1, k
    grupos = grupos_nao_significativos(rank_medio, cd)
    metade = math.ceil(k / 2)
    # Coordenadas: eixo em y = 0; números e barra da CD acima; barras dos grupos logo abaixo; rótulos mais abaixo
    y_grupo = lambda g: -0.25 - 0.18 * g
    y_rot0 = y_grupo(len(grupos)) - 0.2
    y_rot = lambda j: y_rot0 - 0.4 * j
    y_min = y_rot(metade - 1) - 0.3
    fig, ax = plt.subplots(figsize=(9, 0.9 + 0.55 * (1.3 - y_min)))
    ax.set_xlim(hi + 2.4, lo - 2.4)          # rank 1 à direita, como nos diagramas de Demšar; folga para os nomes
    ax.set_ylim(y_min, 1.3)
    ax.axis("off")
    ax.hlines(0, lo, hi, color="k", lw=1)
    for t in range(lo, hi + 1):
        ax.vlines(t, 0, 0.1, color="k", lw=1)
        ax.text(t, 0.15, str(t), ha="center", va="bottom", fontsize=9)
    ax.hlines(0.85, hi, hi - cd, color="k", lw=1.5)
    ax.vlines([hi, hi - cd], 0.8, 0.9, color="k", lw=1.5)
    ax.text(hi - cd / 2, 0.95, f"CD = {cd:.3f}", ha="center", va="bottom", fontsize=9)
    for g, grupo in enumerate(grupos):
        ax.hlines(y_grupo(g), s[grupo[0]] - 0.04, s[grupo[-1]] + 0.04, color="k", lw=3)
    for i, (nome, r) in enumerate(s.items()):
        if i < metade:                        # melhores: rótulo à direita da figura
            y, x_fim, ha = y_rot(i), lo - 0.2, "left"
        else:
            y, x_fim, ha = y_rot(k - 1 - i), hi + 0.2, "right"
        ax.plot([r, r, x_fim], [0, y, y], color="k", lw=0.8)
        # No eixo invertido, ha="left" põe o texto à direita da tela: o texto começa onde a linha termina
        ax.text(x_fim + (-0.05 if ha == "left" else 0.05), y, f"{nome} ({r:.2f})", ha=ha, va="center", fontsize=9)
    ax.set_title(titulo, fontsize=10, pad=4)
    fig.tight_layout()
    fig.savefig(arq, dpi=200)
    plt.close(fig)


# ----------------------------------------------------------------------------------------------------------------
# Execução
# ----------------------------------------------------------------------------------------------------------------
def tabela_md(df: pd.DataFrame, casas: int = 3) -> str:
    df = df.reset_index() if df.index.name else df
    cols = list(df.columns)
    linhas = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        linhas.append("| " + " | ".join("" if pd.isna(v) else (f"{v:.{casas}f}" if isinstance(v, float) else str(v))
                                         for v in r.values) + " |")
    return "\n".join(linhas)


def analisar(r: pd.DataFrame, tipo: str, analise: str, versao: str, alfa: float, pasta: Path) -> str:
    modelos_todos = [m.format(v=versao) for m in MODELOS[tipo]]
    menor = MENOR_MELHOR[tipo]
    m = matriz(r, tipo, ESCORE[tipo], modelos_todos)
    presentes = [c for c in modelos_todos if c in m.columns and m[c].notna().any()]
    faltando = sorted(set(modelos_todos) - set(presentes))
    pref = f"{'reg' if tipo == 'regressão' else 'cls'}_{analise}"
    md = [f"### {tipo.capitalize()}, análise {analise} (TabPFN {versao})"]
    if faltando:
        md.append(f"Sem nenhum resultado: {', '.join(faltando)}. Ficam fora desta análise.")

    variantes = {"com CNN": presentes, "sem CNN": [c for c in presentes if c != "CNN-1D"]}
    rank_todos = None
    for nome_var, modelos in variantes.items():
        if len(modelos) < 3:
            md.append(f"\n**{nome_var}:** menos de 3 modelos, sem teste de Friedman.")
            continue
        ag = por_base(m, modelos)
        B = len(ag)
        if B < 2:
            md.append(f"\n**{nome_var}:** {B} base com todos os modelos; sem teste.")
            continue
        rk = ranks(ag, menor)
        rank_medio = rk.mean().sort_values()
        estat, p_friedman = friedmanchisquare(*[(ag[c] if menor else -ag[c]).values for c in modelos])
        cd, p_par = nemenyi(rank_medio, B, alfa)
        suf = nome_var.replace(" ", "_")
        ag.to_csv(pasta / f"{pref}_{suf}_escore_por_base.csv")
        rk.to_csv(pasta / f"{pref}_{suf}_rank_por_base.csv")
        p_par.to_csv(pasta / f"{pref}_{suf}_nemenyi_p.csv")
        diagrama_cd(rank_medio, cd, f"{tipo}, {analise} (TabPFN {versao}), {nome_var}: B = {B} bases, "
                    f"Friedman p = {p_friedman:.3g}", pasta / f"{pref}_{suf}_cd.png")
        if nome_var == "com CNN":
            rank_todos = rank_medio
        pares = [{"par": f"{a} vs {b}", "dif_rank": abs(rank_medio[a] - rank_medio[b]), "p_nemenyi": p_par.loc[a, b],
                  "significativo": "sim" if p_par.loc[a, b] < alfa else "não"}
                 for a, b in combinations(rank_medio.index, 2)]
        md += [f"\n**{nome_var}:** {B} bases, {len(m.dropna(subset=modelos))} configs. Friedman: χ² = {estat:.3f}, "
               f"p = {p_friedman:.3g}. CD de Nemenyi (α = {alfa}) = {cd:.3f}."
               + ("" if p_friedman < alfa else " O Friedman não rejeitou H0; o Nemenyi abaixo é só descritivo."),
               "", tabela_md(rank_medio.rename("rank_medio").to_frame().rename_axis("modelo")),
               "", tabela_md(pd.DataFrame(pares)),
               "", f"![diagrama]({pref}_{suf}_cd.png)"]

    v = vitorias(m, presentes, menor)
    v.to_csv(pasta / f"{pref}_vitorias.csv", index=False)
    md += ["\n**Vitórias, empates e derrotas por base:**", "", tabela_md(v)]

    # Rank nos outliers espectrais contra o rank em todas as amostras (Fig. 5)
    mo = matriz(r, tipo, ESCORE_OUTLIERS[tipo], presentes)
    ag_o = por_base(mo, presentes)
    if rank_todos is not None and len(ag_o) >= 2:
        rk_o = ranks(ag_o, menor).mean()
        comp = pd.DataFrame({"rank_todas": rank_todos, "rank_outliers": rk_o}).rename_axis("modelo")
        comp.to_csv(pasta / f"{pref}_rank_outliers.csv")
        md += [f"\n**Rank médio em todas as amostras e só nos outliers T²** ({len(ag_o)} bases com outliers "
               "para todos os modelos):", "", tabela_md(comp)]
    return "\n".join(md)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default=str(SAIDA_RESULTADOS), help="pasta com resultados.csv")
    ap.add_argument("--alfa", type=float, default=0.05)
    a = ap.parse_args()
    saida = Path(a.saida)
    pasta = saida / "analise_estatistica"
    pasta.mkdir(parents=True, exist_ok=True)
    r = ler_resultados(saida / "resultados.csv")

    # Ganhos relativos por config (todas, outliers, extrapolação), com o 2.5 e o 3.5 juntos
    for tipo in ("regressão", "classificação"):
        ref = REFERENCIA[tipo]
        modelos = list(dict.fromkeys(mm.format(v=v) for mm in MODELOS[tipo] for v in ANALISES.values()))
        sufixos = ("", "_outliers", "_extrapolacao") if tipo == "regressão" else ("", "_outliers")
        partes = []
        for suf in sufixos:
            m = matriz(r, tipo, ESCORE[tipo] + suf, modelos)
            g = ganho_relativo(m, [c for c in modelos if c in m.columns], ref, MENOR_MELHOR[tipo])
            partes.append(g.add_suffix(f" | {'todas' if not suf else suf[1:]}"))
        nome = "irmsep_por_config.csv" if tipo == "regressão" else "ganho_accp_por_config.csv"
        pd.concat(partes, axis=1).to_csv(pasta / nome)

    blocos = [analisar(r, tipo, analise, versao, a.alfa, pasta)
              for tipo in ("regressão", "classificação") for analise, versao in ANALISES.items()]
    txt = (f"# Análise estatística do baseline (Reiter et al., 2026, §2.7)\n\n"
           f"Gerado em {datetime.now():%d/%m/%Y %H:%M} por `src/fine-tuning/notebooks/analise_estatistica.py`; não edite à mão. "
           f"Só calcula, não interpreta. Agregação por base (média das configs), ranks com empate pela média, Friedman e "
           f"Nemenyi como em Demšar (2006). iRMSEP recalculado dos RMSEP em `irmsep_por_config.csv`.\n\n"
           + "\n\n".join(blocos) + "\n")
    (pasta / "ANALISE.md").write_text(txt, encoding="utf-8")
    print(f"ANALISE.md escrito em {pasta}")


if __name__ == "__main__":
    main()
