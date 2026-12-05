"""Monta o Short da doença: abertura (personagem do kit) + trecho S46-S48 do longo em vertical, com legenda,
+ fecho (o mesmo personagem chamando para o canal).

Entradas: personagem.mp4 (vp short juntar; abertura e fecho em sequência) e o final.mp4 do idade-media-ser-rico (aprovado no gate 4 do longo;
só leitura). Saída: short-doenca-pt.mp4 e legenda.ass nesta pasta. Rode com `python3 -I montar.py`.
"""

import json
import re
import subprocess
from pathlib import Path

PASTA = Path(__file__).resolve().parent
LONGO = PASTA.parent / "idade-media-ser-rico"
INICIO, FIM = 447.56, 484.32  # S46 começa e S48 termina no episode.json do longo
CENAS = {c["id"]: c["durationSec"] for c in json.loads((PASTA / "content.voz.json").read_text())["scenes"]}
ABERTURA_S = CENAS["abertura"]
FECHO_S = CENAS["fecho"]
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
        f"O que um rico fazia\\Nquando ficava doente\\Nna {AMARELO}Idade Média{BRANCO}?",
    ]
    for ini, fim, texto in legendas():
        linhas.append(f"Dialogue: 0,{ass_tempo(ini)},{ass_tempo(fim)},Fala,,0,0,0,,{texto}")
    fim_corpo = ABERTURA_S + FIM - INICIO
    linhas.append(
        f"Dialogue: 0,{ass_tempo(fim_corpo + 0.1)},{ass_tempo(fim_corpo + FECHO_S)},Pergunta,,0,0,0,,"
        f"O dia inteiro\\Nestá no {AMARELO}canal{BRANCO}"
    )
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


def juntar(personagem: Path, corpo_mp4: Path, ass: Path, destino: Path) -> None:
    norma = "scale=in_range=auto:out_range=tv,format=yuv420p,setsar=1,fps=30"
    som = "aformat=sample_rates=48000:channel_layouts=stereo"
    grafo = (
        f"[0:v]trim=0:{ABERTURA_S},setpts=PTS-STARTPTS,{norma}[v0];"
        f"[0:a]atrim=0:{ABERTURA_S},asetpts=PTS-STARTPTS,{som}[a0];"
        f"[1:v]{norma}[v1];[1:a]{som}[a1];"
        f"[0:v]trim=start={ABERTURA_S},setpts=PTS-STARTPTS,{norma}[v2];"
        f"[0:a]atrim=start={ABERTURA_S},asetpts=PTS-STARTPTS,{som}[a2];"
        "[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a];"
        f"[v]subtitles={ass.name}:fontsdir=/usr/share/fonts/opentype/inter[vs]"
    )
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(personagem), "-i", str(corpo_mp4),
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
    juntar(PASTA / "personagem.mp4", parcial, ass, PASTA / "short-doenca-pt.mp4")
    print(re.sub(r"\s+", " ", f"pronto: {PASTA / 'short-doenca-pt.mp4'}"))


if __name__ == "__main__":
    main()
