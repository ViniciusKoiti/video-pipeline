# O BANCO CRIOU DINHEIRO. E O PÃO? (storyboard v1, 30/11)

Short 9:16, 3D low-poly em three.js, mesmo kit do `renders/imposto-janelas/short-v1/`. Nada renderizado.
Junta o roteiro "vila dos dez pães" com a direção de cinema trazida pelo dono, com os ajustes do fim.

Duração estimada: ~47 s, ~109 palavras. Os tempos reais saem da voz.

## Elementos fixos

- Contador no topo: **MOEDAS · PÃES · PREÇO**.
- Um mundo só (maquete da vila): banco, padaria, casas, banqueiro, padeiro (você).
- Legenda por palavra no terço de baixo, sem cobrir personagem.

## Cenas

### 1. Gancho (0–3,2 s) — "Esse dinheiro não existia um segundo atrás."
- **Câmera:** rente à mesa, de baixo para cima, no carimbo. Ele desce até a lente, tapa a tela por 3 quadros e abre em moedas.
- **Cor:** fundo escuro com um feixe de luz; moedas e contador legíveis desde o primeiro quadro.
- **Contador:** 10 → 20 · 10 · ?
- **Som:** pancada grave no quadro 0, voz a partir de 0,4 s, moedas caindo.

### 2. A vila (3,2–10,2 s) — "Volta um pouco. A vila tem dez moedas e assa dez pães. Cada pão custa uma moeda."
- **Rebobinar curto (0,4 s):** moedas voltam para dentro do carimbo; 20 → 10.
- **Câmera:** sai da mesa e desliza pela vila, sem corte.
- **Ação:** dez pães enfileirados; uma moeda pousa em cada um, na palavra "moeda".
- **Cor:** quente e clara.
- **Contador:** 10 · 10 · 1

### 3. O empréstimo (10,2–21,2 s) — "Você é o padeiro e pede dez moedas emprestadas. O banco não tira da conta de ninguém: ele anota o valor na sua. Agora a vila tem vinte."
- **Câmera:** continua o mesmo deslize, da padaria ao balcão do banco.
- **Ação:** padeiro com seta "VOCÊ"; os cofres dos vizinhos ficam intactos ("ninguém"); número escrito na caderneta ("anota") vira dez moedas ("vinte").
- **Contador:** 20 · 10 · ?
- **Som:** passos, escrita, pilha de moedas.

### 4. Festa (21,2–29,4 s) — "Se você gasta tudo em festa, são vinte moedas atrás dos mesmos dez pães. O pão pode ir a duas."
- **Câmera:** segue sem corte até a praça; em "ir a duas", dolly zoom no pão (1,2 s): pão se mantém no tamanho, a vila se afasta.
- **Ação:** confete, vizinhos disputando pão, etiqueta 1 → 2.
- **Cor:** saturada, luzes trocando de cor devagar (sem estrobo) → congela e fica cinza; só o **2** em vermelho.
- **Som:** estalo de confete, aplauso e moedas empilhando cada vez mais rápido → corte seco; 0,6 s de silêncio.
- **Contador:** 20 · 10 · **2**

### 5. Forno (29,4–38,4 s) — "Volta. Se você constrói um forno, a vila assa vinte pães. Mais dinheiro, mais pão, e o preço se segura."
- **Rebobinar (1,2 s):** tranco, linhas de fita VHS, câmera refaz o caminho até o balcão em alta velocidade; pessoas andam para trás.
- **Corte por correspondência:** o confete sobe, vira no topo do quadro e desce como tijolo.
- **Ação:** forno sobe tijolo por tijolo no ritmo da batida; acende; pães saem em fila; 10 → 20 pães; etiqueta volta a 1.
- **Cor:** âmbar se espalhando da padaria para as casas.
- **Som:** o áudio da festa invertido e acelerado (rebobinar), batida de tambor do kit nos tijolos.
- **Contador:** 20 · 20 · **1**

### 6. Visão de cima (38,4–43,2 s) — "Na vida real é mais bagunçado. Mas vale perguntar: veio produção junto?"
- **Câmera:** sobe até o plano zenital.
- **Ação:** a vila vira o prato de uma balança, moedas de um lado e pães do outro; ela **continua oscilando**, sem assentar.
- **Contador:** 20 · 20 · 1

### 7. Fecho (43,2–47 s) — "Seu empréstimo: festa ou forno?"
- **Tela:** dividida em cima e embaixo. Em cima **FESTA** (confete lento, 2); embaixo **FORNO** (fumaça, pães saindo, 1). As duas coloridas.
- **Som:** corte da batida; 0,5 s de cada lado alternando.

## Ajustes sobre a direção recebida

| Proposta | Como entrou | Motivo |
|---|---|---|
| Mão do banqueiro em close | Foco no carimbo | As mãos do boneco Kenney são blocos |
| Carimbo tapa a tela por 1 quadro | 3 quadros | 33 ms passam despercebidos |
| Luzes estroboscópicas | Troca lenta de cor | Risco de fotossensibilidade (referência: até 3 flashes por segundo) |
| 1 s de silêncio congelado | 0,6 s | Imagem parada e muda parece vídeo travado |
| VHS ou película | VHS | Leitura imediata; desenhado no HUD 2D |
| Balança na cena 6 | Oscilando | Balança em equilíbrio diria que a conta é exata, contra a fala |
| Split esquerda/direita | Cima/baixo | Metades de 540 px ficam estreitas no vertical |
| Festa cinza no fecho | Colorida | Cinza × dourado já responde a pergunta feita ao público |
| Luz real do forno | Cor emissiva e degradê | Luz dinâmica pesa no render em CPU |

## Som: o que o kit (`data/sfx/kit/`) tem e não tem

- Tem: moedas, tambores e pancadas, confete, aplauso, escrita, whoosh reverso.
- Não achei pelo nome: risada, fita rebobinando, fogo, ambiente, música.
- Saída: rebobinar feito do próprio áudio invertido; batida montada com os tambores; sem risada e sem música.

## Fatos (conferidos em 01/12; não fichados em `data/episodes/`)

**Banco da Inglaterra**, McLeay, Radia e Thomas, Quarterly Bulletin 2014 Q1 (PDF lido, p. 14–17):
https://www.bankofengland.co.uk/quarterly-bulletin/2014/q1/money-creation-in-the-modern-economy

- "Whenever a bank makes a loan, it simultaneously creates a matching deposit in the borrower's bank account,
  thereby creating new money." (fala 3)
- "Bank deposits are simply a record of how much the bank itself owes its customers. So they are a liability of the
  bank, not an asset that could be lent out." (fala 3: não tira da conta de ninguém)
- "Monetary policy acts as the ultimate limit on money creation." (fora do vídeo)
- "Just as taking out a new loan creates money, the repayment of bank loans destroys money." (fora do vídeo;
  candidato a segunda versão)

**FMI**, Jahan e Papageorgiou, "Monetarism: Money Is Where It's At" (PDF e HTML lidos):
https://www.imf.org/external/pubs/ft/fandd/basics/pdf/jahan_money.Pdf

- Moeda vezes velocidade é igual ao gasto nominal; "in the 1980s and 1990s velocity became highly unstable".
  É a base de "na vida real é mais bagunçado".

**Modelo, não fato:** dez moedas e dez pães, preço indo a 2 ou ficando em 1. Vale com cada moeda gasta uma vez. A
narração diz "pode ir a duas".

## O que mudou na montagem (`short-v1/`)

- Duração real: 43,5 s (pausas cortadas, narração a 1,10).
- Cena 6: câmera a ~25° em vez de vista de cima; de cima a inclinação e o pivô não aparecem.
- Cena 7: a pergunta "FESTA OU FORNO?" fica na faixa do meio depois da fala.
- Rebobinar: som feito só dos efeitos da festa, sem a voz.

## Pendente

- Cena 6 é proposta minha; falta a leitura do dono.
- Escuta e avaliação da `short-v1/saida/v1.mp4`.
