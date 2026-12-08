"""Monta um Short cortado do longo: abertura (personagem do kit) + trecho do longo em vertical, com legenda,
+ fecho (o mesmo personagem chamando para o canal). Molde de idade-media-short-doenca/montar.py.

Uso (raiz do auto-play): python3 -I data/episodes/idade-media-ter-20-anos/montar_short.py data/episodes/idade-media-short-X

Entradas, na pasta do Short: corte.json (longo, inicio, fim, textos da tela, saida), content.voz.json (tempos da abertura e
do fecho) e personagem.mp4 (vp short juntar). O final.mp4 e o captions.srt do longo são só leitura (gate 4 aprovado).
Saída: <saida> e legenda.ass na pasta do Short. Cópia para Roma (2026-12-02): fonte renders/preview.mp4 (720p), porque o final espera o gate 3.
"""

import json
import subprocess
import sys
from pathlib import Path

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


def cores(texto: str) -> str:
    return texto.replace("{A}", AMARELO).replace("{B}", BRANCO)


def legendas(longo: Path, inicio: float, fim: float, abertura: float) -> list[tuple[float, float, str]]:
    saida = []
    for bloco in (longo / "captions.srt").read_text(encoding="utf-8").strip().split("\n\n"):
        linhas = bloco.split("\n")
        ini, fim_b = (segundos(x) for x in linhas[1].split(" --> "))
        if fim_b > inicio + 0.05 and ini < fim - 0.05:
            texto = " ".join(linhas[2:]).strip()
            saida.append((max(ini, inicio) - inicio + abertura, min(fim_b, fim) - inicio + abertura, texto))
    juntas: list[tuple[float, float, str]] = []
    pendente: tuple[float, str] | None = None
    for ini, fim_b, texto in saida:  # bloco de menos de 0,5 s não dá para ler: entra no seguinte
        if pendente:
            ini, texto, pendente = pendente[0], f"{pendente[1]} {texto}", None
        if fim_b - ini < 0.5:
            pendente = (ini, texto)
        else:
            juntas.append((ini, fim_b, texto))
    return juntas


def escrever_ass(destino: Path, corte: dict, longo: Path, abertura: float, fecho: float, dividida: bool) -> None:
    # na tela dividida tudo fica na metade de cima: a legenda logo abaixo da faixa (que vai de 176 a 784) e a
    # pergunta menor, acima da cabeça do personagem
    fala_y, perg_y, perg_px = (800, 50, 64) if dividida else (1330, 330, 92)
    cabecalho = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n"
        "[V4+ Styles]\n"
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,"
        "Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,"
        "MarginV,Encoding\n"
        "Style: Fala,Inter SemiBold,62,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,5,1,8,"
        f"90,90,{fala_y},1\n"
        f"Style: Pergunta,Inter ExtraBold,{perg_px},&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,6,1,8,"
        f"70,70,{perg_y},1\n\n"
        "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    )
    inicio, fim = corte["inicio"], corte["fim"]
    linhas = [f"Dialogue: 0,{ass_tempo(0)},{ass_tempo(abertura - 0.1)},Pergunta,,0,0,0,,{cores(corte['pergunta_tela'])}"]
    for ini, fim_l, texto in legendas(longo, inicio, fim, abertura):
        linhas.append(f"Dialogue: 0,{ass_tempo(ini)},{ass_tempo(fim_l)},Fala,,0,0,0,,{texto}")
    fim_corpo = abertura + fim - inicio
    linhas.append(f"Dialogue: 0,{ass_tempo(fim_corpo + 0.1)},{ass_tempo(fim_corpo + fecho)},Pergunta,,0,0,0,,"
                  f"{cores(corte['fecho_tela'])}")
    destino.write_text(cabecalho + "\n".join(linhas) + "\n", encoding="utf-8")


def corpo(destino: Path, longo: Path, inicio: float, fim: float, dividida: bool) -> None:
    duracao = fim - inicio
    if dividida:  # metade de cima (1080×960): faixa 16:9 sobre o fundo desfocado, como no vazio-de-ter-tudo
        grafo = (
            "[0:v]split[a][b];"
            "[a]scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960,boxblur=40:5,"
            "eq=brightness=-0.35:saturation=0.8[fundo];"
            "[b]scale=1080:608[faixa];"
            "[fundo][faixa]overlay=0:176,fps=30,format=yuv420p[v]"
        )
    else:
        grafo = (
            "[0:v]split[a][b];"
            "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:5,"
            "eq=brightness=-0.5:saturation=0.8[fundo];"
            "[b]crop=iw:ih*0.86:0:0,scale=1080:-2[faixa];"  # tira a legenda queimada da prévia (89–93% da altura)
            "[fundo][faixa]overlay=(W-w)/2:(H-h)/2-120,fps=30,format=yuv420p[v]"
        )
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-loglevel", "error", "-y", "-ss", str(inicio), "-t", f"{duracao:.2f}",
         "-i", str(longo / "renders" / "preview.mp4"), "-filter_complex", grafo, "-map", "[v]", "-map", "0:a",
         "-af", f"afade=t=in:d=0.12,afade=t=out:st={duracao - FADE_SAIDA_S:.2f}:d={FADE_SAIDA_S}",
         "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-ar", "48000", "-ac", "2",
         str(destino)],
        check=True,
    )


def juntar(pasta: Path, ass: Path, abertura: float, total: float, destino: Path, satisfatorio: str | None) -> None:
    norma = "scale=in_range=auto:out_range=tv,format=yuv420p,setsar=1,fps=30"
    # na dividida, o personagem na metade de cima, com a cabeça abaixo da pergunta (topo da cabeça ~860 px no quadro)
    cast = norma + (",crop=1080:960:0:560" if satisfatorio else "")
    som = "aformat=sample_rates=48000:channel_layouts=stereo"
    grafo = (
        f"[0:v]trim=0:{abertura},setpts=PTS-STARTPTS,{cast}[v0];"
        f"[0:a]atrim=0:{abertura},asetpts=PTS-STARTPTS,{som}[a0];"
        f"[1:v]{norma}[v1];[1:a]{som}[a1];"
        f"[0:v]trim=start={abertura},setpts=PTS-STARTPTS,{cast}[v2];"
        f"[0:a]atrim=start={abertura},asetpts=PTS-STARTPTS,{som}[a2];"
        "[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[topo][a];"
    )
    entradas = ["-i", "personagem.mp4", "-i", "corpo-vertical.mp4"]
    if satisfatorio:  # vídeo satisfatório mudo na metade de baixo, do começo ao fim (em laço se for curto)
        entradas += ["-stream_loop", "-1", "-i", satisfatorio]
        grafo += (f"[2:v]{norma},crop=1080:960:0:480,trim=0:{total:.3f},setpts=PTS-STARTPTS[baixo];"
                  "[topo][baixo]vstack[tela];")
    else:
        grafo += "[topo]null[tela];"
    grafo += f"[tela]subtitles={ass.name}:fontsdir=/usr/share/fonts/opentype/inter[vs]"
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-loglevel", "error", "-y", *entradas,
         "-filter_complex", grafo, "-map", "[vs]", "-map", "[a]", "-t", f"{total:.3f}", "-c:v", "libx264",
         "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", destino.name],
        check=True, cwd=pasta,
    )


def main() -> int:
    pasta = Path(sys.argv[1]).resolve()
    corte = json.loads((pasta / "corte.json").read_text(encoding="utf-8"))
    longo = pasta.parent / corte["longo"]
    cenas = {c["id"]: c["durationSec"] for c in json.loads((pasta / "content.voz.json").read_text())["scenes"]}
    abertura, fecho = cenas["abertura"], cenas["fecho"]
    satisfatorio = corte.get("satisfatorio")  # caminho relativo à pasta do Short; ausente = tela inteira
    ass = pasta / "legenda.ass"
    escrever_ass(ass, corte, longo, abertura, fecho, bool(satisfatorio))
    corpo(pasta / "corpo-vertical.mp4", longo, corte["inicio"], corte["fim"], bool(satisfatorio))
    total = abertura + corte["fim"] - corte["inicio"] + fecho
    juntar(pasta, ass, abertura, total, pasta / corte["saida"], satisfatorio)
    print(f"pronto: {pasta / corte['saida']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
