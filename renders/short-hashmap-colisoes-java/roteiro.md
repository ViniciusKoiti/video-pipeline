# HashMap e colisões em Java: texto fechado antes da voz

Produção de 2026-11-17 (rotina `/short-diario`). Pauta aprovada em 2026-11-03:
`data/episodes/short-hashmap-colisoes-java-pt/pauta.md`. Medição: `demo/resultado.txt` (2026-11-17, OpenJDK 25.0.5, 15
rodadas por modo). Fontes: `fontes.md` (Javadoc de `HashMap` e de `Object`, JEP 180). Idioma original pt-BR; inglês
deriva dele. Objetivo: **explicar**. Funil `topo`.

## Lição em uma frase

O `hashCode` escolhe o balde do `HashMap`: se ele espalha as chaves, a busca confere uma chave só; se muitas chaves
têm o mesmo `hashCode`, a busca confere um balde cheio, uma por uma (a chave `Comparable` deixa o `HashMap` desempatar);
e o `hashCode` constante cumpre o contrato do Java, então nada avisa: a decisão é escrever o `hashCode` com o estado
todo da chave.

Aplicação: cache de sessões em memória, com a chave `ChaveSessao(usuario, dispositivo)` escrita pela equipe (20 mil
chaves na demo). Decisão de System Design: como escrever o `hashCode` (e o `equals`) das chaves de um cache, com o
estado todo da chave. Benefício medido: busca de 95431 ns (constante) para 287 ns (bom), 332 vezes. Limite: um
`hashCode` que usa parte do estado já custa 4,2 vezes; chave `Comparable` limita a perda (2,1 vezes) mas não a elimina;
a demo é só em memória (sem rede, sem banco) e com 20 mil chaves, não 100 mil. Título provisório: "Um `hashCode` ruim
deixou meu HashMap 332 vezes mais lento" / "A bad hashCode made my HashMap 332 times slower".

## Narração pt-BR (6 cenas: 1 hook, 1 invite, 4 neutral; sem turn)

1. situacao (hook): Num serviço de sessões em memória, troquei só o hashCode da chave, e a busca no HashMap ficou 332 vezes mais lenta.
2. balde: O hashCode escolhe o balde, e com um que espalha as chaves a busca confere uma só.
3. pilha: Com o mesmo hashCode para todas, as 20 mil chaves ficam num balde só e cada busca compara cerca de 10 mil.
4. medido: Na medição, a busca foi de 287 nanossegundos para 95 mil, e um hashCode com só parte da chave já custou 4 vezes mais.
5. decisao: Com chave Comparable o HashMap desempata e fica só 2 vezes mais lento, mas o hashCode constante cumpre o contrato, então use o estado todo da chave.
6. fecho (invite): Como você escreve o hashCode das suas chaves?

## Narration en

1. In an in-memory session service, I changed only the key's hashCode, and HashMap lookups got 332 times slower.
2. The hashCode picks the bucket, and with one that spreads the keys a lookup checks just one.
3. With the same hashCode for every key, all 20 thousand keys land in one bucket and each lookup compares about 10 thousand.
4. In the measurement, a lookup went from 287 nanoseconds to 95 thousand, and a hashCode using only part of the key already cost 4 times more.
5. With a Comparable key the HashMap breaks ties and is only 2 times slower, but a constant hashCode still meets the contract, so use the whole state of the key.
6. How do you write the hashCode of your keys?

## Rastreio

- "O `hashCode` escolhe o balde", tempo constante se a função espalha: F1 (Javadoc de `HashMap`: "constant-time
  performance ... assuming the hash function disperses the elements properly among the buckets"). "Confere uma só":
  D1, `equals_por_busca` do modo `bom` = 1,00 (1,00–1,00).
- 20 mil chaves num balde só: D1, `hashes_distintos=1`, `maior_grupo=20000` (constante). "Cerca de 10 mil" comparações
  por busca: D1, `equals_por_busca` = 10001,50 (a média de uma busca linear numa pilha de 20 mil).
- 287 ns → 95 mil ns (332 vezes): D1, `ns_por_busca`, medianas de 15 rodadas (287,3 [238,1–490,6] e 95430,9
  [89994,0–116181,3]); razão das medianas 332,2. A fala diz "95 mil" (arredondado, tolerância no `medicao.json`).
- "Parte da chave" custa 4 vezes: D1, modo `fraco` (`usuario % 100`), mediana 1201,2 ns, razão 4,2 (100 `hashCode`s
  distintos, `maior_grupo=200`).
- "Chave `Comparable` desempata": F1 ("when keys are Comparable, this class may use comparison order among keys to help
  break ties") e F3 (JEP 180: o balde cheio vira árvore balanceada, melhora para chave `Comparable`). Medido: modo
  `constante-comparable`, 596,1 ns, razão 2,1, `equals_por_busca` = 14,88. O JEP não dá limite de entradas por balde e
  a fala não cita.
- "O `hashCode` constante cumpre o contrato": F2 (Javadoc de `Object`: objetos diferentes não precisam ter `hashCode`s
  diferentes; o texto diz que distintos "may improve" as tabelas). Decisão "estado todo da chave": consequência da
  medição (`bom` usa `Objects.hash(usuario, dispositivo)`), não é afirmação de fonte.
- Cenário simulado: cache de sessões em memória, `Demo.java`; sem rede, banco, produção nem concorrência. Dito no
  rodapé. Nenhuma alegação de p99, vazão ou memória.

## Humanizer revisado antes da voz

Feito antes da primeira `vp short voz` (skill `humanizer-narracao`): fatos, números e fontes preservados; orações
ligadas por "e/mas/então"; sem anúncio antes do ponto, sem contraste "não é X, é Y", sem trio forçado nem fecho de
efeito; sem "eu não encontrei". Números na fala em dígitos (a voz lê pelo glossário e o `vp medicao` os lê no texto).
Glossário (`voice/glossary.json`): `hashCode`, `HashMap`, `Comparable` e `332` (pt e en, com a fala de cada idioma);
`20 mil`, `95 mil` e `287` ficam por extenso na voz pelo próprio texto. Sem "Java" na fala (aparece no rodapé).

Estimativa da rotina (2,2 palavras/s): pt ≈ 49 s, acima dos 35 a 45 s da pauta. **Voz gravada em 2026-11-17
(sessão com o dono):** 39,2 s de fala em pt (a voz clonada fala mais rápido que a estimativa), então a duração da
pauta se cumpre sem corte. A primeira fala foi reescrita para a abertura com a imagem concreta (decisão do dono de
2026-11-15): era "Por que um hashCode ruim deixou a busca do meu HashMap 332 vezes mais lenta?"; a pergunta fica
no título. "20 mil" e "2 vezes" entraram no glossário ("vinte mil", "duas vezes") depois que o Whisper ouviu "21" e
"dois vezes" na primeira tomada; a fala nova evita "cache" (a voz poderia ler "cachê"). A versão en ganhou a mesma
abertura ("In an in-memory session service, I changed only the key's hashCode, and HashMap lookups got 332 times
slower.") e foi gravada no mesmo dia: 44,8 s de fala; `vp traducao` sem problemas.
