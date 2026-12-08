"""Monta o Short do camelo: abertura (personagem do kit) + trecho da S07 do longo (o camelo) em vertical, com legenda,
+ fecho (o mesmo personagem chamando para o canal).

Entradas: personagem.mp4 (vp short juntar; abertura e fecho em sequência) e o final.mp4 do nietzsche-solo-leveling-sistema (aprovado no gate 4 do longo;
só leitura). Saída: short-camelo-pt.mp4 e legenda.ass nesta pasta. Rode com `python3 -I montar.py`.
"""

import json
import re
import subprocess
from pathlib import Path

PASTA = Path(__file__).resolve().parent
LONGO = PASTA.parent / "nietzsche-solo-leveling-sistema"
INICIO, FIM = 195.32, 222.65  # frases da S07 no captions.srt do longo: de "Zaratustra descreve" a "primeira etapa."
CENAS = {c["id"]: c["durationSec"] for c in json.loads((PASTA / "content.voz.json").read_text())["scenes"]}
ABERTURA_S = CENAS["abertura"]
FECHO_S = CENAS["fecho"]
CACADOR_S = 3.2  # a pergunta do Jin-woo acaba em 2,9 s da fala do fecho
AVATAR_DE = 5.0  # a chamada recomeça em 5,1 s; a cena do avatar começa aqui no render do kit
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
        "90,90,1250,1\n"
        "Style: Pergunta,Inter ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,6,1,8,"
        "70,70,330,1\n\n"
        "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    )
    linhas = []  # pergunta e fecho têm o texto na própria cena do kit
    for ini, fim, texto in legendas():
        linhas.append(f"Dialogue: 0,{ass_tempo(ini)},{ass_tempo(fim)},Fala,,0,0,0,,{texto}")
    destino.write_text(cabecalho + "\n".join(linhas) + "\n")


def corpo(destino: Path) -> None:
    duracao = FIM - INICIO
    grafo = (
        "[0:v]split[a][b];"
        "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:5,eq=brightness=-0.5:saturation=0.8[fundo];"
        "[b]scale=1080:-2[faixa];"  # quadro inteiro: o cartão de citação não pode perder as laterais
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
    """Abertura + corpo + fecho em dois tempos (caçador, depois o avatar), sem a pausa de ~2 s do meio da fala."""
    norma = "scale=in_range=auto:out_range=tv,format=yuv420p,setsar=1,fps=30"
    som = "aformat=sample_rates=48000:channel_layouts=stereo"
    cortes = [(0, ABERTURA_S), None, (ABERTURA_S, ABERTURA_S + CACADOR_S), (ABERTURA_S + AVATAR_DE, ABERTURA_S + FECHO_S)]
    partes, rotulos = [], ""
    for i, corte in enumerate(cortes):
        if corte is None:
            partes.append(f"[1:v]{norma}[v{i}];[1:a]{som}[a{i}];")
        else:
            ini, fim = corte
            partes.append(
                f"[0:v]trim={ini}:{fim},setpts=PTS-STARTPTS,{norma}[v{i}];"
                f"[0:a]atrim={ini}:{fim},asetpts=PTS-STARTPTS,{som},afade=t=in:d=0.03,afade=t=out:st={fim - ini - 0.03:.2f}:d=0.03[a{i}];"
            )
        rotulos += f"[v{i}][a{i}]"
    grafo = "".join(partes) + f"{rotulos}concat=n={len(cortes)}:v=1:a=1[v][a];" + (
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
    juntar(PASTA / "personagem.mp4", parcial, ass, PASTA / "short-camelo-pt.mp4")
    print(re.sub(r"\s+", " ", f"pronto: {PASTA / 'short-camelo-pt.mp4'}"))


if __name__ == "__main__":
    main()
