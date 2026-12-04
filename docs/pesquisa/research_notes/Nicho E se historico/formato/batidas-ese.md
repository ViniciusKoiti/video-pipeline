# Batidas do "E se": a camada de história alternativa

Complementa `.agents/skills/analise-de-formato/batidas.md`, que foi escrito para o ensaio. O ensaio não tem
divergência, cascata nem bifurcação, que são o miolo do "E se". Um arquivo por vídeo,
`batidas-ese/<id>.ese.tsv`, escrito por um agente que leu só a transcrição.

## Formato

Cabeçalho:

```
# divergencia: <a mudança em uma frase sua; "várias" se o vídeo muda mais de uma coisa>
# tipo_divergencia: evento | decisao | pessoa | estrutura | cenario_ideal | varias
# estilo: explicado | cronica | misto
# alcance: <até onde o vídeo leva a linha: "hoje", "1950", "não chega ao presente">
```

- `tipo_divergencia`: `evento` (uma guerra vencida, uma batalha), `decisao` (alguém decide diferente), `pessoa`
  (alguém vive, morre, não existe), `estrutura` (outro colonizador, outro regime), `cenario_ideal` ("se tudo desse
  certo / errado para X", várias mudanças a favor de um lado), `varias`.
- `estilo`: `explicado` = o narrador argumenta e fala com o público ("eu acho", "provavelmente"); `cronica` = narra
  como se tivesse acontecido, data a data, sem argumentar; `misto` = os dois.

Linhas, separadas por tabulação: `inicio	tipo	ref	resumo`, terminando em `FIM`. `ref` liga uma
bifurcação às suas saídas ou um gancho ao pagamento.

## Tipos

| Tipo | Quando |
|---|---|
| `GANCHO` | abertura antes do conteúdo: pergunta, fato surpreendente, cena |
| `PROMESSA` | o que o vídeo diz que vai mostrar |
| `REAL` | a história como aconteceu (contexto) |
| `DIVERGENCIA` | o ponto em que a linha muda, dito como mudança ("e se…", "vamos supor", "aqui muda") |
| `JUSTIFICA` | por que a mudança é plausível (o que precisaria acontecer para ela ser possível) |
| `CONSEQUENCIA` | um passo da linha alternativa, dito como especulação ("provavelmente", "seria") |
| `CRONICA` | um passo da linha alternativa narrado como fato, com data, sem marca de especulação |
| `ANALOGIA` | um caso real de outro lugar usado para sustentar a consequência ("como aconteceu no Quebec") |
| `BIFURCACAO` | o narrador abre dois ou mais caminhos possíveis e escolhe ou deixa em aberto |
| `RESSALVA` | admite incerteza ou limite ("é difícil saber", "talvez não", "seria pior em X") |
| `CUSTO` | o lado ruim da linha alternativa (quem perde, o que piora) |
| `PRESENTE` | como seria hoje: país, mapa, língua, vida comum |
| `VOCE` | a linha alternativa levada à vida de quem assiste ("você falaria francês") |
| `OPINIAO` | o narrador julga a linha ("seria melhor", "eu preferiria") |
| `HUMOR` | piada ou cena cômica que interrompe a linha |
| `CHAMADA` | pedido: inscrever, comentar, sugerir tema, ser membro |
| `PATROCINIO` | anúncio ou publi |
| `FIM` | última fala |

Desempates:
- `CONSEQUENCIA` × `CRONICA`: tem "provavelmente", "seria", "talvez", "acho"? `CONSEQUENCIA`. É contado como fato
  com data? `CRONICA`.
- `REAL` × `ANALOGIA`: se é o contexto do próprio tema, `REAL`; se é outro lugar ou época trazido para comparar,
  `ANALOGIA`.
- Trechos de menos de ~10 s entram na batida vizinha, salvo `DIVERGENCIA`, `BIFURCACAO`, `RESSALVA`, `VOCE`,
  `ANALOGIA` e `CHAMADA`, que são marcados sempre.
