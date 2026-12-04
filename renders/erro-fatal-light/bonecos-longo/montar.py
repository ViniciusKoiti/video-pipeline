"""Põe as janelas dos bonecos (ProRes 4444 com alfa) por cima do render do longo.

Uso (raiz do auto-play):
  python3 -I renders/erro-fatal-light/bonecos-longo/montar.py <longo.mp4> <saida.mp4> [--legenda captions.srt]

Lê `janelas.json` desta pasta. Cada janela entra no segundo `entradaSegundos` e só aparece entre a entrada e a
saída. A camada é 1920×1080; se o longo for menor (prévia em 720p), a camada é reduzida ao \
tamanho dele. O áudio
do longo passa sem mudar.

`--legenda`: a camada de tela cheia cobre a legenda queimada do longo. Com esta opção, as falas do \
`captions.srt`
são desenhadas por cima só dentro das janelas de tela cheia (cortadas na entrada e na saída de cada uma), no
estilo da legenda do template (`video/src/Scene.tsx`: Inter SemiBold 44 px, cor #EDEDE8, 70 px da base, 78% da
largura, sombra preta). Fora das janelas continua a legenda do próprio longo.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent
FONTES = "/usr/share/fonts/opentype/inter"
# 44 px de corpo em CSS ≈ 53 no ASS (o libass mede ascendente + descendente; no Inter, 1,21 em).
ESTILO = (
    "Style: Legenda,Inter SemiBold,53,&H00E8EDED,&H00E8EDED,&H00000000,&H80000000,"
    "0,0,0,0,100,100,0,0,1,2,0,2,211,211,70,1"
)
CABECALHO = (
    "[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 0\n"
    "ScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
    "Italic, "
    "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
    f"MarginR, MarginV, Encoding\n{ESTILO}\n\n[Events]\n"
    "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
)


def _tamanho(video: Path) -> tuple[int, int]:
    saida = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height",
            "-of",
            "json",
            str(video),
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    stream = json.loads(saida)["streams"][0]
    return int(stream["width"]), int(stream["height"])


def _segundos(marca: str) -> float:
    h, m, resto = marca.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(resto)


def _ass_tempo(t: float) -> str:
    centesimos = round(t * 100)
    return (
        f"{centesimos // 360000}:{centesimos // 6000 % 60:02d}:"
        f"{centesimos // 100 % 60:02d}.{centesimos % 100:02d}"
    )


def legenda_ass(srt: Path, janelas: list[dict], destino: Path) -> int:
    """Escreve o ASS com as falas do SRT cortadas às janelas de tela cheia; devolve quantas falas entraram."""
    cheias = [(j["entradaSegundos"], j["saidaSegundos"]) for j in janelas if j["telaCheia"]]
    linhas = []
    for bloco in re.split(r"\n\s*\n", srt.read_text(encoding="utf-8").strip()):
        partes = bloco.strip().splitlines()
        tempos = next((p for p in partes if "-->" in p), None)
        if tempos is None:
            continue
        inicio, fim = (_segundos(x.strip()) for x in tempos.split("-->"))
        texto = r"\N".join(p for p in partes[partes.index(tempos) + 1 :] if p.strip())
        for entrada, saida in cheias:
            a, b = max(inicio, entrada), min(fim, saida)
            if b - a > 0.05:
                linhas.append(
                    f"Dialogue: 0,{_ass_tempo(a)},{_ass_tempo(b)},Legenda,,0,0,0,,{{\\blur3}}{texto}"
                )
    destino.write_text(CABECALHO + "\n".join(linhas) + "\n", encoding="utf-8")
    return len(linhas)


def montar(longo: Path, saida: Path, srt: Path | None = None) -> None:
    janelas = json.loads((PASTA / "janelas.json").read_text(encoding="utf-8"))["janelas"]
    largura, altura = _tamanho(longo)
    comando = ["ffmpeg", "-hide_banner", "-y", "-i", str(longo)]
    # `-itsoffset` põe cada janela no seu tempo já na leitura: o ffmpeg só lê a janela quando o longo
    # chega nela. Com `setpts` no filtro, ele lia todas desde o início e guardava os quadros em fila
    # (em 1080p, 12 MB cada), e a memória acabou em 2026-11-19.
    for janela in janelas:
        comando += ["-itsoffset", str(janela["entradaSegundos"]), "-i", str(PASTA / janela["file"])]
    filtros, anterior = [], "0:v"
    for n, janela in enumerate(janelas, start=1):
        entrada, fim = janela["entradaSegundos"], janela["saidaSegundos"]
        filtros.append(f"[{n}:v]scale={largura}:{altura}:flags=lanczos,format=yuva444p[j{n}]")
        rotulo = f"v{n}"
        filtros.append(
            f"[{anterior}][j{n}]overlay=eof_action=pass:format=auto:"
            f"enable='between(t,{entrada},{fim})'[{rotulo}]"
        )
        anterior = rotulo
    if srt is not None:
        ass = saida.with_suffix(".legenda-janelas.ass")
        print(f"legenda nas janelas: {legenda_ass(srt, janelas, ass)} falas em {ass}")
        filtros.append(f"[{anterior}]ass=filename={ass}:fontsdir={FONTES}[leg]")
        anterior = "leg"
    filtros.append(f"[{anterior}]format=yuv420p[saida]")
    comando += [
        "-filter_complex",
        ";".join(filtros),
        "-map",
        "[saida]",
        "-map",
        "0:a",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-c:a",
        "copy",
        "-movflags",
        "+faststart",
        str(saida),
    ]
    subprocess.run(comando, check=True)


if __name__ == "__main__":
    argumentos = sys.argv[1:]
    legenda = None
    if "--legenda" in argumentos:
        i = argumentos.index("--legenda")
        legenda = Path(argumentos[i + 1])
        del argumentos[i : i + 2]
    if len(argumentos) != 2:
        raise SystemExit(__doc__)
    montar(Path(argumentos[0]), Path(argumentos[1]), legenda)
