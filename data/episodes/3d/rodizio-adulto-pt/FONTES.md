# Ativos do rodizio-adulto-pt

Tudo aqui é CC0, licença própria do canal (voz, efeitos, música já usados no `rodizio-loop-pt`) ou feito por código.
Nada CC-BY, nada com conta, nada pago. Os arquivos baixados e gerados ficam em `data/cache/` (fora do Git; o repositório
é público). sha256 em `SHA256SUMS`. Licenças lidas em 2026-12-17, na página ou no arquivo do próprio autor. O v2 não trouxe ativo novo.

## Personagens

| O que | Autor | Onde | Licença e onde foi lida | O que mudou |
| :--- | :--- | :--- | :--- | :--- |
| Extensão MPFB 2.0.18 (ferramenta, não aparece no vídeo) | Joel Palmius e comunidade MakeHuman | https://extensions.blender.org/add-ons/mpfb/ (sha256 igual ao publicado pela loja) | GPL-3.0 no código (seção B do `LICENSE.md` do mpfb2: https://github.com/makehumancommunity/mpfb2/blob/master/LICENSE.md). Sobre a saída vale a seção D do mesmo arquivo: renders, capturas e arquivos exportados não levam a licença do programa, e os autores não reivindicam nada sobre eles | instalada só em `data/cache/blender-mpfb` (`BLENDER_USER_RESOURCES`), sem tocar no Blender do dono |
| Malha base do corpo (`base.obj`), alvos de forma (`data/targets/`) e esqueleto (`data/rigs/`) | MakeHuman Team | dentro do próprio zip da extensão MPFB 2.0.18 (`data/cache/arte-3d/mpfb/zips/add-on-mpfb-v2.0.18.zip`) | **CC0 1.0**, seção C do mesmo `LICENSE.md` ("the base mesh and proxies", "targets and modifiers", "rigs, poses and expressions"; texto legal em `LICENSE.ASSETS.md`) | proporções de cada pessoa (`arte/`), pele coberta pela roupa retirada |
| Pele, cabelo (`short02`, `short04`, `long01`, `afro01`), olhos, sobrancelhas, cílios, dentes, língua, roupas (`male_casualsuit01`, `03`, `05`, `female_casualsuit01`, `female_elegantsuit01`) e sapatos (`shoes01`, `shoes03`) | MakeHuman (Data Collection AB, Joel Palmius, Jonas Hauquier) | pacote `makehuman_system_assets_cc0.zip`, https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html | **CC0**, escrito no cabeçalho de cada peça usada ("explicitly released as CC0 in september 2020"; conferido em todas) | pele misturada, íris recolorida (a castanha original é vermelha), camisa do cliente em azul, roupa do garçom em camisa branca, colete e calça preta (`arte/peles.py`) |
| Pele masculina negra, normal e brilho | Mindfront (Suécia) | pacote `skins02_cc0.zip`, https://static.makehumancommunity.org/assets/assetpacks/skins02.html | **CC0**, escrito dentro da própria imagem ("License: CC0, creativecommons.org/publicdomain/zero/1.0") e na página do pacote | misturada à pele clara (64% no garçom, 14% no cliente); o relevo e o brilho servem aos dois |
| 52 expressões ARKit e 14 visemas | Mika Suominen | pacotes funcionais `faceunits01.zip` e `visemes02.zip`, https://static.makehumancommunity.org/assets/assetpacks.html | **CC0**, campo `license` de cada forma em `packs/faceunits01.json` e `visemes02.json` | nenhuma |
| Clipes `Idle_Loop`, `Walk_Loop`, `Walk_Formal_Loop`, `Idle_Talking_Loop`, `Sitting_Idle_Loop`, `Sitting_Talking_Loop` | Quaternius, Universal Animation Library (Standard) | https://quaternius.itch.io/universal-animation-library (baixado no piloto) | **CC0**: `License.txt` do zip, página do itch e do autor (ver `../piloto-riggado/FONTES.md`) | levados para o esqueleto do MPFB (`arte/retarget.py`) |

Peças de terceiros que **saíram** por dúvida de licença, mesmo estando em pacote marcado CC0: o material de camisa branca
e o cabelo grisalho de Margaret Toigo (o arquivo traz um cabeçalho antigo "licensed AGPLv3"), a pele com barba de
jartur69 e a pele "Aksel" (a página do autor saiu do ar e o arquivo não declara a licença). A camisa, a barba e o cabelo
grisalho foram refeitos por código a partir das peças do sistema.

## Cenário e objetos

| O que | Autor | Onde | Licença | O que mudou |
| :--- | :--- | :--- | :--- | :--- |
| Salão: panorama "Warm Restaurant Night" (4k) | Greg Zaal (foto) e Jarod Guest (tratamento), Poly Haven | https://polyhaven.com/a/warm_restaurant_night | **CC0**: https://polyhaven.com/license ("All our assets are licensed as CC0"; trabalho próprio do Poly Haven) | branco corrigido, desfocado; também é a luz de reflexo |
| Cadeira "Dining Chair 02" | James Ray Cock, Poly Haven | https://polyhaven.com/a/dining_chair_02 | **CC0**, mesma página | malha reduzida a 5.200 faces, textura de 512 |
| Madeira do tampo "Oak Wood Planks" | Dimitrios Savva, Poly Haven | https://polyhaven.com/a/oak_wood_planks | **CC0**, mesma página | escurecida |
| Trama "Rough Linen" (relevo do avental e do guardanapo) | colormass e Rico Cilliers, Poly Haven | https://polyhaven.com/a/rough_linen | **CC0**, mesma página | nenhuma |
| Picanha (peça e fatia), linguiça, frango, pudim, garrafa, rótulo, pratos, talheres, espetos, mesa, piso da vista de cima, avental | originais, por código | `arte/comidas.py`, `arte/avental.py`, `short-v1/objetos.js` | originais do canal | o rótulo da garrafa é um desenho sem marca nem texto |

Baixados e não usados (ficam só no cache): `warm_restaurant`, `wine_bottles_01`, `strawberry_chocolate_cake`,
`wood_table_001`, `wood_floor_worn` (todos CC0 do Poly Haven) e os pacotes CC0 `bodyparts05`, `eyebrows01`,
`eyelashes01`, `hair01`, `pants01`, `shirts01`, `shoes01`, `suits01`, `system_clothes_materials01` e
`system_hair_materials01` do MakeHuman.

## Som e letra (sem mudança)

| O que | Origem |
| :--- | :--- |
| Voz do Caio (`narracao-final.wav`) e tempos (`tempos-final.json`) | cópia do `rodizio-loop-pt/short-v1/`; nenhuma voz nova |
| 48 efeitos | SFX Kit (CC0), os mesmos arquivos, tempos e ganhos do v2 |
| "Champion" (Telecasted), só no `v2-champion.mp4` (e no `v1-champion.mp4`) | Biblioteca de Áudio do YouTube: **só vale no YouTube** |
| Letras: Inter Variable 4.001 (`fonte.woff2`, a mesma do `rodizio-loop-pt`) | Rasmus Andersson, https://github.com/rsms/inter; **SIL Open Font License 1.1**, uso comercial liberado; nome e versão lidos no próprio arquivo |
