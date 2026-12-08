#!/usr/bin/env bash
# Retomada de 2026-11-15 03:20: espera o Chrome na porta 9222 (até 60 min) e roda o que falta.
echo "esperando o Chrome na porta 9222 $(date +%H:%M:%S)"
for _ in $(seq 1 120); do curl -s -m 3 http://127.0.0.1:9222/json/version >/dev/null && break; sleep 30; done
curl -s -m 3 http://127.0.0.1:9222/json/version >/dev/null || { echo "Chrome não abriu em 60 min; parado $(date +%H:%M:%S)"; exit 1; }
echo "Chrome aberto $(date +%H:%M:%S)"
bash /home/viniciusk/projetos/auto-play/data/episodes/idade-media-ter-20-anos/imagens-ia/geracao/rodada.sh /home/viniciusk/projetos/auto-play/data/episodes/idade-media-ter-20-anos/imagens-ia/geracao/pedidos-4-cenas.json /home/viniciusk/projetos/auto-play/data/episodes/idade-media-ter-20-anos/imagens-ia 7 /home/viniciusk/projetos/auto-play/data/episodes/idade-media-ter-20-anos/imagens-ia/geracao/pedidos-4-cenas.json /home/viniciusk/projetos/auto-play/data/episodes/idade-media-ter-20-anos/imagens-ia 3 /home/viniciusk/projetos/auto-play/data/episodes/idade-media-ter-20-anos/imagens-ia/geracao/pedidos-6-refazer.json /home/viniciusk/projetos/auto-play/data/episodes/idade-media-ter-20-anos/imagens-ia 2 /home/viniciusk/projetos/auto-play/data/episodes/idade-media-ter-20-anos/imagens-ia/geracao/pedidos-5-reservas.json /home/viniciusk/projetos/auto-play/data/episodes/idade-media-ter-20-anos/imagens-ia 3
