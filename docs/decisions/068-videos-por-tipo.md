# 068 — Pastas por tipo de vídeo em `data/episodes/`

- **Status:** aceita pelo dono em 2026-12-05 ("colocar isso dentro do data/episodes e organizar dessa forma"); o
  merge deste PR confirma o desenho.
- **Data:** 2026-12-05
- **Relaciona-se com:** ADR 006 (portas), ADR 050 (gate do Short), ADR 052 (estado da voz), ADR 064 (pacotes do
  pipeline).

## Contexto

Os Shorts 3D, os do Flow e parte dos de motion nasceram em `renders/`, cada um com uma forma; o `vp short` só
aceita pasta em `data/episodes/`, que tem mais de 200 pastas soltas e fica fora do Git.

## Decisão

1. **Três tipos com pasta própria:** `data/episodes/3d/<id>/` (three.js), `data/episodes/motion/<id>/`
   (montagens do motion-kit) e `data/episodes/flow/<id>/` (clipes gerados). Ensaio longo, corte de longo e o que
   já existe continuam em `data/episodes/<id>/`.
2. **O id não muda e não se repete.** Todo `vp <comando> <id>` acha a pasta nos dois lugares; id em duas pastas é
   erro, e `3d`, `motion` e `flow` não são ids. Sem pasta ainda, o caminho é o de sempre: para um vídeo por tipo,
   crie a pasta no lugar certo antes do primeiro comando. O pacote do gate 4 (`vp short gate --episodio`) com um
   id novo nasce direto em `data/episodes/`; com o id da pasta do vídeo, fica nela.
3. **Git:** nos três tipos entram só os arquivos de texto de que o vídeo é feito (`*.md`, `*.py`, `*.js`, `*.html`,
   `narracao*.json`, `content*.json`, `pausas.json`, `corte.json`, `audio.json`, `sfx.json`, `SHA256SUMS`; no
   Flow, `geracao.txt`). Voz, mídia, tempos (`*.voz.json`), aprovações, registros de publicação, `vendor/` e
   `out/` ficam fora. O repositório é público: não escreva dado pessoal nesses arquivos. Cada tipo tem o seu
   `.gitignore`.
4. **Nada é movido.** O que está em `renders/` e nas pastas soltas de `data/episodes/` continua lá: o registro de
   publicações cita esses caminhos e vários scripts contam as pastas acima para achar a raiz.
5. **O que se repete não mora na pasta do vídeo:** processo vira comando em `app/`; padrão visual usado pela
   segunda vez vira componente do motion-kit.

## Consequências

- Script Python novo nas pastas por tipo passa pelo lint, como em `renders/`.
- Um script que ache a raiz por `parents[n]` precisa de um nível a mais dentro de um tipo.
- A pasta do vídeo mistura o que é versionado e o que não é: apagá-la perde voz e aprovações, que o Git não tem.
