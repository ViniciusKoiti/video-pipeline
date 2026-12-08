"""Monta os Shorts do vazio-de-ter-tudo (pauta-shorts.md, aprovada pelo dono em 2026-11-15).

Uso: python3 -I montar_shorts.py 1 [2 3 4]

Cada Short: abertura (personagem do kit perguntando) + trecho do longo + fecho (personagem chamando para o canal).
O trecho usa a voz na velocidade normal (cópias niveladas sem o fator de `voice/ritmo.json`) e a imagem do `final.mp4`
do longo acelerada cena a cena na razão exata entre a fala normal e a fala a 0,75. A trilha é a do trecho no longo
(`episode.json`, `music`), com o mesmo ganho. Nos Shorts com tela dividida, o vídeo satisfatório mudo ocupa a metade de
baixo do começo ao fim. Entradas só leitura: o longo e o render do personagem (`cast-voz.mp4`, de `vp short juntar`).
Saída na pasta de cada Short: `short-<n>-pt.mp4` e `legenda.ass`.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

LONGO = Path(__file__).resolve().parent
EPISODIOS = LONGO.parent
GAP_S = 0.3   # pausa entre cenas, como no longo
CAUDA_S = 0.25
FONTES = "/usr/share/fonts/opentype/inter"
AMARELO, BRANCO = r"{\c&H41A4D9&}", r"{\c&HFFFFFF&}"

CFG = {
    1: dict(pasta="vazio-short-1-tudo-pago", cenas=(1, 4), split=True, sat="assets/pexels-video-37314721.mp4",
            pergunta=f"Tudo pago, tudo no lugar.\\NEntão o que {AMARELO}falta{BRANCO}?"),
    2: dict(pasta="vazio-short-2-cachorro", cenas=(9, 11), split=False, sat=None,
            pergunta=f"Por que um {AMARELO}cachorro{BRANCO}\\Ndorme em paz e a gente\\Nfica olhando o teto?"),
    3: dict(pasta="vazio-short-3-duna", cenas=(15, 18), split=True, sat="assets/pexels-video-8347918.mp4",
            pergunta=f"Já foi dormir achando\\Nque o dia passou\\Ne você {AMARELO}nem viu{BRANCO}?"),
    4: dict(pasta="vazio-short-4-namoro", cenas=(25, 28), split=False, sat=None,
            pergunta=f"Já mandou mensagem só\\Npra noite ficar\\N{AMARELO}menos quieta{BRANCO}?"),
}


def run(cmd: list[str], **kw) -> None:
    subprocess.run(cmd, check=True, **kw)


def dur(p: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


def ass_t(s: float) -> str:
    h, r = divmod(max(s, 0), 3600)
    m, r = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{r:05.2f}"


def srt_s(marca: str) -> float:
    h, m, s = marca.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def voz_normal(cena: str, audio_lento: str) -> Path:
    """A cópia nivelada sem o fator de velocidade da mesma síntese bruta da cena."""
    prefixo = Path(audio_lento).name.rsplit("-", 1)[0]
    for j in (LONGO / "voice" / "leveled").glob(f"{prefixo}-*.json"):
        if "tempo" not in json.loads(j.read_text())["policy"]:
            return j.with_suffix(".wav")
    raise SystemExit(f"{cena}: sem cópia nivelada na velocidade normal")


def plano(n: int) -> dict:
    cfg = CFG[n]
    ep = json.loads((LONGO / "episode.json").read_text())
    ids = [f"S{i:02d}" for i in range(cfg["cenas"][0], cfg["cenas"][1] + 1)]
    cenas = [s for s in ep["scenes"] if s["id"] in ids]
    seq, t = [], 0.0
    for k, s in enumerate(cenas):
        ini = s["start_ms"] / 1000
        fim = ini + s["duration_ms"] / 1000
        wav = voz_normal(s["id"], s["audio"])
        alvo = dur(wav) + (GAP_S if k < len(cenas) - 1 else CAUDA_S)
        seq.append(dict(id=s["id"], ini=ini, fim=fim, wav=wav, alvo=alvo, fator=alvo / (fim - ini), t=t))
        t += alvo
    musica = next(m for m in ep["music"] if m["start_ms"] / 1000 <= seq[0]["ini"] < m["end_ms"] / 1000)
    return dict(cfg=cfg, seq=seq, corpo_s=t, musica=musica)


def corpo_video(p: dict, tmp: Path) -> Path:
    partes = []
    for k, s in enumerate(p["seq"]):
        out = tmp / f"seg{k}.mp4"
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['ini']:.3f}", "-to", f"{s['fim']:.3f}",
             "-i", str(LONGO / "renders" / "final.mp4"), "-an", "-vf", f"setpts=PTS*{s['fator']:.6f},fps=30",
             "-t", f"{s['alvo']:.3f}", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p",
             str(out)])
        partes.append(out)
    lista = tmp / "corpo.txt"
    lista.write_text("".join(f"file '{x}'\n" for x in partes))
    out = tmp / "corpo16x9.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(out)])
    return out


def corpo_audio(p: dict, tmp: Path) -> Path:
    entradas, filtros = [], []
    for k, s in enumerate(p["seq"]):
        entradas += ["-i", str(s["wav"])]
        filtros.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={s['alvo']:.3f}[v{k}]")
    n = len(p["seq"])
    filtros.append("".join(f"[v{k}]" for k in range(n)) + f"concat=n={n}:v=0:a=1[voz]")
    m = p["musica"]
    offset = m["track_offset_ms"] / 1000 + (p["seq"][0]["ini"] - m["start_ms"] / 1000)
    entradas += ["-ss", f"{offset:.3f}", "-i", str(LONGO / m["media"])]
    filtros.append(f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={m['gain_db']}dB,"
                   f"atrim=0:{p['corpo_s']:.3f},afade=t=in:d=0.4[mus]")
    filtros.append("[voz][mus]amix=inputs=2:duration=first:normalize=0[a]")
    out = tmp / "corpo.wav"
    run(["ffmpeg", "-v", "error", "-y", *entradas, "-filter_complex", ";".join(filtros), "-map", "[a]", str(out)])
    return out


def legenda(p: dict, a_s: float, f_s: float, fecho: str, destino: Path) -> None:
    split = p["cfg"]["split"]
    fala_y = 900 if split else 1240
    perg_y = 120 if split else 300
    cab = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\n"
           "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,"
           "Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,"
           "MarginV,Encoding\n"
           f"Style: Fala,Inter SemiBold,60,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,5,1,8,"
           f"80,80,{fala_y},1\n"
           f"Style: Pergunta,Inter ExtraBold,84,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,6,1,8,"
           f"60,60,{perg_y},1\n"
           f"Style: Fecho,Inter ExtraBold,70,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,0,0,1,6,1,8,"
           f"70,70,{perg_y},1\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n")
    linhas = [f"Dialogue: 0,{ass_t(0)},{ass_t(a_s - 0.05)},Pergunta,,0,0,0,,{p['cfg']['pergunta']}"]
    blocos = (LONGO / "captions.srt").read_text().strip().split("\n\n")
    for b in blocos:
        ls = b.split("\n")
        ini, fim = (srt_s(x) for x in ls[1].split(" --> "))
        for s in p["seq"]:
            if s["ini"] - 0.05 <= ini < s["fim"] - 0.05:
                t0 = a_s + s["t"] + (ini - s["ini"]) * s["fator"]
                t1 = a_s + s["t"] + (min(fim, s["fim"]) - s["ini"]) * s["fator"]
                linhas.append(f"Dialogue: 0,{ass_t(t0)},{ass_t(t1)},Fala,,0,0,0,,{' '.join(ls[2:]).strip()}")
                break
    t_f = a_s + p["corpo_s"]
    linhas.append(f"Dialogue: 0,{ass_t(t_f + 0.1)},{ass_t(t_f + f_s - 0.1)},Fecho,,0,0,0,,{fecho}")
    destino.write_text(cab + "\n".join(linhas) + "\n")


def montar(n: int) -> Path:
    p = plano(n)
    pasta = EPISODIOS / p["cfg"]["pasta"]
    cont = json.loads((pasta / "content.pt.voz.json").read_text())
    a_s, f_s = (s["durationSec"] for s in cont["scenes"])
    fecho = json.loads((pasta / "narracao.pt.json").read_text())["lines"][1]["text"]
    cast = pasta / "cast-voz.mp4"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        corpo_v, corpo_a = corpo_video(p, tmp), corpo_audio(p, tmp)
        ass = pasta / "legenda.ass"
        legenda(p, a_s, f_s, fecho, ass)
        total = a_s + p["corpo_s"] + f_s
        split = p["cfg"]["split"]
        alto = 960 if split else 1920
        cast_f = ("crop=1080:960:0:700" if split else "scale=1080:1920") + ",setsar=1,fps=30,format=yuv420p"
        grafo = [
            f"[0:v]trim=0:{a_s:.3f},setpts=PTS-STARTPTS,{cast_f}[ab]",
            f"[0:v]trim={a_s:.3f}:{a_s + f_s:.3f},setpts=PTS-STARTPTS,{cast_f}[fe]",
            f"[1:v]split[c1][c2];[c1]scale=1080:{alto}:force_original_aspect_ratio=increase,crop=1080:{alto},"
            f"boxblur=40:5,eq=brightness=-0.35:saturation=0.8[bg];[c2]scale=1080:608[faixa];"
            f"[bg][faixa]overlay=0:{176 if split else 560},setsar=1,fps=30,format=yuv420p[co]",
            "[ab][co][fe]concat=n=3:v=1:a=0[topo]",
            f"[0:a]atrim=0:{a_s:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo[aa]",
            f"[0:a]atrim={a_s:.3f}:{a_s + f_s:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo[af]",
            "[aa][2:a][af]concat=n=3:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
        ]
        entradas = ["-i", str(cast), "-i", str(corpo_v), "-i", str(corpo_a)]
        if split:
            entradas += ["-stream_loop", "-1", "-i", str(pasta / p["cfg"]["sat"])]
            grafo.append(f"[3:v]crop=1080:960:0:480,trim=0:{total:.3f},setpts=PTS-STARTPTS,setsar=1,fps=30,"
                         "format=yuv420p[baixo];[topo][baixo]vstack[tela]")
        else:
            grafo.append("[topo]null[tela]")
        grafo.append(f"[tela]subtitles={ass.name}:fontsdir={FONTES}[v]")
        saida = pasta / f"short-{n}-pt.mp4"
        run(["ffmpeg", "-v", "error", "-y", *entradas, "-filter_complex", ";".join(grafo), "-map", "[v]", "-map", "[a]",
             "-t", f"{total:.3f}", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(saida)], cwd=pasta)
    print(re.sub(r"\s+", " ", f"Short {n}: {saida} ({total:.1f} s; corpo {p['corpo_s']:.1f} s)"))
    return saida


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        montar(int(arg))
