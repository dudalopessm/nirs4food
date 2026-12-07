"""Gera o zip do baseline para rodar em outro PC: código do repositório + data/benchmark_v2.

Uso:  python gerar_pacote.py   (grava pacote_baseline_reiter_<versão>.zip na raiz do repositório)
Caminhos no zip com "/" (o zip anterior usava "\\" e o unzip reclamava).
"""
import re
import zipfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
FT = AQUI.parent
REPO = FT.parent.parent
VERSAO = re.search(r'^VERSAO_PACOTE = "([^"]+)"', (AQUI / "baseline_reiter.py").read_text(encoding="utf-8"), re.M).group(1)

arquivos = {FT / "pacote/instalar_e_rodar.bat": "instalar_e_rodar.bat",
            FT / "pacote/LEIA-ME.md": "LEIA-ME.md",
            FT / "requirements.txt": "src/fine-tuning/requirements.txt"}
# Tokens: preencher src/fine-tuning/pacote/*_token.txt antes de gerar (ignorados pelo git). Com o texto de exemplo,
# o .bat pede o token na tela.
for tok in ("tabpfn_token.txt", "hf_token.txt"):
    arquivos[FT / "pacote" / tok] = tok
    if (FT / "pacote" / tok).read_text(encoding="utf-8").startswith("COLE_AQUI"):
        print(f"AVISO: {tok} ainda está com o texto de exemplo; o .bat vai pedir esse token na tela.")
for n in ("baseline_reiter.py", "preparar_ambiente.py", "resumo_baseline.py", "rodar_tudo.py", "analise_estatistica.py",
          "05_baseline_reiter.ipynb"):
    arquivos[AQUI / n] = f"src/fine-tuning/notebooks/{n}"
for p in sorted((FT / "data/benchmark_v2").rglob("*")):
    if p.is_file():
        arquivos[p] = "src/fine-tuning/" + p.relative_to(FT).as_posix()

destino = REPO / f"pacote_baseline_reiter_{VERSAO}.zip"
with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
    for origem, nome in arquivos.items():
        z.write(origem, nome)
print(f"{destino.name}: {len(arquivos)} arquivos, {destino.stat().st_size / 2**20:.1f} MB")
