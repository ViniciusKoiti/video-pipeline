# ruff: noqa: E501  (legendas e filtros em strings)
"""Montagem do Short lowcost-inventou-pt (série "Você acabou de inventar", E42): vídeo do Muse + voz do Caio +
barra MARGEM, pílulas de estado, texto de abertura e legenda em blocos.

Base: data/episodes/3d/loja-roupa-loop-pt/short-v1/montar.py. Lê `tempos-final.json` (vp short ritmo) e prende cada
plano, pílula e nível da barra a uma palavra. Da raiz do projeto:
  python3 <este> hud          barra, pílulas e texto quadro a quadro (work/hud/%04d.png); o Pillow está no site do
                              usuário, então roda com o python3 do sistema, sem -I
  .venv/bin/python -I <este> ass        legenda em blocos (work/legenda.ass) e captions.srt do episódio
  .venv/bin/python -I <este> video N    prévia em saida/preview-vN.mp4 (nunca sobrescreve); --sem-musica dá o Reel
  .venv/bin/python -I <este> audio N M  mesma imagem de preview-vN, áudio refeito em preview-vM
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[4]
sys.path.insert(0, str(RAIZ))
EP = AQUI.parent
WORK = AQUI / "work"
TEMPOS = json.loads((AQUI / "tempos-final.json").read_text())
FPS = 30
MUSE = EP / "muse/muse-v1.mp4"
MUSICA = RAIZ / "data/music/hiphop/ytal-champion.mp3"
MUSICA_INICIO = 17.89  # mesmo trecho da "Champion" nos outros Shorts
FONTE = "/usr/share/fonts/opentype/inter/Inter-Black.otf"


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", s.lower()))


def _p(fala: int, texto: str, n: int = 0) -> dict:
    return [p for p in TEMPOS["cenas"][fala - 1]["palavras"] if _norm(p["text"]) == _norm(texto)][n]


def palavra(fala: int, texto: str, n: int = 0) -> float:
    """Início (s) da n-ésima ocorrência de `texto` na fala `fala` (sem acento e pontuação)."""
    return _p(fala, texto, n)["start_ms"] / 1000


def fim(fala: int, texto: str, n: int = 0) -> float:
    return _p(fala, texto, n)["end_ms"] / 1000


def inicio(fala: int) -> float:
    return TEMPOS["cenas"][fala - 1]["inicio"] / 1000


TOTAL = TEMPOS["total_ms"] / 1000  # o vídeo acaba ~0,28 s depois do "low-cost", corte seco para o replay

# (início no vídeo, segundo do muse-v1.mp4 onde o plano começa, velocidade): cada plano vai até o início do seguinte.
# Cortes do Muse (24 fps): 10,04 · 20,04 · 25,92 · 27,29 · 30,04 · 35,92. Trechos escolhidos em work/folha-muse.png.
PLANOS: list[tuple[float, float, float]] = [
    (0.0, 0.0, 1.0),  # f1: nascer do sol, a fundadora levanta o bilhete diante do avião e anda para a ponte
    (inicio(2), 6.3, 1.0),  # f2: na cabine larga, o sorriso some e as moedas escapam do bagageiro ("prejuízo")
    (inicio(3), 10.1, 1.0),  # f3 "aperta os assentos": fileiras de poltronas
    (palavra(3, "cabe"), 13.0, 1.0),  # "cabe mais gente": passageiros sentados lado a lado
    (palavra(3, "no"), 16.6, 1.0),  # "no mesmo avião": a fundadora sorri na cabine lotada
    (inicio(4), 20.05, 1.0),  # f4: a mala pesada na balança; o cartão na maquininha cai no "cobra"
    (inicio(5), 25.96, 1.0),  # f5: pouso no aeroporto pequeno; passageiros a pé, a cidade grande lá longe ("pousa")
    (inicio(6), 30.06, 1.0),  # f6: o carrinho no corredor, o cartão e a garrafinha de água com cara de espanto
    (inicio(7), 35.96, 0.85),  # f7: anoitecer, o avião decola e a fundadora assiste de braços cruzados
]

# Nível da barra MARGEM (0 a 1) nos momentos-chave; entre eles, curva suave.
NIVEL = [
    (0.0, 0.3), (palavra(1, "reais"), 0.3), (palavra(2, "prejuizo"), 0.04), (inicio(3), 0.04),
    (palavra(3, "aperta"), 0.2), (palavra(3, "aviao"), 0.4), (palavra(4, "pesa"), 0.3), (palavra(4, "cobra"), 0.55),
    (palavra(5, "cara"), 0.47), (palavra(5, "pousa"), 0.7), (palavra(6, "margem"), 0.62), (palavra(6, "quinze"), 0.9),
    (inicio(7), 0.9), (palavra(7, "lowcost"), 1.0), (TOTAL, 1.0),
]
VERMELHO = (palavra(2, "prejuizo"), inicio(3))  # borda vermelha piscando
OURO = palavra(7, "lowcost")  # barra cheia e dourada, com estrelinhas

# (entra, ícone, texto); ícone None esconde a pílula
PILULAS = [
    (0.0, "bilhete", "PASSAGEM A R$ 99"),
    (palavra(2, "prejuizo"), "x", "VOO NO PREJUÍZO"),
    (palavra(3, "aperta"), "eng", "ASSENTO APERTADO"),
    (palavra(3, "cabe"), "ok", "MAIS GENTE POR VOO"),
    (palavra(4, "pesa"), "x", "MALA GASTA COMBUSTÍVEL"),
    (palavra(4, "cobra"), "eng", "MALA COBRADA"),
    (palavra(5, "cara"), "x", "AEROPORTO CARO"),
    (palavra(5, "pousa"), "eng", "CIDADE VIZINHA"),
    (palavra(6, "lanche"), "x", "LANCHE COME A MARGEM"),
    (palavra(6, "vende"), "eng", "ÁGUA A R$ 15"),
    (inicio(7), None, ""),
    (palavra(7, "lowcost"), "trofeu", "COMPANHIA LOW-COST"),
]
TITULO = ("PASSAGEM A R$ 99?", 0.0, 2.0)  # texto grande nos dois primeiros segundos

# Efeitos do SFX Kit (CC0): (momento em s, som, dB). O momento é o do sync do som (sounds.json).
EFEITOS: list[tuple[float, str, float]] = [
    (0.02, "whooshes/whoosh-medium-medium", -13),
    (palavra(1, "passagem"), "foley/foley-paper-touch", -14),
    (palavra(1, "noventa"), "money/money-register", -14),
    (palavra(1, "reais"), "pops/pop-medium-in", -15),
    (inicio(2) - 0.03, "swipes/swipe-fast-firm", -15),
    (palavra(2, "preco"), "money/money-coin-drop", -16),
    (palavra(2, "prejuizo"), "notifications/notification-failure-fall", -12),
    (palavra(2, "prejuizo") + 0.02, "notifications/notification-error-clear", -16),
    (inicio(3) - 0.03, "whooshes/whoosh-medium-soft", -14),
    (palavra(3, "aperta"), "mechanical/mechanical-slider-heavy", -12),
    (palavra(3, "assentos"), "mechanical/mechanical-ratchet-heavy", -15),
    *[(palavra(3, "cabe") + 0.12 * k, "pops/pop-small-in", -17) for k in range(6)],
    (palavra(3, "aviao"), "tones/tone-ding-mid", -15),
    (inicio(4) - 0.03, "swipes/swipe-fast-firm", -15),
    (palavra(4, "mala"), "impacts/impact-heavy-firm", -12),
    (palavra(4, "combustivel"), "notifications/notification-error-soft", -15),
    (palavra(4, "cobra"), "money/money-card-tap", -12),
    (palavra(4, "cobra") + 0.3, "money/money-register", -15),
    (inicio(5) - 0.03, "whooshes/whoosh-fast-medium", -14),
    (palavra(5, "cara"), "notifications/notification-failure-wobble", -14),
    (palavra(5, "pousa"), "whooshes/whoosh-slow-hard", -14),
    (palavra(5, "vizinha"), "tones/tone-ding-high", -15),
    (inicio(6) - 0.03, "swipes/swipe-fast-firm", -15),
    (palavra(6, "margem"), "notifications/notification-failure-deflate", -13),
    (palavra(6, "para"), "foley/foley-plastic-slide", -15),
    (palavra(6, "agua"), "foley/foley-plastic-touch", -13),
    (palavra(6, "quinze"), "money/money-card-tap", -13),
    (palavra(6, "quinze") + 0.25, "money/money-register", -14),
    (inicio(7) - 0.03, "whooshes/whoosh-fast-hard", -12),
    (inicio(7) + 0.1, "risers-and-fallers/riser-1s-strong", -17),
    (palavra(7, "lowcost"), "notifications/notification-success-fanfare", -12),
    (palavra(7, "lowcost") + 0.03, "money/money-coins-pour", -14),
    (palavra(7, "lowcost") + 0.05, "logo-stings/sting-bold-short", -15),
]


def sh(cmd: list[str]) -> str:
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"falhou: {' '.join(cmd[:6])}...\n{r.stderr[-1500:]}")
    return r.stderr + r.stdout


def nivel(t: float) -> float:
    for (a, va), (b, vb) in zip(NIVEL, NIVEL[1:], strict=False):
        if a <= t <= b:
            x = 0 if b == a else (t - a) / (b - a)
            return va + (vb - va) * x * x * (3 - 2 * x)
    return NIVEL[-1][1]


def cor(v: float) -> tuple[int, int, int]:
    """Vermelho (prejuízo) → amarelo → verde (margem boa)."""
    paradas = [(0.0, (255, 59, 48)), (0.35, (255, 180, 40)), (0.6, (200, 220, 50)), (0.85, (61, 210, 106)), (1.0, (47, 190, 90))]
    for (a, ca), (b, cb) in zip(paradas, paradas[1:], strict=False):
        if a <= v <= b:
            x = (v - a) / (b - a)
            return tuple(int(ca[i] + (cb[i] - ca[i]) * x) for i in range(3))  # type: ignore[return-value]
    return paradas[-1][1]


def _surge(t: float, t0: float, d: float = 0.22) -> float:
    k = min(max((t - t0) / d, 0.0), 1.0)
    return 1 + 2.70158 * (k - 1) ** 3 + 1.70158 * (k - 1) ** 2


def _estrela(d, cx: float, cy: float, r: float, cor_: tuple) -> None:
    pts = []
    for k in range(8):
        ang = math.pi / 4 * k - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.22
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=cor_)


CORES_P = {"x": ((255, 59, 48), (255, 255, 255)), "ok": ((47, 158, 68), (255, 255, 255)), "eng": ((28, 126, 214), (255, 255, 255)),
           "trofeu": ((255, 214, 10), (16, 21, 29)), "bilhete": ((112, 72, 232), (255, 255, 255))}


def _icone(d, tipo: str, cx: float, cy: float, r: float) -> None:
    branco, preto = (255, 255, 255, 255), (16, 21, 29, 255)
    if tipo == "x":
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=branco)
        for a, b in (((-0.42, -0.42), (0.42, 0.42)), ((0.42, -0.42), (-0.42, 0.42))):
            d.line((cx + a[0] * r, cy + a[1] * r, cx + b[0] * r, cy + b[1] * r), fill=(255, 59, 48, 255), width=int(r * 0.3))
    elif tipo == "ok":
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=branco)
        d.line((cx - 0.48 * r, cy, cx - 0.12 * r, cy + 0.38 * r, cx + 0.5 * r, cy - 0.38 * r), fill=(47, 158, 68, 255), width=int(r * 0.3), joint="curve")
    elif tipo == "eng":
        pts = [(cx + (r if i % 2 == 0 else r * 0.72) * math.cos(i * math.pi / 8), cy + (r if i % 2 == 0 else r * 0.72) * math.sin(i * math.pi / 8)) for i in range(16)]
        d.polygon(pts, fill=branco)
        d.ellipse((cx - 0.32 * r, cy - 0.32 * r, cx + 0.32 * r, cy + 0.32 * r), fill=(28, 126, 214, 255))
    elif tipo == "trofeu":
        d.polygon([(cx - 0.7 * r, cy - 0.8 * r), (cx + 0.7 * r, cy - 0.8 * r), (cx + 0.5 * r, cy + 0.05 * r), (cx, cy + 0.35 * r), (cx - 0.5 * r, cy + 0.05 * r)], fill=preto)
        d.rectangle((cx - 0.12 * r, cy + 0.2 * r, cx + 0.12 * r, cy + 0.6 * r), fill=preto)
        d.rectangle((cx - 0.5 * r, cy + 0.58 * r, cx + 0.5 * r, cy + 0.8 * r), fill=preto)
        d.arc((cx - 1.0 * r, cy - 0.7 * r, cx - 0.42 * r, cy - 0.1 * r), 90, 270, fill=preto, width=int(r * 0.16))
        d.arc((cx + 0.42 * r, cy - 0.7 * r, cx + 1.0 * r, cy - 0.1 * r), 270, 90, fill=preto, width=int(r * 0.16))
    elif tipo == "bilhete":
        d.rounded_rectangle((cx - r, cy - 0.62 * r, cx + r, cy + 0.62 * r), radius=int(r * 0.18), fill=branco)
        for s in (-1, 1):
            d.ellipse((cx + s * r - 0.22 * r, cy - 0.22 * r, cx + s * r + 0.22 * r, cy + 0.22 * r), fill=(112, 72, 232, 255))
        d.line((cx + 0.35 * r, cy - 0.5 * r, cx + 0.35 * r, cy + 0.5 * r), fill=(112, 72, 232, 255), width=max(2, int(r * 0.08)))


def _pilula(img, tipo: str, texto: str, escala: float) -> None:
    from PIL import Image, ImageDraw, ImageFont

    f = ImageFont.truetype(FONTE, 58)
    larg, alt = int(f.getlength(texto)) + 150, 104
    c = Image.new("RGBA", (larg + 20, alt + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    fundo, letra = CORES_P[tipo]
    d.rounded_rectangle((10, 10, 10 + larg, 10 + alt), radius=52, fill=(*fundo, 255), outline=(16, 21, 29, 255), width=8)
    _icone(d, tipo, 10 + 62, 10 + alt / 2, 30)
    d.text((10 + 62 + 46 + (larg - 62 - 46 - 26) / 2, 10 + alt / 2 + 3), texto, font=f, fill=(*letra, 255), anchor="mm")
    if escala != 1:
        c = c.resize((max(1, int(c.width * escala)), max(1, int(c.height * escala))))
    img.alpha_composite(c, (int(540 - c.width / 2), int(392 - c.height / 2)))


def hud() -> None:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    pasta = WORK / "hud"
    pasta.mkdir(parents=True, exist_ok=True)
    rotulo = ImageFont.truetype(FONTE, 46)
    tam = 112
    while ImageFont.truetype(FONTE, tam).getlength(TITULO[0]) > 940:
        tam -= 2
    grande = ImageFont.truetype(FONTE, tam)
    n = math.ceil(TOTAL * FPS)
    for q in range(n):
        t = q / FPS
        img = Image.new("RGBA", (1080, 1150), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        v, ouro = nivel(t), t >= OURO
        alerta = VERMELHO[0] <= t < VERMELHO[1] and int(t * 7) % 2 == 0
        # painel MARGEM (mesmas medidas do PERMANÊNCIA do cassino)
        if ouro:
            halo = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(halo).rounded_rectangle((130 - 12, 161 - 12, 950 + 12, 311 + 12), radius=40, fill=(255, 214, 10, 170))
            img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(14)))
            d = ImageDraw.Draw(img)
        borda = (255, 214, 10, 255) if ouro else (255, 59, 48, 255) if alerta else (11, 15, 22, 255)
        d.rounded_rectangle((130, 161, 950, 311), radius=28, fill=(29, 36, 48, 245), outline=borda, width=12 if (ouro or alerta) else 9)
        d.text((540, 198), "MARGEM", font=rotulo, fill=(255, 255, 255, 255), anchor="mm")
        d.rounded_rectangle((160, 236, 920, 288), radius=16, fill=(11, 15, 22, 255), outline=(91, 101, 117, 255), width=4)
        if v > 0.02:
            preench = (255, 214, 10) if ouro else cor(v)
            d.rounded_rectangle((165, 242, 165 + 750 * v, 282), radius=12, fill=(*preench, 255))
            d.rounded_rectangle((173, 246, max(180, 165 + 750 * v - 8), 254), radius=4, fill=(255, 255, 255, 70))
        for i in range(1, 5):
            d.rectangle((165 + 150 * i - 1, 242, 165 + 150 * i + 1, 282), fill=(0, 0, 0, 70))
        if ouro:
            for k in range(7):
                fase = (t * 2.2 + k * 0.37) % 1.0
                r = 20 * math.sin(math.pi * fase)
                if r > 2:
                    _estrela(d, 160 + 760 * ((k * 0.61) % 1.0), 176 + 120 * (k % 2), r, (255, 248, 200, 255))
        # pílula de estado
        i = max(k for k, (t0, _, _) in enumerate(PILULAS) if t >= t0)
        t0, tipo, txt = PILULAS[i]
        if tipo:
            _pilula(img, tipo, txt, _surge(t, t0))
        # texto grande da abertura
        txt, a, b = TITULO
        if a <= t < b:
            k = min(_surge(t, a, 0.2), 1.08) * (1 - max(0.0, min((t - (b - 0.18)) / 0.18, 1.0)))
            if k > 0.02:
                c = Image.new("RGBA", (1080, 220), (0, 0, 0, 0))
                ImageDraw.Draw(c).text((540, 110), txt, font=grande, fill=(255, 255, 255, 255), anchor="mm", stroke_width=16, stroke_fill=(16, 21, 29, 255))
                c = c.rotate(2, resample=Image.BICUBIC, expand=True)
                c = c.resize((max(1, int(c.width * k)), max(1, int(c.height * k))))
                img.alpha_composite(c, (int(540 - c.width / 2), int(1060 - c.height / 2)))
        img.save(pasta / f"{q:04d}.png", compress_level=1)
    print("hud:", n, "quadros")


LIGA = {"a", "o", "e", "de", "da", "do", "na", "no", "pra", "que", "se", "com", "um", "uma", "às", "sua", "não", "ao", "por", "os"}


def blocos(palavras: list[dict]) -> list[list[dict]]:
    """Blocos de até 3 palavras, sem atravessar fim de frase nem vírgula e sem terminar em palavra de ligação."""
    out, cur = [], []
    for p in palavras:
        cur.append(p)
        if re.search(r"[.,?!…:]$", p["text"]):
            out.append(cur)
            cur = []
        elif len(cur) == 3:
            if cur[-1]["text"].lower() in LIGA:
                out.append(cur[:-1])
                cur = cur[-1:]
            else:
                out.append(cur)
                cur = []
    if cur:
        out.append(cur)
    return out


def ts_ass(s: float) -> str:
    h, r = divmod(max(s, 0), 3600)
    m, r = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{r:05.2f}"


def ts_srt(s: float) -> str:
    ms = int(round(max(s, 0) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"


def tela(txt: str) -> str:
    return re.sub(r"[.,:;!]+$", "", txt).upper().replace("{", "(").replace("}", ")")


def ass() -> None:
    cab = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,Inter Black,92,&H00FFFFFF,&H00FFFFFF,&H001D1510,&H64000000,-1,0,0,0,100,100,0,0,1,10,0,5,60,140,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev, srt, n = [], [], 0
    todos = [bl for cena in TEMPOS["cenas"] for bl in blocos(cena["palavras"])]
    for i_bl, bl in enumerate(todos):
        proximo = todos[i_bl + 1][0]["start_ms"] / 1000 if i_bl + 1 < len(todos) else TOTAL
        ini_b, fim_b = bl[0]["start_ms"] / 1000, min(bl[-1]["end_ms"] / 1000 + 0.25, proximo)
        n += 1
        srt.append(f"{n}\n{ts_srt(ini_b)} --> {ts_srt(fim_b)}\n{' '.join(p['text'] for p in bl)}\n")
        for k, p in enumerate(bl):
            a = p["start_ms"] / 1000
            b = bl[k + 1]["start_ms"] / 1000 if k + 1 < len(bl) else fim_b
            txt = " ".join((r"{\c&H0AD6FF&}" + tela(q["text"]) + r"{\c&HFFFFFF&}") if j == k else tela(q["text"])
                           for j, q in enumerate(bl))
            ev.append(f"Dialogue: 0,{ts_ass(a)},{ts_ass(b)},L,,0,0,0,,{{\\an5\\pos(540,1320)\\fscx100\\fscy100}}{txt}")
    WORK.mkdir(exist_ok=True)
    (WORK / "legenda.ass").write_text(cab + "\n".join(ev) + "\n")
    (EP / "captions.srt").write_text("\n".join(srt))
    print("blocos:", n, "eventos:", len(ev))


def _audio(com_musica: bool) -> Path:
    """Voz, efeitos e (no YouTube) trilha ~17 dB abaixo; nivelado em duas passadas a −14 LUFS e −2,0 dBTP."""
    kit = RAIZ / "data/sfx/kit"
    sync = {r["file"].removeprefix("sounds/").removesuffix(".wav"): r["sync"]["at"]
            for r in json.loads((kit / "sounds.json").read_text())["sounds"]}
    ins = ["-i", str(AQUI / "narracao-final.wav")]
    filt = ["[0:a]aresample=48000,aformat=channel_layouts=stereo[voz]"]
    nomes = ["[voz]"]
    if com_musica:
        ins += ["-ss", str(MUSICA_INICIO), "-i", str(MUSICA)]
        filt.append("[1:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.03,volume=-17.5dB[mus]")
        nomes.append("[mus]")
    for i, (t, nome, db) in enumerate(EFEITOS):
        if nome not in sync:
            sys.exit(f"efeito não existe no kit: {nome}")
        ms = max(0, int((t - sync[nome]) * 1000))
        ins += ["-i", str(kit / "sounds" / f"{nome}.wav")]
        filt.append(f"[{len(nomes)}:a]aresample=48000,aformat=channel_layouts=stereo,volume={db}dB,adelay={ms}|{ms}[e{i}]")
        nomes.append(f"[e{i}]")
    filt.append(f"{''.join(nomes)}amix=inputs={len(nomes)}:normalize=0:duration=first,atrim=duration={TOTAL:.3f}[a]")
    WORK.mkdir(exist_ok=True)
    bruto = WORK / ("mix-musica.wav" if com_musica else "mix-sem-musica.wav")
    sh(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(filt), "-map", "[a]", str(bruto)])
    medida = sh(["ffmpeg", "-hide_banner", "-i", str(bruto), "-af", "loudnorm=I=-14:TP=-2.0:LRA=11:print_format=json", "-f", "null", "-"])
    m = json.loads(medida[medida.rindex("{"):medida.rindex("}") + 1])
    final = bruto.with_name(bruto.stem + "-14.wav")
    sh(["ffmpeg", "-v", "error", "-y", "-i", str(bruto), "-af",
        f"loudnorm=I=-14:TP=-2.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
        f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000,"
        f"alimiter=limit=0.79:level=0,afade=t=in:d=0.02,afade=t=out:st={TOTAL - 0.04:.3f}:d=0.04", str(final)])
    print("efeitos:", len(EFEITOS))
    return final


def video(versao: str, com_musica: bool) -> None:
    from app.pipeline.bench.runner import cpu_probe

    destino = AQUI / "saida" / f"preview-v{versao}.mp4"
    if destino.exists():
        sys.exit(f"{destino.name} já existe; escolha outra versão")
    if not PLANOS:
        sys.exit("PLANOS vazio: escolha os trechos do Muse antes")
    sonda = cpu_probe()
    print("sonda de CPU:", sonda, "s", flush=True)
    if sonda > 0.3:
        sys.exit("CPU limitada: não montei")
    filt = []
    for i, (t0, src, vel) in enumerate(PLANOS):
        t1 = PLANOS[i + 1][0] if i + 1 < len(PLANOS) else TOTAL
        fonte = (t1 - t0) * vel
        print(f"plano {i + 1:2d}: {t0:6.2f}–{t1:6.2f} s ← muse {src:6.2f}–{src + fonte:6.2f} s" + (f" (vel. {vel:.2f})" if vel != 1 else ""))
        filt.append(f"[0:v]trim=start={src:.3f}:duration={fonte + 0.2:.3f},setpts=(PTS-STARTPTS)/{vel},scale=1080:1920:flags=lanczos,"
                    f"setsar=1,fps={FPS},tpad=stop_mode=clone:stop_duration=1,trim=duration={t1 - t0:.3f},setpts=PTS-STARTPTS[c{i}]")
    n = len(PLANOS)
    filt.append("".join(f"[c{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[base]")
    filt.append("[base][1:v]overlay=0:0:eof_action=pass[o]")
    ass_path = str(WORK / "legenda.ass").replace(":", r"\:")
    filt.append(f"[o]ass='{ass_path}',format=yuv420p[vout]")
    audio = _audio(com_musica)
    destino.parent.mkdir(exist_ok=True)
    sh(["ffmpeg", "-v", "error", "-y", "-i", str(MUSE), "-framerate", str(FPS), "-i", str(WORK / "hud/%04d.png"),
        "-i", str(audio), "-filter_complex", ";".join(filt), "-map", "[vout]", "-map", "2:a",
        "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-movflags", "+faststart", str(destino)])
    print("prévia:", destino.relative_to(RAIZ), f"({TOTAL:.2f} s)")


def remixar(origem: str, versao: str, com_musica: bool) -> None:
    """Mesma imagem de preview-v<origem>.mp4 (cópia do vídeo), áudio refeito em preview-v<versao>.mp4."""
    fonte = AQUI / "saida" / f"preview-v{origem}.mp4"
    destino = AQUI / "saida" / f"preview-v{versao}.mp4"
    if destino.exists():
        sys.exit(f"{destino.name} já existe; escolha outra versão")
    audio = _audio(com_musica)
    sh(["ffmpeg", "-v", "error", "-n", "-i", str(fonte), "-i", str(audio), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", str(destino)])
    print("prévia:", destino.relative_to(RAIZ), "com trilha" if com_musica else "sem trilha")


if __name__ == "__main__":
    comando = sys.argv[1] if len(sys.argv) > 1 else ""
    if comando == "hud":
        hud()
    elif comando == "ass":
        ass()
    elif comando == "audio" and len(sys.argv) > 3:
        remixar(sys.argv[2], sys.argv[3], "--sem-musica" not in sys.argv)
    elif comando == "video" and len(sys.argv) > 2:
        video(sys.argv[2], "--sem-musica" not in sys.argv)
    else:
        sys.exit(__doc__)
