"""Renderiza os seis Shorts, um por vez (a sonda de CPU adia se a máquina estiver ocupada)."""

import subprocess
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
for n in range(1, 7):
    alvo = AQUI / f"cap{n}/saida/cap{n}-short.mp4"
    for _ in range(24):
        if alvo.exists():
            break
        print("==", n, time.strftime("%H:%M"), flush=True)
        if subprocess.run(
            [str(RAIZ / ".venv/bin/python"), str(AQUI / "render.py"), "video", str(n), f"cap{n}-short"],
            cwd=RAIZ,
        ).returncode:
            alvo.unlink(missing_ok=True)
            time.sleep(300)
    print("pronto", n, alvo.exists(), time.strftime("%H:%M"), flush=True)
print("FILA FIM", flush=True)
