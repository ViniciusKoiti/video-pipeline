#!/usr/bin/env bash
# Renderiza os lotes do ser-bom-custa-caro no kit, um por vez, na ordem do vídeo (MP4 mudo por lote).
# Grava em renders.txt "<lote> <mp4>" para o emendar.py. Kit: ~/projetos/motion-kit (main 40525ec, kit 0.29.0 /
# motion-video 0.23.0, em 2026-11-24: as peças P14–P22 no lugar dos planos B).
set -u
K="$(cd "$(dirname "$0")" && pwd)"
cd ~/projetos/motion-kit || exit 1
echo "kit $(git rev-parse --short HEAD)" > "$K/renders.txt"
for l in abertura bloco1 retomada livro painel virada fecho; do
  echo "$(date +%H:%M:%S) render $l"
  out=$(MOTION_VIDEO_PROJECT="$K" npm run --silent video -- render --content="lotes/$l/content.json" 2>&1)
  dir=$(printf '%s' "$out" | python3 -c "import sys,json; r=sys.stdin.read(); d=json.loads(r[r.find('{'):]); print(d.get('directory','') if d.get('success') else '')" 2>/dev/null)
  mp4=$(ls "$dir"/*.mp4 2>/dev/null | head -1)
  if [ -z "$mp4" ]; then echo "FALHOU $l"; printf '%s\n' "$out" | tail -20; exit 1; fi
  echo "$l $mp4" >> "$K/renders.txt"
  echo "$(date +%H:%M:%S) ok $l -> $mp4"
done
echo "fim"
