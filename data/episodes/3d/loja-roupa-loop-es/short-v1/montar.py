# ruff: noqa: E501  (legendas e filtros em strings)
"""Montagem do Short loja-roupa-loop-es (versão em espanhol do loja-roupa-loop-pt, mesmo vídeo do Muse): vídeo do Muse + voz do Caio + barra DESEJO / IMPULSO,
placas e legenda em blocos.

Base: data/episodes/sono-3h-loop-pt/short-v1/montar.py. Lê `tempos-final.json` (vp short ritmo) e prende cada
plano, placa e nível da barra a uma palavra. Da raiz do projeto, com .venv/bin/python -I:
  hud       barra e placas quadro a quadro (work/hud/%04d.png, PNG transparente 1080x1100); roda com o
            python3 do sistema sem -I (o Pillow está no site do usuário; o .venv não tem)
  ass       legenda em blocos (work/legenda.ass) e captions.srt do episódio
  video N   prévia em saida/preview-vN.mp4 (nunca sobrescreve); com --sem-musica, o corte do Reel
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[4]
sys.path.insert(0, str(RAIZ))
EP = AQUI.parent
WORK = AQUI / "work"
TEMPOS = json.loads((AQUI / "tempos-final.json").read_text())
FPS = 30
MUSE = EP.parent / "loja-roupa-loop-pt/muse/muse-v1.mp4"  # o mesmo vídeo da versão pt
MUSICA = RAIZ / "data/music/shorts/musicas/01-champion-hiphop.mp3"
FONTE = "/usr/share/fonts/opentype/inter/Inter-Black.otf"


def _p(fala: int, texto: str, n: int = 0) -> dict:
    return [p for p in TEMPOS["cenas"][fala - 1]["palavras"] if p["text"] == texto][n]


def palavra(fala: int, texto: str, n: int = 0) -> float:
    """Início (s) da n-ésima ocorrência de `texto` na fala `fala`."""
    return _p(fala, texto, n)["start_ms"] / 1000


def inicio(fala: int) -> float:
    return TEMPOS["cenas"][fala - 1]["inicio"] / 1000


# O vídeo acaba 80 ms depois do "isso" e volta ao quadro 0 (loop).
TOTAL = _p(8, "eso")["end_ms"] / 1000 + 0.08

# (início no vídeo, segundo do muse-v1.mp4 onde o plano começa, velocidade) — cada plano vai até o início do
# seguinte. Trechos escolhidos nas folhas work/folha-*.png. Cortes do Muse: 3,03 · 10,03 · 13,1 · 16,53 · 20,03 ·
# 23,43 · 26,57 · 30,03 · 33,43 · 36,2.
# (início no vídeo, segundo do muse-v1.mp4, velocidade). Acertados contra as falas em espanhol (16/12), 1,4 s mais
# longas que as do pt: a careta da etiqueta (Muse ~6,1 s) cai no "precio"; a f6 usa também o trecho 26,6–30 s (ele
# anda com a pilha), que a versão pt não usou; nenhum plano cruza um corte do Muse (3,03 · 10,03 · 13,1 · 16,53 · 20,03 ·
# 23,43 · 26,57 · 30,03 · 33,43 · 36,2).
PLANOS: list[tuple[float, float, float]] = [
    (0.0, 0.0, 3.0 / inicio(2)),  # f1: loja cheia (os 3 s do Muse esticados até a f2: ~0,71)
    (inicio(2), 3.56, 1.0),  # f2: loja vazia; a etiqueta e a careta no "precio"
    (palavra(2, "irías."), 8.3, 1.0),  # sai pela porta
    (inicio(3), 10.0, 1.95 / (palavra(3, "escasez") - inicio(3))),  # f3: loja cheia; para em 11,95 s (nuca desfocada em 12,0)
    (palavra(3, "escasez"), 13.1, 1.0),  # estoque lotado; a vendedora pendura poucas peças
    (palavra(4, "gente"), 16.53, 3.42 / (palavra(5, "música") - palavra(4, "gente"))),  # a turma corre para a arara (para antes de 20,03)
    (palavra(5, "música"), 20.03, 1.0),  # f5: close com as luzes; a calculadora some (vai até 23,26)
    (palavra(5, "de"), 23.43, 1.0),  # f6: sorri e joga mais uma peça no braço
    (palavra(6, "decides"), 26.62, 1.0),  # anda pela loja com a pilha, sorrindo ("por impulso")
    (inicio(7), 30.03, 1.0),  # f7: fila do caixa
    (inicio(8) - 2.77, 33.43, 1.0),  # meias e boné no expositor
    (inicio(8), 36.22, 1.0),  # f8: sai com as sacolas
]

# Nível da barra (0 a 1) nos momentos-chave; entre eles, curva suave.
NIVEL = [
    (0.0, 1.0), (inicio(2), 1.0), (palavra(2, "irías."), 0.06),
    (inicio(3), 0.06), (TEMPOS["cenas"][2]["fim"] / 1000, 0.25),
    (palavra(4, "ropa."), 0.5), (TEMPOS["cenas"][4]["fim"] / 1000, 0.68),
    (palavra(6, "impulso."), 0.86), (palavra(7, "mano."), 0.93), (palavra(8, "llena."), 1.0), (TOTAL, 1.0),
]
PISCA = (palavra(6, "impulso."), inicio(7))  # borda piscando no vermelho
BRILHO = [(0.0, inicio(2)), (palavra(8, "llena."), TOTAL)]  # barra cheia, dourada, com estrelinhas

# (texto, estilo, y do centro, entra, sai)
PLACAS = [
    ("DEMASIADO CARO", "balao", 760, palavra(2, "precio"), inicio(3)),
    ("PRUEBA SOCIAL", "placa", 600, palavra(3, "prueba"), inicio(4)),
    ("ESCASEZ ARTIFICIAL", "placa", 740, palavra(3, "escasez"), inicio(4)),
    ("COMPRA IMPULSIVA", "placa", 1000, palavra(7, "accesorios"), inicio(8)),  # abaixo do rosto no close das meias (a camada vai até y=1100)
]


def _fim(fala: int, texto: str, n: int = 0) -> float:
    return _p(fala, texto, n)["end_ms"] / 1000


# Efeitos do SFX Kit (CC0): (momento em s, som, dB). O momento é o do sync do som (sounds.json), não o do início do arquivo.
EFEITOS: list[tuple[float, str, float]] = [
    # f1: música estourando: grave pulsando no ritmo
    *[(0.02 + 0.5 * k, "booms-and-bass/bass-808-short", -13) for k in range(7) if 0.02 + 0.5 * k < inicio(2) - 0.1],
    (palavra(1, "volumen"), "impacts/impact-medium-firm", -15),
    # f2: a loja vazia e quieta (a trilha some), entra, etiqueta, "caro demais", sai
    (inicio(2) - 0.03, "digital/digital-power-down", -14),
    (palavra(2, "lugar"), "everyday-props/props-shop-bell", -15),
    (palavra(2, "silencio,"), "foley/foley-fabric-slide", -14),
    (palavra(2, "precio"), "notifications/notification-failure-wobble", -12),
    (palavra(2, "precio") + 0.02, "pops/pop-medium-in", -15),
    (palavra(2, "irías."), "whooshes/whoosh-fast-soft", -16),
    # f3: a loja cheia de novo; placas
    (inicio(3), "whooshes/whoosh-medium-soft", -14),
    (palavra(3, "prueba"), "impacts/impact-medium-firm", -13),
    (palavra(3, "prueba") + 0.02, "pops/pop-large-in", -15),
    (palavra(3, "escasez"), "impacts/impact-medium-firm", -13),
    (palavra(3, "escasez") + 0.02, "pops/pop-large-in", -15),
    (palavra(3, "escasez") + 0.05, "swipes/swipe-fast-firm", -16),
    # f4: poucas peças na arara, a turma corre, olhos brilhando
    (palavra(4, "Pocas"), "foley/foley-fabric-touch", -15),
    (palavra(4, "prendas"), "foley/foley-fabric-touch", -15),
    (palavra(4, "perchero"), "foley/foley-fabric-touch", -15),
    (palavra(4, "gente"), "whooshes/whoosh-fast-medium", -15),
    (palavra(4, "todos"), "shimmers/shimmer-short-sparkle", -15),
    # f5: música alta de novo; calculadora aparece, gira e some
    (palavra(5, "música"), "whooshes/whoosh-medium-soft", -14),
    *[(palavra(5, "música") + 0.5 * k, "booms-and-bass/bass-808-short", -15) for k in range(4)],
    (palavra(5, "música") + 1.47, "pops/pop-small-in", -14),
    (palavra(5, "música") + 1.97, "bounce-spin-zoom/move-spin", -16),
    (palavra(5, "música") + 2.97, "appear-and-vanish/appear-poof", -12),
    # f6: joga mais uma peça no braço; a barra fica vermelha e pisca
    (palavra(6, "decides"), "foley/foley-fabric-slide", -14),
    (palavra(6, "impulso."), "notifications/notification-alert-clear", -14),
    # f7: fila lenta, golpe final, meias e boné
    (inicio(7), "whooshes/whoosh-medium-soft", -14),
    (palavra(7, "lenta"), "time/time-clock", -17),
    (palavra(7, "golpe"), "cinematic-hits/cinematic-drum-big", -15),
    (palavra(7, "accesorios"), "impacts/impact-medium-firm", -13),
    (palavra(7, "accesorios") + 0.02, "pops/pop-large-in", -15),
    (inicio(8) - 2.45, "foley/foley-fabric-touch", -13),
    (inicio(8) - 1.2, "foley/foley-fabric-touch", -13),
    (palavra(7, "mano."), "money/money-register", -14),
    # f8: sai com as sacolas; a barra enche e brilha
    (inicio(8), "everyday-props/props-shop-bell", -14),
    (palavra(8, "saliste"), "foley/foley-paper-slide", -14),
    (palavra(8, "llena."), "notifications/notification-success-sparkle", -13),
    (palavra(8, "llena.") + 0.02, "shimmers/shimmer-medium-bright", -16),
]
SEM_TRILHA = (inicio(2), inicio(3))  # "vazio e silencioso": a trilha some e volta com a loja cheia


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
    paradas = [(0.0, (61, 220, 132)), (0.4, (255, 210, 63)), (0.65, (255, 140, 26)), (0.82, (255, 59, 48)), (1.0, (255, 40, 40))]
    for (a, ca), (b, cb) in zip(paradas, paradas[1:], strict=False):
        if a <= v <= b:
            x = (v - a) / (b - a)
            return tuple(int(ca[i] + (cb[i] - ca[i]) * x) for i in range(3))  # type: ignore[return-value]
    return paradas[-1][1]


def _estrela(d, cx: float, cy: float, r: float, cor_: tuple) -> None:
    pts = []
    for k in range(8):
        ang = math.pi / 4 * k - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.28
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=cor_)


def _placa(img, texto: str, estilo: str, y: int, escala: float) -> None:
    from PIL import Image, ImageDraw, ImageFont

    f = ImageFont.truetype(FONTE, 66)
    larg = int(f.getlength(texto)) + 80
    alt = 120
    c = Image.new("RGBA", (larg + 40, alt + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    if estilo == "balao":
        d.rounded_rectangle((20, 20, 20 + larg, 20 + alt), radius=60, fill=(255, 255, 255, 255), outline=(30, 24, 20, 255), width=6)
        tinta = (220, 38, 38, 255)
    else:
        d.rounded_rectangle((26, 28, 26 + larg, 28 + alt), radius=22, fill=(0, 0, 0, 110))
        d.rounded_rectangle((20, 20, 20 + larg, 20 + alt), radius=22, fill=(255, 214, 0, 255), outline=(20, 20, 20, 255), width=6)
        tinta = (20, 20, 20, 255)
    d.text((20 + larg / 2, 20 + alt / 2 + 2), texto, font=f, fill=tinta, anchor="mm")
    if escala != 1:
        c = c.resize((max(1, int(c.width * escala)), max(1, int(c.height * escala))))
    img.alpha_composite(c, (int(540 - c.width / 2), int(y - c.height / 2)))


def hud() -> None:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    pasta = WORK / "hud"
    pasta.mkdir(parents=True, exist_ok=True)
    rotulo = ImageFont.truetype(FONTE, 44)
    x0, x1, y0, y1 = 170, 910, 372, 432
    n = math.ceil(TOTAL * FPS)
    for q in range(n):
        t = q / FPS
        img = Image.new("RGBA", (1080, 1100), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.text((540, 336), "DESEO / IMPULSO", font=rotulo, fill=(255, 255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, 255))
        v = nivel(t)
        brilha = any(a <= t < b for a, b in BRILHO)
        preench = (255, 205, 40) if brilha else cor(v)
        if brilha:
            halo = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(halo).rounded_rectangle((x0 - 14, y0 - 14, x1 + 14, y1 + 14), radius=40, fill=(255, 210, 60, 170))
            img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(14)))
            d = ImageDraw.Draw(img)
        d.rounded_rectangle((x0, y0, x1, y1), radius=30, fill=(15, 15, 22, 190))
        fim = x0 + 6 + (x1 - x0 - 12) * max(v, 0.0)
        if fim > x0 + 30:
            d.rounded_rectangle((x0 + 6, y0 + 6, fim, y1 - 6), radius=24, fill=(*preench, 255))
            d.rounded_rectangle((x0 + 14, y0 + 10, fim - 8, y0 + 22), radius=6, fill=(255, 255, 255, 70))
        pisca = PISCA[0] <= t < PISCA[1] and int(t * 8) % 2 == 0
        d.rounded_rectangle((x0, y0, x1, y1), radius=30, outline=(255, 59, 48, 255) if pisca else (255, 255, 255, 255), width=6)
        if brilha:
            for k in range(7):
                fase = (t * 2.2 + k * 0.37) % 1.0
                r = 18 * math.sin(math.pi * fase)
                cx = x0 + 40 + (x1 - x0 - 80) * ((k * 0.61) % 1.0)
                cy = y0 - 22 + (y1 - y0 + 44) * (k % 2)
                if r > 2:
                    _estrela(d, cx, cy, r, (255, 248, 200, 255))
        for texto, estilo, y, a, b in PLACAS:
            if a <= t < b:
                x = min((t - a) / 0.15, 1.0)
                escala = 0.6 + 0.4 * x + 0.08 * math.sin(math.pi * x)
                _placa(img, texto, estilo, y, escala)
        img.save(pasta / f"{q:04d}.png", compress_level=1)
    print("hud:", n, "quadros")


LIGA = {'al', 'de', 'la', 'las', 'se', 'y', 'que', 'su', 'un', 'si', 'en', 'el', 'te', 'por', 'con', 'esa', 'lo', 'tu', 'a', 'los', 'del', 'una'}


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
    return txt.upper().replace("{", "(").replace("}", ")")


def ass() -> None:
    cab = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,Inter ExtraBold,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,9,2,5,60,140,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev, srt, n = [], [], 0
    todos = [bl for cena in TEMPOS["cenas"] for bl in blocos(cena["palavras"])]
    for i_bl, bl in enumerate(todos):
        proximo = todos[i_bl + 1][0]["start_ms"] / 1000 if i_bl + 1 < len(todos) else TOTAL
        ini_b, fim_b = bl[0]["start_ms"] / 1000, min(bl[-1]["end_ms"] / 1000, proximo)
        n += 1
        srt.append(f"{n}\n{ts_srt(ini_b)} --> {ts_srt(fim_b)}\n{' '.join(p['text'] for p in bl)}\n")
        for k, p in enumerate(bl):
            a = p["start_ms"] / 1000
            b = bl[k + 1]["start_ms"] / 1000 if k + 1 < len(bl) else min(p["end_ms"] / 1000 + 0.12, proximo)
            txt = " ".join((r"{\c&H00D4FF&}" + tela(q["text"]) + r"{\c&HFFFFFF&}") if j == k else tela(q["text"])
                           for j, q in enumerate(bl))
            ev.append(f"Dialogue: 0,{ts_ass(a)},{ts_ass(b)},L,,0,0,0,,{{\\an5\\pos(540,1270)}}{txt}")
    WORK.mkdir(exist_ok=True)
    (WORK / "legenda.ass").write_text(cab + "\n".join(ev) + "\n")
    (EP / "captions.srt").write_text("\n".join(srt))
    print("blocos:", n, "eventos:", len(ev))


def _audio(com_musica: bool) -> Path:
    """Voz, efeitos e (no YouTube) trilha ~12 dB abaixo; nivelado em duas passadas a −14 LUFS e −2,0 dBTP
    (−1,5 dava −1,4 no MP4)."""
    kit = RAIZ / "data/sfx/kit"
    sync = {r["file"].removeprefix("sounds/").removesuffix(".wav"): r["sync"]["at"]
            for r in json.loads((kit / "sounds.json").read_text())["sounds"]}
    ins = ["-i", str(AQUI / "narracao-final.wav")]
    filt = ["[0:a]aresample=48000,aformat=channel_layouts=stereo[voz]"]
    nomes = ["[voz]"]
    if com_musica:
        a, b = SEM_TRILHA
        ins += ["-i", str(MUSICA)]
        filt.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=-17.5dB,"
                    f"volume=0:enable='between(t,{a:.3f},{b:.3f})'[mus]")
        nomes.append("[mus]")
    for i, (t, nome, db) in enumerate(EFEITOS):
        if nome not in sync:
            sys.exit(f"efeito não existe no kit: {nome}")
        ms = max(0, int((t - sync[nome]) * 1000))
        ins += ["-i", str(kit / "sounds" / f"{nome}.wav")]
        filt.append(f"[{len(nomes)}:a]aresample=48000,aformat=channel_layouts=stereo,volume={db}dB,adelay={ms}|{ms}[e{i}]")
        nomes.append(f"[e{i}]")
    filt.append(f"{''.join(nomes)}amix=inputs={len(nomes)}:normalize=0:duration=first,atrim=duration={TOTAL:.3f}[a]")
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
        sys.exit("planos.json vazio: escolha os trechos do Muse antes")
    sonda = cpu_probe()
    print("sonda de CPU:", sonda, "s", flush=True)
    if sonda > 0.3:
        sys.exit("CPU limitada: não montei")
    filt = []
    for i, (t0, src, vel) in enumerate(PLANOS):
        t1 = PLANOS[i + 1][0] if i + 1 < len(PLANOS) else TOTAL
        fonte = (t1 - t0) * vel
        print(f"plano {i + 1:2d}: {t0:6.2f}–{t1:6.2f} s ← muse {src:6.2f}–{src + fonte:6.2f} s" + (f" (vel. {vel})" if vel != 1 else ""))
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
