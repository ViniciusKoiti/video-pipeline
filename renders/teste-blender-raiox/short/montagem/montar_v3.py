"""Monta o Short "solta o corpo, da testa aos pés": boneco do Muse (abertura e fecho) + miolo 3D, legenda em
blocos, rodapé com a ressalva (F13), trilha baixa e −14 LUFS. Na raiz do auto-play:

  .venv/bin/python renders/teste-blender-raiox/short/montagem/montar.py [saida.mp4] [--quadros]
"""

import json
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[3]
VOZ = AQUI.parent / "voz" / "ritmo"
ATIVOS = RAIZ / "data/episodes/sono-truque-militar-pt/assets"
MIOLO = AQUI.parent / "miolo-v1.mp4"
TRILHA = RAIZ / "data/music/calmo/ytal-spirit-of-fire.mp3"
FPS = 24
# (clipe do Muse, início no clipe, x do recorte no começo, x no fim): recorte de 405x720 que vira 1080x1920
ABERTURA = (ATIVOS / "muse-02.mp4", 1.0, 335, 250)
FECHO = (ATIVOS / "muse-03.mp4", 4.15, 270, 270)
RODAPE = "Relaxamento para insônia: benefício modesto,\\Nevidência de baixa qualidade (AASM, 2021)"
AMARELO, BRANCO, BORDA = "&H0000E6FF&", "&H00FFFFFF&", "&H00101010&"
Y_LEGENDA, Y_RODAPE = 1275, 1412
SOBRA = 0.3  # imagem depois da última palavra (forma, item 9: no máximo 0,5 s)


def dur(p: Path) -> float:
    return float(
        subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    )


def quadros(s: float) -> int:
    return round(s * FPS + 0.499)


N0 = quadros(dur(VOZ / "f0.wav"))
NM = 617
N5 = quadros(dur(VOZ / "f5.wav") + SOBRA)
T0, TM = N0 / FPS, NM / FPS
INICIO = {"f0": 0.0, "f5": T0 + TM}
acum = T0
for k in ("f1", "f2", "f3", "f4"):
    INICIO[k] = acum
    acum += dur(VOZ / f"{k}.wav")


def seg(t: float) -> str:
    m, s = divmod(max(t, 0), 60)
    return f"0:{int(m):02d}:{s:05.2f}"


def limpa(t: str) -> str:
    return re.sub(r"[.,:;!]$", "", t).upper()


def legenda() -> Path:
    tempos = json.loads((AQUI / "tempos.json").read_text())
    pal = []
    for k in sorted(tempos):
        for p in tempos[k]["palavras"]:
            pal.append(
                {
                    "text": p["text"],
                    "ini": INICIO[k] + p["start_ms"] / 1000,
                    "fim": INICIO[k] + p["end_ms"] / 1000,
                }
            )
    blocos, atual = [], []
    for i, p in enumerate(pal):
        atual.append(i)
        if len(atual) == 3 or re.search(r"[.,:;?!]$", p["text"]):
            blocos.append(atual)
            atual = []
    if atual:
        blocos.append(atual)
    ev = []
    for b in blocos:
        for n, i in enumerate(b):
            ini, fim_fala = pal[i]["ini"], pal[i]["fim"] + 0.15
            prox = pal[i + 1]["ini"] if i + 1 < len(pal) else fim_fala
            fim = prox if n + 1 < len(b) else min(prox, max(fim_fala, ini + 0.25))
            txt = " ".join(
                f"{{\\c{AMARELO}}}{limpa(pal[j]['text'])}{{\\c{BRANCO}}}" if j == i else limpa(pal[j]["text"])
                for j in b
            )
            entra = (
                f"\\fad(140,0)\\move(520,{Y_LEGENDA + 14},520,{Y_LEGENDA},0,160)"
                if n == 0
                else f"\\pos(520,{Y_LEGENDA})"
            )
            ev.append(f"Dialogue: 0,{seg(ini)},{seg(fim)},L,,0,0,0,,{{\\an5{entra}}}{txt}")
    ev.append(
        f"Dialogue: 0,{seg(T0)},{seg(T0 + TM)},F,,0,0,0,,{{\\an2\\pos(520,{Y_RODAPE})\\fad(500,500)}}{RODAPE}"
    )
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
Style: L,Inter Black,84,{BRANCO},&H000000FF&,{BORDA},&H00000000&,0,0,0,0,100,100,0,0,1,9,0,5,60,140,10,1
Style: F,Inter ExtraBold,34,{BRANCO},&H000000FF&,{BORDA},&H00000000&,0,0,0,0,100,100,1,0,1,4,0,2,60,140,10,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    arq = AQUI / "legenda-v3.ass"
    arq.write_text(cab + "\n".join(ev) + "\n", encoding="utf-8")
    return arq


FUSAO = 0.5  # fusão entre o boneco e o corpo de vidro
ZOOM = 0.06  # aproximação lenta do boneco, do começo ao fim do plano


def boneco(i: int, clipe, n: int) -> str:
    _, ini, x0, x1 = clipe
    d = n / FPS
    return (
        f"[{i}:v]trim={ini}:{ini + d + 0.2},setpts=PTS-STARTPTS,fps={FPS},"
        f"crop=405:720:'{x0}+({x1}-{x0})*min(t/{d:.3f},1)':0,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,"
        f"scale=w='2*trunc(540*(1+{ZOOM}*t/{d:.3f}))':h='2*trunc(960*(1+{ZOOM}*t/{d:.3f}))':eval=frame:flags=bicubic,"
        f"crop=1080:1920,trim=end_frame={n},setsar=1,format=yuv420p[v{i}]"
    )


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    saida = AQUI / (args[0] if args else "short-v1.mp4")
    ass = legenda()
    total = (N0 + NM + N5) / FPS
    nf = round(FUSAO * FPS)
    video = (
        f"{boneco(0, ABERTURA, N0 + nf)};[1:v]fps={FPS},trim=end_frame={NM},setsar=1,format=yuv420p[v1];"
        f"{boneco(2, FECHO, N5 + nf)};"
        f"[v0][v1]xfade=transition=fade:duration={FUSAO}:offset={T0:.4f}[x1];"
        f"[x1][v2]xfade=transition=fade:duration={FUSAO}:offset={T0 + TM - FUSAO:.4f},ass={ass}[v]"
    )
    vozes = "".join(f"[{3 + n}:a]aresample=48000,aformat=channel_layouts=mono[a{n}];" for n in range(6))
    audio = (
        f"{vozes}[a0]apad=whole_dur={T0}[p0];[a1][a2][a3][a4]concat=n=4:v=0:a=1,apad=whole_dur={TM}[pm];"
        f"[p0][pm][a5]concat=n=3:v=0:a=1,apad=whole_dur={total},loudnorm=I=-16:TP=-1.5:LRA=11[voz];"
        f"[9:a]atrim=20:{20 + total},asetpts=PTS-STARTPTS,aresample=48000,volume=-19dB,"
        f"afade=t=in:d=1,afade=t=out:st={total - 1.2:.2f}:d=1.2[mus];"
        f"[voz][mus]amix=inputs=2:normalize=0,atrim=0:{total}"
    )
    entradas = ["-i", str(ABERTURA[0]), "-i", str(MIOLO), "-i", str(FECHO[0])]
    for k in ("f0", "f1", "f2", "f3", "f4", "f5"):
        entradas += ["-i", str(VOZ / f"{k}.wav")]
    entradas += ["-i", str(TRILHA)]
    if "--quadros" in sys.argv:
        (AQUI / "quadros-v3").mkdir(exist_ok=True)
        for t in (0.0, 3.9, 4.2, 4.4, 4.6, 12.0, 29.2, 29.5, 29.7, 29.9, 31.0, 34.5):
            subprocess.run(
                [
                    "ffmpeg",
                    "-loglevel",
                    "error",
                    "-y",
                    *entradas,
                    "-filter_complex",
                    f"{video};[v]trim=start={t},scale=540:960[q]",
                    "-map",
                    "[q]",
                    "-frames:v",
                    "1",
                    str(AQUI / "quadros-v3" / f"t{t:04.1f}.jpg"),
                ],
                check=True,
            )
        return
    m_txt = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            *entradas,
            "-filter_complex",
            f"{audio},loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[a]",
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
    m = json.loads(m_txt[m_txt.rindex("{") : m_txt.rindex("}") + 1])
    norm = (
        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
        f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            *entradas,
            "-filter_complex",
            f"{video};{audio},{norm}[a]",
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-c:v",
            "libx264",
            "-preset",
            "slow",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-r",
            str(FPS),
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ac",
            "2",
            "-movflags",
            "+faststart",
            str(saida),
        ],
        check=True,
    )
    print(saida, f"| {total:.2f} s | abertura {T0:.2f} s, miolo {TM:.2f} s, fecho {N5 / FPS:.2f} s")


if __name__ == "__main__":
    main()
