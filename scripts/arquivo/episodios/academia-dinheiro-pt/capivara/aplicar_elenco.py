"""Elenco de apoio (plano-elenco.md, validado pelo dono em 2026-11-13): troca a sala das tomadas com gente
pela imagem do Gemini com as pessoas desenhadas dentro da mesma sala, e tira a capivara de cima delas.

Cada imagem partiu da sala-base (anexada ao pedido) e só acrescenta pessoas, então chão, assentos e câmera de
cada tomada continuam valendo. `conferir_sala` recusa imagem de outra proporção e mostra a diferença média
para a sala-base na metade esquerda (que o pedido manda deixar vazia), para conferir a olho as que passam
do aviso.

Onde as pessoas ocupam a direita (vestiário e catraca), a capivara vai para a esquerda, virada para elas. Com
a palavra (`keyword`) no meio do quadro, x 0,2 é o espelho do 0,8 de `ajustar_paineis.py`; sem painel, x 0,3.
Na catraca ela para de atravessar: olha a Tânia ou a fila passar. Na recepção ela não passa de x 0,74, para
não cobrir a atendente atrás do balcão.

Ordem dos passos, da raiz do repositório:
    uv run python data/episodes/academia-dinheiro-pt/capivara/gerar_content.py
    uv run python data/episodes/academia-dinheiro-pt/capivara/ajustar_duracoes.py
    uv run python data/episodes/academia-dinheiro-pt/capivara/ajustar_paineis.py
    uv run python data/episodes/academia-dinheiro-pt/capivara/aplicar_elenco.py
É idempotente: rodar de novo não muda o resultado.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
CONTENT = HERE / "content.json"
FUNDOS = ROOT / "data/cache/fundos-academia-2026-11-12/saida"
GERADAS = ROOT / "data/cache/elenco-2026-11-13/saida"
TESTE = ROOT / "data/cache/elenco-humano-teste-2026-11-13/saida"
LADO_LIVRE_AVISO = 12.0  # diferença média (0–255) na metade esquerda acima da qual se confere a olho

# imagem -> (arquivo gerado, sala-base)
IMAGENS: dict[str, tuple[Path, str]] = {
    "a-atendente": (TESTE / "a-recepcao-atendente.png", "a-recepcao.webp"),
    "e-trio": (TESTE / "e-vestiario-clientes.webp", "e-vestiario.webp"),
    "r-atendente": (GERADAS / "r-atendente-planos", "r-parede-planos.png"),
    "b-tania": (GERADAS / "b-tania-catraca", "b-catraca.png"),
    "b-fila": (GERADAS / "b-fila-catraca", "b-catraca.png"),
    "d-poucas": (GERADAS / "d-poucas-pessoas", "d-salao-ocupado.webp"),
    "d-cheio": (GERADAS / "d-salao-cheio", "d-salao-ocupado.webp"),
    "e-rita": (GERADAS / "e-rita", "e-vestiario.webp"),
    "e-caio": (GERADAS / "e-caio-saindo", "e-vestiario.webp"),
    "e-tania": (GERADAS / "e-tania", "e-vestiario.webp"),
    "e-rita-caio": (GERADAS / "e-rita-armario-caio", "e-vestiario.webp"),
    "j-enquete": (GERADAS / "j-enquete", "j-shopping.webp"),
    "i-vendedor": (GERADAS / "i-vendedor", "i-balcao-vendas.webp"),
    "p-funcionarios": (GERADAS / "p-funcionarios", "p-escritorio.webp"),
    "o-lotado": (GERADAS / "o-spinning-lotado", "o-spinning.png"),
}

TOMADAS: dict[str, str] = {
    **dict.fromkeys(
        ("s05-p1", "s25-p0", "s34-p0", "s41-p0", "s41-p3", "s41-p4", "s65-p0", "s65-p1"), "a-atendente"
    ),
    "s05-p0": "r-atendente",
    **dict.fromkeys(("s04-p0", "s04-p1", "s40-p0", "s66-p0", "s66-p1"), "b-tania"),
    **dict.fromkeys(("s37-p0", "s37-p2"), "b-fila"),
    **dict.fromkeys(("s08-p0", "s08-p1", "s47-p0", "s47-p1"), "d-poucas"),
    **dict.fromkeys(("s47-p2", "s47-p3"), "d-cheio"),
    "s10-p0": "e-trio",
    "s11-p0": "e-rita",
    "s12-p0": "e-caio",
    "s13-p0": "e-tania",
    **dict.fromkeys(("s67-p0", "s67-p1", "s67-p2"), "e-rita-caio"),
    **dict.fromkeys(("s21-p0", "s21-p1", "s21-p2", "s22-p0"), "j-enquete"),
    **dict.fromkeys(("s26-p0", "s26-p2"), "i-vendedor"),
    **dict.fromkeys(("s38-p0", "s43-p0", "s43-p1", "s48-p0"), "p-funcionarios"),
    **dict.fromkeys(("s46-p0", "s46-p1", "s46-p3"), "o-lotado"),
}

# Tomadas em que a capivara vai para a esquerda, virada para as pessoas: x final e se anda até lá.
ESQUERDA: dict[str, tuple[float, bool]] = {
    "s10-p0": (0.2, False), "s11-p0": (0.2, False), "s12-p0": (0.2, False), "s13-p0": (0.2, False),
    "s04-p0": (0.3, False), "s04-p1": (0.2, True), "s40-p0": (0.2, True), "s66-p0": (0.3, False),
    "s66-p1": (0.2, False), "s37-p0": (0.3, False), "s37-p2": (0.2, False),
}
X_RECEPCAO = 0.74
PARTIDA = 0.08


def origem(arquivo: Path) -> Path:
    if arquivo.exists():
        return arquivo
    achados = sorted(arquivo.parent.glob(arquivo.name + ".*"))
    if not achados:
        raise SystemExit(f"falta a imagem {arquivo.name} em {arquivo.parent}")
    return achados[0]


def cinza(caminho: Path, largura: int = 64, altura: int = 36) -> tuple[tuple[int, int], bytes]:
    tamanho = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                              "stream=width,height", "-of", "csv=p=0", str(caminho)],
                             check=True, capture_output=True, text=True).stdout.strip().split(",")
    comando = ["ffmpeg", "-v", "error", "-i", str(caminho), "-vf", f"scale={largura}:{altura}",
               "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    bruto = subprocess.run(comando, check=True, capture_output=True).stdout
    return (int(tamanho[0]), int(tamanho[1])), bruto


def conferir_sala(gerada: Path, base: Path) -> float:
    (tam_g, g), (tam_b, b) = cinza(gerada), cinza(base)
    if tam_g[0] * tam_b[1] != tam_b[0] * tam_g[1]:
        raise SystemExit(f"{gerada.name}: {tam_g} não tem a proporção da sala-base {tam_b}")
    esquerda = [abs(g[y * 64 + x] - b[y * 64 + x]) for y in range(36) for x in range(32)]
    return sum(esquerda) / len(esquerda)


def para_esquerda(cena: dict, x: float, anda: bool) -> None:
    ator = cena["actors"][0]
    ator["facing"] = "right"
    ator.pop("looks", None)
    if "gestures" in ator:
        ator["gestures"] = [g for g in ator["gestures"] if g.get("gesture") != "point"]
        if not ator["gestures"]:
            del ator["gestures"]
    cena["actions"] = [a for a in cena.get("actions", []) if a.get("type") not in ("walkTo", "turn")]
    if anda:
        ator["x"] = PARTIDA
        cena["actions"].append({"actor": ator["id"], "type": "walkTo", "x": x, "atSec": 0.15,
                                "durationSec": round(min(1.6, cena["durationSec"] - 0.3), 2)})
    else:
        ator["x"] = x
    if not cena["actions"]:
        del cena["actions"]
    for parada in cena.get("shots", []):  # o pan ia na direção da capivara à direita
        if "x" in parada:
            parada["x"] = 0


def main() -> int:
    content = json.loads(CONTENT.read_text())
    pasta = HERE / "public" / "elenco"
    pasta.mkdir(exist_ok=True)
    for ident, (arquivo, base) in IMAGENS.items():
        fonte = origem(arquivo)
        destino = pasta / f"{ident}.png"
        diff = conferir_sala(fonte, FUNDOS / base)
        if not destino.exists():
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(fonte), "-vf", "scale=1024:572",
                            str(destino)], check=True)
        content["assets"][ident] = {"kind": "image", "path": f"elenco/{ident}.png"}
        aviso = "  <- conferir a olho" if diff > LADO_LIVRE_AVISO else ""
        print(f"{ident:15} diferença na metade esquerda {diff:5.1f}{aviso}")
    por_id = {cena["id"]: cena for cena in content["scenes"]}
    faltam = sorted(set(TOMADAS) - set(por_id))
    if faltam:
        raise SystemExit(f"tomadas que não existem no content.json: {faltam}")
    for tomada, ident in TOMADAS.items():
        por_id[tomada]["background"]["assetId"] = ident
    for tomada, (x, anda) in ESQUERDA.items():
        para_esquerda(por_id[tomada], x, anda)
    for tomada, ident in TOMADAS.items():
        ator = por_id[tomada]["actors"][0]
        if ident == "a-atendente" and ator["x"] > X_RECEPCAO:
            ator["x"] = X_RECEPCAO
    CONTENT.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n")
    print(f"{len(TOMADAS)} tomadas com elenco; capivara à esquerda em {len(ESQUERDA)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
