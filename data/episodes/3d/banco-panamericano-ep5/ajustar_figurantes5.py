"""Ajuste de 21/12 (item 27 do dono): viajante com blusa sem estampa (manga "vazada") e cabelo long01 (sem franja), que deixa os dois olhos à mostra.
Blender com MPFB (mesmas variáveis do gerar_elenco5.py). Variáveis: HAIR (cabelo MPFB, padrão long01), SAIDA (pasta de saída; padrão arte/),
EXPRS ('base' para o modelo sem expressão; lista separada por vírgula para as variantes)."""  # noqa: E501

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_elenco5 as g

cfg = [
    0.05,
    0.48,
    0.49,
    [0.33, 0.46, 0.21],
    "female_casualsuit02",
    "young_caucasian_female",
    os.environ.get("HAIR", "long01"),
]
if os.environ.get("SAIDA"):
    g.OUT = Path(os.environ["SAIDA"])
    g.OUT.mkdir(parents=True, exist_ok=True)
for expr in os.environ.get("EXPRS", "base").split(","):
    g.asset("viajante", tuple(cfg), None if expr == "base" else expr)
