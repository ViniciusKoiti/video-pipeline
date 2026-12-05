"""Os três Shorts cortados do ser-bom-custa-caro (pauta-shorts.md, decisões do dono em 2026-11-24).

Tela 1080 × 1920:
- no alto, o título do Short em pixel dourado (fonte bitmap do kit, `gancho.titulo_img`), do começo ao fim;
- no meio, a pixel art do longo: o quadro 1920 × 1080 reduzido a 2/3 com vizinho mais próximo (a célula de 3 px vira
  2 × 2 exatos, sem borrar) e cortado a 1080 × 720 (100 px de cada lado);
- embaixo, o vídeo satisfatório (CC BY, YouTube), mudo; ficha em `ser-bom-custa-caro-short-N/satisfatorio/licenca.json`;
- faixas douradas em degraus entre as partes e a legenda por frase do longo (`captions.srt`) no alto do satisfatório.

O meio é o trecho do longo (vídeo e áudio já mixados, da prévia). O fecho é a protagonista em close no escritório
(lote `shorts-fecho` do kit, 16:9, mesma janela), falando a chamada para o canal com a voz clonada nivelada.
Não há cartão de pergunta: o título no alto faz esse papel (dono, 2026-11-24).

Rodar da raiz do repositório:

    python3 -I data/episodes/ser-bom-custa-caro/kit/montar_shorts.py lote
    (render do lote no kit: renders-shorts.txt com "shorts-fecho <mp4>")
    python3 data/episodes/ser-bom-custa-caro/kit/montar_shorts.py montar <pasta do review do lote miniatura>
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
LONGO = HERE / "lotes" / "episodio" / "ser-bom-custa-caro-previa.mp4"
RESPIRO = 1.0
TIT_H, PIX_Y, PIX_H = 420, 420, 720
CLIP_Y = PIX_Y + PIX_H
CLIP_H = 1920 - CLIP_Y
LEG_Y = CLIP_Y + 150

SHORTS = {
    1: {"cenas": ["S01", "S02", "S03"], "titulo": "t-short1", "clipe": ("SjyodPFsJxU", 14.0, 1.0), "paleta": "night",
        "balao": "O VÍDEO INTEIRO ESTÁ NO CANAL"},
    2: {"cenas": ["S29", "S30", "S31", "S32"], "titulo": "t-short2", "clipe": ("woBpyRb1zuw", 60.0, 1.25), "paleta": "night",
        "balao": "O RESTO ESTÁ NO CANAL"},
    3: {"cenas": ["S35", "S36", "S37", "S38", "S39"], "titulo": "t-short3", "clipe": ("h03_9hdttDw", 8.0, 1.0),
        "paleta": "sun", "balao": "TEM MAIS NO CANAL"},
}


def duracao(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True)
    return float(out.stdout)


def fecho(n: int) -> dict:
    voz = json.loads((EPISODES / f"ser-bom-custa-caro-short-{n}" / "narracao.voz.json").read_text())
    return next(line for line in voz["lines"] if line["scene"] == "fecho")


def linha_do_tempo() -> dict[str, tuple[float, float]]:
    """(início, duração) de cada cena do longo, pelas cópias com cadência, como na emenda."""
    t, tempos = 0.0, {}
    for s in json.loads((EP / "scenes.json").read_text())["scenes"]:
        wav = sorted((EP / "voice" / "paced").glob(f"{s['id']}-chatterbox_modal-*.wav"), key=lambda p: p.stat().st_mtime)[-1]
        d = duracao(wav)
        tempos[s["id"]] = (t, d)
        t += d
    return tempos


def escrever_lote() -> None:
    cenas = []
    for n, cfg in SHORTS.items():
        f = fecho(n)
        cenas.append({"id": f"fecho-{n}", "type": "pixel_stage", "durationSec": round(f["seconds"] + RESPIRO, 2),
                      "grid": [160, 90], "palettes": [{"atSec": 0, "palette": cfg["paleta"]}],
                      "layers": [{"kind": "office_close"},
                                 {"kind": "portrait", "id": "ela", "assetId": "protagonista_rosto",
                                  "expressions": [{"atSec": 0, "expression": "neutral"}],
                                  "speech": [{"atSec": 0.1, "offAtSec": max(0.6, round(f["speech"][1] - 0.1, 2))}]},
                                 {"kind": "balloon", "target": "ela", "text": cfg["balao"], "atSec": 0.1, "columns": 13}]})
    lote = {"version": 2, "format": "landscape-hd", "fps": 30, "style": "pixel-art",
            "assets": {"protagonista_rosto": {"kind": "pixel_portrait", "path": "pixel/protagonista/retrato.json"}},
            "scenes": cenas}
    out = HERE / "lotes" / "shorts-fecho"
    out.mkdir(parents=True, exist_ok=True)
    (out / "content.json").write_text(json.dumps(lote, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(out / "content.json")


def srt_trecho(inicio: float, fim: float, deslocamento: float) -> list[tuple[float, float, str]]:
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


def ass(cues: list[tuple[float, float, str]], destino: Path) -> None:
    def t(s: float) -> str:
        return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"

    cabecalho = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\n"
                 "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Alignment, "
                 "MarginL, MarginR, MarginV, Outline, Shadow, BorderStyle\n"
                 "Style: Fala,DejaVu Sans,62,&H00FFFFFF,&H00141120,&H80000000,1,5,70,70,0,7,0,1\n\n"
                 "[Events]\nFormat: Layer, Start, End, Style, Text\n")
    eventos = "".join(f"Dialogue: 0,{t(a)},{t(b)},Fala,{{\\pos(540,{LEG_Y})}}{texto}\n" for a, b, texto in cues)
    destino.write_text(cabecalho + eventos, encoding="utf-8")


def moldura(pasta_titulos: Path, cena: str, destino: Path) -> None:
    """PNG transparente 1080 × 1920: fundo escuro na faixa do título, o título e as faixas douradas em degraus."""
    from PIL import Image, ImageDraw

    sys.path.insert(0, str(HERE))
    from gancho import FUNDO, titulo_img

    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1080, TIT_H), fill=FUNDO + (255,))
    for y in (PIX_Y, CLIP_Y):
        d.rectangle((0, y - 9, 1080, y + 9), fill=(28, 14, 6, 255))
        d.rectangle((0, y - 4, 1080, y + 4), fill=(236, 160, 40, 255))
    tt = titulo_img(pasta_titulos, cena, 1000)
    if tt.height > TIT_H - 70:
        tt = tt.resize((round(tt.width * (TIT_H - 70) / tt.height), TIT_H - 70), Image.NEAREST)
    img.paste(tt, ((1080 - tt.width) // 2, (TIT_H - tt.height) // 2), tt)
    img.save(destino)


def enc(*args: str) -> list[str]:
    return [*args, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "48000", "-ac", "2"]


def montar_um(n: int, tempos: dict, kit_fecho: Path, ini_fecho: float, pasta_titulos: Path) -> Path:
    cfg, f = SHORTS[n], fecho(n)
    pasta = EPISODES / f"ser-bom-custa-caro-short-{n}"
    work = pasta / "renders" / "trabalho"
    work.mkdir(parents=True, exist_ok=True)
    ini = tempos[cfg["cenas"][0]][0]
    meio_dur = sum(tempos[s][1] for s in cfg["cenas"])
    fe_dur = f["seconds"] + RESPIRO
    total = meio_dur + fe_dur
    cues = srt_trecho(ini, ini + meio_dur, 0.0) + [(meio_dur + 0.1, meio_dur + f["speech"][1] + 0.3, f["text"])]
    ass(cues, work / "legenda.ass")
    moldura(pasta_titulos, cfg["titulo"], work / "moldura.png")
    # a janela da pixel art: o trecho do longo e o fecho do kit, emendados
    subprocess.run(enc("ffmpeg", "-loglevel", "error", "-y", "-ss", f"{ini:.3f}", "-t", f"{meio_dur:.3f}", "-i", str(LONGO),
                       "-af", "afade=t=in:d=0.15", "-vf", "fps=30") + [str(work / "meio.mp4")], check=True)
    subprocess.run(enc("ffmpeg", "-loglevel", "error", "-y", "-ss", f"{ini_fecho:.3f}", "-t", f"{fe_dur:.3f}",
                       "-i", str(kit_fecho), "-i", str(pasta / f["wav"]), "-map", "0:v", "-map", "1:a", "-vf", "fps=30",
                       "-af", "aformat=sample_rates=48000:channel_layouts=stereo,apad", "-t", f"{fe_dur:.3f}")
                   + [str(work / "fecho.mp4")], check=True)
    (work / "janela.txt").write_text(f"file '{work / 'meio.mp4'}'\nfile '{work / 'fecho.mp4'}'\n")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(work / "janela.txt"),
                    "-c", "copy", str(work / "janela.mp4")], check=True)
    vid, clipe_ini, zoom = cfg["clipe"]
    clipe = pasta / "satisfatorio" / f"{vid}.mp4"
    grafo = (f"color=c=0x120e14:s=1080x1920:r=30:d={total:.3f}[fundo];"
             f"[0:v]scale=1280:720:flags=neighbor,crop=1080:720,setsar=1[pix];"
             f"[1:v]scale={round(1080 * zoom)}:{round(CLIP_H * zoom)}:force_original_aspect_ratio=increase,"
             f"crop=1080:{CLIP_H},fps=30,setsar=1[sat];"
             f"[fundo][pix]overlay=0:{PIX_Y}[a];[a][sat]overlay=0:{CLIP_Y}[b];[b][2:v]overlay=0:0,"
             f"subtitles={work / 'legenda.ass'},fps=30,format=yuv420p[v];"
             "[0:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[au]")
    alvo = pasta / "renders" / "final.mp4"
    subprocess.run(enc("ffmpeg", "-loglevel", "error", "-y", "-i", str(work / "janela.mp4"),
                       "-ss", str(clipe_ini), "-i", str(clipe), "-loop", "1", "-i", str(work / "moldura.png"),
                       "-filter_complex", grafo, "-map", "[v]", "-map", "[au]", "-t", f"{total:.3f}") + [str(alvo)],
                   check=True)
    print(f"short {n}: {meio_dur:.1f} s do longo + {fe_dur:.1f} s de fecho = {total:.1f} s -> {alvo}")
    return alvo


def montar(pasta_titulos: Path) -> None:
    renders = dict(line.split(" ", 1) for line in (HERE / "renders-shorts.txt").read_text().splitlines()
                   if line and not line.startswith("kit "))
    kit_fecho = Path(renders["shorts-fecho"])
    lote = json.loads((HERE / "lotes" / "shorts-fecho" / "content.json").read_text())
    inicios, t = {}, 0.0
    for s in lote["scenes"]:
        inicios[s["id"]] = t
        t += s["durationSec"]
    tempos = linha_do_tempo()
    for n in SHORTS:
        montar_um(n, tempos, kit_fecho, inicios[f"fecho-{n}"], pasta_titulos)


if __name__ == "__main__":
    if sys.argv[1] == "lote":
        escrever_lote()
    else:
        montar(Path(sys.argv[2]))
