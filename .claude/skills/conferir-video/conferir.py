"""Confere um vídeo pronto: mede imagem e som numa passada só e monta a folha de quadros.

Uso: python3 -I conferir.py <video.mp4> [--formato short|longo] [--lufs -14] [--ruido -45] [--saida PASTA]
     python3 -I conferir.py <video.mp4> --perto 12.3 40 [--saida PASTA]

Sem `--perto`: imprime o resumo (última linha `OK` ou `OLHAR`) e grava `relatorio.json` e `folha-N.jpg`. Com
`--perto`: não mede nada; grava, por instante, `perto-<t>-cheio.jpg` (tamanho original) e
`perto-<t>-vizinhos.jpg` (5 quadros seguidos no tempo, o do meio é o instante). A pasta padrão é
`data/cache/conferir-video/<nome>-<hash do caminho>/`. Sai com 0 (OK), 1 (OLHAR) ou 2 (não conseguiu medir).
Precisa só de ffmpeg e ffprobe, com a fonte DejaVu Sans. Os limites e o porquê de cada um: `limites.md`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap
from bisect import bisect_left
from pathlib import Path
from typing import Any

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
RATIOS = {"short": 9 / 16, "longo": 16 / 9}
LUFS_TOLERANCE = {"short": 1.0, "longo": 1.5}
PEAK_MAX_DB = -1.0
SILENCE_MIN_S = 0.5
SILENCE_LOOK_S = {"short": 0.5, "longo": 3.0}
FREEZE_MIN_S = {"short": 1.0, "longo": 3.0}
SCENE_THRESHOLD = 0.3
CUT_GAP_S = 0.15
FLASH_AREA = 0.25
FLASH_TRANSITIONS = 8  # mais de 3 clarões = 4 pares de subida e descida
GRID = 64 * 36
LABEL_H = 28

Span = tuple[float, float]


class CheckError(RuntimeError):
    pass


def run(command: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[bytes]:
    result = subprocess.run(command, capture_output=True, cwd=cwd, check=False)
    if result.returncode != 0:
        tail = result.stderr.decode(errors="replace").strip()[-400:]
        raise CheckError(f"{command[0]} falhou: {tail}")
    return result


def probe(video: Path) -> dict[str, Any]:
    raw = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)]).stdout
    data = json.loads(raw)
    picture = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    if picture is None:
        raise CheckError("o arquivo não tem imagem")
    sound = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    top, bottom = picture["avg_frame_rate"].split("/")
    fps = float(top) / float(bottom) if float(bottom) else 0.0
    total = float(data["format"]["duration"])
    return {
        "largura": picture["width"],
        "altura": picture["height"],
        "fps": round(fps, 3) or 25.0,
        "duracao_s": round(total, 3),
        "imagem_s": float(picture.get("duration") or total),
        "som_s": float(sound.get("duration") or total) if sound else None,
        "canais": sound["channels"] if sound else 0,
        "codec": picture["codec_name"],
    }


def cell_size(info: dict[str, Any]) -> tuple[int, int]:
    return (270, 480) if info["altura"] > info["largura"] else (480, 270)


def decode(video: Path, info: dict[str, Any], kind: str, noise: float, tmp: Path) -> tuple[bytes, str, int]:
    """Uma decodificação só: miniaturas, cortes, preto, congelado, volume, silêncio e a grade cinza."""
    width, height = cell_size(info)
    step = max(1, round(info["fps"] / (6 if info["duracao_s"] <= 200 else 2)))
    graph = (
        f"[0:v:0]scale={width}:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2"
        ":flags=area,format=yuv420p,select='gte(scene,0)',metadata=print:file=notas.txt,split=3[a][b][c];"
        f"[a]blackdetect=d=0.01:pix_th=0.05:pic_th=0.995,freezedetect=n=-70dB:d={FREEZE_MIN_S[kind]}[det];"
        f"[b]select='not(mod(n,{step}))'[mini];"
        "[c]scale=36:64,format=gray[cinza]"
    )
    command = ["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(video)]
    if info["canais"]:
        dual = ":dualmono=true" if info["canais"] == 1 else ""
        graph += (
            f";[0:a:0]silencedetect=noise={noise}dB:d={SILENCE_MIN_S},"
            f"ebur128=peak=true:framelog=quiet{dual}[som]"
        )
    command += ["-filter_complex", graph, "-map", "[det]", "-fps_mode", "passthrough", "-f", "null", "-"]
    if info["canais"]:
        command += ["-map", "[som]", "-f", "null", "-"]
    command += ["-map", "[mini]", "-fps_mode", "passthrough", "-q:v", "3", "-start_number", "0", "m%06d.jpg"]
    command += ["-map", "[cinza]", "-fps_mode", "passthrough", "-f", "rawvideo", "pipe:1"]
    result = run(command, cwd=tmp)
    return result.stdout, result.stderr.decode(errors="replace"), step


def spans(log: str, start_key: str, end_key: str, total: float) -> list[Span]:
    """Pares início/fim do log do ffmpeg; o trecho que vai até o fim do arquivo pode vir sem o fim."""
    found: list[Span] = []
    start: float | None = None
    for key, value in re.findall(rf"({start_key}|{end_key}): ?(-?[\d.]+)", log):
        if key == start_key:
            start = max(0.0, float(value))
        elif start is not None:
            found.append((round(start, 2), round(float(value), 2)))
            start = None
    if start is not None:
        found.append((round(start, 2), round(total, 2)))
    return found


def outside(items: list[Span], others: list[Span]) -> list[Span]:
    """Tira de `items` o trecho que está quase todo dentro de `others` (preto também conta como parado)."""
    return [
        (a, b) for a, b in items if sum(max(0.0, min(b, d) - max(a, c)) for c, d in others) < 0.8 * (b - a)
    ]


def cut_times(notes: list[tuple[float, float]]) -> list[float]:
    cuts: list[float] = []
    for at, score in notes:
        if score > SCENE_THRESHOLD and at > 0 and (not cuts or at - cuts[-1] > CUT_GAP_S):
            cuts.append(round(at, 2))
    return cuts


def flash_tables() -> tuple[list[int], list[int]]:
    """Por nível de cinza de referência, até onde subir ou descer para contar uma mudança de luz (WCAG 2.3.1:
    10% da luminância, com o lado escuro abaixo de 0,8)."""
    light = [(v / 255) ** 2.2 for v in range(256)]
    up = [next((a for a in range(256) if light[a] - x >= 0.1 and x < 0.8), 256) for x in light]
    down = [
        next((a for a in range(255, -1, -1) if x - light[a] >= 0.1 and light[a] < 0.8), -1) for x in light
    ]
    return up, down


def transitions(column: bytes, up: list[int], down: list[int]) -> list[int]:
    found: list[int] = []
    ref, way = column[0], 0
    high, low = up[ref], down[ref]
    for i, a in enumerate(column):
        if way <= 0 and a >= high:
            found.append(i)
            ref, way = a, 1
        elif way >= 0 and a <= low:
            found.append(i)
            ref, way = a, -1
        elif (way > 0 and a > ref) or (way < 0 and a < ref):
            ref = a
        else:
            continue
        high, low = up[ref], down[ref]
    return found


def flash_area(gray: bytes, fps: float) -> list[float]:
    """Para cada quadro, a parte da tela com mais de 3 clarões no segundo que começa nele."""
    frames, window = len(gray) // GRID, max(1, round(fps))
    up, down = flash_tables()
    change = [0] * (frames + 1)
    for pixel in range(GRID):
        times = transitions(gray[pixel : frames * GRID : GRID], up, down)
        covered = 0
        for first, last in zip(times, times[FLASH_TRANSITIONS - 1 :], strict=False):
            begin, end = max(covered, last - window + 1), first + 1
            if begin < end:
                change[begin] += 1
                change[end] -= 1
                covered = end
    area, current = [], 0
    for delta in change[:frames]:
        current += delta
        area.append(current / GRID)
    return area


def flash_spans(area: list[float], fps: float, total: float) -> list[Span]:
    found: list[Span] = []
    for i, value in enumerate(area):
        if value <= FLASH_AREA:
            continue
        begin, end = i / fps, min(i / fps + 1, total)
        if found and begin <= found[-1][1]:
            found[-1] = (found[-1][0], round(end, 2))
        else:
            found.append((round(begin, 2), round(end, 2)))
    return found


def pieces(total: float, cuts: list[float], count: int) -> tuple[list[Span], int]:
    """Divide o vídeo em `count` pedaços a partir dos planos: parte ao meio o mais longo, ou junta o mais
    curto ao vizinho menor (o quadro sai do lado mais longo). Devolve também os planos sem quadro."""
    edges = [0.0, *[c for c in cuts if 0 < c < total], total]
    kept = [(a, b, a, b) for a, b in zip(edges, edges[1:], strict=False)]  # pedaço e o plano que o mostra
    hidden = max(0, len(kept) - count)
    while len(kept) > count:
        i = min(range(len(kept)), key=lambda k: kept[k][1] - kept[k][0])
        near = [k for k in (i - 1, i + 1) if 0 <= k < len(kept)]
        j = min(near, key=lambda k: kept[k][1] - kept[k][0])
        left, right = sorted((i, j))
        shown = max(kept[left], kept[right], key=lambda p: p[3] - p[2])
        kept[left : right + 1] = [(kept[left][0], kept[right][1], shown[2], shown[3])]
    shown_spans = [(p[2], p[3]) for p in kept]
    while len(shown_spans) < count:
        i = max(range(len(shown_spans)), key=lambda k: shown_spans[k][1] - shown_spans[k][0])
        a, b = shown_spans[i]
        shown_spans[i : i + 1] = [(a, (a + b) / 2), ((a + b) / 2, b)]
    return shown_spans, hidden


def pick(samples: list[float], wanted: list[Span]) -> list[int]:
    """Uma miniatura por pedaço, a mais perto do meio; a primeira e a última do vídeo entram sempre."""
    chosen = {0, len(samples) - 1}
    for a, b in wanted[1:-1]:
        middle = (a + b) / 2
        i = bisect_left(samples, middle)
        near = [k for k in (i - 1, i) if 0 <= k < len(samples)]
        chosen.add(min(near, key=lambda k: (not a <= samples[k] < b, abs(samples[k] - middle))))
    return sorted(chosen)


def draw_sheet(images: list[Path], times: list[float], info: dict[str, Any], out: Path) -> None:
    width, height = cell_size(info)
    columns = 7 if height > width else 4
    rows = -(-len(images) // columns)
    chain = [f"scale={width}:{height}:force_original_aspect_ratio=decrease"]
    if height > width:  # área segura da ADR 014: fora do retângulo ficam os botões e a descrição do app
        chain.append(
            f"drawbox=x={width * 60 // 1080}:y={height * 288 // 1920}:w={width * 880 // 1080}"
            f":h={height * 1132 // 1920}:color=red@0.45:t=1"
        )
    chain.append(f"pad={width + 4}:{height + LABEL_H}:2:{LABEL_H}:color=0x111111")
    chain += [
        f"drawtext=fontfile={FONT}:text='{clock(t)}':x=6:y=4:fontsize=20:fontcolor=yellow:enable='eq(n,{i})'"
        for i, t in enumerate(times)
    ]
    chain.append(f"tile={columns}x{rows}:color=0x111111")
    with tempfile.TemporaryDirectory() as folder:
        for i, image in enumerate(images):
            (Path(folder) / f"{i:03d}.jpg").symlink_to(image)
        run(
            ["ffmpeg", "-loglevel", "error", "-y", "-i", f"{folder}/%03d.jpg", "-vf", ",".join(chain)]
            + ["-frames:v", "1", "-q:v", "4", str(out)]
        )


def clock(at: float) -> str:
    """Segundos, como o `--perto` recebe."""
    return f"{at:.1f}s"


def sheets(
    tmp: Path, times: list[float], step: int, info: dict[str, Any], cuts: list[float], out: Path
) -> Any:
    total = info["duracao_s"]
    count = 1 if total <= 75 else 2 if total <= 180 else 3
    per_sheet = 28 if info["altura"] > info["largura"] else 24
    images = sorted(tmp.glob("m*.jpg"))
    samples = times[::step][: len(images)]
    wanted, hidden = pieces(total, cuts, per_sheet * count)
    chosen = pick(samples, wanted)
    paths = []
    for old in out.glob("folha-*.jpg"):
        old.unlink()
    for number in range(count):
        part = chosen[number * per_sheet : (number + 1) * per_sheet]
        if part:
            path = out / f"folha-{number + 1}.jpg"
            draw_sheet([images[i] for i in part], [samples[i] for i in part], info, path)
            paths.append(str(path))
    return {
        "arquivos": paths,
        "quadros_s": [round(samples[i], 2) for i in chosen],
        "planos_sem_quadro": hidden,
    }


def close_up(video: Path, info: dict[str, Any], instants: list[float], out: Path) -> list[Path]:
    made = []
    last = info["imagem_s"] - 1 / info["fps"]
    for instant in instants:
        at = min(max(instant, 0.0), last)
        full, strip = out / f"perto-{at:07.2f}-cheio.jpg", out / f"perto-{at:07.2f}-vizinhos.jpg"
        begin = min(max(0.0, at - 0.2), max(0.0, last - 0.4))
        width = 390 if info["altura"] > info["largura"] else 640
        shape = "5x1" if info["altura"] > info["largura"] else "3x2"
        label = f"drawtext=fontfile={FONT}:x=6:y=4:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6"
        labels = [f"{label}:text='{begin + i / 10:.2f}s':enable='eq(n,{i})'" for i in range(5)]
        chain = ["fps=10:round=up", f"scale={width}:-2", "trim=end_frame=5", *labels, f"tile={shape}"]
        middle = f"select='gte(t,{max(0.0, at - begin - 0.5 / info['fps']):.3f})'"
        graph = f"[0:v:0]split[a][b];[a]{middle}[cheio];[b]{','.join(chain)}[tira]"
        run(
            ["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{begin:.3f}", "-t", "0.9", "-i", str(video)]
            + ["-filter_complex", graph, "-map", "[cheio]", "-frames:v", "1", "-q:v", "2", str(full)]
            + ["-map", "[tira]", "-frames:v", "1", "-q:v", "3", str(strip)]
        )
        made += [full, strip]
    return made


def reasons(report: dict[str, Any]) -> list[str]:
    """O que tira o vídeo do OK, cada motivo com o número e o instante."""
    found = []
    kind, info, sound = report["formato"], report["arquivo"], report["som"]
    ratio = info["largura"] / info["altura"]
    if abs(ratio / RATIOS[kind] - 1) > 0.01:
        expected = "9:16" if kind == "short" else "16:9"
        found.append(f"formato {info['largura']}x{info['altura']}, esperado {expected}")
    if min(info["largura"], info["altura"]) < 720:
        found.append(f"resolução baixa: {info['largura']}x{info['altura']}")
    if kind == "short" and info["duracao_s"] > 180:
        found.append(f"dura {info['duracao_s']:.0f} s; Short vai até 180 s")
    if sound is None:
        found.append("sem som")
    else:
        if abs(info["imagem_s"] - info["som_s"]) > 0.5:
            found.append(f"imagem de {info['imagem_s']:.2f} s e som de {info['som_s']:.2f} s")
        if sound["lufs"] is None or abs(sound["lufs"] - report["alvo_lufs"]) > LUFS_TOLERANCE[kind] + 0.001:
            aim = f"alvo {report['alvo_lufs']:g} ± {LUFS_TOLERANCE[kind]:g}"
            found.append(f"volume {number(sound['lufs'])} LUFS ({aim})")
        if sound["pico_db"] is not None and sound["pico_db"] > PEAK_MAX_DB:
            found.append(f"pico {sound['pico_db']:.1f} dBTP (teto {PEAK_MAX_DB:g})")
        limit = SILENCE_LOOK_S[kind]
        found += listed(
            f"silêncio de {limit:g} s ou mais", [s for s in sound["silencios"] if s[1] - s[0] >= limit]
        )
    found += listed("preto", report["preto"])
    found += listed("imagem parada", report["parada"])
    found += listed("clarões", report["claroes"]["trechos"])
    return found


def listed(name: str, items: list[Span], limit: int = 6) -> list[str]:
    if not items:
        return []
    more = f" e mais {len(items) - limit} (no JSON)" if len(items) > limit else ""
    return [f"{name}: {', '.join(f'{a:.2f}–{b:.2f}s' for a, b in items[:limit])}{more}"]


def number(value: float | None) -> str:
    return "não medido" if value is None else f"{value:.1f}"


def summary(report: dict[str, Any]) -> list[str]:
    info, sound, sheet = report["arquivo"], report["som"], report["folha"]
    cuts, look = report["cortes"], report["motivos"]
    guessed = "" if report["formato_pedido"] else " (deduzido; confirme com --formato)"
    lines = [
        f"arquivo: {report['video']}",
        f"formato: {report['formato']}{guessed}; {info['largura']}x{info['altura']}, "
        f"{info['fps']:g} quadros/s, {info['duracao_s']:.2f} s, {report['quadros']} quadros",
    ]
    if sound:
        silences = listed(f"silêncios ≥ {SILENCE_MIN_S} s", sound["silencios"], 10)
        lines += [f"som: {number(sound['lufs'])} LUFS, pico real {number(sound['pico_db'])} dBTP"]
        lines += silences or [f"silêncios ≥ {SILENCE_MIN_S} s: nenhum"]
    else:
        lines += ["som: não tem"]
    lines += listed("preto", report["preto"], 10) or ["preto: nenhum"]
    lines += listed("imagem parada", report["parada"], 10) or ["imagem parada: nenhuma"]
    flashes = report["claroes"]
    area, worst = flashes["area_max"], flashes["pior_s"]
    lines += [f"clarões: mais de 3/s em até {area:.1%} da tela, aos {worst:.1f}s (teto 25%)"]
    shown = " ".join(f"{c:.1f}" for c in cuts[:60])
    more = f" … mais {len(cuts) - 60} no JSON" if len(cuts) > 60 else ""
    lines += textwrap.wrap(f"cortes ({len(cuts)}): {shown}{more}", 110, subsequent_indent="  ")
    lines += [f"folha: {path}" for path in sheet["arquivos"]]
    if sheet["planos_sem_quadro"]:
        lines += [f"  {sheet['planos_sem_quadro']} plano(s) curto(s) sem quadro na folha"]
    lines += [f"dados: {report['json']}"]
    return [*lines, "OLHAR: " + "; ".join(look) if look else "OK: nada fora dos limites medidos"]


def measure(video: Path, kind: str | None, lufs: float, noise: float, out: Path) -> dict[str, Any]:
    info = probe(video)
    chosen = kind or ("short" if info["altura"] > info["largura"] else "longo")
    total = info["duracao_s"]
    with tempfile.TemporaryDirectory(prefix="conferir-") as folder:
        tmp = Path(folder)
        gray, log, step = decode(video, info, chosen, noise, tmp)
        found = re.findall(r"pts_time:(\S+)\s+lavfi\.scene_score=(\S+)", (tmp / "notas.txt").read_text())
        notes = [(float(a), float(b)) for a, b in found]
        if not notes:
            raise CheckError("nenhum quadro decodificado")
        cuts = cut_times(notes)
        sheet = sheets(tmp, [t for t, _ in notes], step, info, cuts, out)
    black = spans(log, "black_start", "black_end", total)
    still = outside(spans(log, "freeze_start", "freeze_end", total), black)
    area = flash_area(gray, info["fps"])
    sound = None
    if info["canais"]:
        loud = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)
        peak = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)
        silent = not peak  # som digitalmente mudo sai como -inf
        sound = {
            "lufs": None if silent or not loud else float(loud[-1]),
            "pico_db": float(peak[-1]) if peak else None,
            "silencios": spans(log, "silence_start", "silence_end", total),
        }
    report = {
        "video": str(video),
        "formato": chosen,
        "formato_pedido": kind is not None,
        "alvo_lufs": lufs,
        "ruido_db": noise,
        "arquivo": info,
        "quadros": len(notes),
        "som": sound,
        "preto": black,
        "parada": still,
        "claroes": {
            "area_max": round(max(area), 4),
            "pior_s": round(area.index(max(area)) / info["fps"], 2),
            "trechos": flash_spans(area, info["fps"], total),
        },
        "cortes": cuts,
        "folha": sheet,
        "json": str(out / "relatorio.json"),
    }
    report["motivos"] = reasons(report)
    report["resultado"] = "OLHAR" if report["motivos"] else "OK"
    return report


def default_folder(video: Path) -> Path:
    root = Path(__file__).resolve().parents[3]
    mark = hashlib.sha256(str(video).encode()).hexdigest()[:6]
    return root / "data" / "cache" / "conferir-video" / f"{video.stem}-{mark}"


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("video", type=Path)
    parser.add_argument("--formato", choices=sorted(RATIOS), help="sem ele, sai da orientação do vídeo")
    parser.add_argument("--perto", type=float, nargs="+", metavar="S", help="instantes em segundos")
    parser.add_argument("--lufs", type=float, default=-14.0, help="volume alvo (padrão: -14)")
    parser.add_argument(
        "--ruido", type=float, default=-45.0, help="abaixo disto, em dB, é silêncio (padrão: -45)"
    )
    parser.add_argument("--saida", type=Path)
    args = parser.parse_args()
    os.nice(3)
    video = args.video.resolve()
    out = (args.saida or default_folder(video)).resolve()
    try:
        if not video.is_file():
            raise CheckError(f"não achei {video}")
        out.mkdir(parents=True, exist_ok=True)
        if args.perto:
            print("\n".join(str(p) for p in close_up(video, probe(video), args.perto, out)))
            return 0
        report = measure(video, args.formato, args.lufs, args.ruido, out)
    except CheckError as error:
        print(f"ERRO: {error}", file=sys.stderr)
        return 2
    Path(report["json"]).write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("\n".join(summary(report)))
    return 1 if report["motivos"] else 0


if __name__ == "__main__":
    sys.exit(main())
