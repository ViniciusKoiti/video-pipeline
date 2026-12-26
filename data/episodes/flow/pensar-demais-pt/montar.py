"""Montagem do Short pensar-demais-pt (clipes do Flow): clipes → vídeo mudo 1080x1920 com os cartões dos
degraus e da frase de Mises; depois voz, trilha e legenda pela `montar_final.py` do "nomear" (mesma forma).

Na raiz do auto-play, com o python3 do sistema (precisa do Pillow, que o .venv não tem):

  python3 data/episodes/flow/pensar-demais-pt/montar.py rascunho mudo mudo-v1.mp4
  python3 data/episodes/flow/pensar-demais-pt/montar.py rascunho folha mudo-v1.mp4
  python3 data/episodes/flow/pensar-demais-pt/montar.py rascunho render mudo-v1.mp4 rascunho-v1.mp4

O primeiro argumento é a pasta da voz em `saida/` (`rascunho` = Kokoro; `final` = a voz aprovada), com o
`tempos-final.json` e o `narracao-final.wav` do `vp short ritmo --saida`. Os trechos são presos a palavras da
fala,
e não a segundos, para a troca de voz não desmontar os cortes.
"""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = Path(__file__).resolve().parent
KIT = AQUI.parent.parent / "motion" / "nomear-o-que-sente-pt"  # montar_final.py e a trilha de rascunho
SAIDA = AQUI / "saida"
VOZ = SAIDA / "rascunho"
FONTES = Path("/usr/share/fonts/opentype/inter")
FPS = 30
CAUDA = 0.4  # igual à montar_final.py
X_CENTRO = 500  # meio da área segura (60 px à esquerda, 140 à direita), como na legenda
Y_ALTO = 300  # topo dos cartões do alto: abaixo dos 288 px da barra do YouTube
AMPLIA = "scale=1080:1920:flags=lanczos,unsharp=5:5:0.5:5:5:0"

Ancora = str | tuple[int, str] | tuple[int, str, float]
# (clipe, de, até no clipe em s, onde o trecho termina no vídeo). A âncora é "fN" (o corte depois da fala N)
# ou
# (fala, palavra[, ajuste em s]): o instante em que a palavra começa a ser dita. O trecho começa onde o
# anterior
# terminou; a velocidade se ajusta para caber.
TRECHOS: list[tuple[str, float, float, Ancora]] = [
    ("c1", 1.20, 2.90, (1, "e")),  # do alto, o anel se formando: "Imagina que são duas da manhã"
    ("c1", 3.10, 4.10, (1, "dá")),  # perfil, a nuvem passa na frente do olho: "e a mesma ideia"
    ("c1", 6.60, 8.90, "f1"),  # sentado, a órbita com a centelha: "dá a décima volta na sua cabeça."
    ("c2", 1.00, 2.90, (2, "então")),  # na mesinha, a nuvem na cabeça: "Só que na cabeça ela não para."
    ("c2", 3.10, 5.90, (2, "no")),  # a ponta da caneta, o fio de névoa: "Então você escreve, sem capricho."
    ("c2", 6.30, 8.90, "f2"),  # o emaranhado no papel, a centelha acende: "No papel, ela tende a sossegar."
    ("c3", 0.50, 2.90, (3, "então")),  # o emaranhado confuso: "Só que assim só quem escreveu entende."
    ("c3", 4.40, 5.30, (3, "três")),  # ele escreve, concentrado: "Então você explica em"
    ("c3", 6.50, 8.90, "f3"),  # as três linhas e a centelha: "três linhas, como a um amigo."
    ("c4", 0.60, 2.60, (4, "então")),  # a folha estendida para a câmera: "Só que papel não responde."
    ("c4", 3.30, 5.40, "f4"),  # a amiga recebe a folha: "Então você mostra para outra pessoa."
    # ela toca a nuvem, que ganha cor: "Só que conversa acaba, e o mundo segue igual."
    ("c4", 6.30, 9.50, (5, "então")),
    ("c5", 3.30, 5.60, "f5"),  # ele dobra a folha: "Então você faz hoje a menor parte."
    # a nuvem entra na lanterna e vira luz: "Na minha leitura, pensar demais não faz mal,"
    ("c5", 6.40, 9.30, (6, "se")),
    ("c6", 0.40, 2.60, (6, "o")),  # ele leva a lanterna pelo quarto: "se for só girar numa ideia."
    ("c6", 3.20, 5.90, "f6"),  # pousa a lanterna na janela: "O que pesa é a ideia que nunca sai da cabeça."
    # de fora, a lanterna acesa: "Mises disse: Ideias… a escuridão." + cartão
    ("c6", 5.98, 10.00, (7, "ele", -0.6)),
    # a rua, as janelas acendendo: "Ele falava de ideias numa sociedade. Aplicar… minha."
    ("c7", 0.00, 4.98, "f7"),
    # de volta à beira da cama, olha para a câmera: "Quando a cabeça não para… Comenta aí."
    ("c7", 5.05, 9.95, "f8"),
]

ESTILOS = {  # fonte, tamanho, cor do texto, respiro horizontal e vertical, raio
    "termo": ("Inter-ExtraBold.otf", 58, (28, 34, 52), 40, 26, 30),
    "frase": ("Inter-Bold.otf", 46, (28, 34, 52), 40, 28, 30),
}


def tempos() -> dict:
    return json.loads((VOZ / "tempos-final.json").read_text(encoding="utf-8"))


def cortes() -> list[float]:
    """Corte entre falas no meio do silêncio, num quadro inteiro."""
    cenas = tempos()["cenas"]
    meio = [
        round((a["fim"] + b["inicio"]) / 2000 * FPS) / FPS for a, b in zip(cenas, cenas[1:], strict=False)
    ]
    return [0.0, *meio, round((cenas[-1]["fim"] / 1000 + CAUDA) * FPS) / FPS]


def dita(fala: int, palavra: str, vez: int = 1) -> float:
    """Segundo do vídeo em que a palavra começa a ser dita na fala `fala` (1 a 8), na `vez`-ésima
    ocorrência."""
    achadas = [
        p["start_ms"] / 1000
        for p in tempos()["cenas"][fala - 1]["palavras"]
        if re.sub(r"[.,:;?!\"“”]", "", p["text"]).lower() == palavra
    ]
    if len(achadas) < vez:
        sys.exit(f"palavra {palavra!r} (vez {vez}) não está na fala {fala}")
    return achadas[vez - 1]


def ancora(a: Ancora) -> float:
    if isinstance(a, str):
        return cortes()[int(a[1:])]
    ajuste = a[2] if len(a) > 2 else 0.0
    return round((dita(a[0], a[1]) + ajuste) * FPS) / FPS


def lista_cartoes() -> list[tuple[str, float, float, list[str], str]]:
    """Etiqueta de cada degrau a partir do verbo, e a frase de Mises (F1, tradução nossa) enquanto ele é
    citado."""
    c = cortes()
    return [
        ("degrau-1", dita(2, "escreve"), c[2] - 0.1, ["1 · ESCREVER"], "termo"),
        ("degrau-2", dita(3, "explica"), c[3] - 0.1, ["2 · EXPLICAR"], "termo"),
        ("degrau-3", dita(4, "mostra"), c[4] - 0.1, ["3 · MOSTRAR"], "termo"),
        ("degrau-4", dita(5, "faz"), c[5] - 0.1, ["4 · FAZER"], "termo"),
        (
            "mises",
            dita(7, "ideias"),
            dita(7, "aplicar") - 0.1,
            ["“Ideias, e somente ideias,", "podem iluminar a escuridão.”", "Ludwig von Mises"],
            "frase",
        ),
    ]


def desenhar(linhas: list[str], estilo: str, centro: tuple[int, int] | None, destino: Path) -> None:
    fonte_nome, tam, cor, rx, ry, raio = ESTILOS[estilo]
    fonte = ImageFont.truetype(str(FONTES / fonte_nome), tam)
    medidas = [fonte.getbbox(linha) for linha in linhas]
    largura = max(b[2] - b[0] for b in medidas) + 2 * rx
    passo = int(tam * 1.18)
    altura = passo * len(linhas) + 2 * ry - (passo - tam)
    x0 = (centro[0] if centro else X_CENTRO) - largura // 2
    y0 = centro[1] - altura // 2 if centro else Y_ALTO
    quadro = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    sombra = Image.new("RGBA", quadro.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle(
        (x0, y0 + 8, x0 + largura, y0 + altura + 8), raio, fill=(20, 24, 40, 90)
    )
    quadro.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(quadro)
    d.rounded_rectangle((x0, y0, x0 + largura, y0 + altura), raio, fill=(255, 255, 255, 240))
    for k, (linha, b) in enumerate(zip(linhas, medidas, strict=True)):
        d.text(
            (x0 + (largura - (b[2] - b[0])) // 2 - b[0], y0 + ry + k * passo - b[1] // 2),
            linha,
            font=fonte,
            fill=cor,
        )
    quadro.save(destino)




def cartoes() -> list[tuple[Path, float, float]]:
    pasta = SAIDA / "cartoes"
    pasta.mkdir(parents=True, exist_ok=True)
    feitos = []
    for nome, de, ate, linhas, estilo in lista_cartoes():
        destino = pasta / f"{nome}.png"
        desenhar(linhas, estilo, None, destino)
        feitos.append((destino, de, ate))
        print(f"{nome}: {de:.2f}–{ate:.2f} s")
    return feitos


def trechos() -> list[tuple[Path, float, float, float, float]]:
    """(clipe, de, até no clipe, começo e fim no vídeo)."""
    saida, inicio = [], 0.0
    for clipe, de, ate, a in TRECHOS:
        fim_s = ancora(a)
        fator = (fim_s - inicio) / (ate - de)
        aviso = "" if 0.8 <= fator <= 1.25 else "  <-- AVISO: fora de 0,80–1,25"
        print(f"{clipe} {de:5.2f}–{ate:5.2f} -> {inicio:6.2f}–{fim_s:6.2f} s  x{fator:.2f}{aviso}")
        saida.append((AQUI / f"{clipe}.mp4", de, ate, inicio, fim_s))
        inicio = fim_s
    if abs(inicio - cortes()[-1]) > 0.01:
        print(f"AVISO: os trechos terminam em {inicio:.2f} s e a fala em {cortes()[-1]:.2f} s")
    return saida


def mudo(nome: str) -> None:
    lista = trechos()
    cards = cartoes()
    total = lista[-1][4]
    entradas: list[str] = []
    grafo: list[str] = []
    for k, (clipe, de, ate, ini, fim) in enumerate(lista):
        entradas += ["-i", str(clipe)]
        fator = (fim - ini) / (ate - de)
        # quadros contados pela posição absoluta no vídeo: cortar por duração perde um quadro aqui e outro
        # ali, e os
        # cortes do fim escorregavam até 0,17 s para antes da fala (mudo-v2)
        quadros = round(fim * FPS) - round(ini * FPS)
        grafo.append(
            f"[{k}:v]trim=start={de}:end={ate},setpts=(PTS-STARTPTS)*{fator:.5f},{AMPLIA},fps={FPS},"
            f"tpad=stop_mode=clone:stop=3,trim=end_frame={quadros},setsar=1,format=yuv420p[s{k}]"
        )
    grafo.append("".join(f"[s{k}]" for k in range(len(lista))) + f"concat=n={len(lista)}:v=1:a=0[b0]")
    base = len(lista)
    for j, (png, de, ate) in enumerate(cards):
        # o cartão só existe na janela dele (de − 0,2 s a até + 0,2 s): processar 51 s de PNG por cartão
        # é lento demais
        ini = max(de - 0.2, 0.0)
        dur = ate + 0.2 - ini
        entradas += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", str(png)]
        grafo.append(
            f"[{base + j}:v]format=rgba,fade=t=in:st={de - ini:.3f}:d=0.18:alpha=1,"
            f"fade=t=out:st={ate - 0.18 - ini:.3f}:d=0.18:alpha=1,setpts=PTS-STARTPTS+{ini:.3f}/TB[c{j}]"
        )
        grafo.append(f"[b{j}][c{j}]overlay=0:0:eof_action=pass[b{j + 1}]")
    destino = SAIDA / nome
    if destino.exists():
        sys.exit(f"{destino} já existe: escolha outro nome")
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            *entradas,
            "-filter_complex",
            ";".join(grafo),
            "-map",
            f"[b{len(cards)}]",
        ]
        + [
            "-t",
            f"{total:.3f}",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "14",
            "-pix_fmt",
            "yuv420p",
            str(destino),
        ],
        check=True,
    )
    print(destino, f"{total:.2f} s")


def folha(nome: str) -> None:
    """Um quadro a cada 1,5 s, em grade, para conferir cortes e cartões."""
    destino = SAIDA / f"folha-{Path(nome).stem}.jpg"
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(SAIDA / nome),
            "-vf",
            "fps=1/1.5,scale=216:384,tile=9x4",
        ]
        + ["-frames:v", "1", "-q:v", "3", str(destino)],
        check=True,
    )
    print(destino)


def render(mudo_nome: str, nome: str) -> None:
    spec = importlib.util.spec_from_file_location("montar_final", KIT / "montar_final.py")
    assert spec and spec.loader
    final = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(final)
    final.AQUI = AQUI  # a saída fica em saida/ desta pasta; a trilha continua a do "nomear" (rascunho)
    final.RODAPE = ""  # sem rodapé de ressalva na tela (pedido do dono na versão Flow do "nomear")
    limpa_original = final.limpa
    # a citação de Mises vem entre aspas na fala; na legenda as aspas ficavam coladas na palavra (final-v1)
    final.limpa = lambda texto: limpa_original(re.sub(r'["“”]', "", texto))
    final.render(VOZ, str(SAIDA / mudo_nome), nome)


def main() -> None:
    global VOZ
    VOZ = SAIDA / sys.argv[1]
    verbo, resto = sys.argv[2], sys.argv[3:]
    if verbo == "cartoes":
        cartoes()
    elif verbo == "trechos":
        trechos()
    elif verbo == "mudo":
        mudo(*resto)
    elif verbo == "folha":
        folha(*resto)
    elif verbo == "render":
        render(*resto)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
