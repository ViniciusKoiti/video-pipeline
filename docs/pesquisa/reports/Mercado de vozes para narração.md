# Três motores disputam a voz do dono

Em novembro de 2026, nenhum motor de voz tem prova pública de que narra com emoção em português do Brasil, então a escolha só fecha no ouvido. Mesmo assim, o mercado já separa três candidatos que valem um teste cego contra o Chatterbox atual. O primeiro é o **ElevenLabs Eleven v4 com clone da voz do dono**: lidera os placares cegos (medidos em inglês) e tem o controle por trecho mais rico, por **US$ 22–40 por mês**. O segundo é o **Gemini 3.8 Flash TTS com replicação da voz**, que dá estilo livre por fala e aceita as mesmas marcas `<short pause>` que o projeto já usa, por **~US$ 3,40 por mês em 2026 e ~US$ 6,70 em 2027**. O terceiro é o **Higgs TTS 3**, de pesos abertos, que roda no próprio Modal com 21 tags de emoção por **~US$ 2–5 de GPU por mês**; é o único em que a gravação de referência não sai do volume privado, em troca de um crédito obrigatório à Boson AI em cada vídeo. A troca tem urgência porque a Resemble aposentou o Chatterbox em agosto de 2026 e saiu do mercado de voz, e o motor atual não recebe mais correções. A diferença de custo entre as opções, de dezenas de dólares por mês, é pequena perto da locução humana, que no volume do canal custaria ~R$ 5.500 por mês. O que separa as opções é o risco de enviar a gravação da voz do dono a terceiros e o resultado do teste cego. Um achado muda a própria pergunta: os poucos estudos em pt-BR mostram que clonar a partir de áudio de referência achata a emoção em vários sistemas e que a prosódia emocional é o ponto fraco de todos, por isso o teste inclui a leitura do próprio dono como referência escondida. Nenhuma das quatro pesquisas por trás deste relatório ouviu um único arquivo de áudio: tudo vem de documentação, tabelas de preço, licenças, artigos e placares de terceiros.

*Todas as páginas citadas foram acessadas em 18/11/2026. Preços em dólar, de tabela, sem impostos. "(secundária)" marca fonte que não é do fornecedor nem documento oficial. Cenário de custo: ~104 min de longos (3 × 8 min × 4,33 semanas) mais ~15 min de fala nova em Shorts (premissa minha, não medição) ≈ 120 min finais por mês; com 2× de retomadas, ~240 min gerados ≈ 216 mil caracteres, a 900 caracteres por minuto.*

## Nenhum placar ouviu português, e o Chatterbox saiu de linha

O mercado de voz trocou de mãos em 2026. O README oficial do Chatterbox diz que, "as of August 2026, Chatterbox is retired research and is no longer maintained", e que o código fica como arquivo MIT, sem suporte nem versão paga ([README do Chatterbox](https://github.com/resemble-ai/chatterbox)). A própria Resemble declara "We're not selling voice AI to new customers" e passou a fazer detecção de deepfake ([Resemble](https://www.resemble.ai/resources/why-a-former-voice-ai-company-went-all-in-on-deepfake-detection)). O TTS da Hume (Octave) teve fim anunciado para 13/11/2026; o dado vem de um resumo de busca do changelog, cuja página não foi aberta ([Hume changelog](https://dev.hume.ai/voice/changelog)). O PlayHT fechou depois da compra pela Meta, segundo concorrentes ([Stork.AI, secundária](https://www.stork.ai/blog/playht-alternatives-2026)). Os três modelos da Speech API da OpenAI, inclusive o `gpt-4o-mini-tts`, "will shut down on January 6, 2027" ([guia de TTS da OpenAI](https://developers.openai.com/api/docs/guides/text-to-speech)). No sentido contrário chegaram o **Eleven v4** em 28/09 ([changelog da ElevenLabs](https://elevenlabs.io/docs/changelog/2026/9/28)), o **Fish Audio Drama 3** em 13/10 ([blog da Fish](https://fish.audio/blog/fish-audio-drama-3/)), o **Gemini 3.8 Flash TTS** em setembro ([AI Studio](https://aistudio.google.com/docs/speech-generation)), as vozes pt-BR do **Azure MAI-Voice-2.1**, ainda em preview ([Azure MAI](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/mai-voices)), e o **Higgs TTS 3** de pesos abertos ([card do Higgs TTS 3](https://huggingface.co/bosonai/higgs-tts-3-4b)).

Os placares que todo guia cita não medem português. O Speech Arena da Artificial Analysis compara por voto cego as vozes nativas de cada provedor, e o único filtro de sotaque é US ou UK ([Artificial Analysis](https://artificialanalysis.ai/text-to-speech/leaderboard)). O TTS Arena do Hugging Face aceita textos "English-only for now" ([TTS Arena 2.0](https://tts-agi-tts-arena-v2.hf.space/about)). O topo em 18/11 (Eleven v4 com Elo 1341, Cartesia Sonic 3.6 com 1295, Speechify Simba 3.5 com 1293, Gemini 3.8 Flash TTS com 1283, Fish Drama 3 com 1279, Inworld TTS-2 com 1270) só serve para escolher quem entra no teste. Para comparação, o Azure Neural, família da voz Antonio que o canal testou, aparece em 81º lugar, e o Chirp 3 HD em 65º ([Artificial Analysis](https://artificialanalysis.ai/text-to-speech/leaderboard)).

A evidência acadêmica em pt-BR é pequena e aponta na mesma direção da queixa do dono. No corpus Tagarela (2.800 h de podcasts brasileiros), o Chatterbox treinado chegou a **MOS 4,18, contra 4,23 do áudio real, mas com WER de 31%**: soa natural em média e erra muitas palavras ([arXiv 2603.15326](https://arxiv.org/html/2603.15326)). Um estudo da UFMT com cinco ferramentas concluiu que "two challenges persisted across all approaches: emotional prosody and PT-BR phonemes absent from English". No XTTS-v2 e no F5-TTS, o clipe de referência emotivo "atenuava sistematicamente os extremos prosódicos". Na ElevenLabs, reticências e prefixos como "Com voz muito assustada:" tiveram efeito "detectável em tristeza e cansaço, porém nulo para medo e surpresa". E a conversão de voz (RVC) melhorou com voz humana na entrada e piorou com saída de TTS ([SOL/SBC](https://sol.sbc.org.br/index.php/stil/article/download/44625/44388/)). Daí sai uma hipótese: parte do "sem sentimento" pode vir da clonagem por referência em geral, não só do Chatterbox.

Dois detalhes locais completam o quadro. O `config/providers.toml` usa o Chatterbox Multilingual V3 genérico (`model = "v3"`, idioma `pt`), e não o **pacote oficial pt-BR** que a Resemble publicou sob MIT ([card pt-BR](https://huggingface.co/ResembleAI/Chatterbox-Multilingual-pt-br)). O ganho que a Resemble declara para ele é modesto e fala de inteligibilidade, não de emoção: CER de 3,85% para 3,01–3,77% ([post da Resemble](https://www.resemble.ai/resources/chatterbox-multilingual-v3-tts-with-embedded-watermarking-for-25-languages)). Já o estilo configurado para o Gemini pede literalmente "tom calmo, informativo e neutro", então qualquer novo teste do Gemini precisa trocar isso por um estilo por cena. Seis perguntas ficam sem resposta em qualquer página, e só o teste cego as decide. A primeira é se o sotaque sai brasileiro nos modelos que só declaram `pt` genérico (Eleven v4, Drama 3, Gemini 3.8, Higgs). A segunda é se tags e estilos funcionam com texto em pt-BR. A terceira é se a voz replicada do Gemini aceita `style`. A quarta é se um clone feito com 1–2 min de áudio carrega emoção ou a achata. A quinta é se o pacote pt-BR muda a prosódia. A sexta é se algum motor chega perto da leitura do dono.

## Quinze motores comparados pelo que importa ao canal

As duas tabelas separam o que se ouve (sotaque, controle de emoção, clonagem) do que se paga e se assina. "Elo" é o placar em inglês citado acima. Nenhuma linha tem medida de qualidade em pt-BR.

**Tabela 1. Qualidade, emoção e clonagem**

| Motor (modelo atual) | Sotaque pt-BR declarado | Sinal de qualidade | Emoção e ênfase por trecho | Clonagem da voz do dono e termos |
| :--- | :--- | :--- | :--- | :--- |
| **ElevenLabs Eleven v4** (mais v3, Multilingual v2 e Voice Changer) | v4 e v3: só "Portuguese (pt)". Multilingual v2 e Voice Changer: "Portuguese (Brazil, Portugal)" | Elo 1341 (1º) | Tags livres entre colchetes (`[whispers]`, `[Softening, reflective]`), CAIXA ALTA = ênfase, reticências e travessões. Sem SSML `break`. "Tag-following is improved but not perfect" | IVC com 1–2 min (a partir do Starter). PVC com 30–180 min, verificação e só da própria voz (a partir do Creator); o v4 é o recomendado para PVC. O clone não pode ser exportado |
| **Fish Audio Drama 3** (API e pesos abertos) | "83 languages", sem nomear o português. Um teste de terceiro relata empate com o v4 em clonagem em português (secundária) | Elo 1279 (7º) | Direção livre entre colchetes, `<emphasis>` só nas palavras marcadas, troca de tom no meio da frase | Clona com 10–15 s, sem verificação documentada. Uso comercial de "verified voices (that you own)" no plano pago |
| **MiniMax speech-2.8-hd** | `language_boost` "Portuguese", sem variante | Fora do top 20 | Um parâmetro `emotion` por requisição (o 2.8 não aceita `whisper`), interjeições, pausa exata `<#x#>` | US$ 1,50 por clone, com 10 s a 5 min de áudio. **Apagado após 7 dias sem uso** |
| **Cartesia Sonic 3.6** | `pt`; aceita locale regional, mas a lista não foi publicada | Elo 1295 (4º) | Tags de emoção, velocidade e volume em beta. "Emotion control is highly experimental" | Instantânea com 10–60 s, um idioma por clone. PVC com 30+ min só no plano Startup. Não menciona consentimento |
| **Speechify Simba 3.5** | pt-BR e pt-PT declarados (resumo de busca) | Elo 1293 (5º) | Só "SSML" listado | Nos planos Starter e Pro. Devolve 403 onde a clonagem não é permitida (Brasil não verificado) |
| **Inworld Realtime TTS-2** | "200+ languages", português não nomeado | Elo 1270 (9º) | "Steering", sem descrição | Instantânea, sem mínimo publicado |
| **Google Gemini 3.8 Flash TTS** | Linha "Portuguese" sem variante, mas o consentimento aceita "Portuguese (Brazil)" | Elo 1283 (6º) | `style` livre por turno, `<short pause>`, `<sigh>`, `<whispers>`, CAIXA ALTA | Replicação com 10–30 s mais frase de consentimento em pt-BR, Paid Tier 1, sem allowlist. Não diz se a voz replicada aceita `style` |
| **Azure MAI-Voice-2.1** (preview) | Vozes pt-BR Caio, Luana, Pedro, Rafael, Harper, Grant | Sem Elo (o MAI-Voice-1 está em 83º) | `express-as` com 19 estilos em Caio e Luana (`fearful`, `softvoice`, `hopeful`…) | Clonagem só com Limited Access |
| **Azure Neural e DragonHD** | pt-BR (Antonio, Francisca, Thalita, Macerio…) | HD 2.5 em 35º, Neural em 81º | Antonio não tem nenhum estilo. DragonHD só tem emoção automática | Personal Voice só com Limited Access |
| **Google Chirp 3 HD** | `pt-BR` em GA | Elo 1062 (65º) | Só pausas e velocidade | Instant Custom Voice só com allowlist |
| **Amazon Polly generativo** | pt-BR (Camila, Carolina, Leo) | Elo 1063 (64º) | `prosody`, sem estilos | Brand Voice sob consulta |
| **OpenAI gpt-4o-mini-tts** | "Portuguese"; vozes "optimized for English" | Fora do placar | `instructions` livres | Só para clientes elegíveis. **Sai do ar em 06/01/2027** |
| **Chatterbox ML V3** (atual) e **pacote pt-BR**, ambos no Modal | V3: `pt` genérico. Pacote: pt-BR oficial | MOS 4,18 contra 4,23 do áudio real; WER 31% (Tagarela) | `exaggeration` e `cfg_weight`, globais; tags só no Turbo, em inglês | Clona pela referência, que fica no volume do Modal |
| **Higgs TTS 3** (Modal) | Português na faixa "production-quality", com as bandeiras de Portugal e do Brasil juntas | Sem Elo | Tags `<\|categoria:valor\|>`: 21 emoções, 3 estilos, 9 efeitos, prosódia (pausa, tom, velocidade, entrega) | Clona; a transcrição da referência "materially improves cloning fidelity". Exige consentimento verificável e registrado |
| **Qwen3-TTS 1.7B** e **VoxCPM2** (Modal) | Português sem variante. No Qwen, WER 1,5 e similaridade 0,817 em pt, medidos pelos autores | Sem Elo | Qwen: `instruct` só nos modelos que não clonam. VoxCPM2: orientação de estilo na clonagem, com resultado que varia entre execuções | Clonam |

Fontes da Tabela 1:
- ElevenLabs: [modelos](https://elevenlabs.io/docs/overview/models), [prompting v4](https://elevenlabs.io/docs/best-practices/prompting/eleven-v4), [clonagem](https://elevenlabs.io/docs/product-guides/voices/voice-cloning)
- Fish: [Drama 3](https://fish.audio/blog/fish-audio-drama-3/), [planos](https://fish.audio/plan/), [Magica, secundária](https://magica.com/news/fish-audio-drama-3-open-weights-commercial-limits)
- MiniMax: [API T2A](https://platform.minimax.io/docs/api-reference/speech-t2a-http), [preços](https://platform.minimax.io/docs/guides/pricing), [clonagem](https://platform.minimax.io/docs/api-reference/voice-cloning-clone)
- Cartesia: [Sonic 3.6](https://docs.cartesia.ai/build-with-cartesia/tts-models/latest), [clonagem](https://docs.cartesia.ai/build-with-cartesia/capability-guides/clone-voices), [tags](https://docs.cartesia.ai/build-with-cartesia/capability-guides/ssml-tags)
- Speechify: [preços](https://speechify.ai/pricing), [modelos](https://speechify.ai/models)
- Inworld: [preços](https://inworld.ai/pricing)
- Gemini: [geração de fala](https://aistudio.google.com/docs/speech-generation), [replicação](https://aistudio.google.com/docs/voice-replication)
- Azure: [MAI](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/mai-voices), [idiomas](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=tts), [HD](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/high-definition-voices)
- Chirp: [docs](https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd)
- Polly: [vozes](https://docs.aws.amazon.com/polly/latest/dg/available-voices.html)
- OpenAI: [guia](https://developers.openai.com/api/docs/guides/text-to-speech), [vozes custom](https://developers.openai.com/api/docs/guides/custom-voices)
- Chatterbox: [README](https://github.com/resemble-ai/chatterbox), [Tagarela](https://arxiv.org/html/2603.15326)
- Higgs: [card](https://huggingface.co/bosonai/higgs-tts-3-4b)
- Qwen3: [GitHub](https://github.com/QwenLM/Qwen3-TTS)
- VoxCPM2: [GitHub](https://github.com/OpenBMB/VoxCPM)

**Tabela 2. Licença, preço, limites e API** (preço por minuto calculado a ~900 caracteres por minuto, sobre a tabela de cada fornecedor)

| Motor | Uso comercial e YouTube monetizado | Preço por minuto | Plano mínimo útil | Limites que importam | API |
| :--- | :--- | :--- | :--- | :--- | :--- |
| ElevenLabs | Todo plano pago, menos "Beta Services". O Free não permite. Conteúdo gerado durante a assinatura vale para sempre; gerado fora dela, não | v4 pela API ~US$ 0,072; excedente de plano ~US$ 0,18; Voice Changer US$ 0,12 | Starter US$ 6 (IVC, comercial, ~30 min); Creator US$ 22 (PVC). No 1º mês, US$ 1 e US$ 11 | 10.000 caracteres por pedido no v4 (5.000 no v3); Voice Changer até 5 min por pedido | Sim |
| Fish Audio | Plus permite. O Free se contradiz na própria página. Pesos do Drama 3: comercial abaixo de US$ 500 mil de receita por ano | drama-3 ~US$ 0,045 (~US$ 0,009 na promoção até 30/11); s2.1-pro ~US$ 0,014 | Plus US$ 15 (até 200 min) | 15.000 caracteres por geração no Plus; concorrência 5 | Sim |
| MiniMax | Termos comerciais não extraídos | 2.8-hd ~US$ 0,09; turbo ~US$ 0,054 | Pago por uso ou pacote de US$ 5 | Menos de 10.000 caracteres; o link de saída vale 24 h | Sim |
| Cartesia | Do Pro para cima | ~US$ 0,06 no excedente | Pro US$ 5 (100 mil créditos); PVC no Startup, US$ 49 | Concorrência 3 no Pro | Sim |
| Speechify | Ambíguo nos planos pagos | ~US$ 0,0135 (a partir de 21/11) | Starter US$ 10 (1,3 M caracteres) | Não publicados | Sim |
| Inworld | On-Demand já inclui licença comercial | ~US$ 0,0225 | US$ 0 de mensalidade | Concorrência 5 | Sim |
| Gemini 3.8 Flash TTS | Google "won't claim ownership". No pago, não treina com os dados; no grátis, treina e tem revisão humana | US$ 0,0135 em 2026, US$ 0,027 em 2027 | Paid Tier 1 (exigido pela replicação) | Relato de 100 requisições por dia, depois "resolved"; "(Preview)" no Cloud TTS | Sim |
| Azure MAI-Voice-2.1 | Preview "not recommended for production workloads". O Code of Conduct exige divulgar a voz sintética | ~US$ 0,02 (inferido da linha Neural HD) | Pago por uso | Vozes HD só em tempo real | Sim |
| Chirp 3 HD | Sem restrição encontrada | US$ 0,027; 1 M caracteres grátis por mês | Grátis | — | Sim |
| Polly generativo | "your Polly output belongs to you" | US$ 0,027 | 100 mil caracteres grátis por mês no 1º ano | 3.000 caracteres por chamada síncrona | Sim |
| OpenAI | Exige avisar o ouvinte de que a voz é de IA | Não calculável | — | 4.096 caracteres; sai do ar em 06/01/2027 | Sim |
| Chatterbox no Modal | MIT; marca d'água Perth em toda saída | ~US$ 0,010 de GPU (T4) | Crédito de US$ 30 por mês do Modal | Aposentado em agosto de 2026 | Própria |
| Higgs TTS 3 no Modal | Creator Use Grant: monetizar em canal próprio, com crédito obrigatório | ~US$ 0,010 (H100) | Crédito do Modal | 4–5B parâmetros; VRAM não publicada | Própria |
| Qwen3-TTS e VoxCPM2 no Modal | Apache-2.0 (licença dos pesos do Qwen a conferir) | Na ordem de US$ 0,01 | Crédito do Modal | VoxCPM2 com ~8 GB de VRAM | Própria |

Fontes da Tabela 2:
- ElevenLabs: [publicação](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform), [planos](https://elevenlabs.io/pricing), [API](https://elevenlabs.io/pricing/api)
- Fish: [planos](https://fish.audio/plan/), [API](https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits)
- MiniMax: [preços](https://platform.minimax.io/docs/guides/pricing)
- Cartesia: [preços](https://cartesia.ai/pricing)
- Speechify: [preços](https://speechify.ai/pricing)
- Inworld: [preços](https://inworld.ai/pricing)
- Gemini: [preços](https://aistudio.google.com/docs/pricing), [termos](https://aistudio.google.com/docs/terms), [Cloud TTS](https://cloud.google.com/text-to-speech/pricing), [fórum](https://discuss.ai.google.dev/t/gemini-3-8-flash-tts-api-enforces-100-rpd-despite-ai-studio-showing-10k-rpd/187223)
- Azure: [Retail Prices API](https://prices.azure.com/api/retail/prices), [Code of Conduct](https://learn.microsoft.com/en-us/legal/ai-code-of-conduct)
- Polly: [FAQ](https://aws.amazon.com/polly/faqs/), [preços](https://aws.amazon.com/polly/pricing/)
- Modal: [preços](https://modal.com/pricing)
- Higgs: [LICENSE](https://huggingface.co/bosonai/higgs-tts-3-4b/raw/main/LICENSE)

Dois custos dessa tabela são cálculos meus. O do Chatterbox no Modal sai da medição registrada em `docs/decisions/024-voz-clonada-no-modal.md` (8,7 s de áudio gerados em 9,2 s numa T4) vezes o preço da T4. O do Higgs sai do RTF de 0,147 numa H100, informado no card.

A tabela elimina quase todo mundo antes de qualquer escuta. Um grupo cai pela licença não comercial, que esbarra na mesma regra do projeto que veta ativo NC no render. São eles o XTTS-v2 ("only non-commercial use of a machine learning model and its outputs", [LICENSE](https://huggingface.co/coqui/XTTS-v2/raw/main/LICENSE.txt)), o ajuste fino F5-TTS pt-BR em CC-BY-NC ([card](https://huggingface.co/firstpixel/F5-TTS-pt-br)), o Voxtral em CC BY-NC ([card](https://huggingface.co/mistralai/Voxtral-4B-TTS-2603)) e o Fish S2 Pro com Research License ([card](https://huggingface.co/fishaudio/s2-pro)). OpenAI e Hume caem pelo calendário. Chirp 3 HD, Polly e a voz Antonio caem pela falta de controle de emoção. O Azure MAI-Voice-2.1 tem os estilos certos em pt-BR, mas está em preview e só oferece vozes de catálogo, porque clonar exige aprovação de Limited Access. O MiniMax aceita um estado emocional por chamada, o que obriga a picar a narração em pedaços. A Cartesia chama o próprio controle de emoção de "highly experimental". A Speechify não documenta emoção e deixa a licença comercial ambígua, e a Inworld nem nomeia o português. Entre os modelos abertos, o `instruct` do Qwen3-TTS não vale para a voz clonada, e o VoxCPM2 fica como alternativa Apache ao Higgs.

## ElevenLabs, Gemini e Higgs: de US$ 3 a US$ 40 por mês

Os três finalistas cobrem perfis diferentes de custo e de risco, e os três clonam a voz do dono. Isso importa por dois motivos de plataforma. Primeiro, o YouTube dispensa o rótulo de conteúdo sintético para "cloning one's own voice to create voice overs or dubs" ([YouTube Help](https://support.google.com/youtube/answer/14328491?hl=en)). Segundo, a política de monetização bloqueia "AI-generated personas to deliver information on sensitive topics", com o exemplo de um "AI doctor" ([YouTube Help](https://support.google.com/youtube/answer/1311392?hl=en)). Num canal para jovens com desânimo profundo, uma voz de catálogo no papel de conselheira chega mais perto desse exemplo do que a voz do próprio dono.

| Opção | Conta (240 min gerados ≈ 216 mil caracteres) | Custo mensal 2026 | 2027 |
| :--- | :--- | :--- | :--- |
| **ElevenLabs Eleven v4 com clone** (Creator) | US$ 22 mais excedente, conforme a página que valer (121 mil créditos ou 275 mil caracteres incluídos) | **US$ 22 a ~39** (US$ 11 no 1º mês) | Sem aumento anunciado |
| **Gemini 3.8 Flash TTS com replicação** | 14.400 s × 25 tokens = 360 mil tokens × US$ 9 por milhão, mais texto ≤ US$ 0,11 | **~US$ 3,40** | **~US$ 6,70** (a tabela dobra em 01/01/2027) |
| **Higgs TTS 3 no Modal** (H100) | 240 min × RTF 0,147 × US$ 0,0658 por minuto de GPU | **~US$ 2,30**, mais arranques a frio não medidos | Igual |
| Fish Drama 3 pela API (4º lugar) | ~225 mil bytes × US$ 50 por milhão | ~US$ 11 (~US$ 2 na promoção até 30/11) | — |
| Chatterbox pacote pt-BR (linha de base) | 240 min × ~US$ 0,010 numa T4 | ~US$ 2,50, mais arranques | Igual |
| Voice Changer da ElevenLabs (o dono grava) | 120–240 min convertidos × US$ 0,12 | ~US$ 14–29 pela API, ou dentro do Creator (~183 min incluídos) | — |
| Locução humana (contraste) | ~110 min × R$ 50 | ~R$ 5.500 (secundária) | — |

Fontes: [ElevenLabs, planos](https://elevenlabs.io/pricing) e [API](https://elevenlabs.io/pricing/api); [Gemini, preços](https://aistudio.google.com/docs/pricing); [Modal](https://modal.com/pricing); [card do Higgs](https://huggingface.co/bosonai/higgs-tts-3-4b); [Fish, API](https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits); [Vintepila, secundária](https://www.vintepila.com.br/servicos/musica-e-audio/eu-vou-fazer-locucao-para-o-seu-comercial-ou-video/).

### ElevenLabs Eleven v4: o mais forte no papel, e o mais caro

A ElevenLabs junta o melhor Elo do mercado e o controle por trecho mais bem documentado: tags livres como `[Softening, reflective]`, **CAIXA ALTA para ênfase** (a mesma convenção que o dono já usa para pedir peso numa palavra) e pontuação como direção ("Ellipses slow a line down, dashes cut a speaker off mid-sentence", [blog do v4](https://elevenlabs.io/blog/emotional-text-to-speech-with-eleven-v4)). A mesma assinatura inclui o **Voice Changer**, o único speech-to-speech com pt-BR nomeado e preço claro ([modelos](https://elevenlabs.io/docs/overview/models)), que serve de plano B se o texto sozinho não render emoção.

Os pontos fracos são concretos. O v4 só declara "Portuguese (pt)"; o único modelo da casa que nomeia o Brasil é o Multilingual v2, justamente o menos expressivo. O guia avisa que entregas ausentes dos dados de treino da voz saem com menos confiança ([prompting v4](https://elevenlabs.io/docs/best-practices/prompting/eleven-v4)), ou seja, um clone feito com referências monótonas tende a continuar monótono. A PVC recomendada para o v4 pede **30 a 180 min de gravação**, bem mais do que existe hoje em `data/voice-references/`; a IVC roda com 1–2 min. As duas páginas de preço se contradizem sobre o que o Creator inclui. E falta confirmar no painel que o v4 não está classificado como "Beta Services", cuja saída "cannot be used for any commercial purpose" ([publicação](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform)).

### Gemini 3.8 Flash TTS com replicação: o mais barato com estilo por fala

O Gemini cabe no pipeline com pouco atrito. Aceita `style` em linguagem livre por turno, marcas inline como `<short pause>` (a sintaxe que o `vp check` já exige) e CAIXA ALTA para ênfase ([AI Studio](https://aistudio.google.com/docs/speech-generation)). A replicação pede um clipe de 10–30 s e uma frase de consentimento que aceita "Portuguese (Brazil)", sem allowlist, a partir do Paid Tier 1 ([replicação](https://aistudio.google.com/docs/voice-replication)). E o projeto já tem o adapter configurado com `gemini-3.8-flash-tts`.

Dois riscos decidem essa opção. O primeiro: **nenhuma página diz se a voz replicada aceita o mesmo `style` por turno**. Se não aceitar, o Gemini vira só a Charon com estilo, que o canal já conhece. O segundo: **o 3.8 aparece como "(Preview)"** na tabela do Cloud TTS, e há um relato de cota de 100 requisições por dia antes de o Google dizer que corrigiu ([fórum](https://discuss.ai.google.dev/t/gemini-3-8-flash-tts-api-enforces-100-rpd-despite-ai-studio-showing-10k-rpd/187223)). A própria documentação acrescenta duas restrições: em transcrições não inglesas, as tags inline seguem em inglês, e "extra prompt text increases drift", o que pune estilos longos.

### Higgs TTS 3 no Modal: a única opção em que a gravação fica onde está

O Higgs é o único candidato que reúne português na faixa de qualidade de produção, clonagem e tags de emoção por trecho (21 emoções, mais pausas e entrega no ponto exato). Ele roda na conta do Modal que o canal já usa, por **cerca de US$ 0,01 por minuto de áudio** numa H100 ([card](https://huggingface.co/bosonai/higgs-tts-3-4b); [Modal](https://modal.com/pricing)). A licença base é "Research and Non-Commercial", mas a **Creator Use Grant** libera explicitamente "ad-supported, sponsored, subscription, or otherwise monetized creator channels" no canal próprio, sem teto de inscritos nem de receita. Em troca, exige crédito "displayed prominently together with the content" e registro do consentimento de quem empresta a voz ([LICENSE](https://huggingface.co/bosonai/higgs-tts-3-4b/raw/main/LICENSE)).

Os riscos aqui são de outra natureza. O card não traz nenhum número por idioma, então as tags podem não funcionar em português. O modelo tem 4–5B parâmetros, sem VRAM oficial publicada, e o tempo de arranque a frio numa H100 não foi medido. E a integração fica por conta do projeto: deploy novo, tradutor de marcação e emenda da ADR 024.

### O quarto lugar e o caminho fora da tabela

O **Fish Drama 3** tem a direção mais flexível do mercado, porque troca de tom no meio da frase e dá ênfase só às palavras marcadas, e é barato. Fica fora do pódio por dois motivos: nenhuma fonte primária confirma o português, e a clonagem sobe a gravação sem verificação documentada ([blog da Fish](https://fish.audio/blog/fish-audio-drama-3/)). Entra no teste como curinga barato.

O caminho fora da tabela é o que a evidência mais apoia: **o dono grava a narração com a emoção que quer**. O Voice Changer da ElevenLabs preserva "the tone and delivery of the original voice" e o sotaque da gravação ([Voice changer](https://elevenlabs.io/docs/eleven-creative/playground/voice-changer)). O `mstts:voiceconversion` do Azure mantém "the timing and intonation from the source" ([Microsoft Learn](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup-voice)). Se a gravação já é a voz do dono, a conversão só serve para padronizar o timbre. Nesse caminho, o custo deixa de ser dinheiro e passa a ser tempo de gravação: ~120 min por mês, mais as retomadas.

## O risco que pesa é a gravação, não a conta

Até 18/11/2026, duas travas valiam: custo zero (`MAX_API_SPEND_USD=0`) e a ADR 024, que só permite a gravação de referência no volume privado do Modal. Com a decisão do dono de julgar ele mesmo custo e risco, as duas viram critérios. A tabela abaixo põe o número concreto de cada uma para os três finalistas.

| Critério | ElevenLabs v4 | Gemini 3.8 com replicação | Higgs TTS 3 no Modal |
| :--- | :--- | :--- | :--- |
| Custo (antes: zero) | US$ 22–40 por mês | ~US$ 3,40 por mês (~US$ 6,70 em 2027); exige faturamento ativo | ~US$ 2–5 de GPU, dentro do crédito de US$ 30 se o resto couber |
| Gravação (antes: ADR 024) | **Sai do Modal**: 1–2 min (IVC) ou 30–180 min (PVC); o clone não se exporta | **Sai do Modal**: 10–30 s, mais o consentimento gravado; o pago não treina com os dados; a voz é apagada após 1 ano sem uso | **Não sai**: fica no volume privado |
| Obrigação nova | Assinatura ativa para refazer cena com uso comercial | Marca d'água SynthID em todo áudio | Crédito à Boson AI em todo vídeo e registro de consentimento |
| Risco de calendário | Status "Beta" do v4 a confirmar | Preview; preço dobra em 2027 | Sem fornecedor; integração própria |

Fontes: [ElevenLabs, clonagem](https://elevenlabs.io/docs/product-guides/voices/voice-cloning); [Gemini, replicação](https://aistudio.google.com/docs/voice-replication) e [termos](https://aistudio.google.com/docs/terms); [Higgs, LICENSE](https://huggingface.co/bosonai/higgs-tts-3-4b/raw/main/LICENSE).

**Licença.** Nenhum plano gratuito serve para monetizar. A ElevenLabs exige "elevenlabs.io" no título e proíbe uso comercial no Free. A Fish diz uma coisa na lista de recursos do Free e o contrário no FAQ ([Fish](https://fish.audio/plan/)). Na ElevenLabs, quem cancela a assinatura continua monetizando os vídeos já gerados, mas não pode usar comercialmente uma cena refeita sem assinatura. O Chatterbox segue MIT, mas carimba toda saída com a marca d'água Perth ([post da Resemble](https://www.resemble.ai/resources/chatterbox-multilingual-v3-tts-with-embedded-watermarking-for-25-languages)), e o Gemini faz o mesmo com o SynthID. Para o Higgs, a frase de crédito sugerida é "This audio was created with Boson AI's Higgs Audio — https://www.boson.ai/higgs-audio". Se a descrição e o `credits.txt` contam como "displayed prominently" é questão de interpretação, a registrar como decisão do dono.

**Termos de clonagem.** A ElevenLabs é a mais rígida, e isso protege o dono: "You can only create a Professional Voice Clone of your own voice", com verificação por leitura ([ElevenLabs](https://elevenlabs.io/docs/product-guides/voices/voice-cloning)). O Gemini rejeita referência sintética e exige a frase de consentimento. O MiniMax apaga o clone após 7 dias sem uso, então uma pausa na produção perde a voz. A Cartesia não menciona consentimento. Nenhum clone da ElevenLabs pode ser exportado como arquivo, de modo que trocar de fornecedor obriga a clonar de novo. Esta pesquisa não extraiu dos termos de serviço o que Fish, MiniMax, Cartesia e Speechify podem fazer com a gravação; fica como lacuna.

**Envio da gravação.** A Constituição protege "a reprodução da imagem e voz humanas" (art. 5º, XXVIII, "a") ([Constituição](https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm)). A LGPD trata como sensível o dado biométrico vinculado a uma pessoa, exige consentimento "de forma específica e destacada" e só exclui o tratamento "exclusivamente particular e não econômico", o que não é o caso de um canal monetizado ([LGPD](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm)). O dono é o titular e consente; o risco real é o fornecedor que passa a guardar a amostra e o modelo da voz. No Gemini, o plano pago não usa os dados para treinar, e no grátis "human reviewers may read, annotate, and process" ([termos do Gemini](https://aistudio.google.com/docs/terms)). Um ponto prático decorre daí: **o próprio teste cego já é o envio**, porque clonar na ElevenLabs ou no Gemini para ouvir exige subir a gravação antes de saber se vale. Por isso o plano a seguir tem uma fase opcional sem envio.

**Divulgação no YouTube.** A página de ajuda atual lista "Cloning one's own voice to create voice overs or dubs" entre os casos dispensados de rótulo e afirma que "Disclosing AI content alone won't limit a video's audience or impact its eligibility to earn money" ([YouTube Help](https://support.google.com/youtube/answer/14328491?hl=en)). Um post de 2024 dava narração com voz sintética como exemplo de caso que exige rótulo, mas ele é anterior à página atual ([YouTube Blog](https://blog.youtube/news-and-events/disclosing-ai-generated-content/)). Com voz de catálogo, a obrigação de divulgar vem do contrato, não do YouTube: o Code of Conduct da Microsoft exige divulgar "the synthetic nature of generated voices" ([Microsoft](https://learn.microsoft.com/en-us/legal/ai-code-of-conduct)), e a OpenAI exige o mesmo. O risco de monetização está no formato, não na voz: a política mira "AI-generated content made with generic or unoriginal templates giving the impression of mass production" ([YouTube Help](https://support.google.com/youtube/answer/1311392?hl=en)).

**Regras brasileiras.** Nenhuma obrigação sobre voz sintética está em vigor. O PL 2338/2023 passou no Senado em 10/12/2024 ([Rádio Senado](https://www12.senado.leg.br/radio/1/noticia/2024/12/10/senado-envia-a-camara-proposta-que-regulamenta-uso-da-ia-no-brasil)) e, em 07/11/2026, seguia "aguardando parecer do relator na comissão especial" da Câmara ([LCF Consulting, secundária](https://monitor.lcfconsulting.com.br/proposicoes/pl-2338-2023/)). O texto do Senado exige consentimento prévio para uso de voz e identificador em conteúdo sintético, com a rotulagem a regulamentar ([Computer Weekly](https://www.computerweekly.com/br/reportagen/Senado-aprova-projeto-de-lei-de-inteligencia-artificial-no-Brasil)). A ANPD abriu tomada de subsídios sobre biometria, mas não há norma específica de clonagem de voz ([Participa + Brasil](https://www.gov.br/participamaisbrasil/ts-dados-biometricos)). Se o identificador virar lei, motores que já carimbam a saída (Perth, SynthID) saem na frente; isso é inferência minha, nenhuma fonte trata do assunto.

## Seis falas do Light decidem o que nenhuma página responde

O Short do Light serve bem de banco de prova. As seis falas somam **29,4 s**, cobrem quatro papéis e trazem três nomes que testam o glossário (Light, Kira, L). O Chatterbox atual já as gerou e nivelou em `data/episodes/erro-fatal-light-short-pt/voice/leveled/`, então o braço de controle custa zero.

| Cena | Fala | Papel (entrega atual) | O que o ouvido julga |
| :--- | :--- | :--- | :--- |
| s01 | "Numa transmissão para o mundo todo, alguém anuncia a prisão de Kira." | Gancho (`hook`, 4,6 s) | Tensão de notícia sem grito; "Kira" |
| s02 | "Light é Kira. Com raiva, escreve o nome dessa pessoa no caderno que mata." | Revelação e raiva (`neutral`, 4,4 s) | Raiva contida, sem caricatura; "Light" |
| s03 | "Era uma armadilha do L. A transmissão só passou numa região do Japão, e Kira mora lá." | Virada (`turn`, 6,7 s) | Surpresa e a frase mais longa; "L", "Japão" |
| s04 | "Esse primeiro erro, eu chamo de ego. Mas não foi o pior." | Opinião e antecipação (`neutral`, 3,7 s) | Peso de "ego" e a pausa antes de "Mas não foi o pior" |
| s05 | "Por que gente esperta, depois de errar, cava ainda mais fundo?" | Pergunta (`hook`, 4,1 s) | Entonação de pergunta de verdade, curiosidade |
| fecho | "Eu abri todas as pistas, e o que dá para tentar, no vídeo completo aqui embaixo." | Chamada (`invite`, 5,9 s) | Calor sem energia de coach |

O teste tem sete braços, mais um opcional:

| Braço | Motor e montagem | Custo |
| :--- | :--- | :--- |
| A | Chatterbox V3 atual, com os WAVs que já existem | Zero |
| B | Pacote pt-BR do Chatterbox no Modal, com as mesmas referências e entregas | Centavos, dentro do crédito |
| C | Eleven v4 com IVC feito das referências atuais | Starter a US$ 1 no 1º mês |
| D | Gemini 3.8 com replicação | Paid Tier 1, centavos |
| E | Higgs TTS 3 no Modal, com a transcrição exata de cada referência | Centavos, dentro do crédito |
| F | Fish Drama 3 pela API | Centavos, com promoção até 30/11 |
| H | O dono lendo as seis falas, como referência humana escondida | Tempo do dono |
| G (opcional) | A gravação de H passada pelo Voice Changer para o clone da ElevenLabs, para medir o teto do speech-to-speech | Dentro do Starter |

O braço H supre a âncora que, segundo [Cooper et al.](https://arxiv.org/html/2503.03250v2), falta ao MUSHRA em TTS. O teste inteiro custa menos de US$ 10.

| Etapa | O que fazer | Por quê |
| :--- | :--- | :--- |
| 1. Folha de direção | Antes de gerar, escrever uma intenção por fala (ex.: s02 "raiva contida, mais baixa e firme") e traduzi-la mecanicamente para cada sintaxe: colchetes e CAIXA ALTA no Eleven; `style` e tags em inglês no Gemini; `<\|categoria:valor\|>` no Higgs; colchetes e `<emphasis>` no Fish; entrega e referência no Chatterbox. Mesma grafia do `voice/glossary.json` para todos. Nada é ajustado depois de ouvir | Evita afinar um motor mais que os outros |
| 2. Tomadas | 3 tomadas por fala em cada motor. Fica a de menor WER no `vp voice --conferir` (ADR 062), com a mesma regra para todos | ElevenLabs e Chatterbox variam entre execuções, sem semente ([UFMT](https://sol.sbc.org.br/index.php/stil/article/download/44625/44388/)) |
| 3. Nivelamento | Tudo a −16 LUFS e −1,5 dBTP (ADR 054), 48 kHz, mono, sem trilha, silêncios aparados. As seis falas emendadas com o mesmo intervalo, num clipe de ~30 s por braço, mais as falas soltas | "Be careful about the volume differences" ([Cooper et al.](https://arxiv.org/html/2503.03250v2)) |
| 4. Rótulos | Letras sorteadas e chave num `gabarito.json` fechado, no formato já usado em `data/benchmarks/voz-sentimento-light-2026-11-18/`. Ordem diferente para cada ouvinte | Cegueira de verdade |
| 5. Rodada 1 | Para cada clipe, nota de 1 a 5 em naturalidade, emoção certa para a fala e sotaque brasileiro, mais sim ou não para erro de pronúncia em cada fala. Um clipe repetido serve de controle | Vários estímulos lado a lado para fazer a triagem |
| 6. Ouvintes | O dono mais 5–15 pessoas de 20 a 30 anos, de fone. Os votos do dono contam à parte, porque ele reconhece a própria voz | Separa gosto pelo falante de qualidade do motor |
| 7. Rodada 2 | A/B pareado só entre os 2 finalistas, com 20 ou mais julgamentos: 15 de 20 dão p ≈ 0,021 unilateral; 14 de 20 (p ≈ 0,058) é inconclusivo | "Pairwise comparisons can reveal more fine-grained differences than MOS tests" ([Cooper et al.](https://arxiv.org/html/2503.03250v2)) |
| 8. Medida objetiva | WER do Whisper e erros de glossário por braço, ao lado das notas | Separa "soa natural" de "fala certo", como no [Tagarela](https://arxiv.org/html/2603.15326) |

A regra de decisão fica escrita antes de abrir o gabarito. Sai o braço que a maioria marcar com sotaque não brasileiro ou que tiver WER pior que o do braço A. Um finalista só vence com 15 de 20 no A/B; empate se resolve pelos critérios do dono da seção anterior. Se H ou G vencer todos os motores com folga, a conclusão deixa de ser sobre motor e vira "gravar e, se for o caso, converter".

Se o dono não quiser enviar a gravação antes de ouvir, uma **fase 0** troca C, D e F por vozes de catálogo dos mesmos motores. Ela mede a expressividade do motor sem envio, com a ressalva de que a comparação mistura falante e modelo ([Cooper et al.](https://arxiv.org/html/2503.03250v2)). Só o motor que vencer recebe a gravação na fase seguinte. Por fim, 30 s não medem deriva em 8 minutos: antes de trocar a voz final, vale gerar ~1 min de cenas de um longo com o vencedor e ouvir se o timbre se mantém do começo ao fim.

## Conclusão

A pesquisa muda a natureza da decisão. A pergunta deixa de ser "qual TTS tem mais emoção" e passa a ser **de onde a emoção vem**. Uma possibilidade são rótulos no texto (tags do Eleven, `style` do Gemini, tags do Higgs), mas nenhuma fonte prova que funcionem em pt-BR. A outra é a atuação humana, convertida ou não, o único caminho com apoio em estudo brasileiro. O teste cego com a leitura do dono escondida responde às duas de uma vez e evita trocar um motor plano por outro igualmente plano, só que mais caro.

Para o desenho do pipeline, a lição é a rotatividade do mercado. Chatterbox, Resemble, Hume, PlayHT e o TTS da OpenAI saíram, ou marcaram data para sair, em 2026. Nesse ritmo, nenhum fornecedor deve virar dependência única. Valem mais que acertar o motor de primeira: a porta de TTS com adapters, a voz final registrada em `config/providers.toml` e um tradutor da marcação `<short pause>` para a sintaxe de cada motor. Pelo mesmo motivo, as apostas de menor arrependimento são o Higgs no Modal, que mantém gravação e infraestrutura onde já estão, e o pacote pt-BR do Chatterbox, que é a troca de um campo. ElevenLabs e Gemini só se justificam se o teste mostrar, no ouvido, uma vantagem que os outros dois não entregam.
