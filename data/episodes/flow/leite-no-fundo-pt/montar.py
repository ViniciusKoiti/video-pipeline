"""Montagem do Short leite-no-fundo-pt (clipes do Flow): trechos presos às palavras da fala, HUD da barra
CARRINHO (R$), placas, linha pontilhada, legenda com as palavras-chave do dono, rodapé, trilha e efeitos.

Na raiz do auto-play, com o python3 do sistema (precisa do Pillow, que o .venv não tem):

  python3 data/episodes/flow/leite-no-fundo-pt/montar.py trechos
  python3 data/episodes/flow/leite-no-fundo-pt/montar.py render v1
  python3 data/episodes/flow/leite-no-fundo-pt/montar.py render v2 v1   # reaproveita o mudo e o HUD da v1
  python3 data/episodes/flow/leite-no-fundo-pt/montar.py reel v2        # vN-reel.mp4: mesma imagem, sem a trilha

Lê `saida/final/tempos-final.json` e `narracao-final.wav` (do `vp short ritmo --saida saida/final`). Grava em
`saida/`: o vídeo mudo, o HUD (quadros PNG), a legenda, `vN.mp4` (mestre) e `vN-leve.mp4`. Molde: o `montar.py`
do pensar-demais-pt e a `montar_final.py` do nomear-o-que-sente-pt. Decisões do dono no `roteiro.md`.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[3]
SAIDA = AQUI / "saida"
VOZ = SAIDA / "final"
FONTES = Path("/usr/share/fonts/opentype/inter")
FPS = 30
CAUDA = 0.12  # o loop volta para o começo logo depois de "É por isso" (forma, item 9: até 0,5 s)
X_CENTRO = 500  # meio da área segura (60 px à esquerda, 140 à direita)
AMPLIA = "scale=1080:1920:flags=lanczos,unsharp=5:5:0.5:5:5:0"
KIT = RAIZ / "data" / "sfx" / "kit" / "sounds"
TRILHA = RAIZ / "data" / "music" / "shorts" / "musicas" / "01-champion-hiphop.mp3"  # YouTube Audio Library
TRILHA_DE = 17.89  # primeiro bumbo (LEIA.md da pasta)
TRILHA_GANHO_DB = -11.5  # o trecho mede −10,5 LUFS: a batida fica perto de −22 LUFS sob a voz
DUCKING = "sidechaincompress=threshold=0.05:ratio=4:attack=20:release=300"

Ancora = str | tuple[int, str] | tuple[int, str, float]
# (clipe, de, até no clipe em s, onde o trecho termina no vídeo). Âncora "fN": o corte depois da fala N;
# (fala, palavra[, ajuste]): o instante em que a palavra começa. O trecho começa onde o anterior terminou.
TRECHOS: list[tuple[str, float, float, Ancora]] = [
    ("c1", 0.00, 2.40, "f1"),  # a porta abre, ele entra; pão e leite na porta: "que o pão e o leite nunca…"
    ("c1", 2.55, 4.90, (2, "você")),  # as mãos pegam o pão e o leite: "Se o básico ficasse logo na porta,"
    ("c1", 5.00, 6.30, (2, "saía")),  # o sorriso: "você entrava, pegava e"
    ("c1", 7.60, 8.80, "f2"),  # ele sai pela porta: "saía em um minuto."
    ("c2", 0.20, 2.30, (3, "mercado", -0.12)),  # câmera baixa no cesto e na geladeira: "Por isso existe o layout…"
    ("c2", 4.98, 7.40, (3, "pra")),  # do alto, as coisas vão para o fundo: "O mercado empurra… lá pro fundo"
    ("c2", 2.60, 3.60, (3, "atravessar")),  # queixo caído: "pra te obrigar a"
    ("c2", 7.50, 9.50, "f3"),  # empurra o carrinho corredor adentro: "atravessar a loja inteira."
    ("c3b", 0.20, 2.35, (4, "ficam")),  # de frente, o carrinho anda: "No caminho, os produtos mais caros"
    ("c3b", 2.45, 4.90, "f4"),  # os pacotes pulam da prateleira: "ficam exatamente na altura dos seus olhos."
    ("c3b", 5.60, 7.20, (5, "o")),  # o carrinho enche, visto de cima: "Quando você chega no pão,"
    ("c3b", 7.45, 10.00, "f5"),  # na padaria, confuso: "o carrinho já tá cheio do que nem tava na lista."
    ("c4", 0.30, 1.55, (6, "o")),  # a fila: "E na fila do caixa,"
    ("c4", 1.55, 2.45, (6, "doces")),  # ainda na fila, olhando os doces: "o golpe final:"
    ("c4", 2.55, 4.95, "f6"),  # a mão joga o doce no carrinho: "doces e salgadinhos enquanto você espera."
    ("c4", 5.30, 6.60, (7, "mas")),  # o cupom começa a sair: "Você foi comprar um pão,"
    ("c4", 7.45, 8.25, (7, "mês")),  # o choque: "mas levou a compra do"
    ("c4", 6.45, 7.40, "fim"),  # o cupom amontoado: "mês. É por isso"
]
# trecho com a placa "Bakery" e as plaquinhas de pseudo-letra no alto (c2, vista alta): borrar esta faixa
BORRAR = {5: (120, 90, 840, 210)}  # índice do trecho em TRECHOS (0 = o primeiro) -> x, y, largura, altura

PALAVRAS_CHAVE = [["entrada"], ["layout", "de", "varejo"], ["altura", "dos", "olhos"], ["compra", "do", "mês"]]
AMARELO, BRANCO, BORDA = "&H0000E6FF&", "&H00FFFFFF&", "&H00101010&"
Y_LEGENDA, Y_RODAPE = 1240, 1412
LETRAS = 17
RODAPE = (  # sem "exemplo ilustrativo": o dono tirou a frase em 2026-12-16
    "O FRIO TAMBÉM PESA: O LEITE CHEGA REFRIGERADO PELOS FUNDOS\\N"
    "FONTES: NPR (2014), SEBRAE (2016)"
)


# ---------- tempos da fala ----------


def tempos() -> dict:
    return json.loads((VOZ / "tempos-final.json").read_text(encoding="utf-8"))


def norm(texto: str) -> str:
    return re.sub(r"[.,:;?!\"“”]", "", texto).lower()


def cortes() -> list[float]:
    cenas = tempos()["cenas"]
    meio = [
        round((a["fim"] + b["inicio"]) / 2000 * FPS) / FPS for a, b in zip(cenas, cenas[1:], strict=False)
    ]
    return [0.0, *meio, round((cenas[-1]["fim"] / 1000 + CAUDA) * FPS) / FPS]


def dita(fala: int, palavra: str, vez: int = 1) -> float:
    achadas = [p["start_ms"] / 1000 for p in tempos()["cenas"][fala - 1]["palavras"] if norm(p["text"]) == palavra]
    if len(achadas) < vez:
        sys.exit(f"palavra {palavra!r} (vez {vez}) não está na fala {fala}")
    return achadas[vez - 1]


def ancora(a: Ancora) -> float:
    if a == "fim":
        return cortes()[-1]
    if isinstance(a, str):
        return cortes()[int(a[1:])]
    ajuste = a[2] if len(a) > 2 else 0.0
    return round((dita(a[0], a[1]) + ajuste) * FPS) / FPS


def trechos() -> list[tuple[Path, float, float, float, float]]:
    saida, inicio = [], 0.0
    for k, (clipe, de, ate, a) in enumerate(TRECHOS):
        fim_s = ancora(a)
        fator = (fim_s - inicio) / (ate - de)
        aviso = "" if 0.8 <= fator <= 1.25 else "  <-- AVISO: fora de 0,80–1,25"
        print(f"{k:2d} {clipe:3s} {de:5.2f}–{ate:5.2f} -> {inicio:6.2f}–{fim_s:6.2f} s  x{fator:.2f}{aviso}")
        saida.append((AQUI / f"{clipe}.mp4", de, ate, inicio, fim_s))
        inicio = fim_s
    return saida


# ---------- HUD, placas e linha (quadros PNG com transparência) ----------


def fonte(nome: str, tam: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTES / nome), tam)


def passos_barra() -> list[tuple[float, int]]:
    """(instante, valor) da barra: valores do roteiro do dono (inventados; sem aviso na tela, decisão do dono)."""
    c = cortes()
    return [
        (0.0, 0),
        (dita(2, "pegava"), 14),
        (dita(3, "layout"), 0),
        (dita(4, "exatamente"), 14),
        (dita(4, "olhos"), 45),
        (dita(5, "chega"), 89),
        (dita(5, "pão") + 0.25, 118),
        (dita(6, "salgadinhos") + 0.3, 127),
        (dita(7, "compra"), 135),
        (c[-1] + 1, 135),
    ]


def valor_em(t: float) -> float:
    passos = passos_barra()
    atual = 0.0
    for (t0, v0), (t1, _) in zip(passos, passos[1:], strict=False):
        if t >= t0:
            anterior = atual
            atual = v0
            if t - t0 < 0.35 and t < t1:  # sobe ou desce em 0,35 s, com freio no fim
                x = (t - t0) / 0.35
                atual = anterior + (v0 - anterior) * (1 - (1 - x) ** 3)
    return atual


def cor_barra(v: float) -> tuple[int, int, int]:
    if v >= 130:
        return (235, 48, 48)
    if v >= 30:
        return (255, 150, 30)
    return (60, 200, 90)


def alerta(t: float) -> bool:
    """A barra pisca: zerada no layout de varejo e estourada no fim."""
    em_alerta = dita(3, "layout") <= t < dita(3, "mercado") or t >= dita(7, "compra")
    return em_alerta and int(t / 0.2) % 2 == 0


def desenhar_hud(d: ImageDraw.ImageDraw, t: float) -> None:
    v = valor_em(t)
    x0, y0, x1, y1 = X_CENTRO - 330, 300, X_CENTRO + 330, 418
    d.rounded_rectangle((x0, y0, x1, y1), 28, fill=(18, 20, 30, 225))
    if alerta(t):
        d.rounded_rectangle((x0, y0, x1, y1), 28, outline=(255, 50, 50, 255), width=8)
    d.text((x0 + 30, y0 + 16), "CARRINHO", font=fonte("Inter-Black.otf", 40), fill=(255, 255, 255, 255))
    rotulo = f"R$ {round(v)}"
    f_valor = fonte("Inter-Black.otf", 54)
    largura = d.textlength(rotulo, font=f_valor)
    cor_txt = (255, 70, 70, 255) if v >= 130 else (255, 255, 255, 255)
    d.text((x1 - 30 - largura, y0 + 8), rotulo, font=f_valor, fill=cor_txt)
    bx0, by0, bx1, by1 = x0 + 30, y0 + 80, x1 - 30, y0 + 100
    d.rounded_rectangle((bx0, by0, bx1, by1), 10, fill=(70, 74, 90, 255))
    cheio = bx0 + (bx1 - bx0) * min(v, 150) / 150
    if cheio > bx0 + 20:
        d.rounded_rectangle((bx0, by0, cheio, by1), 10, fill=(*cor_barra(v), 255))


def placas() -> list[tuple[str, float, float]]:
    c = cortes()
    return [
        ("LAYOUT DE VAREJO", dita(3, "layout"), dita(3, "mercado") - 0.05),
        ("ALTURA DOS OLHOS", dita(4, "altura") - 0.15, c[4] - 0.05),
        ("COMPRA POR IMPULSO", dita(6, "doces") - 0.1, c[6] - 0.05),
    ]


def desenhar_placa(quadro: Image.Image, texto: str, t: float, de: float, ate: float) -> None:
    if not de <= t < ate:
        return
    idade, resto = t - de, ate - t
    escala = 0.6 + 0.48 * min(idade / 0.15, 1) if idade < 0.15 else max(1.0, 1.08 - (idade - 0.15) / 0.1 * 0.08)
    alfa = min(1.0, resto / 0.15)
    f = fonte("Inter-Black.otf", round(64 * escala))
    medir = ImageDraw.Draw(quadro)
    larg = medir.textlength(texto, font=f) + 2 * round(36 * escala)
    alt = round(110 * escala)
    cx, cy = X_CENTRO, 600
    camada = Image.new("RGBA", quadro.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    d.rounded_rectangle((cx - larg / 2, cy - alt / 2 + 10, cx + larg / 2, cy + alt / 2 + 10), 26, fill=(0, 0, 0, 110))
    d.rounded_rectangle((cx - larg / 2, cy - alt / 2, cx + larg / 2, cy + alt / 2), 26, fill=(255, 210, 31, 255))
    d.text((cx, cy), texto, font=f, fill=(24, 24, 24, 255), anchor="mm")
    if alfa < 1:
        camada.putalpha(camada.getchannel("A").point(lambda a: round(a * alfa)))
    quadro.alpha_composite(camada)


ROTA = [(560, 1500), (360, 1300), (700, 1100), (360, 900), (700, 720), (540, 520)]


def desenhar_rota(d: ImageDraw.ImageDraw, t: float) -> None:
    """Linha vermelha pontilhada em zigue-zague, da entrada ao fundo, sobre a vista alta (trecho 6)."""
    _, _, _, ini, fim = trechos_cache()[5]
    if not ini <= t < fim:
        return
    progresso = min(1.0, max(0.0, (t - ini - 0.2) / 1.6))
    trechos_rota = list(zip(ROTA, ROTA[1:], strict=False))
    total = sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in trechos_rota)
    falta = total * progresso
    for a, b in trechos_rota:
        comp = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        usar = min(comp, falta)
        passo = 0.0
        while passo < usar:
            p0 = passo / comp
            p1 = min(passo + 34, usar) / comp
            seg = (a[0] + (b[0] - a[0]) * p0, a[1] + (b[1] - a[1]) * p0, a[0] + (b[0] - a[0]) * p1, a[1] + (b[1] - a[1]) * p1)
            d.line(seg, fill=(20, 0, 0, 160), width=20)
            d.line(seg, fill=(255, 45, 45, 255), width=12)
            passo += 56
        falta -= usar
        if falta <= 0:
            break


_CACHE: list = []


def trechos_cache() -> list:
    if not _CACHE:
        _CACHE.extend(trechos())
    return _CACHE


def hud(pasta: Path, total: float) -> None:
    if pasta.exists():
        shutil.rmtree(pasta)
    pasta.mkdir(parents=True)
    lista_placas = placas()
    sombra = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle((X_CENTRO - 330, 308, X_CENTRO + 330, 426), 28, fill=(0, 0, 0, 90))
    sombra = sombra.filter(ImageFilter.GaussianBlur(10))
    for n in range(round(total * FPS)):
        t = n / FPS
        quadro = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        desenhar_rota(ImageDraw.Draw(quadro), t)
        quadro.alpha_composite(sombra)
        desenhar_hud(ImageDraw.Draw(quadro), t)
        for texto, de, ate in lista_placas:
            desenhar_placa(quadro, texto, t, de, ate)
        quadro.save(pasta / f"{n:05d}.png", compress_level=1)
    print(pasta, round(total * FPS), "quadros")


# ---------- vídeo mudo ----------


def mudo(destino: Path) -> float:
    lista = trechos_cache()
    total = lista[-1][4]
    entradas: list[str] = []
    grafo: list[str] = []
    for k, (clipe, de, ate, ini, fim) in enumerate(lista):
        entradas += ["-i", str(clipe)]
        fator = (fim - ini) / (ate - de)
        quadros = round(fim * FPS) - round(ini * FPS)
        base = (
            f"[{k}:v]trim=start={de}:end={ate},setpts=(PTS-STARTPTS)*{fator:.5f},{AMPLIA},fps={FPS},"
            f"tpad=stop_mode=clone:stop=3,trim=end_frame={quadros},setsar=1,format=yuv420p"
        )
        if k in BORRAR:
            x, y, w, h = BORRAR[k]
            grafo.append(f"{base},split[a{k}][b{k}]")
            grafo.append(f"[b{k}]crop={w}:{h}:{x}:{y},boxblur=22:2[z{k}]")
            grafo.append(f"[a{k}][z{k}]overlay={x}:{y}[s{k}]")
        else:
            grafo.append(f"{base}[s{k}]")
    grafo.append("".join(f"[s{k}]" for k in range(len(lista))) + f"concat=n={len(lista)}:v=1:a=0[v]")
    comando = ["ffmpeg", "-loglevel", "error", "-y", *entradas, "-filter_complex", ";".join(grafo), "-map", "[v]"]
    comando += ["-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p"]
    subprocess.run([*comando, str(destino)], check=True)
    print(destino, f"{total:.2f} s")
    return total


# ---------- legenda ----------


def palavras() -> list[dict]:
    return [p for cena in tempos()["cenas"] for p in cena["palavras"]]


def seg(t: float) -> str:
    h, resto = divmod(max(t, 0), 3600)
    m, s = divmod(resto, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def limpa(texto: str) -> str:
    return re.sub(r"[.,:;!]$", "", texto).upper()


def chaves(pal: list[dict]) -> dict[int, int]:
    """Índice da palavra -> tamanho da expressão-chave que começa nela."""
    achadas = {}
    nomes = [norm(p["text"]) for p in pal]
    for expr in PALAVRAS_CHAVE:
        for i in range(len(nomes) - len(expr) + 1):
            if nomes[i : i + len(expr)] == expr:
                achadas[i] = len(expr)
    return achadas


def blocos(pal: list[dict]) -> tuple[list[list[int]], set[int]]:
    """Blocos de até 3 palavras; a expressão-chave fica inteira num bloco só."""
    inicio = chaves(pal)
    destaque = {j for i, n in inicio.items() for j in range(i, i + n)}
    saida: list[list[int]] = []
    atual: list[int] = []
    i = 0
    while i < len(pal):
        if i in inicio:
            if atual:
                saida.append(atual)
            saida.append(list(range(i, i + inicio[i])))
            atual, i = [], i + inicio[i]
            continue
        if atual and len(" ".join(limpa(pal[j]["text"]) for j in [*atual, i])) > LETRAS:
            saida.append(atual)
            atual = []
        atual.append(i)
        if len(atual) == 3 or re.search(r"[.,:;?!]$", pal[i]["text"]):
            saida.append(atual)
            atual = []
        i += 1
    return saida + ([atual] if atual else []), destaque


def ass(destino: Path, total: float) -> None:
    pal = palavras()
    grupos, destaque = blocos(pal)
    ev = []
    for g in grupos:
        ini = pal[g[0]]["start_ms"] / 1000
        prox = pal[g[-1] + 1]["start_ms"] / 1000 if g[-1] + 1 < len(pal) else total
        fim = min(prox, max(pal[g[-1]]["end_ms"] / 1000 + 0.15, ini + 0.3))
        texto = " ".join(
            f"{{\\c{AMARELO}}}{limpa(pal[j]['text'])}{{\\c{BRANCO}}}" if j in destaque else limpa(pal[j]["text"])
            for j in g
        )
        ev.append(f"Dialogue: 0,{seg(ini)},{seg(fim)},L,,0,0,0,,{{\\an5\\pos({X_CENTRO},{Y_LEGENDA})}}{texto}")
    ev.append(f"Dialogue: 0,{seg(0)},{seg(total)},F,,0,0,0,,{{\\an2\\pos({X_CENTRO},{Y_RODAPE})}}{RODAPE}")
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
Style: F,Inter ExtraBold,24,{BRANCO},&H000000FF&,{BORDA},&H00000000&,0,0,0,0,100,100,1,0,1,4,0,2,60,140,10,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    destino.write_text(cab + "\n".join(ev) + "\n", encoding="utf-8")
    fala = (pal[-1]["end_ms"] - pal[0]["start_ms"]) / 1000
    print(f"{destino.name}: {len(ev)} eventos; {len(pal)} palavras em {fala:.1f} s = {len(pal) / fala:.2f} por segundo")


# ---------- som ----------


def efeitos() -> list[tuple[float, Path, float]]:
    """(instante, arquivo do SFX Kit (CC0), ganho em dB)."""
    pop, moeda = KIT / "pops" / "pop-small-bubble.wav", KIT / "money" / "money-coin-stack.wav"
    lista = [(dita(3, "layout") - 0.15, KIT / "whooshes" / "whoosh-slow-hard.wav", -6.0)]
    for t, v in passos_barra()[3:-1]:
        if v:
            lista += [(t, pop, -8.0), (t + 0.04, moeda, -14.0)]
    lista += [
        (dita(7, "você"), KIT / "money" / "money-card-tap.wav", -6.0),
        (dita(7, "pão"), KIT / "money" / "money-register.wav", -8.0),
    ]
    return lista


def audio(total: float, voz: int = 2, trilha: bool = True) -> tuple[list[str], str]:
    """Entradas a partir do índice `voz` (no render: 0 = vídeo mudo, 1 = HUD) e o grafo até [mix].
    Sem `trilha` (corte do Reel: "Champion" só vale no YouTube), só a voz e os efeitos CC0."""
    fmt = "aformat=sample_rates=48000:channel_layouts=stereo"
    entradas = ["-i", str(VOZ / "narracao-final.wav")]
    grafo = [f"[{voz}:a]{fmt},apad,atrim=0:{total:.3f}" + (",asplit=2[voz][chave]" if trilha else "[voz]")]
    rotulos = ["[voz]"]
    proxima = voz + 1
    if trilha:
        entradas += ["-ss", f"{TRILHA_DE}", "-i", str(TRILHA)]
        grafo += [
            f"[{proxima}:a]{fmt},atrim=0:{total:.3f},volume={TRILHA_GANHO_DB}dB,afade=t=in:st=0:d=0.2,"
            f"afade=t=out:st={total - 0.2:.3f}:d=0.2[fundo]",
            f"[fundo][chave]{DUCKING}[baixo]",
        ]
        rotulos.append("[baixo]")
        proxima += 1
    for k, (t, arq, ganho) in enumerate(efeitos()):
        entradas += ["-i", str(arq)]
        ms = max(0, round(t * 1000))
        grafo.append(f"[{proxima + k}:a]{fmt},volume={ganho}dB,adelay={ms}|{ms}[e{k}]")
        rotulos.append(f"[e{k}]")
    grafo.append(f"{''.join(rotulos)}amix=inputs={len(rotulos)}:normalize=0:duration=first[mix]")
    return entradas, ";".join(grafo)


def normalizar(base: list[str], entradas: list[str], grafo_a: str) -> tuple[str, dict]:
    """Primeira passada do loudnorm (−14 LUFS, pico −1,5) e o filtro da segunda, com a medida."""
    medida = subprocess.run(
        [*base, *entradas, "-filter_complex", f"{grafo_a};[mix]loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[a]"]
        + ["-map", "[a]", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    ).stderr
    m = json.loads(medida[medida.rindex("{") : medida.rindex("}") + 1])
    norma = (
        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:"
        "linear=true,aresample=48000"
    )
    return norma, m


# ---------- render ----------


def render(versao: str, base: str | None = None) -> None:
    """Com `base`, reaproveita o vídeo mudo e os quadros do HUD dessa versão (só legenda, rodapé e som mudam)."""
    SAIDA.mkdir(exist_ok=True)
    mestre, leve = SAIDA / f"{versao}.mp4", SAIDA / f"{versao}-leve.mp4"
    if mestre.exists():
        sys.exit(f"{mestre} já existe: escolha outra versão")
    origem = base or versao
    mudo_mp4 = SAIDA / f"mudo-{origem}.mp4"
    if base:
        total = trechos_cache()[-1][4]
    else:
        total = mudo(mudo_mp4)
        hud(SAIDA / f"hud-{versao}", total)
    legenda = SAIDA / f"legenda-{versao}.ass"
    ass(legenda, total)
    entradas, grafo_a = audio(total)
    video = f"[0:v][1:v]overlay=0:0:eof_action=pass,ass={legenda}[v]"
    base = ["ffmpeg", "-hide_banner", "-i", str(mudo_mp4), "-framerate", str(FPS), "-i", str(SAIDA / f"hud-{origem}" / "%05d.png")]
    norma, m = normalizar(base, entradas, grafo_a)
    codigo = ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS)]
    som = ["-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total:.3f}"]
    subprocess.run(
        [*base[:1], "-loglevel", "error", *base[2:], *entradas, "-filter_complex", f"{video};{grafo_a};[mix]{norma}[a]"]
        + ["-map", "[v]", "-map", "[a]", *codigo, *som, str(mestre)],
        check=True,
    )
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-i", str(mestre), "-c:v", "libx264", "-crf", "25", "-preset", "fast"]
        + ["-c:a", "copy", "-movflags", "+faststart", str(leve)],
        check=True,
    )
    print(mestre, f"{total:.2f} s | mistura medida antes do ajuste: {m['input_i']} LUFS")


def reel(versao: str) -> None:
    """Corte do Instagram: a imagem de `vN.mp4` copiada sem recodificar e o som refeito sem a trilha."""
    origem, destino = SAIDA / f"{versao}.mp4", SAIDA / f"{versao}-reel.mp4"
    if destino.exists():
        sys.exit(f"{destino} já existe")
    total = trechos_cache()[-1][4]
    entradas, grafo_a = audio(total, voz=1, trilha=False)
    base = ["ffmpeg", "-hide_banner", "-i", str(origem)]
    norma, m = normalizar(base, entradas, grafo_a)
    subprocess.run(
        [*base[:1], "-loglevel", "error", *base[2:], *entradas, "-filter_complex", f"{grafo_a};[mix]{norma}[a]"]
        + ["-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k"]
        + ["-movflags", "+faststart", "-t", f"{total:.3f}", str(destino)],
        check=True,
    )
    print(destino, f"{total:.2f} s | mistura sem trilha medida antes do ajuste: {m['input_i']} LUFS")


def main() -> None:
    verbo = sys.argv[1] if len(sys.argv) > 1 else ""
    if verbo == "trechos":
        trechos()
    elif verbo == "render" and len(sys.argv) > 2:
        render(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif verbo == "reel" and len(sys.argv) > 2:
        reel(sys.argv[2])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
