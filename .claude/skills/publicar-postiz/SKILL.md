---
name: publicar-postiz
description: Publicar ou agendar um vídeo pelo `vp postiz` (YouTube, Instagram, LinkedIn). Use quando o dono pedir para subir, agendar ou publicar, para montar o post.json ou o pacote, ou para conferir se um post saiu.
argument-hint: "<video.mp4 ou post.json>"
---

# Publicar pelo Postiz

Comandos: `.venv/bin/vp postiz <cmd>` (`--help` em cada um). Regra: ADR 025. Configuração e erros: `docs/postiz.md`.

## Travas

- **Autorização:** o `schedule` só roda com o "pode" explícito do dono, nesta sessão, para aquele vídeo, rede e
  visibilidade. Um "pode" não vale para outro vídeo, outra rede, outra data nem para tornar público.
- **Falha, timeout ou `ERROR`:** não provam que não saiu. Consulte a fila (`posts`) e, no YouTube, peça ao dono
  para olhar o Studio. Só se reenvia depois disso, com novo "pode".
- **Gates:** `vp approve` e `reject` são do dono.
- **`data/publicacoes/registro.jsonl` (mais de 1 MB):** busque com Grep (nome do arquivo, id da mídia, canal,
  data) em vez de abrir inteiro. Só o `vp` escreve nele. Em worktree ele é a cópia do branch: a fila do Postiz é
  que mostra o que está agendado.

## Passos

1. **Canal e fila.** `integrations` dá o id e o `disabled` de cada canal; os ids mudam, então confira sempre.
   `posts --start <ISO> --end <ISO>` (com fuso) na semana do horário pretendido. Pronto: canal ativo da rede
   certa e nenhum post do mesmo vídeo na fila.
2. **Upload.** Antes, `sha256sum <video>` e Grep do hash no registro: se já houve envio, reuse o `id` e o `path`.
   Senão, `upload <video>`. Pronto: `id` e `path` em mãos.
3. **`post.json`**, um por vídeo e rede, na pasta do vídeo:

   ```json
   {"type": "schedule", "date": "2026-12-30T12:00:00-03:00", "shortLink": false, "tags": [],
    "posts": [{"integration": {"id": "ID_DO_CANAL"},
      "value": [{"content": "LEGENDA", "image": [{"id": "ID_DA_MIDIA", "path": "URL_DA_MIDIA"}]}],
      "settings": {}}]}
   ```

   `settings` por rede (outros campos: `settings ID_DO_CANAL`):

   | Rede | `settings` |
   |---|---|
   | YouTube | `{"__type":"youtube","title":"TÍTULO","type":"private","selfDeclaredMadeForKids":"no","tags":[{"value":"x","label":"x"}]}` |
   | Instagram | `{"__type":"instagram-standalone","post_type":"post"}` |
   | LinkedIn | `{"__type":"linkedin"}` |

   YouTube: `type` é a visibilidade (`private`, `unlisted`, `public`); sem pedido do dono, `private`. Instagram e
   LinkedIn saem públicos no horário. Legenda com o aviso de voz e imagem sintéticas. Título, descrição e tags de
   um longo vêm da skill `vp-metadados-youtube`.
4. **Pacote.** `pacote post.json`, com `--episode <id>` quando o vídeo tem gate 4 (Short com idioma:
   `<id>-<idioma>`; a pasta de gate nasce de `vp short gate`). Mostre ao dono o quê, evidência, riscos, como
   desfazer e recomendação. Pronto: recomendação "agendar".
5. **Dúvida cega.** Agente `duvida-cega`, recebendo só o caminho do `post.json`. Salve o JSON que ele devolve em
   `parecer.json` e grave: `duvida post.json parecer.json`. Mostre o parecer. "Não segue": resolva e volte ao 4.
6. **Agendar.** Com o "pode": `.venv/bin/vp postiz schedule post.json`, escrito assim, um por comando, para a
   regra `ask` do `.claude/settings.json` pedir o clique dele. Mudou o JSON depois do pacote? Volte ao 4.
   Pronto: `posts` mostra o id em `QUEUE`.
7. **Métricas** (YouTube e Instagram). `vp metricas iniciar <id> --platform <rede> --format <formato>
   --hypothesis "..."` puxa data, canal e post do registro; `metrics.json` nunca à mão.
8. **Depois do horário.** `posts` na janela e leia o `state`. `ERROR`: trava acima.

Para desfazer antes do horário, o dono apaga o post no Postiz (o `vp` não apaga). Depois, só apagando na rede.

## À mão no YouTube Studio (a API não faz)

Entregue como lista ao dono:

- conferir que o vídeo saiu e terminou o processamento e as verificações;
- marcar "conteúdo alterado ou sintético" (voz sintética ou clonada, imagem gerada);
- fixar o primeiro comentário;
- mudar a visibilidade, quando ele decidir.

No longo, a lista completa é a seção "No YouTube Studio" do `publicacao.md`.
