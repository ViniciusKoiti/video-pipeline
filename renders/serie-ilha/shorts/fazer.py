# ruff: noqa: E501  (falas, legendas e trechos de JavaScript em strings)
"""Monta o Short 9:16 de um capítulo: cena vertical, mapa de tempo (pausas curtas + voz acelerada) e som.

  .venv/bin/python renders/serie-ilha/shorts/fazer.py 1 2 3 4 5 6      (na raiz do auto-play)

Não toca nos arquivos 16:9: escreve em shorts/capN/.
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

AQUI = Path(__file__).resolve().parent
ILHA = AQUI.parent
RAIZ = ILHA.parents[1]
KIT = RAIZ / "data/sfx/kit/sounds"
TRILHA = RAIZ / "data/music/animado/ytal-happy-tails.mp3"
SR = 48000
sys.path[:0] = [str(AQUI), str(ILHA / "comum")]
from enquadres import PULAR, TEXTOS, VC  # noqa: E402
from sons import efeitos  # noqa: E402


def trocar(s: str, velho: str, novo: str, obrigatorio=True) -> str:
    n = s.count(velho)
    if n != 1 and (obrigatorio or n > 1):
        raise SystemExit(f"esperava 1 ocorrência, achei {n}: {velho!r}")
    return s.replace(velho, novo)


def cena_vertical(n: int, pasta: Path) -> None:
    s = (ILHA / f"cap{n}/cena.js").read_text()
    s = trocar(s, "const L = 1280, A = 720, PX = 1.5;", "const L = 720, A = 1280, PX = 1.5;")
    s = trocar(
        s,
        "const camera = (p, a, fov = 30) => { cam.fov = fov; cam.updateProjectionMatrix(); cam.position.set(...p); cam.lookAt(...a); };",
        "const camera = (p, a, fov = 30) => vcamera(p, a, fov);",
    )
    s = trocar(s, "const t = f / FPS;", "const t = f / FPS; TQ = t;")
    s = trocar(s, "function legenda(t) {", "function legendaLarga(t) {")
    s = trocar(s, "function textoGrande(", "function textoGrandeLargo(")
    s = trocar(s, "function badge(", "function badgeLargo(")
    s = trocar(s, "function balao(", "function balaoLargo(")
    extra = ""
    if "function pilulas(" in s:
        s = trocar(s, "function pilulas(", "function pilulasLargas(")
        extra += "function pilulas(lista) { for (let i = 0; i < lista.length; i += 2) { const q = 0.92; ctx.save(); ctx.translate(SX - (L / 2) * q, 236 + (i / 2) * 92 - 46 * q); ctx.scale(q, q); pilulasLargas(lista.slice(i, i + 2)); ctx.restore(); } }\n"
    if "function pilula()" in s:
        s = trocar(s, "function pilula()", "function pilulaLarga()")
        extra += "function pilula() { ctx.save(); ctx.translate(SX - L / 2, 192); pilulaLarga(); ctx.restore(); }\n"
    if "function etiqueta(" in s:
        s = trocar(s, "function etiqueta(", "function etiquetaLarga(")
        extra += 'function etiqueta([x, y], txt, k = 1, cor = "#fffdf6", letra = "#2b1c12", px = 28) { const w = largura(txt, `900 ${px}px sans-serif`) + px * 1.3, q = Math.min(1, 575 / w), m = (w * q) / 2; etiquetaLarga([dentro(x, 40 + m, 627 - m), dentro(y, 310, 760)], txt, k, cor, letra, px * q); }\n'
    for velho, novo in TEXTOS[n]:
        s = trocar(s, velho, novo)
    addon = (
        (AQUI / "vertical.js").read_text()
        + extra
        + f"const PULAR = {json.dumps(PULAR.get(n, []))};\n"
        + VC[n]
        + "\n"
    )
    s = trocar(
        s, "window.total = Math.round(T.dur * FPS);", addon + "window.total = Math.round(T.dur * FPS);"
    )
    (pasta / "cena.js").write_text(s)
    shutil.copy(ILHA / "cap2/index.html", pasta / "index.html")
    shutil.copy(ILHA / f"cap{n}/tempo.json", pasta / "tempo.json")
    for link, alvo in (
        ("vendor", "../../../onca-na-choca/short-v1/vendor"),
        ("pacotes", "../../../../data/cache/arte-3d"),
    ):
        if not (pasta / link).exists():
            (pasta / link).symlink_to(alvo)


def ler(arq: Path) -> np.ndarray:
    cru = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(arq), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
        capture_output=True,
        check=True,
    ).stdout
    return np.frombuffer(cru, dtype=np.float32).copy()


def original(n: int):
    """Voz no tempo 16:9, efeitos [(nome, instante, ganho, [duração])] e as palavras do capítulo."""
    pasta = ILHA / f"cap{n}"
    T = json.loads((pasta / "tempo.json").read_text())
    if n <= 2:  # os capítulos 1 e 2 têm mix.py próprio: executa só até o mar, anotando os efeitos
        lista = []
        fonte = (
            (pasta / "mix.py").read_text().split("# mar contínuo")[0].replace("def efeito(", "def _sem_uso(")
        )
        ns = {
            "__file__": str(pasta / "mix.py"),
            "efeito": lambda nome, quando, ganho: lista.append((nome, quando, ganho)),
        }
        exec(compile(fonte, "mix", "exec"), ns)  # noqa: S102 (código deste repositório)
        voz = ns["fala"]
    else:
        V = json.loads((pasta / "voz/falas.json").read_text())
        voz = np.zeros(int(T["dur"] * SR), dtype=np.float32)
        for ident, v in V.items():
            x = ler(pasta / v["arquivo"])
            i = int(T["ini"][ident] * SR)
            voz[i : i + len(x)] += x[: len(voz) - i]
        lista = efeitos(f"cap{n}", T["marcas"], T["ini"], T["durLongo"], T["dur"])
    palavras = sorted((p for f in T["falas"].values() for p in f["palavras"]), key=lambda p: p["ini"])
    return voz, lista, palavras


def silencios(voz: np.ndarray):
    passo = SR // 100
    q = len(voz) // passo
    mudo = np.sqrt((voz[: q * passo].reshape(q, passo) ** 2).mean(axis=1)) < 0.006
    i = 0
    while i < q:
        if mudo[i]:
            j = i
            while j < q and mudo[j]:
                j += 1
            yield i * passo, j * passo
            i = j
        else:
            i += 1


def enxugar(voz: np.ndarray):
    """Encurta as pausas. Devolve a voz enxuta e os pontos (tempo original, tempo enxuto) do mapa."""
    cortes = []
    for a, b in silencios(voz):
        seg = (b - a) / SR
        if a == 0:
            alvo = 0.08
        elif b >= len(voz) - SR // 50:
            alvo = 0.42
        elif seg <= 0.22:
            continue
        else:
            alvo = 0.32 if seg > 1.0 else 0.22 if seg > 0.45 else 0.17
        if seg > alvo:
            cortes.append((a, b, int(alvo * SR)))
    partes, src, dst, pos, saida = [], [0.0], [0.0], 0, 0
    for a, b, fica in cortes:
        partes.append(voz[pos:a])
        saida += a - pos
        src.append(a / SR), dst.append(saida / SR)
        partes += [voz[a : a + fica // 2], voz[b - (fica - fica // 2) : b]]
        saida += fica
        src.append(b / SR), dst.append(saida / SR)
        pos = b
    partes.append(voz[pos:])
    saida += len(voz) - pos
    src.append(len(voz) / SR), dst.append(saida / SR)
    return np.concatenate(partes), np.array(src), np.array(dst)


def passa_baixa(x, n):
    c = np.cumsum(np.concatenate([[0.0], x], dtype=np.float64))
    y = (c[n:] - c[:-n]) / n
    return np.pad(y, (0, len(x) - len(y)), mode="edge").astype(np.float32)


def som(n: int, pasta: Path) -> None:
    voz, lista, palavras = original(n)
    curta, src, dst = enxugar(voz)
    falado = np.interp(palavras[-1]["fim"], src, dst) - np.interp(palavras[0]["ini"], src, dst)
    vel = float(np.clip(3.2 / (len(palavras) / falado), 1.1, 1.22))
    saida = pasta / "saida"
    saida.mkdir(exist_ok=True)
    sf.write(saida / "voz-curta.wav", curta, SR)
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(saida / "voz-curta.wav"),
            "-af",
            f"atempo={vel:.4f}",
            "-ar",
            str(SR),
            str(saida / "voz-rapida.wav"),
        ],
        check=True,
    )
    rapida = ler(saida / "voz-rapida.wav")
    dst = dst / vel
    dur = float(dst[-1])
    novo = lambda t: float(np.interp(t, src, dst))  # noqa: E731
    N = int(dur * SR)
    mix = np.zeros(N, dtype=np.float32)
    mix[: min(N, len(rapida))] += rapida[:N]

    def somar(x, instante):
        i = max(0, int(instante * SR))
        q = min(len(x), N - i)
        if q > 0:
            mix[i : i + q] += x[:q]

    rng = np.random.default_rng(7)
    for ev in lista:
        nome, quando, ganho = ev[:3]
        if nome.startswith("@"):
            seg = novo(quando + ev[3]) - novo(quando)
            if nome == "@cochicho":
                q = int(seg * SR)
                base = rng.standard_normal(q).astype(np.float32)
                faixa = passa_baixa(base, 9) - passa_baixa(base, 40)
                sil = np.maximum(
                    0, passa_baixa(passa_baixa(rng.standard_normal(q).astype(np.float32), 3600), 3600)
                )
                x = (
                    faixa
                    * (sil / (sil.max() + 1e-9))
                    * np.linspace(0.15, 1, q)
                    * np.minimum(1, np.linspace(0, seg / 0.25, q)[::-1])
                )
                somar((x * ganho / np.abs(x).max()).astype(np.float32), novo(quando))
            else:
                passo = 0.0
                while passo < seg:
                    q = int(0.09 * SR)
                    x = passa_baixa(rng.standard_normal(q).astype(np.float32), 18) * np.exp(
                        -np.linspace(0, 6, q)
                    )
                    somar(
                        (x * ganho / np.abs(x).max() * rng.uniform(0.6, 1)).astype(np.float32),
                        novo(quando) + passo,
                    )
                    passo += 0.24 - 0.14 * passo / seg + rng.uniform(-0.02, 0.02)
            continue
        x, taxa = sf.read(next(KIT.rglob(f"{nome}.wav")), dtype="float32", always_2d=True)
        x = x.mean(axis=1)
        x = np.interp(np.arange(0, len(x), taxa / SR), np.arange(len(x)), x).astype(np.float32)
        somar(x * ganho / max(1e-6, np.abs(x).max()), novo(quando))
    tt = np.arange(N) / SR
    mar = passa_baixa(passa_baixa(np.random.default_rng(7).standard_normal(N).astype(np.float32), 56), 24)
    mar *= 0.6 + 0.4 * (0.5 + 0.5 * np.sin(2 * np.pi * tt / 4.6 - 1.2)) ** 2
    mar *= 0.005 / np.sqrt(np.mean(mar**2))
    mix += mar * np.clip(np.minimum(tt / 0.3, (dur - tt) / 0.3), 0, 1)
    # trilha baixa: 19 dB abaixo da voz
    musica = ler(TRILHA)
    musica = np.tile(musica, N // len(musica) + 1)[:N]
    ativa = rapida[np.abs(rapida) > 0.01]
    musica *= np.sqrt(np.mean(ativa**2)) * 10 ** (-19 / 20) / np.sqrt(np.mean(musica**2))
    mix += musica * np.clip(np.minimum(tt / 0.15, (dur - tt) / 0.35), 0, 1).astype(np.float32)
    sf.write(saida / "mix-bruto.wav", mix / max(1.0, np.abs(mix).max() / 0.97), SR)
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            str(saida / "mix-bruto.wav"),
            "-af",
            "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-ar",
            "48000",
            "-ac",
            "2",
            str(saida / "mix.wav"),
        ],
        check=True,
    )
    ritmo = len(palavras) / (novo(palavras[-1]["fim"]) - novo(palavras[0]["ini"]))
    antes = len(voz) / SR
    (pasta / "mapa.json").write_text(
        json.dumps(
            {
                "src": src.round(4).tolist(),
                "novo": dst.round(4).tolist(),
                "dur": round(dur, 3),
                "velocidade": round(vel, 3),
                "palavras_por_s": round(ritmo, 2),
            }
        )
    )
    print(f"cap{n}: {antes:.1f} s -> {dur:.1f} s | voz {vel:.2f}x | {ritmo:.2f} palavras/s", flush=True)


for arg in sys.argv[1:]:
    n = int(arg)
    pasta = AQUI / f"cap{n}"
    (pasta / "saida").mkdir(parents=True, exist_ok=True)
    cena_vertical(n, pasta)
    som(n, pasta)
