"""Prova de voz: 5 cenas do e-se-bomba-atomica-pt com o Caio (azure_speech), pelo adaptador de produção."""

import json
import subprocess
import sys
from pathlib import Path

from app.bootstrap import LazyContext
from app.media.pronunciation import ipa_lexicon, load_glossary, respell
from app.providers.tts.base import SpeechRequest
from app.settings import load_settings

root = Path(".").resolve()
out = Path(sys.argv[1])
ep = root / "data/episodes/e-se-bomba-atomica-pt"
with open(ep / "scenes.json") as arq:
    scenes = {s["id"]: s for s in json.load(arq)["scenes"]}
glossary = load_glossary(ep)
ctx = LazyContext(load_settings(root))
tts = ctx.tts_named("azure_speech")
log = []
for sid in ["S01", "S08", "S14", "S53", "S58"]:
    s = scenes[sid]
    text = respell(s["narration"], glossary, keep_ipa=True)
    wav = out / f"{sid}.wav"
    tts.synthesize_speech(
        SpeechRequest(
            text=text,
            out_path=wav,
            language="pt-BR",
            lexicon=ipa_lexicon(glossary),
            delivery=s.get("delivery", "neutral"),
        )
    )
    dur = float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)]
        )
    )
    log.append(
        {
            "cena": sid,
            "entrega": s.get("delivery", "neutral"),
            "texto": text,
            "segundos": round(dur, 2),
            "caracteres": len(s["narration"]),
        }
    )
    print(sid, round(dur, 2), "s")
with open(out / "geracao.json", "w") as arq:
    json.dump(log, arq, ensure_ascii=False, indent=1)
