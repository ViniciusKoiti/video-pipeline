#!/usr/bin/env bash
# Refação de 42 e 45 (conferência de 2026-11-15): espera a rodada 9 acabar, pausa 5 min e gera.
while pgrep -f fila-rodada9.sh >/dev/null; do sleep 30; done
echo "rodada 9 terminou $(date +%H:%M:%S); pausa 5 min"
sleep 300
bash /home/viniciusk/projetos/auto-play/data/episodes/idade-media-ter-20-anos/imagens-ia/geracao/rodada.sh /home/viniciusk/projetos/auto-play/data/episodes/idade-media-ter-20-anos/imagens-ia/geracao/pedidos-8-refazer.json /home/viniciusk/projetos/auto-play/data/episodes/idade-media-ter-20-anos/imagens-ia 2
