#!/usr/bin/env bash
# Renderiza os lotes do inferior-aos-outros no kit, um por vez, na ordem do vídeo (MP4 mudo por lote).
# Grava em renders.txt "<lote> <mp4>" para o emendar.py. Kit: o worktree ~/projetos/motion-kit-lineart (branch
# feat/line-art-palco, o palco de traço `line_stage`). Duas abas do Chrome e prioridade baixa: a máquina é limitada.
set -u
K="$(cd "$(dirname "$0")" && pwd)"
cd ~/projetos/motion-kit-lineart || exit 1
# Guarda os renders dos lotes que não entram nesta rodada (LOTES="bloco1 fecho" refaz só esses dois).
touch "$K/renders.txt"
grep -v "^kit " "$K/renders.txt" > "$K/renders.tmp" || true
echo "kit $(git rev-parse --short HEAD) $(git status --porcelain | wc -l | tr -d ' ') arquivos sem commit" > "$K/renders.txt"
for l in ${LOTES:-abertura bloco1 bloco2 bloco3 bloco4 fecho}; do
  echo "$(date +%H:%M:%S) render $l"
  out=$(MOTION_VIDEO_CHROME_CONCURRENCY=2 MOTION_VIDEO_PROJECT="$K" nice -n 10 npm run --silent video -- render --content="lotes/$l/content.json" 2>&1)
  dir=$(printf '%s' "$out" | python3 -c "import sys,json; r=sys.stdin.read(); d=json.loads(r[r.find('{'):]); print(d.get('directory','') if d.get('success') else '')" 2>/dev/null)
  mp4=$(ls "$dir"/*.mp4 2>/dev/null | head -1)
  if [ -z "$mp4" ]; then echo "FALHOU $l"; printf '%s\n' "$out" | tail -20; exit 1; fi
  grep -v "^$l " "$K/renders.tmp" > "$K/renders.tmp2"; mv "$K/renders.tmp2" "$K/renders.tmp"
  echo "$l $mp4" >> "$K/renders.tmp"
  echo "$(date +%H:%M:%S) ok $l -> $mp4"
done
cat "$K/renders.tmp" >> "$K/renders.txt"; rm -f "$K/renders.tmp"
echo "fim"
