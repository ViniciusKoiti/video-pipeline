"""Teste do pacote pt-BR oficial do Chatterbox (ResembleAI/Chatterbox-Multilingual-pt-br, MIT) numa GPU do
Modal.

Experimento de 2026-11-18, pedido do dono: comparar às cegas a narração atual (Chatterbox Multilingual V3
genérico,
app `voz-dono`) com o pacote pt-BR, nas 6 falas do Short do `erro-fatal-light`. NÃO mexe no app de produção:
é um app separado (`voz-dono-ptbr-teste`) que lê a mesma gravação de referência do volume privado
`voz-dono-referencia` (ADR 024: a gravação não sai do Modal) e guarda os pesos num volume próprio.

O código de inferência é o da demo oficial (Space `ResembleAI/Chatterbox-Multilingual-TTS-pt-br`), que carrega
`t3_pt_br.safetensors` e `s3gen_v3.pt` do pacote pt-BR e `ve.pt`, o tokenizador e `conds.pt` do repositório
base.

Uso (raiz do auto-play; o pacote `modal` vem de `uv tool install modal`):

    modal run scripts/provisorio/teste_chatterbox_ptbr_modal.py \
        --saida data/benchmarks/voz-chatterbox-ptbr-2026-11-18

Grava `<saida>/<variante>/<cena>.wav` (bruto, 24 kHz) e `<saida>/geracao.json` (parâmetros de cada fala).
"""

import json
from pathlib import Path

import modal

SPACE = "https://huggingface.co/spaces/ResembleAI/Chatterbox-Multilingual-TTS-pt-br"
SPACE_DIR = "/space"
REFERENCE_DIR = "/voz"
HF_HOME = "/cache/hf"

reference_volume = modal.Volume.from_name("voz-dono-referencia")
weights_volume = modal.Volume.from_name("voz-dono-pesos-ptbr-teste", create_if_missing=True)

image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("git", "git-lfs", "ffmpeg", "libsndfile1")
    .run_commands(f"git clone --depth 1 {SPACE} {SPACE_DIR}")
    .pip_install(
        "torch==2.8.0", "torchaudio==2.8.0", extra_index_url="https://download.pytorch.org/whl/cu128"
    )
    .pip_install(
        "numpy==1.26.0", "resampy==0.4.3", "librosa==0.10.0", "s3tokenizer", "transformers==4.46.3",
        "diffusers==0.29.0", "omegaconf==2.3.0", "resemble-perth==1.0.1", "silero-vad==5.1.2",
        "conformer==0.3.2", "safetensors", "huggingface_hub",
    )
    .env({"HF_HOME": HF_HOME, "PYTHONPATH": SPACE_DIR})
)

app = modal.App("voz-dono-ptbr-teste", image=image)

# Entrega por fala: os mesmos números de config/providers.toml ([chatterbox.delivery]) e a mesma gravação por
# entrega ([chatterbox.references."pt-BR"], enviadas ao volume como references/pt-BR/<entrega>.wav).
DELIVERY = {
    "hook": (1.0, 0.3), "turn": (0.9, 0.35), "invite": (0.8, 0.35), "neutral": (0.5, 0.5), "calm": (0.4, 0.6),
}
LINES = [
    ("s01", "Numa transmissão para o mundo todo, alguém anuncia a prisão de Kira.", "hook", "hook"),
    ("s02", "Light é Kira. Com raiva, escreve o nome dessa pessoa no caderno que mata.", "neutral", "turn"),
    ("s03", "Era uma armadilha do L. A transmissão só passou numa região do Japão, e Kira mora lá.",
     "turn", "turn"),
    ("s04", "Esse primeiro erro, eu chamo de ego. Mas não foi o pior.", "neutral", "turn"),
    ("s05", "Por que gente esperta, depois de errar, cava ainda mais fundo?", "hook", "hook"),
    ("fecho", "Eu abri todas as pistas, e o que dá para tentar, no vídeo completo aqui embaixo.",
     "invite", "invite"),
]


@app.cls(gpu="T4", volumes={REFERENCE_DIR: reference_volume, "/cache": weights_volume}, timeout=1800)
class PacotePtBr:
    @modal.enter()
    def load(self) -> None:
        from chatterbox.src.chatterbox.tts import ChatterboxTTS

        self.model = ChatterboxTTS.from_pretrained("cuda")
        weights_volume.commit()

    @modal.method()
    def gerar(self, jobs: list[dict]) -> list[dict]:
        import io

        import torch
        import torchaudio

        out = []
        for job in jobs:
            reference = Path(REFERENCE_DIR) / job["reference"]
            if not reference.is_file():
                out.append({**job, "ok": False, "error": f"referência ausente: {job['reference']}"})
                continue
            torch.manual_seed(job["seed"])
            wav = self.model.generate(
                job["text"], audio_prompt_path=str(reference), exaggeration=job["exaggeration"],
                cfg_weight=job["cfg_weight"], temperature=0.8, language_id="pt",
            )
            buffer = io.BytesIO()
            torchaudio.save(
                buffer, wav.detach().cpu(), self.model.sr, format="wav", encoding="PCM_S", bits_per_sample=16
            )
            seconds = wav.shape[-1] / self.model.sr
            out.append({**job, "ok": True, "seconds": seconds, "wav": buffer.getvalue()})
        return out


@app.local_entrypoint()
def main(saida: str) -> None:
    base = Path(saida)
    jobs = []
    for variant, column in (("P1-entregas-atuais", 2), ("P2-entregas-fortes", 3)):
        for line in LINES:
            delivery = line[column]
            exaggeration, cfg_weight = DELIVERY[delivery]
            jobs.append({"variant": variant, "scene": line[0], "text": line[1], "delivery": delivery,
                         "reference": f"references/pt-BR/{delivery}.wav", "exaggeration": exaggeration,
                         "cfg_weight": cfg_weight, "seed": 1})
    results = PacotePtBr().gerar.remote(jobs)
    log = []
    for r in results:
        wav = r.pop("wav", None)
        if r.get("ok") and wav:
            dest = base / r["variant"] / f"{r['scene']}.wav"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(wav)
        log.append(r)
        status = "ok" if r.get("ok") else r.get("error")
        print(r["variant"], r["scene"], status, round(r.get("seconds", 0), 2))
    base.mkdir(parents=True, exist_ok=True)
    (base / "geracao.json").write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
