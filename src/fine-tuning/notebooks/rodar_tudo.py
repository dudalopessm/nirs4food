"""Roda a etapa 2 inteira (baseline de Reiter et al., 2026), com a opção de vários processos por modelo na mesma GPU.

Uso:  python rodar_tudo.py [--paralelo N] [--trials-cnn 30] [--sem-notebook]

- A ordem dos modelos é a do pedido (do mais barato ao mais caro), e um modelo só começa quando o anterior termina
  em todas as configs, também no modo paralelo.
- No modo paralelo, as configs de cada modelo são divididas em N grupos de custo parecido (amostras × canais).
  Cada processo grava numa pasta própria; ao fim do modelo as pastas são juntadas na saída principal. Assim dois
  processos nunca escrevem no mesmo CSV.
- Cada processo recebe uma cópia do resultados.csv principal: ele pula o que já foi feito e encontra a linha do PLS
  da mesma config, que o iRMSEP usa como referência.
- Retomada: rodar de novo continua de onde parou. Pastas de processos interrompidos são juntadas antes de recomeçar,
  então pares concluídos nelas não se perdem; o par que estava em andamento é refeito.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import threading
from datetime import datetime
from pathlib import Path

import pandas as pd


def anexar(arq, df):
    """Mesma regra do anexar de baseline_reiter.py: coluna nova regrava o cabeçalho, senão só acrescenta."""
    if df is None or df.empty:
        return
    if arq.exists():
        antigas = pd.read_csv(arq, nrows=0).columns.tolist()
        cols = antigas + [c for c in df.columns if c not in antigas]
        if cols != antigas:
            pd.concat([pd.read_csv(arq, dtype=str, low_memory=False), df], ignore_index=True)[cols].to_csv(arq, index=False)
            return
        df.reindex(columns=cols).to_csv(arq, mode="a", header=False, index=False)
    else:
        df.to_csv(arq, index=False)

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
BENCH = RAIZ / "data/benchmark_v2"
SAIDA = RAIZ / "data/resultados/baseline_reiter"
PARALELO = SAIDA / "_paralelo"
LOG = SAIDA / "execucao.log"
MODELOS = ["PLS", "Ridge", "TabPFN-Raw", "TabPFN-opt", "CatBoost", "CNN-1D"]
CHAVE = ["config", "modelo", "versao"]
_trava_log = threading.Lock()
FILTRO = None   # --configs, para testes curtos


def log(msg):
    linha = msg.rstrip()
    print(linha, flush=True)
    with _trava_log, open(LOG, "a", encoding="utf-8") as f:
        f.write(linha + "\n")


def ler(arq):
    return pd.read_csv(arq, dtype={"versao": str, "sample_id": str, "group_id": str}, keep_default_na=True,
                       low_memory=False).assign(versao=lambda d: d.versao.fillna("")) if arq.exists() else None


def juntar_pastas():
    """Leva os pares concluídos de cada pasta de processo para a saída principal e apaga as pastas."""
    if not PARALELO.exists():
        return
    principal = ler(SAIDA / "resultados.csv")
    feitos = set(map(tuple, principal[CHAVE].values)) if principal is not None else set()
    for w in sorted(PARALELO.iterdir()):
        r = ler(w / "resultados.csv")
        if r is not None:
            # Só os pares que este processo concluiu: a cópia inicial do principal já está em `feitos`
            novos = r[~r[CHAVE].apply(tuple, axis=1).isin(feitos)].drop_duplicates(CHAVE, keep="last")
            chaves = set(map(tuple, novos[CHAVE].values))
            # CV e predições só dos pares com linha de resultado; um par interrompido no meio deixa linhas órfãs
            for nome in ("cv_todas_configuracoes.csv", "predicoes.csv"):
                d = ler(w / nome)
                if d is not None and chaves:
                    d = d[d[CHAVE].apply(tuple, axis=1).isin(chaves)]
                    anexar(SAIDA / nome, d)
            anexar(SAIDA / "resultados.csv", novos)
            feitos |= chaves
        if (w / "splits").exists():
            (SAIDA / "splits").mkdir(parents=True, exist_ok=True)
            for s in (w / "splits").glob("*.json"):
                if not (SAIDA / "splits" / s.name).exists():
                    shutil.copy2(s, SAIDA / "splits" / s.name)
        if (w / "ambiente.json").exists():
            juntar_ambiente(json.loads((w / "ambiente.json").read_text(encoding="utf-8")), w.name)
        shutil.rmtree(w)
    shutil.rmtree(PARALELO, ignore_errors=True)


def juntar_ambiente(amb_w, nome_w):
    f = SAIDA / "ambiente.json"
    amb = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {k: v for k, v in amb_w.items() if k != "execucoes"}
    amb.setdefault("execucoes", [])
    amb["execucoes"] += [{**e, "processo": nome_w} for e in amb_w.get("execucoes", [])]
    f.write_text(json.dumps(amb, ensure_ascii=False, indent=2), encoding="utf-8")


def refazer_falhas():
    """Tira os pares sem_resultado da saída para que sejam rodados de novo (ex.: depois de um erro de memória da GPU)."""
    juntar_pastas()
    r = ler(SAIDA / "resultados.csv")
    if r is None or not (r.status == "sem_resultado").any():
        return
    falhas = set(map(tuple, r.loc[r.status == "sem_resultado", CHAVE].values))
    for nome in ("resultados.csv", "cv_todas_configuracoes.csv", "predicoes.csv"):
        d = ler(SAIDA / nome)
        if d is not None:
            d[~d[CHAVE].apply(tuple, axis=1).isin(falhas)].to_csv(SAIDA / nome, index=False)
    log(f"Refazendo {len(falhas)} pares sem resultado")


def dividir(n):
    """Divide as configs em n grupos de custo parecido: a maior vai sempre para o grupo mais leve."""
    custos = []
    for p in BENCH.iterdir():
        if (p / "task.json").exists():
            t = json.loads((p / "task.json").read_text(encoding="utf-8"))
            if FILTRO is None or t["config"] in FILTRO:
                custos.append((t["n_amostras"] * t["n_canais"], t["config"]))
    grupos = [[0, []] for _ in range(n)]
    for c, cfg in sorted(custos, reverse=True):
        g = min(grupos, key=lambda x: x[0])
        g[0] += c
        g[1].append(cfg)
    return [g[1] for g in grupos if g[1]]


def repassar(proc, nome):
    # Só as linhas de par e erros vão para a tela e para o log; os avisos das bibliotecas ficam de fora
    for linha in proc.stdout:
        if linha.startswith("[") or "Error" in linha or "Traceback" in linha:
            log(f"{nome}  {linha}" if nome else linha)


def ambiente_processo(n):
    """Divide a máquina entre n processos [decisoes-baseline.md D5, D6].

    Sem isso, cada processo usa todos os núcleos (numpy/scipy, PyTorch e CatBoost) e o CatBoost reserva 95% da
    memória da GPU: com 4 processos há 4x mais threads que núcleos, e no Windows a memória de vídeo que falta vira
    RAM do sistema pelo PCIe, sem erro, só lentidão. As variáveis do BLAS precisam existir antes do import do
    numpy, por isso vão no ambiente do subprocesso.
    """
    threads = max(1, (os.cpu_count() or 1) // n)
    env = dict(os.environ)
    for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BASELINE_THREADS"):
        env[v] = str(threads)
    env["BASELINE_GPU_RAM_PART"] = f"{0.8 / n:.3f}"
    return env, threads


def rodar_modelo(modelo, n, trials_cnn):
    juntar_pastas()
    env, threads = ambiente_processo(n)
    log(f"=== {modelo} ({n} processo{'s' if n > 1 else ''}, {threads} threads cada, "
        f"{float(env['BASELINE_GPU_RAM_PART']):.0%} da GPU para o CatBoost) {datetime.now():%d/%m %H:%M} ===")
    base = [sys.executable, "-u", str(AQUI / "baseline_reiter.py"), "--modelo", modelo, f"--trials-cnn={trials_cnn}"]
    if n == 1:
        filtro = ["--configs", ",".join(FILTRO)] if FILTRO else []
        p = subprocess.Popen(base + filtro + ["--saida", str(SAIDA)], cwd=AQUI, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             encoding="utf-8", errors="replace", env=env)
        repassar(p, "")
        p.wait()
        return
    procs = []
    for i, grupo in enumerate(dividir(n)):
        w = PARALELO / f"w{i}"
        w.mkdir(parents=True, exist_ok=True)
        if (SAIDA / "resultados.csv").exists():
            shutil.copy2(SAIDA / "resultados.csv", w / "resultados.csv")
        if (SAIDA / "splits").exists():
            shutil.copytree(SAIDA / "splits", w / "splits", dirs_exist_ok=True)
        p = subprocess.Popen(base + ["--configs", ",".join(grupo), "--saida", str(w)], cwd=AQUI, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", env=env)
        t = threading.Thread(target=repassar, args=(p, f"w{i}"), daemon=True)
        t.start()
        procs.append((p, t))
    for p, t in procs:
        p.wait()
        t.join()
    juntar_pastas()


def conferir_versao():
    """Não continua uma saída gravada por outra versão do código: a retomada pularia os pares já feitos e
    misturaria resultados de versões diferentes numa mesma análise."""
    # Lido do texto, sem importar baseline_reiter.py (que carrega nirs4all e PyTorch)
    VERSAO_PACOTE = re.search(r'^VERSAO_PACOTE = "([^"]+)"', (AQUI / "baseline_reiter.py").read_text(encoding="utf-8"), re.M).group(1)
    f = SAIDA / "ambiente.json"
    tem_resultados = (SAIDA / "resultados.csv").exists() or PARALELO.exists()
    if not tem_resultados:
        return
    antiga = json.loads(f.read_text(encoding="utf-8")).get("versao_pacote") if f.exists() else None
    if antiga != VERSAO_PACOTE:
        sys.exit(f"ERRO: {SAIDA} tem resultados de outra versão do pacote ({antiga or 'anterior a 2026-12-07'}; "
                 f"esta é {VERSAO_PACOTE}). Mova ou apague essa pasta e rode de novo.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paralelo", type=int, default=1, help="processos por modelo na mesma GPU")
    ap.add_argument("--trials-cnn", type=int, default=30)
    ap.add_argument("--modelos", default=",".join(MODELOS), help="só para testes")
    ap.add_argument("--configs", default=None, help="só para testes")
    ap.add_argument("--saida", default=None, help="só para testes; o resumo e o notebook 05 sempre usam a saída padrão")
    ap.add_argument("--refazer-falhas", action="store_true", help="roda de novo os pares sem_resultado")
    ap.add_argument("--sem-notebook", action="store_true", help="não executa o notebook 05 no fim")
    a = ap.parse_args()
    global SAIDA, PARALELO, LOG, FILTRO
    if a.saida:
        SAIDA = Path(a.saida).resolve(); PARALELO = SAIDA / "_paralelo"; LOG = SAIDA / "execucao.log"
    FILTRO = a.configs.split(",") if a.configs else None
    conferir_versao()
    SAIDA.mkdir(parents=True, exist_ok=True)
    log(f"INICIO {datetime.now():%d/%m/%Y %H:%M} paralelo={a.paralelo}")
    if a.refazer_falhas:
        refazer_falhas()
    for m in [m for m in MODELOS if m in a.modelos.split(",")]:
        # PLS e Ridge usam só a CPU e terminam rápido; paralelizá-los só disputaria núcleos
        rodar_modelo(m, 1 if m in ("PLS", "Ridge") else a.paralelo, a.trials_cnn)
        if m == "CatBoost" and not a.saida:
            subprocess.run([sys.executable, str(AQUI / "resumo_baseline.py"), "parcial, depois do CatBoost"], cwd=AQUI)
    if a.saida:
        log("CADEIA_FIM (teste)")
        return
    subprocess.run([sys.executable, str(AQUI / "resumo_baseline.py"), "final"], cwd=AQUI)
    r = subprocess.run([sys.executable, str(AQUI / "analise_estatistica.py")], cwd=AQUI)
    log("ANALISE_FIM" if r.returncode == 0 else "ANALISE_FALHOU")
    log("CADEIA_FIM")
    if not a.sem_notebook:
        r = subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace",
                            "05_baseline_reiter.ipynb", "--ExecutePreprocessor.timeout=-1"], cwd=AQUI)
        log("NB05_FIM" if r.returncode == 0 else "NB05_FALHOU")


if __name__ == "__main__":
    main()
