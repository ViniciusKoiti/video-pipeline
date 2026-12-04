"""Teste de estilos do Azure (MAI-Voice) nas 6 falas do Short do `erro-fatal-light` (pedido do dono,
2026-11-18).

Uso (raiz do auto-play):
  uv run --no-sync python scripts/provisorio/teste_azure_mai.py vozes
      lista as vozes pt-BR da região do recurso, com os estilos (sem imprimir a chave)
  uv run --no-sync python scripts/provisorio/teste_azure_mai.py gerar <voz> <saida> [--plano estilos.json]
      gera uma fala por arquivo em <saida>/<cena>.wav, com o estilo de cada trecho em SSML (mstts:express-as)

A chave e a região vêm do `.env` pelo `load_settings` do projeto; nada de segredo vai para a tela ou para
arquivo.
Provedor pago fora da camada F0: rodar só com pedido do dono na sessão (o dono decide o custo desde
2026-11-18).
"""

from __future__ import annotations

import json
import sys
import time
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from app.settings import load_settings  # noqa: E402

# Cada fala: (cena, [(estilo ou None, texto), ...]). O estilo vale por trecho, como a marca
# <raiva>…</raiva> faria.
PLANO_PADRAO = [
    ("s01", [("fearful", "Numa transmissão para o mundo todo, alguém anuncia a prisão de Kira.")]),
    ("s02", [(None, "Light é Kira."),
             ("angry", "Com raiva, escreve o nome dessa pessoa no caderno que mata.")]),
    ("s03", [("determined", "Era uma armadilha do L."),
             ("whispering", "A transmissão só passou numa região do Japão, e Kira mora lá.")]),
    ("s04", [("regretful", "Esse primeiro erro, eu chamo de ego."), ("surprised", "Mas não foi o pior.")]),
    ("s05", [("sad", "Por que gente esperta, depois de errar, cava ainda mais fundo?")]),
    ("fecho", [("hopeful",
                "Eu abri todas as pistas, e o que dá para tentar, no vídeo completo aqui embaixo.")]),
]


def _key_region() -> tuple[str, str]:
    settings = load_settings(ROOT)
    key = settings.secrets.azure_speech_key
    if key is None or not settings.azure_speech.region:
        raise SystemExit("AZURE_SPEECH_KEY ou AZURE_SPEECH_REGION ausente no .env")
    return key.get_secret_value(), settings.azure_speech.region


def vozes() -> None:
    key, region = _key_region()
    req = urllib.request.Request(
        f"https://{region}.tts.speech.microsoft.com/cognitiveservices/voices/list",
        headers={"Ocp-Apim-Subscription-Key": key},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read())
    print("região:", region, "| vozes no total:", len(data))
    for v in data:
        if v.get("Locale") == "pt-BR":
            styles = ",".join(v.get("StyleList", []) or []) or "-"
            print(v.get("ShortName"), "|", v.get("VoiceType"), "|", styles)


def _ssml(voz: str, partes: list) -> str:
    """Cada parte é (estilo, texto) ou (estilo, texto, prosódia), com prosódia = {"rate", "pitch",
    "volume"}."""
    corpo = ""
    for i, parte in enumerate(partes):
        estilo, texto = parte[0], parte[1]
        prosodia = parte[2] if len(parte) > 2 and parte[2] else None
        if i:
            corpo += '<break time="250ms"/>'
        t = escape(texto)
        if prosodia:
            attrs = " ".join(f"{k}={quoteattr(str(v))}" for k, v in prosodia.items())
            t = f"<prosody {attrs}>{t}</prosody>"
        corpo += f"<mstts:express-as style={quoteattr(estilo)}>{t}</mstts:express-as>" if estilo else t
    return (
        '<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" '
        'xmlns:mstts="https://www.w3.org/2001/mstts" xml:lang="pt-BR">'
        f"<voice name={quoteattr(voz)}>{corpo}</voice></speak>"
    )


def gerar(voz: str, saida: str, plano_path: str | None) -> None:
    key, region = _key_region()
    plano = json.loads(Path(plano_path).read_text(encoding="utf-8")) if plano_path else PLANO_PADRAO
    out = Path(saida)
    out.mkdir(parents=True, exist_ok=True)
    log = []
    for cena, partes in plano:
        doc = _ssml(voz, partes)
        req = urllib.request.Request(
            f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1",
            data=doc.encode("utf-8"), method="POST",
            headers={"Ocp-Apim-Subscription-Key": key, "Content-Type": "application/ssml+xml",
                     "X-Microsoft-OutputFormat": "riff-24khz-16bit-mono-pcm",
                     "User-Agent": "auto-play-teste"},
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                (out / f"{cena}.wav").write_bytes(resp.read())
            log.append({"cena": cena, "ok": True, "ssml": doc})
            print(cena, "ok")
        except urllib.error.HTTPError as error:
            log.append({"cena": cena, "ok": False, "status": error.code, "ssml": doc})
            print(cena, "erro HTTP", error.code)
        time.sleep(3.2)  # abaixo de 20 pedidos por minuto
    report = json.dumps({"voz": voz, "falas": log}, ensure_ascii=False, indent=2)
    (out / "geracao.json").write_text(report, encoding="utf-8")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "vozes":
        vozes()
    elif cmd == "gerar" and len(sys.argv) >= 4:
        plano = sys.argv[sys.argv.index("--plano") + 1] if "--plano" in sys.argv else None
        gerar(sys.argv[2], sys.argv[3], plano)
    else:
        raise SystemExit(__doc__)
