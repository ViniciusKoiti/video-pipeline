"""LTX-2.5 numa GPU do Modal contra os 3 clipes do Google Flow do `flow-piloto-colheita`.

Mesmos prompts (`prompts-flow.md`) e o primeiro quadro de cada clipe do Flow como imagem inicial. Escrito na
sessão de 2026-11-29 a pedido do dono. Passos, tetos de custo e critérios em LEIA.md.

Uso (raiz do auto-play):
    modal run renders/teste-ltx/modal_ltx.py::baixar                                    # pesos, sem GPU
    modal run renders/teste-ltx/modal_ltx.py::principal                                 # clipe 1, 1 tentativa
    modal run renders/teste-ltx/modal_ltx.py::principal --clipes 1,2,3 --tentativas 3   # teste completo
    modal run renders/teste-ltx/modal_ltx.py::video --roteiro muralha/cenas.json --cenas M1   # só de texto
    modal run renders/teste-ltx/modal_ltx.py::video --roteiro enchente/cenas.json \
        --cenas E1  # de quadros/E1.png
"""

import json
import subprocess
import time
from collections.abc import Iterator
from pathlib import Path

import modal

AQUI = Path(__file__).resolve().parent

# Código e pesos presos a uma revisão (consultadas em 2026-11-29).
LTX_COMMIT = "c3a7efb18256cba2d76cc32f5b47811d7c9ad642"
PESOS_REPO = "Lightricks/LTX-2.5"
PESOS_REVISAO = "69ecadd4932572caf956135d41cbcdbd697aa442"
PESOS_ARQUIVOS = (
    "diffusion_models/ltx-2.5-22b-distilled-transformer-bf16.safetensors",
    "text_encoders/gemma4-12b-with-proj-ltx-2.5-bf16.safetensors",
    "vae/ltx-2.5-video-vae-bf16.safetensors",
    "vae/ltx-2.5-audio-vae-bf16.safetensors",
    "latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors",
)

GPU = "L40S"
NUCLEOS = 8
MEMORIA_MIB = 48 * 1024
TEMPO_MAXIMO_S = 3600
# modal.com/pricing em 2026-11-29: GPU, núcleo físico e GiB, em dólares por segundo.
USD_POR_SEGUNDO = 0.000542 + NUCLEOS * 0.0000131 + (MEMORIA_MIB / 1024) * 0.00000222

PYTHON_LTX = "/opt/LTX-2/.venv/bin/python"
MARCA = "RESULTADO "
SEMENTE_BASE = 100

pesos = modal.Volume.from_name("teste-ltx-pesos", create_if_missing=True)

imagem_pesos = modal.Image.debian_slim(python_version="3.12").pip_install("huggingface_hub==0.36.0")

imagem = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("git", "ffmpeg", "libgl1", "libglib2.0-0")
    .pip_install("uv==0.13.8")
    .run_commands(
        "git init -q /opt/LTX-2 && cd /opt/LTX-2 "
        f"&& git fetch -q --depth 1 https://github.com/Lightricks/LTX-2.git {LTX_COMMIT} "
        "&& git checkout -q FETCH_HEAD",
        # O repositório não versiona uv.lock: as versões fora das fixadas no pyproject são as do dia do build.
        "cd /opt/LTX-2 && uv sync --extra natten --no-dev --python /usr/local/bin/python3.12",
    )
    .env({"PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"})
    .add_local_file(AQUI / "runner.py", "/opt/runner.py")
)

app = modal.App("teste-ltx")


@app.function(
    image=imagem_pesos,
    volumes={"/pesos": pesos},
    secrets=[modal.Secret.from_name("huggingface", required_keys=["HF_TOKEN"])],
    timeout=TEMPO_MAXIMO_S,
)
def baixar() -> None:
    """Baixa os cinco arquivos para o volume. É o único passo que vê o token do Hugging Face."""
    from huggingface_hub import hf_hub_download

    for arquivo in PESOS_ARQUIVOS:
        hf_hub_download(PESOS_REPO, arquivo, revision=PESOS_REVISAO, local_dir="/pesos")
        pesos.commit()
        print(f"ok {arquivo} ({Path('/pesos', arquivo).stat().st_size / 1e9:.1f} GB)")


@app.function(
    image=imagem,
    gpu=GPU,
    cpu=NUCLEOS,
    memory=MEMORIA_MIB,
    volumes={"/pesos": pesos},
    timeout=TEMPO_MAXIMO_S,
    max_containers=1,
)
def gerar(trabalhos: list[dict], quadros: dict[str, bytes]) -> Iterator[dict]:
    """Roda o `runner.py` no ambiente do LTX-2 e devolve cada clipe assim que ele fica pronto."""
    placa = subprocess.run(
        ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    print(placa)
    # Falha barata: sem CUDA no torch, para antes de ler dezenas de GB.
    conferencia = "import torch; assert torch.cuda.is_available(), 'torch sem CUDA'"
    subprocess.run([PYTHON_LTX, "-c", conferencia], check=True)

    entrada, saida = Path("/tmp/entrada"), Path("/tmp/saida")
    entrada.mkdir(exist_ok=True)
    saida.mkdir(exist_ok=True)
    for nome, dados in quadros.items():
        (entrada / nome).write_bytes(dados)
    lista = [
        {
            **t,
            "quadro": str(entrada / t["quadro"]) if t.get("quadro") else None,
            "saida": str(saida / t["nome"]),
        }
        for t in trabalhos
    ]
    (entrada / "trabalhos.json").write_text(json.dumps(lista))

    processo = subprocess.Popen(
        [PYTHON_LTX, "/opt/runner.py", str(entrada / "trabalhos.json")], stdout=subprocess.PIPE, text=True
    )
    for linha in processo.stdout:
        if not linha.startswith(MARCA):
            print(linha, end="")
            continue
        resultado = json.loads(linha[len(MARCA) :])
        yield {**resultado, "placa": placa, "mp4": (saida / resultado["nome"]).read_bytes()}
    if processo.wait() != 0:
        raise RuntimeError(f"runner.py saiu com {processo.returncode}; ver o log acima")


def bloco(texto: str, titulo: str) -> str:
    """Primeiro bloco de código depois de um título do `prompts-flow.md`."""
    return texto.split(titulo, 1)[1].split("```\n", 1)[1].split("```", 1)[0].strip()


def prompts(arquivo: Path) -> dict[int, str]:
    texto = arquivo.read_text(encoding="utf-8")
    estilo = bloco(texto, "## ESTILO")
    return {n: bloco(texto, f"## Clipe {n}").replace("[ESTILO]", estilo) for n in (1, 2, 3)}


@app.local_entrypoint()
def principal(clipes: str = "1", tentativas: int = 1) -> None:
    """Os clipes do piloto da colheita, a partir do primeiro quadro do Flow."""
    textos = prompts(AQUI.parents[1] / "data/episodes/flow-piloto-colheita/prompts-flow.md")
    trabalhos = [
        {
            "nome": f"clipe-{n}-t{t}.mp4",
            "semente": SEMENTE_BASE + t,
            "prompt": textos[n],
            "quadro": f"quadro-{n}.png",
        }
        for n in (int(c) for c in clipes.split(","))
        for t in range(1, tentativas + 1)
    ]
    executar(trabalhos, AQUI / "inputs", AQUI / "out")


@app.local_entrypoint()
def video(roteiro: str, cenas: str = "", tentativa: int = 1) -> None:
    """Clipes de um `cenas.json` (caminho relativo a esta pasta); saem em `out/` ao lado dele.

    Cena com `quadro` parte da imagem `quadros/<quadro>` ao lado do roteiro; sem a chave, sai só do texto.
    """
    arquivo = AQUI / roteiro
    dados = json.loads(arquivo.read_text(encoding="utf-8"))
    pedidas = set(cenas.split(",")) if cenas else {c["id"] for c in dados["cenas"]}
    trabalhos = [
        {
            "nome": f"{c['id']}-t{tentativa}.mp4",
            "semente": SEMENTE_BASE + tentativa,
            "prompt": f"{dados['estilo']}\n{c['prompt']}",  # estilo no fim deu clipe fotorrealista
            "quadro": c.get("quadro"),
            "num_frames": dados.get("num_frames", 241),
        }
        for c in dados["cenas"]
        if c["id"] in pedidas
    ]
    executar(trabalhos, arquivo.parent / "quadros", arquivo.parent / "out")


def executar(trabalhos: list[dict], pasta_quadros: Path, saida: Path) -> None:
    """Manda à GPU os trabalhos que faltam, salva cada clipe que volta e registra tempo e teto de custo."""
    saida.mkdir(exist_ok=True)
    trabalhos = [t for t in trabalhos if not (saida / t["nome"]).exists()]  # nunca refaz nem sobrescreve
    if not trabalhos:
        print(f"nada a gerar: todos os clipes pedidos já estão em {saida}")
        return
    quadros = {t["quadro"]: (pasta_quadros / t["quadro"]).read_bytes() for t in trabalhos if t["quadro"]}

    medicoes: list[dict] = []
    inicio = time.time()
    try:
        for resultado in gerar.remote_gen(trabalhos, quadros):
            (saida / resultado["nome"]).write_bytes(resultado.pop("mp4"))
            medicoes.append(resultado)
            print(f"{resultado['nome']}: {resultado['segundos']} s, pico {resultado['vram_pico_gib']} GiB")
    finally:
        total = time.time() - inicio
        registro = saida / "medicao.json"
        chamadas = json.loads(registro.read_text()) if registro.exists() else []
        chamadas.append(
            {
                "gpu_pedida": GPU,
                "chamada_total_s": round(total, 1),
                # Inclui fila e subida do contêiner: é um limite por cima, não a fatura.
                "custo_maximo_estimado_usd": round(total * USD_POR_SEGUNDO, 3),
                "clipes": medicoes,
            }
        )
        registro.write_text(json.dumps(chamadas, indent=1, ensure_ascii=False))
        print(json.dumps({k: v for k, v in chamadas[-1].items() if k != "clipes"}, indent=1))
