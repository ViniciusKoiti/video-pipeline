"""Render por GPU local do Windows na WSL. Chromium lê a cena e entrega JPEG ao ffmpeg por loopback."""

import argparse
import functools
import http.server
import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
FPS = 24
RITMO = json.loads((HERE / "ritmo.json").read_text())
TOTAL = RITMO["quadros"]
SAIDA = HERE / "saida" / os.environ.get("VERSAO", "t169")
LISTA = (
    json.loads(Path(os.environ["LISTA"]).read_text()) if os.environ.get("LISTA") else None
)  # quadros pedidos, em ordem
CHROME = "/mnt/c/Program Files/Google/Chrome/Application/chrome.exe"


def render(start, stop, samples, scale):
    root = SAIDA
    root.mkdir(parents=True, exist_ok=True)
    (root / "quadros").mkdir(exist_ok=True)
    seq = samples or (LISTA if LISTA else list(range(start, stop)))
    video = None
    output = root / os.environ.get("SAIDA_MP4", f"imagem-{start:04d}-{stop:04d}.mp4")
    if not samples:
        video = subprocess.Popen(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-framerate",
                str(FPS),
                "-f",
                "image2pipe",
                "-c:v",
                "mjpeg",
                "-i",
                "pipe:0",
                "-c:v",
                "libx264",
                "-threads",
                "4",
                "-preset",
                "veryfast",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                str(output.with_suffix(".tmp.mp4")),
            ],
            stdin=subprocess.PIPE,
        )
    done = threading.Event()
    count = [0]
    fault = []
    tick = time.monotonic()

    class Handler(http.server.SimpleHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *_):
            pass

        def do_GET(self):
            if self.path.startswith("/render-local"):
                html = (
                    (HERE / "index.html")
                    .read_text()
                    .replace(
                        "</body>",
                        """<script type="module">
                try {
                while(!window.pronto && !window.erro) await new Promise(r=>setTimeout(r,30));
                if(window.erro) throw Error(window.erro);
                for(let f of SEQ) {
                  let b=await window.frameBlob(f),sent=false;
                  for(let retry=0;retry<8&&!sent;retry++){
                   try{let r=await fetch('/quadro/'+f,{method:'POST',body:b});sent=r.ok}catch(e){}
                   if(!sent)await new Promise(r=>setTimeout(r,100*(retry+1)))
                  }
                  if(!sent)throw Error('falha ao salvar quadro '+f)
                }
                }catch(e){await fetch('/falha',{method:'POST',body:String(e.stack||e)})}
                </script></body>""".replace("SEQ", json.dumps(seq)),
                    )
                )
                self.send_response(200)
                self.send_header("Content-Type", "text/html;charset=utf-8")
                self.send_header("Content-Length", str(len(html.encode())))
                self.end_headers()
                self.wfile.write(html.encode())
            else:
                super().do_GET()

        def do_POST(self):
            data = self.rfile.read(int(self.headers["Content-Length"]))
            try:
                if self.path == "/falha":
                    raise RuntimeError(data.decode())
                if count[0] and self.path == f"/quadro/{seq[count[0] - 1]}":
                    self.send_response(200)
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                n = seq[count[0]]
                if self.path != f"/quadro/{n}" or not data.startswith(b"\xff\xd8"):
                    raise ValueError("quadro inválido")
                if video:
                    video.stdin.write(data)
                else:
                    (root / "quadros" / f"{n:04d}.jpg").write_bytes(data)
                count[0] += 1
                if count[0] % 120 == 0 or count[0] == 1:
                    print(count[0], len(seq), round(time.monotonic() - tick, 1), flush=True)
                self.send_response(200)
                self.send_header("Content-Length", "0")
                self.end_headers()
            except Exception as e:
                fault.append(str(e))
                self.send_error(500)
            if count[0] == len(seq) or fault:
                done.set()

    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=HERE)) as srv:
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        port = srv.server_port
        windows_temp = subprocess.check_output(
            ["/mnt/c/Windows/System32/cmd.exe", "/d", "/c", "echo %TEMP%"],
            cwd="/mnt/c",
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        temp_root = subprocess.check_output(["wslpath", "-u", windows_temp], text=True).strip()
        profile = tempfile.mkdtemp(prefix="top4-americanas169-", dir=temp_root)
        win_profile = subprocess.check_output(["wslpath", "-w", profile], text=True).strip()
        print("Chromium local", port, flush=True)
        browser = subprocess.Popen(
            [
                CHROME,
                "--user-data-dir=" + win_profile,
                "--headless=new",
                "--disable-background-networking",
                "--disable-renderer-backgrounding",
                "--no-first-run",
                "--use-angle=d3d11",
                f"http://127.0.0.1:{port}/render-local?scale={scale}&mw={os.environ.get('MW', '1.9')}",
            ],
            stdout=subprocess.DEVNULL,
        )
        try:
            last, stamp = -1, time.monotonic()
            while not done.wait(50):
                if count[0] != last:
                    last, stamp = count[0], time.monotonic()
                elif time.monotonic() - stamp > 60:
                    raise RuntimeError("Render parou em " + str(last))
        finally:
            browser.terminate()
            srv.shutdown()
            shutil.rmtree(profile, ignore_errors=True)
            if video:
                video.stdin.close()
                status = video.wait()
    if fault or count[0] != len(seq):
        raise RuntimeError(fault)
    if video:
        if status:
            raise RuntimeError("Falha no encoder")
        os.replace(output.with_suffix(".tmp.mp4"), output)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--stop", type=int, default=TOTAL)
    p.add_argument("--samples")
    p.add_argument("--scale", type=float, default=1)
    a = p.parse_args()
    assert 0 <= a.start < a.stop <= TOTAL
    render(
        a.start, a.stop, [round(float(x) * FPS) for x in a.samples.split(",")] if a.samples else [], a.scale
    )
