"""Roda pixar2.py no Blender 4.2 (Cycles, GPU L4, Modal) e devolve os PNGs em ../saida/pixar2-<sufixo>/.
Uso: modal run renders/onca-na-choca/short-v1/blender/modal_pixar2.py --amostras 96 --escala 1.0 \
  --tiros todos --sufixo v1
Custo: L4 a US$ 0,80/h, só o tempo de render (relatado no fim). Escrito em 2026-12-03."""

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
    .add_local_file(AQUI / "pixar2.py", "/work/pixar2.py")
)
app = modal.App("onca-pixar2", image=imagem)


@app.function(gpu="L4", timeout=3000)
def renderizar(amostras: int, escala: float, tiros: str) -> dict:
    t0 = time.time()
    p = subprocess.run(
        [
            f"/opt/{BLENDER}/blender",
            "-b",
            "-P",
            "/work/pixar2.py",
            "--",
            "/tmp/out",
            str(amostras),
            str(escala),
            tiros,
        ],
        capture_output=True,
        text=True,
    )
    pngs = sorted(Path("/tmp/out").glob("*.png"))
    return {
        "ok": p.returncode == 0 and "Traceback" not in p.stdout + p.stderr,
        "s": round(time.time() - t0, 1),
        "log": (p.stdout + p.stderr)[-7000:],
        "pngs": {x.name: x.read_bytes() for x in pngs},
    }


@app.local_entrypoint()
def main(amostras: int = 96, escala: float = 1.0, tiros: str = "todos", sufixo: str = "v1"):
    saida = AQUI.parent / "saida" / f"pixar2-{sufixo}"
    saida.mkdir(parents=True, exist_ok=False)
    r = renderizar.remote(amostras, escala, tiros)
    for nome, dados in r.pop("pngs").items():
        (saida / nome).write_bytes(dados)
    (saida / "log.txt").write_text(r["log"])
    print(
        json.dumps(
            {
                "ok": r["ok"],
                "s": r["s"],
                "custo_usd": round(r["s"] / 3600 * 0.8, 3),
                "quadros": len(list(saida.glob("*.png"))),
            }
        )
    )
    if not r["ok"]:
        print(r["log"][-3500:])
