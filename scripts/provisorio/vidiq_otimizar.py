"""Lê o "Optimize Studio" do vidIQ para um vídeo e grava o que a página mostra (só leitura, sem crédito).

Pré-requisito: o Chromium do perfil já logado no vidIQ, aberto com a porta de depuração:

  setsid -f /snap/bin/chromium --remote-debugging-port=9222 \
    --user-data-dir=$HOME/.cache/chrome-imagens about:blank

Uso, na raiz do auto-play:

  .venv/bin/python scripts/provisorio/vidiq_otimizar.py PlQ9iKxnI7o --canal "Cena e Conceito"

Só clica nas abas do painel (Title, Thumbnail, SEO, Review, Preview, Overview, Retention, Comments)
e, se preciso, no seletor de canal. Nunca em "Improve", "Generate", "Regenerate", "Save" nem
"Analyze content": esses botões gastam crédito ou alteram o vídeo.
Saída em data/cache/vidiq/<video_id>/<data-hora>/ (fora do Git).
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from playwright.sync_api import Page, sync_playwright

RAIZ = Path(__file__).resolve().parents[2]
ABAS = ("Title", "Thumbnail", "SEO", "Review", "Preview", "Overview", "Retention", "Comments")
URL = "https://app.vidiq.com/optimize?video_id={id}&mode={modo}&view=channel&section=uploads&tab=content"
ESPERA_REVIEW = 90  # segundos
NAO_ACHADO = "couldn't find this video"
TEMPO = re.compile(r"^\d+:\d{2}(?:–\d+:\d{2})?$")
NOTA = re.compile(r"^(Hook|Pacing|Editing|Value|Retention)$")


def abrir_painel(page: Page, video_id: str, modo: str, canal: str) -> None:
    """Abre o vídeo no Optimize Studio, trocando de canal se o vídeo não for do canal ativo."""
    url = URL.format(id=video_id, modo=modo)
    for tentativa in range(2):
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_selector("[role=dialog]", timeout=45000)
        page.wait_for_timeout(6000)
        if NAO_ACHADO not in page.locator("[role=dialog]").first.inner_text():
            return
        if tentativa == 1:
            raise SystemExit(f"vídeo {video_id} não está no canal '{canal}' conectado ao vidIQ")
        trocar_canal(page, canal)
    raise SystemExit("não abriu o painel")


def trocar_canal(page: Page, canal: str) -> None:
    page.get_by_role("button", name="Close").first.click()
    page.wait_for_timeout(1000)
    seletor = page.locator("button:visible").filter(has_text=re.compile(r"Conceito|Nakahara")).first
    seletor.click()
    page.wait_for_timeout(1500)
    page.get_by_text(canal, exact=True).first.click()
    page.wait_for_timeout(5000)


def conteudo(texto: str) -> str:
    """Tira a barra de abas do começo e o resumo do pacote ('1 Package…') do fim do painel."""
    depois = texto.split("\nComments\n", 1)[-1]
    corte = re.split(r"\n\d+ Packages?\n", depois, maxsplit=1)[0]
    return re.sub(r"^\s*History\s*\n\d+\s*\n", "", corte).strip()  # aba "History N" vem depois de Comments


def ler_review(texto: str) -> dict[str, Any]:
    linhas = [x.strip() for x in texto.splitlines() if x.strip()]
    saida: dict[str, Any] = {"nota": None, "titulo": None, "resumo": None, "subnotas": {}, "momentos": []}
    if linhas and linhas[0] == "Review":  # o painel repete o nome da aba antes da nota
        linhas = linhas[1:]
    if len(linhas) >= 3:
        saida["nota"], saida["titulo"], saida["resumo"] = linhas[0], linhas[1], linhas[2]
    for i, linha in enumerate(linhas[:-1]):
        if NOTA.match(linha) and re.match(r"^\d+/\d+$", linhas[i + 1]):
            saida["subnotas"][linha] = linhas[i + 1]
    inicio = next((i for i, x in enumerate(linhas) if x.startswith("Working well")), 0) + 2
    atual: dict[str, Any] | None = None
    for linha in linhas[inicio:]:
        if TEMPO.match(linha):
            atual = {"tempo": linha, "texto": None, "detalhes": []}
            saida["momentos"].append(atual)
        elif atual is not None and atual["texto"] is None:
            atual["texto"] = linha
        elif atual is not None:
            atual["detalhes"].append(linha)
    return saida


def ler_titulos(texto: str) -> list[dict[str, str]]:
    achados = re.findall(r"Select title:\s*\n\s*(.+?)\s*\n\s*(\d+)", texto)
    return [{"titulo": t, "nota": n} for t, n in achados]


def ler_video(
    page: Page, video_id: str, modo: str, canal: str, abas: tuple[str, ...], pasta: Path
) -> dict[str, Any]:
    abrir_painel(page, video_id, modo, canal)
    painel = page.locator("[role=dialog]").first
    textos: dict[str, str] = {}
    for aba in abas:
        guia = painel.get_by_role("tab", name=aba)
        if guia.count() == 0:  # vídeo sem essa aba (ex.: sem dados): segue
            textos[aba] = ""
            continue
        guia.first.click(timeout=10000)
        page.wait_for_timeout(3500)
        for _ in range(ESPERA_REVIEW // 5):  # o Review leva até ~1 min para ser gerado
            if aba != "Review" or "Reviewing your video" not in painel.inner_text():
                break
            page.wait_for_timeout(5000)
        textos[aba] = conteudo(painel.inner_text())
        (pasta / f"{aba}.txt").write_text(textos[aba], encoding="utf-8")
        painel.screenshot(path=str(pasta / f"{aba}.png"))
    resumo: dict[str, Any] = {
        "video_id": video_id,
        "canal": canal,
        "modo": modo,
        "lido_em": datetime.now().isoformat(timespec="seconds"),
        "review": ler_review(textos["Review"]) if "Review" in textos else None,
        "titulos_sugeridos": ler_titulos(textos["Title"]) if "Title" in textos else None,
        "abas": textos,
    }
    (pasta / "resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=1), encoding="utf-8")
    return resumo


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("video_ids", nargs="+")
    ap.add_argument("--canal", default="Cena e Conceito")
    ap.add_argument("--modo", default="long", choices=["long", "short"])
    ap.add_argument("--abas", default=",".join(ABAS), help="lista separada por vírgula (padrão: todas)")
    ap.add_argument("--porta", type=int, default=9222)
    args = ap.parse_args()
    abas = tuple(a for a in args.abas.split(",") if a in ABAS)
    agora = datetime.now().strftime("%Y-%m-%d-%H%M")
    falhas: list[str] = []
    with sync_playwright() as pw:
        navegador = pw.chromium.connect_over_cdp(f"http://127.0.0.1:{args.porta}")
        contexto = navegador.contexts[0]
        page = next((p for p in contexto.pages if "vidiq.com" in p.url), None) or contexto.new_page()
        if "auth/login" in page.url:
            raise SystemExit("vidIQ pede login: entre na janela do Chromium e rode de novo")
        for n, video_id in enumerate(args.video_ids, 1):
            pasta = RAIZ / "data" / "cache" / "vidiq" / video_id / agora
            pasta.mkdir(parents=True, exist_ok=False)
            for tentativa in (1, 2):  # o painel às vezes não termina de carregar: uma segunda chance
                try:
                    ler_video(page, video_id, args.modo, args.canal, abas, pasta)
                    print(f"{n}/{len(args.video_ids)} {video_id} ok -> {pasta}", flush=True)
                    break
                except Exception as erro:  # um vídeo que falha não derruba o lote
                    resto = " ".join(str(erro).split())[:200]
                    print(f"{n}/{len(args.video_ids)} {video_id} tentativa {tentativa}: {resto}", flush=True)
                    if tentativa == 2:
                        falhas.append(video_id)
                        print(f"{n}/{len(args.video_ids)} {video_id} FALHOU", flush=True)
    if falhas:
        print("falhas:", " ".join(falhas))


if __name__ == "__main__":
    main()
