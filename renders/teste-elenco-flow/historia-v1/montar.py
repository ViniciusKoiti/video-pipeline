"""Montagem da história "pagar à vista" com os 4 clipes do Flow. Uso, na raiz do auto-play:

  .venv/bin/python renders/teste-elenco-flow/historia-v1/montar.py tempos \
    # Whisper local: tempo de cada palavra
  .venv/bin/python renders/teste-elenco-flow/historia-v1/montar.py ass      # legenda, contador e rodapé (ASS)
  .venv/bin/python renders/teste-elenco-flow/historia-v1/montar.py render   # ffmpeg: filtro PS2, ASS, áudio

Só ferramenta de teste do dono (não é código do app). Saídas em saida/.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
SAIDA = AQUI / "saida"

# (clipe, áudio 16 kHz mono, texto das falas exatamente como no roteiro)
CLIPES = [
    (
        AQUI.parent / "clipe-v1.mp4",
        AQUI.parent / "audio-v1.wav",
        "O forno custa mil e duzentos. Leva em doze de cem, sem juros! E à vista, quanto sai?",
    ),
    (
        AQUI / "clipe-2.mp4",
        AQUI / "audio-2.wav",
        "À vista é o mesmo preço. Então parcelo. O dinheiro rende no pote. Sobram sessenta e seis reais.",
    ),
    (
        AQUI / "clipe-3.mp4",
        AQUI / "audio-3.wav",
        "E com dez por cento de desconto? Economiza cento e vinte. À vista ganha. Perto de cinco por cento, "
        "empata.",
    ),
    (
        AQUI / "clipe-4.mp4",
        AQUI / "audio-4.wav",
        "E se eu gastar o pote ou atrasar? A vantagem pode sumir. Antes de pagar, pergunte: "
        "quanto sai à vista?",
    ),
]
FPS = 24
CORTE_CLIPE4 = 70 / FPS  # quadro 70: fim do plano com barras pretas (cropdetect: 360x426 a partir de y=106)
DURACAO = 10.026667  # ffprobe dos 4 clipes
RODAPE = "EXEMPLO: 0,8% AO MÊS, LÍQUIDO · 1ª PARCELA EM 30 DIAS"


def tempos() -> None:
    from app.bootstrap import build_context
    from app.media.word_captions import match_words, script_words
    from app.pipeline.bench.runner import cpu_probe

    sonda = cpu_probe()
    print("sonda de CPU:", sonda, "s", flush=True)
    if sonda > 0.3:
        sys.exit("CPU limitada: não rodei o Whisper")
    ouvinte = build_context(RAIZ).speech_checker
    saida = []
    for n, (_, audio, texto) in enumerate(CLIPES, 1):
        ouvidas = ouvinte.recognize_words(audio, "pt-BR")
        # o limite é onde a fala acaba, não o fim do clipe: palavra que não casou não pode esticar até o
        # silêncio final
        palavras = match_words(script_words(texto), ouvidas, max(p.end_ms for p in ouvidas))
        saida.append(
            {
                "clipe": n,
                "ouvidas": " ".join(p.text for p in ouvidas),
                "palavras": [
                    {"text": p.text, "start_ms": p.start_ms, "end_ms": p.end_ms, "casou": p.matched}
                    for p in palavras
                ],
            }
        )
        print(n, "ouvido:", saida[-1]["ouvidas"], flush=True)
    SAIDA.mkdir(exist_ok=True)
    (SAIDA / "tempos.json").write_text(json.dumps(saida, ensure_ascii=False, indent=2) + "\n")


def seg(t: float) -> str:
    h, resto = divmod(max(t, 0), 3600)
    m, s = divmod(resto, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


COR_MADEIRA, COR_BORDA = "&H001F4A7A&", "&H0004142A&"  # BGR de #7a4a1f e #2a1404
CORES = {"claro": "&H00B0E9FF&", "branco": "&H00FFFFFF&"}


def evento(t0: float, t1: float, texto: str, estilo: str = "T", extra: str = "") -> str:
    return f"Dialogue: 0,{seg(t0)},{seg(t1)},{estilo},,0,0,0,,{{{extra}}}{texto}"


def plaqueta(t0: float, t1: float, pote: str, parc: str, desc: str, saida_suave: bool = False) -> list[str]:
    """Placa de madeira no topo: POTE · PARCELAS · DESCONTO (como no Short 3D)."""
    esmaecer = r"\fad(0,350)" if saida_suave else ""
    base = rf"\an7\pos(60,170)\bord8\3c{COR_BORDA}\1c{COR_MADEIRA}\p1{esmaecer}"
    linhas = [f"Dialogue: 0,{seg(t0)},{seg(t1)},T,,0,0,0,,{{{base}}}m 0 0 l 960 0 960 190 0 190{{\\p0}}"]
    for x, rotulo, valor in ((220, "POTE", pote), (540, "PARCELAS", parc), (860, "DESCONTO", desc)):
        linhas.append(evento(t0, t1, rotulo, "R", rf"\an5\pos({x},215){esmaecer}"))
        linhas.append(evento(t0, t1, valor, "V", rf"\an5\pos({x},290){esmaecer}"))
    return linhas


def ass() -> None:
    dados = json.loads((SAIDA / "tempos.json").read_text())
    fim = [i * DURACAO for i in range(5)]
    ev: list[str] = []
    # legenda: uma palavra por vez, até a próxima (ou 150 ms depois do fim, se houver pausa)
    for c, bloco in enumerate(dados):
        pal = bloco["palavras"]
        for i, p in enumerate(pal):
            ini = fim[c] + p["start_ms"] / 1000
            prox = fim[c] + pal[i + 1]["start_ms"] / 1000 if i + 1 < len(pal) else fim[c] + DURACAO
            pausa = (
                ini + min(p["end_ms"] - p["start_ms"], 900) / 1000 + 0.15
            )  # o Whisper estica o fim da última palavra
            texto = p["text"].rstrip(".,:;!") if not p["text"].endswith("?") else p["text"]
            ev.append(
                evento(
                    ini,
                    min(prox, max(pausa, ini + 0.2)),
                    texto,
                    "L",
                    r"\an5\pos(540,1450)\fscx86\fscy86\t(0,120,\fscx100\fscy100)",
                )
            )
    def palavra(c, t):
        return next(
            p["start_ms"] / 1000 for p in dados[c]["palavras"] if p["text"].lower().startswith(t)
        )

    o = fim
    # contador: valores por trecho de cada clipe (tempos em s do clipe, somados ao começo dele)
    trechos = [
        (o[0], o[1], "R$ 1.200", "0/12", "?"),
        (o[1], o[1] + 3.0, "R$ 1.200", "0/12", "0%"),
    ]
    for k in range(1, 13):  # as parcelas contam de 1 a 12 durante "o dinheiro rende no pote"
        a = o[1] + 3.35 + (k - 1) * 0.2
        trechos.append((a, o[1] + 6.0 if k == 12 else a + 0.2, "R$ 1.200", f"{k}/12", "0%"))
    trechos += [
        (o[1] + 3.0, o[1] + 3.35, "R$ 1.200", "0/12", "0%"),
        (o[1] + 6.0, o[2], "R$ 66", "12/12", "0%"),
        (o[2], o[2] + 3.0, "R$ 1.200", "0/12", "10%"),
        (o[2] + 3.0, o[2] + 6.0, "R$ 120", "0/12", "10%"),
        (o[2] + 6.0, o[3], "R$ 1.200", "0/12", "5%"),
    ]
    p_pote, p_atras = palavra(3, "pote"), palavra(3, "atrasar")
    trechos += [
        (o[3], o[3] + p_pote, "R$ 1.200", "0/12", "5%"),
        (o[3] + p_pote, o[3] + p_atras, "R$ 0", "0/12", "5%"),
    ]
    for ini, f, pote, parc, desc in trechos:
        ev += plaqueta(ini, f, pote, parc, desc)
    ev += plaqueta(o[3] + p_atras, o[3] + 4.9, "R$ 0", "X", "5%", saida_suave=True)
    ev.append(evento(o[1], o[3] + 4.9, RODAPE, "F", r"\an2\pos(540,1790)"))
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
Style: L,Inter Black,112,{CORES["branco"]},&H000000FF&,{COR_BORDA},&H00000000&,\
0,0,0,0,100,100,0,0,1,11,0,5,10,10,10,1
Style: R,Inter ExtraBold,36,{CORES["claro"]},&H000000FF&,{COR_BORDA},&H00000000&,\
0,0,0,0,100,100,2,0,1,5,0,5,10,10,10,1
Style: V,Inter Black,84,{CORES["branco"]},&H000000FF&,{COR_BORDA},&H00000000&,\
0,0,0,0,100,100,0,0,1,8,0,5,10,10,10,1
Style: F,Inter ExtraBold,36,{CORES["branco"]},&H000000FF&,{COR_BORDA},&H00000000&,\
0,0,0,0,100,100,1,0,1,6,0,2,10,10,10,1
Style: T,Inter,20,&H00FFFFFF&,&H000000FF&,&H00000000&,&H00000000&,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    # a placa vai antes dos textos: ordem do arquivo = ordem de desenho na mesma camada
    placas = [e for e in ev if "\\p1" in e]
    resto = [e for e in ev if "\\p1" not in e]
    (SAIDA / "legenda.ass").write_text(cab + "\n".join(placas + resto) + "\n", encoding="utf-8")
    print(len(ev), "eventos")


def clip_filtro(i: int) -> tuple[str, str]:
    """Filtro de vídeo de um clipe e o nome da saída. O clipe 4 tem barras pretas nos primeiros 70 quadros."""
    ps2 = (
        "scale=270:480:flags=area,lutrgb=r='bitand(val,240)':g='bitand(val,240)':b='bitand(val,240)',"
        "noise=alls=9:allf=t,eq=saturation=1.12:contrast=1.08,scale=1080:1920:flags=neighbor,setsar=1,fps=24"
    )
    if i != 3:
        return f"[{i}:v]{ps2}[v{i}]", f"v{i}"
    return (
        f"[3:v]split=2[a][b];[a]trim=end_frame=70,setpts=PTS-STARTPTS,crop=240:426:60:106,scale=360:640:flags=lanczos[a2];"
        f"[b]trim=start_frame=70,setpts=PTS-STARTPTS[b2];[a2][b2]concat=n=2:v=1:a=0,{ps2}[v3]"
    ), "v3"


def render(amostra: float | None = None) -> None:
    from app.pipeline.bench.runner import cpu_probe

    sonda = cpu_probe()
    print("sonda de CPU:", sonda, "s", flush=True)
    if sonda > 0.3:
        sys.exit("CPU limitada: não renderizei")
    ganhos = json.loads((SAIDA / "ganhos.json").read_text())["ganho_db"]
    entradas = [x for c in CLIPES for x in ("-i", str(c[0]))]
    partes = [clip_filtro(i)[0] for i in range(4)]
    for i in range(4):
        partes.append(
            f"[{i}:a]volume={ganhos[i]}dB,afade=t=in:d=0.03,afade=t=out:st={DURACAO - 0.03}:d=0.03[a{i}]"
        )
    partes.append("[v0][v1][v2][v3]concat=n=4:v=1:a=0[vc]")
    partes.append(
        "[a0][a1][a2][a3]concat=n=4:v=0:a=1,"
        f"volume={ganhos[4]}dB,alimiter=limit=0.84:level=false,aresample=48000[ac]"
    )
    partes.append(f"[vc]ass={SAIDA / 'legenda.ass'}:fontsdir=/usr/share/fonts/opentype/inter[vf]")
    saida = SAIDA / ("amostra.mp4" if amostra else "v1.mp4")
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        *entradas,
        "-filter_complex",
        ";".join(partes),
        "-map",
        "[vf]",
        "-map",
        "[ac]",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-r",
        "24",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ac",
        "2",
        "-movflags",
        "+faststart",
    ]
    if amostra:
        cmd += ["-t", str(amostra)]
    subprocess.run([*cmd, str(saida)], check=True)
    print("saiu", saida)


if __name__ == "__main__":
    {"tempos": tempos, "ass": ass, "render": render}[sys.argv[1]]() if sys.argv[1] != "amostra" else render(
        float(sys.argv[2])
    )
