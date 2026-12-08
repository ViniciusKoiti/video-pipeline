"""Monta o piloto Flow (Short 9:16): 3 clipes gerados no Google Flow + voz do Caio + legenda por palavras + trilha baixa.

Uso (raiz do auto-play): .venv/bin/python data/episodes/flow-piloto-colheita/montar.py

- Cada clipe (10 s, 720x1280) cobre a fala da sua cena: desacelera até 1,25x e, se ainda faltar, segura o último quadro.
  O áudio do Flow é descartado.
- Tempos das palavras: Whisper local (openai/whisper-small no cache, sem rede), gravados em voice/palavras.json; a tela
  mostra o texto do roteiro (sem as marcas de pausa), em grupos de até 3 palavras.
- Fundo (v3, decisão do dono de 2026-11-26): o som ambiente do próprio clipe (fogo, cavalo, pássaros), na mesma
  velocidade da imagem, nivelado ~16 dB abaixo da voz; a trilha da v1 e da v2 ("Legend") não combinava. Mix em -14 LUFS.
Saída: renders/piloto-v3.mp4 e renders/legenda.ass. Escrito na sessão de 2026-11-26.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

EP = Path("data/episodes/flow-piloto-colheita")
# LUFS medido do áudio de cada clipe (earshot, 2026-11-26); o ganho leva cada um a ALVO_AMBIENTE antes do mix
LUFS_CLIPE = (-39.8, -32.9, -36.9)
ALVO_AMBIENTE = -32.0
MAX_LENTO = 1.25
POR_GRUPO = 3
W, H = 1080, 1920


def dur(p: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(out.stdout.strip())


def wavs() -> list[Path]:
    return [next((EP / "voice").glob(f"S0{n}-azure_speech-*.wav")) for n in (1, 2, 3)]


def palavras_whisper(arquivos: list[Path]) -> list[list[tuple[float, float]]]:
    cache = EP / "voice" / "palavras.json"
    if cache.exists():
        return [[tuple(x) for x in cena] for cena in json.loads(cache.read_text())]
    from transformers import pipeline  # só aqui: carregar o modelo é lento

    asr = pipeline("automatic-speech-recognition", model="openai/whisper-small", device="cpu")
    saida = []
    for wav in arquivos:
        r = asr(str(wav), return_timestamps="word", generate_kwargs={"language": "portuguese"})
        saida.append([(c["timestamp"][0], c["timestamp"][1] or c["timestamp"][0] + 0.3) for c in r["chunks"]])
    cache.write_text(json.dumps(saida))
    return saida


def texto_tela(narracao: str) -> list[str]:
    return re.sub(r"<[^>]+>", " ", narracao).split()


def tempos(
    palavras: list[str], ouvidas: list[tuple[float, float]], total: float
) -> list[tuple[float, float]]:
    if len(ouvidas) == len(palavras):
        return ouvidas
    ini, fim = (ouvidas[0][0], ouvidas[-1][1]) if ouvidas else (0.0, total)
    pesos = [len(p) + 1 for p in palavras]
    soma, t, res = sum(pesos), ini, []
    for p in pesos:
        d = (fim - ini) * p / soma
        res.append((t, t + d))
        t += d
    return res


def ass_t(s: float) -> str:
    h, r = divmod(max(s, 0), 3600)
    m, r = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{r:05.2f}"


def grupos(pal: list[str]) -> list[tuple[int, int]]:
    """Até POR_GRUPO palavras por grupo; pontuação fecha o grupo (v2: nada de "COLHEITA. MAS,")."""
    res, ini = [], 0
    for k, p in enumerate(pal):
        if k + 1 - ini == POR_GRUPO or p[-1] in ".,;:?!" or k == len(pal) - 1:
            res.append((ini, k + 1))
            ini = k + 1
    return res


def legenda(cenas: list[dict], arquivos: list[Path], duracoes: list[float]) -> Path:
    ouvidas = palavras_whisper(arquivos)
    linhas, base = [], 0.0
    for cena, ouv, d in zip(cenas, ouvidas, duracoes, strict=True):
        pal = texto_tela(cena["narration"])
        ts = tempos(pal, ouv, d)
        for i, j in grupos(pal):
            ini, fim = base + ts[i][0], base + ts[j - 1][1]
            texto = " ".join(pal[i:j]).upper()
            linhas.append(f"Dialogue: 0,{ass_t(ini)},{ass_t(fim + 0.05)},Fala,,0,0,0,,{texto}")
        base += d
    cab = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
        "MarginR, MarginV, Encoding\n"
        "Style: Fala,DejaVu Sans,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,6,2,2,80,80,560,1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    (EP / "renders").mkdir(exist_ok=True)
    out = EP / "renders" / "legenda.ass"
    out.write_text(cab + "\n".join(linhas) + "\n", encoding="utf-8")
    return out


def filtro_video(n: int, d: float) -> str:
    fator = min(d / 10.0, MAX_LENTO)
    resto = max(d - 10.0 * fator, 0.0)
    pad = f",tpad=stop_mode=clone:stop_duration={resto:.3f}" if resto > 0 else ""
    return (
        f"[{n}:v]setpts={fator:.4f}*PTS,fps=30,scale={W}:{H}:flags=lanczos,setsar=1{pad},"
        f"trim=duration={d:.3f},setpts=PTS-STARTPTS[v{n}]"
    )


def filtro_ambiente(n: int, d: float) -> str:
    fator = min(d / 10.0, MAX_LENTO)
    ganho = ALVO_AMBIENTE - LUFS_CLIPE[n]
    return (
        f";[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atempo={1 / fator:.4f},volume={ganho:.1f}dB,"
        f"afade=t=in:d=0.3,afade=t=out:st={min(d, 10.0 * fator) - 1.2:.3f}:d=1.2,apad,atrim=0:{d:.3f},"
        f"asetpts=PTS-STARTPTS[a{n}]"
    )


def main() -> None:
    cenas = json.loads((EP / "scenes.json").read_text(encoding="utf-8"))["scenes"]
    arquivos = wavs()
    duracoes = [dur(w) for w in arquivos]
    total = sum(duracoes)
    ass = legenda(cenas, arquivos, duracoes)
    clipes = [EP / "assets" / f"flow-clipe-{n}.mp4" for n in (1, 2, 3)]
    entradas = [x for c in clipes for x in ("-i", str(c))]
    entradas += [x for w in arquivos for x in ("-i", str(w))]
    fc = ";".join(filtro_video(n, d) for n, d in enumerate(duracoes))
    fc += ";[v0][v1][v2]concat=n=3:v=1:a=0,subtitles=" + str(ass) + "[v]"
    fc += ";[3:a][4:a][5:a]concat=n=3:v=0:a=1,aresample=48000,pan=stereo|c0=c0|c1=c0[voz]"
    fc += "".join(filtro_ambiente(n, d) for n, d in enumerate(duracoes))
    fc += ";[a0][a1][a2]concat=n=3:v=0:a=1[mus]"
    fc += ";[voz][mus]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    saida = EP / "renders" / "piloto-v3.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            *entradas,
            "-filter_complex",
            fc,
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "19",
            "-pix_fmt",
            "yuv420p",
            "-r",
            "30",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            "-t",
            f"{total:.3f}",
            str(saida),
        ],
        check=True,
    )
    print(f"{saida} ({total:.1f} s)")


if __name__ == "__main__":
    main()
