# Storyboard: rodizio-loop-pt (teste do roteiro de 28 s com loop)

Segundo Short do rodízio no Cena e Economia. Roteiro, telas e ajustes vieram prontos de uma ferramenta de análise
colada pelo dono em 2026-12-13, como crítica do `rodizio-short-pt` (v2b, 43,5 s). O dono decidiu usar o roteiro
**como está**, como teste: "deixe ele comandar o direcionamento". Os prompts do `roteirista-shorts` e da skill
`roteiro-como-lucra` serão revistos depois, à luz deste teste.

**Título provisório:** a decidir pelo dono (ver `post.md`).
**Duração alvo:** 26 a 30 s. **Loop:** a última fala ("…mas o seu apetite não, é por isso") corta seco para o quadro 0
("que o garçom NUNCA traz a picanha primeiro no rodízio."). Na volta, a frase fecha: "é por isso que o garçom NUNCA traz…".

**Emenda do dono (13/12, depois da v1):** a emenda original ("…e é exatamente" + "por que o garçom…") não fechava a
frase. O dono escolheu "é por isso" no fim e "que o garçom…" na abertura, que deixa de ser pergunta. v1 (28,1 s) ficou
como registro; a v2 (28,6 s) leva a emenda.

## Exceções do dono a `docs/forma-do-short.md` e à skill `roteiro-como-lucra` (2026-12-13)

O risco foi apontado uma vez na conversa e o dono decidiu seguir. Cada exceção vale só para este teste.

| Regra | O que este Short faz | Motivo do dono |
|---|---|---|
| Afirmação sem fonte vira hipótese ("imagina que", "tende") | o roteiro afirma: "o garçom NUNCA traz a picanha primeiro", "o lucro zerava em minutos", "Por isso existe a engenharia de cardápio: primeiro passam os cortes mais baratos", "fecham a conta com folga". Nenhuma dessas tem fonte em `../rodizio-short-pt/fontes.md`; a página da engenharia de cardápio trata de classificar pratos, não da ordem dos espetos | teste do roteiro da ferramenta, sem mudar o texto |
| Item 7: ressalva no rodapé ou na pergunta | a faixa "EXEMPLO ILUSTRATIVO" sai do vídeo; a ressalva fica só na descrição | primeiros 3 s limpos (a faixa ficava no topo, colada ao medidor) |
| Item 8 e ADR 028: pergunta falada no fim | sem pedido falado; a pergunta vai ao comentário fixado | o fim corta para o começo (loop) |

## Elementos fixos

- **Medidor "LUCRO"** no alto, sem número (era "SOBRA"): cai ao vermelho no gancho, pisca vazio na f2, sobe ao
  amarelo na f3, ao verde na f4 e enche 100% na f5.
- Sem faixa de ressalva no vídeo.
- Legenda em blocos de até 3 palavras, palavra falada em amarelo, acima de y=1420 (forma, itens 5 e 6).
- Câmera: troca de enquadramento a cada 2 a 3 s; nenhum plano parado por mais de 4 s.
- Mesmo salão, mesmas figuras do Kenney (CC0) e mesmo espeto do `rodizio-short-pt`.

## Tabela

| # | tempo | fala | tela | medidor | objetivo |
|---|---|---|---|---|---|
| f1 | 0:00–0:03 | "que o garçom NUNCA traz a picanha primeiro no rodízio." (era "…por que o garçom NUNCA…?") | close no garçom desviando o espeto de picanha da mesa | cai ao vermelho | quebra de padrão e curiosidade imediata |
| f2 | 0:03–0:08 | "Se a casa liberasse carne nobre logo de cara, o lucro zerava em minutos." | garçom servindo carne cara sem parar; o prato enche de nobre | pisca quase vazio no vermelho | o conflito rápido, sem "imagina que" |
| f3 | 0:08–0:14 | "Por isso existe a engenharia de cardápio: primeiro passam os cortes mais baratos pra encher o seu prato." | visão de cima das mesas 1, 2, 3, 4 servidas com o barato → corte rápido para o prato enchendo e o selo CHEIO! | sobe ao amarelo | corte a cada 2–3 s |
| f4 | 0:14–0:19 | "Quando a picanha finalmente chega, você já tá quase sem espaço — e come muito menos." | garçom passa rápido com uma fatia pequena de picanha | avança ao verde | paga a promessa do gancho |
| f5 | 0:19–0:24 | "E o golpe final vem fora do preço fixo: bebida e sobremesa fecham a conta com folga." | garrafa e bolo caem na mesa, com zoom curto e rápido | enche 100% verde | virada visual no fim |
| f6 | 0:24–0:28 | "No rodízio o preço é fixo mas o seu apetite não, é por isso" (era "…— e é exatamente…") | texto grande "PREÇO FIXO. APETITE NÃO." → corte seco para o quadro 0 | verde | loop |

## Voz (direção do dono, 2026-12-13)

"Para um Short dinâmico de negócios com animação 3D, falta energia, variação de entonação nas palavras-chave e ritmo
mais rápido." Primeira tomada (Caio, sem marcas): 35,2 s de fala, cerca de 2,4 palavras/s antes da aceleração, lenta.

O que foi testado (2026-12-13), medido em segundos de fala crua:

| Tomada | Marcas | Fala | Observação |
|---|---|---|---|
| 1 | nenhuma | 35,2 s | lenta; quase 1 s de silêncio em cada vírgula da f6 (7,8 s para 13 palavras) |
| 2 | dois trechos por fala: `empolgacao`, `firme`, `surpresa` | 39,9 s | `firme` (determined) arrasta: f2 a 1,75 palavras/s; cada troca de marca põe ~0,4 s de silêncio |
| 3 | `empolgacao` na fala inteira | 32,9 s | mais rápida e com mais energia; f6 em 4,1 s. **Usada.** A f2 foi refeita uma vez (o reconhecedor ouviu "nobra e") |

- Ritmo: `velocidade` 1,20, `pausa_ms` 120, abertura 120 ms, 150 ms entre falas e 60 ms depois da última.
  Resultado: **28,1 s**, ~3,0 palavras/s (84 palavras).
- Na f6 saíram duas vírgulas ("No rodízio o preço…", "…apetite não e é exatamente"): as palavras são as do roteiro.
- Último trecho ("…e é exatamente") sem cauda: o vídeo acaba na palavra e volta ao quadro 0.

## O que mudou na montagem (quadros de teste `short-v1/saida/folha-teste1..5.png`)

- Quadro 0: o garçom com o espeto de picanha sobre o prato do cliente (medidor cheio, igual ao fim, para o loop). No
  "NUNCA" ele tira o espeto e se afasta com ele em pé, e a câmera o segue com o selo PICANHA.
- O letreiro "RODÍZIO" da parede saiu: aparecia cortado atrás do medidor.
- Vista de cima com 4 mesas (eram 6); o selo do alto troca de "ENGENHARIA DE CARDÁPIO" para "BARATO PRIMEIRO".
- Selos novos: CARNE NOBRE (f2), CHEIO! (f3), SEM ESPAÇO (f4), FORA DO PREÇO FIXO, BEBIDA e SOBREMESA (f5). O medidor
  pisca em vermelho na f2 e brilha ao encher na f5.
- 16 planos em 28 s, de 0,7 a 2,9 s cada (nenhum passa de 3 s).

## Som

Efeitos do kit (48): whoosh, swipe, pop, ding, caixa registradora, boom e impacto, que são os mais usados em Shorts
(`docs/pesquisa/musica-e-efeitos-shorts-2026-12-13.md`).

Trilha (pedido do dono, 13/12: "músicas mais comuns em Shorts"). Funk e trends não entram no MP4 (Content ID, ADR 007);
do catálogo (Biblioteca de Áudio do YouTube, só YouTube), as batidas de hip-hop que o earshot pôs no topo, entrando num
bumbo e ~12 dB abaixo da voz (`MUSICA=arquivo:início:ganho` no `render.py audio`):

| Versão | Faixa | Entrada | Ganho | Arquivo |
|---|---|---|---|---|
| A | "Champion" (Telecasted), hip-hop de grave pesado, z +4,9 | 17,89 s | −17,5 dB | `short-v1/saida/v1-champion.mp4` |
| B | "Abroad Again" (Jeremy Blake), lo-fi animado, z +3,8 | 59,99 s | −17,9 dB | `short-v1/saida/v1-abroad.mp4` |

Sem trilha: `short-v1/saida/v1.mp4`. As três têm 28,1 s e −14,0 LUFS. O dono escolhe na escuta.

## Pendências

- Dono assistir e ouvir antes de qualquer agendamento; título final; aviso de voz sintética na descrição e no Studio.
- Publicar num dia sem outro Short (a ferramenta sugere um Short por dia).
- Ler 7 e 28 dias contra o `rodizio-short-pt` (taxa de quem viu em vez de deslizar e retenção).
