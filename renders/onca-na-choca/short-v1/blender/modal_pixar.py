"""Roda pixar.py no Blender 4.2 (Cycles, GPU L4) no Modal e devolve os PNGs em ../saida/.
Uso (raiz do auto-play): modal run renders/onca-na-choca/short-v1/blender/modal_pixar.py --amostras 128
Custo: L4 a US$ 0,80/h, só o tempo de render (alguns minutos para 2 quadros). Escrito em 2026-12-03.
"""

import json
import subprocess
import time
from pathlib import Path

import modal

AQUI = Path(__file__).resolve().parent
BLENDER = "blender-4.2.3-linux-x64"
imagem = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install(
        "wget",
        "xz-utils",
        "libxi6",
        "libxxf86vm1",
        "libxfixes3",
        "libxrender1",
        "libgl1",
        "libxkbcommon0",
        "libsm6",
        "libice6",
        "libegl1",
    )
    .run_commands(
        f"wget -q https://download.blender.org/release/Blender4.2/{BLENDER}.tar.xz -O /tmp/b.tar.xz",
        "tar xf /tmp/b.tar.xz -C /opt && rm /tmp/b.tar.xz",
    )
    .add_local_file(AQUI / "pixar.py", "/work/pixar.py")
)
app = modal.App("onca-pixar", image=imagem)


@app.function(gpu="L4", timeout=1800)
def renderizar(amostras: int) -> dict:
    t0 = time.time()
    p = subprocess.run(
        [f"/opt/{BLENDER}/blender", "-b", "-P", "/work/pixar.py", "--", "/tmp/out", str(amostras)],
        capture_output=True,
        text=True,
    )
    pngs = sorted(Path("/tmp/out").glob("*.png"))
    return {
        "ok": p.returncode == 0 and "Traceback" not in p.stderr + p.stdout,
        "s": round(time.time() - t0, 1),
        "log": (p.stdout + p.stderr)[-6000:],
        "pngs": {x.name: x.read_bytes() for x in pngs},
    }


@app.local_entrypoint()
def main(amostras: int = 128, sufixo: str = "1"):
    saida = AQUI.parent / "saida"
    r = renderizar.remote(amostras)
    for nome, dados in r.pop("pngs").items():
        (saida / f"pixar-{sufixo}-{nome}").write_bytes(dados)
    (saida / f"pixar-{sufixo}.log").write_text(r["log"])
    print(json.dumps({"ok": r["ok"], "s": r["s"], "custo_usd": round(r["s"] / 3600 * 0.8, 3)}))
    if not r["ok"]:
        print(r["log"][-3000:])
