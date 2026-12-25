"""Atraso entre a boca e a voz: correlação da abertura (medidas.json) com a energia de 300 a 3000 Hz do MP4.
Só vale como indício: o coro e os instrumentos entram na mesma faixa.
Uso: conferir_boca.py <mp4 ou wav do trecho>"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

SR = 16000
x = np.frombuffer(
    subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    ),
    np.float32,
)
med = json.loads(Path("saida/medidas.json").read_text())
f = np.fft.rfftfreq(1024, 1 / SR)
w = np.hanning(1024)
E = []
for i in np.arange(0, 31.5, 0.01):
    s = x[max(0, int(i * SR) - 512) : int(i * SR) + 512]
    s = np.pad(s, (0, 1024 - len(s)))
    a = np.abs(np.fft.rfft(s * w))
    E.append(np.log(a[(f > 300) & (f < 3000)].sum() + 1e-3))
E = np.array(E)
t = np.arange(len(E)) * 0.01
m0 = 9.28
LISTA = [
    ("a barra de duzentos", "cliente", 9.32, 11.3),
    ("custava dez 1", "atendente", 11.4, 12.5),
    ("ficou com cento", "cliente", 13.95, 15.95),
    ("custava dez 2", "atendente", 16.0, 17.1),
    ("depois ficou com cem", "cliente", 18.55, 20.5),
    ("custava dez 3", "atendente", 20.6, 21.7),
    ("agora tem oitenta", "cliente", 23.18, 25.18),
    ("continua dez", "atendente", 25.22, 27.1),
    ("a etiqueta nao mudou", "cliente", 27.13, 28.35),
    ("foi a barra", "cliente", 28.4, 29.65),
    ("e quem pagou", "atendente", 29.7, 30.6),
    ("a diferenca", "cliente", 30.7, 31.5),
    ("eu", "cliente", 31.5, 32.3),
    ("isso e reduflacao", "cliente", 32.42, 34.25),
    ("menos na mao", "cliente", 34.3, 35.24),
    ("olha o preco", "cliente", 35.28, 36.1),
    ("antes do cartao", "cliente", 37.6, 38.4),
    ("tao", "atendente", 38.45, 38.95),
]
for nome, quem, a, b in [(n, q, a - m0, b - m0) for n, q, a, b in LISTA]:
    b0 = np.array([q.get(quem + ".boca", np.nan) for q in med])
    ok = ~np.isnan(b0)
    q = np.interp(t, np.arange(len(med))[ok] / 30, b0[ok])
    m = np.where((t >= a) & (t <= b))[0]
    r = []
    for k in range(-12, 13):
        i = m + k
        i = i[(i >= 0) & (i < len(E))]
        r.append((np.corrcoef(q[i - k], E[i])[0, 1], k * 10))
    print(
        f"{nome:22s} melhor r={max(r)[0]:.2f} com a voz {max(r)[1]:+d} ms depois da boca; "
        f"sem deslocar r={dict((k, c) for c, k in r)[0]:.2f}"
    )
