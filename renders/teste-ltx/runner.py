"""Roda no contêiner, no ambiente do LTX-2: um `DistilledPipeline` para vários clipes.

Repete o `main()` de `ltx_pipelines.distilled` no commit fixado em `modal_ltx.py`, trocando por clipe só
semente, prompt, quadro inicial e saída. As marcas d'água do código oficial ficam como vêm.

Uso: python runner.py trabalhos.json
"""

import json
import logging
import sys
import time
from pathlib import Path

import ltx_pipelines.distilled as ltx
import torch

PESOS = "/pesos"
MARCA = "RESULTADO "
# 704x1280 (9:16, múltiplos de 64) a 24 fps. Quadros em 8k+1; o padrão, 241, são os 10 s dos clipes do Flow.
FIXOS = (
    "--transformer-path", f"{PESOS}/diffusion_models/ltx-2.5-22b-distilled-transformer-bf16.safetensors",
    "--text-encoder-path", f"{PESOS}/text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors",
    "--video-vae-path", f"{PESOS}/vae/ltx-2.5-video-vae-bf16.safetensors",
    "--audio-vae-path", f"{PESOS}/vae/ltx-2.5-audio-vae-bf16.safetensors",
    "--spatial-upsampler-path",
    f"{PESOS}/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors",
    "--quantization", "fp8-cast",
    "--width", "704", "--height", "1280", "--frame-rate", "24",
)


def argumentos(trabalho: dict) -> list[str]:
    # Sem quadro inicial o clipe sai só do texto.
    quadro = ["--image", trabalho["quadro"], "0", "1.0"] if trabalho.get("quadro") else []
    return [
        *FIXOS,
        "--num-frames", str(trabalho.get("num_frames", 241)),
        "--seed", str(trabalho["semente"]),
        "--prompt", trabalho["prompt"],
        *quadro,
        "--output-path", trabalho["saida"],
    ]


@torch.inference_mode()
def gerar(pipeline: "ltx.DistilledPipeline", args: object) -> None:
    hdr = ltx.resolve_hdr_color_space(images=args.images, hdr=args.hdr)
    marca_video, marca_audio = ltx.markers_from_args(args, device=ltx.get_device(), color_space=hdr)
    pedacos, _, _ = pipeline.stream_chunks(
        prompt=args.prompt,
        seed=args.seed,
        height=args.height,
        width=args.width,
        num_frames=args.num_frames,
        frame_rate=args.frame_rate,
        images=args.images,
        vae_dtype=ltx.vae_dtype_for_hdr(hdr, torch.bfloat16),
        color_space=hdr,
        enhance_prompt=args.enhance_prompt,
        enhance_static_cache=args.enhance_static_cache,
        tiling_config=ltx.AUTO_TILING,
        generated_keyframes=args.num_generated_keyframes,
        decode_with_keyframes=args.decode_with_keyframes,
        chunk_config=ltx.chunk_config_from_args(args),
    )
    ltx.encode_media_segments(
        pedacos,
        fps=args.frame_rate,
        output_path=args.output_path,
        video_chunks_number=None,
        color_space=hdr,
        video_marker=marca_video,
        audio_marker=marca_audio,
    )


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    trabalhos = json.loads(Path(sys.argv[1]).read_text())
    # O analisador oficial lê o caminho do transformer em `sys.argv` antes de existir.
    sys.argv = ["distilled", *argumentos(trabalhos[0])]
    analisador = ltx.add_chunk_layout_args(
        ltx.add_keyframe_decode_arg(
            ltx.add_generated_keyframes_arg(
                ltx.default_2_stage_distilled_arg_parser(
                    params=ltx.resolve_cli_params(distilled=True), supports_auto_duration=True
                )
            )
        )
    )
    pipeline = None
    for trabalho in trabalhos:
        args = analisador.parse_args(argumentos(trabalho))
        if pipeline is None:
            pipeline = ltx.DistilledPipeline(
                model_paths=args.model_paths,
                spatial_upsampler_path=args.spatial_upsampler_path,
                loras=(),
                quantization=args.quantization,
                compilation_config=args.compile,
                offload_mode=args.offload_mode,
                prompt_enhancer_gemma_root=args.prompt_enhancer_gemma_root,
                diffvae_optimization=args.diffvae_optimization,
            )
        torch.cuda.reset_peak_memory_stats()
        inicio = time.time()
        gerar(pipeline, args)
        resultado = {
            "nome": trabalho["nome"],
            "semente": trabalho["semente"],
            "segundos": round(time.time() - inicio, 1),
            "vram_pico_gib": round(torch.cuda.max_memory_allocated() / 2**30, 1),
        }
        print(MARCA + json.dumps(resultado), flush=True)


if __name__ == "__main__":
    main()
