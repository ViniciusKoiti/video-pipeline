"""Gera as variantes de expressão (olhos abertos, pesos FACS) de Silvio, diretor, vendedor e viajante. Rodar no Blender com o MPFB:
blender -b --python gerar_expressoes5.py   (variáveis MPFB_SYSTEM, BLENDER_USER_CONFIG e BLENDER_USER_EXTENSIONS como no gerar_elenco5.py)
Só grava arte/<papel>_<expressão>.npz; os modelos base e as variantes 'serio' não são tocados.
Variáveis: PAPEIS (lista separada por vírgula) e EXPRS para gerar só parte."""  # noqa: E501

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_elenco5 as g

CFG = {
    "diretor": (1, 0.62, 0.50, [0.3, 0.6, 0.1], "male_elegantsuit01", "middleage_caucasian_male", "short04"),
    "silvio": (1, 0.88, 0.60, [0.2, 0.7, 0.1], "male_elegantsuit01", "middleage_caucasian_male", "short01"),
    "vendedor": (
        1,
        0.59,
        0.56,
        [0.4, 0.48, 0.12],
        "male_elegantsuit01",
        "middleage_caucasian_male",
        "short04",
    ),
    "viajante": (
        0.05,
        0.48,
        0.49,
        [0.33, 0.46, 0.21],
        "female_casualsuit02",
        "young_caucasian_female",
        "bob01",
    ),
}
PAPEIS = os.environ.get("PAPEIS", "silvio,diretor,vendedor,viajante").split(",")
EXPRS = os.environ.get("EXPRS", "preocupado,triste,feliz,raiva").split(",")
for nome in PAPEIS:
    for expr in EXPRS:
        g.asset(nome, CFG[nome], expr)
