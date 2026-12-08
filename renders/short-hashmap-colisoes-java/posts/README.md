# Posts do HashMap: rascunhos locais (2026-11-17)

Nada enviado ao Postiz nem agendado. **Data proposta:** sábado 21/11/2026, 12h de Brasília (plano de novembro, como
registrado na rotina de 17/11); a data é decisão do dono. A lista `image` de cada post fica vazia até o
`vp postiz upload`.

| Rascunho | Canal (id do Postiz, o mesmo do rate limiter de 16/11) | Mídia | Gate |
| --- | --- | --- | --- |
| `post-youtube-pt.json` | YouTube `@viniciusnakahara` (`cmvx0omyy0005l26yggavdqpu`) | `../final.pt.mp4` | `short-hashmap-colisoes-java-pt` |
| `post-youtube-en.json` | YouTube `@baixo.nivel.dev.s` (`cmvx0nn9g0003l26yf4npmb66`) | `../final.en.mp4` | `short-hashmap-colisoes-java-en` (antes, o gate `translation`) |
| `post-instagram-en.json` | Instagram `koiti.dev` (`cmv8r4jw30001l2863lr8x1lo`, `post_type: post`) | `../final.en.mp4` (sem janela do dono, sem música) | `short-hashmap-colisoes-java-ig` |

Títulos em CAIXA ALTA, força nas duas primeiras palavras (pedido do dono de 2026-11-15), a partir do título
provisório do roteiro ("Um `hashCode` ruim deixou meu HashMap 332 vezes mais lento").

## Origem do texto

- Números: `../demo/resultado.txt` (2026-11-17, OpenJDK 25.0.5, 15 rodadas por modo, processo novo a cada rodada):
  medianas de 287,3 ns (bom), 1201,2 ns (parte da chave, razão 4,2), 95430,9 ns (constante, razão 332,2) e 596,1 ns
  (`Comparable` com `hashCode` constante, razão 2,1); 1 e 10001,5 `equals` por busca. O 42 e o `usuario % 100` vêm
  de `../demo/Demo.java`.
- Mecanismo: Javadoc de `HashMap` e de `Object` (Java SE 25) e JEP 180, em `../fontes.md`.
- Sem link para o código: o repositório público da demo não foi verificado, e a fala não promete link.

## Hipótese a medir aos 7 e 28 dias

Mostrar o mecanismo com quadradinhos (chaves espalhadas × pilha num balde só; 1, 4 e 332 quadradinhos de 287 ns)
segura mais gente que os Shorts técnicos anteriores, que usavam caixas e setas. Medidas: retenção aos 3 s e
"continuaram assistindo" no Studio. Sem base de comparação controlada, é leitura descritiva.

## Antes de agendar (dono)

1. Assistir `../final.pt.mp4` e `../final.en.mp4`; ouvir "balde só" em `pilha` e a pausa entre "hash" e "code" no
   `fecho` (pt).
2. Decidir o cartão final: hoje mostra o ícone de seguir e pede comentário (dois pedidos num Short).
3. Gates: `vp approve short-hashmap-colisoes-java-en --step translation` e `--step preview` nas três pastas de gate.
4. `vp postiz integrations` para conferir os ids; `vp postiz upload` e `vp postiz pacote --episode` por saída; dúvida
   cega; `schedule`; depois, `vp metricas iniciar <id> --platform youtube --format short --hypothesis "..."`.
5. Música planejada (`ytal-spirit-of-fire`), **mistura pendente**: os MP4 saem só com voz e efeitos.

## Agendado (2026-11-24)

Em PRIVADO, por pedido do dono na sessão ("pode postar em privado"), antes de ele assistir:
- YouTube pt @viniciusnakahara: ter 24/11 23h15 (Postiz `cmwvgrxza003jn16t6bpy3ymh`).
- YouTube en @baixo.nivel.dev.s: ter 24/11 23h20 (Postiz `cmwvgtiva003kn16t9va7yqj6`).
- Instagram: não enviado (sem opção de privado).

Antes de tornar público: assistir, decidir o cartão final (dois pedidos), marcar conteúdo sintético e tags no Studio.
