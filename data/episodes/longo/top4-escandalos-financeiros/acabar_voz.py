"""Acabamento da voz dos conectores: a receita do Master (ADR 069), sem chamar o Azure.

Para cada WAV bruto em `voz/brutas/`: corta o silêncio das pontas (`trim_edges`), encurta cada silêncio interno
maior que 250 ms para 250 ms (`silences_ms` + `pause_edits`) e acelera 1,20x (`retimed`, `atempo`). O texto não
muda. Grava `voz/<id>.wav` e atualiza `voz/conectores-voz.json` (antes e depois). No F, fica como final a tomada
mais curta sem pausa acima de 1 s; a outra vira `f-descartada.wav`.
"""  # noqa: E501

import json
import shutil
import sys
import tempfile
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
from app.media.short_pace import pause_edits, retimed, silences_ms  # noqa: E402
from app.media.voice_edges import trim_edges  # noqa: E402

PAUSA_MS, VELOCIDADE = 250, 1.2
VOZ = HERE / "voz"


def duracao(wav: Path) -> float:
    with wave.open(str(wav)) as w:
        return w.getnframes() / w.getframerate()


def acabar(bruta: Path, saida: Path, tmp: Path) -> dict:
    aparada = trim_edges(bruta, tmp / bruta.name)
    achados = silences_ms(aparada)
    edicoes = pause_edits(achados, PAUSA_MS, {})
    frames, _ = retimed(aparada, edicoes, VELOCIDADE, tmp)
    with wave.open(str(aparada)) as r:
        params = r.getparams()
    with wave.open(str(saida), "wb") as w:
        w.setparams(params)
        w.writeframes(frames)
    final = silences_ms(saida)
    return {
        "segundos": round(duracao(saida), 2),
        "silencios_internos": len(final),
        "maior_silencio_s": round(max((b - a for a, b in final), default=0) / 1000, 2),
        "pausas_encurtadas": sum(1 for a, b in achados if b - a > PAUSA_MS),
    }


if __name__ == "__main__":
    brutas = VOZ / "brutas"
    brutas.mkdir(exist_ok=True)
    for nome in ("c0", "c1", "c2", "c3", "f", "f-tomada2"):
        origem = VOZ / f"{nome}.wav"
        if origem.exists() and not (brutas / origem.name).exists():
            shutil.move(origem, brutas / origem.name)  # a bruta fica, não se apaga
    meta = json.loads((VOZ / "conectores-voz.json").read_text())
    with tempfile.TemporaryDirectory(dir=VOZ, prefix=".acabar-") as t:
        tmp = Path(t)
        res = {
            nome: acabar(brutas / f"{nome}.wav", tmp / f"{nome}-final.wav", tmp)
            for nome in ("c0", "c1", "c2", "c3", "f", "f-tomada2")
        }
        for nome in ("c0", "c1", "c2", "c3"):
            shutil.copy(tmp / f"{nome}-final.wav", VOZ / f"{nome}.wav")
        ok = {n: r for n, r in res.items() if n.startswith("f") and r["maior_silencio_s"] <= 1.0}
        escolhida = min(ok, key=lambda n: ok[n]["segundos"])
        outra = "f-tomada2" if escolhida == "f" else "f"
        shutil.copy(tmp / f"{escolhida}-final.wav", VOZ / "f.wav")
        shutil.copy(tmp / f"{outra}-final.wav", VOZ / "f-descartada.wav")
    antes = {t["id"]: t["medida"]["segundos"] for t in meta["trechos"]}
    for t in meta["trechos"]:
        nome = t["id"].lower()
        r = res[nome] if nome != "f" else res[escolhida]
        t["bruto"] = t.pop("medida")
        t["arquivo_bruto"] = (
            f"voz/brutas/{('f' if nome == 'f' and escolhida == 'f' else 'f-tomada2') if nome == 'f' else nome}.wav"  # noqa: E501
        )
        t["final"] = r
        t["segundos"] = r["segundos"]
        t["diferenca_s"] = round(r["segundos"] - t["estimativa_s"], 2)
    meta["acabamento"] = {
        "script": "acabar_voz.py",
        "receita": "trim_edges -> silences_ms/pause_edits -> retimed (atempo)",
        "pausa_interna_ms": PAUSA_MS,
        "velocidade": VELOCIDADE,
        "filtro_silencio": "silencedetect=noise=-38dB:d=0.18",
        "funcoes": "app/media/voice_edges.py, app/media/short_pace.py (ADR 069; receita do Master)",
        "f_escolhida": "f (1ª tomada)" if escolhida == "f" else "f-tomada2 (2ª tomada)",
        "f_descartada": "voz/f-descartada.wav",
        "texto_alterado": False,
    }
    meta["tomada_alternativa"]["arquivo"] = (
        "voz/f-descartada.wav" if escolhida == "f" else "voz/f.wav (final)"
    )
    meta["tomada_alternativa"]["final"] = res["f-tomada2"] if escolhida == "f" else res["f"]
    (VOZ / "conectores-voz.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
    print("escolhida:", escolhida)
    for n, r in res.items():
        print(n, r)
