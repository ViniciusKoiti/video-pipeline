"""Monta um Short cortado do academia-dinheiro-pt: abertura (a capivara em cena, Antonio em off pergunta) + cenas do
longo + fecho (a capivara de novo, Antonio chama para o canal), tudo em 16:9 numa faixa no meio do quadro vertical.

Por que a faixa: os fundos do longo têm 1024x572 e o painel de número fica no canto esquerdo e a fonte no direito; um
recorte central 9:16 cortaria os dois e ampliaria demais o desenho.

Entradas: corte.json (cenas, textos de tela, algarismos, saída), personagem.mp4 (`vp short juntar`; abertura e fecho em
sequência, 1920x1080), content.pt.voz.json (duração das duas cenas) e, do longo (só leitura): renders/final.mp4 aprovado
no gate 4, episode.json (início e duração das cenas) e captions.srt (o final 16:9 sai sem legenda queimada).
Saída: o MP4 de corte.json e legenda.ass nesta pasta. Rode com `python3 -I montar.py`.
"""

import json
import re
import subprocess
from pathlib import Path

PASTA = Path(__file__).resolve().parent
CORTE = json.loads((PASTA / "corte.json").read_text())
LONGO = PASTA.parent / CORTE["longo"]
CENAS_LONGO = {c["id"]: c for c in json.loads((LONGO / "episode.json").read_text())["scenes"]}
PRIMEIRA, ULTIMA = CENAS_LONGO[CORTE["cenas"][0]], CENAS_LONGO[CORTE["cenas"][-1]]
INICIO = PRIMEIRA["start_ms"] / 1000 - 0.15
FIM = (ULTIMA["start_ms"] + ULTIMA["duration_ms"]) / 1000 + 0.05
CENAS = {c["id"]: c["durationSec"] for c in json.loads((PASTA / "content.pt.voz.json").read_text())["scenes"]}
ABERTURA_S = CENAS["abertura"]
FECHO_S = CENAS["fecho"]
FADE_S = 0.3
FAIXA_H = 608  # 1920x1080 reduzido para 1080 de largura
FAIXA_Y = (1920 - FAIXA_H) // 2 - 120
CORES = {"A": r"{\c&H3DB3F2&}", "B": r"{\c&HFFFFFF&}"}  # A = #f2b33d em BGR, o amarelo da camisa da capivara
MAX_CHARS = 40
ALVO_LUFS = -14.0
TETO_DBTP = -1.5


def ass_tempo(s: float) -> str:
    h, resto = divmod(max(s, 0.0), 3600)
    m, resto = divmod(resto, 60)
    return f"{int(h)}:{int(m):02d}:{resto:05.2f}"


def srt_segundos(t: str) -> float:
    h, m, s = t.strip().replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def entradas_srt() -> list[tuple[float, float, str]]:
    saida = []
    for bloco in re.split(r"\n\s*\n", (LONGO / "captions.srt").read_text().strip()):
        linhas = bloco.splitlines()
        ini, fim = (srt_segundos(x) for x in linhas[1].split("-->"))
        if ini >= INICIO - 0.01 and fim <= FIM + 0.3:
            saida.append((ini, min(fim, FIM), " ".join(linhas[2:]).strip()))
    return saida


def frases(entradas: list[tuple[float, float, str]]) -> list[tuple[float, float, str]]:
    """Junta as entradas da legenda do longo até o fim da frase, para um número dito em duas entradas virar um só."""
    saida, atual = [], None
    for ini, fim, texto in entradas:
        atual = (ini, fim, texto) if atual is None else (atual[0], fim, f"{atual[2]} {texto}")
        if texto.rstrip().endswith((".", "?", "!")):
            saida.append(atual)
            atual = None
    if atual:
        saida.append(atual)
    return saida


def partes(texto: str) -> list[str]:
    """Quebra uma frase em pedaços de até MAX_CHARS, em fronteira de palavra, sem palavra solta no fim."""
    saida, atual = [], ""
    for p in texto.split():
        if atual and len(atual) + 1 + len(p) > MAX_CHARS:
            saida.append(atual)
            atual = p
        else:
            atual = f"{atual} {p}".strip()
    if atual:
        saida.append(atual)
    if len(saida) > 1 and len(saida[-1]) < 12:
        saida[-2:] = [f"{saida[-2]} {saida[-1]}"]
    return saida


def legendas() -> list[tuple[float, float, str]]:
    saida = []
    for ini, fim, texto in frases(entradas_srt()):
        for de, para in CORTE["algarismos"]:
            texto = texto.replace(de, para)
        pedacos = partes(texto)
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
    margem_fala = FAIXA_Y + FAIXA_H + 50
    cabecalho = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n"
        "[V4+ Styles]\n"
        "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,"
        "Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,"
        "MarginV,Encoding\n"
        f"Style: Fala,Inter SemiBold,62,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,5,1,8,"
        f"90,90,{margem_fala},1\n"
        "Style: Pergunta,Inter ExtraBold,84,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,6,1,8,"
        "70,70,230,1\n\n"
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


def ffmpeg(*args: str, cwd: Path = PASTA) -> subprocess.CompletedProcess:
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], check=True, cwd=cwd,
                          capture_output=True, text=True)


def lufs(arquivo: Path) -> float:
    """Loudness integrada (EBU R128) da trilha de áudio, como o ebur128 do ffmpeg mede."""
    log = ffmpeg("-i", str(arquivo), "-map", "0:a", "-af", "ebur128=framelog=quiet", "-f", "null", "-").stderr
    return float(re.findall(r"I:\s+(-?\d+(?:\.\d+)?) LUFS", log)[-1])


def corpo(destino: Path) -> None:
    duracao = FIM - INICIO
    ffmpeg("-loglevel", "error", "-y", "-ss", f"{INICIO:.3f}", "-t", f"{duracao:.3f}",
           "-i", str(LONGO / "renders" / "final.mp4"),
           "-vf", "fps=30,format=yuv420p,setsar=1",
           "-af", f"afade=t=in:d=0.15,afade=t=out:st={duracao - FADE_S:.3f}:d={FADE_S}",
           "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2",
           str(destino))


def horizontal(personagem: Path, corpo_mov: Path, destino: Path) -> None:
    """Abertura + corpo + fecho em 16:9, com a voz da capivara no nível do corpo."""
    ganho = lufs(corpo_mov) - lufs(personagem)
    norma = "scale=1920:1080,format=yuv420p,setsar=1,fps=30"
    som = "aformat=sample_rates=48000:channel_layouts=stereo"
    grafo = (
        f"[0:v]trim=0:{ABERTURA_S},setpts=PTS-STARTPTS,{norma}[v0];"
        f"[0:a]atrim=0:{ABERTURA_S},asetpts=PTS-STARTPTS,volume={ganho:.2f}dB,{som}[a0];"
        f"[1:v]{norma}[v1];[1:a]{som}[a1];"
        f"[0:v]trim=start={ABERTURA_S},setpts=PTS-STARTPTS,{norma}[v2];"
        f"[0:a]atrim=start={ABERTURA_S},asetpts=PTS-STARTPTS,volume={ganho:.2f}dB,{som}[a2];"
        "[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a]"
    )
    ffmpeg("-loglevel", "error", "-y", "-i", str(personagem), "-i", str(corpo_mov), "-filter_complex", grafo,
           "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
           "-c:a", "pcm_s16le", str(destino))


def vertical(horizontal_mov: Path, ass: Path, destino: Path) -> None:
    """Faixa 16:9 no meio, fundo desfocado do mesmo quadro, legenda; áudio normalizado em duas passadas."""
    medida = ffmpeg("-i", str(horizontal_mov), "-map", "0:a",
                    "-af", f"loudnorm=I={ALVO_LUFS}:TP={TETO_DBTP}:LRA=11:print_format=json", "-f", "null", "-").stderr
    m = json.loads(medida[medida.rindex("{"):medida.rindex("}") + 1])
    loudnorm = (f"loudnorm=I={ALVO_LUFS}:TP={TETO_DBTP}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:"
                "linear=true")
    grafo = (
        "[0:v]split[a][b];"
        "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:5,"
        "eq=brightness=-0.35:saturation=0.8[fundo];"
        f"[b]scale=1080:{FAIXA_H}[faixa];"
        f"[fundo][faixa]overlay=0:{FAIXA_Y},format=yuv420p,"
        f"subtitles={ass.name}:fontsdir=/usr/share/fonts/opentype/inter[v]"
    )
    ffmpeg("-loglevel", "error", "-y", "-i", str(horizontal_mov), "-filter_complex", grafo,
           "-map", "[v]", "-map", "0:a", "-af", f"{loudnorm},aresample=48000",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(destino))


def main() -> None:
    ass = PASTA / "legenda.ass"
    escrever_ass(ass)
    corpo_mov = PASTA / "corpo.mov"
    corpo(corpo_mov)
    horizontal_mov = PASTA / "horizontal.mov"
    horizontal(PASTA / "personagem.mp4", corpo_mov, horizontal_mov)
    saida = PASTA / CORTE["saida"]
    vertical(horizontal_mov, ass, saida)
    print(f"pronto: {saida} ({lufs(saida):.1f} LUFS no ebur128)")


if __name__ == "__main__":
    main()
