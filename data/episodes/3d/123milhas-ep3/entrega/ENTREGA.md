# Ep. 3 (123 Milhas): entrega

Status: pronto para revisão do dono, em duas proporções. Sem push e sem PR.

Vídeo vertical (9:16) do item 25: `final-9x16-v2.mp4` (episódio raiz). Esta é a versão de referência para Shorts.

Postiz (estado no registro, não alterado nesta entrega): o YouTube privado (Cena e Economia, 21/12 08h) e o Reel de Instagram (Cena e Economia, 24/12 12h) estão agendados; os ids ficam no registro local com o arquivo anterior `final-9x16.mp4` e `final-9x16-sem-trilha.mp4`. A versão v2 ainda não foi enviada ao Postiz; ela é byte a byte igual ao `final-9x16.mp4`, no vídeo.

## Arquivos
- Vídeo 9:16 de referência: `final-9x16-v2.mp4` (raiz do episódio). 1080×1920, H.264, 152,000 s, AAC 256 kbps estéreo, −14,0 LUFS, pico −1,7 dBFS. sha256 `c6c5620f…3380db`. Vídeo mudo gerado por `renderizar916.py` em `data/cache/ep3/render/video916-v2-mudo.mp4` (md5 igual ao `video916-mudo.mp4` anterior); áudio = `audio/mix.lim.wav` (`mixar.py` com a trilha).
- Outros finais na raiz: `final-9x16.mp4` (enviado ao Postiz, sha256 `9fe34f11…e5b1`), `final-9x16-sem-trilha.mp4` (Reel de Instagram, sem a trilha da Biblioteca de Áudio do YouTube, `mixar_sem_trilha.py`) e `final-16x9.mp4` (16:9, mantido).
- `entrega/video-final.mp4` é antigo (9:16 de 20/12, anterior à correção de legendas e ao zoom dos closes). Não usar.
- Prévia dos primeiros 15 s do bloco 1 (pedido do coordenador): `entrega/previa-bloco1-15s.mp4`. Mesmo visual e mesma mistura do final. Antiga, anterior à v2.
- Legendas: `entrega/legendas.srt` (104 cues, tempo de palavra pelo ASR). Números em algarismos; conferidas contra `legendas.json`: R$ 2,3 bilhões, 700 mil, dia 18, 11 dias depois, 10%.
- Título(s), descrição, hashtags e nota de blindagem: `entrega/descricao.txt`.
- Fontes: `entrega/fontes.md`. Alterações factuais: `entrega/alteracoes-factuais.md`. Licenças: `entrega/licencas.md`.
- Projeto editável: `roteiro.tsv`, `montar_voz.py`, `cenas.py`, `aeroporto.py`, `estudio.py`, `edicao.py`, `renderizar.py`, `mixar.py`, `gerar_elenco.py` e `arte/*.blend|npz` (elenco MPFB).

## Elenco
MakeHuman/MPFB de fato: vendedor (blazer azul), confeiteiro (jaleco claro e touca) e viajante (fila). Gerado por Blender 4.5.17 com a extensão MPFB, a partir de peças do pacote de sistema. As peças da fila são repetidas com variação de cor e pose (instâncias). O gerador do commit 181203a não foi necessário.

## Tempos e gasto medidos
- Voz: 25 chamadas Azure Speech (voz Caio, plano F0 gratuito) = US$ 0. Chave lida do `.env` do checkout principal pelo `VP_SETTINGS_ROOT`, sem cópia.
- Transcrição para alinhamento das legendas: faster-whisper small, CPU, cerca de 20 min.
- Prévia 0–15 s em 1080×1920: cerca de 3,6 min.
- Render completo 0–152 s em 1080×1920: cerca de 17 min. Um primeiro render falhou no quadro de 15,0 s (plano sem entrada no mapa); corrigido e refeito.
- Efeitos e mistura: earshot local, sem custo; mistura em duas passagens.
- Medição final do áudio (ebur128): −14,0 LUFS integrados, pico −1,4 dBFS, LRA 2,7 LU.

## Decisões que o dono deve conferir
1. Texto: partes do briefing foram mantidas e outras reescritas para os fatos (ver `alteracoes-factuais.md`). O bloco 1 agora abre com "700 mil credores" e a dívida de R$ 2,3 bilhões, não com "compraram a viagem".
2. Ritmo da voz: o texto não cabe nos tempos fixos sem acelerar. A aceleração por bloco ficou em 1,08× (bloco 2), 1,14× (bloco 4), 1,15× (bloco 1), 1,18× (bloco 3) e 1,24× (bloco 5). É audível. A alternativa seria alongar o vídeo para cerca de 2:50 ou enxugar mais o texto. Não foi feita.
3. HUD numérico removido. As porcentagens do briefing (100%, 20%, 75%, 70%, 15%) eram invenções, e "CAIXA −R$ 2,3 BI" confundia dívida com caixa. Não há HUD; as informações estão nas cartelas.
4. Exemplos hipotéticos (R$ 500, R$ 1.200, confeiteiro, "se cada conta dependia de gente nova") estão identificados na tela e na narração.
5. "Amanhã, no episódio quatro" e "10% ao mês" foram mantidos como briefing. Dependem do calendário de publicação: só fazem sentido se o episódio 4 sair no dia seguinte, e o 4 ainda não foi produzido.
6. Trilha: base sintética de 110/165/220 Hz muito baixa, e efeitos gerados (earshot). Não foi usada a Biblioteca de Áudio do YouTube, que pode ser trocada se o dono preferir.
7. Vidiq: a ferramenta de preparo foi usada para a narração, mas a conta tem dois canais e não recebi o channelId, então não carreguei contexto de canal.

## Pendências reais
- Fontes primárias não lidas diretamente: autos do TJMG, relatórios do administrador judicial, documentos da Senacon e do Procon-SP, e o comunicado original de 18/08/2023. A checagem foi feita com reportagens e notícias do TJMG. Antes de publicar, conferir os autos e o relatório do administrador.
- Estado atual não verificado: denúncia do MP-MG (aceita em dezembro de 2024), processo da Senacon e recuperação judicial.
- Visual: o letreiro CANCELADO fica parcialmente encoberto pelas barras da grade em alguns quadros; o avião de papel do bloco 1 é pequeno.
- Voz sintética: a descrição informa. No Studio, marcar manualmente como conteúdo com voz sintética.
- Gate 4 e publicação: pendentes do dono. Nada foi publicado, agendado, enviado ao Postiz nem commitado.
