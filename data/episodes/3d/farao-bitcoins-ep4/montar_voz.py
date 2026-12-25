import csv
import json
import re
import subprocess
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
from scipy.io.wavfile import read, write

HERE = Path(__file__).resolve().parent
bounds = [0, 15, 55, 98, 130, 152]
numbers = {
    "Um Dois Três Milhas": "123 Milhas",
    "setecentas mil": "700 mil",
    "mil bolos": "1.000 bolos",
    "quinhentos reais": "R$ 500",
    "mil e duzentos": "R$ 1.200",
    "setecentos reais": "R$ 700",
    "dois mil e vinte e dois": "2022",
    "dois mil e vinte e três": "2023",
    "No dia dezoito": "No dia 18",
    "Onze dias depois": "11 dias depois",
    "dois bilhões e trezentos milhões de reais": "R$ 2,3 bilhões",
    "dez por cento": "10%",
    "episódio quatro": "episódio 4",
    "mais três empresas": "mais 3 empresas",
}


def normalized(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if c.isalnum())


def caption(text):
    for a, b in numbers.items():
        text = re.sub(re.escape(a), lambda m: b, text, flags=re.I)  # noqa: B023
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
    total = np.zeros(152 * 24000, dtype="int16")
    timeline = []
    cues = []
    for i in range(1, 6):
        seq = []
        for b, style, k, line in lines:  # noqa: B007
            if int(b) != i:
                continue
            sr, x = read(HERE / "voz" / (k + ".wav"))
            a, cuts = compress(x, sr)
            seq.append((k, line, a, cuts))
        head = 0.08
        gap = 0.13
        tail = 0.16
        target = bounds[i] - bounds[i - 1]
        speed = sum(len(a) for k, line, a, c in seq) / 24000 / (target - head - tail - gap * (len(seq) - 1))
        print(i, "atempo", round(speed, 3))
        pos = round((bounds[i - 1] + head) * sr)
        for j, (k, line, a, cuts) in enumerate(seq):
            frame_count = round(len(a) / speed)
            if j == len(seq) - 1:
                frame_count = round((bounds[i] - tail) * sr) - pos
            pcm = subprocess.check_output(
                [
                    "ffmpeg",
                    "-loglevel",
                    "error",
                    "-f",
                    "s16le",
                    "-ar",
                    str(sr),
                    "-ac",
                    "1",
                    "-i",
                    "-",
                    "-af",
                    f"atempo={speed:.7f},apad",
                    "-t",
                    str(frame_count / sr),
                    "-f",
                    "s16le",
                    "-",
                ],
                input=a.astype("<i2").tobytes(),
            )
            y = np.frombuffer(pcm, "<i2")[:frame_count].copy()
            fade = min(180, len(y) // 2)
            y[:fade] = (y[:fade] * np.linspace(0, 1, fade)).astype("i2")
            y[-fade:] = (y[-fade:] * np.linspace(1, 0, fade)).astype("i2")
            total[pos : pos + len(y)] = y
            timeline.append(
                dict(shot=k, start=pos / sr, end=(pos + frame_count) / sr, text=caption(line), block=i)
            )
            toks = line.split()
            orig = timewords(line, raw.get(k, []), cuts[0][0] / sr, cuts[-1][1] / sr)
            # Preserve multiword quantities as one editorial unit.
            units = []
            idx = 0
            while idx < len(toks):
                used = 1
                for pattern in sorted(numbers, key=len, reverse=True):
                    n = len(pattern.split())
                    exam = " ".join(toks[idx : idx + n]).strip(".,:!?").lower()
                    if n > 1 and exam == pattern.lower():
                        used = n
                        break
                unit = " ".join(toks[idx : idx + used])
                units.append((idx, idx + used, caption(unit)))
                idx += used

            def at(idx):
                sample = orig[idx] * sr  # noqa: B023
                return pos / sr + min(  # noqa: B023
                    frame_count / sr,  # noqa: B023
                    sum(max(0, min(v, sample) - u) for u, v in cuts) / sr / speed,  # noqa: B023
                )

            group = []
            for h, item in enumerate(units):
                group.append(item)
                tx = " ".join(v[2] for v in group)
                if (
                    h == len(units) - 1
                    or len(tx + " " + units[h + 1][2]) > 24
                    or (len(tx) > 12 and tx[-1] in ",.?!:")
                ):
                    cues.append(dict(start=at(group[0][0]), end=at(group[-1][1]), text=tx, shot=k))
                    group = []
            pos += frame_count + round(gap * sr)
    write(HERE / "voz" / "montada.wav", 24000, total)
    (HERE / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1))
    (HERE / "legendas.json").write_text(json.dumps(cues, ensure_ascii=False, indent=1))
    (HERE / "entrega" / "legendas.srt").write_text(
        "\n".join(
            f"{i}\n{stamp(q['start'])} --> {stamp(q['end'])}\n{q['text']}\n" for i, q in enumerate(cues, 1)
        )
    )


if __name__ == "__main__":
    main()
