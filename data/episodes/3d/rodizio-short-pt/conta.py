"""Conta do Short do rodízio: quanto do preço vira carne, por cardápio.

Lê `entradas.json` (cada número com fonte, data e situação) e imprime a tabela. Não escreve nada.
Só a picanha tem mínimo e máximo na pesquisa; os outros cortes entram pela média. A picanha é então
testada em três preços (média, barata e cara), com os outros cortes sempre na média.
Uso: python conta.py [fator_de_apetite]   (1 = cliente médio; 2 = quem come o dobro)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ENTRADAS = Path(__file__).with_name("entradas.json")
PICANHA = (("média", "media"), ("barata", "minimo"), ("cara", "maximo"))


def kg_do_cardapio(cortes: dict, cardapio: dict, ponta_da_picanha: str) -> float:
    """Preço médio do quilo servido; a picanha usa a ponta pedida, os outros cortes a média."""
    if abs(sum(cardapio.values()) - 1.0) > 1e-9:
        raise ValueError(f"as frações do cardápio não somam 1: {cardapio}")
    return sum(
        parte * cortes[corte][ponta_da_picanha if corte == "picanha" else "media"]
        for corte, parte in cardapio.items()
    )


def linhas(entradas: dict, apetite: float) -> list[dict]:
    preco = entradas["preco_rodizio"]["valor"]
    gramas = entradas["gramas_por_cliente"]["valor"] * apetite
    cortes = entradas["cortes_reais_por_kg"]
    saida = []
    for nome, cardapio in entradas["cardapios"].items():
        if nome == "status":
            continue
        for rotulo, ponta in PICANHA:
            custo = gramas / 1000 * kg_do_cardapio(cortes, cardapio, ponta)
            saida.append(
                {"cardapio": nome, "picanha": rotulo, "carne": custo, "sobra": preco - custo,
                 "fatia": custo / preco}
            )
    return saida


def main() -> int:
    apetite = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    entradas = json.loads(ENTRADAS.read_text(encoding="utf-8"))
    preco = entradas["preco_rodizio"]["valor"]
    gramas = entradas["gramas_por_cliente"]["valor"] * apetite
    print(f"Rodízio R$ {preco:.2f} | {gramas:.0f} g de carne por cliente (apetite x{apetite:g})")
    print("Sobra = preço do rodízio - carne; paga equipe, aluguel, imposto, acompanhamento e lucro.\n")
    print(f"{'cardápio':<18}{'picanha':<10}{'carne (R$)':>11}{'sobra (R$)':>12}{'carne/preço':>13}")
    for linha in linhas(entradas, apetite):
        print(f"{linha['cardapio']:<18}{linha['picanha']:<10}{linha['carne']:>11.2f}"
              f"{linha['sobra']:>12.2f}{linha['fatia']:>12.0%}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
