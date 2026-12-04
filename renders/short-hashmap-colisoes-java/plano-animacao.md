# HashMap e colisões em Java: plano de animação e narração

**Pauta:** `data/episodes/short-hashmap-colisoes-java-pt/pauta.md` (aprovada em 2026-11-03). **Roteiro e lição:**
`roteiro.md`. **Fontes:** `fontes.md`. **Medição:** `demo/resultado.txt` (Java 25.0.5, 15 rodadas por modo, 20 mil
chaves). Nada agendado nem publicado. Vertical 1080×1920, `safeArea: shorts`, estilo editorial. **Refeito em 2026-11-17 na
sessão com o dono** ("vários quadradinhos explicando"): cada cena de explicação é uma animação Lottie original (cena
`animation` do kit, `colors: original`), gerada por `gerar.py` desta pasta só com formas geométricas e texto, com os
tempos tirados das palavras da voz gravada (`palavras.py` → `voice/palavras.json`). Cada chave é um quadradinho; os
baldes são colunas abertas embaixo. Os baldes e as quantidades de chaves desenhadas são ilustração (o JDK não expõe os
baldes; "balde" é a palavra do Javadoc). Só na cena `medido` os quadradinhos são medida: cada um vale a mediana da busca
boa (287,3 ns).

## 1. Abertura e capa (decisão do dono de 2026-11-15)

A cena `situacao` abre com a imagem concreta, sem cartão de pergunta: o título "Cache de sessões em memória" e,
embaixo, "HashMap com 20 mil chaves", com os baldes e as chaves espalhadas (é o quadro 0, a capa, `cover: true`). A
fala descreve o que se vê: "Num serviço de sessões em memória, troquei só o hashCode da chave, e a busca no HashMap
ficou 332 vezes mais lenta." (a pergunta do roteiro antigo foi para o título do vídeo). Na fala, a busca boa acha a
chave de primeira (quadradinho verde); em "troquei só o hashCode", todas as chaves correm para o mesmo balde e ficam
coral; na "busca", o anel dourado sobe a pilha chave por chave; em "332", o subtítulo dá lugar a "332× mais lenta".

## 2. Trechos da fala e cenas (explicação)

| Cena | Trecho da fala | O que os quadradinhos fazem | Texto na tela | Fonte |
| --- | --- | --- | --- | --- |
| `situacao` | "Num serviço de sessões em memória, troquei só o hashCode da chave, e a busca no HashMap ficou 332 vezes mais lenta." | chaves espalhadas nos baldes → todas no mesmo balde → busca sobe a pilha | "Cache de sessões em memória", "HashMap com 20 mil chaves", "332× mais lenta" | D1 (razão 332,2); `Demo.java` (só o `hashCode` muda) |
| `balde` | "O hashCode escolhe o balde, e com um que espalha as chaves a busca confere uma só." | cada chave entra na caixa `hashCode()` e cai num balde diferente; a busca vai direto a um balde e confere uma chave (verde, com check) | "hashCode()", "1 conferência por busca" | F1; D1 `equals_por_busca=1,00` |
| `pilha` | "Com o mesmo hashCode para todas, as 20 mil chaves ficam num balde só e cada busca compara cerca de 10 mil." | todas as chaves passam pela caixa e empilham no mesmo balde; os outros baldes esmaecem; a busca sobe a pilha | "hashCode() = 42", "20 mil chaves no mesmo balde", "~10 mil comparações por busca" | `Demo.java` (constante 42); D1 `maior_grupo=20000`, `equals_por_busca=10001,5` |
| `medido` | "Na medição, a busca foi de 287 nanossegundos para 95 mil, e um hashCode com só parte da chave já custou 4 vezes mais." | 1 quadradinho verde (bom), 332 coral em grade (constante), 4 dourados (parte da chave): cada quadradinho = 287 ns | "Tempo por busca (mediana)", "bom: 287 ns", "constante: 95 mil ns", "parte da chave: 4×", "1 quadradinho = 287 ns" | D1 medianas 287,3, 95430,9 e 1201,2; razões 332,2 e 4,2 |
| `decisao` | "Com chave Comparable o HashMap desempata e fica só 2 vezes mais lento, mas o hashCode constante cumpre o contrato, então use o estado todo da chave." | a pilha vira árvore e a busca desce poucos níveis; o cartão do contrato ganha o check; as metades "usuário" e "dispositivo" entram no `hashCode()` e as chaves se espalham de novo (verdes) | "Chave Comparable", "2× mais lento", "Contrato do hashCode / valor igual para chaves diferentes / é permitido", "Use o estado todo da chave" | F1 e F3 (JEP 180: balde cheio vira árvore com chave `Comparable`); D1 razão 2,1; F2 (contrato) |
| `fecho` | "Como você escreve o hashCode das suas chaves?" | — | cartão do kit (`end_card`, `follow`) | pauta |

Duração pela voz gravada: 39,2 s de fala, 43,8 s de vídeo (alvo da pauta: 35 a 45 s). Números na tela só os medidos
(287 ns, 95 mil ns, 4×, 332×, 20 mil, ~10 mil, 2×, 1 conferência), o 42 do código e o rodapé. Os números de dentro
do Lottie não passam pelo `vp medicao`: conferidos à mão contra `medicao.json` e `demo/Demo.java`.

## 3. Sequência de impacto no System Design

1. **Aplicação:** serviço de sessões com um cache em memória cujas chaves são `ChaveSessao(usuario, dispositivo)`,
   escritas pela equipe (cenas `situacao` e `balde`).
2. **Decisão:** como escrever o `hashCode` e o `equals` da chave, usando o estado todo (cenas `decisao` e `fecho`).
3. **Benefício medido:** busca de 95431 ns (constante) para 287 ns (`Objects.hash` com o estado todo), 332 vezes, com 20
   mil chaves (cena `medido`).
4. **Limite:** usar só parte do estado já custa 4,2 vezes; chave `Comparable` limita a perda (2,1 vezes) sem eliminá-la;
   `hashCode` constante cumpre o contrato do Java, então nenhum erro avisa (cenas `medido`, `decisao`).
5. **Lacuna declarada:** só memória, sem concorrência, sem rede, sem banco; 20 mil chaves em vez de 100 mil; o tempo
   absoluto depende da máquina (Ryzen 7 5700U, WSL2).

## 4. Quadro de controle obrigatório (direção editorial)

| Item | Antes da voz/render | Depois do render (`final.pt.mp4`, 2026-11-17) |
| --- | --- | --- |
| Aplicação | cache de sessões com chave `ChaveSessao`; serviço de sessões em memória (`situacao`) | conferido: título e subtítulo na capa, chaves nos baldes |
| Decisão de System Design | escrever o `hashCode` com o estado todo da chave (`decisao`, `fecho`) | conferido: "Use o estado todo da chave" com as metades usuário e dispositivo entrando no `hashCode()` |
| Benefício e limite | 287 ns → 95431 ns (332×); 4,2× com parte do estado; 2,1× com `Comparable`; só memória, 20 mil chaves | conferido: 1, 4 e 332 quadradinhos de 287 ns, "2× mais lento" e o rodapé com o ambiente; nada além da demo |
| Explicação visual | chaves espalhadas × pilha num balde só; busca que confere uma × que sobe a pilha; árvore da `Comparable` | conferido nos quadros de 0 a 41,5 s; áudio −14,7 LUFS, pico −1,0 dBTP, sem silêncio dentro das falas |

## 5. Música (planejada; mistura pendente)

- **Divergência registrada:** a pauta não traz plano de música; a skill `shorts-tec` (pedido do dono, 2026-11-05) torna
  a trilha obrigatória em todo Short de conceito. Segui o pedido. Se o dono preferir sem música, basta ignorar esta seção.
- **Faixa:** `ytal-spirit-of-fire` ("Spirit of Fire", `data/music/catalog.json`: calmo, intensidade 3, sem vocal, 608 s,
  dura mais que o vídeo), a mesma de idempotência, consistent hashing e rate limiter. Licença: YouTube Audio Library,
  só no YouTube.
- **Plano (por cena):**
  - `situacao`: fundo baixo desde o primeiro quadro.
  - `balde`: fundo baixo, sem competir com a leitura do fluxo.
  - `pilha`: fundo baixo (virada visual: tudo no mesmo balde).
  - `medido`: sem música, para os números medidos aparecerem limpos.
  - `decisao`: sem música (resultado, limite e decisão).
  - `fecho`: fundo baixo volta e sai no último quadro.
- **Instagram:** sai sem a faixa (licença só do YouTube).
- **Mistura:** `vp short juntar` ainda não mistura música. Registrado como `música planejada, mistura pendente`; não
  declarar o vídeo "com música" antes da mistura. O `music.json` não foi escrito (a mistura não existe).
