#!/bin/bash
# Renderiza os quatro planos do Short em sequência (um render por vez). Retomável: pula quadro já pronto.
cd "$(dirname "$0")/.."
B=~/.local/opt/blender-4.5.17-linux-x64/blender
for p in f1 f2 f3 f4; do
  date +"%s inicio $p" >> short/render.tempos
  "$B" -b --python cena_corpo.py -- --plano short/plano-$p.json --escala 100 --amostras 6 --saida short/quadros/$p > short/render-$p.log 2>&1
  date +"%s fim $p" >> short/render.tempos
done
echo pronto >> short/render.tempos
