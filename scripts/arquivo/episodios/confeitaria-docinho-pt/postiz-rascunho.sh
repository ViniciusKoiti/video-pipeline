#!/usr/bin/env bash
# Rascunho no Postiz para o reel confeitaria-docinho-pt (conta @bolo.mei). Rode de dentro de ~/projetos/auto-play.
# 1) sobe o vídeo para a biblioteca do Postiz; 2) cria o post como RASCUNHO (type draft): nada é publicado.
# Para publicar depois: no Postiz, mude o rascunho para agendado, ou `postiz posts:status <id>`.
set -euo pipefail
set -a; . <(grep -E '^POSTIZ_API_(KEY|URL)=' .env); set +a
CANAL=cmv8sd4p10003l286u1vmu69d   # MEI | Faz bolo (@bolo.mei), instagram-standalone
VIDEO=/home/viniciusk/projetos/auto-play/data/episodes/confeitaria-docinho-pt/renders/final.mp4
echo "subindo o vídeo..."
UP=$(postiz upload "$VIDEO")
echo "$UP"
URL=$(printf '%s' "$UP" | grep -oE 'https?://[^" ]+' | head -1)
[ -n "$URL" ] || { echo "não achei a URL do upload na resposta acima"; exit 1; }
LEGENDA='Você sabe quanto custa um docinho? Pela página da receita de docinho de leite em pó, a receita custa R$ 18,00 e rende 30 docinhos de 12 g: uns R$ 0,60 cada. Mas a mesma massa vira 45 docinhos de 8 g, ou só 18 de 20 g, e aí o docinho sai por R$ 1,00. A conta é custo da receita ÷ quantos saíram. Entram ingredientes e forminhas; a mão de obra fica fora (a página estima 100 docinhos por hora). Salva pra conferir na próxima encomenda. E você, já contou quantos saem da sua receita?
Fontes: Receitas Nestlé, "Docinho de Leite NINHO" (rendimento e estimativa de custo, valores referenciais para 2026); Gabrieli Celiberti, "Como calcular o custo variável dos produtos de confeitaria" (Comunidade Sebrae/PR, 2020); Sebrae/RN, "Como calcular o preço do seu produto em 2026".'
postiz posts:create -t draft -i "$CANAL" -s "$(date -u -d 'tomorrow 15:00' +%Y-%m-%dT%H:%M:%SZ)" \
  --settings '{"post_type":"post"}' -m "$URL" -c "$LEGENDA"
