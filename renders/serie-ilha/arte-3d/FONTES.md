# Fontes de arte 3D da série da ilha (baixadas em 2026-12-03)

Todas CC0 1.0. Arquivos em `data/cache/arte-3d/` (fora do Git).

| Pacote | Autor | Onde | Licença conferida em | Identificação |
|---|---|---|---|---|
| Pirate Kit 2.1 (cenário) | Kenney | https://opengameart.org/content/pirate-kit | License.txt do zip | sha256 667ed2caf92954ddb98f7b7cede831fe99ab75063c26b25e23d32715bee9c943 |
| KayKit Adventurers 1.0 (elenco A) | Kay Lousberg | https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0 | LICENSE.txt do repositório | commit 672074b73ba276876a19e8816ecdc5241817ab47 |
| Ultimate Animated Character Pack (elenco B) | Quaternius | https://opengameart.org/content/animated-characters-pack | página do OpenGameArt (o zip não traz licença) | sha256 0295062cbc72da52ee804f39ac38694901a40458011f9b2638fc7ef13ed509da |
| Mini Characters 2.0 (elenco C) | Kenney | https://opengameart.org/sites/default/files/kenney_mini-characters_2.0.zip | License.txt do zip | sha256 add348e98ab9e23d9973c4740ef2c5cceb229c742106aca2d56b30a8f1241bb7 |

## Referências de arte (técnica, não são ativos)

- Ilha estilizada em toon: https://catarinagc.github.io/projects/waterSim.html
- Água estilizada: https://tympanus.net/codrops/2025/03/04/creating-stylized-water-effects-with-react-three-fiber/

## Teste

`saida/v3-kenney.mp4` (8,4 s, só o elenco C, com luz de preenchimento no rosto): o dono disse em 03/12 que o Kenney
pareceu mais legal. `cena-ab.js` guarda a cena antes do elenco C.

`saida/folha-estilos.jpg` (parado) e `saida/v2.mp4` (16,8 s, 1280x720, sem som: 8,4 s de A e 8,4 s de B; ~5 a 10 min
de render). No B, a animação de se abaixar (`PickUp` do FBX) saiu quebrada nesta cena: pernas soltas do chão.
