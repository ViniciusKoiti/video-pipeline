"""Montagem do vídeo UGC do Muse (lava-rápido), passo 5 do kit + docs/forma-do-short.md. Na raiz do auto-play:

  .venv/bin/python data/episodes/3d/lava-rapido-short-pt/ugc-muse/montar.py tempos   # Whisper: tempos
  .venv/bin/python data/episodes/3d/lava-rapido-short-pt/ugc-muse/montar.py ass      # legenda + rodapé
  .venv/bin/python data/episodes/3d/lava-rapido-short-pt/ugc-muse/montar.py render   # vídeo, −14 LUFS

Só ferramenta deste vídeo (não é código do app). Saídas em saida/ (fora do Git).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[4]
SAIDA = AQUI / "saida"
VIDEO = AQUI / "muse-v2.mp4"
AUDIO = SAIDA / "audio16k.wav"
# a fala exatamente como no roteiro (roteiro-ugc.md); a legenda usa este texto, nunca o do reconhecedor
FALA = (
    "Sabe por que tem lava-rápido que cobra tão pouco na ducha? Imagina vender só ela: o pátio lota, e "
    "não sobra nada. Isso tem nome: chamariz. A ducha traz o carro pra dentro, e lá a cera, o polimento e"
    " a higienização sobem o ticket médio. A ducha enche o pátio. O extra enche o caixa. E aí, você fica "
    "só na ducha ou sai com uma cera? Comenta aí."
)
# sem rodapé desde a v2: o dono decidiu (07/12) que o rótulo de IA do YouTube cobre o aviso; a ressalva
# "exemplo ilustrativo" fica na descrição do post
RODAPE: tuple[str, ...] = ()
AMARELO, BRANCO, BORDA = "&H0000E6FF&", "&H00FFFFFF&", "&H00101010&"
Y_LEGENDA, Y_RODAPE = 1200, 1352  # a legenda inteira e o rodapé terminam acima de y=1420 (forma, item 6)
# trecho tirado na v3 (dono, 07/12: o "extra" soa "istra"): "A ducha enche o pátio. O extra enche o caixa.";
# começa na troca do take 2 para o 3 (20,04 s, detecção de cena) e acaba na música antes do "E aí" (fala volta
# em ~24,6 s)
CORTE: tuple[float, float] | None = (20.04, 24.50)
FIM_ORIGINAL = 30.04


def no_corte(t: float) -> float | None:
    """Tempo do vídeo original no vídeo cortado; None se cai dentro do trecho tirado."""
    if CORTE is None or t <= CORTE[0]:
        return t
    return None if t < CORTE[1] else t - (CORTE[1] - CORTE[0])


def palavras_cortadas() -> list[dict]:
    """As palavras que sobram depois do corte, com os tempos já deslocados."""
    saida = []
    for p in json.loads((SAIDA / "tempos.json").read_text())["palavras"]:
        ini = p["start_ms"] / 1000
        fim = p["end_ms"] / 1000
        if (
            CORTE and ini < CORTE[0] < fim
        ):  # começa antes do corte e termina nele: termina onde o corte começa
            fim = CORTE[0]
        if CORTE and ini < CORTE[1] <= fim:  # começa no corte e termina depois: começa onde o corte acaba
            ini = CORTE[1]
        a, b = no_corte(ini), no_corte(fim)
        if a is None or b is None:
            continue
        saida.append({**p, "start_ms": round(a * 1000), "end_ms": round(b * 1000)})
    return saida


def tempos() -> None:
    from app.bootstrap import build_context
    from app.media.word_captions import match_words, script_words
    from app.pipeline.bench.runner import cpu_probe

    sonda = cpu_probe()
    print("sonda de CPU:", sonda, "s", flush=True)
    if sonda > 0.3:
        sys.exit("CPU limitada: não rodei o Whisper")
    SAIDA.mkdir(exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-y", "-i", str(VIDEO), "-ac", "1", "-ar", "16000", str(AUDIO)],
        check=True,
    )
    ouvidas = build_context(RAIZ).speech_checker.recognize_words(AUDIO, "pt-BR")
    palavras = match_words(script_words(FALA), ouvidas, max(p.end_ms for p in ouvidas))
    dados = {
        "ouvidas": " ".join(p.text for p in ouvidas),
        "palavras": [
            {"text": p.text, "start_ms": p.start_ms, "end_ms": p.end_ms, "casou": p.matched} for p in palavras
        ],
    }
    (SAIDA / "tempos.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n")
    print("ouvido:", dados["ouvidas"])
    print("sem casar:", [p["text"] for p in dados["palavras"] if not p["casou"]])


def seg(t: float) -> str:
    h, resto = divmod(max(t, 0), 3600)
    m, s = divmod(resto, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def blocos(palavras: list[dict]) -> list[list[int]]:
    """Blocos de até 3 palavras; pontuação fecha o bloco (forma, item 5)."""
    saida, atual = [], []
    for i, p in enumerate(palavras):
        atual.append(i)
        if len(atual) == 3 or re.search(r"[.,:;?!]$", p["text"]):
            saida.append(atual)
            atual = []
    return saida + ([atual] if atual else [])


def limpa(texto: str) -> str:
    return re.sub(r"[.,:;!]$", "", texto).upper()


def ass() -> None:
    pal = palavras_cortadas()
    ev = []
    for bloco in blocos(pal):
        for k, i in enumerate(bloco):
            ini = pal[i]["start_ms"] / 1000
            fim_fala = pal[i]["end_ms"] / 1000 + 0.15
            prox = pal[i + 1]["start_ms"] / 1000 if i + 1 < len(pal) else fim_fala
            fim = prox if k + 1 < len(bloco) else min(prox, max(fim_fala, ini + 0.25))
            texto = " ".join(
                (
                    f"{{\\c{AMARELO}}}{limpa(pal[j]['text'])}{{\\c{BRANCO}}}"
                    if j == i
                    else limpa(pal[j]["text"])
                )
                for j in bloco
            )
            ev.append(f"Dialogue: 0,{seg(ini)},{seg(fim)},L,,0,0,0,,{{\\an5\\pos(540,{Y_LEGENDA})}}{texto}")
    duracao = pal[-1]["end_ms"] / 1000 + 0.4
    if RODAPE:
        texto_rodape = "\\N".join(RODAPE)
        ev.append(
            f"Dialogue: 0,{seg(0)},{seg(duracao)},F,,0,0,0,,{{\\an2\\pos(540,{Y_RODAPE})}}{texto_rodape}"
        )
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
Style: L,Inter Black,92,{BRANCO},&H000000FF&,{BORDA},&H00000000&,0,0,0,0,100,100,0,0,1,10,0,5,60,140,10,1
Style: F,Inter ExtraBold,30,{BRANCO},&H000000FF&,{BORDA},&H00000000&,0,0,0,0,100,100,1,0,1,4,0,2,60,140,10,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    (SAIDA / "legenda.ass").write_text(cab + "\n".join(ev) + "\n", encoding="utf-8")
    print(len(ev), "eventos; fala termina em", round(pal[-1]["end_ms"] / 1000, 2), "s")


def render() -> None:
    pal = palavras_cortadas()
    fim_orig = min(
        json.loads((SAIDA / "tempos.json").read_text())["palavras"][-1]["end_ms"] / 1000 + 0.4, FIM_ORIGINAL
    )  # termina no máximo 0,5 s depois da última palavra (item 9)
    saida = SAIDA / (sys.argv[2] if len(sys.argv) > 2 else "v1.mp4")
    if CORTE:
        a, b = CORTE
        video = (
            f"[0:v]trim=0:{a},setpts=PTS-STARTPTS[v0];[0:v]trim={b}:{fim_orig},setpts=PTS-STARTPTS[v1];"
            "[v0][v1]concat=n=2:v=1:a=0"
        )
        audio = (
            f"[0:a]atrim=0:{a},asetpts=PTS-STARTPTS,afade=t=out:st={a - 0.03:.2f}:d=0.03[a0];"
            f"[0:a]atrim={b}:{fim_orig},asetpts=PTS-STARTPTS,afade=t=in:d=0.03[a1];[a0][a1]concat=n=2:v=0:a=1"
        )
    else:
        video, audio = (
            f"[0:v]trim=0:{fim_orig},setpts=PTS-STARTPTS",
            f"[0:a]atrim=0:{fim_orig},asetpts=PTS-STARTPTS",
        )
    medida = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(VIDEO),
            "-filter_complex",
            f"{audio},loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[a]",
            "-map",
            "[a]",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stderr
    m = json.loads(medida[medida.rindex("{") : medida.rindex("}") + 1])
    norm = (
        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:"
        "linear=true,aresample=48000"
    )
    grafo = f"{video},scale=1080:1920:flags=lanczos,setsar=1,ass={SAIDA / 'legenda.ass'}[v];{audio},{norm}[a]"
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(VIDEO),
            "-filter_complex",
            grafo,
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-c:v",
            "libx264",
            "-preset",
            "slow",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-r",
            "30",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(saida),
        ],
        check=True,
    )
    print(saida, "| fala termina em", pal[-1]["end_ms"] / 1000, "s")


if __name__ == "__main__":
    {"tempos": tempos, "ass": ass, "render": render}[sys.argv[1]]()
