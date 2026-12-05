"""Os dois Shorts cortados do montaigne-antecipacao (escolha do dono em 2026-11-25: opções 1 e 3).

Mesmo formato dos Shorts do ser-bom-custa-caro (feedback do dono, 2026-11-24): tela 1080 × 1920 com
- no alto, o título do Short em Inter Display Black branco sobre fundo escuro, com uma linha menor de contexto;
- no meio, o trecho do longo (`renders/final.mp4`, vídeo e áudio mixados) em largura inteira, 1080 × 608, sem cortar
  as laterais (as citações na tela do longo ocupam a largura);
- embaixo, o vídeo satisfatório CC BY, mudo (ficha em `montaigne-antecipacao-short-N/satisfatorio/licenca.json`);
- a legenda por frase do longo (`captions.srt`) no alto do satisfatório.

Fecho: o retrato de Montaigne recortado (o da miniatura, PD, aprovado no gate 3) sobre fundo escuro, com aproximação
lenta, e a chamada para o canal na voz do Caio (`narracao.voz.json`). Sem cartão de pergunta: o título no alto faz esse
papel (dono, 2026-11-24).

Rodar da raiz do repositório: python3 data/episodes/montaigne-antecipacao/shorts/montar_shorts.py [1 2]
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

EP = Path(__file__).resolve().parent.parent
EPISODES = EP.parent
LONGO = EP / "renders" / "final.mp4"
RESPIRO = 1.0
TIT_H, MEIO_Y, MEIO_H = 420, 420, 608
CLIP_Y = MEIO_Y + MEIO_H
CLIP_H = 1920 - CLIP_Y
LEG_Y = CLIP_Y + 140
FUNDO = (14, 12, 16)
OURO = (214, 168, 92)
BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
MEDIUM = "/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf"

SHORTS = {
    1: {"cenas": ["S16", "S17"], "titulo": ["MONTAIGNE NUNCA", "DISSE ESSA FRASE"],
        "contexto": "a frase das desgraças que nunca aconteceram", "clipe": ("SjyodPFsJxU", 40.0, 1.0),
        "balao": "O VÍDEO INTEIRO ESTÁ NO CANAL"},
    2: {"cenas": ["S18", "S19", "S20"], "titulo": ["91% DAS PREOCUPAÇÕES", "NÃO SE CUMPRIRAM"],
        "contexto": "num estudo pequeno, com 29 universitários", "clipe": ("h03_9hdttDw", 30.0, 1.0),
        "balao": "OS LIMITES DO ESTUDO ESTÃO NO CANAL"},
}


def fonte(path: str, size: int) -> ImageFont.FreeTypeFont:
    if not Path(path).exists():
        path = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
    return ImageFont.truetype(path, size)


def fecho(n: int) -> dict:
    voz = json.loads((EPISODES / f"montaigne-antecipacao-short-{n}" / "narracao.voz.json").read_text())
    return next(line for line in voz["lines"] if line["scene"] == "fecho")


def tempos() -> dict[str, tuple[float, float]]:
    ep = json.loads((EP / "episode.json").read_text())
    return {s["id"]: (s["start_ms"] / 1000, s["duration_ms"] / 1000) for s in ep["scenes"]}


def srt_trecho(inicio: float, fim: float) -> list[tuple[float, float, str]]:
    cues = []
    for bloco in (EP / "captions.srt").read_text(encoding="utf-8").strip().split("\n\n"):
        linhas = bloco.splitlines()
        m = re.match(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)", linhas[1])
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        a = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        b = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        if b <= inicio or a >= fim:
            continue
        cues.append((max(a, inicio) - inicio, min(b, fim) - inicio, " ".join(linhas[2:])))
    return cues


def ass(cues: list[tuple[float, float, str]], destino: Path) -> None:
    def t(s: float) -> str:
        return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"

    cab = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Alignment, "
           "MarginL, MarginR, MarginV, Outline, Shadow, BorderStyle\n"
           "Style: Fala,Inter Display,60,&H00FFFFFF,&H00100C0E,&H80000000,1,8,70,70,0,7,0,1\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Text\n")
    ev = "".join(f"Dialogue: 0,{t(a)},{t(b)},Fala,{{\\pos(540,{LEG_Y})}}{texto}\n" for a, b, texto in cues)
    destino.write_text(cab + ev, encoding="utf-8")


def moldura(cfg: dict, destino: Path) -> None:
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1080, TIT_H), fill=FUNDO + (255,))
    tam = 104
    while max(d.textlength(linha, font=fonte(BLACK, tam)) for linha in cfg["titulo"]) > 990:
        tam -= 2
    f, y = fonte(BLACK, tam), 70
    for linha in cfg["titulo"]:
        d.text((540, y), linha, font=f, fill=(255, 255, 255), anchor="ma", stroke_width=3, stroke_fill=(0, 0, 0))
        y += round(tam * 1.08)
    d.text((540, y + 22), cfg["contexto"], font=fonte(MEDIUM, 44), fill=OURO, anchor="ma")
    for yy in (MEIO_Y, CLIP_Y):
        d.rectangle((0, yy - 3, 1080, yy + 3), fill=OURO + (255,))
    img.save(destino)


def quadro_fecho(texto: str, destino: Path) -> None:
    """1920 × 1080: fundo escuro, o retrato recortado à direita e a chamada à esquerda."""
    img = Image.new("RGB", (1920, 1080), FUNDO)
    ret = Image.open(EP / "miniatura" / "recorte-retrato.png").convert("RGBA")
    h = 1000
    ret = ret.resize((round(ret.width * h / ret.height), h), Image.LANCZOS)
    img.paste(ret, (1920 - ret.width - 120, 1080 - h), ret)
    d = ImageDraw.Draw(img)
    palavras, linhas, atual = texto.split(), [], ""
    f = fonte(BLACK, 96)
    for p in palavras:
        teste = f"{atual} {p}".strip()
        if d.textlength(teste, font=f) > 900 and atual:
            linhas.append(atual)
            atual = p
        else:
            atual = teste
    linhas.append(atual)
    y = 540 - len(linhas) * 55
    for linha in linhas:
        d.text((140, y), linha, font=f, fill=(255, 255, 255))
        y += 110
    img.save(destino)


def enc(*args: str) -> list[str]:
    return [*args, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "48000", "-ac", "2"]


def montar_um(n: int, tt: dict) -> Path:
    cfg, f = SHORTS[n], fecho(n)
    pasta = EPISODES / f"montaigne-antecipacao-short-{n}"
    work = pasta / "renders" / "trabalho"
    work.mkdir(parents=True, exist_ok=True)
    ini = tt[cfg["cenas"][0]][0]
    meio = sum(tt[s][1] for s in cfg["cenas"])
    fe = f["seconds"] + RESPIRO
    total = meio + fe
    texto_fecho = re.sub(r"<[^>]+>", "", f["text"])
    ass(srt_trecho(ini, ini + meio) + [(meio + 0.1, meio + f["speech"][1] + 0.3, texto_fecho)], work / "legenda.ass")
    moldura(cfg, work / "moldura.png")
    quadro_fecho(cfg["balao"], work / "fecho.png")
    subprocess.run(enc("ffmpeg", "-loglevel", "error", "-y", "-ss", f"{ini:.3f}", "-t", f"{meio:.3f}", "-i", str(LONGO),
                       "-af", f"afade=t=in:d=0.15,afade=t=out:st={meio - 0.4:.3f}:d=0.4", "-vf", "fps=30,scale=1920:1080")
                   + [str(work / "meio.mp4")], check=True)
    quadros = round(fe * 30)
    subprocess.run(enc("ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-i", str(work / "fecho.png"),
                       "-i", str(pasta / f["wav"]),
                       "-vf", f"zoompan=z='1+0.04*on/{quadros}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30,"
                       "fade=t=in:d=0.3",
                       "-af", "aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-16:TP=-1.5,apad",
                       "-map", "0:v", "-map", "1:a", "-t", f"{fe:.3f}") + [str(work / "fecho.mp4")], check=True)
    (work / "janela.txt").write_text(f"file '{work / 'meio.mp4'}'\nfile '{work / 'fecho.mp4'}'\n")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(work / "janela.txt"),
                    "-c", "copy", str(work / "janela.mp4")], check=True)
    vid, clipe_ini, zoom = cfg["clipe"]
    grafo = (f"color=c=0x0e0c10:s=1080x1920:r=30:d={total:.3f}[fundo];"
             f"[0:v]scale=1080:{MEIO_H},setsar=1[meio];"
             f"[1:v]scale={round(1080 * zoom)}:{round(CLIP_H * zoom)}:force_original_aspect_ratio=increase,"
             f"crop=1080:{CLIP_H},fps=30,setsar=1[sat];"
             f"[fundo][meio]overlay=0:{MEIO_Y}[a];[a][sat]overlay=0:{CLIP_Y}[b];[b][2:v]overlay=0:0,"
             f"subtitles={work / 'legenda.ass'},fps=30,format=yuv420p[v];"
             "[0:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[au]")
    alvo = pasta / "renders" / "final.mp4"
    subprocess.run(enc("ffmpeg", "-loglevel", "error", "-y", "-i", str(work / "janela.mp4"),
                       "-ss", str(clipe_ini), "-i", str(pasta / "satisfatorio" / f"{vid}.mp4"),
                       "-loop", "1", "-i", str(work / "moldura.png"),
                       "-filter_complex", grafo, "-map", "[v]", "-map", "[au]", "-t", f"{total:.3f}") + [str(alvo)],
                   check=True)
    print(f"short {n}: {meio:.1f} s do longo + {fe:.1f} s de fecho = {total:.1f} s -> {alvo}")
    return alvo


if __name__ == "__main__":
    tt = tempos()
    for n in [int(a) for a in sys.argv[1:]] or list(SHORTS):
        montar_um(n, tt)
