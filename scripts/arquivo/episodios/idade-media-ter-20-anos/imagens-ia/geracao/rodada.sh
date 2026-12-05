#!/usr/bin/env bash
# Fila do imagens_navegador.py para este episódio (sessão de 2026-11-15).
# Uso: rodada.sh <pedidos.json> <saida> <teto> [<pedidos.json> <saida> <teto> ...]
# Cada trio é um bloco (90 s entre pedidos); 5 min de pausa entre blocos. Antes de cada bloco espera a carga média
# de 1 min ficar abaixo de 10 (12 processadores): máquina sobrecarregada faz o Gemini estourar o tempo. Erro do
# script: espera 2 min e tenta o bloco mais uma vez; segundo erro para tudo (login, captcha ou limite também param).
cd /home/viniciusk/projetos/auto-play || exit 1
G=scripts/provisorio/imagens_navegador.py
esperar_maquina() {
  for _ in $(seq 1 90); do
    carga=$(cut -d' ' -f1 /proc/loadavg)
    awk -v c="$carga" 'BEGIN { exit !(c < 10) }' && return 0
    echo "carga $carga; esperando $(date +%H:%M:%S)"
    sleep 60
  done
  echo "máquina ocupada por 90 min; parado $(date +%H:%M:%S)"
  exit 1
}
primeiro=1
while [ $# -ge 3 ]; do
  pedidos=$1 saida=$2 teto=$3
  shift 3
  [ $primeiro -eq 1 ] || { echo "pausa 5 min $(date +%H:%M:%S)"; sleep 300; }
  primeiro=0
  esperar_maquina
  echo "bloco $pedidos (teto $teto) $(date +%H:%M:%S)"
  if ! .venv/bin/python $G gerar "$pedidos" --saida "$saida" --site gemini --teto "$teto" --intervalo 90; then
    echo "erro no bloco; nova tentativa em 2 min $(date +%H:%M:%S)"
    sleep 120
    esperar_maquina
    if ! .venv/bin/python $G gerar "$pedidos" --saida "$saida" --site gemini --teto "$teto" --intervalo 90; then
      echo "segundo erro; parado $(date +%H:%M:%S)"
      exit 1
    fi
  fi
done
echo "fim $(date +%H:%M:%S)"
