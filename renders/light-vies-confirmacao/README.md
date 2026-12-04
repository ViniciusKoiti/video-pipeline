# Piloto visual — Light e a isca da TV

Estudo isolado para o pedido do dono. Composição de 30 segundos, 16:9, 30 fps;
saída em H.264 1920×1080. Sem narração, música ou quadros do anime.
Os personagens são representações simbólicas feitas com o `InkFigure` do kit.
A TV usa perspectiva e sombras em 2D; não é WebGL nem um modelo 3D.

Arquivo: [piloto-light-v1.mp4](piloto-light-v1.mp4). Visão geral:
[quadros-piloto.jpg](quadros-piloto.jpg). Render e arquivo conferidos; não é
aprovação editorial, comprovação de retenção nem autorização de publicação.

## Sequência

| Tempo | Ação |
| --- | --- |
| 0:00–0:08 | Light tranquilo; TV liga e mostra Lind L. Tailor; atenção muda para o desafio. |
| 0:08–0:17 | Irritação, aproximação da mão, escrita e perda do sinal. |
| 0:17–0:24,5 | Mapa do Japão; área de busca diminui em destaque esquemático. |
| 0:24,5–0:30 | Retorno ao personagem; erro 1 e antecipação do erro 2. |

As legendas são texto de estudo, não narração aprovada. EGO é uma metáfora sem
porcentagem; não há contagem de suspeitos. O círculo do mapa não é a fronteira
administrativa de Kanto. Fatos e direitos do episódio completo continuam pendentes.

## Reproduzir

Na pasta `video/`, sem instalar ou atualizar dependências:

```sh
node src/previews/light-vies-confirmacao/check.mjs
node src/previews/light-vies-confirmacao/render.mjs --stills
node src/previews/light-vies-confirmacao/render.mjs
```

Rodar `cpu_probe()` antes e respeitar um render por vez, salvo autorização explícita
do dono para este teste. O script usa um único processo de renderização e reaproveita
o Chromium já em cache no workspace; seu caminho está declarado em `render.mjs`.
Todos os ativos visuais são locais; licenças, procedência e hashes em `licencas.json`.

O teste verifica todos os 900 quadros: ordem da reação, alcance, escrita e
consequência; limite dos ossos; continuidade da mão; contato da caneta com a página;
contraste AA das cores de texto. A revisão visual deve conferir também os PNGs de
início, ações intermediárias e final, além do MP4 completo.

O primeiro teste no navegador revelou arredondamento no `samplePath` da versão
0.9.0: a consulta na ponta de um traço podia retornar `null`. O bundle deste piloto
usa `paths-compat.mjs` para repetir apenas a consulta numericamente adjacente;
se continuar inválida, falha explicitamente. A correção fica restrita a este bundle,
sem alterar o pacote instalado. O teste percorre também as amostras do braço nos
900 quadros. Remover a compatibilidade ao adotar o `samplePath` corrigido do kit.

## Verificação do workspace

- Teste do piloto: passou.
- `npm test` de `video/`: 3 testes passaram.
- Ruff geral: 19 erros de linha longa no arquivo já existente
  `renders/short-hashmap-colisoes-java/gerar.py`; não foi alterado por este piloto.
- Pytest geral: 1719 testes passaram; 8 desmarcados, em 463,46 s.
- Empacotamento Remotion: passou, sem instalar dependências.
- O dono autorizou este piloto em paralelo ao render existente, com um único
  processo de renderização. Sonda de CPU antes da execução: 0,064 s.
- Revisão de quadros: início, TV ligada, irritação, escrita, retirada da mão, mapa
  e fechamento conferidos nas amostras 0, 180, 275, 365, 415, 475, 650, 860 e 899.
  Ajustados o contato da caneta com o braço, a sincronia entre ponta e traço,
  a ordem de desenho do braço sobre a página e a legibilidade dos rótulos.
- Render concluído: 30 s, 1920×1080, 30 fps, H.264/yuv420p, sem áudio, 900 quadros
  decodificados pelo ffprobe, 2.161.830 bytes. Resultado em `verificacao.json`;
  hash do vídeo e dos fontes em `licencas.json`. Tempo deste render: 132 s,
  com outro render ativo; não é benchmark de desempenho.

Nenhum template compartilhado, contrato de episódio, dependência ou gate foi alterado.
