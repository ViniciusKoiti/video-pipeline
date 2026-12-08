"""Conta do Short: R$ 1.200 à vista ou 12 x R$ 100 sem juros.
Uso: .venv/bin/python renders/pagar-a-vista/conta.py

Taxa é o rendimento líquido ao mês (hipótese). "Sobra" é o que resta guardado depois da 12ª parcela.
"Virada" é o desconto à vista que empata com parcelar.
"""

PRECO, N, PARCELA = 1200.0, 12, 100.0


def conta(taxa: float, primeira_na_compra: bool = False) -> tuple[float, float]:
    saldo = PRECO
    for _ in range(N):
        saldo = (saldo - PARCELA) * (1 + taxa) if primeira_na_compra else saldo * (1 + taxa) - PARCELA
    virada = saldo / (1 + taxa) ** N / PRECO  # a sobra trazida para hoje, em fração do preço
    return saldo, virada


if __name__ == "__main__":
    for na_compra in (False, True):
        print("1ª parcela na compra" if na_compra else "1ª parcela em 30 dias")
        for taxa in (0.005, 0.008, 0.010):
            sobra, virada = conta(taxa, na_compra)
            print(f"  {taxa:.1%} ao mês: sobra R$ {sobra:.2f} | virada {virada:.2%} de desconto")
