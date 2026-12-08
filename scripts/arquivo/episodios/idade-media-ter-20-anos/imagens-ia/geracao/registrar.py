"""Registra as imagens do episódio idade-media-ter-20-anos como ativos e põe o asset_id nos planos.

Uso (raiz do auto-play):
  PYTHONPATH=. .venv/bin/python -I data/episodes/idade-media-ter-20-anos/imagens-ia/geracao/registrar.py \
      [--aplicar] [--capa-v2 02-capa-porta,...] [--conferencia conferencia.json]

- Lê imagens-ia/mapa-planos.csv (101 planos, validado pelo dono em 2026-11-14).
- Desenho novo: assets/ia-<slug>.<ext verdadeira> + assets/ia-<slug>.json (provider original, Generated, sha256,
  pedido do registro.jsonl do imagens_navegador.py, needs_review). Se existir <slug>-v2 (refeito depois da
  conferência), usa a -v2.
- Capa usada como quadro (S26, S57): assets/ia-capa-<slug>; --capa-v2 escolhe quais usam a versão -v2.
- Reaproveitado do episódio anterior: o mesmo arquivo e sha256 num registro novo, needs_review (passa de novo pelo
  gate 3 aqui, plano-imagens.md).
- scenes.json: troca SÓ o valor de "asset_id" de cada plano, no texto, sem reformatar o arquivo: o carimbo do
  gate 2 lê os bytes com todo asset_id como null (app/pipeline/review_hashes.py), então ele continua valendo. Tipo,
  âncora, movimento e search_query não mudam; o script confere isso antes de gravar.
Ativo aprovado nunca é tocado. Nada é aprovado aqui: o gate 3 é do dono. Escrito na sessão de 2026-11-15.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

from app.pipeline.models.asset import Asset
from app.pipeline.schemas import ScenesManifest

EP = Path("data/episodes/idade-media-ter-20-anos")
IA = EP / "imagens-ia"
ASSETS = EP / "assets"
APLICAR = "--aplicar" in sys.argv
CAPA_V2 = set(sys.argv[sys.argv.index("--capa-v2") + 1].split(",")) if "--capa-v2" in sys.argv else set()
EXTS = (".jpg", ".jpeg", ".png", ".webp")
PENDENTE = "Conferência visual (texto, objeto moderno, logo/brasão, rosto igual à folha, espaço de legenda): pendente."
VALOR = re.compile(rb'("asset_id"\s*:\s*)(null|"(?:[^"\\]|\\.)*")')


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def achar(pasta: Path, stem: str) -> Path | None:
    achados = [p for p in pasta.glob(stem + ".*") if p.suffix.lower() in EXTS]
    return achados[0] if len(achados) == 1 else None


def registro(pasta: Path) -> dict[str, dict]:
    """id -> última linha 'gerada' do registro.jsonl da pasta."""
    linhas: dict[str, dict] = {}
    caminho = pasta / "registro.jsonl"
    if caminho.exists():
        for texto in caminho.read_text(encoding="utf-8").splitlines():
            linha = json.loads(texto)
            if linha.get("estado") == "gerada":
                linhas[linha["id"]] = linha
    return linhas


def tamanho(path: Path) -> str:
    saida = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return saida.replace(",", "x")


def notas_novo(arq: Path, linha: dict, desc: str, cenas: list[str], conferencia: str) -> str:
    cena = linha["prompt"].split("\n\nScene: ", 1)[-1]
    refs = ", ".join(Path(r).name for r in linha.get("refs", []))
    rel = arq.relative_to(IA).as_posix()
    reg = (Path(rel).parent / "registro.jsonl").as_posix().removeprefix("./")
    return (
        f"Ilustração gerada por IA no Gemini (app, conta pessoal do dono) em {linha['data'][:10]}, pelo "
        "scripts/provisorio/imagens_navegador.py na tela que o dono abriu e logou (pedido do dono na sessão de "
        f"2026-11-15; pedido completo, anexos e data em imagens-ia/{reg}). Estilo único do episódio "
        "(imagens-ia/00-guia-e-estilo.md), com o bloco de época (sapato sem salto, porta de tranca, sem ferramenta "
        "moderna). Ilustração, nunca registro de época (CLAUDE.md §2.4); a divulgação de conteúdo sintético no "
        "YouTube é decisão do dono no gate 4. Licença Generated com provider original; termos do gerador em "
        "data/benchmarks/termos-gemini-imagem.md; a emenda da ADR 007 de 2026-11-14 (imagem gerada pelo dono) "
        f"ainda está proposta. Anexos: {refs}. Pedido de cena (imagens-ia/prompts-cenas.md): "
        f"\"{' '.join(cena.split())}\". Pedido do roteiro: {desc.strip()} Usada em {', '.join(cenas)}. "
        f"Arquivo de origem: imagens-ia/{rel} ({arq.suffix.lstrip('.').upper()} {tamanho(arq)}). "
        f"{conferencia or PENDENTE}"
    )


def gravar(asset: Asset, origem: Path) -> str:
    js = ASSETS / f"{asset.id}.json"
    destino = ASSETS / f"{asset.id}{origem.suffix.lower()}"
    if js.exists():
        atual = Asset.model_validate_json(js.read_text(encoding="utf-8"))
        if atual.review_status == "approved":
            return "aprovado (intocado)"
        if atual.sha256 == asset.sha256 and destino.exists() and atual.usage_notes == asset.usage_notes:
            return "igual"
    for ext in EXTS:  # mídia anterior com outra extensão não pode sobrar
        antiga = ASSETS / f"{asset.id}{ext}"
        if antiga != destino and antiga.exists():
            antiga.unlink()
    shutil.copyfile(origem, destino)
    js.write_text(asset.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return "gravado"


def main() -> int:
    conferencia: dict[str, str] = {}
    if "--conferencia" in sys.argv:
        conferencia = json.loads(Path(sys.argv[sys.argv.index("--conferencia") + 1]).read_text(encoding="utf-8"))
    with (IA / "mapa-planos.csv").open(encoding="utf-8") as f:
        mapa = list(csv.DictReader(f))
    reg_cenas, reg_capas = registro(IA), registro(IA / "capa")

    # 1. ativo de cada plano
    por_plano: dict[tuple[str, int], str] = {}
    fontes: dict[str, tuple[str, Path, dict | None, str]] = {}  # id -> (tipo, arquivo, linha, desc)
    cenas_por_ativo: dict[str, list[str]] = {}
    faltam: list[str] = []
    for r in mapa:
        imagem, desc = r["imagem"], r["descricao_do_roteiro"]
        if r["origem"] != "novo":
            origem: Path | None = Path(r["origem"])
            asset_id, tipo, linha = origem.stem, "reaproveitado", None
        elif imagem.startswith("capa/"):
            stem = Path(imagem).stem
            if stem in CAPA_V2 and achar(IA / "capa", stem + "-v2"):
                stem += "-v2"
            origem, asset_id, tipo, linha = achar(IA / "capa", stem), "ia-capa-" + stem, "capa", reg_capas.get(stem)
        else:
            stem = Path(imagem).stem
            if achar(IA, stem + "-v2"):  # refeito depois da conferência
                stem += "-v2"
            origem, asset_id, tipo, linha = achar(IA, stem), "ia-" + stem, "novo", reg_cenas.get(stem)
        if origem is None or not origem.exists() or (tipo != "reaproveitado" and linha is None):
            faltam.append(f"{r['cena']}·{r['plano_idx']} {imagem}")
            continue
        por_plano[(r["cena"], int(r["plano_idx"]))] = asset_id
        fontes.setdefault(asset_id, (tipo, origem, linha, desc))
        cenas_por_ativo.setdefault(asset_id, [])
        if r["cena"] not in cenas_por_ativo[asset_id]:
            cenas_por_ativo[asset_id].append(r["cena"])

    # 2. ativos
    ativos: list[tuple[Asset, Path]] = []
    for asset_id, (tipo, origem, linha, desc) in sorted(fontes.items()):
        cenas = sorted(cenas_por_ativo[asset_id])
        if tipo == "reaproveitado":
            antigo = Asset.model_validate_json(origem.with_suffix(".json").read_text(encoding="utf-8"))
            if antigo.sha256 != sha256(origem):
                raise SystemExit(f"{asset_id}: sha256 do arquivo não bate com o registro do episódio anterior")
            extra = conferencia.get(asset_id, "")
            notas = (
                "Reaproveitada de idade-media-ser-rico (mesmo arquivo e sha256; aprovada no gate 3 de lá em "
                f"2026-11-07). Neste episódio cobre {', '.join(cenas)}: {desc.strip()} Passa de novo pelo gate 3 "
                f"aqui (plano-imagens.md). {extra + ' ' if extra else ''}Registro de origem: {antigo.usage_notes}"
            )
            asset = antigo.model_copy(update={"review_status": "needs_review", "used_in_scenes": cenas,
                                              "usage_notes": notas})
        else:
            assert linha is not None
            if linha["sha256"] != sha256(origem):
                raise SystemExit(f"{asset_id}: arquivo diferente do registrado em registro.jsonl")
            asset = Asset.model_validate({
                "id": asset_id,
                "provider": "original",
                "provider_id": f"imagens-ia/{origem.relative_to(IA).as_posix()}",
                "license_id": "Generated",
                "usage_notes": notas_novo(origem, linha, desc, cenas, conferencia.get(asset_id, "")),
                "retrieved_at": linha["data"],
                "sha256": linha["sha256"],
                "review_status": "needs_review",
                "used_in_scenes": cenas,
            })
        ativos.append((asset, origem))

    # 3. scenes.json: só o valor de asset_id, no texto
    scenes_path = EP / "scenes.json"
    bruto = scenes_path.read_bytes()
    data = json.loads(bruto)
    ordem = [(s["id"], i) for s in data["scenes"] for i, sh in enumerate(s["shots"]) if "asset_id" in sh]
    ocorrencias = list(VALOR.finditer(bruto))
    if len(ocorrencias) != len(ordem):
        raise SystemExit(f"{len(ocorrencias)} asset_id no texto, {len(ordem)} nos planos: não edito")
    for cena, i in por_plano:
        shot = next(s for s in data["scenes"] if s["id"] == cena)["shots"][i]
        if shot["kind"] != "photo":
            raise SystemExit(f"{cena}·{i}: o mapa aponta para um plano {shot['kind']}, não photo")
    partes, fim, trocas = [], 0, 0
    for chave, m in zip(ordem, ocorrencias, strict=True):
        partes.append(bruto[fim:m.start(2)])
        novo = por_plano.get(chave)
        valor = json.dumps(novo).encode() if novo else m.group(2)
        trocas += valor != m.group(2)
        partes.append(valor)
        fim = m.end(2)
    partes.append(bruto[fim:])
    novo_bruto = b"".join(partes)
    ScenesManifest.model_validate_json(novo_bruto)
    if VALOR.sub(rb"\1null", bruto) != VALOR.sub(rb"\1null", novo_bruto):
        raise SystemExit("a troca mudaria algo além do asset_id: não edito")

    print(f"planos do mapa: {len(mapa)}; com ativo: {len(por_plano)}; faltam: {len(faltam)}")
    for f in faltam:
        print("  falta", f)
    print(f"ativos: {len(ativos)} ({sum(1 for a in fontes.values() if a[0] == 'reaproveitado')} reaproveitados)")
    print(f"asset_id a trocar no scenes.json: {trocas}")
    if not APLICAR:
        print("(simulação; nada gravado)")
        return 0
    ASSETS.mkdir(exist_ok=True)
    print("ativos:", dict(Counter(gravar(a, o) for a, o in ativos)))
    if trocas:
        tmp = scenes_path.with_suffix(".json.tmp")
        tmp.write_bytes(novo_bruto)
        tmp.replace(scenes_path)
        print("scenes.json: asset_id gravados")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
