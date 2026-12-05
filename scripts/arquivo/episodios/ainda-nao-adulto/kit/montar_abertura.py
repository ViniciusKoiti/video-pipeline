"""Lote da abertura (S01–S03) do ainda-nao-adulto em pixel art, para o motion-video do kit (pixel_stage + headline).

O tempo de cada plano sai da posição da âncora na fala da cena, proporcional à duração real da cópia com cadência
(`voice/paced/`, ADR 060) da voz clonada. É a primeira versão; a régua por palavra, com Whisper, vem depois. Um
título pode passar um pouco para a fala da cena seguinte: a voz clonada é rápida e a fonte em bitmap é digitada
letra a letra, então a imagem não acompanha a troca de cena ao pé da letra.

Escreve `lotes/abertura/content.json` e `planos.txt`. Uso, da raiz do auto-play:

    python3 -I data/episodes/ainda-nao-adulto/kit/montar_abertura.py
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

EP = Path(__file__).resolve().parents[1]
OUT = EP / "kit" / "lotes" / "abertura"


def fala(scene: dict) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", scene["narration"])).strip()


def duracao(scene_id: str) -> float:
    """A cópia com cadência mais recente da cena (a que o render usa)."""
    wavs = sorted((EP / "voice" / "paced").glob(f"{scene_id}-chatterbox_modal-*.wav"), key=lambda p: p.stat().st_mtime)
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wavs[-1])],
        capture_output=True, text=True, check=True,
    )
    return round(float(out.stdout), 3)


def segundo(texto: str, ancora: str, total: float) -> float:
    pos = texto.find(ancora)
    if pos < 0:
        raise SystemExit(f"âncora {ancora!r} fora da fala {texto!r}")
    return round(total * pos / len(texto), 2)


def main() -> None:
    cenas = {s["id"]: s for s in json.loads((EP / "scenes.json").read_text())["scenes"]}
    d = {i: duracao(i) for i in ("S01", "S02", "S03")}
    f = {i: fala(cenas[i]) for i in d}
    s02, s03 = d["S01"], d["S01"] + d["S02"]  # onde cada cena começa no lote
    fim = s03 + d["S03"]
    t_pergunta = segundo(f["S01"], "chegue à última pergunta", d["S01"])
    t_caixas = segundo(f["S01"], "Ela olha as duas caixas", d["S01"])
    t_so = s03 + segundo(f["S03"], "só um adulto pode duvidar", d["S03"])
    rosto = 2.8  # o mínimo de leitura do close, segundo o inspect
    promessa_ini = round(min(t_so - 0.3, fim - 3.8), 2)  # a promessa fica pronta perto de "só um adulto"
    sn = ["SIM", "NÃO"]
    focos = [  # o foco pisca numa caixa, passa à outra e volta; nada é marcado (plano S01.4)
        {"options": sn, "atSec": 0},
        {"options": sn, "focus": 0, "atSec": round(t_caixas - t_pergunta, 2)},
        {"options": sn, "focus": 1, "atSec": round(t_caixas - t_pergunta + 0.7, 2)},
        {"options": sn, "focus": 0, "atSec": round(t_caixas - t_pergunta + 1.4, 2)},
    ]
    cena = [
        {"id": "s01-1-quarto", "type": "pixel_stage", "durationSec": t_pergunta,
         "palettes": [{"atSec": 0, "palette": "night"}],
         "layers": [{"kind": "bedroom", "id": "quarto", "rain": {}},
                    {"kind": "actor", "id": "prota", "assetId": "protagonista",
                     "poses": [{"atSec": 0, "pose": "lie", "x": 400},
                               {"atSec": round(max(0.5, t_pergunta - 1.6), 2), "pose": "phone", "x": 400}]}]},
        {"id": "s01-2-formulario", "type": "pixel_stage", "durationSec": round(d["S01"] - t_pergunta, 2),
         "grid": [320, 180],
         "layers": [{"kind": "flat", "color": "#14111f", "low": "#1c1830"},
                    {"kind": "phone", "id": "celular", "question": "JÁ CHEGOU À VIDA ADULTA?", "clock": "23:47",
                     "filled": [{"label": "NOME", "value": "xxxxxx xxxx"}, {"label": "IDADE", "value": "xx"},
                                {"label": "CIDADE", "value": "xxxxxxxxx"}], "states": focos}]},
        {"id": "s02-1-rosto", "type": "pixel_stage", "durationSec": rosto, "grid": [160, 90],
         "palettes": [{"atSec": 0, "palette": "night"}],
         "layers": [{"kind": "bedroom_close", "rain": {}},
                    {"kind": "portrait", "assetId": "protagonista_rosto", "phone": True,
                     "expressions": [{"atSec": 0, "expression": "tired"},
                                     {"atSec": 0.9, "expression": "thoughtful"}]}]},
        {"id": "s02-2-titulo", "type": "headline", "durationSec": round(promessa_ini - s02 - rosto, 2),
         "text": "Ainda não se sente adulto?", "highlight": "adulto"},
        {"id": "s03-promessa", "type": "headline", "durationSec": round(fim - promessa_ini, 2),
         "text": "Só um adulto pode duvidar de si", "highlight": "adulto"},
    ]
    content = {
        "version": 2, "format": "landscape-hd", "fps": 30, "style": "pixel-art",
        "assets": {"protagonista": {"kind": "pixel_actor", "path": "pixel/protagonista/poses.json"},
                   "protagonista_rosto": {"kind": "pixel_portrait", "path": "pixel/protagonista/retrato.json"}},
        "scenes": cena,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "content.json").write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    inicio, linhas = 0.0, []
    for c in cena:
        linhas.append(f"{inicio:6.2f}s  {c['id']}  ({c['durationSec']:.2f} s)")
        inicio += c["durationSec"]
    linhas.append(f"total {inicio:.2f} s (voz: {fim:.2f} s; S02 começa em {s02:.2f} s, S03 em {s03:.2f} s)")
    (OUT / "planos.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("\n".join(linhas))


if __name__ == "__main__":
    main()
