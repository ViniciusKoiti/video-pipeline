"""Lotes do ainda-nao-adulto em pixel art: `bloco1` (S04–S06), `bloco2` (S07, S45 e S08–S23, a tese de Jung no palco
interno), `bloco3` (S24–S31, S46, S32 e S33), `bloco4` (S34–S39, a pesquisa), `pausa` (S40, o cartão do CVV em `swiss`
escuro, fora do pixel) e `fecho` (S41–S44, com a tela final). O lote da abertura fica em `montar_abertura.py`. Os
blocos 2 a 4 usam as camadas do palco interno do kit (main 075968a, kit 0.26.0 / motion-video 0.20.0).

Os tempos saem da posição da âncora na fala, proporcional à duração da cópia com cadência (`voice/paced/`). Com a
voz clonada rápida, uma imagem pode passar um pouco para a fala da cena seguinte. Uso, da raiz do auto-play:

    python3 -I data/episodes/ainda-nao-adulto/kit/montar_lotes.py bloco1   # ou bloco2, bloco3, bloco4, pausa, fecho

Os lotes `short2-meio` (S16, S19, S20) e `short3-meio` (S26, S27, S46, S32, S33) são o meio dos Shorts 2 e 3 refeito em
vertical (1080 × 1920), com o canto de cima à direita e a faixa da legenda livres para a composição no ffmpeg.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

EP = Path(__file__).resolve().parents[1]
CENAS = {s["id"]: s for s in json.loads((EP / "scenes.json").read_text())["scenes"]}
ASSETS = {
    "protagonista": {"kind": "pixel_actor", "path": "pixel/protagonista/poses.json"},
    "protagonista_rosto": {"kind": "pixel_portrait", "path": "pixel/protagonista/retrato.json"},
    **{f"figurante_{n}": {"kind": "pixel_actor", "path": f"pixel/figurantes/{n}.json"}
       for n in ("ana", "beto", "caio", "duda")},
}
PERGUNTA, SN = "JÁ CHEGOU À VIDA ADULTA?", ["SIM", "NÃO"]
TERCEIRA = "EM ALGUNS ASPECTOS SIM, EM OUTROS NÃO"  # o texto da opção no estudo de 2001 (F07)
PALCO = {"kind": "flat", "color": "#2a2440", "low": "#352c4e", "floor": {"y": 332, "color": "#1f1a2e", "line": "#4a4066"}}
AMANHECER = {"kind": "flat", "color": "#3b3361", "low": "#d98f6b"}
MAPA = json.loads((EP / "kit" / "mapa-escola.json").read_text())  # o mapa da escola, sem bandeira (cópia do exemplo do kit)


def fala(i: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", CENAS[i]["narration"])).strip()


def duracao(i: str) -> float:
    wavs = sorted((EP / "voice" / "paced").glob(f"{i}-chatterbox_modal-*.wav"), key=lambda p: p.stat().st_mtime)
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          str(wavs[-1])], capture_output=True, text=True, check=True)
    return round(float(out.stdout), 3)


class Relogio:
    """Onde cada cena começa no lote e em que segundo do lote cai uma âncora."""

    def __init__(self, ids: list[str]) -> None:
        self.ini, t = {}, 0.0
        for i in ids:
            self.ini[i], t = t, t + duracao(i)
        self.fim = round(t, 3)

    def em(self, i: str, ancora: str) -> float:
        texto = fala(i)
        pos = texto.find(ancora)
        if pos < 0:
            raise SystemExit(f"{i}: âncora {ancora!r} fora da fala {texto!r}")
        return round(self.ini[i] + duracao(i) * pos / len(texto), 2)


def cortes(marcas: list[tuple[str, float, dict]], fim: float) -> list[dict]:
    """Cada marca (id, início no lote, cena sem duração) vira uma cena que dura até a próxima marca."""
    cenas = []
    for n, (cid, ini, cena) in enumerate(marcas):
        fim_cena = marcas[n + 1][1] if n + 1 < len(marcas) else fim
        cenas.append({"id": cid, **cena, "durationSec": round(fim_cena - ini, 2)})
    return cenas


def formulario(states: list[dict], clock: str = "23:47", pergunta: str = PERGUNTA, largo: bool = False) -> dict:
    """O celular com a pergunta; `largo` abre espaço para a opção longa da pesquisa (até 4 linhas)."""
    phone = {"kind": "phone", "id": "celular", "question": pergunta, "clock": clock, "states": states,
             **({"width": 132, "height": 250} if largo else {})}
    return {"type": "pixel_stage", "grid": [320, 180],
            "layers": [{"kind": "flat", "color": "#14111f", "low": "#1c1830"}, phone]}


def quarto(palettes: list[dict], poses: list[dict], camera: list[dict] | None = None, chuva: bool | dict = False,
           extras: list[dict] | None = None, **campos) -> dict:
    """O quarto com a atriz; `extras` entram entre o quarto e ela (a figura pequena), `chuva` pode trazer o fim."""
    rain = {"rain": chuva if isinstance(chuva, dict) else {}} if chuva else {}
    cena = {"type": "pixel_stage", "palettes": palettes, **campos,
            "layers": [{"kind": "bedroom", "id": "quarto", **rain}, *(extras or []),
                       {"kind": "actor", "id": "prota", "assetId": "protagonista", "poses": poses}]}
    return {**cena, "camera": camera} if camera else cena


def titulo(texto: str, destaque: str | None = None) -> dict:
    return {"type": "headline", "text": texto, **({"highlight": destaque} if destaque else {})}


# --- Palco interno (blocos 2 a 4) -------------------------------------------------------------------------------
# O fundo da pesquisa (as cores do PALCO) com o chão mais fundo, para as portas ficarem atrás dela (o chão do exemplo do kit).
FUNDO_COR, CHAO_COR = "#2a2440", "#1f1a2e"
FUNDO = {"kind": "flat", "color": FUNDO_COR, "low": "#352c4e", "floor": {"y": 212, "color": CHAO_COR, "line": "#4a4066"}}
AZUL_COR, AZUL_CHAO = "#2a3658", "#1e2742"  # o palco da hora azul (bloco 4)
AZUL = {"kind": "flat", "color": AZUL_COR, "low": "#33416a", "floor": {"y": 212, "color": AZUL_CHAO, "line": "#46557e"}}
NOITE = {"kind": "flat", "color": "#14111f", "low": "#1c1830"}  # o fundo das folhas (o do celular)
# Céu e mar: o sol só pinta o céu (e a linha do horizonte), então nasce de trás do mar, que é o chão do fundo.
MAR = {"kind": "flat", "color": "#1b1836", "low": "#2a2552", "floor": {"y": 252, "color": "#100e20", "line": "#3a3463"}}
MAR_AZUL = {"kind": "flat", "color": AZUL_COR, "low": "#3b4a78", "floor": {"y": 252, "color": "#18203a", "line": "#4a5a8c"}}
CREME = {"kind": "flat", "color": "#e9dcbc", "low": "#dccb9f", "floor": {"y": 332, "color": "#cdb68a", "line": "#b89f72"}}
FRIO_COR = "#1d2636"
FRIO = {"kind": "flat", "color": FRIO_COR, "low": "#243044", "floor": {"y": 332, "color": "#151b27", "line": "#33405a"}}
PORTAS_X = (107, 213, 320, 427, 533)  # a da S13 é a segunda da direita (427), como no exemplo do kit
FACHO = {"x": 352, "y": 326}  # o facho da porta da S13 chega perto dos pés dela
SOL = {"kind": "sun", "id": "sol", "x": 0.42, "y": 0.56, "radius": 0.09}  # o ponto da S11, logo acima do mar
PESQUISA = "VOCÊ ACHA QUE JÁ CHEGOU À VIDA ADULTA?"  # a pergunta da pesquisa de 2001 (F07)
LISTA = [1, 1, 1, 1, 1, 1, 1, 1, 4]  # a lista de critérios: oito linhas e, no fim, o bloco dos quatro marcos (F12)


def fixo(**estado) -> list[dict]:
    """Um estado que já vale no primeiro quadro. Com uma marca só no 0, a camada anda do padrão até ele em degraus;
    com duas marcas iguais no 0, a segunda parte da primeira e não há passagem."""
    return [{"atSec": 0, **estado}, {"atSec": 0, **estado}]


def porta(x: int, estados: list[dict] | None = None, pid: str | None = None, **extra) -> dict:
    """Uma porta do palco interno (sem estados, fechada)."""
    return {"kind": "door", **({"id": pid} if pid else {}), "x": x, "y": 212, "height": 150, "shade": FUNDO_COR,
            **({"states": estados} if estados else {}), **extra}


def s13(estados: list[dict], **extra) -> dict:
    """A porta da S13, a que fica entreaberta, com o facho até perto dos pés dela."""
    return porta(427, estados, "s13", beamTo=FACHO, **extra)


def ela(x: int = 320, pose: str = "stand", feet: int = 330) -> dict:
    return {"kind": "actor", "id": "prota", "assetId": "protagonista", "feetY": feet, "poses": [{"atSec": 0, "pose": pose, "x": x}]}


def puer(x: int, feet: int, estados: list[dict], pid: str = "puer", **extra) -> dict:
    return {"kind": "puer", "id": pid, "x": x, "feetY": feet, "shade": FUNDO_COR, "states": estados, **extra}


def circulo(at: float = 0.0, passos: int = 3, **extra) -> dict:
    """O círculo de luz em volta dos pés dela; a penumbra escurece o que veio antes (portas, figura pequena)."""
    return {"kind": "light_circle", "id": "luz", "x": 320, "y": 326, "radius": 48, "floor": CHAO_COR, "atSec": at,
            "steps": passos, **extra}


def escuro(cor: str, dim: float) -> str:
    n = int(cor[1:], 16)
    return "#" + "".join(f"{round(((n >> s) & 255) * (1 - dim)):02x}" for s in (16, 8, 0))


def penumbra(dim: float, chao: str = CHAO_COR, at: float = 0.0, passos: int = 1, passo_seg: float = 0.2) -> dict:
    """Desvio (falta a silhueta, P4): escurece tudo o que veio antes (fundo e figurante) com o `dim` do círculo de luz,
    o círculo num canto e da cor do chão já escurecido, para não aparecer."""
    cor = escuro(chao, dim)
    return {"kind": "light_circle", "id": "penumbra", "x": 0, "y": 359, "radius": 4, "dim": dim, "floor": cor,
            "color": cor, "atSec": at, "steps": passos, "stepSec": passo_seg}


def palco(camadas: list[dict], camera: list[dict] | None = None, paleta: str = "night", fundo: dict = FUNDO) -> dict:
    cena = {"type": "pixel_stage", "palettes": [{"atSec": 0, "palette": paleta}], "layers": [fundo, *camadas]}
    return {**cena, "camera": camera} if camera else cena


def rosto(expressao: str, celular: bool = False, paleta: str = "night", chuva: bool = True) -> dict:
    """O close do retrato no quarto (a grade do close é 160 × 90)."""
    return {"type": "pixel_stage", "grid": [160, 90], "palettes": [{"atSec": 0, "palette": paleta}],
            "layers": [{"kind": "bedroom_close", **({"rain": {}} if chuva else {})},
                       {"kind": "portrait", "assetId": "protagonista_rosto", **({"phone": True} if celular else {}),
                        "expressions": [{"atSec": 0, "expression": expressao}]}]}


def figurantes(xs: tuple[int, ...], nomes: tuple[str, ...] = ("ana", "beto", "caio", "duda")) -> list[dict]:
    return [{"kind": "actor", "id": n, "assetId": f"figurante_{n}", "feetY": 333, "poses": [{"atSec": 0, "pose": "stand", "x": x}]}
            for n, x in zip(nomes, xs, strict=False)]


def folha(titulo_: str, carimbo: str, **extra) -> dict:
    return {"kind": "page", "id": "folha", "x": 320, "y": 180, "title": titulo_, "stamp": carimbo, **extra}


def minimo(cena: dict) -> float:
    """O tempo que a cena precisa na tela: título digitado (6 quadros, 2 por letra e 1 s de leitura), número e
    comparação (a rolagem e 1 s). As cenas de pixel art trazem o mínimo na marca, quando precisam."""
    if cena["type"] == "headline":
        return round((6 + 2 * len(cena["text"]) + 30) / 30 + 0.07, 2)
    return {"number": 2.9, "comparison": 3.4}.get(cena["type"], 1.0)


def fila(marcas: list[tuple], fim: float) -> list[dict]:
    """Como `cortes`, mas cada cena fica pelo menos o seu mínimo: se não cabe até a âncora seguinte, a seguinte começa
    depois (a imagem passa um pouco para a fala). Marca: (id, início, cena) ou (id, início, cena, mínimo); a cena pode
    ser uma função do início real, para os tempos de dentro dela seguirem a fala."""
    certas, antes = [], None
    for cid, ini, cena, *resto in marcas:
        if antes is not None:
            ini = max(ini, round(antes[0] + antes[1], 2))
        if callable(cena):
            cena = cena(ini)
        certas.append((cid, ini, cena))
        antes = (ini, resto[0] if resto else minimo(cena))
    if certas[-1][1] + antes[1] > fim + 0.01:
        print(f"aviso: {certas[-1][0]} fica com {fim - certas[-1][1]:.2f} s, menos que {antes[1]:.2f} s")
    return cortes(certas, fim)


def bloco1() -> tuple[list[dict], float]:
    r = Relogio(["S04", "S05", "S06"])
    t_terceira = r.em("S04", "marcou uma terceira")
    t_2001 = r.em("S05", "O estudo é de 2001")
    t_metade = r.em("S05", "Quase metade")
    t_serie, t_formatura = r.em("S06", "a série muda"), r.em("S06", "a formatura fecha")
    t_depois = r.em("S06", "Depois, ninguém avisa")
    gente = {"type": "pixel_stage", "layers": [PALCO] + [
        {"kind": "actor", "id": n, "assetId": f"figurante_{n}", "feetY": 333,
         "poses": [{"atSec": 0, "pose": "stand", "x": x}]}
        for n, x in (("ana", 104), ("beto", 248), ("caio", 392), ("duda", 536))], "grid": [640, 360]}
    tres = ["SIM", TERCEIRA, "NÃO"]
    caixa = formulario([{"options": SN, "atSec": 0}, {"options": tres, "focus": 1, "atSec": 0.8}],
                       clock="", pergunta="VOCÊ ACHA QUE JÁ CHEGOU À VIDA ADULTA?", largo=True)
    partes = {"type": "share", "title": "Já chegou à vida adulta? (20 a 29 anos, 2001)",
              "parts": [{"label": "Sim", "value": 46}, {"label": "Não", "value": 4},
                        {"label": "Em parte sim, em parte não", "value": 50}],
              "highlight": "Em parte sim, em parte não"}  # rótulo curto; o texto inteiro está no formulário
    caminho = round(min(t_formatura - t_serie + 0.8, t_depois - t_serie - 1.4), 2)  # chega ~1 s antes do corte e para na borda
    mapa = {"type": "pixel_stage", "grid": [320, 180], "layers": [{
        "kind": "gamemap", "id": "jogo", "flag": False, "tiles": MAPA["tiles"], "route": MAPA["route"],
        "walkAtSec": round(t_serie - r.ini["S06"], 2), "walkSec": caminho}]}
    sentada = quarto([{"atSec": 0, "palette": "night"}], [{"atSec": 0, "pose": "sit", "x": 400}], chuva=True)
    marcas = [("s04-1-gente", 0.0, gente), ("s04-2-formulario", round(t_terceira - 0.8, 2), caixa),
              ("s05-1-ano", t_2001, titulo("2001 · EUA")), ("s05-2-partes", round(min(t_metade, t_2001 + 1.4), 2), partes),
              ("s06-1-mapa", r.ini["S06"], mapa), ("s06-2-quarto", t_depois, sentada)]
    return cortes(marcas, r.fim), r.fim


def fecho() -> tuple[list[dict], float]:
    r = Relogio(["S41", "S42", "S43", "S44"])
    t_clarear = r.em("S41", "lá fora o dia")
    t_jung, t_so = r.em("S42", "Na conta de Jung"), r.em("S42", "E só um adulto")
    t_problemas, t_sentido = r.em("S42", "E os problemas sérios"), r.em("S42", "o sentido deles")
    t_tres = r.em("S43", "Agora são três")
    t_comentarios, t_proximo = r.ini["S44"], r.em("S44", "O próximo vídeo")
    ainda_duas = formulario([{"options": SN, "atSec": 0}, {"options": SN, "focus": 0, "atSec": 0.8},
                             {"options": SN, "focus": 1, "atSec": 1.8}], clock="05:38")
    amanhece = quarto([{"atSec": 0, "palette": "bluehour"}, {"atSec": 1.2, "palette": "dawn"}],
                      [{"atSec": 0, "pose": "phone", "x": 400}], camera=[{"atSec": 0, "zoom": 2, "focus": "prota.rosto"}])
    aberta = quarto([{"atSec": 0, "palette": "dawn"}], [{"atSec": 0, "pose": "phone", "x": 400}])
    sol_nasce = {"type": "pixel_stage", "layers": [AMANHECER, {"kind": "sun", "x": 0.5, "y": 0.62, "radius": 0.1,
                                                                 "riseAtSec": 0.2, "riseSec": 2}]}
    sol_alto = {"type": "pixel_stage", "layers": [AMANHECER, {"kind": "sun", "x": 0.5, "y": 0.22, "radius": 0.1, "riseAtSec": 0, "riseSec": 1}]}
    anda = quarto([{"atSec": 0, "palette": "dawn"}, {"atSec": 1.5, "palette": "sun"}],
                  [{"atSec": 0, "pose": "stand", "x": 372}, {"atSec": 0.2, "pose": "walk", "toX": 214},
                   {"atSec": 1.8, "pose": "stand", "x": 214}])
    tres = formulario([{"options": SN, "atSec": 0},
                       {"options": ["SIM", TERCEIRA, "NÃO"], "focus": 1, "atSec": round(t_tres - r.ini["S43"], 2)}],
                      clock="05:57", largo=True)
    janela_recua = {"type": "pixel_stage", "palettes": [{"atSec": 0, "palette": "dawn"}],
                    "camera": [{"atSec": 0, "zoom": 6, "focus": "predio.janela"},
                               {"atSec": 1.4, "zoom": 4, "focus": "predio.janela"}],
                    "layers": [{"kind": "building", "id": "predio", "hero": "phone"}]}
    tela_final = {"type": "pixel_stage", "palettes": [{"atSec": 0, "palette": "dawn"}, {"atSec": 3, "palette": "morning"}],
                  "paletteSteps": 6, "paletteStepSec": 0.8,
                  "camera": [{"atSec": 0, "zoom": 3, "focus": "predio.janela"},
                             {"atSec": 0.4, "zoom": 2, "focus": "predio.janela"}, {"atSec": 0.8, "zoom": 1}],
                  "layers": [{"kind": "building", "id": "predio", "placement": 0.28, "hero": "window",
                              "lights": {"offAtSec": 1.5, "offSpan": 4}, "clouds": True},
                             {"kind": "sun", "x": 0.07, "y": 0.2, "radius": 0.09, "riseAtSec": 0.2, "riseSec": 2},
                             {"kind": "slot", "x": 0.5, "y": 0.13, "size": 0.44, "atSec": 0.1}]}
    marcas = [("s41-1-formulario", 0.0, ainda_duas), ("s41-2-amanhece", t_clarear, amanhece),
              ("s42-1-quarto", r.ini["S42"], aberta), ("s42-2-sol", t_jung, sol_nasce),
              ("s42-3-titulo", t_so, titulo("Só um adulto pode duvidar de si", "adulto")),
              ("s42-4-sol-alto", t_problemas, sol_alto), ("s42-5-anda", t_sentido, anda),
              ("s43-1-tres-caixas", r.ini["S43"], tres),
              ("s44-1-predio", t_comentarios, janela_recua),
              ("s44-2-tela-final", round(t_proximo - 0.2, 2), tela_final)]
    cauda = json.loads((EP / "music.json").read_text()).get("end_tail_ms", 0) / 1000  # só trilha, na tela final
    return cortes(marcas, round(r.fim + cauda, 3)), round(r.fim + cauda, 3)


def bloco2() -> tuple[list[dict], float]:
    """S07, S45 e S08–S23: a página de 1931 e os "?", o mapa, o chão longo, o sol, as portas, a figura pequena, o
    círculo de luz, o prédio, a turma e as cartas de 1933. Jung só aparece por página, carta e título."""
    r = Relogio(["S07", "S45", *[f"S{n:02d}" for n in range(8, 24)]])
    ini = r.ini
    # S07.2 e S45 numa folha só: o título pisca, a câmera fecha no 1º parágrafo e volta para os "?" dos outros.
    t_pag, t_uma, t_resp = r.em("S07", "ensaio de 1931"), r.em("S45", "com mais de uma resposta"), r.em("S45", "e de respostas sempre")

    def pagina(t0: float) -> dict:
        d = lambda t: round(t - t0, 2)  # noqa: E731
        marcas = [{"atSec": d(t_uma), "paragraph": 1}] + [{"atSec": round(d(t_resp) + 0.35 * k, 2), "paragraph": k + 2} for k in range(3)]
        return {"type": "pixel_stage", "layers": [NOITE, folha("THE STAGES OF LIFE", "1931", blinks=[{"atSec": 1.0}], marks=marcas)],
                "camera": [{"atSec": 0, "zoom": 1}, {"atSec": d(ini["S45"]), "zoom": 2, "focus": "folha.p1"}, {"atSec": d(t_resp), "zoom": 1}]}

    # S08: o mapa entre SÉRIE e PROVA (a criança segue a rota); o quarto com ela de pé; o close; o título.
    # Desvio: sem a sombra do mesmo tamanho na parede (P4); fica o plano B do plano (o close sozinho).
    mapa = {"type": "pixel_stage", "grid": [320, 180], "layers": [{
        "kind": "gamemap", "id": "jogo", "flag": False, "tiles": MAPA["tiles"], "route": MAPA["route"][1:4],
        "walkAtSec": 0.2, "walkSec": 2.2}]}
    de_pe = quarto([{"atSec": 0, "palette": "night"}], [{"atSec": 0, "pose": "stand", "x": 372}],
                   camera=[{"atSec": 0, "zoom": 2, "focus": "prota.rosto"}], chuva=True)
    # S09–S10: ela entra pela esquerda no chão longo e para a pouco mais de um terço; ela é o próprio marcador.
    # Desvio: o chão não clareia à direita (o `flat` só pontilha a metade de baixo).
    anda = palco([{"kind": "actor", "id": "prota", "assetId": "protagonista", "feetY": 330,
                   "poses": [{"atSec": 0, "pose": "walk", "x": 80, "toX": 232}, {"atSec": 1.6, "pose": "stand", "x": 232}]}])
    # Título, não `number`: com `from` igual ao valor, o hodômetro do kit mostra a dezena entre 3 e 4 na 1ª metade da
    # rolagem (o deslize das casas altas não depende de o valor mudar). Ajuste feito depois do review (F66).
    meio = titulo("meio da vida: 35 a 40 anos", "35 a 40")
    # S11: o sol nasce de trás do mar e a câmera recua de 3× a 1×, um degrau por vez.
    t_sol, t_mar = r.em("S11", "ele compara"), r.em("S11", "que nasce do mar")

    def manha(t0: float) -> dict:
        a, b = round(t_sol - t0, 2), round(t_mar - t0, 2)
        return palco([{**SOL, "riseAtSec": a, "riseSec": 2.4}], fundo=MAR,
                     camera=[{"atSec": 0, "zoom": 3, "focus": "sol"}, {"atSec": b, "zoom": 2, "focus": "sol"}, {"atSec": round(b + 0.7, 2), "zoom": 1}])

    # S12–S13: cinco portas no palco (desvio do plano: sem corredor); a luz das frestas pisca; a da S13 se entreabre.
    fechadas = palco([*[porta(x) for x in PORTAS_X], ela()], camera=[{"atSec": 0, "zoom": 2, "focus": "prota.rosto"}])
    t_guia, t_todo = r.em("S13", "já deixamos"), r.em("S13", "Todo problema")

    def frestas(t0: float) -> dict:
        a, b = round(t_guia - t0, 2), round(t_todo - t0, 2)
        comuns = [porta(x, [{"atSec": a, "state": "flicker"}]) for x in PORTAS_X if x != 427]
        return palco([*comuns, s13([{"atSec": a, "state": "flicker"}, {"atSec": b, "state": "ajar"}]), ela()])

    # S14–S15: a figura pequena (puer, cores neutras) sentada de costas no canto do quarto, apagada; acende de leve.
    canto = lambda luz: {**puer(70, 318, luz), "shade": "#15121e"}  # noqa: E731
    quarto_puer = quarto([{"atSec": 0, "palette": "night"}], [{"atSec": 0, "pose": "sit", "x": 400}], chuva=True,
                         extras=[canto(fixo(pose="sit_back", light="off"))])
    acende = quarto([{"atSec": 0, "palette": "night"}], [{"atSec": 0, "pose": "sit", "x": 400}], chuva=True,
                    extras=[canto([*fixo(pose="sit_back", light="off"), {"atSec": 0.5, "light": "soft"}])])
    # S15.3–S17: volta o palco das portas com a figura acesa na beira; as portas somem na penumbra, o círculo de luz
    # acende em volta dos pés dela, a câmera abre e as raízes saem pelo chão.
    beira = puer(46, 330, fixo(pose="sit_back", light="soft"))
    comuns = [x for x in PORTAS_X if x != 427]
    caminho = palco([*[porta(x) for x in comuns], s13(fixo(state="ajar")), beira, ela()])
    penumbra16 = palco([*[porta(x, [{"atSec": 0, "state": "outline"}]) for x in comuns],
                        s13([*fixo(state="ajar"), {"atSec": 0.05, "state": "outline"}]), beira, circulo(0.3), ela()],
                       camera=[{"atSec": 0, "zoom": 2, "focus": "prota"}])

    def raizes(t0: float) -> dict:
        return palco([*[porta(x, fixo(state="outline")) for x in comuns], s13(fixo(state="outline")), beira,
                      circulo(0, passos=1, roots={"atSec": round(ini["S17"] - t0, 2)}), ela()])

    # S18: o prédio à noite, com chuva; a câmera entra em degraus até a janela dela (de fora para dentro).
    predio = {"type": "pixel_stage", "palettes": [{"atSec": 0, "palette": "night"}],
              "camera": [{"atSec": round(0.35 * k, 2), "zoom": z, "focus": "predio.janela"} for k, z in enumerate((1, 2, 3, 4, 6))],
              "layers": [{"kind": "building", "id": "predio", "hero": "phone", "rain": {}}]}
    # S19: as portas além da luz escurecem uma a uma (a da S13 por último); a turma; cada um no seu contorno estreito.
    # Desvio: sem moldura de foto nem silhueta (P4, P8); os figurantes com rosto na foto (anacrônicos, o plano B) e,
    # anos depois, cada um dentro do contorno de uma porta (a porta só em contorno faz a "caixa estreita").
    some = palco([*[porta(x, [*fixo(state="outline"), {"atSec": round(0.9 + 0.4 * i, 2), "state": "dark"}]) for i, x in enumerate(comuns)],
                  s13([*fixo(state="outline"), {"atSec": 2.5, "state": "dark"}]), beira, circulo(0, passos=1, roots={"atSec": 0}), ela()])
    turma = {"type": "pixel_stage", "palettes": [{"atSec": 0, "palette": "sun"}], "layers": [CREME, *figurantes((212, 288, 364, 440))]}
    molde = {"type": "pixel_stage", "palettes": [{"atSec": 0, "palette": "night"}], "layers": [
        FRIO, {"kind": "door", "x": 176, "y": 333, "height": 172, "color": "#5a6a86", "shade": FRIO_COR,
               "states": fixo(state="outline"), "repeat": {"count": 4, "gap": 96}},
        *figurantes((176, 272, 368, 464))]}
    # S20: o círculo respira duas vezes; a câmera abre e só a porta da S13 volta do escuro, entreaberta.
    t_serios = r.em("S20", "Os problemas sérios")

    def respira(t0: float) -> dict:
        a = round(t_serios - t0, 2)
        sizes = [{"atSec": round(0.4 + 0.5 * k, 2), "radius": 36 if k % 2 == 0 else 48} for k in range(4)]
        return palco([s13([*fixo(state="dark"), {"atSec": round(a + 0.2, 2), "state": "ajar"}]), beira,
                      circulo(0, passos=2, stepSec=0.1, sizes=sizes), ela()],
                     camera=[{"atSec": 0, "zoom": 2, "focus": "prota"}, {"atSec": a, "zoom": 1}])

    # S21: o mesmo horizonte; o sol nasce de novo, passa do ponto da S11 e para num ponto alto, sem marca.
    # Dois sóis em sequência: o segundo começa onde o primeiro para (a subida de um sol é curta).
    zenite = palco([{**SOL, "riseAtSec": 0.1, "riseSec": 1.1, "offAtSec": 1.2},
                    {**SOL, "id": "sol_alto", "y": 0.272, "atSec": 1.2, "riseAtSec": 1.2, "riseSec": 1.0}], fundo=MAR)

    # S22–S23: a carta dela e, por cima, a resposta mais curta (sem a mulher, sem a mão de Jung); o caminho do quarto.
    def cartas(t0: float) -> dict:
        b = round(ini["S23"] - t0, 2)
        return {"type": "pixel_stage", "layers": [NOITE,
                {"kind": "page", "id": "pergunta", "look": "letter", "x": 300, "y": 175, "width": 190, "revealAtSec": 0.2, "revealSec": 0.1},
                {"kind": "page", "id": "resposta", "look": "letter", "x": 360, "y": 230, "width": 170, "height": 110,
                 "paragraphs": [2, 3], "atSec": b, "revealAtSec": round(b + 0.15, 2), "revealSec": 0.15}]}

    t_pe = r.em("S23", "surge quando")

    def janela(t0: float) -> dict:  # desvio: sem pegadas (P12) e sem o close do pé
        return quarto([{"atSec": 0, "palette": "night"}],
                      [{"atSec": 0, "pose": "stand", "x": 372}, {"atSec": 0.5, "pose": "walk", "toX": 214}, {"atSec": 3.5, "pose": "stand", "x": 214}],
                      camera=[{"atSec": 0, "zoom": 1}, {"atSec": round(t_pe - t0, 2), "zoom": 2, "focus": "prota.rosto"}], chuva=True)

    marcas = [
        ("s07-1-titulo", 0.0, titulo("As etapas da vida", "etapas")),
        ("s07-2-pagina", t_pag, pagina, round(t_resp - t_pag + 0.7 + 1.7, 2)),
        ("s08-1-mapa", ini["S08"], mapa),
        ("s08-2-quarto", r.em("S08", "Só o adulto"), de_pe),
        ("s08-3-rosto", r.em("S08", "e perceber"), rosto("thoughtful")),
        ("s08-4-titulo", r.em("S08", "é um passo adiante"), titulo("um passo adiante na consciência", "adiante")),
        ("s09-1-chao", ini["S09"], anda),
        ("s09-2-titulo", r.em("S09", "até o meio da vida"), meio),
        ("s10-1-chao", ini["S10"], palco([ela(232)])),
        ("s10-2-titulo", r.em("S10", "a pessoa do formulário"), titulo("Ainda dentro dela", "dentro")),
        ("s11-1-sol", ini["S11"], manha),
        ("s11-2-titulo", r.em("S11", "e vê um mundo"), titulo("um mundo que se alarga", "alarga")),
        ("s12-1-portas", ini["S12"], fechadas),
        ("s12-2-titulo", r.em("S12", "por que essa dúvida"), titulo("por que essa dúvida pesa tanto", "pesa")),
        ("s13-1-portas", ini["S13"], frestas),
        ("s13-2-titulo", r.em("S13", "a necessidade"), titulo("se despedir da inconsciência", "despedir")),
        ("s14-1-quarto", ini["S14"], quarto_puer),
        ("s14-2-rosto", r.em("S14", "algo em nós"), rosto("thoughtful")),
        ("s14-3-titulo", r.em("S14", "resiste a alargar"), titulo("resiste a alargar o horizonte", "resiste")),
        ("s15-1-acende", ini["S15"], acende),  # desvio: sem o título da S15 (não cabe); a figura que acende diz a frase
        ("s15-2-portas", r.em("S15", "Então, qual é o caminho"), caminho),
        ("s16-1-circulo", ini["S16"], penumbra16),
        ("s16-2-alcance", r.em("S16", "se limitar ao alcançável"), raizes),
        ("s17-2-titulo", r.em("S17", "mas não guiam"), titulo("uma consciência mais ampla", "ampla")),
        ("s18-1-predio", ini["S18"], predio),
        ("s18-2-titulo", r.em("S18", "uma realização considerável"), titulo("uma realização considerável", "considerável")),
        ("s19-1-portas", ini["S19"], some),
        ("s19-2-turma", r.em("S19", "Jung lembra os colegas"), turma),
        ("s19-3-molde", r.em("S19", "anos depois"), molde),
        ("s20-1-circulo", ini["S20"], respira),
        ("s20-2-titulo", r.em("S20", "menos na solução"), titulo("seguir lidando com eles", "lidando")),
        ("s21-1-sol", ini["S21"], zenite),
        ("s21-2-titulo", r.em("S21", "a trajetória"), titulo("a trajetória de cada um é única", "única")),
        ("s22-1-ano", ini["S22"], titulo("1933")),
        ("s22-2-cartas", r.em("S22", "a Jung perguntando"), cartas),
        ("s23-2-janela", r.em("S23", "O caminho é o que"), janela),
    ]
    return fila(marcas, r.fim), r.fim


def bloco3() -> tuple[list[dict], float]:
    """S24–S31, S46, S32 e S33: a busca, o conceito, a porta de von Franz, os dois lados do puer, o senex, os dois em
    nós, o figurante escurecido (a protagonista não aparece da S27 à S46) e a virada para a hora azul. Opinião não vai
    à tela: nada escrito na S46 nem na S33."""
    r = Relogio(["S24", "S25", "S26", "S27", "S28", "S29", "S30", "S31", "S46", "S32", "S33"])
    # S24: desvio, sem o celular em modo busca (P10): ela ao celular no quarto (sem a hora 01:14) e o nome em título.
    busca = quarto([{"atSec": 0, "palette": "night"}], [{"atSec": 0, "pose": "phone", "x": 400}],
                   camera=[{"atSec": 0, "zoom": 2, "focus": "prota.rosto"}], chuva=True)
    # S26: só a porta da S13, entreaberta, no palco vazio; depois a luz do outro lado fica mais quente e distante.
    so = dict(height=170, beamTo={"x": 300, "y": 340})
    entreaberta = palco([porta(320, fixo(state="ajar"), "s13", **so)])
    distante = palco([porta(320, [*fixo(state="ajar"), {"atSec": 0.5, "state": "far"}], "s13", **so)])
    # S27: a figura pequena de pé com luz baixa; sentada de braços cruzados, apagada; de pé e acesa.
    t_homem, t_divina = r.em("S27", "o homem-criança"), r.em("S27", "e a criança divina")

    def dois_lados(t0: float) -> dict:
        a, b = round(t_homem - t0, 2), round(t_divina - t0, 2)
        return palco([puer(320, 300, [*fixo(pose="stand", light="low"), {"atSec": a, "pose": "sit_arms", "light": "off"},
                                      {"atSec": b, "pose": "stand", "light": "lit"}])])

    # S28: o senex no banco, com o relógio de parede (desvio do plano: sem mesa).
    senex = palco([{"kind": "senex", "id": "senex", "x": 320, "feetY": 300, "shade": FUNDO_COR, "states": fixo(light="low")},
                   {"kind": "wall_clock", "x": 420, "y": 180, "time": "01:15"}])
    # S29: os dois lado a lado, do mesmo tamanho e com a mesma luz, a câmera em 2× no meio deles.
    # Desvio: sem o contorno grande da protagonista em volta (P4). "meio" é um alvo invisível para a câmera.
    alvo = {"kind": "light_circle", "id": "meio", "x": 320, "y": 257, "radius": 4, "dim": 0, "floor": CHAO_COR, "color": CHAO_COR}
    em_nos = palco([alvo, puer(284, 300, fixo(pose="stand", light="soft")),
                    {"kind": "senex", "id": "senex", "x": 346, "feetY": 300, "shade": FUNDO_COR, "states": fixo(light="soft")}],
                   camera=[{"atSec": 0, "zoom": 2, "focus": "meio"}])
    # S30: desvio, sem silhueta nem sombra no chão (P4): o figurante de gorro escurecido pela penumbra e, à frente dele,
    # a figura pequena; o adulto sai de cena e a figura fica. A protagonista não aparece.
    t_sai = r.em("S30", "as características")

    def beto(x: int, **extra) -> dict:
        return {"kind": "actor", "id": "fig", "assetId": "figurante_beto", "feetY": 330, "poses": [{"atSec": 0, "pose": "stand", "x": x}], **extra}

    def figurante(t0: float) -> dict:
        return palco([beto(320, offAtSec=round(t_sai - t0, 2)), puer(352, 344, fixo(pose="stand", light="low")), penumbra(0.6)])

    # S31: a mesma porta, sozinha, e o palco escurece um degrau (a porta fica fora da penumbra e não apaga).
    provisoria = palco([penumbra(0.45, at=0.8, passos=3, passo_seg=0.3), porta(320, fixo(state="far"), "s13", **so)])
    # S46 (leitura do dono, nada escrito): volta o figurante escurecido; a figura à frente cresce até cobrir quase todo
    # o contorno dele (scale 2 → 4); a câmera abre e mostra a porta entreaberta ao fundo.
    t_cem, t_abre = r.em("S46", "cem por cento"), r.em("S46", "com o menino eterno")

    def cresce(t0: float) -> dict:
        a, b = round(t_cem - t0, 2), round(t_abre - t0, 2)
        pequeno = {**puer(330, 344, fixo(pose="stand", light="low")), "offAtSec": a}
        grande = {**puer(316, 359, fixo(pose="stand", light="low"), pid="puer_grande"), "scale": 4, "atSec": a}
        return palco([beto(300), pequeno, grande, penumbra(0.65), porta(500, fixo(state="far"), "s13", beamTo={"x": 460, "y": 300})],
                     camera=[{"atSec": 0, "zoom": 2, "focus": "fig"}, {"atSec": b, "zoom": 1}])

    # S32–S33 (decisão 3): a chuva para e a luz passa à hora azul em degraus; ela se levanta e fica de pé, sem gesto.
    virada = quarto([{"atSec": 0, "palette": "night"}, {"atSec": 0.3, "palette": "bluehour"}], [{"atSec": 0, "pose": "sit", "x": 400}],
                    chuva={"offAtSec": 0.3}, paletteSteps=6, paletteStepSec=0.7)
    t_voce = r.em("S33", "em que você")

    def de_pe(t0: float) -> dict:
        return quarto([{"atSec": 0, "palette": "bluehour"}], [{"atSec": 0, "pose": "stand", "x": 372}],
                      camera=[{"atSec": 0, "zoom": 2, "focus": "prota.rosto"}, {"atSec": round(t_voce - t0, 2), "zoom": 1}])

    ini = r.ini
    marcas = [
        ("s24-1-titulo", 0.0, titulo("A vida provisória", "provisória")),
        ("s24-2-busca", r.em("S24", "Quem procura"), busca),
        ("s24-3-titulo", r.em("S24", "puer aeternus"), titulo("Puer aeternus: menino eterno", "Puer aeternus")),
        ("s25-2-titulo", r.em("S25", "e o apelido"), titulo("Conceito, não diagnóstico", "não diagnóstico")),
        ("s26-1-titulo", ini["S26"], titulo("Marie-Louise von Franz", "von Franz")),
        ("s26-2-porta", r.em("S26", "descreveu assim"), entreaberta),
        ("s26-3-titulo", r.em("S26", "por enquanto"), titulo("por enquanto se faz isto ou aquilo", "por enquanto")),
        ("s26-4-porta", r.em("S26", "e há sempre"), distante, 2.0),
        ("s27-1-puer", ini["S27"], dois_lados, round(t_divina - ini["S27"] + 0.6 + 1.7, 2)),
        ("s27-2-titulo", r.em("S27", "o potencial de crescer"), titulo("a esperança no futuro", "esperança")),
        ("s28-1-senex", ini["S28"], senex),
        ("s28-2-titulo", r.em("S28", "o velho em latim"), titulo("disciplinado, responsável e ordenado", "ordenado")),
        ("s29-1-dois", ini["S29"], em_nos),
        ("s29-2-titulo", r.em("S29", "e que o desequilíbrio"), titulo("desequilíbrio não é aconselhável", "desequilíbrio")),
        ("s30-1-figurante", ini["S30"], figurante),
        ("s31-1-porta", ini["S31"], provisoria),
        ("s46-1-figurante", ini["S46"], cresce),
        ("s32-1-quarto", ini["S32"], virada),
        ("s32-2-titulo", r.em("S32", "quem tem um temperamento"), titulo("sofre com problemas sem estar doente", "doente")),
        ("s33-1-quarto", ini["S33"], de_pe),
    ]
    return fila(marcas, r.fim), r.fim


def bloco4() -> tuple[list[dict], float]:
    """S34–S39, a pesquisa como contraponto. Desvio: sem tela dividida (P9) nem ícones (P11) nem texto no palco (P8):
    cortes alternados, títulos e a folha da lista; números e rótulos como nas claims."""
    r = Relogio(["S34", "S35", "S36", "S37", "S38", "S39"])
    dentro = palco([ela(232)], paleta="bluehour", fundo=AZUL)  # o chão da S09, na hora azul (sem a sombra, P4)
    tres = ["SIM", TERCEIRA, "NÃO"]
    respostas = formulario([{"options": tres, "focus": 1, "atSec": 0}], clock="", pergunta=PESQUISA, largo=True)
    manha = palco([{**SOL, "riseAtSec": 0.2, "riseSec": 1.8}], paleta="bluehour", fundo=MAR_AZUL)
    gente = {"type": "pixel_stage", "layers": [PALCO, *figurantes((104, 248, 392, 536))], "grid": [640, 360]}  # a gente da S04
    # A lista (F12): oito linhas e o bloco dos quatro marcos no fim aparecem de cima para baixo; a câmera fecha no fim.
    lista = {"type": "pixel_stage", "layers": [NOITE, folha("O QUE FAZ ALGUÉM ADULTO", "EUA", paragraphs=LISTA, revealAtSec=0.2, revealSec=0.22)],
             "camera": [{"atSec": 0, "zoom": 1}, {"atSec": 2.2, "zoom": 2, "focus": "folha.p9"}]}
    sessenta = {"type": "number", "value": 60, "suffix": "%", "label": "de 25 a 29 anos: sim, sem ressalva (EUA, 2014)"}
    # O 77% sozinho, logo depois do 60%: no `pixel-art`, a comparação sempre desenha uma seta entre os dois valores
    # (qualquer `mode`), e a seta diria que um vira o outro, quando são faixas de idade diferentes no mesmo ano (F20).
    # Ajuste feito depois do review: mesmo componente do 60% e do 20%.
    setenta = {"type": "number", "value": 77, "suffix": "%", "label": "de 30 a 39 anos: sim, sem ressalva (EUA, 2014)"}
    # S38: o formulário de 2014 (a pergunta da F20) com a câmera na terceira caixa. Desvio: sem o "?" ao lado (P8).
    aberta = {**formulario([{"options": tres, "focus": 1, "atSec": 0}], clock="", pergunta="VOCÊ SENTE QUE JÁ CHEGOU À VIDA ADULTA?", largo=True),
              "camera": [{"atSec": 0, "zoom": 1}, {"atSec": round(r.em("S38", "deixa uma pergunta") - r.ini["S38"], 2), "zoom": 2, "focus": "celular.caixa2"}]}
    vinte = {"type": "number", "value": 20, "suffix": "%", "label": "de 30 a 39 anos ainda marcam a terceira caixa"}
    topo = {"type": "pixel_stage", "layers": [NOITE, folha("O QUE FAZ ALGUÉM ADULTO", "2001", paragraphs=LISTA)],
            "camera": [{"atSec": 0, "zoom": 1}, {"atSec": 0.8, "zoom": 2, "focus": "folha.p1"}]}
    t_nenhum = round(r.em("S34", "Nenhum dos dois") - 0.15, 2)  # S34.4: dentro e respostas de novo, 1 s cada
    marcas = [
        ("s34-1-titulo", 0.0, titulo("Dois jeitos de olhar", "olhar")),
        ("s34-2-dentro", r.em("S34", "Jung descreve"), dentro),
        ("s34-3-respostas", r.em("S34", "e a pesquisa"), respostas),
        ("s34-4-dentro", t_nenhum, dentro),
        ("s34-5-respostas", t_nenhum, respostas),
        ("s35-1-manha", r.ini["S35"], manha),
        ("s35-2-titulo", r.em("S35", "ganhar dinheiro"), titulo("dinheiro, família e filhos")),
        ("s35-3-titulo", r.em("S35", "o propósito evidente"), titulo("o propósito evidente da natureza", "natureza")),
        ("s36-1-gente", r.ini["S36"], gente),
        ("s36-2-lista", r.em("S36", "terminar os estudos"), lista),
        ("s36-3-titulo", r.em("S36", "ficam no fim"), titulo("ficam no fim da lista", "fim")),
        ("s37-1-numero", r.em("S37", "Numa outra pesquisa"), sessenta),
        ("s37-2-numero", r.em("S37", "à pergunta do formulário"), setenta),
        ("s38-1-formulario", r.ini["S38"], aberta),
        ("s38-2-numero", r.em("S38", "uma em cada cinco"), vinte),
        ("s39-1-lista", r.ini["S39"], topo),
        ("s39-2-titulo", r.em("S39", "a responsabilidade por si"), titulo("responsabilidade por si", "responsabilidade")),
        ("s39-3-titulo", r.em("S39", "ao longo de anos"), titulo("sem um dia marcado", "marcado")),
    ]
    return fila(marcas, r.fim), r.fim


def pausa() -> tuple[list[dict], float]:
    """S40: o cartão sóbrio do CVV, fora do pixel (estilo `swiss` escuro, emendado com corte seco). O 188 não rola."""
    r = Relogio(["S40"])
    marcas = [
        ("s40-1-cartao", 0.0, {"type": "backdrop"}),  # o cartão liso, sem texto
        ("s40-2-cvv", r.em("S40", "O CVV"), titulo("CVV, Centro de Valorização da Vida", "CVV"), 2.6),
        # Título, não `number`: com `from: 188`, o hodômetro mostra "298" na primeira metade da rolagem (defeito do
        # kit). Um telefone errado no cartão do CVV não pode passar. Ajuste feito depois do review (F45).
        ("s40-3-188", r.em("S40", "apoio emocional"), titulo("CVV 188: apoio emocional de graça, 24 horas por dia", "188"), 3.1),
    ]
    return fila(marcas, r.fim), r.fim


# --- Shorts 2 e 3: o meio refeito em vertical (formato "chamada de vídeo") ---------------------------------------
# Grade 360 × 640: a mesma célula de 3 px do 16:9, então ela, as portas, o círculo e os figurantes têm o tamanho do
# longo. O quadro inteiro é pixel art; o vídeo satisfatório e a legenda entram depois, no ffmpeg. Reservas, em células:
# o quadrinho de x 223 a 342 e de y 32 a 243 (62–95 % e 5–38 %) e a legenda de y 474 a 550 (74–86 %). Nada importante
# no quadrinho e nenhum título na legenda. No zoom 2 (a janela de 180 × 320 células), o quadrinho cobre as células
# x0 + 112 a x0 + 171 e y0 + 16 a y0 + 122: a câmera mira um alvo invisível no chão que deixa a figura à esquerda dele.
V_GRADE = [360, 640]
V_CHAO = 390  # a base da parede do fundo; as portas de 130 de altura sobem até 261, abaixo do quadrinho
V_FUNDO = {"kind": "flat", "color": FUNDO_COR, "low": "#352c4e", "floor": {"y": V_CHAO, "color": CHAO_COR, "line": "#4a4066"}}
V_PES = 470  # pés dela e dos figurantes: a cabeça em 309 e o pé logo acima da legenda
V_X = 180  # ela no meio
V_PORTAS = (35, 105, 255, 325)  # duas de cada lado dela; a da S13 é a 105, à esquerda, longe do quadrinho
V_S13 = 105
V_FACHO = {"x": 150, "y": 466}  # o facho da porta da S13 chega perto do pé esquerdo dela


def v_porta(x: int, estados: list[dict] | None = None, pid: str | None = None, altura: int = 130, **extra) -> dict:
    return {**porta(x, estados, pid, **extra), "y": V_CHAO, "height": altura}


def v_s13(estados: list[dict]) -> dict:
    return v_porta(V_S13, estados, "s13", beamTo=V_FACHO)


def v_ela() -> dict:
    return ela(V_X, feet=V_PES)


def alvo(x: int, y: int = 402) -> dict:
    """O ponto da câmera: um círculo de luz mínimo, da cor do chão e sem penumbra (no chão, não aparece). Fica antes
    de tudo o que a penumbra escurece, para escurecer junto com o chão."""
    return {"kind": "light_circle", "id": "alvo", "x": x, "y": y, "radius": 4, "dim": 0, "floor": CHAO_COR, "color": CHAO_COR}


def v_circulo(**extra) -> dict:
    return {**circulo(**extra), "x": V_X, "y": V_PES - 4}


def v_palco(camadas: list[dict], camera: list[dict] | None = None, fundo: dict = V_FUNDO) -> dict:
    return {**palco(camadas, camera, fundo=fundo), "grid": V_GRADE}


def perto(t: float = 0.0) -> dict:
    """Zoom 2 no alvo (12 colunas à direita dela): ela entre 28 % e 59 % da largura, a cabeça em 21 % da altura."""
    return {"atSec": t, "zoom": 2, "focus": "alvo"}


def quarto_alto(paletas: list[dict], expressoes: list[dict], chuva: bool | dict = False, **campos) -> dict:
    """O quarto em pé do Short (`bedroom_tall`, grade 90 × 160) com o retrato dela embaixo, sem fala nem celular."""
    rain = {"rain": chuva if isinstance(chuva, dict) else {}} if chuva else {}
    return {"type": "pixel_stage", "grid": [90, 160], "palettes": paletas, **campos,
            "layers": [{"kind": "bedroom_tall", **rain},
                       {"kind": "portrait", "id": "ela", "assetId": "protagonista_rosto", "expressions": expressoes}]}


def em_quadros(cenas: list[dict], fim: float, fps: int = 30) -> list[dict]:
    """Cada corte no quadro mais perto do seu segundo e o último no fim da voz: o lote tem os quadros da fala (o kit
    arredonda cada cena sozinha, e a soma podia sobrar ou faltar um quadro)."""
    t, antes, certas = 0.0, 0, []
    for n, c in enumerate(cenas):
        t += c["durationSec"]
        q = round(fim * fps) if n == len(cenas) - 1 else round(t * fps)
        certas.append({**c, "durationSec": round((q - antes) / fps, 4)})
        antes = q
    return certas


def short2_meio() -> tuple[list[dict], float]:
    """S16, S19 e S20, coladas: o círculo de luz, as portas que somem, a turma e o molde, a respiração e a porta que
    volta. Desvios do bloco 2: sem a figura pequena na beira (a S15 fica fora do Short) e sem as raízes (vinham da S17,
    também fora). Quatro portas em vez de cinco: a vertical não comporta cinco ao lado dela."""
    r = Relogio(["S16", "S19", "S20"])
    ini = r.ini
    outras = [x for x in V_PORTAS if x != V_S13]
    # S16.1: as portas passam a contorno, a da S13 apaga a luz, o círculo acende nos pés dela; zoom 2.
    circulo16 = v_palco([alvo(V_X + 12), *[v_porta(x, [{"atSec": 0, "state": "outline"}]) for x in outras],
                         v_s13([*fixo(state="ajar"), {"atSec": 0.05, "state": "outline"}]), v_circulo(at=0.3), v_ela()],
                        camera=[perto()])
    # S16.2: a câmera abre (1×) e as portas ficam além da luz, só em contorno. Sem título: a frase dura fica na voz.
    alcance = v_palco([*[v_porta(x, fixo(state="outline")) for x in outras], v_s13(fixo(state="outline")),
                       v_circulo(passos=1), v_ela()])
    # S19.1: as portas além da luz escurecem uma a uma, a da S13 por último.
    some = v_palco([*[v_porta(x, [*fixo(state="outline"), {"atSec": round(0.9 + 0.4 * i, 2), "state": "dark"}]) for i, x in enumerate(outras)],
                    v_s13([*fixo(state="outline"), {"atSec": 2.5, "state": "dark"}]), v_circulo(passos=1), v_ela()])
    # S19.2: a foto da turma no creme (os figurantes com rosto, plano B do P4); S19.3: cada um no contorno de uma porta.
    creme = {**CREME, "floor": {**CREME["floor"], "y": V_PES + 1}}
    turma = {"type": "pixel_stage", "grid": V_GRADE, "palettes": [{"atSec": 0, "palette": "sun"}],
             "layers": [creme, *[{**f, "feetY": V_PES} for f in figurantes((72, 144, 216, 288))]]}
    frio = {**FRIO, "floor": {**FRIO["floor"], "y": V_PES + 1}}
    molde = {"type": "pixel_stage", "grid": V_GRADE, "palettes": [{"atSec": 0, "palette": "night"}], "layers": [
        frio, {"kind": "door", "x": 54, "y": V_PES + 1, "height": 172, "color": "#5a6a86", "shade": FRIO_COR,
               "states": fixo(state="outline"), "repeat": {"count": 4, "gap": 84}},
        *[{**f, "feetY": V_PES} for f in figurantes((54, 138, 222, 306))]]}
    # S20.1–S20.2: o círculo respira duas vezes; a câmera abre e só a porta da S13 volta do escuro, entreaberta.
    t_serios = r.em("S20", "Os problemas sérios")

    def respira(t0: float) -> dict:
        a = round(t_serios - t0, 2)
        sizes = [{"atSec": round(0.4 + 0.5 * k, 2), "radius": 36 if k % 2 == 0 else 48} for k in range(4)]
        return v_palco([alvo(V_X + 12), v_s13([*fixo(state="dark"), {"atSec": round(a + 0.2, 2), "state": "ajar"}]),
                        v_circulo(passos=2, stepSec=0.1, sizes=sizes), v_ela()],
                       camera=[perto(), {"atSec": a, "zoom": 1}])

    marcas = [
        ("s16-1-circulo", 0.0, circulo16),
        ("s16-2-alcance", r.em("S16", "se limitar ao alcançável"), alcance),
        ("s19-1-portas", ini["S19"], some),
        ("s19-2-turma", r.em("S19", "Jung lembra os colegas"), turma),
        ("s19-3-molde", r.em("S19", "anos depois"), molde),
        ("s20-1-circulo", ini["S20"], respira),
        ("s20-2-titulo", r.em("S20", "menos na solução"), titulo("seguir lidando com eles", "lidando")),
    ]
    return em_quadros(fila(marcas, r.fim), r.fim), r.fim


def short3_meio() -> tuple[list[dict], float]:
    """S26, S27, S46, S32 e S33, coladas: a porta de von Franz, os dois lados do puer, o figurante escurecido com o
    puer que cresce (S46, nada escrito) e o quarto que passa à hora azul (S32 e S33, nada escrito na S33). Desvio do
    bloco 3: o quarto é o close em pé do Short (`bedroom_tall`); ela não se levanta (a pose não existe no close), e o
    rosto passa do pensativo ao neutro na frase do dono."""
    r = Relogio(["S26", "S27", "S46", "S32", "S33"])
    ini = r.ini
    # S26: só a porta da S13, entreaberta, no palco vazio, à esquerda do quadrinho; depois a luz do outro lado esquenta.
    so = dict(altura=170, beamTo={"x": 145, "y": 468})
    entreaberta = v_palco([v_porta(170, fixo(state="ajar"), "s13", **so)])
    distante = v_palco([v_porta(170, [*fixo(state="ajar"), {"atSec": 0.5, "state": "far"}], "s13", **so)])
    # S27: a figura pequena (escala 2, como no longo) no zoom 2, no meio da tela; luz baixa, apagada de braços
    # cruzados, acesa de pé.
    t_homem, t_divina = r.em("S27", "o homem-criança"), r.em("S27", "e a criança divina")

    def dois_lados(t0: float) -> dict:
        a, b = round(t_homem - t0, 2), round(t_divina - t0, 2)
        estados = [*fixo(pose="stand", light="low"), {"atSec": a, "pose": "sit_arms", "light": "off"},
                   {"atSec": b, "pose": "stand", "light": "lit"}]
        return v_palco([alvo(V_X, 431), puer(V_X, V_PES, estados, scale=2)], camera=[{"atSec": 0, "zoom": 2, "focus": "alvo"}])

    # S46 (leitura do dono, nada escrito): o figurante escurecido com a figura pequena aos pés; em "cem por cento" ela
    # cresce (escala 2 → 4) até cobrir quase todo o contorno dele; a câmera abre e mostra a porta ao fundo, à direita,
    # abaixo do quadrinho. No zoom 2, os dois ficam à esquerda (a cabeça da figura grande para em 59 % da largura) e a
    # porta fica fora do quadro: só o facho entra pela direita.
    t_cem, t_abre = r.em("S46", "cem por cento"), r.em("S46", "com o menino eterno")
    # A frase do dono começa sem texto na tela: o título da S27 fica até o começo da S46 (no longo, ele passa 0,5 s
    # para a S28). Para caber, a figura acesa fica 2 s depois de "criança divina" (no longo, 2,3 s).
    t_esperanca = r.em("S27", "o potencial de crescer")
    bx = 150

    def cresce(t0: float) -> dict:
        a, b = round(t_cem - t0, 2), round(t_abre - t0, 2)
        beto = {"kind": "actor", "id": "fig", "assetId": "figurante_beto", "feetY": V_PES, "poses": [{"atSec": 0, "pose": "stand", "x": bx}]}
        pequeno = {**puer(bx + 22, V_PES + 14, fixo(pose="stand", light="low"), scale=2), "offAtSec": a}
        grande = {**puer(bx + 16, V_PES + 29, fixo(pose="stand", light="low"), pid="puer_grande"), "scale": 4, "atSec": a}
        return v_palco([alvo(bx + 36), beto, pequeno, grande, {**penumbra(0.65), "y": 639},
                        v_porta(310, fixo(state="far"), "s13", altura=140, beamTo={"x": 268, "y": 452})],
                       camera=[{"atSec": 0, "zoom": 2, "focus": "alvo"}, {"atSec": b, "zoom": 1}])

    # S32: a chuva para e a luz do quarto passa à hora azul em degraus longos; ela volta à imagem, pensativa.
    virada = quarto_alto([{"atSec": 0, "palette": "night"}, {"atSec": 0.3, "palette": "bluehour"}],
                         [{"atSec": 0, "expression": "thoughtful"}], chuva={"offAtSec": 0.3}, paletteSteps=6, paletteStepSec=0.7)
    t_voce = r.em("S33", "em que você")

    def calma(t0: float) -> dict:  # S33 (frase do dono, nada escrito): a hora azul já entrou; o rosto descansa
        return quarto_alto([{"atSec": 0, "palette": "bluehour"}],
                           [{"atSec": 0, "expression": "thoughtful"}, {"atSec": round(t_voce - t0, 2), "expression": "neutral"}])

    marcas = [
        ("s26-1-titulo", 0.0, titulo("Marie-Louise von Franz", "von Franz")),
        ("s26-2-porta", r.em("S26", "descreveu assim"), entreaberta),
        ("s26-3-titulo", r.em("S26", "por enquanto"), titulo("por enquanto\nse faz isto\nou aquilo", "por enquanto")),
        ("s26-4-porta", r.em("S26", "e há sempre"), distante, 2.0),
        ("s27-1-puer", ini["S27"], dois_lados, round(t_divina - ini["S27"] + 0.6 + 1.4, 2)),
        ("s27-2-titulo", t_esperanca, titulo("a esperança\nno futuro", "esperança"), round(ini["S46"] - t_esperanca, 2)),
        ("s46-1-figurante", ini["S46"], cresce),
        ("s32-1-quarto", ini["S32"], virada),
        ("s32-2-titulo", r.em("S32", "quem tem um temperamento"), titulo("sofre com problemas sem estar doente", "doente")),
        ("s33-1-quarto", ini["S33"], calma),
    ]
    return em_quadros(fila(marcas, r.fim), r.fim), r.fim


# O estilo de cada lote (os outros são `pixel-art`, com os assets da protagonista e dos figurantes).
ESTILO = {"pausa": {"style": "swiss", "styleOverrides": {"bg": "dark"}, "assets": {}}}
FORMATO = {"short2-meio": "vertical", "short3-meio": "vertical"}  # os outros são `landscape-hd`
# No vertical, a letra do título no tamanho padrão (`medium`) cabe 11 por linha: quebrava MARIE-LOUISE no meio e fazia
# caixas de 4 linhas que subiam no quadrinho. Com `small`, cabem 14; os títulos ficam em 2 ou 3 linhas, de 38 % a 62 %
# da altura no máximo. Os `\n` dos títulos escolhem a quebra.
for _lote in FORMATO:
    ESTILO[_lote] = {"styleOverrides": {"size": "small"}}


def main() -> None:
    lote = sys.argv[1]
    cenas, fim = {"bloco1": bloco1, "bloco2": bloco2, "bloco3": bloco3, "bloco4": bloco4, "pausa": pausa,
                  "fecho": fecho, "short2-meio": short2_meio, "short3-meio": short3_meio}[lote]()
    out = EP / "kit" / "lotes" / lote
    out.mkdir(parents=True, exist_ok=True)
    content = {"version": 2, "format": FORMATO.get(lote, "landscape-hd"), "fps": 30, "style": "pixel-art", "assets": ASSETS,
               **ESTILO.get(lote, {}), "scenes": cenas}
    (out / "content.json").write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    t, linhas = 0.0, []
    for c in cenas:
        linhas.append(f"{t:6.2f}s  {c['id']}  ({c['durationSec']:.2f} s)")
        t += c["durationSec"]
    linhas.append(f"total {t:.2f} s (voz {fim:.2f} s)")
    (out / "planos.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("\n".join(linhas))


if __name__ == "__main__":
    main()
