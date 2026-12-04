"""Monta o rascunho da muralha: clipes de `out/`, narração de `voz/`, som ambiente do clipe baixo e legenda.

Cada cena dura a fala mais uma folga. Sem escolha, usa a maior tentativa de cada cena. Nunca sobrescreve: cada
montagem sai como `out/muralha-vN.mp4`.

Uso: uv run python renders/teste-ltx/muralha/montar.py [M1=2 M3=1 ...]
"""

import json
import subprocess
import sys
from pathlib import Path

import soundfile as sf

AQUI = Path(__file__).resolve().parent
OUT = AQUI / "out"
FOLGA_S = 0.35
AMBIENTE = 0.15
PALAVRAS_POR_LEGENDA = 3

CABECALHO = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, \
Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, \
MarginL, MarginR, MarginV, Encoding
Style: Fala,DejaVu Sans,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,6,2,2,80,80,560,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def relogio(s: float) -> str:
    minutos, segundos = divmod(s, 60)
    return f"0:{int(minutos):02d}:{segundos:05.2f}"


def legendas(fala: str, inicio: float, duracao: float) -> list[str]:
    """Blocos de poucas palavras com tempo proporcional ao número de letras (aproximação de rascunho)."""
    palavras = fala.split()
    passo = PALAVRAS_POR_LEGENDA
    blocos = [" ".join(palavras[i:i + passo]) for i in range(0, len(palavras), passo)]
    letras = sum(len(b) for b in blocos)
    linhas = []
    for bloco in blocos:
        fim = inicio + duracao * len(bloco) / letras
        linhas.append(f"Dialogue: 0,{relogio(inicio)},{relogio(fim)},Fala,,0,0,0,,{bloco.upper()}")
        inicio = fim
    return linhas


def clipe_da_cena(cena: str, escolhas: dict[str, str]) -> Path:
    if cena in escolhas:
        return OUT / f"{cena}-t{escolhas[cena]}.mp4"
    tentativas = sorted(OUT.glob(f"{cena}-t*.mp4"), key=lambda p: int(p.stem.rsplit("t", 1)[1]))
    if not tentativas:
        raise SystemExit(f"falta o clipe da cena {cena} em {OUT}")
    return tentativas[-1]


def main() -> None:
    escolhas = dict(a.split("=", 1) for a in sys.argv[1:])
    dados = json.loads((AQUI / "cenas.json").read_text(encoding="utf-8"))
    entradas: list[str] = []
    filtros: list[str] = []
    linhas: list[str] = []
    relogio_s = 0.0
    for i, cena in enumerate(dados["cenas"]):
        voz = AQUI / "voz" / f"{cena['id']}.wav"
        clipe = clipe_da_cena(cena["id"], escolhas)
        fala_s = sf.info(voz).duration
        cena_s = fala_s + FOLGA_S
        entradas += ["-i", str(clipe), "-i", str(voz)]
        filtros += [
            f"[{2 * i}:v]trim=0:{cena_s:.3f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=1,"
            f"trim=0:{cena_s:.3f},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
            f"fps=24,format=yuv420p[v{i}]",
            f"[{2 * i}:a]atrim=0:{cena_s:.3f},asetpts=PTS-STARTPTS,volume={AMBIENTE},aresample=48000,"
            f"apad,atrim=0:{cena_s:.3f}[b{i}]",
            f"[{2 * i + 1}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{cena_s:.3f}[f{i}]",
            f"[b{i}][f{i}]amix=inputs=2:normalize=0[a{i}]",
        ]
        linhas += legendas(cena["fala"], relogio_s, fala_s)
        relogio_s += cena_s
        print(f"{cena['id']}: {clipe.name}, {cena_s:.2f} s")

    versao = 1
    while (OUT / f"muralha-v{versao}.mp4").exists():
        versao += 1
    saida = OUT / f"muralha-v{versao}.mp4"
    ass = OUT / f"muralha-v{versao}.ass"
    ass.write_text(CABECALHO + "\n".join(linhas) + "\n", encoding="utf-8")
    n = len(dados["cenas"])
    pares = "".join(f"[v{i}][a{i}]" for i in range(n))
    filtros += [
        f"{pares}concat=n={n}:v=1:a=1[vc][ac]",
        f"[vc]ass={ass.name}[v]",
        "[ac]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",
    ]
    subprocess.run(
        ["nice", "ffmpeg", "-v", "error", *entradas, "-filter_complex", ";".join(filtros),
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "19", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", str(saida)],
        cwd=OUT, check=True,
    )
    print(saida)


if __name__ == "__main__":
    main()
