"""Monta o Short da comida: abertura (personagem do kit) + trecho S19-S21 do longo em vertical, com legenda.

Entradas: abertura.mp4 (vp short juntar) e o final.mp4 do idade-media-ser-rico (aprovado no gate 4 do longo;
só leitura). Saída: short-comida-pt.mp4 e legenda.ass nesta pasta. Rode com `python3 -I montar.py`.
"""

import re
import subprocess
from pathlib import Path

PASTA = Path(__file__).resolve().parent
LONGO = PASTA.parent / "idade-media-ser-rico"
INICIO, FIM = 163.72, 196.36  # S19 começa e S21 termina no episode.json do longo
ABERTURA_S = 3.6
FADE_SAIDA_S = 0.4
AMARELO = r"{\c&H41A4D9&}"  # #d9a441 em BGR
BRANCO = r"{\c&HFFFFFF&}"


def segundos(marca: str) -> float:
    h, m, s = marca.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def ass_tempo(s: float) -> str:
    h, resto = divmod(s, 3600)
    m, resto = divmod(resto, 60)
    return f"{int(h)}:{int(m):02d}:{resto:05.2f}"


def legendas() -> list[tuple[float, float, str]]:
    blocos = (LONGO / "captions.srt").read_text().strip().split("\n\n")
    saida = []
    for bloco in blocos:
        linhas = bloco.split("\n")
        ini, fim = (segundos(x) for x in linhas[1].split(" --> "))
        if fim > INICIO + 0.05 and ini < FIM - 0.05:
            texto = " ".join(linhas[2:]).strip()
            saida.append((max(ini, INICIO) - INICIO + ABERTURA_S, min(fim, FIM) - INICIO + ABERTURA_S, texto))
    return saida


def escrever_ass(destino: Path) -> None:
    cabecalho = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n"
        "[V4+ Styles]\n"
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,"
        "Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,"
        "MarginV,Encoding\n"
        "Style: Fala,Inter SemiBold,62,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,5,1,8,"
        "90,90,1330,1\n"
        "Style: Pergunta,Inter ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,6,1,8,"
        "70,70,330,1\n\n"
        "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    )
    linhas = [
        f"Dialogue: 0,{ass_tempo(0)},{ass_tempo(ABERTURA_S - 0.1)},Pergunta,,0,0,0,,"
        f"O que um {AMARELO}rico{BRANCO} comia\\Nna Inglaterra do\\Nséculo quatorze?"
    ]
    for ini, fim, texto in legendas():
        linhas.append(f"Dialogue: 0,{ass_tempo(ini)},{ass_tempo(fim)},Fala,,0,0,0,,{texto}")
    destino.write_text(cabecalho + "\n".join(linhas) + "\n")


def corpo(destino: Path) -> None:
    duracao = FIM - INICIO
    grafo = (
        "[0:v]split[a][b];"
        "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:5,eq=brightness=-0.5:saturation=0.8[fundo];"
        "[b]scale=-2:810,crop=1080:810[faixa];"
        "[fundo][faixa]overlay=(W-w)/2:(H-h)/2-120,fps=30,format=yuv420p[v]"
    )
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-y", "-ss", str(INICIO), "-t", f"{duracao:.2f}",
         "-i", str(LONGO / "renders" / "final.mp4"), "-filter_complex", grafo, "-map", "[v]", "-map", "0:a",
         "-af", f"afade=t=in:d=0.12,afade=t=out:st={duracao - FADE_SAIDA_S:.2f}:d={FADE_SAIDA_S}",
         "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-ar", "48000", "-ac", "2",
         str(destino)],
        check=True,
    )


def juntar(abertura: Path, corpo_mp4: Path, ass: Path, destino: Path) -> None:
    grafo = (
        "[0:v]scale=in_range=auto:out_range=tv,format=yuv420p,setsar=1,fps=30[v0];"
        "[1:v]scale=in_range=auto:out_range=tv,format=yuv420p,setsar=1,fps=30[v1];"
        "[v0][0:a][v1][1:a]concat=n=2:v=1:a=1[v][a];"
        f"[v]subtitles={ass.name}:fontsdir=/usr/share/fonts/opentype/inter[vs]"
    )
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(abertura), "-i", str(corpo_mp4),
         "-filter_complex", grafo, "-map", "[vs]", "-map", "[a]", "-c:v", "libx264", "-crf", "18",
         "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", str(destino)],
        check=True, cwd=PASTA,
    )


def main() -> None:
    ass = PASTA / "legenda.ass"
    escrever_ass(ass)
    parcial = PASTA / "corpo-vertical.mp4"
    corpo(parcial)
    juntar(PASTA / "abertura.mp4", parcial, ass, PASTA / "short-comida-pt.mp4")
    print(re.sub(r"\s+", " ", f"pronto: {PASTA / 'short-comida-pt.mp4'}"))


if __name__ == "__main__":
    main()
