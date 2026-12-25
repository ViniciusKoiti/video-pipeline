# Ep. 3 (123 Milhas): licenças dos ativos (ADR 007)

Todo ativo foi conferido na origem. Nenhum entra sem licença identificada.

| Ativo | Origem | Licença | Verificação |
|---|---|---|---|
| Elenco: vendedor (`male_elegantsuit01`, `shoes03`, `short04`, pele `middleage_caucasian_male`, olhos `low-poly`, sobrancelha `eyebrow001`) | MakeHuman 2 / MPFB, pacote de sistema (cache local) | CC0 | Cabeçalho do `.mhclo`/`.mhmat`: "released as CC0 in september 2020". `gerar_elenco.py` recusa peça sem essa declaração. |
| Elenco: confeiteiro (`male_worksuit01`, `shoes03`, `short03`, pele `middleage_african_male`) | MPFB | CC0 | Mesma conferência. |
| Elenco: viajante (`female_casualsuit02`, `bob01`, pele `young_caucasian_female`) | MPFB | CC0 | Mesma conferência. |
| Textura de olhos (`brown_eye.png`) | MPFB | CC0 (pacote) | Mesmo pacote; sem arquivo separado de licença. |
| Malas, aviões, adereços, palco, letreiros | Modelados em código (`aeroporto.py`, `estudio.py`, `cenas.py`) | Original | Primitivas (caixa, cilindro, octaedro); sem importação de modelo de terceiros. |
| Fontes Lato Heavy e Regular | Google Fonts, licença SIL OFL 1.1 | OFL | Não conferido no arquivo; fonte já usada em outros episódios do projeto. Pendência formal: conferir o `OFL.txt` ao publicar. |
| Voz (narração) | Azure AI Speech, voz pt-BR-Caio, plano F0 (gratuito) | Serviço contratado pelo dono; voz sintética | Usada com chave do `.env` do checkout principal, lida no lugar (`VP_SETTINGS_ROOT`), sem cópia. Descrição informa voz sintética. |
| Efeitos sonoros (`01` a `102`) | earshot, banco de receitas sintetizadas (`sfx_render`) | Generated (ADR 007) | Sintetizados localmente; sem arquivo de terceiros. |
| Helicóptero distante e base sintética (drone) | Removidos da mistura | — | O dono escolheu trocar o fundo por trilha da Biblioteca de Áudio do YouTube. |
| Trilha de fundo: "Spirit of Fire", Jesse Gallagher (instrumental, 608 s, intensidade 3) | Biblioteca de Áudio do YouTube, baixada pelo dono; cópia em `audio/trilha.mp3`, original em `data/music/calmo/ytal-spirit-of-fire.mp3` do checkout principal | YouTube-Audio-Library (só em vídeo publicado no YouTube, ADR 030) | Catálogo marca como `review_status: pending`: o dono confirma na escuta da prévia. Volume 0,22 na mistura, com fade in e out. |
| Expressões faciais (sobrancelha, olho, boca) | MPFB, `data/targets/expression/units/<raça>` (alvos do MakeHuman; `faceunits01` não está instalado) | CC0 (MakeHuman declara os ativos principais em CC0; **não verificado por arquivo**) | Busca na origem: a licença geral do MakeHuman é CC0, mas o pacote de alvos não foi aberto. Pendência: conferir em static.makehumancommunity.org antes de publicar. |

Ativos rejeitados ou fora do fluxo: `rodizio-adulto` (cabeçalho antigo AGPL em alguns arquivos) não foi usado. Pantera/onça de outros episódios (NC) não entram.
