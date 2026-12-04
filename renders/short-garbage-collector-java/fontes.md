# Fontes do Short "Como funciona o garbage collector do Java" (produção de 2026-11-26)

Conferência feita em 2026-11-26 por download direto (HTTP 200) das páginas oficiais; texto em inglês citado
literalmente, a marcação do HTML removida nos `.txt` de `fontes/`. Nada aqui vem de memória. A página
`gctuning/z-garbage-collector.html` redirecionou para a capa da documentação; a do ZGC é
`z-garbage-collector1.html` (cópia em `fontes/gct-z.*`).

## Fontes fichadas

- **F1. Guia de ajuste do GC, JDK 25, "Garbage Collector Implementation"** (`fontes/gct-implementation.txt`)
  https://docs.oracle.com/en/java/javase/25/gctuning/garbage-collector-implementation.html
  - "An object is considered garbage and its memory can be reused by the VM when it can no longer be reached from any reference of any other live object in the running program."
  - "A theoretical, most straightforward garbage collection algorithm iterates over every reachable object every time it runs. Any leftover objects are considered garbage."
  - Hipótese geracional: "most objects survive for only a short period of time."
  - "Garbage collection pauses affect the responsiveness of applications."
  - "The -verbose:gc command is an alias for -Xlog:gc."
- **F2. JLS 25, §12.6.1** (`fontes/jls-12.txt`)
  https://docs.oracle.com/javase/specs/jls/se25/html/jls-12.html
  - "A reachable object is any object that can be accessed in any potential continuing computation from any live thread."
- **F3. Guia de ajuste, JDK 25, "Garbage-First (G1) Garbage Collector"** (`fontes/gct-g1.txt`)
  https://docs.oracle.com/en/java/javase/25/gctuning/garbage-first-g1-garbage-collector1.html
  - "G1 is the default collector."
  - "G1 performs garbage collections and space reclamation in stop-the-world pauses. Live objects are typically copied from source regions to one or more destination regions in the heap, and existing references to these moved objects are adjusted."
  - "After an evacuation has been completed, the space previously occupied by live objects is reused for allocation by the application."
  - "G1 starts moving objects starting from the roots."
  - "G1 performs parts of its work at the same time as the application runs. It trades processor resources which would otherwise be available to the application for shorter collection pauses."
- **F4. Guia de ajuste, JDK 25, "The Z Garbage Collector"** (`fontes/gct-z.txt`)
  https://docs.oracle.com/en/java/javase/25/gctuning/z-garbage-collector1.html
  - "ZGC performs all expensive work concurrently, without stopping the execution of application threads for more than a millisecond."
  - "Because ZGC is a concurrent collector, you must select a maximum heap size such that the heap can accommodate the live-set of your application and there is enough headroom in the heap to allow allocations to be serviced while the GC is running."
  - "As of JDK 24 ZGC is a generational garbage collector."
  - Cuidado de método: "It is important to check these kernel settings when comparing the performance of different GCs." (huge pages transparentes; o `resultado.txt` registra as duas configurações).
- **F5. Guia de ajuste, JDK 25, "Available Collectors"** (`fontes/gct-collectors.txt`)
  https://docs.oracle.com/en/java/javase/25/gctuning/available-collectors.html
  - "ZGC provides max pause times under a millisecond, but at the cost of some throughput."
  - "If response time is a high priority, then select a fully concurrent collector with -XX:+UseZGC."
  - "These guidelines provide only a starting point for selecting a collector because performance is dependent on the size of the heap, the amount of live data maintained by the application, and the number and speed of available processors."
- **F6. JEP 439, Generational ZGC** (`fontes/jep439.txt`) https://openjdk.org/jeps/439
  - "At the beginning of the marking phase the GC takes a snapshot of the GC roots; by the end of the marking phase, all objects reachable from those roots when marking began are guaranteed to be found and marked alive."
  - "ZGC does the majority of its work while application threads are running, pausing those threads only briefly."
- **F7. JEP 490** (`fontes/jep490.txt`) https://openjdk.org/jeps/490: remove o modo não geracional do ZGC.
- **F8. JEP 248** (`fontes/jep248.txt`) https://openjdk.org/jeps/248: G1 passa a ser o padrão em configurações de servidor.

Baixadas e não usadas na fala: `ref-package.*` (Javadoc de `java.lang.ref`) e `java-man.*` (página do comando `java`).

## Medição própria (não é fonte externa)

`demo/Demo.java`, `demo/medir.sh`, `demo/resultado.txt` e os logs em `demo/logs/`. Condições no cabeçalho do
`resultado.txt`; resumo e limites no `roteiro.md`.

## Lacunas

- O custo de vazão do ZGC (F5) **não foi medido**: a carga tem taxa fixa e não busca a vazão máxima. Na fala ele é
  atribuído ao guia, não à demonstração.
- As fontes não listam, num trecho só, o que são todas as raízes (pilhas, campos estáticos etc.). A fala usa a
  definição de alcançável de F2 ("a partir das threads em execução") e não enumera raízes.
