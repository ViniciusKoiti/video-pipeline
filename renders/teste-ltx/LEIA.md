# Teste LTX-2.5 × Google Flow

Aprovado pelo dono em 2026-11-29. Pergunta: vale alugar GPU para os clipes ilustrativos dos Shorts do Cena e
Conceito? Compara com os 3 clipes do Flow do `flow-piloto-colheita`, com os mesmos prompts.

**Estado (2026-11-29): muralha montada em `muralha/out/muralha-v1.mp4`; o dono ainda não avaliou.** Os 3 clipes
contra o Flow (`::principal`) não foram gerados.

### Medido na muralha (L40S, só texto, 201 quadros, 704x1280)

10 clipes em 4 chamadas: 60 a 104 s por clipe, pico de 24,2 GiB de VRAM (acima dos 24 GB de uma 3090; não testado
nela), teto estimado de US$ 0,87 somando as chamadas (`muralha/out/medicao.json`; não é a fatura, e o `baixar` e a
montagem das imagens, em CPU, ficam fora).

| Clipe | Resultado |
|---|---|
| M1-t1 | bem feito, mas fotorrealista (estilo no fim do prompt, com "film grain") |
| M1-t2 | pintura; um muro contínuo, contra a fala "não é uma parede só" |
| **M1-t3** | vários trechos; muro fino, parece cerca |
| **M2-t1** | desenho bom; ninguém soca a terra |
| M2-t3 | operários batem os soquetes um no outro; fundo vazio |
| M3-t1 | sem pedreiros |
| **M3-t3** | bom |
| M4-t1 | arroz em grão num cocho de pedra; figura deformada |
| **M4-t3** | bom (a concha vira colher no fim) |
| **M5-t1** | ação certa; acabamento mais 3D que pintado |

Em negrito, os usados na v1. `muralha/cenas-rodada1.json` guarda os prompts de M1-t2 e dos `t1` de M2 a M5;
`estilo_t1`, o do M1-t1; `cenas.json`, os dos `t3`. O áudio saiu mudo (pico de −80,8 dB) em todos menos M1-t3
(−34 dB) e M2-t3 (−0,1 dB), os dois com um som descrito no prompt; M3-t3 e M4-t3 também descreviam e saíram mudos.

## Short da muralha (pedido do dono, 2026-11-29)

Rascunho de teste, fora do fluxo de episódio e **não publicável**: 5 cenas só de texto para o clipe, narração local
(Kokoro), fontes e citações em `muralha/cenas.json`. UNESCO e Britannica recusaram o acesso; as citações vêm da
Wikipédia, National Geographic, ScienceDaily e World Archaeology, lidas por agente.

```bash
modal run renders/teste-ltx/modal_ltx.py::baixar
modal run renders/teste-ltx/modal_ltx.py::video --roteiro muralha/cenas.json --cenas M1     # conferir antes
modal run renders/teste-ltx/modal_ltx.py::video --roteiro muralha/cenas.json                # as demais
uv run python renders/teste-ltx/muralha/narrar.py                                           # já gerada (37,4 s)
uv run python renders/teste-ltx/muralha/montar.py                                           # out/muralha-vN.mp4
```

## Antes de rodar (você)

1. Aceitar os termos em https://huggingface.co/Lightricks/LTX-2.5 (o acesso pede seus dados e a página diz que
   eles podem ser usados em marketing).
2. Criar no Hugging Face um token de **leitura** (token "fine-grained" precisa de "read access to gated repos").
3. No painel do Modal, em *Secrets*, criar o segredo `huggingface` com a chave `HF_TOKEN`. Não cole o token no chat.
4. No painel do Modal, conferir o crédito que sobra no mês e o limite de gasto.

## Rodar (da raiz do auto-play)

```bash
modal run renders/teste-ltx/modal_ltx.py::baixar                                    # ~71 GB para o volume, sem GPU
modal run renders/teste-ltx/modal_ltx.py::principal                                 # fumaça: clipe 1, 1 tentativa
modal run renders/teste-ltx/modal_ltx.py::principal --clipes 1,2,3 --tentativas 3   # depois de a fumaça passar
```

Saídas em `out/` (fora do Git), com `out/medicao.json`. Clipe que já existe não é refeito.

## Custo

Plano Starter do Modal (consultado em 2026-11-29): US$ 30 de crédito por mês. L40S + 8 núcleos + 48 GiB dão cerca de
US$ 2,71 por hora. Cada chamada de `principal` para em 1 h (se o Modal interromper e recomeçar o contêiner, o tempo
conta de novo). O tempo por clipe é o que o teste mede; ainda não há estimativa própria. O build da imagem e o
download usam só CPU. Volume: 1 TiB por mês sem cobrança.

A L40S tem 48 GB: o tempo **não vale** para uma RTX 3090 (24 GB) alugada na Vast.

## O que medir

| Medida | Como |
|---|---|
| Segundos e US$ por clipe de 10 s | `medicao.json` |
| Tentativas até um clipe aproveitável | olhar os quadros e o movimento das 3 tentativas |
| Contra o Flow | lado a lado com `assets/flow-clipe-N.mp4` (30 créditos por clipe) |

Clipe aproveitável: mesma personagem e roupa do começo ao fim; sem texto, letra, marca ou objeto moderno; mãos,
rosto e foice sem deformação; a ação do prompt acontece; o desenho não vira foto.

## Limites da comparação

- O LTX parte do primeiro quadro **gerado pelo Flow**: composição e personagem já vêm prontas. Passando no teste,
  o caminho ainda precisa de um gerador de imagem para o quadro inicial.
- Saída em 704x1280 (o Flow entregou 720x1280). Modo `DistilledPipeline` (rápido), não o de produção (`DFR`).
- Termos: LTX-2.x Community License (grátis abaixo de US$ 10 milhões de receita anual; exige avisar que o conteúdo
  é gerado por máquina). Nada daqui entra em episódio sem registro de ativo (`Generated`, emenda da ADR 007, que
  está no PR #246) e sem gate 3.
