#!/bin/bash
# Renderiza os três planos do Short em sequência (um render por vez).
cd "$(dirname "$0")"
B=~/.local/opt/blender-4.5.17-linux-x64/blender
for p in a b c; do
  date +"%s inicio $p" >> render-short.tempos
  "$B" -b --python cena_corpo.py -- --plano short-plano-$p.json --escala 100 --saida quadros-short/$p > render-short-$p.log 2>&1
  date +"%s fim $p" >> render-short.tempos
done
echo pronto >> render-short.tempos
