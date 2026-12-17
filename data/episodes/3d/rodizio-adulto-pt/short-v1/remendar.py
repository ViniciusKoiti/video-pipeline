"""Junta os planos refeitos (v2 e v3) com o vídeo mudo do v1. Uso, na raiz do worktree:

  ~/projetos/auto-play/.venv/bin/python data/episodes/3d/rodizio-adulto-pt/short-v1/remendar.py v1 v3

Os quadros novos vêm de data/cache/tmp-rodizio/quadros/<novo>/ (no v3, os do v2 mais os dois planos do v3), e
os velhos sempre do v1: nada passa duas vezes pela recodificação.

O que dá para copiar sem recodificar (trecho que começa num quadro-chave do v1 e termina onde nenhum quadro
de fora faz falta) entra com os mesmos bits. O resto dos planos velhos é decodificado do v1 e recodificado uma
vez, com quantizador baixo, no mesmo arquivo dos planos novos. Sai saida/<novo>-mudo.mp4, com os 859 quadros e
os mesmos tempos. O som entra depois, copiado do v1:

  ffmpeg -i v3-mudo.mp4 -i v1.mp4 -map 0:v -map 1:a -c copy v3.mp4
"""

from __future__ import annotations

import subprocess
import sys

from render import FPS, SAIDA, TMP

# (primeiro quadro, fim, origem), com o fim de fora. "copia" = bits do v1; "novo" = quadros do render;
# "velho" = v1 decodificado
PARTES = [
    [(0, 87, "novo")],
    [(87, 296, "copia")],
    [(296, 298, "velho"), (298, 361, "novo"), (361, 408, "velho")],
    [(408, 496, "novo"), (496, 569, "velho")],
    [(569, 630, "copia")],
    [(630, 632, "velho"), (632, 688, "novo"), (688, 740, "velho"), (740, 859, "novo")],
]
Q_VELHO = 8  # quantizador do trecho que já passou por uma compressão
CORES = "setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709"


def ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def main() -> None:
    base, novo = SAIDA / f"{sys.argv[1]}-mudo.mp4", sys.argv[2]
    quadros, pasta, saida = TMP / "quadros" / novo, TMP / "partes", SAIDA / f"{novo}-mudo.mp4"
    if saida.exists():
        raise SystemExit("saída já existe: use outro nome")
    pasta.mkdir(parents=True, exist_ok=True)
    arquivos = []
    for n, parte in enumerate(PARTES):
        destino = pasta / f"{n}.mp4"
        arquivos.append(destino)
        ini, fim, origem = parte[0]
        if origem == "copia":
            corte = ["-ss", f"{ini / FPS:.6f}", "-i", str(base), "-frames:v", str(fim - ini), "-c", "copy"]
            ffmpeg(*corte, "-video_track_timescale", "15360", str(destino))
            continue
        entradas, filtros, zonas = [], [], []
        for i, (a, b, de) in enumerate(parte):
            if de == "novo":
                faltam = [f for f in range(a, b) if not (quadros / f"{f:05d}.jpg").exists()]
                if faltam:
                    raise SystemExit(f"faltam {len(faltam)} quadros do trecho {a}-{b - 1}: {faltam[:5]}")
                entradas += ["-framerate", str(FPS), "-start_number", str(a), "-i", str(quadros / "%05d.jpg")]
                filtros.append(
                    f"[{i}:v]trim=end_frame={b - a},scale=in_color_matrix=bt601:in_range=pc:"
                    f"out_color_matrix=bt709:out_range=tv,format=yuv420p,{CORES},setsar=1,setpts=N/{FPS}/TB[p{i}]"
                )
            else:
                entradas += ["-i", str(base)]
                filtros.append(
                    f"[{i}:v]trim=start_frame={a}:end_frame={b},{CORES},setsar=1,setpts=N/{FPS}/TB[p{i}]"
                )
                zonas.append(f"{a - ini},{b - 1 - ini},q={Q_VELHO}")
        juntos = "".join(f"[p{i}]" for i in range(len(parte)))
        filtros.append(f"{juntos}concat=n={len(parte)}:v=1:a=0,fps={FPS}[v]")
        x264 = "colorprim=bt709:transfer=bt709:colormatrix=bt709" + (
            f":zones={'/'.join(zonas)}" if zonas else ""
        )
        ffmpeg(
            *entradas,
            *("-filter_complex", ";".join(filtros), "-map", "[v]", "-r", str(FPS)),
            *(
                "-c:v",
                "libx264",
                "-crf",
                "17",
                "-preset",
                "slow",
                "-color_range",
                "tv",
                "-colorspace",
                "bt709",
            ),
            *("-color_primaries", "bt709", "-color_trc", "bt709", "-x264-params", x264),
            *("-video_track_timescale", "15360", str(destino)),
        )
    lista = pasta / "lista.txt"
    lista.write_text("".join(f"file '{a}'\n" for a in arquivos))
    ffmpeg(
        "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", "-movflags", "+faststart", str(saida)
    )
    print(saida)


if __name__ == "__main__":
    main()
