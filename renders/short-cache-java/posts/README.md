# Posts do Cache: rascunhos locais (2026-11-25)

Nada enviado ao Postiz nem agendado. **Data proposta:** qui 26/11/2026, 12h de Brasília, em público. A data e a
visibilidade são decisão do dono. A lista `image` fica vazia até o `vp postiz upload`.

| Rascunho | Canal | Mídia | Gate |
| --- | --- | --- | --- |
| `post-youtube-pt.json` | YouTube `@viniciusnakahara` (`cmvx0omyy0005l26yggavdqpu`) | `../final.pt.mp4` (44,3 s) | `short-cache-java-pt` |
| `post-youtube-en.json` | YouTube `@baixo.nivel.dev.s` (`cmvx0nn9g0003l26yf4npmb66`) | `../final.en.mp4` | `short-cache-java-en` (antes, o gate `translation`) |
| `post-instagram-en.json` | Instagram `koiti.dev` (`cmv8r4jw30001l2863lr8x1lo`) | `../final.en.mp4` (sem música) | `short-cache-java-ig` (a montar) |

Títulos em CAIXA ALTA a partir dos números medidos. O título provisório da pauta ("o banco caiu") não foi usado: a
demo não derruba o banco, só mede 1000 consultas.

## Origem do texto

- Números: `../demo/resultado.txt` (2026-11-18, OpenJDK 25.0.5, 15 rodadas por modo) e `medicao.json` do episódio:
  0 consultas e p99 0,0 ms (cache válido); 1000 consultas e p99 986,8 ms (expira sem proteção); 1 consulta e p99
  58,5 ms (expira com proteção). 50 conexões e 50 ms vêm de `../demo/Demo.java`.
- Mecanismo: Javadoc de `ConcurrentHashMap` e `CompletableFuture` (Java SE 25), em `../fontes.md`.
- "Cache stampede" fica fora da fala e do texto: o termo não tem fonte primária registrada.

## Hipótese a medir aos 7 e 28 dias

Mostrar o mecanismo com quadradinhos (requisições que voltam da memória × descem todas ao banco × uma desce e as
outras esperam) segura mais gente nos primeiros 3 s que a média dos Shorts técnicos anteriores. Leitura descritiva.

## Antes de agendar (dono)

1. Assistir `../final.pt.mp4` e `../final.en.mp4`. Na voz pt, ouvir o começo da cena `acerto` ("Com o cache
   valendo": o Whisper ouve "Com o Castivalendo") e "ou só uma" na `decisao`. "Expiração" ganhou a grafia
   `ekspiração` no glossário, e o Whisper passou a ouvir a palavra certa. Na voz en, "miss" saiu "missed" na `expira`.
2. Cartão final: o mesmo do HashMap (seguir + "Comenta como você faz"), ou seja, dois pedidos. Decidir.
3. Gates: `vp approve short-cache-java-en --step translation` e `--step preview` nas pastas de gate.
4. `vp postiz upload`, `vp postiz pacote --episode`, dúvida cega, `schedule`, `vp metricas iniciar`.
5. Música planejada (`ytal-spirit-of-fire`), **mistura pendente**: os MP4 saem só com voz e efeitos.

## Agendado (2026-11-25)

Em PRIVADO, por pedido do dono na sessão ("pode postar com privado"):
- YouTube pt @viniciusnakahara: qua 25/11 14h30 (Postiz `cmwwcc9mm003ln16t3ng6tztn`).
- YouTube en @baixo.nivel.dev.s: qua 25/11 14h35 (Postiz `cmwwccdir003mn16tahej8rrj`).
- Instagram: não enviado (sem opção de privado).

Duas tentativas recusadas antes, sem criar post: 12h35/12h40 (o horário passou durante a confirmação) e HTTP 400
(as tags do YouTube precisam ser `{"value", "label"}`, não texto solto).

Antes de tornar público: assistir, ouvir "Com o cache valendo" (pt) e "missed" (en), decidir o cartão final, marcar
conteúdo sintético no Studio.
