# Clipes do Nabote ("A Planilha é Tua", "A Vinha Não é Sua", "A Assinatura Fica", "Minha Vinha é Herança"): origem e licença de cada peça

| Peça | Origem | Licença |
|---|---|---|
| `fonts/Anton-Regular.ttf` | github.com/google/fonts (`ofl/anton`) | SIL OFL 1.1 (`fonts/Anton-OFL.txt`) |
| `fonts/Cinzel.ttf` | github.com/google/fonts (`ofl/cinzel`) | SIL OFL 1.1 (`fonts/Cinzel-OFL.txt`) |
| `fonts/IBMPlexMono-Regular.ttf` | github.com/google/fonts (`ofl/ibmplexmono`) | SIL OFL 1.1 (`fonts/IBMPlexMono-OFL.txt`) |
| `marca/brasao.svg` | nabote.com.br/marca/brasao.svg (baixado em 2026-10-08; sem script nem link) | Marca do movimento Nabote; o dono afirmou ter direito de uso (2026-10-08) |
| `letra.json` | Letra do dono, lida da tag `lyrics` do MP3; tempos do Whisper local (`scripts/ferramentas/clipe_tempos.py`) | Do dono |
| `vinha/letra.json` | Letra do dono, lida da tag `lyrics` do MP3; tempos do Whisper large-v3-turbo local (janelas de 30 s, codificador à parte) casados por `scripts/ferramentas/clipe_tempos.py` em 2026-10-15 | Do dono |
| Áudio de "A Vinha Não é Sua" (fora do Git) | `data/clipe/audio/A Vinha Não é Sua (1).mp3`, gerado no Suno pelo dono (id cbb4e493-71bd-408f-b262-ced4e3d2522e, 2026-10-15T13:27:57Z); no render, `video/public/a-vinha-nao-e-sua.mp3` | Termos do plano do Suno; plano não registrado |
| `putas/letra.json` | Letra do dono, lida da tag `lyrics-eng` do MP3; tempos do Whisper large-v3-turbo local (`scripts/ferramentas/clipe_reconhecer.py`) casados por `scripts/ferramentas/clipe_tempos.py` em 2026-11-08 | Do dono |
| Áudio de "A Assinatura Fica" (título de trabalho: "Putas do Legalismo"; fora do Git) | `data/clipe/audio/Putas do Legalismo.mp3` (cópia de `docs/`), gerado no Suno pelo dono (id b61b6931-c23b-4fc5-954e-0c4204ede2dc, 2026-11-08T03:42:14Z); no render, `video/public/putas-do-legalismo.mp3` | Termos do plano do Suno; plano não registrado |
| `heranca/letra.json` e `heranca/ajustes.json` | Letra do dono, lida da tag `lyrics-eng` do MP3; tempos do Whisper large-v3-turbo local casados por `scripts/ferramentas/clipe_tempos.py` em 2026-12-02. Os versos 6–12 (início do verso 1, ~60,2 s) e 25–36 (refrão 1, pelos intervalos do refrão 2) vêm de estimativa, e o dono conferiu de ouvido em 2026-12-02 | Do dono |
| `heranca/letra-completa.json`, `heranca/corte.json` e `heranca/letra.json` | `letra-completa.json` é a saída de `clipe_tempos.py` acima, sem corte. `letra.json` é a mesma letra com a intro cortada pela metade (`scripts/ferramentas/clipe_cortar.py`, 2026-12-02) | Do dono |
| Áudio de "Minha Vinha é Herança" (fora do Git) | `data/clipe/audio/Minha Vinha é Herança.mp3` (cópia de `renders/clipe/vinha/`), gerado no Suno pelo dono (id 8f235ed7-232c-4d0c-9738-87067791565d, 2026-12-02T03:14:20Z); no render, `video/public/minha-vinha-e-heranca.mp3`. Versão com a intro cortada (mesmo áudio, emendas por crossfade): `data/clipe/audio/Minha Vinha é Herança (intro curta).mp3`, no render `video/public/minha-vinha-e-heranca-curta.mp3` | Termos do plano do Suno; plano não registrado |
| Áudio (fora do Git) | `data/clipe/audio/A Planilha é Tua.mp3`, gerado no Suno pelo dono em plano pago (id a20e472e-e6a7-4483-aed0-6f32281c7d6a, 2026-10-08T19:27Z) | Termos do plano pago do Suno; nome do plano ainda não registrado |

Cores do site nabote.com.br. A faixa anterior ("Onde Eu Vou Descansar?", plano gratuito) não entra no clipe.
