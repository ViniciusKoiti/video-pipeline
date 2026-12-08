"""Imagem recortada (RGBA) -> malha .glb com cor por vértice, TripoSR no CPU. Uso:
triposr_cpu.py nome=recorte.png [nome2=recorte2.png ...]"""

import resource
import sys
import time
from pathlib import Path

import torch
from PIL import Image

AQUI = Path(__file__).resolve().parent
CACHE = AQUI.parents[2] / "data" / "cache" / "teste-personagem"
sys.path[:0] = [str(AQUI / "calco"), str(CACHE / "triposr-repo")]
from tsr.system import TSR  # noqa: E402

SAIDA = AQUI / "saida" / "triposr"
SAIDA.mkdir(parents=True, exist_ok=True)


def preparar(caminho: str) -> Image.Image:
    im = Image.open(caminho).convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox())
    lado = int(max(im.size) / 0.85)
    base = Image.new("RGBA", (lado, lado), (127, 127, 127, 255))
    base.alpha_composite(im, ((lado - im.width) // 2, (lado - im.height) // 2))
    return base.convert("RGB").resize((512, 512), Image.LANCZOS)


torch.set_num_threads(8)
t = time.time()
modelo = TSR.from_pretrained("stabilityai/TripoSR", config_name="config.yaml", weight_name="model.ckpt")
modelo.renderer.set_chunk_size(8192)
modelo.eval()
print(f"modelo carregado em {time.time() - t:.0f} s", flush=True)
for par in sys.argv[1:]:
    nome, caminho = par.split("=", 1)
    entrada = preparar(caminho)
    entrada.save(SAIDA / f"{nome}-entrada.png")
    destino = SAIDA / f"{nome}.glb"
    if destino.exists():
        raise SystemExit(f"{destino} já existe")
    t = time.time()
    with torch.no_grad():
        codigos = modelo([entrada], device="cpu")
        print(f"{nome}: triplano em {time.time() - t:.0f} s", flush=True)
        malha = modelo.extract_mesh(codigos, True, resolution=256)[0]
    malha.export(destino)
    pico = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024 / 1024
    print(
        f"{nome}: {len(malha.vertices)} vértices, {len(malha.faces)} faces, {time.time() - t:.0f} s, "
        f"pico {pico:.1f} GB",
        flush=True,
    )
