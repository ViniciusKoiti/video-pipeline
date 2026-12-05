"""Os três Shorts cortados do ainda-nao-adulto (pauta-shorts.md): abertura e fecho em pixel art, meio em tela dividida.

- `lotes`: escreve, para cada Short, o lote vertical do kit (`lotes/short-N/content.json`): a protagonista em close
  no quarto, com balão, faz a pergunta (abertura) e chama para o canal (fecho). A duração de cada cena é a da fala
  nivelada da protagonista (`data/episodes/ainda-nao-adulto-short-N/narracao.voz.json`).
- `montar`: depois do render dos lotes (renders-shorts.txt: "short-N <mp4>"), compõe cada Short em 1080 × 1920:
  abertura do kit + meio (em cima, o trecho do longo em 16:9 com a legenda grande; embaixo, o vídeo "oddly
  satisfying" do YouTube em CC BY, mudo; ficha em `satisfatorio/licenca.json`) + fecho do kit. O áudio do meio é o do longo já mixado (voz e trilha); o da abertura e do fecho, a fala
  nivelada. O Short sai levado a −14 LUFS em `data/episodes/ainda-nao-adulto-short-N/renders/final.mp4`.

Rodar da raiz do repositório:

    python3 -I data/episodes/ainda-nao-adulto/kit/montar_shorts.py lotes
    uv run --no-sync python data/episodes/ainda-nao-adulto/kit/montar_shorts.py montar
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EP = HERE.parent
EPISODES = EP.parent
LONGO = EP / "renders" / "final.mp4"
RESPIRO = 1.2  # segundos depois de cada fala da protagonista, para ler o balão antes do corte
SHORTS = {
    1: {"cenas": ["S01", "S02", "S03", "S04", "S05"], "clipe": ("SjyodPFsJxU", 0, 1.0),
        "pergunta": "VOCÊ JÁ SE SENTIU ADULTO?", "chamada": "A HISTÓRIA INTEIRA ESTÁ NO CANAL.", "noite": "night",
        "layout": "dividida"},
    2: {"cenas": ["S16", "S19", "S20"], "clipe": ("woBpyRb1zuw", 60, 1.25),
        "pergunta": "VALE SE CONTENTAR COM O POSSÍVEL?", "chamada": "O VÍDEO COMPLETO ESTÁ NO CANAL.", "noite": "bluehour",
        "layout": "chamada"},
    3: {"cenas": ["S26", "S27", "S46", "S32", "S33"], "clipe": ("h03_9hdttDw", 8, 1.0),
        "pergunta": "E SE A VIDA DE VERDADE NUNCA COMEÇAR?", "chamada": "TEM MAIS NO CANAL.", "noite": "night",
        "layout": "chamada"},
}


def duracao(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True)
    return float(out.stdout)


def falas(n: int) -> dict[str, dict]:
    voz = json.loads((EPISODES / f"ainda-nao-adulto-short-{n}" / "narracao.voz.json").read_text())
    return {line["scene"]: line for line in voz["lines"]}


def linha_do_tempo() -> dict[str, tuple[float, float]]:
    """(início, duração) de cada cena do longo, pelas cópias com cadência, como na emenda."""
    t, tempos = 0.0, {}
    for s in json.loads((EP / "scenes.json").read_text())["scenes"]:
        wav = sorted((EP / "voice" / "paced").glob(f"{s['id']}-chatterbox_modal-*.wav"), key=lambda p: p.stat().st_mtime)[-1]
        d = duracao(wav)
        tempos[s["id"]] = (t, d)
        t += d
    return tempos


def lote(n: int) -> dict:
    cfg, f = SHORTS[n], falas(n)

    def cena(cid: str, fala: dict, texto: str, paleta: str, expr: list[dict]) -> dict:
        fim_fala = round(fala["speech"][1], 2)
        return {"id": cid, "type": "pixel_stage", "durationSec": round(fala["seconds"] + RESPIRO, 2), "grid": [90, 160],
                "palettes": [{"atSec": 0, "palette": paleta}],
                "layers": [{"kind": "bedroom_tall", **({"rain": {}} if paleta != "dawn" else {})},
                           {"kind": "portrait", "id": "ela", "assetId": "protagonista_rosto",
                            "phone": paleta != "dawn", "expressions": expr,
                            "speech": [{"atSec": 0.1, "offAtSec": max(0.6, fim_fala - 0.1)}]},
                           {"kind": "balloon", "target": "ela", "text": texto, "atSec": 0.1, "columns": 13}]}

    return {"version": 2, "format": "vertical", "fps": 30, "style": "pixel-art",
            "assets": {"protagonista_rosto": {"kind": "pixel_portrait", "path": "pixel/protagonista/retrato.json"}},
            "scenes": [
                cena("pergunta", f["abertura"], cfg["pergunta"], cfg["noite"],
                     [{"atSec": 0, "expression": "tired"}, {"atSec": 0, "expression": "tired"},
                      {"atSec": round(f["abertura"]["seconds"] * 0.6, 2), "expression": "thoughtful"}]),
                cena("chamada", f["fecho"], cfg["chamada"], "dawn",
                     [{"atSec": 0, "expression": "neutral"}, {"atSec": 0, "expression": "neutral"}]),
            ]}


def escrever_lotes() -> None:
    for n in SHORTS:
        out = HERE / "lotes" / f"short-{n}"
        out.mkdir(parents=True, exist_ok=True)
        (out / "content.json").write_text(json.dumps(lote(n), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"short-{n}: {out / 'content.json'}")


def srt_trecho(inicio: float, fim: float, deslocamento: float) -> list[tuple[float, float, str]]:
    """As legendas do longo que caem no trecho, com o tempo do Short."""
    texto = (EP / "captions.srt").read_text(encoding="utf-8")
    cues = []
    for bloco in texto.strip().split("\n\n"):
        linhas = bloco.splitlines()
        m = re.match(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)", linhas[1])
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        a = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        b = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        if b <= inicio or a >= fim:
            continue
        cues.append((max(a, inicio) - inicio + deslocamento, min(b, fim) - inicio + deslocamento, " ".join(linhas[2:])))
    return cues


def ass(cues: list[tuple[float, float, str]], destino: Path, y: int = 960) -> None:
    def t(s: float) -> str:
        return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"

    cabecalho = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n"
                 "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Alignment, "
                 "MarginL, MarginR, MarginV, Outline, Shadow, BorderStyle\n"
                 "Style: Fala,DejaVu Sans,64,&H00FFFFFF,&H00141120,&H80000000,1,5,60,60,0,6,0,1\n\n"
                 "[Events]\nFormat: Layer, Start, End, Style, Text\n")
    eventos = "".join(f"Dialogue: 0,{t(a)},{t(b)},Fala,{{\\pos(540,{y})}}{texto}\n" for a, b, texto in cues)
    destino.write_text(cabecalho + eventos, encoding="utf-8")


def montar_um(n: int, kit_mp4: Path, tempos: dict[str, tuple[float, float]], renders_kit: dict[str, str]) -> Path:
    cfg, f = SHORTS[n], falas(n)
    pasta = EPISODES / f"ainda-nao-adulto-short-{n}"
    work = pasta / "renders" / "trabalho"
    work.mkdir(parents=True, exist_ok=True)
    ab, fe = f["abertura"]["seconds"] + RESPIRO, f["fecho"]["seconds"] + RESPIRO
    wav_ab, wav_fe = pasta / f["abertura"]["wav"], pasta / f["fecho"]["wav"]
    # meio: os trechos do longo, emendados (vídeo e áudio mixado)
    partes, cues, t = [], [], 0.0
    for k, sid in enumerate(cfg["cenas"]):
        ini, dur = tempos[sid]
        alvo = work / f"meio-{k}.mp4"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{ini:.3f}", "-t", f"{dur:.3f}", "-i", str(LONGO),
                        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-ar", "48000", "-ac", "2",
                        str(alvo)], check=True)
        partes.append(alvo)
        cues += srt_trecho(ini, ini + dur, t)
        t += dur
    meio_dur = t
    (work / "meio.txt").write_text("".join(f"file '{p}'\n" for p in partes))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(work / "meio.txt"),
                    "-c", "copy", str(work / "meio-longo.mp4")], check=True)
    layout = cfg["layout"]  # teste com o dono (2026-11-23): Short 1 em tela dividida, 2 e 3 sobrepostos
    ass(cues, work / "legenda.ass", y={"popup": 1190, "sobreposto": 1340, "chamada": 1540}.get(layout, 960))
    vid, clipe_ini, zoom = cfg["clipe"]  # vídeo "oddly satisfying" do YouTube em CC BY (satisfatorio/licenca.json)
    clipe = pasta / "satisfatorio" / f"{vid}.mp4"
    w, h = round(1080 * zoom), round(960 * zoom)
    if layout == "chamada":  # a pixel art refeita em vertical na tela toda e o satisfatório num quadrinho, como
        # numa chamada de vídeo (dono, 2026-11-23): o lote vertical `short-N-meio` do kit e a máscara arredondada
        meio_kit = Path(renders_kit[f"short-{n}-meio"])
        sw, sh = round(340 * zoom), round(600 * zoom)
        grafo = (f"[0:v]fps=30,setsar=1[base];"
                 f"[1:v]scale={sw}:{sh}:force_original_aspect_ratio=increase,crop=340:600,fps=30,format=rgba[s];"
                 "[2:v]format=gray[m];[s][m]alphamerge[sr];"
                 "[base][sr]overlay=686:115[b1];[b1][3:v]overlay=681:110,"
                 f"subtitles={work / 'legenda.ass'},fps=30,format=yuv420p[v]")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(meio_kit), "-ss", str(clipe_ini), "-i", str(clipe),
                        "-loop", "1", "-i", str(HERE / "chamada-mascara.png"), "-loop", "1", "-i", str(HERE / "chamada-borda.png"),
                        "-i", str(work / "meio-longo.mp4"), "-filter_complex", grafo, "-map", "[v]", "-map", "4:a",
                        "-t", f"{meio_dur:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac",
                        "-ar", "48000", "-ac", "2", str(work / "meio.mp4")], check=True)
    elif layout == "sobreposto":  # o satisfatório na tela inteira e o trecho do longo por cima, no meio
        grafo = (f"[1:v]scale={round(1080 * zoom)}:{round(1920 * zoom)}:force_original_aspect_ratio=increase,"
                 "crop=1080:1920,fps=30,setsar=1[fundo];"
                 "[0:v]scale=1000:-2,setsar=1,pad=1012:574:6:6:color=0xf0e6d8[longo];"
                 "[fundo][longo]overlay=34:(H-h)/2-80,"
                 f"subtitles={work / 'legenda.ass'},fps=30,format=yuv420p[v]")
    elif layout == "popup":  # o trecho do longo maior (1080 × 810, bordas laterais cortadas) e o satisfatório numa janela
        pw, ph = round(420 * zoom), round(560 * zoom)
        grafo = (f"color=c=0x14111f:s=1080x1920:r=30:d={meio_dur:.3f}[fundo];"
                 "[0:v]scale=1440:810,crop=1080:810,setsar=1[longo];"
                 f"[1:v]scale={pw}:{ph}:force_original_aspect_ratio=increase,crop=420:560,fps=30,setsar=1,"
                 "pad=432:572:6:6:color=0xf0e6d8[janela];"
                 "[fundo][longo]overlay=0:300[a];[a][janela]overlay=612:1290,"
                 f"subtitles={work / 'legenda.ass'},fps=30,format=yuv420p[v]")
    else:
        grafo = ("[0:v]scale=1080:-2,pad=1080:960:0:(960-ih)/2:color=0x14111f[cima];"
                 f"[1:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop=1080:960,fps=30,setsar=1[baixo];"
                 f"[cima][baixo]vstack=inputs=2,subtitles={work / 'legenda.ass'},fps=30,format=yuv420p[v]")
    if layout != "chamada":
      subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(work / "meio-longo.mp4"),
                    "-ss", str(clipe_ini), "-i", str(clipe),
                    "-filter_complex", grafo, "-map", "[v]", "-map", "0:a", "-t", f"{meio_dur:.3f}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", "-ar", "48000", "-ac", "2",
                    str(work / "meio.mp4")], check=True)
    # abertura e fecho: o lote do kit (mudo) cortado em duas cenas, com a fala nivelada
    for nome, ini, dur, wav in (("abertura", 0.0, ab, wav_ab), ("fecho", ab, fe, wav_fe)):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{ini:.3f}", "-t", f"{dur:.3f}", "-i", str(kit_mp4),
                        "-i", str(wav), "-map", "0:v", "-map", "1:a", "-vf", "fps=30,format=yuv420p",
                        "-af", "aformat=sample_rates=48000:channel_layouts=stereo,apad", "-t", f"{dur:.3f}",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-c:a", "aac", str(work / f"{nome}.mp4")],
                       check=True)
    (work / "short.txt").write_text("".join(f"file '{work / p}'\n" for p in ("abertura.mp4", "meio.mp4", "fecho.mp4")))
    bruto = work / "short-bruto.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(work / "short.txt"),
                    "-c", "copy", str(bruto)], check=True)
    final = pasta / "renders" / "final.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(bruto), "-c:v", "copy",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(final)],
                   check=True)
    print(f"short-{n}: abertura {ab:.1f} s + meio {meio_dur:.1f} s + fecho {fe:.1f} s = {duracao(final):.1f} s -> {final}")
    return final


def montar() -> None:
    renders = dict(line.split(" ", 1) for line in (HERE / "renders-shorts.txt").read_text().splitlines() if line)
    tempos = linha_do_tempo()
    escolhidos = [int(a) for a in sys.argv[2:]] or list(SHORTS)  # `montar 2 3` refaz só esses
    for n in escolhidos:
        montar_um(n, Path(renders[f"short-{n}"]), tempos, renders)


if __name__ == "__main__":
    {"lotes": escrever_lotes, "montar": montar}[sys.argv[1]]()
