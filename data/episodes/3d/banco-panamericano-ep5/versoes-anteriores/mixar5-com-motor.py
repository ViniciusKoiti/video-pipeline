"""Mistura do Ep. 5: narração (Azure, voz/montada.wav) + efeitos do SFX Kit (CC0) + motor e base gerados em código.

Sem trilha da Biblioteca de Áudio do YouTube (vale só no YouTube); o Reel leva só efeitos e a base gerada.
Saída: audio/mix.wav com −14 LUFS e pico até −1,5 dBTP. Uso: python3 mixar5.py
"""  # noqa: E501

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
AUDIO = HERE / "audio"
AUDIO.mkdir(exist_ok=True)
VOICE = HERE / "voz" / "montada.wav"
KIT = Path("/home/viniciusk/projetos/auto-play/data/sfx/kit/sounds")
SR = 48000
DURATION = (
    round(
        float(
            subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(VOICE)],
                capture_output=True,
                text=True,
                check=True,
            ).stdout
        ),
        3,
    )
    + 0.3
)

# (arquivo no SFX Kit, segundo, volume linear, papel)
KIT_CUES = [
    ("cinematic-hits/cinematic-metal-big", 0.20, 0.16, "cofre: metal"),
    ("mechanical/mechanical-slider-heavy", 0.55, 0.30, "cofre: rangido da porta"),
    ("mechanical/mechanical-lock-heavy", 9.55, 0.40, "balança de garantia"),
    ("impacts/impact-heavy-soft", 11.30, 0.40, "SBT no prato"),
    ("digital/digital-glitch-subtle", 15.35, 0.30, "contagem repetida"),
    ("money/money-coins-pour", 21.85, 0.14, "FGC entra"),
    ("foley/foley-paper-touch", 34.60, 0.60, "papelão do carro (pancada)"),
    ("pops/pop-medium-in", 36.70, 0.45, "visto verde"),
    ("foley/foley-paper-slide", 38.40, 0.25, "carteiras"),
    ("digital/digital-scan-clear", 63.30, 0.40, "raio-x do Banco Central"),
    ("appear-and-vanish/appear-dissolve", 66.80, 0.30, "a conta some"),
    ("data/data-countup-medium", 72.70, 0.40, "contador sobe"),
    ("booms-and-bass/bass-sub-drop-medium", 75.45, 0.17, "R$ 4,3 bi"),
    ("money/money-coin-stack", 80.20, 0.30, "empréstimo"),
    ("mechanical/mechanical-latch-heavy", 88.00, 0.35, "garantia: 44 empresas"),
    ("money/money-register", 97.40, 0.30, "R$ 450 milhões"),
    ("impacts/impact-medium-hard", 106.80, 0.50, "martelo"),
    ("foley/foley-wood-touch", 106.80, 0.60, "martelo (madeira)"),
    ("data/data-bar-grow", 114.20, 0.35, "barras da comparação"),
    ("impacts/impact-deep-soft", 118.70, 0.12, "peso do balanço"),
    ("notifications/notification-success-soft", 124.6, 0.25, "convite"),
]


def motor(dur=2.6):
    """Motor de carro sintetizado (Generated): dente de serra grave com ruído, sobe e some."""
    t = np.arange(int(dur * SR)) / SR
    f = 38 + 55 * (t / dur) ** 0.8
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(h * ph) / h for h in (1, 2, 3, 4)) * (1 + 0.35 * np.sin(2 * np.pi * 14 * t))
    x += np.random.default_rng(5).normal(0, 0.08, t.size)
    from scipy.signal import butter, sosfilt

    x = sosfilt(butter(4, 1200, "low", fs=SR, output="sos"), x)
    env = np.minimum(1, t / 0.15) * np.exp(-((t / dur) ** 2) * 2.2)
    return (x * env / np.abs(x * env).max() * 0.8).astype("f4")


def abafar_sob_a_voz(x, inicio, margem_db=11.5):
    """Motor abaixado sob a voz: em cada janela de 50 ms com fala, o RMS do motor fica `margem_db` abaixo do RMS da voz.
    Nas pausas o ganho volta a 1 (o motor aparece sozinho, baixo, pelo volume da mistura). O ganho é suavizado em 80 ms."""  # noqa: E501
    sr, v = wavfile.read(VOICE)
    v = v.astype("f8") / 32768
    if v.ndim > 1:
        v = v.mean(1)
    k = sr / SR  # noqa: F841
    w = SR // 20
    n = len(x) // w
    g = np.ones(n)
    for i in range(n):
        a = int((inicio + i * w / SR) * sr)
        b = int((inicio + (i + 1) * w / SR) * sr)
        vr = np.sqrt(np.mean(v[a:b] ** 2)) + 1e-9
        mr = np.sqrt(np.mean(x[i * w : (i + 1) * w].astype("f8") ** 2)) * 0.10 + 1e-9  # volume da mistura
        if vr > 0.005:
            g[i] = min(1.0, 10 ** (-margem_db / 20) * vr / mr)
    # janela mínima de 3 janelas (pega a pior vizinha) e suavização
    gm = np.array([g[max(0, i - 3) : i + 4].min() for i in range(n)])
    env = np.interp(np.arange(len(x)), (np.arange(n) + 0.5) * w, gm)
    env = np.convolve(env, np.ones(int(0.08 * SR)) / int(0.08 * SR), "same")
    return (x * env).astype("f4")


def base(dur):
    """Base grave gerada (Generated): duas senoides em quinta, com respiração lenta."""
    t = np.arange(int(dur * SR)) / SR
    x = np.sin(2 * np.pi * 55 * t) * 0.6 + np.sin(2 * np.pi * 82.4 * t) * 0.35
    x *= 0.75 + 0.25 * np.sin(2 * np.pi * t / 9)
    x *= np.minimum(1, t / 2.5) * np.minimum(1, (dur - t) / 3)
    return x.astype("f4")


def voz_para_mistura():
    """Cópia da voz só para a mistura: a fala `condenados` (mais brilhante que as outras falas firmes) leva uma prateleira
    de -5 dB acima de 2,5 kHz. Mesma tomada, mesmo texto; `voz/montada.wav` não muda."""  # noqa: E501
    from scipy.signal import butter, sosfilt

    sr, v = wavfile.read(VOICE)
    x = v.astype("f8")
    t = {c["shot"]: c for c in json.loads((HERE / "timeline.json").read_text())}["condenados"]
    a, b = int((t["start"] - 0.05) * sr), int((t["end"] + 0.05) * sr)
    seg = x[a:b]
    seg = seg + (10 ** (-5 / 20) - 1) * sosfilt(butter(2, 2500, "high", fs=sr, output="sos"), seg)
    x[a:b] = seg
    out = AUDIO / "voz-mistura.wav"
    wavfile.write(out, sr, np.clip(x, -32768, 32767).astype("int16"))
    return out


def write(path, x):
    wavfile.write(path, SR, np.stack([x, x], 1))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def build():
    registro = []
    for name, at, vol, papel in KIT_CUES:
        dst = AUDIO / (name.split("/")[-1] + ".wav")
        if not dst.exists():
            shutil.copy(KIT / (name + ".wav"), dst)
        registro.append(
            {
                "arquivo": dst.name,
                "origem": "SFX Kit by Wyzowl (CC0-1.0)",
                "caminho_no_kit": name + ".wav",
                "url": "https://github.com/wyzowl/sfx-kit",
                "sha256": sha(dst),
                "segundo": at,
                "volume": vol,
                "papel": papel,
            }
        )
    write(AUDIO / "motor-gerado.wav", abafar_sob_a_voz(motor(), 29.0))
    write(AUDIO / "base-gerada.wav", base(DURATION))
    registro.append(
        {
            "arquivo": "motor-gerado.wav",
            "origem": "Generated (numpy, mixar5.py)",
            "sha256": sha(AUDIO / "motor-gerado.wav"),
            "segundo": 29.0,
            "volume": 0.10,
            "papel": "motor do carro",
        }
    )
    registro.append(
        {
            "arquivo": "base-gerada.wav",
            "origem": "Generated (numpy, mixar5.py)",
            "sha256": sha(AUDIO / "base-gerada.wav"),
            "segundo": 0,
            "volume": 0.10,
            "papel": "base grave",
        }
    )
    (AUDIO / "registro-sons.json").write_text(json.dumps(registro, ensure_ascii=False, indent=1))
    inputs = ["-i", str(voz_para_mistura())]
    filt = [
        "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.79:enable='between(t,21.7,24.9)'[v0]"
    ]
    lab = ["[v0]"]
    for n, r in enumerate(registro, start=1):
        inputs += ["-i", str(AUDIO / r["arquivo"])]
        ms = int(r["segundo"] * 1000)
        filt.append(
            f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms},volume={r['volume']}[c{n}]"
        )
        lab.append(f"[c{n}]")
    filt.append("".join(lab) + f"amix=inputs={len(lab)}:duration=longest:normalize=0[m]")
    filt.append(f"[m]atrim=0:{DURATION}[out]")
    pre = AUDIO / "mix-pre.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
        + inputs
        + ["-filter_complex", ";".join(filt), "-map", "[out]", "-ar", "48000", "-ac", "2", str(pre)],
        check=True,
    )
    res = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-i",
            str(pre),
            "-af",
            "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stderr
    m = json.loads(res[res.rindex("{") : res.rindex("}") + 1])
    af = (
        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
        f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(pre),
            "-af",
            af,
            "-ar",
            "48000",
            "-ac",
            "2",
            str(AUDIO / "mix.wav"),
        ],
        check=True,
    )
    print("mix ok", DURATION, "antes I", m["input_i"], "TP", m["input_tp"])


if __name__ == "__main__":
    build()
