"""Monta as folhas de personagem (ffmpeg, sem PIL).
.venv/bin/python renders/onca-na-choca/short-v1/folhas.py <pasta com os PNG> <prefixo de saída>"""

import subprocess
import sys
from pathlib import Path

src = Path(sys.argv[1])
pref = sys.argv[2]
out = src.parent
FONTE = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FOLHAS = {
    "folha-1-peao-giro": (
        "PEAO · giro (frente, 3/4, perfil, costas)",
        ["pe_frente", "pe_34", "pe_perfil", "pe_costas"],
        ["Frente", "3/4", "Perfil", "Costas"],
        1,
        560,
        900,
    ),
    "folha-2-peao-expressoes": (
        "PEAO · expressoes",
        ["ex_neutro", "ex_preocupado", "ex_medo", "ex_susto"],
        ["Neutro", "Preocupado", "Medo", "Susto"],
        2,
        640,
        640,
    ),
    "folha-3-peao-animacao": (
        "PEAO · sequencia de animacao (cena 2 a 4)",
        ["an1_ouve", "an2_tenso", "an3_agacha", "an4_lanterna", "an5_acende", "an6_congela"],
        ["1 Ouve", "2 Tenso", "3 Agacha", "4 Ergue a lanterna", "5 Acende", "6 Congela"],
        1,
        420,
        675,
    ),
    "folha-4-onca-giro": (
        "ONCA · giro (perfil, 3/4, frente, costas)",
        ["on_perfil", "on_34", "on_frente", "on_costas"],
        ["Perfil", "3/4", "Frente", "Costas"],
        2,
        900,
        600,
    ),
    "folha-5-onca-poses": (
        "ONCA e FILHOTE · poses",
        ["on_espreita", "on_andando", "on_agachada", "on_olha", "fi_perfil", "fi_34"],
        ["A espreita", "Andando", "Agachada (bote)", "Olhando a camera", "Filhote perfil", "Filhote 3/4"],
        2,
        900,
        600,
    ),
    "folha-6-clima-da-cena": (
        "CLIMA DA CENA · luz de noite",
        ["clima_peao", "clima_onca"],
        ["Peao com a lanterna", "Onca nos olhos"],
        1,
        720,
        900,
    ),
}
for nome, (titulo, imgs, rotulos, colunas, w, h) in FOLHAS.items():
    cel = []
    for _i, (im, rot) in enumerate(zip(imgs, rotulos, strict=False)):
        p = out / f"{pref}-cel-{im}.png"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-i",
                str(src / f"{im}.png"),
                "-vf",
                f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
                f"pad={w}:{h + 44}:(ow-iw)/2:0:color=#14161c,"
                f"drawtext=fontfile={FONTE}:text='{rot}':fontcolor=white:fontsize=26:"
                f"x=(w-text_w)/2:y={h + 8}",
                str(p),
            ],
            check=True,
        )
        cel.append(p)
    n = len(cel)
    lin = (n + colunas - 1) // colunas if colunas > 1 else 1
    ncol = n if colunas == 1 else colunas
    ins = sum([["-i", str(c)] for c in cel], [])
    # linhas de hstack e depois vstack
    por_lin = ncol
    partes = []
    filtros = ""
    linhas = [list(range(i, min(i + por_lin, n))) for i in range(0, n, por_lin)]
    rot = []
    for li, idx in enumerate(linhas):
        filtros += (
            "".join(f"[{k}]" for k in idx)
            + (f"hstack=inputs={len(idx)}" if len(idx) > 1 else "null")
            + f"[l{li}];"
        )
        rot.append(f"[l{li}]")
    filtros += "".join(rot) + (f"vstack=inputs={len(linhas)}" if len(linhas) > 1 else "null") + "[g];"
    filtros += (
        f"[g]pad=iw:ih+70:0:70:color=#14161c,drawtext=fontfile={FONTE}:text='{titulo}':"
        "fontcolor=#e8d8a8:fontsize=34:x=20:y=18[o]"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            *ins,
            "-filter_complex",
            filtros,
            "-map",
            "[o]",
            str(out / f"{pref}-{nome}.png"),
        ],
        check=True,
    )
    print(out / f"{pref}-{nome}.png")
