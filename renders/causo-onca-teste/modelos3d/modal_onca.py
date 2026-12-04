"""Rodada extra da onça-pintada: (A) texto→imagem com prompt do v1 + corpo parrudo; (B) img2img a partir
de conceitos-v1/onca-s1003.png (troca pintas por rosetas). SDXL base 1.0 (CreativeML Open RAIL++-M).
Uso: modal run .../modal_onca.py --sufixo v4
Custo: L40S ~US$ 1,95/h. Escrito em 2026-12-03."""

import io
import json
import time
from pathlib import Path

import modal

AQUI = Path(__file__).resolve().parent
imagem = modal.Image.debian_slim(python_version="3.11").pip_install(
    "torch==2.5.1",
    "diffusers==0.32.2",
    "transformers==4.47.1",
    "accelerate==1.2.1",
    "sentencepiece",
    "protobuf",
    "huggingface_hub==0.27.1",
    "pillow",
)
cache = modal.Volume.from_name("hf-cache-causo", create_if_missing=True)
app = modal.App("causo-onca", image=imagem)

ESTILO = (
    "stylized 3D animated feature film animal, soft clay-like materials, full body visible nose to tail, "
    "standing on all four legs, "
    "centered, plain flat light grey background, soft even studio lighting, single subject"
)
A = (
    "a jaguar, three-quarter side view, golden fur with black rosette spots, stocky powerful muscular body, "
    "very broad head, "
    "short thick legs, large paws, expressive yellow eyes, head turned toward the camera, thick tail curved, "
    + ESTILO
)
B = (
    "a jaguar with classic jaguar rosettes: black open rings with a dot in the center all over "
    "a golden-orange coat, "
    "cream belly, stocky powerful body, broad head, " + ESTILO
)
NEG = (
    "cheetah, leopard, tiger, stripes, slim, long legs, small head, solid round dots, humanoid, clothes, "
    "standing upright, cropped, text, watermark, busy background, blurry"
)


@app.function(gpu="L40S", timeout=1800, volumes={"/cache": cache})
def gerar(base: bytes, n: int) -> dict:
    import os

    import torch

    os.environ["HF_HOME"] = "/cache"
    from diffusers import StableDiffusionXLImg2ImgPipeline, StableDiffusionXLPipeline
    from PIL import Image

    t0 = time.time()
    p = StableDiffusionXLPipeline.from_pretrained(
        "stabilityai/stable-diffusion-xl-base-1.0",
        torch_dtype=torch.float16,
        variant="fp16",
        use_safetensors=True,
    ).to("cuda")
    p2 = StableDiffusionXLImg2ImgPipeline(**p.components)
    ref = Image.open(io.BytesIO(base)).convert("RGB").resize((896, 1152))
    out = {}

    def salva(nome, im):
        b = io.BytesIO()
        im.save(b, "PNG")
        out[nome] = b.getvalue()

    for i in range(n):
        g = torch.Generator("cuda").manual_seed(2000 + i)
        salva(
            f"A-s{2000 + i}.png",
            p(
                A,
                negative_prompt=NEG,
                height=1152,
                width=896,
                num_inference_steps=30,
                guidance_scale=7.5,
                generator=g,
            ).images[0],
        )
    for i in range(n):
        g = torch.Generator("cuda").manual_seed(3000 + i)
        salva(
            f"B-s{3000 + i}.png",
            p2(
                B,
                image=ref,
                strength=0.62,
                negative_prompt=NEG,
                num_inference_steps=40,
                guidance_scale=7.5,
                generator=g,
            ).images[0],
        )
    return {"s": round(time.time() - t0, 1), "pngs": out}


@app.local_entrypoint()
def main(n: int = 4, sufixo: str = "v4"):
    pasta = AQUI / f"conceitos-{sufixo}"
    pasta.mkdir(exist_ok=False)
    base = (AQUI / "conceitos-v1" / "onca-s1003.png").read_bytes()
    r = gerar.remote(base, n)
    for nome, dados in r["pngs"].items():
        (pasta / nome).write_bytes(dados)
    (pasta / "prompts.json").write_text(
        json.dumps(
            {"modelo": "stabilityai/stable-diffusion-xl-base-1.0", "A": A, "B": B, "negativo": NEG},
            ensure_ascii=False,
            indent=1,
        )
    )
    print(json.dumps({"s": r["s"], "custo_usd": round(r["s"] / 3600 * 1.95, 3), "imagens": len(r["pngs"])}))
