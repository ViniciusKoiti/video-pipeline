"""Ritmo da v4: encurta as pausas entre frases sem mexer na fala e grava os nós de tempo.

Os tempos da cena (`tempos.json`, `legenda.json`) continuam no tempo lógico da locução aprovada.
Este script calcula, para cada frase, o instante de saída no novo vídeo. O motor de cena lê
`ritmo.json` e amostra cada quadro no tempo lógico correspondente; o som (`som.py`) remove
o meio de cada pausa. Frases não mudam de velocidade: só as pausas encurtam.

Também grava em `legenda.json` o campo `exibe`, com a legenda em algarismos (R$ 20 BI, 2023, 77%).
As palavras e os tempos originais continuam em `words`, que é o que as buscas de cena usam.
"""

import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
FPS = 24
LOG_FIM = 122.0
CABECA = 0.06
CAUDA = 0.296
PAUSA = {"?": 0.15, ".": 0.12, ",": 0.09, ":": 0.09}
PAUSA_CENA = 0.14

EXIBE = {
    "Quer esconder vinte bilhões?": [("QUER", 1), ("ESCONDER", 1), ("R$ 20 BI?", 2)],
    "Lá fora, a Selic sobe de dois pra quase quatorze por cento ao ano.": [
        ("LÁ FORA,", 2), ("A SELIC SOBE", 3), ("DE 2% PRA", 3), ("QUASE 14%", 4), ("AO ANO.", 2),
    ],
    "A loja anuncia inconsistências de cerca de vinte bilhões de reais.": [
        ("A LOJA ANUNCIA", 3), ("INCONSISTÊNCIAS", 1), ("DE CERCA DE", 3), ("R$ 20 BI", 2), ("DE REAIS.", 2),
    ],
    "No dia seguinte, a ação despenca setenta e sete por cento.": [
        ("NO DIA SEGUINTE,", 3), ("A AÇÃO DESPENCA", 3), ("77%.", 5),
    ],
    "Mais de quarenta bilhões de reais.": [("MAIS DE", 2), ("R$ 40 BI", 2), ("DE REAIS.", 2)],
}


def exibir(leg):
    """Refaz a legenda em algarismos a partir dos grupos de palavras originais."""
    for frase in leg:
        spec = EXIBE.get(frase["text"])
        if not spec:
            frase.pop("exibe", None)
            continue
        assert sum(n for _, n in spec) == len(frase["words"]), frase["text"]
        exibe, i = [], 0
        for texto, n in spec:
            exibe.append({"start_ms": frase["words"][i]["start_ms"], "text": texto})
            i += n
        frase["exibe"] = exibe


def pausa_depois(texto, fim_de_cena):
    gap = PAUSA.get(texto[-1], 0.12)
    return max(gap, PAUSA_CENA) if fim_de_cena else gap


def main():
    tempos = json.loads((HERE / "tempos.json").read_text())
    leg_path = HERE / "legenda.json"
    backup = HERE / "legenda-v3.json"
    if not backup.exists():
        shutil.copy2(leg_path, backup)
    leg = json.loads(leg_path.read_text())
    exibir(leg)
    leg_path.write_text(json.dumps(leg, ensure_ascii=False, indent=1))

    nos, cortes, pausas = [(0.0, 0.0), (CABECA, CABECA)], [], []
    cursor = CABECA
    for i, frase in enumerate(tempos):
        dur = frase["end"] - frase["start"]
        a, b = cursor, cursor + dur
        nos += [(frase["start"], a), (frase["end"], b)]
        cursor = b
        if i + 1 < len(tempos):
            prox = tempos[i + 1]
            logico = prox["start"] - frase["end"]
            fim_de_cena = prox["scene"] != frase["scene"]
            novo = pausa_depois(frase["text"], fim_de_cena)
            assert novo < logico, (frase["text"], novo, logico)
            meio = (frase["end"] + prox["start"]) / 2
            ret = logico - novo
            cortes.append([round(meio - ret / 2, 4), round(meio + ret / 2, 4)])
            pausas.append([frase["text"], round(logico, 3), round(novo, 3)])
            cursor = b + novo
    total = cursor + CAUDA
    quadros = round(total * FPS)
    total = quadros / FPS
    nos += [(LOG_FIM, total)]
    unicos = []
    for log, out in nos:
        if unicos and abs(unicos[-1][0] - log) < 1e-9:
            assert abs(unicos[-1][1] - out) < 1e-6, (log, unicos[-1], out)
            continue
        unicos.append((log, out))
    nos = unicos
    nos_out = [[round(log, 4), round(out, 5)] for log, out in nos]
    saida = {
        "fps": FPS,
        "quadros": quadros,
        "duracao": round(total, 4),
        "nos": nos_out,
        "cortes_audio": cortes,
        "pausas": pausas,
    }
    (HERE / "ritmo.json").write_text(json.dumps(saida, ensure_ascii=False, indent=1))
    print("duracao", round(total, 3), "quadros", quadros,
          "pausas removidas", round(sum(c[1] - c[0] for c in cortes), 3))


if __name__ == "__main__":
    main()
