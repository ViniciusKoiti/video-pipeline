"""Monta a banda estéreo com a locução, foley do acervo e uma partitura original."""

import json
import os
import re
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
VERSAO = os.environ.get("VERSAO", "v4")
OUT = HERE / "saida" / VERSAO
RATE = 48000
VOZ_SAIDA = "VOZ" in os.environ  # voz já no tempo de saída (v5): os eventos passam pelo mapa de tempo
RITMO = json.loads((HERE / "ritmo.json").read_text())
DURATION = RITMO["duracao"] if VOZ_SAIDA else 122
if VOZ_SAIDA:
    _LOG = [n[0] for n in RITMO["nos"]]
    _OUT = [n[1] for n in RITMO["nos"]]

    def W(t):
        """Tempo lógico da cena -> tempo do vídeo de saída."""
        return float(np.interp(t, _LOG, _OUT))
else:

    def W(t):
        return t
SFX = HERE / "efeitos"
SFX.mkdir(exist_ok=True)
CACHED = Path.home() / "projetos/auto-play/data/sfx/kit/sounds"
rng = np.random.default_rng(2201)
timeline = json.loads((HERE / "tempos.json").read_text())
CORTES = RITMO["cortes_audio"]
voices = [None] + [[p for p in timeline if p["scene"] == s] for s in range(1, 9)]


def phrase(n, i):
    return voices[n][i]["start"]


def mono(path):
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(RATE), "-ac", "1", "-f", "f32le", "-"]
    )
    return np.frombuffer(raw, "<f4")


voice = mono(HERE / os.environ.get("VOZ", "voice/voz.wav")).copy()
assert len(voice) == round(DURATION * RATE), (len(voice), DURATION * RATE)
voice = np.concatenate([voice, np.zeros((-len(voice)) % (RATE // 10), "float32")])
# As duas tomadas têm uma fricção curta antes da primeira vogal.
# Só a voz Kokoro v4 tinha a fricção antes da vogal; a voz do Azure começa limpa
# e não pode perder a primeira sílaba.
for onset, hush in (() if "VOZ" in os.environ else ((phrase(1, 3), 0.047), (phrase(4, 0), 0.056))):
    start = round(onset * RATE)
    stop = start + round(hush * RATE)
    fade = round(0.006 * RATE)
    voice[start:stop] = 0
    voice[stop : stop + fade] *= np.linspace(0, 1, fade)
mix = np.column_stack([voice, voice]).astype("float32")
bed = np.zeros_like(mix)
events = []


def place(target, when, a, amp, pan=0):
    first = round(W(when) * RATE)
    if first >= len(target):
        return
    a = a[: len(target) - first] * amp
    target[first : first + len(a), 0] += a * (1 - max(0, pan))
    target[first : first + len(a), 1] += a * (1 + min(0, pan))


def effect(t, name, db, pan=0, cut=None):
    local = SFX / (name + ".wav")
    if not local.exists():
        (source,) = CACHED.glob("*/" + name + ".wav")
        local.write_bytes(source.read_bytes())
    a = mono(local)
    if cut:
        a = a[: int(RATE * cut)].copy()
        n = min(int(RATE * 0.035), len(a))
        a[-n:] *= np.linspace(1, 0, n)
    place(mix, t, a / (max(abs(a)) + 0.00001), 10 ** (db / 20), pan)
    events.append([round(t, 3), name, db])


def times(d):
    return np.arange(round(d * RATE)) / RATE


# Corda dedilhada curta com ataque de feltro, uma oitava acima para caber no alto-falante do celular.
motif = [(38, 45, 53), (41, 48, 55), (36, 43, 50), (33, 40, 48)]
z_pluck = times(2.35)
envelope_pluck = (1 - np.exp(-z_pluck * 17)) * np.exp(-z_pluck * 2.10)


def pluck(st, j, amp, pan):
    root, mid, high = motif[(j // 4) % 4]
    note = [root, high, mid, high][j % 4]
    freq = 440 * 2 ** ((note + 14 + 12 - 69) / 12)
    wav = envelope_pluck * (
        np.sin(2 * np.pi * freq * z_pluck)
        + 0.52 * np.sin(2 * np.pi * (2 * freq + 0.55) * z_pluck)
        + 0.23 * np.sin(2 * np.pi * 3 * freq * z_pluck)
        + 0.12 * np.sin(2 * np.pi * 4 * freq * z_pluck)
    )
    place(bed, st, wav, amp * (1 + 0.9 * ramp(st, 66, 103)), pan)


def ramp(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


st, j = 0.42, 0
while st < 121.2:
    if not (82.7 <= st < 83.65):
        pluck(st, j, (0.05 if j % 4 else 0.068) * (1.78 if st < 71.5 else 1.0), 0.21 if j % 2 else -0.15)
    j += 1
    st += 0.86 if 70 <= st < 84 or st >= 103 else 0.57 if 84 <= st < 103 else 1.72
bed[round(W(82.7) * RATE) : round(W(83.65) * RATE)] = 0
# A voz passa na frente: a trilha recua mais quando há fala, sem sumir nas pausas.
windows = voice.reshape(-1, RATE // 10)
rms = np.sqrt(np.mean(windows ** 2, axis=1))
gain = 1 - 0.42 * np.minimum(1, rms / 0.065)
bed *= np.interp(np.arange(len(voice)), (np.arange(len(gain)) + 0.5) * (RATE // 10), gain)[:, None]
# O corte para a pergunta sobre lucro tem a voz em primeiro plano e um compasso de pausa.
gap = slice(round(W(41.78) * RATE), round(W(43.31) * RATE))
time_in_gap = np.arange(gap.start, gap.stop) / RATE
bed[gap] *= np.interp(time_in_gap, [W(41.78), W(41.98), W(43.04), W(43.31)], [1, 0, 0, 1])[:, None]
mix += 0.75 * bed
# Chamas de papel, sirene passando da esquerda para a direita; corte seco antes de "E o banco?".
z = times(8.95)
noise = rng.normal(0, 1, len(z))
crackle = noise * np.maximum(0, np.sin(2 * np.pi * 8 * z) + np.sin(2 * np.pi * 29.7 * z) - 1.50)
fire_roar = np.interp(z, z[::90], rng.normal(0, 0.44, len(z[::90])))
fire_roar *= (0.82 + 0.18 * np.sin(2 * np.pi * 1.81 * z)) * np.minimum(1, (8.95 - z) / 0.35)
place(mix, 0, fire_roar, 0.066, -0.12)
place(mix, 0, crackle, 0.04, -0.18)
effect(0, "impact-deep-soft", -22, 0, 0.42)
start = phrase(1, 2) - 0.58
z = times(phrase(1, 3) - start - 0.015)
freq = 540 + 175 * np.sin(2 * np.pi * 0.94 * z) - 16 * z
phase = 2 * np.pi * np.cumsum(freq) / RATE
a = (np.sin(phase) + 0.30 * np.sin(3 * phase)) * np.sin(np.pi * np.linspace(0, 1, len(z))) ** 0.70
pan = np.linspace(-0.65, 0.75, len(z))
offset = round(W(start) * RATE)
mix[offset : offset + len(z), 0] += 0.064 * a * (1 - pan) / 1.6
mix[offset : offset + len(z), 1] += 0.064 * a * (1 + pan) / 1.6
effect(phrase(1, 4), "digital-blip-subtle", -19, 0.15, 0.42)
# Motor em fuga, com harmônicos audíveis em alto-falante pequeno.
for i, when in enumerate((14.02, 29.08)):
    z = times(1.60)
    envelope = np.sin(np.pi * z / 1.60) ** 1.27
    pitch = 63 + (17 * z if i else 24 - 11 * z)
    phase = 2 * np.pi * np.cumsum(pitch) / RATE
    engine = np.sin(phase) + 0.47 * np.sin(3 * phase) + 0.23 * np.sin(5 * phase)
    place(mix, when, engine * envelope, 0.022, 0.22 if i else -0.25)
for i in range(4):
    effect(16.38 + i * 0.67, "foley-wood-touch", -24, -0.28, 0.22)
effect(21.6, "mechanical-slider-light", -25, 0.14, 0.65)
effect(23.52, "money-notes", -19, -0.31, 0.49)
effect(25.45, "foley-paper-slide", -22, 0.38, 0.52)
effect(37.73, "mechanical-ratchet-light", -23, 0, 0.43)
effect(38.43, "props-tape", -19, 0.04, 0.60)
effect(40.17, "foley-paper-slide", -23, 0, 0.50)
effect(41.57, "mechanical-latch-heavy", -19, 0, 0.41)
for i in range(4):
    effect(phrase(4, 2) + 0.28 + i * 0.78, "impact-light-firm", -19, -0.3 + i * 0.16, 0.31)
effect(47.28, "transform-inflate", -27, -0.22, 2.2)
effect(54.05, "money-coin-spin", -22, 0.24, 1.62)
effect(55.68, "money-coin-drop", -26, 0.2, 0.23)
effect(65.82, "foley-paper-slide", -20, -0.16, 0.67)
effect(67.63, "foley-paper-touch", -25, -0.14, 0.66)
effect(69.07, "props-page-turn", -22, 0.22, 0.42)
for i in range(5):
    when = 74.35 + i * 0.39
    effect(when, "mechanical-switch-light", -19, 0, 0.12)
    z = times(0.12)
    place(mix, when, np.exp(-z * 46) * np.sin(2 * np.pi * (485 + 77 * i) * z), 0.06)
# Microfraturas secas terminam em um único estalo, com a música em pausa.
for k in range(12):
    when = 81.42 + k * 0.17
    z = times(0.03)
    place(mix, when, rng.normal(0, 1, len(z)) * np.exp(-z * 260), 0.018 + 0.006 * k, 0.1 * (-1) ** k)
for when, peak in ((81.68, 0.026), (82.18, 0.036), (82.71, 0.043), (83.69, 0.14)):
    z = times(0.144)
    chips = rng.normal(0, 0.35, len(z)) + 0.42 * np.sin(2 * np.pi * (1200 * z - 770 * z**2))
    envelope = sum(np.where(z >= delay, strength * np.exp(-128 * abs(z - delay)), 0)
                   for delay, strength in ((0, 1), (0.013, 0.50), (0.031, 0.24)))
    place(mix, when, chips * envelope, peak)
    events.append([when, "fissura", round(20 * np.log10(peak), 1)])
effect(70.28, "impact-light-firm", -17, 0, 0.25)
effect(81.62, "impact-light-firm", -18, 0, 0.3)
effect(88.05, "mechanical-latch-light", -18, 0, 0.42)
effect(89.02, "impact-deep-soft", -23, 0, 0.79)
effect(94.86, "digital-signal-drop", -26, 0, 0.56)
effect(99.42, "foley-card-slide", -23, 0, 0.48)
effect(104.39, "props-page-turn", -24, 0, 0.46)
effect(108.44, "mechanical-latch-heavy", -18, 0, 0.55)
effect(117.65, "money-card-tap", -27, 0.3, 0.24)
effect(120.65, "mechanical-latch-light", -25, -0.20, 0.28)
# A cauda de metal acompanha o fim da fala e se extingue antes do laço.
z = times(0.58)
ring = np.exp(-z * 8) * (np.sin(2 * np.pi * 317 * z) + 0.33 * np.sin(2 * np.pi * 679 * z))
place(mix, 121.42, ring * np.minimum(1, z / 0.014), 0.024, -0.11)
mix[-int(0.12 * RATE) :] *= np.linspace(1, 0, int(0.12 * RATE))[:, None]
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "_stems").mkdir(exist_ok=True)


def contract(x):
    parts, cursor = [], 0
    for a, b in CORTES:
        parts.append(x[cursor : round(a * RATE)])
        cursor = round(b * RATE)
    parts.append(x[cursor:])
    out, n = parts[0], round(0.010 * RATE)
    for part in parts[1:]:
        k = min(n, len(out), len(part))
        f = np.linspace(0, 1, k)[:, None]
        out = np.concatenate([out[: len(out) - k], out[len(out) - k :] * (1 - f) + part[:k] * f, part[k:]])
    return out


if os.environ.get("STEMS"):
    sf.write(OUT / "_stems" / "trilha.wav", contract(bed), RATE, subtype="FLOAT")
    sf.write(OUT / "_stems" / "voz.wav", contract(np.column_stack([voice, voice]).astype("float32")),
             RATE, subtype="FLOAT")
mix = contract(mix)
frames = json.loads((HERE / "ritmo.json").read_text())["quadros"]
want = round(frames / 24 * RATE)
mix = mix[:want] if len(mix) >= want else np.concatenate([mix, np.zeros((want - len(mix), 2), "float32")])
print("duracao do som", round(len(mix) / RATE, 3), "quadros", frames, flush=True)
rough = OUT / "mix-bruto.wav"
sf.write(rough, mix, RATE, subtype="FLOAT")
target = "loudnorm=I=-14:TP=-2.2:LRA=8"
r = subprocess.run(
    ["ffmpeg", "-hide_banner", "-i", str(rough), "-af", target + ":print_format=json", "-f", "null", "-"],
    capture_output=True,
    text=True,
    check=True,
)
m = json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])
gain = ":".join(
    [
        target,
        "measured_I=" + m["input_i"],
        "measured_TP=" + m["input_tp"],
        "measured_LRA=" + m["input_lra"],
        "measured_thresh=" + m["input_thresh"],
        "offset=" + m["target_offset"],
        "linear=true",
    ]
)
subprocess.run(
    [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-i",
        str(rough),
        "-af",
        gain + ",aresample=48000",
        "-c:a",
        "pcm_s24le",
        str(OUT / "mix-final.wav"),
    ],
    check=True,
)
(OUT / "eventos.json").write_text(json.dumps(events, ensure_ascii=False, indent=1))
