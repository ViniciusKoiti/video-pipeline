"""Imagens de conceito (peão caipira e onça-pintada) com SDXL base 1.0 (CreativeML Open RAIL++-M, uso
comercial permitido) no Modal, para virarem malha 3D no TRELLIS.
Uso: modal run renders/causo-onca-teste/modelos3d/modal_conceitos.py --sufixo v1
Saída: renders/causo-onca-teste/modelos3d/conceitos-<sufixo>/*.png (nada é sobrescrito).
Custo: L40S ~US$ 1,95/h, relatado no fim.
Ativo gerado: registrar com `generation` (modelo, prompt, seed) ao entrar no render (ADR 007).
Escrito em 2026-12-03."""

import json
import os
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
)
cache = modal.Volume.from_name("hf-cache-causo", create_if_missing=True)
app = modal.App("causo-conceitos", image=imagem)

ESTILO = (
    "stylized 3D animated feature film character, soft clay-like materials, appealing proportions, "
    "full body visible head to toe, standing in a neutral relaxed pose, centered, "
    "plain flat light grey background, soft even studio lighting, no shadows on background, single subject"
)
PEAO = (
    "a friendly young Brazilian countryside farmer man around 30 years old, warm brown skin, "
    "short dark stubble, "
    "wide-brim straw hat, worn cotton shirt with rolled sleeves, suspenders, patched trousers, "
    "leather boots, arms slightly away from body"
)
ONCA = (
    "a jaguar, stocky and powerful, broad head, short strong legs, big paws, "
    "golden-orange coat with black rosette markings "
    "(rings with a dot inside), cream belly, expressive amber eyes, standing on all four legs, "
    "three-quarter view, head turned toward the camera"
)

PEDIDOS = {"peao": f"{PEAO}, {ESTILO}", "onca": f"{ONCA}, {ESTILO}"}
if os.environ.get("SO_ONCA"):
    PEDIDOS = {"onca": PEDIDOS["onca"]}


@app.function(gpu="L40S", timeout=1800, volumes={"/cache": cache})
def gerar(n: int) -> dict:
    import io
    import os

    import torch

    os.environ["HF_HOME"] = "/cache"
    from diffusers import StableDiffusionXLPipeline

    t0 = time.time()
    pipe = StableDiffusionXLPipeline.from_pretrained(
        "stabilityai/stable-diffusion-xl-base-1.0",
        torch_dtype=torch.float16,
        variant="fp16",
        use_safetensors=True,
    ).to("cuda")
    cache.commit()
    saida = {}
    for nome, prompt in PEDIDOS.items():
        for i in range(n):
            seed = 1000 + i
            im = pipe(
                prompt,
                height=1152,
                width=896,
                num_inference_steps=30,
                guidance_scale=7.0,
                negative_prompt=(
                    "tiger, stripes, photograph, realistic photo, cheetah, slim, long legs, "
                    "solid round dots, cropped, cut off, multiple subjects, text, watermark, "
                    "busy background, blurry, deformed, extra limbs"
                ),
                generator=torch.Generator("cuda").manual_seed(seed),
            ).images[0]
            b = io.BytesIO()
            im.save(b, "PNG")
            saida[f"{nome}-s{seed}.png"] = b.getvalue()
    return {"s": round(time.time() - t0, 1), "pngs": saida, "prompts": PEDIDOS}


@app.local_entrypoint()
def main(n: int = 4, sufixo: str = "v1"):
    pasta = AQUI / f"conceitos-{sufixo}"
    pasta.mkdir(exist_ok=False)
    r = gerar.remote(n)
    for nome, dados in r["pngs"].items():
        (pasta / nome).write_bytes(dados)
    (pasta / "prompts.json").write_text(
        json.dumps(
            {
                "modelo": (
                    "black-forest-labs/SDXL base 1.0 (CreativeML Open RAIL++-M, uso comercial permitido)"
                ),
                "prompts": r["prompts"],
            },
            ensure_ascii=False,
            indent=1,
        )
    )
    print(json.dumps({"s": r["s"], "custo_usd": round(r["s"] / 3600 * 1.95, 3), "imagens": len(r["pngs"])}))
