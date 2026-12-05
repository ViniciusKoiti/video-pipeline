"""Monta um Short cortado do aquario-brasil-pt: abertura (personagem do kit pergunta) + cenas do longo em vertical,
com legenda por trecho, + fecho (o mesmo personagem chama para o canal).

Entradas: corte.json (cenas, textos de tela, saída), personagem.mp4 (vp short juntar; abertura e fecho em sequência),
o final.mp4 do longo (aprovado no gate 4; só leitura), o scenes.json dele e o timing.json da montagem do longo.
Saída: o MP4 de corte.json e legenda.ass nesta pasta. Rode com `python3 -I montar.py`.
"""

import json
import re
import subprocess
from pathlib import Path

PASTA = Path(__file__).resolve().parent
LONGO = PASTA.parent / "aquario-brasil-pt"
TIMING = Path.home() / "projetos/motion-kit-aquario/examples/aquarium-v3/timing.json"
CORTE = json.loads((PASTA / "corte.json").read_text())
TEMPOS = {c["id"]: c for c in json.loads(TIMING.read_text())["scenes"]}
FALAS = {c["id"]: c["narration"] for c in json.loads((LONGO / "scenes.json").read_text())["scenes"]}
INICIO = TEMPOS[CORTE["cenas"][0]]["startS"] - 0.15
FIM = TEMPOS[CORTE["cenas"][-1]]["startS"] + TEMPOS[CORTE["cenas"][-1]]["durS"] + 0.25
CENAS = {c["id"]: c["durationSec"] for c in json.loads((PASTA / "content.voz.json").read_text())["scenes"]}
ABERTURA_S = CENAS["abertura"]
FECHO_S = CENAS["fecho"]
FADE_SAIDA_S = 0.3
CORES = {"A": r"{\c&H2B39C0&}", "B": r"{\c&HFFFFFF&}"}  # A = #c0392b em BGR
MAX_CHARS = 42
# A legenda mostra em algarismos o que a narração escreve por extenso (os mesmos valores dos cartões do longo).
ALGARISMOS = (
    ("duzentos e quarenta e nove", "249"), ("trinta e cinco", "35"), ("trinta e dois por cento", "32%"),
    ("trinta anos", "30 anos"), ("trinta dias", "30 dias"), ("cento e oitenta", "180"),
    ("cinquenta a cem por cento", "50% a 100%"), ("cinco por cento", "5%"), ("primeiro de agosto", "1º de agosto"),
)


def ass_tempo(s: float) -> str:
    h, resto = divmod(s, 3600)
    m, resto = divmod(resto, 60)
    return f"{int(h)}:{int(m):02d}:{resto:05.2f}"


def partes(texto: str) -> list[str]:
    """Quebra um trecho longo em pedaços de até MAX_CHARS, em fronteira de palavra."""
    palavras, saida, atual = texto.split(), [], ""
    for p in palavras:
        if atual and len(atual) + 1 + len(p) > MAX_CHARS:
            saida.append(atual)
            atual = p
        else:
            atual = f"{atual} {p}".strip()
    if atual:
        saida.append(atual)
    if len(saida) > 1 and len(saida[-1]) < 12:  # não deixar uma palavra solta no fim
        saida[-2:] = [f"{saida[-2]} {saida[-1]}"]
    return saida


def legendas() -> list[tuple[float, float, str]]:
    saida = []
    for cid in CORTE["cenas"]:
        cena = TEMPOS[cid]
        fala = re.sub(r"\s+", " ", FALAS[cid].replace("<short pause>", " ")).strip()
        pos = []
        for plano in cena["shots"]:
            i = fala.find(plano["anchor"], pos[-1] if pos else 0)
            if i < 0:
                raise SystemExit(f"âncora não achada em {cid}: {plano['anchor']}")
            pos.append(i)
        pos[0] = 0
        for n, plano in enumerate(cena["shots"]):
            trecho = fala[pos[n]: pos[n + 1] if n + 1 < len(pos) else len(fala)].strip()
            ini = cena["startS"] + plano["startS"]
            fim = cena["startS"] + (cena["shots"][n + 1]["startS"] if n + 1 < len(pos) else cena["durS"])
            for de, para in ALGARISMOS:
                trecho = trecho.replace(de, para)
            pedacos = partes(trecho)
            total = sum(len(p) for p in pedacos)
            t = ini
            for p in pedacos:
                d = (fim - ini) * len(p) / total
                saida.append((t - INICIO + ABERTURA_S, t + d - INICIO + ABERTURA_S - 0.03, p))
                t += d
    return saida


def tela(texto: str) -> str:
    return texto.replace("{A}", CORES["A"]).replace("{B}", CORES["B"])


def escrever_ass(destino: Path) -> None:
    cabecalho = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n"
        "[V4+ Styles]\n"
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,"
        "Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,"
        "MarginV,Encoding\n"
        "Style: Fala,Inter SemiBold,62,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,5,1,8,"
        "90,90,1290,1\n"
        "Style: Pergunta,Inter ExtraBold,84,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,6,1,8,"
        "70,70,330,1\n\n"
        "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"
    )
    linhas = [f"Dialogue: 0,{ass_tempo(0)},{ass_tempo(ABERTURA_S - 0.1)},Pergunta,,0,0,0,,{tela(CORTE['pergunta'])}"]
    for ini, fim, texto in legendas():
        linhas.append(f"Dialogue: 0,{ass_tempo(ini)},{ass_tempo(fim)},Fala,,0,0,0,,{texto}")
    fim_corpo = ABERTURA_S + FIM - INICIO
    linhas.append(
        f"Dialogue: 0,{ass_tempo(fim_corpo + 0.1)},{ass_tempo(fim_corpo + FECHO_S)},Pergunta,,0,0,0,,{tela(CORTE['fecho'])}"
    )
    destino.write_text(cabecalho + "\n".join(linhas) + "\n")


def corpo(destino: Path) -> None:
    duracao = FIM - INICIO
    grafo = (
        "[0:v]split[a][b];"
        "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:5,"
        "eq=brightness=-0.5:saturation=0.8[fundo];"
        "[b]crop=1080:720[faixa];"  # sem ampliar: os cartões do longo ocupam 76% da largura e cabem em 84%
        "[fundo][faixa]overlay=(W-w)/2:(H-h)/2-120,fps=30,format=yuv420p[v]"
    )
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-loglevel", "error", "-y", "-ss", f"{INICIO:.2f}", "-t", f"{duracao:.2f}",
         "-i", str(LONGO / "renders" / "final.mp4"), "-filter_complex", grafo, "-map", "[v]", "-map", "0:a",
         "-af", f"afade=t=in:d=0.1,afade=t=out:st={duracao - FADE_SAIDA_S:.2f}:d={FADE_SAIDA_S}",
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
        ["ffmpeg", "-hide_banner", "-nostats", "-loglevel", "error", "-y", "-i", str(personagem), "-i", str(corpo_mp4),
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
    juntar(PASTA / "personagem.mp4", parcial, ass, PASTA / CORTE["saida"])
    print(f"pronto: {PASTA / CORTE['saida']}")


if __name__ == "__main__":
    main()
