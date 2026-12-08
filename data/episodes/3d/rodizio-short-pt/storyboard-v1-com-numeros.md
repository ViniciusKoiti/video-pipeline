# Storyboard (rascunho v1, não validado): rodizio-short-pt

Short 3D, ~60 s, 9:16. Pauta: `pauta.md`. Fontes: `fontes.md`. Números: `conta.py` + `entradas.json` (nada de cabeça).
**Lição:** o preço do rodízio é fixo e o apetite não; quem fecha a conta é a mistura dos cortes.
**Título provisório:** RODÍZIO SÓ DE PICANHA QUEBRA?

## Elementos fixos

- Contador no alto, "SOBRA NA MESA: R$ …": preço do rodízio menos a carne. Fica vermelho abaixo de zero.
- Rodapé (hipótese declarada): "Exemplo: rodízio médio de BH (nov/2025); preço de prateleira de BH (out/2026), a casa deve
  pagar menos; 700 g segundo o CEO do Porcão; a mistura de cortes é hipótese."
- Legenda em blocos de até 3 palavras, palavra falada em destaque, acima de y=1420 (forma, itens 5 e 6).
- Etiquetas flutuantes presas aos objetos, sempre com o valor da conta.
- Dono = "você", como hipótese ("imagina que…"). Figuras: as dos Shorts 3D anteriores (Kenney, CC0).

## Tabela

| # | tempo | fala | tela | contador | som |
|---|---|---|---|---|---|
| f1 | 0,0–4,3 | Imagina que você abriu um rodízio e só serve picanha. Vai quebrar? | salão iluminado, mesa cheia, espeto de picanha chegando; etiqueta "RODÍZIO R$ 105,85" | 105,85 | efeito curto de abertura |
| f2 | 4,5–8,5 | Cada cliente paga cerca de cento e cinco reais, a média em Belo Horizonte. | cliente entra e paga; etiqueta "MÉDIA BH · NOV/2025" | 105,85 | caixa |
| f3 | 8,8–12,8 | E come, segundo o principal executivo do Porcão, setecentos gramas de carne. | prato cheio sobre a balança; etiqueta "700 g" | 105,85 | balança |
| f4 | 13,0–18,8 | A picanha custa uns setenta e oito reais o quilo. Setecentos gramas saem por cinquenta e cinco. | espeto na balança; etiquetas "PICANHA R$ 78,57/kg · BH OUT/2026" e "700 g = R$ 55,00" | 105,85 → 50,85 | moedas saindo |
| f5 | 19,0–24,8 | Mais da metade do que ele pagou, e ainda falta pagar equipe, aluguel e imposto. | barra do preço: a carne enche 52%; sobre o resto, etiquetas "equipe", "aluguel", "imposto" | 50,85 | tensão curta |
| f6 | 25,0–33,0 | Agora vem quem come o dobro: cento e dez reais de picanha. Mais do que ele pagou. Você paga para ele comer. | segundo cliente com pilha de espetos (1,4 kg); a balança estoura | 50,85 → −4,15 (vermelho) | alerta |
| f7 | 33,5–38,5 | A saída é misturar os cortes: um pouco de picanha, maminha, alcatra, chã e músculo. | você troca os espetos; cinco cortes em fila, cada um com etiqueta de nome | −4,15 → 105,85 | espetos tilintando |
| f8 | 39,0–43,5 | A carne cai para trinta e nove reais, e sobram sessenta e sete. | barra: a carne enche só 37% | 67,03 (verde) | ding |
| f9 | 43,8–48,0 | Até o cliente que come o dobro deixa sobrar uns vinte e oito. | o comilão de novo, prato cheio; a casa não perde | 28,22 (verde) | ding |
| f10 | 48,5–54,0 | O preço do rodízio é fixo. O apetite, não. Quem fecha a conta é a mistura. | texto grande "PREÇO FIXO. APETITE NÃO." sobre o salão | 28,22 | batida |
| f11 | 54,5–60,0 | Você pega a picanha logo de cara ou guarda espaço para o resto? Comenta aí. | salão cheio; balão "COMENTA AÍ" | — | sai a trilha |

Palavras: ~155 em ~60 s (2,6 a 3,0 por segundo). `hook` na f1, `invite` na f11, o resto `neutral`.

## Números (de `conta.py`, apetite 1 e 2)

Rodízio R$ 105,85; 700 g. Só picanha na média: carne R$ 55,00 (52%), sobra R$ 50,85; com apetite 2: R$ 110,00, sobra −R$ 4,15.
Mistura do dono na média: carne R$ 38,82 (37%), sobra R$ 67,03; com apetite 2: R$ 77,63, sobra R$ 28,22.

## Ajustes sobre a direção recebida (dono, 2026-12-06)

| O que entrou | Como | Por quê |
|---|---|---|
| "Quem serve as melhores carnes não sobra dinheiro" | f4 a f6: só picanha, depois quem come o dobro | a conta confirma na média (52%) e no apetite dobrado (104%) |
| Escolha dos cortes pelo dono | f7 e f8 | a mistura é a alavanca |

## Forma (`docs/forma-do-short.md`)

Itens 2 e 9 são conselho geral sem curva medida no canal: este Short os segue, para a leitura de 7 e 28 dias comparar.
Duração de ~60 s é a menor da faixa pedida; sem trilha escolhida ainda (item 4: faixa baixa, a aprovar no gate 3).

## Pendências

- O dono valida este storyboard antes de voz e render.
- Preço do rodízio é de nov/2025; preços dos cortes, de out/2026. Conferir a vigência antes de renderizar.
- Frações da mistura são hipótese do roteiro. Porco e frango ficaram fora: a pesquisa de 2026 não traz.
- Voz sintética: avisar na descrição e no Studio. Sem render, voz ou Azure sem pedido do dono.
