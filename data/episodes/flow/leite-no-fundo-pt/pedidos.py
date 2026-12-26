"""Monta `pedido-cN.txt` a partir do `roteiro.md`: miolo do clipe + bloco fixo + rodapé fixo, sem mudar
uma vírgula.

python3 data/episodes/flow/leite-no-fundo-pt/pedidos.py C2 C3 ...
"""

import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent


def secao(texto: str, titulo: str, nivel: str = "##") -> str:
    padrao = rf"^{nivel} {re.escape(titulo)}\n(.*?)(?=^#{{2,3}} |\Z)"
    achado = re.search(padrao, texto, flags=re.S | re.M)
    if not achado:
        sys.exit(f"seção ausente no roteiro: {titulo}")
    return " ".join(achado.group(1).split())


def main() -> None:
    roteiro = (AQUI / "roteiro.md").read_text(encoding="utf-8")
    bloco, rodape = secao(roteiro, "Bloco fixo (colado em todo pedido)"), secao(roteiro, "Rodapé fixo")
    for clipe in sys.argv[1:]:
        miolo = secao(roteiro, clipe, "###")
        destino = AQUI / f"pedido-{clipe.lower()}.txt"
        destino.write_text(f"{miolo} {bloco} {rodape}\n", encoding="utf-8")
        print(destino.name, len(destino.read_text(encoding="utf-8")), "caracteres")


if __name__ == "__main__":
    main()
