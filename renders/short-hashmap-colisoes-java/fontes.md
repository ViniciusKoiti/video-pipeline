# Fontes do Short "HashMap e colisões em Java" (produção de 2026-11-09)

Conferência feita em 2026-11-09 por leitura direta das páginas (texto em inglês citado literalmente; a marcação
do markdown foi removida). Nada aqui vem de memória.

## Fontes fichadas

1. **Javadoc de `java.util.HashMap`, Java SE 25**
   https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/HashMap.html (HTTP 200, lida em 2026-11-09)
   - Desempenho: "This implementation provides constant-time performance for the basic operations (get and put), assuming the hash function disperses the elements properly among the buckets."
   - Capacidade e fator de carga: "The capacity is the number of buckets in the hash table, and the initial capacity is simply the capacity at the time the hash table is created." e "When the number of entries in the hash table exceeds the product of the load factor and the current capacity, the hash table is rehashed (that is, internal data structures are rebuilt) so that the hash table has approximately twice the number of buckets."
   - Aviso: "Note that using many keys with the same hashCode() is a sure way to slow down performance of any hash table."
   - Desempate: "To ameliorate impact, when keys are Comparable, this class may use comparison order among keys to help break ties."
   - Uso no Short: o `hashCode` escolhe o balde; com hash que espalha, o tempo é constante; muitas chaves com o mesmo
     `hashCode` pioram a tabela; chave `Comparable` pode ajudar. A página **não diz** quanto piora nem como o balde é
     percorrido: esse número e o comportamento vêm só da medição própria.

2. **Javadoc de `java.lang.Object`, Java SE 25, contrato de `hashCode`**
   https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Object.html (HTTP 200, lida em 2026-11-09)
   - "If two objects are equal according to the equals method, then calling the hashCode method on each of the two objects must produce the same integer result."
   - "It is not required that if two objects are unequal according to the equals method, then calling the hashCode method on each of the two objects must produce distinct integer results. However, the programmer should be aware that producing distinct integer results for unequal objects may improve the performance of hash tables."
   - Atenção na fala: o texto diz "may improve", não "improves". Um `hashCode` constante **cumpre o contrato** e
     ainda assim derruba o desempenho: é o ponto do Short.

## Fonte lida em 2026-11-17

3. **JEP 180, "Handle Frequent HashMap Collisions with Balanced Trees"** (JDK 8; status Closed / Delivered)
   https://openjdk.org/jeps/180 (HTTP 200, lida em 2026-11-17; cópia em `fontes/jep180.txt`; domínio liberado em
   `settings.local.json` em 2026-11-16)
   - "The principal idea is that once the number of items in a hash bucket grows beyond a certain threshold, that bucket will switch from using a linked list of entries to a balanced tree."
   - "In the case of high hash collisions, this will improve worst-case performance from O(n) to O(log n)."
   - "The changes proposed here will improve collision performance for any key type that implements Comparable."
   - Uso no Short: balde cheio vira árvore e a melhora vale para chave `Comparable`. O JEP **não diz** o limite de
     entradas por balde ("a certain threshold"): o roteiro não cita número. O JEP descreve o plano do JDK 8; o
     comportamento no JDK 25 é o que a medição própria mostra (14,88 `equals` por busca com chave `Comparable`).

## Medição própria (não é fonte externa)

- `demo/Demo.java` e `demo/resultado.txt` (2026-11-17, OpenJDK 25.0.5, Ryzen 7 5700U, WSL2; 20 mil chaves
  `ChaveSessao(usuario, dispositivo)`; 15 rodadas por modo, cada uma num processo novo com aquecimento de 200
  ciclos; sonda de CPU abaixo de 0,12 s antes de cada rodada, 0,043 a 0,048 na prática). Medianas: bom 287,3 ns por
  busca; fraco 1201,2 ns (4,2×); constante 95430,9 ns (332,2×); constante-comparable 596,1 ns (2,1×); `equals` por
  busca 1,00 / 101,50 / 10001,50 / 14,88. A calibração de 09/11 **não vale como número**.
- Desvio da pauta: 20 mil chaves, não 100 mil (com chave constante não `Comparable` a busca é linear; 100 mil
  levaria ~1 min por modo e rodada). O N vai ao rodapé e ao `medicao.json`.

## Lacunas

- Nenhuma de fonte. A fala não diz o limite de entradas por balde nem a estrutura interna do JDK.
