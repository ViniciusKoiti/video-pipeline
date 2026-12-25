"""Pior janela de 100 ms com voz: efeitos contra voz, medidos nas pistas reais da mistura (mesmo filtro do mixar5.py, estéreo,
antes da normalização final; o ganho do loudnorm é o mesmo para os dois).
Uso: python3 medir_janelas.py [registro-sons.json [limite_dBFS [saida.json]]]
Janela com voz = RMS da voz (pista estéreo da mistura) acima do limite (padrão -35 dBFS). Imprime as piores janelas."""  # noqa: E501

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
AUDIO = HERE / "audio"
SR = 48000
reg = json.load(open(sys.argv[1] if len(sys.argv) > 1 else AUDIO / "registro-sons.json"))  # noqa: SIM115
LIM = float(sys.argv[2]) if len(sys.argv) > 2 else -35.0


def stem(nome, inputs, filt):
    out = f"/tmp/ep5-stem-{nome}.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
        + inputs
        + ["-filter_complex", filt, "-map", "[out]", "-ar", "48000", "-ac", "2", out],
        check=True,
    )
    sr, x = wavfile.read(out)
    return x.astype("f8") / 32768


voz_f = (
    "[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.79:enable='between(t,21.7,24.9)'[out]"
)
voz = stem("voz", ["-i", str(AUDIO / "voz-mistura.wav")], voz_f)
inputs = []
filt = []
lab = []
for n, r in enumerate(reg):
    inputs += ["-i", str(AUDIO / r["arquivo"])]
    ms = int(r["segundo"] * 1000)
    filt.append(
        f"[{n}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms},volume={r['volume'] * r.get('fator_estereo', 1):.5f}[c{n}]"  # noqa: E501
    )
    lab.append(f"[c{n}]")
filt.append("".join(lab) + f"amix=inputs={len(lab)}:duration=longest:normalize=0[out]")
bed = stem("efeitos", inputs, ";".join(filt))
nmax = min(len(voz), len(bed))
w = SR // 10
n = nmax // w


def db(a):
    return 20 * np.log10(np.sqrt(np.mean(a**2)) + 1e-12)


# efeito mais alto por janela: uma pista por efeito
solo = []
for k, r in enumerate(reg):  # noqa: B007
    solo.append(
        (
            r["arquivo"],
            stem(
                "solo",
                ["-i", str(AUDIO / r["arquivo"])],
                f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(r['segundo'] * 1000)}|{int(r['segundo'] * 1000)},volume={r['volume'] * r.get('fator_estereo', 1):.5f}[out]",  # noqa: E501
            ),
        )
    )
rows = []
for i in range(n):
    v = voz[i * w : (i + 1) * w]
    e = bed[i * w : (i + 1) * w]
    if db(v) > LIM and db(e) > -90:
        qual = max((db(x[i * w : (i + 1) * w]) if len(x) > i * w else -999, nome) for nome, x in solo)[1]
        rows.append((round(db(e) - db(v), 1), round(i * w / SR, 2), qual))
rows.sort(reverse=True)
print("janelas com voz e efeito:", len(rows))
for r in rows[:6]:
    print("  %5.1f dB em %6.2f s  (efeito mais alto: %s)" % r)  # noqa: UP031
if len(sys.argv) > 3:
    Path(sys.argv[3]).write_text(json.dumps(rows[:20], ensure_ascii=False))
