"""Renderiza ../cena.json no Blender 4.2 LTS (Cycles, GPU L4) no Modal e devolve PNGs ou o MP4.

Uso (raiz do auto-play): modal run renders/teste-3d/blender/modal_blender.py --quadros 1,91,201,261
                         modal run renders/teste-3d/blender/modal_blender.py            (todos os quadros)
Saída em renders/teste-3d/saida/ (blender.mp4 ou blender-<quadro>.png) e o tempo em saida/blender-tempo.json.
Custo: L4 a US$ 0,80/h (modal billing rates, 2026-11-26). Escrito na sessão de 2026-11-26.
"""

import json
import subprocess
import time
from pathlib import Path

import modal

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
BLENDER = "blender-4.2.3-linux-x64"

imagem = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install(
        "wget",
        "xz-utils",
        "ffmpeg",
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
    .add_local_file(RAIZ / "cena.json", "/work/cena.json")
    .add_local_dir(RAIZ / "assets", "/work/assets")
    .add_local_file(AQUI / "cena_blender.py", "/work/cena_blender.py")
)
app = modal.App("teste-3d-blender", image=imagem)


@app.function(gpu="L4", timeout=3600)
def renderizar(quadros: str) -> dict:
    out = Path("/tmp/out")
    t0 = time.time()
    proc = subprocess.run(
        [
            f"/opt/{BLENDER}/blender",
            "-b",
            "-P",
            "/work/cena_blender.py",
            "--",
            "/work/cena.json",
            "/work/assets",
            str(out),
            quadros,
        ],
        capture_output=True,
        text=True,
    )
    t_blender = time.time() - t0
    log = (proc.stdout + proc.stderr)[-4000:]
    pngs = sorted(out.glob("*.png"))
    res = {
        "tempo_blender_s": round(t_blender, 1),
        "quadros": len(pngs),
        "log": log,
        "ok": proc.returncode == 0,
    }
    if quadros == "todos" and pngs:
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-framerate",
                "30",
                "-i",
                f"{out}/%05d.png",
                "-c:v",
                "libx264",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                "/tmp/blender.mp4",
            ],
            check=True,
        )
        res["mp4"] = Path("/tmp/blender.mp4").read_bytes()
    else:
        res["pngs"] = {p.stem: p.read_bytes() for p in pngs}
    return res


@app.local_entrypoint()
def main(quadros: str = "todos"):
    saida = RAIZ / "saida"
    saida.mkdir(exist_ok=True)
    t0 = time.time()
    res = renderizar.remote(quadros)
    total = time.time() - t0
    if "mp4" in res:
        (saida / "blender.mp4").write_bytes(res.pop("mp4"))
    for nome, dados in res.pop("pngs", {}).items():
        (saida / f"blender-{int(nome)}.png").write_bytes(dados)
    log = res.pop("log")
    (saida / "blender.log").write_text(log)
    tempo = {
        **res,
        "chamada_total_s": round(total, 1),
        "maquina": "Modal, GPU L4 (Cycles, 32 amostras + denoise)",
        "custo_estimado_usd": round(res["tempo_blender_s"] / 3600 * 0.80, 3),
    }
    nome = "blender-tempo.json" if quadros == "todos" else "blender-previa-tempo.json"
    (saida / nome).write_text(json.dumps(tempo, indent=1))
    print(json.dumps(tempo, indent=1))
    if not res["ok"]:
        print(log)
