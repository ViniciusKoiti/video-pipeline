"""Montagem final do Short: voz no ritmo do `vp short ritmo`, trilha baixa, legenda em blocos e rodapé.

Na raiz do auto-play, com a versão (pasta em `saida/`) como primeiro argumento:

  .venv/bin/python data/episodes/motion/nomear-o-que-sente-eu-pt/montar_final.py v1 ass
  .venv/bin/python data/episodes/motion/nomear-o-que-sente-eu-pt/montar_final.py v1 quadros mudo.mp4 1.0,9.5
  .venv/bin/python data/episodes/motion/nomear-o-que-sente-eu-pt/montar_final.py v1 render mudo.mp4 v1.mp4

Lê `saida/<versão>/tempos-final.json` e `narracao-final.wav` (do `vp short ritmo`). Só ferramenta deste vídeo:
o `vp short juntar` não mistura música nem queima legenda. Segue `docs/forma-do-short.md` (itens 4 a 7 e 9) e
os níveis da trilha do vídeo longo (`app/render/audio_graph.py`: fundo a −24 dB, com ducking pela voz).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TRILHA = AQUI / "assets" / "ytal-spirit-of-fire.mp3"
TRILHA_DE = 10.0  # de onde a faixa começa, em segundos: os primeiros 8 s dela são quase silêncio
RODAPE = "EXEMPLO DIDÁTICO · NÃO É ORIENTAÇÃO DE SAÚDE"
AMARELO, BRANCO, BORDA = "&H0000E6FF&", "&H00FFFFFF&", "&H00101010&"
# a legenda inteira e o rodapé terminam acima de y=1420 e longe dos 140 px da direita (forma, item 6)
Y_LEGENDA, Y_RODAPE = 1300, 1410
X_CENTRO = 500  # o meio da área segura (60 px à esquerda, 140 à direita)
LETRAS = 16  # teto de letras de um bloco, para caber nos 880 px da área segura
CAUDA = 0.4  # imagem depois da última palavra: no máximo 0,5 s (forma, item 9)
GANHO_TRILHA_DB = -24.0
DUCKING = "sidechaincompress=threshold=0.02:ratio=8:attack=20:release=500"


def palavras(pasta: Path) -> list[dict]:
    tempos = json.loads((pasta / "tempos-final.json").read_text(encoding="utf-8"))
    return [p for cena in tempos["cenas"] for p in cena["palavras"]]


def seg(t: float) -> str:
    h, resto = divmod(max(t, 0), 3600)
    m, s = divmod(resto, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def blocos(pal: list[dict]) -> list[list[int]]:
    """Blocos de até 3 palavras e `LETRAS` letras; pontuação fecha o bloco (forma, item 5)."""
    saida: list[list[int]] = []
    atual: list[int] = []
    for i, p in enumerate(pal):
        if atual and len(" ".join(limpa(pal[j]["text"]) for j in [*atual, i])) > LETRAS:
            saida.append(atual)
            atual = []
        atual.append(i)
        if len(atual) == 3 or re.search(r"[.,:;?!]$", p["text"]):
            saida.append(atual)
            atual = []
    return saida + ([atual] if atual else [])


def limpa(texto: str) -> str:
    return re.sub(r"[.,:;!]$", "", texto).upper()


def ass(pasta: Path) -> Path:
    pal = palavras(pasta)
    ev = []
    for bloco in blocos(pal):
        for k, i in enumerate(bloco):
            ini = pal[i]["start_ms"] / 1000
            fim_fala = pal[i]["end_ms"] / 1000 + 0.15
            prox = pal[i + 1]["start_ms"] / 1000 if i + 1 < len(pal) else fim_fala
            fim = prox if k + 1 < len(bloco) else min(prox, max(fim_fala, ini + 0.25))
            texto = " ".join(
                f"{{\\c{AMARELO}}}{limpa(pal[j]['text'])}{{\\c{BRANCO}}}" if j == i else limpa(pal[j]["text"])
                for j in bloco
            )
            ev.append(
                f"Dialogue: 0,{seg(ini)},{seg(fim)},L,,0,0,0,,{{\\an5\\pos({X_CENTRO},{Y_LEGENDA})}}{texto}"
            )
    duracao = pal[-1]["end_ms"] / 1000 + CAUDA
    ev.append(f"Dialogue: 0,{seg(0)},{seg(duracao)},F,,0,0,0,,{{\\an2\\pos({X_CENTRO},{Y_RODAPE})}}{RODAPE}")
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,\
Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,\
MarginV,Encoding
Style: L,Inter Black,80,{BRANCO},&H000000FF&,{BORDA},&H00000000&,0,0,0,0,100,100,0,0,1,9,0,5,60,140,10,1
Style: F,Inter ExtraBold,28,{BRANCO},&H000000FF&,{BORDA},&H00000000&,0,0,0,0,100,100,1,0,1,4,0,2,60,140,10,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    arquivo = pasta / "legenda.ass"
    arquivo.write_text(cab + "\n".join(ev) + "\n", encoding="utf-8")
    n = len(pal)
    fala = (pal[-1]["end_ms"] - pal[0]["start_ms"]) / 1000
    print(f"{len(ev)} eventos; {n} palavras em {fala:.1f} s = {n / fala:.2f} palavras por segundo")
    return arquivo


def quadros(pasta: Path, mudo: str, instantes: str) -> None:
    """Quadros do vídeo mudo com a legenda queimada, para conferir sobreposição antes da montagem."""
    legenda = ass(pasta)
    for t in instantes.split(","):
        saida = pasta / f"quadro-{float(t):05.2f}.jpg"
        filtro = f"ass={legenda},scale=540:960"
        comando = ["ffmpeg", "-loglevel", "error", "-y", "-ss", t, "-copyts", "-i", mudo, "-vf", filtro]
        subprocess.run([*comando, "-frames:v", "1", "-q:v", "3", str(saida)], check=True)
        print(saida)


def mistura(pasta: Path, fim: float) -> tuple[list[str], str]:
    """Entradas e grafo: a voz, a trilha baixa por baixo dela com ducking, cortada no fim do vídeo."""
    entradas = ["-i", str(pasta / "narracao-final.wav"), "-ss", f"{TRILHA_DE}", "-i", str(TRILHA)]
    fmt = "aformat=sample_rates=48000:channel_layouts=stereo"
    grafo = (
        f"[1:a]{fmt},apad,atrim=0:{fim:.3f},asplit=2[voz][chave];"
        f"[2:a]{fmt},atrim=0:{fim:.3f},volume={GANHO_TRILHA_DB}dB,afade=t=in:st=0:d=0.6,"
        f"afade=t=out:st={fim - 0.35:.3f}:d=0.35[fundo];"
        f"[fundo][chave]{DUCKING}[baixo];[voz][baixo]amix=inputs=2:normalize=0:duration=first"
    )
    return entradas, grafo


def render(pasta: Path, mudo: str, nome: str) -> None:
    legenda = ass(pasta)
    fim = palavras(pasta)[-1]["end_ms"] / 1000 + CAUDA
    entradas, grafo = mistura(pasta, fim)
    medir = ["ffmpeg", "-hide_banner", "-i", mudo, *entradas, "-filter_complex"]
    medida = subprocess.run(
        [
            *medir,
            f"{grafo},loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[a]",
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
    m = json.loads(medida[medida.rindex("{") : medida.rindex("}") + 1])
    norm = (
        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:"
        "linear=true,aresample=48000"
    )
    video = f"[0:v]trim=0:{fim:.3f},setpts=PTS-STARTPTS,ass={legenda}[v]"
    saida = AQUI / "saida" / nome
    if saida.exists():
        sys.exit(f"{saida} já existe: escolha outro nome")
    codigo = ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30"]
    som = ["-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-i",
            mudo,
            *entradas,
            "-filter_complex",
            f"{video};{grafo},{norm}[a]",
        ]
        + ["-map", "[v]", "-map", "[a]", *codigo, *som, str(saida)],
        check=True,
    )
    print(saida, f"| fim em {fim:.2f} s | mistura medida antes do ajuste: {m['input_i']} LUFS")


def main() -> None:
    pasta = AQUI / "saida" / sys.argv[1]
    verbo, resto = sys.argv[2], sys.argv[3:]
    if verbo == "ass":
        ass(pasta)
    elif verbo == "quadros":
        quadros(pasta, *resto)
    else:
        render(pasta, *resto)


if __name__ == "__main__":
    main()
