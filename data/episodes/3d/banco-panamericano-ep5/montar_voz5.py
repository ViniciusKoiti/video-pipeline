import csv
import json
import re
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
from scipy.io.wavfile import read, write

HERE = Path(__file__).resolve().parent
numbers = {
    "quatro bilhões e trezentos milhões de reais": "R$ 4,3 bilhões",
    "quatro bilhões e trezentos milhões": "R$ 4,3 bilhões",
    "dois bilhões e meio": "R$ 2,5 bilhões",
    "quatrocentos e cinquenta milhões": "R$ 450 milhões",
    "cinquenta bilhões": "R$ 50 bilhões",
    "cerca de quatro bilhões": "cerca de R$ 4 bilhões",
    "cem milhões": "R$ 100 milhões",
    "trinta e cinco por cento": "35%",
    "quarenta e quatro": "44",
    "dois mil e sete": "2007",
    "dois mil e nove": "2009",
    "dois mil e dez": "2010",
    "dois mil e onze": "2011",
    "dois mil e dezoito": "2018",
    "Éfe Gê Cê": "FGC",
    "Bê Tê Gê": "BTG",
    "Quinze anos": "15 anos",
    "sete ex-dirigentes": "7 ex-dirigentes",
    "quatro bilhões": "R$ 4 bilhões",
}


def normalized(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if c.isalnum())


def caption(text):
    for a, b in sorted(numbers.items(), key=lambda kv: -len(kv[0])):
        text = re.sub(r"(?<!\w)" + re.escape(a) + r"(?!\w)", lambda m: b, text, flags=re.I)  # noqa: B023
    return text


def timewords(line, words, begin, end):
    toks = line.split()
    orig = np.full(len(toks) + 1, np.nan)
    orig[0] = begin
    orig[-1] = end
    if words:
        for a, b, n in SequenceMatcher(
            None, [normalized(t) for t in toks], [normalized(w[2]) for w in words], autojunk=False
        ).get_matching_blocks():
            for i in range(n):
                orig[a + i] = min(end, max(begin, words[b + i][0]))
    known = np.where(np.isfinite(orig))[0]
    return np.maximum.accumulate(np.interp(np.arange(len(orig)), known, orig[known]))


def compress(x, sr):
    stride = 240
    blocks = np.array(
        [max(abs(y.astype("i4"))) for y in np.array_split(x, np.arange(stride, len(x), stride))]
    )
    sound = np.where(blocks > 285)[0]
    start = max(0, (sound[0] - 3) * stride)
    end = min(len(x), (sound[-1] + 5) * stride)
    cuts = [(start, end)]
    for a, b in zip(sound, sound[1:], strict=False):
        if (b - a) * stride > sr * 0.44:
            last, tail = cuts.pop()
            cuts.extend([(last, (a + 12) * stride), ((b - 10) * stride, tail)])
    return np.concatenate([x[l:r] for l, r in cuts]), cuts  # noqa: E741


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def main():
    raw = json.loads((HERE / "palavras.json").read_text()) if (HERE / "palavras.json").exists() else {}
    lines = list(csv.reader((HERE / "roteiro.tsv").open(), delimiter="\t"))
    SR = 24000
    total = np.zeros(int(150 * SR), dtype="int16")
    timeline = []
    cues = []
    pos = round(0.18 * SR)
    bounds = [0.0]
    sr = SR
    for i in range(1, 6):
        for b, style, k, line in [r for r in lines if int(r[0]) == i]:  # noqa: B007
            sr, x = read(HERE / "voz" / (k + ".wav"))
            a, cuts = compress(x, sr)
            fade = min(180, len(a) // 2)
            y = a.copy()
            y[:fade] = (y[:fade] * np.linspace(0, 1, fade)).astype("i2")
            y[-fade:] = (y[-fade:] * np.linspace(1, 0, fade)).astype("i2")
            total[pos : pos + len(y)] = y
            frame_count = len(y)
            timeline.append(
                dict(shot=k, start=pos / sr, end=(pos + frame_count) / sr, text=caption(line), block=i)
            )
            toks = line.split()
            orig = timewords(line, raw.get(k, []), cuts[0][0] / sr, cuts[-1][1] / sr)
            units = []
            idx = 0
            while idx < len(toks):
                used = 1
                for pattern in sorted(numbers, key=len, reverse=True):
                    n = len(pattern.split())
                    exam = " ".join(toks[idx : idx + n]).strip(".,:!?;").lower()
                    if n > 1 and exam == pattern.lower():
                        used = n
                        break
                unit = " ".join(toks[idx : idx + used])
                units.append((idx, idx + used, caption(unit)))
                idx += used

            def at(idx, cuts=cuts, pos=pos, frame_count=frame_count):
                sample = orig[idx] * sr  # noqa: B023
                return pos / sr + min(frame_count / sr, sum(max(0, min(v, sample) - u) for u, v in cuts) / sr)  # noqa: B023

            group = []
            for h, item in enumerate(units):
                group.append(item)
                tx = " ".join(v[2] for v in group)
                if (
                    h == len(units) - 1
                    or len(tx + " " + units[h + 1][2]) > (26 if len(units[h + 1][2]) <= 2 else 22)
                    or (len(tx) > 11 and tx[-1] in ",.?!:;")
                ):
                    cues.append(dict(start=at(group[0][0]), end=at(group[-1][1]), text=tx, shot=k))
                    group = []
            pos += frame_count + round(0.13 * sr)
        pos += round(0.12 * sr)
        bounds.append(pos / sr)
    total = total[: pos + round(0.35 * sr)]
    write(HERE / "voz" / "montada.wav", 24000, total)
    print("duração", len(total) / 24000, "blocos", [round(x, 1) for x in bounds])
    (HERE / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1))
    (HERE / "legendas.json").write_text(json.dumps(cues, ensure_ascii=False, indent=1))
    (HERE / "entrega" / "legendas.srt").write_text(
        "\n".join(
            f"{i}\n{stamp(q['start'])} --> {stamp(q['end'])}\n{q['text']}\n" for i, q in enumerate(cues, 1)
        )
    )


if __name__ == "__main__":
    main()
