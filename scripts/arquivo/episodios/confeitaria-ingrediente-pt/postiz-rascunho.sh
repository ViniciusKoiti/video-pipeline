#!/usr/bin/env bash
# Rascunho no Postiz para o reel confeitaria-ingrediente-pt (conta @bolo.mei). Rode de dentro de ~/projetos/auto-play.
# 1) sobe o vídeo para a biblioteca do Postiz; 2) cria o post como RASCUNHO (type draft): nada é publicado.
# Para publicar depois: no Postiz, mude o rascunho para agendado, ou `postiz posts:status <id>`.
set -euo pipefail
set -a; . <(grep -E '^POSTIZ_API_(KEY|URL)=' .env); set +a
CANAL=cmv8sd4p10003l286u1vmu69d   # MEI | Faz bolo (@bolo.mei), instagram-standalone
VIDEO=/home/viniciusk/projetos/auto-play/data/episodes/confeitaria-ingrediente-pt/renders/final.mp4
echo "subindo o vídeo..."
UP=$(postiz upload "$VIDEO")
echo "$UP"
URL=$(printf '%s' "$UP" | grep -oE 'https?://[^" ]+' | head -1)
[ -n "$URL" ] || { echo "não achei a URL do upload na resposta acima"; exit 1; }
LEGENDA='Meia lata de leite condensado custa quanto? A lata de 395 g estava por R$ 18,44 numa loja online em 14/10/2026. A conta: preço dividido pelo peso, vezes o que a receita usa. Meia lata, pela receita, são 195 g: R$ 9,10. Só o leite condensado; o resto da receita vem na próxima conta. Salva pra conferir na próxima encomenda. E você, faz essa conta de cabeça, no caderno ou na planilha?
Fontes: preço na loja online do Carrefour (lojista parceiro, 14/10/2026); meia lata = 195 g na receita de docinho de Leite Ninho (Receitas Nestlé); a fórmula no artigo "Como calcular o custo variável dos produtos de confeitaria", de Gabrieli Celiberti (Comunidade Sebrae/PR, 2020).'
postiz posts:create -t draft -i "$CANAL" -s "$(date -u -d 'tomorrow 15:00' +%Y-%m-%dT%H:%M:%SZ)" \
  --settings '{"post_type":"post"}' -m "$URL" -c "$LEGENDA"
