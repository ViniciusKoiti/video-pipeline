"""Render do rodízio com elenco adulto no Chromium sem GPU (SwiftShader) e mixagem do áudio. Uso, na raiz do
worktree:

  R=data/episodes/3d/rodizio-adulto-pt/short-v1/render.py
  PY=~/projetos/auto-play/.venv/bin/python           # o worktree não tem .venv próprio
  $PY $R quadros 0.1,3.2 pasta                       # quadros soltos + tempo por quadro
  EXTRA="pagina=estudio" $PY $R fotos 0-5 pasta      # estúdio: números de foto, não segundos
  ESCALA=0.35 PASSO=2 $PY $R previa p1               # vídeo inteiro pequeno, com som
  $PY $R video v1                                    # saida/v1.mp4; interrompido, o mesmo comando continua
  $PY $R trechos 0-39,408-495 v2                     # só estes quadros; quem junta com o v1 é o remendar.py
  $PY $R audio v1 v1-champion                        # refaz só o som (MUSICA=arquivo:início:ganho)

Os quadros ficam em data/cache/tmp-rodizio/quadros/<nome>/ e o render continua de onde parou. Para
corrigir um trecho, remova os quadros dele e o MP4, e rode o mesmo comando. O --disable-dev-shm-usage do
Playwright sai de propósito: com ele o Chrome usa o /tmp como memória compartilhada e, com o /tmp cheio,
nenhum shader compila (achado do piloto riggado).
"""

from __future__ import annotations

import base64
import collections
import functools
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[4]
SAIDA = AQUI / "saida"
TMP = RAIZ / "data" / "cache" / "tmp-rodizio"
KIT = Path(os.environ.get("KIT", Path.home() / "projetos/auto-play/data/sfx/kit/sounds"))
FPS = 30
ESCALA = float(os.environ.get("ESCALA", "1"))
PASSO = int(os.environ.get("PASSO", "1"))  # prévia: 2 = um quadro sim, outro não
EXTRA = os.environ.get("EXTRA", "")
TP = os.environ.get("TP", "-1.5")  # pico alvo; o AAC acrescenta ~0,2 dB
MUSICA = os.environ.get("MUSICA")  # trilha opcional sob a voz: "arquivo:início_s:ganho_dB"
SHELL = sorted(
    Path.home().glob(
        ".cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell"
    )
)


def sonda() -> float:
    sys.path.insert(0, str(RAIZ))
    from app.pipeline.bench.runner import cpu_probe

    valor = cpu_probe()
    print("sonda de CPU:", valor, flush=True)
    if valor > 0.3:
        raise SystemExit("máquina ocupada (sonda > 0,3 s): não renderizo")
    return valor


def lista(modo: str, alvo: str, total: int) -> list[int]:
    if modo == "fotos":
        a, _, b = alvo.partition("-")
        return [int(x) for x in alvo.split(",")] if "," in alvo or not b else list(range(int(a), int(b) + 1))
    if modo == "trechos":
        pares = [tuple(map(int, x.split("-"))) for x in alvo.split(",")]
        return [f for a, b in pares for f in range(a, b + 1, PASSO)]
    if modo == "quadros":
        return [min(total - 1, round(float(x) * FPS)) for x in alvo.split(",")]
    return list(range(0, total, PASSO))


def desenhar(modo: str, alvo: str, pasta: Path) -> dict:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(AQUI))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    http.server.SimpleHTTPRequestHandler.log_message = lambda *a, **k: None  # type: ignore[method-assign]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    vistos: collections.Counter[str] = collections.Counter()

    def console(m) -> None:  # noqa: ANN001
        vistos[m.text] += 1
        if vistos[m.text] <= 2 and "GL Driver Message" not in m.text:
            print(f"console {m.type}:", m.text[:900], flush=True)

    with sync_playwright() as p:
        nav = p.chromium.launch(
            executable_path=str(SHELL[-1]) if SHELL else None,
            ignore_default_args=["--disable-dev-shm-usage"],
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"],
        )
        pg = nav.new_page(viewport={"width": 1080, "height": 1920})
        pg.on("console", console)
        pg.on("pageerror", lambda e: print("erro:", e))
        t0 = time.time()
        pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/index.html?escala={ESCALA}&{EXTRA}")
        pg.wait_for_function("window.pronto || window.erro", timeout=300000)
        if pg.evaluate("window.erro"):
            raise SystemExit(pg.evaluate("window.erro"))
        carga = time.time() - t0
        total = pg.evaluate("window.total")
        if modo != "fotos":
            (SAIDA / "eventos.json").write_text(json.dumps(pg.evaluate("window.eventos")))
        quadros = lista(modo, alvo, total)
        falta = [f for f in quadros if not (pasta / f"{f:05d}.jpg").exists()]
        print(f"{len(falta)} de {len(quadros)} quadros a desenhar (carga {carga:.0f} s)", flush=True)
        if falta:
            pg.evaluate(f"window.renderFrame({falta[0]})")  # aquecimento: compila os shaders fora da medida
        inicio, tempos = time.time(), []
        for n, f in enumerate(falta):
            t1 = time.time()
            url = pg.evaluate(f"window.renderFrame({f})")
            parcial = pasta / f"{f:05d}.parcial"
            parcial.write_bytes(base64.b64decode(url.split(",", 1)[1]))
            parcial.rename(pasta / f"{f:05d}.jpg")
            tempos.append(round(time.time() - t1, 3))
            if modo in ("video", "previa", "trechos") and n % 50 == 0:
                print(f"quadro {f}/{total} ({time.time() - inicio:.0f} s)", flush=True)
        gasto = time.time() - inicio
        nav.close()
    srv.shutdown()
    medida = {
        "quadros": len(falta),
        "total": total,
        "carga_s": round(carga, 1),
        "render_s": round(gasto, 1),
        "s_por_quadro": round(gasto / max(1, len(falta)), 3),
        "carga_media_1min": round(os.getloadavg()[0], 2),
    }
    if modo in ("quadros", "fotos"):
        medida["tempos"] = dict(zip(falta, tempos, strict=True))
    print(medida, flush=True)
    return medida


def codificar(pasta: Path, mudo: Path) -> None:
    """JPEG é faixa cheia e bt601; o vídeo sai em yuv420p, faixa limitada e bt709."""
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-framerate",
            str(FPS / PASSO),
            "-pattern_type",
            "glob",
            "-i",
            str(pasta / "*.jpg"),
            "-vf",
            "scale=trunc(iw/2)*2:trunc(ih/2)*2:in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-r",
            str(FPS),
            "-c:v",
            "libx264",
            "-crf",
            "17",
            "-preset",
            "slow",
            "-color_range",
            "tv",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-x264-params",
            "colorprim=bt709:transfer=bt709:colormatrix=bt709",
            "-movflags",
            "+faststart",
            str(mudo),
        ],
        check=True,
    )


def mixar(mudo: Path, final: Path) -> None:
    """Voz (já a -16 LUFS) mais os efeitos nos tempos da imagem; normaliza em duas passadas para -14 LUFS."""
    eventos = json.loads((SAIDA / "eventos.json").read_text())
    entradas = ["-i", str(AQUI / "narracao-final.wav")]
    filtros = ["[1:a]aresample=48000,aformat=channel_layouts=stereo[voz]"]
    nomes = ["[voz]"]
    if MUSICA:
        arquivo, inicio, ganho = MUSICA.rsplit(":", 2)
        entradas += ["-ss", inicio, "-i", arquivo]
        filtros.append(
            f"[2:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.03,volume={ganho}dB[mus]"
        )
        nomes.append("[mus]")
    primeiro = 3 if MUSICA else 2  # 1ª entrada de efeito (0 vídeo, 1 voz, 2 trilha)
    for i, (t, nome, db, fim) in enumerate(eventos):
        arquivo = KIT / f"{nome}.wav"
        if not arquivo.is_file():
            raise SystemExit(f"efeito não existe no kit: {nome}")
        entradas += ["-i", str(arquivo)]
        ms = max(0, int(t * 1000))
        corte = (
            ""
            if fim is None
            else f"atrim=0:{fim - t:.3f},afade=t=out:st={max(0.0, fim - t - 0.04):.3f}:d=0.04,"
        )
        filtros.append(
            f"[{i + primeiro}:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"{corte}volume={db}dB,adelay={ms}|{ms}[e{i}]"
        )
        nomes.append(f"[e{i}]")
    soma = f"{''.join(nomes)}amix=inputs={len(nomes)}:normalize=0:duration=first"
    base = ["ffmpeg", "-hide_banner", "-i", str(mudo), *entradas, "-filter_complex"]
    medida = subprocess.run(
        [
            *base,
            ";".join([*filtros, soma + f",loudnorm=I=-14:TP={TP}:LRA=11:print_format=json[a]"]),
            "-map",
            "[a]",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stderr
    m = json.loads(re.findall(r"\{[^{}]*\}", medida)[-1])
    segunda = (
        f",loudnorm=I=-14:TP={TP}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
        "aresample=48000[a]"
    )
    subprocess.run(
        [
            *base[:1],
            "-v",
            "error",
            "-n",
            *base[2:],
            ";".join([*filtros, soma + segunda]),
            "-map",
            "0:v",
            "-map",
            "[a]",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(final),
        ],
        check=True,
    )
    print(final, "| efeitos:", len(eventos))


def registrar(nome: str, medida: dict) -> None:
    registro = SAIDA / f"{nome}.medida.json"
    antes = json.loads(registro.read_text()) if registro.exists() else []
    registro.write_text(json.dumps([*antes, medida]))


def main() -> None:
    modo, alvo = sys.argv[1], sys.argv[2]
    SAIDA.mkdir(exist_ok=True)
    os.environ["TMPDIR"] = str(TMP / "tmp")
    (TMP / "tmp").mkdir(parents=True, exist_ok=True)
    if modo in ("quadros", "fotos"):
        destino = TMP / "testes" / sys.argv[3]
        shutil.rmtree(destino, ignore_errors=True)
        destino.mkdir(parents=True)
        sonda()
        (destino / "medida.json").write_text(json.dumps(desenhar(modo, alvo, destino)))
        return
    if modo == "trechos":
        valor, quadros = sonda(), TMP / "quadros" / sys.argv[3]
        quadros.mkdir(parents=True, exist_ok=True)
        registrar(sys.argv[3], {**desenhar(modo, alvo, quadros), "trechos": alvo, "sonda": valor})
        return
    mudo = SAIDA / f"{alvo}-mudo.mp4"
    final = SAIDA / f"{sys.argv[3] if modo == 'audio' else alvo}.mp4"
    if final.exists():
        raise SystemExit("saída já existe: use outro nome")
    if modo != "audio" and not mudo.exists():
        valor = sonda()
        quadros = TMP / "quadros" / alvo
        quadros.mkdir(parents=True, exist_ok=True)
        medida = desenhar(modo, alvo, quadros)
        registrar(alvo, {**medida, "sonda": valor})
        codificar(
            quadros, mudo
        )  # os quadros ficam: para corrigir um trecho, apague só os dele, mude o nome e rode de novo
    mixar(mudo, final)


if __name__ == "__main__":
    main()
