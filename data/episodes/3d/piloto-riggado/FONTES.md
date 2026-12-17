# Ativos do piloto riggado (validação, sem ADR)

Piloto autorizado pelo dono em 2026-12-17 ("pode criar mas não precisa fazer ADR, a ideia seria validar"). Nada daqui
vai para produção sem decisão nova. Os arquivos baixados ficam em `data/cache/arte-3d/<pacote>/` (fora do Git, o
repositório é público); aqui fica só o registro. sha256 de cada arquivo em `SHA256SUMS`.

| Ativo | Onde e quando | Autor | Licença conferida | Uso no piloto |
| :--- | :--- | :--- | :--- | :--- |
| `talkinghead/mpfb.glb` (36,8 MB) | https://github.com/met4citizen/TalkingHead/blob/e3facf9551020fa19fdbc9d6abb92f223498abb6/avatars/mpfb.glb, baixado em 2026-12-17 | met4citizen (Mika Suominen), feito com Blender + extensão MPFB | **CC0**: README do repositório, seção de licenças: "Example avatar "mpfb.glb" was created using Blender and MPFB Blender extension. The avatar is licensed under CC0." (linha 371 no commit acima) | personagem (corpo, rosto, 66 formas: 52 ARKit + 14 visemas) |
| `talkinghead/lipsync-pt_br.mjs` | mesmo repositório e commit, `modules/lipsync-pt_br.mjs` | Lucas Boemeke (no repositório de Mika Suominen) | **MIT** (`LICENSE` do repositório, copiado ao lado) | cópia em `short-v1/lipsync-pt_br.js` com o texto da licença no cabeçalho; gera os visemas offline |
| `quaternius-ual/Universal_Animation_Library_Standard.zip` (15 MB) | https://quaternius.itch.io/universal-animation-library, versão Standard grátis ("name your own price", US$ 0, sem login), baixada em 2026-12-17 | Quaternius | **CC0 1.0**: `License.txt` dentro do zip, página do itch ("Asset license: Creative Commons Zero v1.0 Universal") e página do pacote em quaternius.com ("License CC0"). Atenção: o site da Quaternius passou a ter uma licença própria (QAL) para alguns pacotes; este declara CC0 nos três lugares | clipes `Idle_Loop`, `Walk_Loop`, `Walk_Formal_Loop`, `Idle_Talking_Loop`, `Interact`; a versão `_RM` só para medir a passada |
| `piloto-riggado/ator.glb` (17,6 MB) | gerado por `short-v1/converter_blender.py` (Blender 4.5.17) | derivado dos dois acima | CC0 + CC0 | mpfb com texturas reduzidas e os 5 clipes retargetados |
| `polypizza-pantera/black-panther.glb` (96 KB) | https://poly.pizza/m/JcAlAQynld → https://static.poly.pizza/4cfcb654-8fa0-4da4-91ab-9b92f5373cd5.glb, sem login, baixado em 2026-12-17 | Google Data Arts Team | **CC BY-NC-SA 3.0, não serve para o canal.** O Poly Pizza mostra "CC-BY 3.0", mas o rótulo está errado: o modelo é do "3 Dreams of Black" (2011) e a licença do autor diz Attribution-NonCommercial-ShareAlike 3.0 (https://github.com/dataarts/3-dreams-of-black/blob/master/deploy/files/models/LICENSE.txt, lida em 2026-12-17). A ADR 007 proíbe NC e SA, e nenhum crédito resolve isso | onça do `onca-v1/`, só como teste interno. **O vídeo não pode ser publicado** |
| `polypizza-puma/mountain-lion.glb` (93 KB) | https://poly.pizza/m/MKOuVluVBe, baixado em 2026-12-17 | Google Data Arts Team | **CC BY-NC-SA 3.0** (mesma origem e mesma licença da pantera; o "CC-BY 3.0" do Poly Pizza está errado) | **não usado**: é a mesma malha e a mesma animação da pantera (só muda a cor) |
| Kenney Fantasy Town Kit e Mini Characters | já no repositório, `renders/teste-3d/assets/` | Kenney | CC0 (`renders/teste-3d/assets/FONTES.md`) | chão de props e o boneco atual da comparação |
| fala | `data/episodes/3d/rodizio-short-pt/short-v1/narracao-final.wav` + `tempos-final.json`, cena 2 | voz do Caio (Azure, já usada no Short do rodízio) | já registrada no Short do rodízio | recortada por `short-v1/preparar.py`; nenhuma voz nova |

Não usados, de propósito: `brunette.glb`, `avatar.glb`/`avaturn.glb`, `avatarsdk.glb` e `vroid.glb` do TalkingHead
(não comerciais), o esqueleto de gato do Mesh2Motion (o dono pediu "tente outro"), Mixamo e qualquer coisa com conta.

Observações para uma decisão futura (não é ADR):
- correção de 2026-12-17: a moça (`mpfb.glb`) e os clipes da Quaternius são CC0 e cabem na ADR 007; a pantera é
  CC BY-NC-SA e não cabe. Lição: conferir a licença na fonte do autor, nunca no rótulo de um agregador. O 3D, além disso, não passa pelo
  `assets/<id>.json` nem pelo gate 3 hoje;
- a camiseta do `mpfb.glb` traz o logo do MakeHuman: o piloto cobre o logo no shader;
- o `mpfb.glb` é uma mulher jovem; a fala reaproveitada é do Caio (voz masculina). Para produção, gerar no MPFB o
  personagem certo (exige instalar a extensão MPFB no Blender) ou usar o Rocketbox (MIT, re-rig).
