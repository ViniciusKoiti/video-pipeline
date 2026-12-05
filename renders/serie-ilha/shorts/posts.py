# ruff: noqa: E501  (falas, legendas e trechos de JavaScript em strings)
"""Sobe os seis Shorts, escreve cada post.json (privado) e monta o pacote de decisão. Não agenda."""

import json
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
VP = str(RAIZ / ".venv/bin/vp")
CAPS = {
    1: (
        "TUDO TRAVA: ELE TEM PEIXE, MAS QUER UM SAPATO",
        "Um pescador quer um sapato, mas o sapateiro não quer peixe. Na ilha imaginária, a saída foi combinar uma ficha de troca: cem conchas.",
        ["troca direta", "escambo"],
    ),
    2: (
        "CHOVEU CONCHA: A ILHA FICOU MESMO RICA?",
        "Caem mais cem conchas na ilha e todo mundo se sente rico. Só que o pescador continua pescando os mesmos dez peixes por dia.",
        ["preços", "inflação"],
    ),
    3: (
        "COFRE TRANCADO: COMO SAIU UM EMPRÉSTIMO?",
        "As conchas ficam trancadas no cofre, e mesmo assim sai um empréstimo. Na caderneta aparecem trezentas e sessenta; no cofre continuam duzentas.",
        ["banco", "empréstimo"],
    ),
    4: (
        "PEDRA INÚTIL: VOCÊ PAGARIA 160 CONCHAS NELA?",
        "Uma pedra brilhante que não mata fome nem constrói casa passa de mão em mão, cada vez mais cara.",
        ["bolha", "crédito"],
    ),
    5: (
        "JUROS SUBIRAM: A PEDRA AINDA VALE 160?",
        "O guardião da ilha sobe os juros, ninguém mais quer se endividar pela pedra, e a dívida na caderneta continua inteira.",
        ["juros", "bolha"],
    ),
    6: (
        "TODOS CORRERAM: A SUA CONCHA AINDA ESTARIA LÁ?",
        "O construtor não consegue pagar, a notícia corre a praia e cada um vai atrás da própria concha. A caderneta prometia trezentas e sessenta; no cofre havia duzentas.",
        ["corrida bancária", "dívida"],
    ),
}


def vp(*a):
    r = subprocess.run([VP, "postiz", *a], cwd=RAIZ, capture_output=True, text=True, timeout=900)
    if r.returncode:
        raise SystemExit(f"{a}: {r.stderr[-800:]}")
    return json.loads(r.stdout)


subidas = {}
for n in CAPS:
    d = AQUI / f"cap{n}"
    arq = d / "upload.json"
    if not arq.exists():
        arq.write_text(
            json.dumps(vp("upload", str((d / f"saida/cap{n}-short.mp4").relative_to(RAIZ)))) + "\n"
        )
    subidas[n] = json.loads(arq.read_text())
    print("subiu", n, flush=True)

agora = datetime.now().astimezone() + timedelta(minutes=35)
base = agora.replace(second=0, microsecond=0) + timedelta(minutes=(-agora.minute) % 5)
for i, (n, (titulo, resumo, extra)) in enumerate(CAPS.items()):
    d = AQUI / f"cap{n}"
    legenda = (
        f"Dê uma olhada na história completa entrando no canal.\n\n{resumo}\n\nParte {n} de 6 da série da ilha. História de ficção, em animação 3D; na vida real é mais bagunçado. Narração e vozes sintéticas (IA).\n\n"
        "Música: Happy Tails, Blue Deer Studio (Biblioteca de Áudio do YouTube). Modelos 3D: Kenney (CC0). Efeitos sonoros: SFX Kit (CC0).\n\n#shorts #economia #dinheiro"
    )
    tags = ["economia", "dinheiro", *extra, "animação 3d"]
    post = {
        "type": "schedule",
        "date": (base + timedelta(minutes=5 * i)).isoformat(),
        "shortLink": False,
        "tags": [],
        "posts": [
            {
                "integration": {"id": "cmw8qk1ti0010n16tajrnny0l"},
                "value": [{"content": legenda, "image": [subidas[n]]}],
                "settings": {
                    "__type": "youtube",
                    "title": titulo,
                    "type": "private",
                    "selfDeclaredMadeForKids": "no",
                    "tags": [{"value": t, "label": t} for t in tags],
                },
            }
        ],
    }
    (d / "post.json").write_text(json.dumps(post, ensure_ascii=False, indent=1) + "\n")
    pac = vp("pacote", str((d / "post.json").relative_to(RAIZ)))
    print(
        n,
        post["date"][11:16],
        len(titulo),
        pac["payload"][:20],
        pac["evidencia"]["defesas"],
        pac["recomendacao"],
        flush=True,
    )
