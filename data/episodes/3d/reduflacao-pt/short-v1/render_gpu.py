"""Render pelo Chrome do Windows (placa de vídeo) a partir da WSL; os quadros voltam por loopback em JPEG.

Uso, na raiz do worktree (R = data/episodes/3d/reduflacao-pt/short-v1/render_gpu.py):
  python3 $R quadros 0,2.5,4.4 pasta      quadros soltos em tamanho cheio (segundos)
  ESCALA=0.4 AMOSTRAS=6 python3 $R video p1    prévia muda, vídeo inteiro
  python3 $R video v1                     quadros do vídeo; 60 por chamada (BLOCO); o mesmo comando continua
  python3 $R trechos 120-180 v1           refaz só esses quadros
  python3 $R medir saida/medidas.json     posições e giros de todos os quadros, sem desenhar

Os quadros ficam em data/cache/tmp-reduflacao/<nome>/. O som e o MP4 saem do montar.py.
O perfil do Chrome fica no D: (/mnt/d/render-temp) e guarda os shaders entre chamadas;
  python3 $R limpar                       apaga esse perfil (rodar no fim, também depois de falha)
Base: render_gpu.py do teste-v1.
"""

from __future__ import annotations

import functools
import http.server
import json
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TMP = AQUI.parents[4] / "data/cache/tmp-reduflacao"
CHROME = "/mnt/c/Program Files/Google/Chrome/Application/chrome.exe"
PERFIS = Path("/mnt/d/render-temp")
MINIMO_INICIO, MINIMO_DURANTE = 5.0, 2.0  # GB livres no C:, onde o arquivo de paginação do Windows cresce
MINIMO_RAM = 2560  # MB
BLOCO = int(os.environ.get("BLOCO", "60"))  # quadros por chamada do modo video
FPS = 30
ESCALA = os.environ.get("ESCALA", "1")
AMOSTRAS = os.environ.get("AMOSTRAS", "24")
EXTRA = os.environ.get("EXTRA", "")
PAGINA = """<script type="module">
const manda = async (rota, corpo) => {
  for (let i = 0; i < 8; i++) {
    try { if ((await fetch(rota, { method: "POST", body: corpo })).ok) return; } catch (e) {}
    await new Promise((r) => setTimeout(r, 150 * (i + 1)));
  }
  throw Error("falha ao mandar " + rota);
};
try {
  while (!window.pronto && !window.erro) await new Promise((r) => setTimeout(r, 30));
  if (window.erro) throw Error(window.erro);
  await manda("/dados", JSON.stringify({ total: window.total, eventos: window.eventos, cortes: window.cortes,
    placa: window.placa }));
  const seq = await (await fetch("/seq")).json();
  if (seq === "medir") await manda("/medidas",
    JSON.stringify(Array.from({ length: window.total }, (_, f) => window.medir(f))));
  else for (const f of seq) await manda("/quadro/" + f, await window.frameBlob(f));
  await manda("/fim", "ok");
} catch (e) { await fetch("/falha", { method: "POST", body: String(e.stack || e) }); }
</script></body>"""


def cmd(*args: str) -> str:
    return subprocess.check_output(args, cwd="/mnt/c", stderr=subprocess.DEVNULL, text=True).strip()


def fechar_chrome(perfil: str) -> None:
    """O terminate só alcança o processo da WSL: fecha no Windows o Chrome deste perfil, e nenhum outro."""
    ps = (
        "Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | "
        f"Where-Object {{ $_.CommandLine -like '*{perfil}*' }} | "
        "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"
    )
    subprocess.run(
        ["/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe", "-NoProfile", "-Command", ps],
        cwd="/mnt/c", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=40, check=False,
    )  # fmt: skip


def livre_c() -> float:
    return shutil.disk_usage("/mnt/c").free / 2**30


def ram_windows() -> int:
    """MB de RAM livre no Windows: abaixo de 2,5 GB o render trava e faz o arquivo de paginação crescer."""
    consulta = "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1KB)"
    return int(
        cmd(
            "/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe",
            "-NoProfile",
            "-Command",
            consulta,
        )
    )


def limpar() -> None:
    for _ in range(15):  # o Windows solta os arquivos do perfil com atraso
        shutil.rmtree(PERFIS / "reduflacao-render-sessao", ignore_errors=True)
        if not (PERFIS / "reduflacao-render-sessao").exists():
            break
        time.sleep(1)
    if PERFIS.exists() and not any(PERFIS.iterdir()):
        PERFIS.rmdir()
    print("perfil apagado:", not (PERFIS / "reduflacao-render-sessao").exists())


def rodar(modo: str, alvo: str, pasta: Path) -> dict:
    pasta.mkdir(parents=True, exist_ok=True)
    estado: dict = {"feitos": 0, "falha": None, "dados": None, "t0": None, "faltam": 0}
    fim = threading.Event()

    def sequencia() -> list[int] | str:
        total = estado["dados"]["total"]
        if modo == "medir":
            return "medir"
        if modo == "quadros":
            return [min(total - 1, round(float(x) * FPS)) for x in alvo.split(",")]
        if modo == "trechos":
            pares = [tuple(map(int, x.split("-"))) for x in alvo.split(",")]
            return [f for a, b in pares for f in range(a, b + 1)]
        return [f for f in range(total) if not (pasta / f"{f:05d}.jpg").exists()][:BLOCO]

    class Trato(http.server.SimpleHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *_: object) -> None:
            pass

        def responder(self, corpo: bytes = b"", tipo: str = "text/plain") -> None:
            self.send_response(200)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)

        def do_GET(self) -> None:
            if self.path.startswith("/render-local"):
                html = (AQUI / "index.html").read_text().replace("</body>", PAGINA)
                self.responder(html.encode(), "text/html;charset=utf-8")
            elif self.path == "/seq":
                seq = sequencia()
                estado["faltam"], estado["t0"] = len(seq), time.monotonic()
                print(estado["faltam"], "quadros a desenhar", estado["dados"].get("placa"), flush=True)
                self.responder(json.dumps(seq).encode(), "application/json")
            else:
                super().do_GET()

        def do_POST(self) -> None:
            corpo = self.rfile.read(int(self.headers["Content-Length"]))
            if self.path == "/falha":
                estado["falha"] = corpo.decode()
                fim.set()
            elif self.path == "/dados":
                estado["dados"] = json.loads(corpo)
                (AQUI / "saida/eventos.json").write_bytes(corpo)
            elif self.path == "/medidas":
                (AQUI / alvo).write_bytes(corpo)
            elif self.path == "/fim":
                fim.set()
            elif corpo.startswith(b"\xff\xd8"):
                parcial = pasta / f"{int(self.path.split('/')[-1]):05d}.parcial"
                parcial.write_bytes(corpo)
                parcial.rename(parcial.with_suffix(".jpg"))
                estado["feitos"] += 1
                if estado["feitos"] % 60 == 0:
                    gasto = time.monotonic() - estado["t0"]
                    print(f"{estado['feitos']}/{estado['faltam']} em {gasto:.0f} s", flush=True)
            self.responder()

    with http.server.ThreadingHTTPServer(
        ("127.0.0.1", 0), functools.partial(Trato, directory=str(AQUI))
    ) as srv:
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        PERFIS.mkdir(exist_ok=True)
        perfil = str(PERFIS / "reduflacao-render-sessao")
        url = f"http://127.0.0.1:{srv.server_port}/render-local?escala={ESCALA}&amostras={AMOSTRAS}&{EXTRA}"
        nav = subprocess.Popen(
            [
                CHROME,
                "--user-data-dir=" + cmd("wslpath", "-w", perfil),
                "--headless=new",
                "--disable-background-networking",
                "--disable-renderer-backgrounding",
                "--no-first-run",
                "--use-angle=d3d11",
                url,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            ultimo, marca = -1, time.monotonic()
            while not fim.wait(2):
                if livre_c() < MINIMO_DURANTE:
                    raise SystemExit(f"parei: C: com {livre_c():.1f} GB livres")
                if estado["feitos"] != ultimo:
                    ultimo, marca = estado["feitos"], time.monotonic()
                elif time.monotonic() - marca > 150:
                    raise SystemExit(f"parou depois de {ultimo} quadros")
        finally:
            nav.terminate()
            fechar_chrome(Path(perfil).name)
            srv.shutdown()
    if estado["falha"]:
        raise SystemExit(estado["falha"])
    gasto = round(time.monotonic() - estado["t0"], 1)
    medida = {
        "quadros": estado["feitos"],
        "render_s": gasto,
        "s_por_quadro": round(gasto / max(1, estado["feitos"]), 3),
        "placa": estado["dados"].get("placa"),
    }
    print(medida, flush=True)
    return medida


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit("interrompido"))  # passa pelo finally e fecha o Chrome
    modo = sys.argv[1]
    if modo == "limpar":
        sys.exit(limpar())
    if livre_c() < MINIMO_INICIO:
        sys.exit(f"não comecei: C: com {livre_c():.1f} GB livres, preciso de {MINIMO_INICIO:.0f}")
    if (ram := ram_windows()) < MINIMO_RAM:
        sys.exit(f"não comecei: Windows com {ram} MB de RAM livre, preciso de {MINIMO_RAM}")
    alvo = sys.argv[2]
    nome = sys.argv[3] if len(sys.argv) > 3 else alvo
    (AQUI / "saida").mkdir(exist_ok=True)
    if modo == "medir":
        rodar(modo, alvo, TMP)
    else:
        medida = rodar(modo, alvo, TMP / nome)
        if modo != "quadros":
            with (AQUI / "saida/render.jsonl").open("a") as f:
                f.write(json.dumps({"nome": nome, "modo": modo, **medida}) + "\n")
