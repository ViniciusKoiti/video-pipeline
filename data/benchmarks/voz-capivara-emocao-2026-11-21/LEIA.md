# Teste de emoção na voz da capivara (cem-reais-dinheiro-pt, 2026-11-21)

Pedido do dono depois de ver o episódio montado: "como eu poderia colocar variações na voz?". Quatro cenas do
roteiro aprovado (S06 apresentação, S07 a conta da cesta, S61 a tese, S71 o convite), em três versões, para ouvir
às cegas:

- **X.wav, Y.wav, Z.wav**: cada um com as quatro cenas em sequência (0,8 s entre elas), nivelado a −16 LUFS.
- **gabarito.json**: qual letra é qual versão. Abrir só depois de ouvir.

As três versões:

1. **Antonio como está** (`pt-BR-AntonioNeural`, velocidade 1,05, sem estilo): as tomadas do episódio, sem chamada nova.
2. **Caio sem marcas** (`pt-BR-Caio:MAI-Voice-2.1`, velocidade 1,0): a mesma fala, só a troca de voz.
3. **Caio com marcas de emoção** (ADR 063), pelo adaptador de produção e a tabela `[azure_speech.styles]`:
   - S06 `<empolgacao>` (excited) em "Eu sou uma capivara economista e só confio em conta feita."
   - S07 `<surpresa>` (surprised) em "De lá para cá, o preço dela multiplicou mais de catorze vezes."
   - S61 `<firme>` (determined) em "mas todo o resto do mundo se enriqueceu muito mais,"
   - S71 `<acolhedor>` (softvoice) na pergunta dos comentários

Entrega de cada cena como no `scenes.json` (S71 `invite`, 0,92 da velocidade). Texto e SSML de cada fala em
`geracao.json`; as falas soltas em `antonio-atual/`, `caio-sem-marcas/` e `caio-com-marcas/`. Gerado com 8 chamadas
ao Azure (camada F0), autorizadas pelo dono na sessão. O `scenes.json` aprovado não foi tocado.

## Medidas (sem ouvir)

- **Duração:** o Caio, na velocidade 1,0, fala bem mais devagar que o Antonio em 1,05: 52 a 53 s contra 42,9 s nas quatro
  cenas (cerca de +22%). No episódio inteiro, isso levaria os 9:31 para perto de 11:30, a não ser que a velocidade do Caio suba.
  A versão mais curta das três entrega a voz; o que fica às cegas é Caio sem marcas contra Caio com marcas.
- **Variação de altura** (estimativa grosseira por autocorrelação, sujeita a erro de oitava), faixa p10–p90 em semitons:

| Cena | Antonio | Caio sem marcas | Caio com marcas |
|---|---|---|---|
| S06 (empolgação) | 9,5 | 7,3 | 13,0 |
| S07 (surpresa) | 10,8 | 9,5 | 11,8 (mediana sobe de 113 para 202 Hz) |
| S61 (firme) | 11,5 | 7,6 | 7,3 |
| S71 (acolhedor) | 13,1 | 8,0 | 9,9 |

  Leitura: o Caio é mais grave (~100–113 Hz contra ~150–165 Hz) e, sem marcas, mais monótono que o Antonio. A
  empolgação e a surpresa mudam a fala de forma medível; o "firme" quase não muda a altura (pode mudar só o ataque e o
  ritmo, o que esta medida não pega).
