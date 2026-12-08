"""Monta o Short da enchente, sem fala: clipes de `out/`, chuva e rio sintetizados, efeitos e reações de voz.

O trecho de cada cena começa em `inicio` e dura `duracao` (sem ela, o que `cenas.json` marca em `tempo`).
Escolhas, efeitos e reações ficam em `montagem.json`. Chuva e rio são ruído filtrado gerado aqui pelo ffmpeg
(som original, sem licença de terceiro); os efeitos vêm de `data/sfx/kit/` (CC0) e as reações da capivara, de
`vozes/` (CC0, `vozes/LICENCAS.md`). Nunca sobrescreve: cada montagem sai como `out/enchente-vN.mp4`.

Uso: uv run python renders/teste-ltx/enchente/montar.py
"""

import json
import subprocess
from pathlib import Path

AQUI = Path(__file__).resolve().parent
OUT = AQUI / "out"
SONS = AQUI.parents[2] / "data/sfx/kit/sounds"
VOZES = AQUI / "vozes"
ESTEREO = "aresample=48000,aformat=channel_layouts=stereo"
CHUVA = (
    "anoisesrc=color=pink:sample_rate=48000:amplitude=0.5:seed=11:duration={d},highpass=f=500,"
    "lowpass=f=7500"
)
RIO = (
    "anoisesrc=color=brown:sample_rate=48000:amplitude=0.6:seed=23:duration={d},highpass=f=70,lowpass=f=700,"
    "tremolo=f=0.7:d=0.35"
)


def duracao(tempo: str) -> float:
    """`"3–9 s"` → 6.0."""
    inicio, fim = tempo.removesuffix(" s").split("–")
    return float(fim) - float(inicio)


def clipe(cena: str, tentativa: int | None) -> Path:
    if tentativa:
        return OUT / f"{cena}-t{tentativa}.mp4"
    feitas = sorted(OUT.glob(f"{cena}-t*.mp4"), key=lambda p: int(p.stem.rsplit("t", 1)[1]))
    if not feitas:
        raise SystemExit(f"falta o clipe da cena {cena} em {OUT}")
    return feitas[-1]


def nivel(trechos: list[tuple[float, float]]) -> str:
    """Expressão de volume em degraus: (fim da cena em segundos, nível)."""
    expressao = str(trechos[-1][1])
    for fim, valor in reversed(trechos[:-1]):
        expressao = f"if(lt(t,{fim:.3f}),{valor},{expressao})"
    return f"volume='{expressao}':eval=frame"


def voz(ajuste: dict) -> str:
    """Tom e ritmo da reação e o ganho que leva o pico do arquivo a cerca de −3 dBFS."""
    tom = 2 ** (ajuste["semitons"] / 12)
    return (
        f"apad=pad_dur=0.3,rubberband=pitch={tom:.4f}:tempo={ajuste['ritmo']},"
        f"volume={ajuste['ganho_db']}dB,"
    )


def main() -> None:
    cenas = json.loads((AQUI / "cenas.json").read_text(encoding="utf-8"))["cenas"]
    montagem = json.loads((AQUI / "montagem.json").read_text(encoding="utf-8"))
    escolhas, vozes = montagem["cenas"], montagem.get("vozes", {})
    entradas: list[str] = []
    filtros: list[str] = []
    efeitos: list[tuple[Path, str, float, float]] = []  # arquivo, tratamento, quando, ganho
    chuva: list[tuple[float, float]] = []
    rio: list[tuple[float, float]] = []
    relogio = 0.0
    for i, cena in enumerate(cenas):
        escolha = escolhas.get(cena["id"], {})
        arquivo = clipe(cena["id"], escolha.get("tentativa"))
        d, s = escolha.get("duracao", duracao(cena["tempo"])), escolha.get("inicio", 0.0)
        entradas += ["-i", str(arquivo)]
        filtros += [
            f"[{i}:v]trim=start={s}:duration={d},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=1,"
            f"trim=0:{d},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=24,"
            f"format=yuv420p[v{i}]",
            f"[{i}:a]atrim=start={s}:duration={d},asetpts=PTS-STARTPTS,volume={escolha.get('clipe', 0.0)},"
            f"{ESTEREO},apad,atrim=0:{d},afade=t=in:d=0.05,afade=t=out:st={d - 0.05}:d=0.05[c{i}]",
        ]
        sons = escolha.get("sons", [])
        efeitos += [(SONS / nome, "", relogio + quando, ganho) for nome, quando, ganho in sons]
        efeitos += [
            (VOZES / vozes[nome]["arquivo"], voz(vozes[nome]), relogio + quando, ganho)
            for nome, quando, ganho in escolha.get("falas", [])
        ]
        relogio += d
        chuva.append((relogio, escolha.get("chuva", 0.3)))
        rio.append((relogio, escolha.get("rio", 0.2)))
        print(f"{cena['id']}: {arquivo.name} de {s} s por {d} s")

    n = len(cenas)
    filtros += [
        "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v]",
        "".join(f"[c{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[clipes]",
        f"{CHUVA.format(d=relogio)},{ESTEREO},{nivel(chuva)}[chuva]",
        f"{RIO.format(d=relogio)},{ESTEREO},{nivel(rio)}[rio]",
    ]
    for k, (arquivo, tratamento, quando, ganho) in enumerate(efeitos):
        entradas += ["-i", str(arquivo)]
        ms = round(quando * 1000)
        filtros.append(f"[{n + k}:a]{tratamento}{ESTEREO},volume={ganho},adelay={ms}|{ms}[e{k}]")
    # a passada única do loudnorm saiu ~1,8 dB abaixo do alvo: ganho e limitador depois dela.
    # As reações entram depois dele: o loudnorm é dinâmico e quase anulava o ganho escolhido para cada uma
    fundo = [f"[e{k}]" for k, e in enumerate(efeitos) if not e[1]]
    falas = [f"[e{k}]" for k, e in enumerate(efeitos) if e[1]]
    filtros += [
        f"[clipes][chuva][rio]{''.join(fundo)}amix=inputs={3 + len(fundo)}:normalize=0:duration=first,"
        f"afade=t=out:st={relogio - 0.6}:d=0.6,loudnorm=I=-14:TP=-1.5:LRA=11,volume=1.8dB,{ESTEREO}[fundo]",
        f"[fundo]{''.join(falas)}amix=inputs={1 + len(falas)}:normalize=0:duration=first,"
        "alimiter=limit=0.84:level=false,aresample=48000[a]",
    ]

    versao = 1
    while (OUT / f"enchente-v{versao}.mp4").exists():
        versao += 1
    saida = OUT / f"enchente-v{versao}.mp4"
    subprocess.run(
        ["nice", "ffmpeg", "-v", "error", "-n", *entradas, "-filter_complex", ";".join(filtros),
         "-map", "[v]", "-map", "[a]", "-t", str(relogio), "-c:v", "libx264", "-crf", "19", "-c:a", "aac",
         "-b:a", "192k", "-movflags", "+faststart", str(saida)],
        check=True,
    )
    print(saida)


if __name__ == "__main__":
    main()
