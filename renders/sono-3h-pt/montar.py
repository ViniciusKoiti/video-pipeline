# ruff: noqa: E501  (falas, legendas e trechos de JavaScript em strings)
"""Montagem do Reel sono-3h-pt (clipes do Muse + voz do Caio + balões, legenda em blocos, rodapé e cartão).

Subcomandos (rodar com .venv/bin/python -I da raiz do projeto):
  voz      encurta as pausas longas de cada cena e mede a fala (work/Sxx.wav, work/voz.json)
  tempos   tempo de cada palavra pelo Whisper local (work/tempos.json)
  quadros  balões, rodapés e cartão em PNG transparente (work/png/)
  ass      legenda em blocos (work/legenda.ass) e captions.srt do episódio
  render   prévia em data/episodes/sono-3h-pt/renders/preview.mp4
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
EP = RAIZ / "data/episodes/sono-3h-pt"
AQUI = Path(__file__).resolve().parent
WORK = AQUI / "work"
CENAS = ["S01", "S02", "S03", "S04", "S05"]
PAUSA_MAX = 0.20  # silêncio acima disto vira PAUSA_NOVA
PAUSA_NOVA = 0.16
ATEMPO = 1.15  # o Caio fala a ~2,2 palavras/s; a forma do Short pede 2,6–3,3
ENTRE_CENAS = 0.10


def sh(cmd: list[str]) -> str:
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"falhou: {' '.join(cmd[:6])}...\n{r.stderr[-1500:]}")
    return r.stderr + r.stdout


def duracao(f: Path) -> float:
    return float(
        subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
            capture_output=True,
            text=True,
        ).stdout
    )


def cenas_json() -> dict:
    return {s["id"]: s for s in json.loads((EP / "scenes.json").read_text())["scenes"]}


def wav_da_cena(cid: str) -> Path:
    return sorted((EP / "voice/paced").glob(f"{cid}-*.wav"))[-1]


def silencios(f: Path, minimo: float) -> list[tuple[float, float]]:
    out = sh(
        [
            "ffmpeg",
            "-v",
            "info",
            "-i",
            str(f),
            "-af",
            f"silencedetect=noise=-40dB:d={minimo}",
            "-f",
            "null",
            "-",
        ]
    )
    ini = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", out)]
    fim = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", out)]
    return list(zip(ini, fim, strict=False))


def voz() -> None:
    WORK.mkdir(exist_ok=True)
    info = {}
    for cid in CENAS:
        src = wav_da_cena(cid)
        total = duracao(src)
        sil = [(a, b) for a, b in silencios(src, PAUSA_MAX) if a > 0.02 and b < total - 0.02]
        # trechos de fala, cada silêncio longo reduzido a PAUSA_NOVA (metade de cada lado)
        cortes, t = [], 0.0
        for a, b in sil:
            cortes.append((t, a + PAUSA_NOVA / 2))
            t = b - PAUSA_NOVA / 2
        cortes.append((t, total))
        filt = "".join(
            f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[p{i}];" for i, (a, b) in enumerate(cortes)
        )
        filt += (
            "".join(f"[p{i}]" for i in range(len(cortes)))
            + f"concat=n={len(cortes)}:v=0:a=1,atempo={ATEMPO}[o]"
        )
        dst = WORK / f"{cid}.wav"
        sh(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-i",
                str(src),
                "-filter_complex",
                filt,
                "-map",
                "[o]",
                "-ar",
                "48000",
                "-ac",
                "1",
                str(dst),
            ]
        )
        info[cid] = {
            "origem": src.name,
            "antes_s": round(total, 2),
            "depois_s": round(duracao(dst), 2),
            "pausas_cortadas": len(sil),
        }
        print(cid, info[cid])
    (WORK / "voz.json").write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n")
    print("total:", round(sum(v["depois_s"] for v in info.values()) + ENTRE_CENAS * (len(CENAS) - 1), 1), "s")


def fala_limpa(texto: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", texto)).strip()


def tempos() -> None:
    from app.bootstrap import build_context
    from app.media.word_captions import match_words, script_words
    from app.pipeline.bench.runner import cpu_probe

    sonda = cpu_probe()
    print("sonda de CPU:", sonda, "s", flush=True)
    if sonda > 0.3:
        sys.exit("CPU limitada: não rodei o Whisper")
    ouvinte = build_context(RAIZ).speech_checker
    cenas = cenas_json()
    saida = {}
    for cid in CENAS:
        audio = WORK / f"{cid}.wav"
        ouvidas = ouvinte.recognize_words(audio, "pt-BR")
        palavras = match_words(
            script_words(fala_limpa(cenas[cid]["narration"])), ouvidas, max(p.end_ms for p in ouvidas)
        )
        saida[cid] = [
            {"text": p.text, "start_ms": p.start_ms, "end_ms": p.end_ms, "casou": p.matched} for p in palavras
        ]
        faltou = [p.text for p in palavras if not p.matched]
        print(cid, len(palavras), "palavras; sem casar:", faltou, flush=True)
    (WORK / "tempos.json").write_text(json.dumps(saida, ensure_ascii=False, indent=1) + "\n")


FONTES = {
    "source-01": "Tang, Schmidt e Harvey (2007)",
    "source-02": "NHS (Reino Unido)",
    "source-03": "AASM (2021)",
    "source-04": "Assoc. Brasileira do Sono (2023)",
    "source-05": "Chang et al. (2015)",
    "source-06": "Diretriz europeia (2023)",
    "source-07": "Buysse, JAMA (2013)",
    "source-08": "Bootzin e Perlis (2011)",
    "source-09": "USUHS (EUA)",
}
BALOES = {"S01": "De novo?", "S02": "Cama, a gente precisa conversar.", "S03": "Ainda sem sono…"}
CSS = """
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; background: transparent; font-family: 'Inter', sans-serif; }
.bal { position: absolute; left: 540px; top: 330px; width: 470px; padding: 38px 40px; background: #fff;
       border: 6px solid #2b2118; border-radius: 120px; color: #2b2118; font-weight: 800; font-size: 50px;
       line-height: 1.15; text-align: center; box-shadow: 0 8px 0 rgba(0,0,0,.18); }
.b1, .b2 { position: absolute; background: #fff; border: 6px solid #2b2118; border-radius: 50%; }
.b1 { left: 560px; top: 0; width: 52px; height: 52px; }
.b2 { left: 515px; top: 0; width: 30px; height: 30px; }
.rod { position: absolute; left: 60px; bottom: 512px; max-width: 880px; padding: 10px 18px; border-radius: 14px;
       background: rgba(20,16,12,.72); color: #fff; font-weight: 600; font-size: 29px; line-height: 1.25; }
.card { position: absolute; left: 90px; top: 360px; width: 900px; padding: 56px 56px 48px; border-radius: 48px;
        background: rgba(255,250,240,.96); border: 6px solid #2b2118; color: #2b2118; text-align: center; }
.card .ico { font-size: 120px; line-height: 1; }
.card h1 { font-size: 72px; font-weight: 900; margin: 18px 0 26px; letter-spacing: -1px; }
.card p { font-size: 36px; font-weight: 600; line-height: 1.3; }
.card small { display: block; margin-top: 22px; font-size: 28px; font-weight: 600; opacity: .75; }
"""


def _png(html: str, dest: Path, pg) -> None:
    arq = dest.with_suffix(".html")
    arq.write_text(
        f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{html}</body></html>"
    )
    pg.goto(arq.as_uri())
    pg.wait_for_timeout(300)
    pg.screenshot(path=str(dest), omit_background=True)
    arq.unlink()


def fontes_da_cena(cena: dict) -> list[str]:
    ids: set[str] = set()
    for c in cena.get("claims", []) or []:
        ids |= set(c.get("source_ids", []))
    for sh in cena["shots"]:
        if sh.get("kind") == "end_card":
            continue
        for c in sh.get("claims", []) or []:
            ids |= set(c.get("source_ids", []))
    return [FONTES[i] for i in sorted(ids)]


def quadros() -> None:
    from playwright.sync_api import sync_playwright

    chrome = Path.home() / ".cache/ms-playwright/chromium-1243/chrome-linux64/chrome"
    pasta = WORK / "png"
    pasta.mkdir(parents=True, exist_ok=True)
    cenas = cenas_json()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=str(chrome), headless=True)
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        for cid, texto in BALOES.items():
            alto = 330 + 38 * 2 + 6 * 2 + 58 * (2 if len(texto) > 14 else 1)
            html = (
                f"<div class='bal'>{texto}</div><div class='b1' style='top:{alto + 14}px'></div>"
                f"<div class='b2' style='top:{alto + 74}px'></div>"
            )
            _png(html, pasta / f"bal-{cid}.png", pg)
        for cid in CENAS:
            nomes = fontes_da_cena(cenas[cid])
            _png(f"<div class='rod'>Fonte: {'; '.join(nomes)}</div>", pasta / f"rod-{cid}.png", pg)
        card = cenas["S05"]["shots"][-1]
        _png(
            f"<div class='card'><div class='ico'>🔖</div><h1>SALVE PARA<br>TER À MÃO</h1><p>{card['sub']}</p>"
            f"<small>Fonte: NHS (Reino Unido)</small></div>",
            pasta / "cartao.png",
            pg,
        )
        b.close()
    print("png:", sorted(x.name for x in pasta.glob("*.png")))


BALAO_JANELA = {
    "S01": (1.0, 4.0),
    "S02": (0.8, 4.2),
}  # S03 sem balão: olhos fechados na poltrona; S04 tem nuvem própria  # segundos dentro da cena
LENTO_MAX = 1.15  # clipe de 10 s pode ficar até 15% mais lento; o resto segura o último quadro
CAUDA = 0.30  # imagem depois da última palavra (item 9: no máximo 0,5 s)


def linha_do_tempo() -> list[dict]:
    voz = json.loads((WORK / "voz.json").read_text())
    t, out = 0.0, []
    for i, cid in enumerate(CENAS):
        fala = voz[cid]["depois_s"]
        dur = fala + (ENTRE_CENAS if i < len(CENAS) - 1 else 0.0)
        out.append({"cena": cid, "ini": t, "fala": fala, "dur": dur})
        t += dur
    return out


def blocos(palavras: list[dict]) -> list[list[dict]]:
    """Blocos de até 3 palavras, sem atravessar fim de frase nem vírgula."""
    out, cur = [], []
    for p in palavras:
        cur.append(p)
        if len(cur) == 3 or re.search(r"[.,?!…:]$", p["text"]):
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
    tempos = json.loads((WORK / "tempos.json").read_text())
    tl = {x["cena"]: x for x in linha_do_tempo()}
    cab = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,Inter ExtraBold,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,9,2,5,60,140,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev, srt, n = [], [], 0
    for cid in CENAS:
        base = tl[cid]["ini"]
        for bl in blocos(tempos[cid]):
            ini_b = base + bl[0]["start_ms"] / 1000
            fim_b = base + bl[-1]["end_ms"] / 1000
            n += 1
            srt.append(f"{n}\n{ts_srt(ini_b)} --> {ts_srt(fim_b)}\n{' '.join(p['text'] for p in bl)}\n")
            for k, p in enumerate(bl):
                a = base + p["start_ms"] / 1000
                b = base + (bl[k + 1]["start_ms"] / 1000 if k + 1 < len(bl) else p["end_ms"] / 1000 + 0.12)
                txt = " ".join(
                    (r"{\c&H00D4FF&}" + tela(q["text"]) + r"{\c&HFFFFFF&}") if j == k else tela(q["text"])
                    for j, q in enumerate(bl)
                )
                ev.append(f"Dialogue: 0,{ts_ass(a)},{ts_ass(b)},L,,0,0,0,,{{\\an5\\pos(500,1250)}}{txt}")
    (WORK / "legenda.ass").write_text(cab + "\n".join(ev) + "\n")
    (EP / "captions.srt").write_text("\n".join(srt))
    print("blocos:", n, "eventos:", len(ev))


def render(amostra: float | None = None) -> None:
    from app.pipeline.bench.runner import cpu_probe

    sonda = cpu_probe()
    print("sonda de CPU:", sonda, "s", flush=True)
    if sonda > 0.3:
        sys.exit("CPU limitada: não renderizei")
    tl = linha_do_tempo()
    tempos = json.loads((WORK / "tempos.json").read_text())
    ult = tempos["S05"][-1]["end_ms"] / 1000
    total = tl[-1]["ini"] + ult + CAUDA
    # a chamada de salvar: o cartão entra junto com "Salva"
    i_salva = next(i for i, p in enumerate(tempos["S05"]) if p["text"].lower().startswith("salva"))
    t_cartao = tl[-1]["ini"] + tempos["S05"][i_salva]["start_ms"] / 1000
    png = WORK / "png"
    ins, filt = [], []
    for i, x in enumerate(tl):
        clip = EP / f"assets/muse-clipe-{i + 1}.mp4"
        ins += ["-i", str(clip)]
        dur = x["dur"] if i < len(tl) - 1 else total - x["ini"]
        k = min(max(dur / 10.0, 1.0), LENTO_MAX)
        resto = max(dur - 10.0 * k, 0.0)
        filt.append(
            f"[{i}:v]fps=24,scale=1080:1920:flags=lanczos,setsar=1,setpts={k:.4f}*(PTS-STARTPTS),"
            f"tpad=stop_mode=clone:stop_duration={resto + 0.2:.3f},trim=duration={dur:.3f},setpts=PTS-STARTPTS[c{i}]"
        )
    filt.append("".join(f"[c{i}]" for i in range(len(tl))) + f"concat=n={len(tl)}:v=1:a=0[base]")
    n_in = len(tl)
    cur = "base"
    extras = []
    for cid, (a, b) in BALAO_JANELA.items():
        x = next(y for y in tl if y["cena"] == cid)
        extras.append((png / f"bal-{cid}.png", x["ini"] + a, x["ini"] + b))
    for x in tl:
        extras.append((png / f"rod-{x['cena']}.png", x["ini"], x["ini"] + x["dur"]))
    extras.append((png / "cartao.png", t_cartao, total + 1))
    for j, (f, a, b) in enumerate(extras):
        ins += ["-loop", "1", "-t", f"{total:.3f}", "-i", str(f)]
        filt.append(f"[{cur}][{n_in + j}:v]overlay=enable='between(t,{a:.3f},{b:.3f})'[o{j}]")
        cur = f"o{j}"
    ass_path = str(WORK / "legenda.ass").replace(":", r"\:")
    filt.append(f"[{cur}]ass='{ass_path}',format=yuv420p[vout]")
    # áudio: as cenas em sequência, com o intervalo entre elas
    n_aud = n_in + len(extras)
    partes = []
    for i, x in enumerate(tl):
        ins += ["-i", str(WORK / f"{x['cena']}.wav")]
        pad = x["dur"] - x["fala"]
        partes.append(f"[{n_aud + i}:a]aresample=48000,apad=pad_dur={pad:.3f}[a{i}]")
    filt += partes
    filt.append(
        "".join(f"[a{i}]" for i in range(len(tl))) + f"concat=n={len(tl)}:v=0:a=1,"
        f"loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,volume=2.5dB,alimiter=limit=0.84:level=0,afade=t=in:d=0.03,"
        f"atrim=duration={total:.3f},afade=t=out:st={total - 0.05:.3f}:d=0.05[aout]"
    )
    destino = EP / "renders" / ("amostra.mp4" if amostra else "preview.mp4")
    destino.parent.mkdir(exist_ok=True)
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        *ins,
        "-filter_complex",
        ";".join(filt),
        "-map",
        "[vout]",
        "-map",
        "[aout]",
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-r",
        "30",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-ac",
        "2",
        "-movflags",
        "+faststart",
    ]
    if amostra:
        cmd += ["-ss", f"{amostra:.2f}", "-t", "4"]
    cmd += [str(destino)]
    sh(cmd)
    print("render:", destino, round(duracao(destino), 2), "s; total previsto", round(total, 2))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "render":
        render(float(sys.argv[2]) if len(sys.argv) > 2 else None)
    else:
        {"voz": voz, "tempos": tempos, "quadros": quadros, "ass": ass}[cmd]()
