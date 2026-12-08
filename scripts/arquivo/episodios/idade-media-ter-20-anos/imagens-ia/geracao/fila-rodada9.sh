#!/usr/bin/env bash
# Refação de 24, 25, 33 e 36 (conferência de 2026-11-15): espera a rodada 8 acabar, pausa 5 min e gera.
while pgrep -f fila-rodada8.sh >/dev/null; do sleep 30; done
echo "rodada 8 terminou $(date +%H:%M:%S); pausa 5 min"
sleep 300
bash /home/viniciusk/projetos/auto-play/data/episodes/idade-media-ter-20-anos/imagens-ia/geracao/rodada.sh /home/viniciusk/projetos/auto-play/data/episodes/idade-media-ter-20-anos/imagens-ia/geracao/pedidos-7-refazer.json /home/viniciusk/projetos/auto-play/data/episodes/idade-media-ter-20-anos/imagens-ia 4
