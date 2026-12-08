# APIs de TTS das big techs para narração expressiva em pt-BR (estado em novembro de 2026)

Todas as páginas foram acessadas em 2026-11-18, salvo indicação contrária. Preços em USD, de tabela, sem impostos. Conversão para minuto usa a premissa do pedido: ~900 caracteres por minuto de fala em pt-BR. Para o Gemini, que cobra por token de áudio, a conversão usa a taxa oficial de 25 tokens de áudio por segundo, ou seja, 1.500 tokens por minuto. Cenário mensal: 100 min de áudio final, gerados 2 vezes por causa das retomadas = 200 min gerados = 180.000 caracteres = 12.000 s de áudio.

## 1. Suporte a pt-BR com sotaque brasileiro: quais vozes e que evidência de naturalidade

### Takeaway
Azure, Polly e Google Cloud (Chirp 3 HD) têm vozes com código explícito `pt-BR`. O Gemini TTS e o OpenAI listam só "Portuguese", sem variante. O OpenAI diz que as vozes dele são "otimizadas para inglês". Nenhuma comparação independente de qualidade **em pt-BR** foi encontrada: o leaderboard da Artificial Analysis parece focado em inglês. Nele, o Gemini 3.8 Flash TTS (6º, Elo 1283) fica bem acima de Azure, Polly, Chirp 3 HD e dos modelos antigos do OpenAI.

### Cited Findings

**OpenAI**
- Modelos da Speech API: `gpt-4o-mini-tts` (com o snapshot `gpt-4o-mini-tts-2025-12-15`), `tts-1` e `tts-1-hd` — [API reference: Create speech](https://developers.openai.com/api/reference/resources/audio/subresources/speech/methods/create)
- **Os três estão descontinuados e "will shut down on January 6, 2027".** O substituto indicado é `gpt-realtime-2.1-mini` via Realtime API. A própria página avisa que esse modelo "isn't a supported model for `/v1/audio/speech`", então migrar exige mudar o fluxo — [OpenAI TTS guide](https://developers.openai.com/api/docs/guides/text-to-speech)
- São 13 vozes embutidas: alloy, ash, ballad, coral, echo, fable, nova, onyx, sage, shimmer, verse, marin e cedar. O guia recomenda "`marin` or `cedar`" para a melhor qualidade. As vozes são "optimized for English". O português aparece na lista (que segue a do Whisper), sem variante. O mesmo guia diz "11 built-in voices" na introdução, uma inconsistência interna — [OpenAI TTS guide](https://developers.openai.com/api/docs/guides/text-to-speech)

**Google: Gemini TTS (Gemini API / AI Studio)**
- Modelos atuais: `gemini-3.8-flash-tts` e `gemini-3.8-flash-lite-tts`. Os anteriores, `gemini-3.1-flash-tts-preview` e `gemini-2.5-pro-preview-tts`, aparecem como "earlier preview models". A página de TTS não diz se os 3.8 são GA. Na tabela do Cloud TTS eles constam como "(Preview)" — [Gemini speech generation](https://aistudio.google.com/docs/speech-generation); [Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing)
- Lançamento do 3.8 Flash TTS e do Flash-Lite TTS em 23/09/2026. Essa data veio do resumo da busca sobre a cobertura de imprensa. O post em japonês do blog do Google existe, mas não foi aberto — [AlternativeTo (secundária)](https://alternativeto.net/news/2026/9/google-unveils-gemini-3-8-flash-tts-model-letting-you-design-expressive-audio-experiences/); [Fonearena (secundária)](https://www.fonearena.com/blog/493358/google-gemini-3-8-flash-tts-flash-lite-tts.html/amp); [Google Blog JP](https://blog.google/intl/ja-jp/company-news/technology/gemini-3-8-text-to-speech/)
- São 30 vozes pré-prontas, com descritor de estilo. Exemplos: Charon "Informative", Sulafat "Warm", Gacrux "Mature", Enceladus "Breathy", Algenib "Gravelly", Vindemiatrix "Gentle". Há ainda uma "Extended Voice Library" com "Hundreds of additional voices". A imprensa fala em mais de 2.000 vozes — divergência — [Gemini speech generation](https://aistudio.google.com/docs/speech-generation); [Fonearena (secundária)](https://www.fonearena.com/blog/493358/google-gemini-3-8-flash-tts-flash-lite-tts.html/amp)
- Idiomas: "over 130 languages" no Flash e "over 100" no Flash-Lite. A tabela traz uma linha "Portuguese", sem variante nem código, e "The TTS models detect the input language automatically". A página não confirma se existem vozes `pt-BR` na biblioteca estendida — [Gemini speech generation](https://aistudio.google.com/docs/speech-generation)
- Ao mesmo tempo, o consentimento da replicação de voz aceita "Portuguese (Brazil)" e não aceita o de Portugal. Isso indica que o pt-BR é uma variante reconhecida pelo modelo — [Gemini voice replication](https://aistudio.google.com/docs/voice-replication)

**Google: Cloud Text-to-Speech, Chirp 3 HD**
- O Chirp 3 HD tem "Portuguese (Brazil) | pt-BR" fora da lista de idiomas em Preview. As regiões `global`, `us`, `eu`, `asia-southeast1`, `europe-west2` e `asia-northeast1` estão em GA. O nome segue o padrão `<locale>-<model>-<voice>`, por exemplo `pt-BR-Chirp3-HD-Charon`. As 30 vozes têm os **mesmos nomes** das vozes do Gemini (Charon, Kore, Sulafat etc.) — [Chirp 3 HD docs](https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd)

**Microsoft Azure AI Speech**
- Vozes pt-BR "Standard" (neurais): Francisca, Antonio, Brenda, Donato, Elza, Fabio, Giovanna, Humberto, Julio, Leila, Leticia (criança), Manuela, Nicolau, Thalita, Valerio e Yara. As multilíngues são `pt-BR-MacerioMultilingualNeural` e `pt-BR-ThalitaMultilingualNeural` — [Azure language support (TTS)](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=tts)
- Vozes Neural HD: `pt-BR-Thalita:DragonHDLatestNeural` e `pt-BR-Macerio:DragonHDLatestNeural` — [Azure language support (TTS)](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=tts)
- **Novidade de 2026, a família MAI-Voice:**
  - A página de idiomas lista `pt-BR-Caio`, `pt-BR-Luana`, `pt-BR-Pedro` e `pt-BR-Rafael` em `:MAI-Voice-2` e `:MAI-Voice-2-Flash`, em "public preview" — [Azure language support (TTS)](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=tts)
  - A página da família, atualizada em 01/10/2026, já descreve o MAI-Voice-2.1 e o 2.1-Flash. São 23 idiomas, com as vozes pt-BR Caio, Grant, Harper, Luana, Pedro e Rafael. Os dois modelos seguem em "public preview", "not recommended for production workloads" — [Azure MAI voices](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/mai-voices)
  - O MAI-Voice-2 foi lançado em 02/06/2026 e entrou em preview no Foundry em 03/06/2026 — [Microsoft AI (via busca)](https://microsoft.ai/news/mai-voice-2/); [Azure update AZ563217 (agregador)](https://mc.merill.net/message/AZ563217)

**Amazon Polly**
- pt-BR: Camila (F), Vitória (F), Ricardo (M), Thiago (M), Carolina (F) e Leo (M) — [Polly available voices](https://docs.aws.amazon.com/polly/latest/dg/available-voices.html)
  - Motor generativo: Camila, Carolina e Leo.
  - Motor neural: Camila, Vitória e Thiago.
  - Motor padrão (standard): Camila, Vitória e Ricardo.
  - **Nenhuma voz pt-BR tem o motor long-form.**
- O motor generativo é descrito como "the most human-like, emotionally engaged". Ressalva da própria AWS: atualizações do modelo "could result in slight variations to the way the voices sound", com impacto em séries gravadas ao longo do tempo — [Polly generative voices](https://docs.aws.amazon.com/polly/latest/dg/generative-voices.html)

**NVIDIA (novata)**
- O Magpie TTS Multilingual ganhou pt-BR na versão v2607, lançada em 21/07/2026, e passou a 12 idiomas. A variante Zeroshot também cobre português e clona voz a partir de áudio de referência — [NVIDIA Speech NIM release notes 26.07](https://docs.nvidia.com/nim/speech/26.07.0/about/release-notes.html); [HF model card](https://huggingface.co/nvidia/magpie_tts_multilingual_357m)

**Comparativo independente (secundário)**
- No leaderboard da Artificial Analysis (Elo; página sem data de captura, com modelos de out/2026):
  - Gemini 3.8 Flash TTS: 6º, 1283. Gemini 3.8 Flash-Lite TTS: 11º, 1262. Gemini 3.1 Flash TTS: 17º, 1215.
  - Azure HD 2.5: 35º, 1149. OpenAI TTS-1 HD: 43º, 1110. OpenAI TTS-1: 55º, 1086.
  - Gemini 2.5 Flash TTS: 59º, 1072. GPT-Realtime-2: 61º, 1072.
  - NVIDIA Magpie-Multilingual 357M (Feb 2026): 63º, 1063. Polly Generative: 64º, 1063. Chirp 3 HD: 65º, 1062.
  - Azure Neural: 81º, 1033. Polly Long-Form: 82º, 1027. MAI-Voice-1: 83º, 1025.
  - O `gpt-4o-mini-tts` e o Azure Dragon HD não aparecem. O topo é o ElevenLabs v4 (1341).
  - O filtro de sotaque só oferece US/UK, o que sugere foco em inglês.
  - Fonte: [Artificial Analysis TTS leaderboard](https://artificialanalysis.ai/text-to-speech/leaderboard)
- A imprensa relata que, no "Overall Quality Index" da Hume AI, o Gemini 3.8 Flash TTS ficou em 1º e o Flash-Lite em 2º. A Hume não foi aberta diretamente, e o post do Google tem Alan Cowen, da Hume, entre os autores, segundo a busca. Possível conflito de interesse — [resumo da cobertura via busca; Google Blog JP](https://blog.google/intl/ja-jp/company-news/technology/gemini-3-8-text-to-speech/)

### Inferences
- A voz que o canal testou no Azure, `pt-BR-AntonioNeural`, **não tem nenhum estilo** na tabela. Na geração "Standard" do pt-BR, só a Francisca tem estilo, e é só `calm`. Isso ajuda a explicar a narração plana nesse teste. As vozes pt-BR do MAI-Voice-2/2.1 (Caio, Luana, Pedro, Rafael) são a primeira oferta da Microsoft com emoção real em pt-BR, mas estão em preview.
- O Chirp 3 HD tem `pt-BR-Chirp3-HD-Charon`, com o mesmo nome e, pelo padrão de nomes, o mesmo timbre-base da Charon testada no Gemini. Fica sem os prompts de estilo do Gemini, mas tem 1M de caracteres grátis por mês (ver §5).
- Como os rankings independentes são em inglês, a qualidade em pt-BR só se decide num teste cego próprio do canal. A ordem em inglês sugere quais candidatos levar para esse teste: Gemini 3.8 Flash TTS, depois MAI-Voice-2.1 e Azure HD, e por último Polly e Chirp.

### Gaps
- Não encontrei avaliação independente específica para pt-BR (MOS ou arena) de nenhum provedor.
- Não encontrei a lista de vozes pt-BR da "Extended Voice Library" do Gemini. A página só filtra por `language_code`.
- Não encontrei o Elo do Gemini 3.8 em outros idiomas na Artificial Analysis.
- Meta, IBM (Watson TTS) e Amazon Nova Sonic não foram pesquisados neste levantamento (não verificado).

## 2. Controle de emoção e estilo (prompt, SSML, ênfase, pausas) e granularidade

### Takeaway
Os mais finos para narração com emoção em pt-BR são o **Gemini 3.8 TTS** e o **Azure MAI-Voice-2.1**:
- Gemini 3.8 TTS: estilo em linguagem natural por turno, mais marcas inline como `<short pause>`, `<sigh>`, `<whispers>` e ênfase por CAIXA ALTA.
- Azure MAI-Voice-2.1: `mstts:express-as` com até 19 estilos em pt-BR, como `whispering`, `fearful`, `softvoice`, `sad` e `hopeful`.

O OpenAI `gpt-4o-mini-tts` aceita `instructions` livres por requisição, mas sai do ar em 06/01/2027. O Chirp 3 HD e o Polly quase não têm controle emocional: só ritmo, pausas e pronúncia.

### Cited Findings

**OpenAI**
- O `instructions` controla "accent, emotional range, intonation, impressions, speed, tone, and whispering" — [OpenAI TTS guide](https://developers.openai.com/api/docs/guides/text-to-speech)
- Aceita até 4096 caracteres e "Does not work with `tts-1` or `tts-1-hd`". O `speed` vai de 0.25 a 4.0 — [API reference](https://developers.openai.com/api/reference/resources/audio/subresources/speech/methods/create)

**Gemini 3.8 TTS**
- Estilo por turno: um campo livre `style` em `speech_metadata`, por exemplo "whispered urgently" ou "warm and enthusiastic" — [Gemini speech generation](https://aistudio.google.com/docs/speech-generation)
- Marcas inline: `<laugh>`, `<sigh>`, `<short pause>`, `<whispers>` e `<whispering>`. CAIXA ALTA dá ênfase, reticências e travessões dão hesitação, e `|oh hmm|` vira interjeição de escuta. A página desaconselha tags de efeito sonoro — [Gemini speech generation](https://aistudio.google.com/docs/speech-generation)
- "Gemini 3.8 TTS treats the `text` field strictly as a verbatim transcript" — [Gemini speech generation](https://aistudio.google.com/docs/speech-generation)
- Multi-locutor: "up to 2 speakers using prebuilt voices". Com voz custom ou replicada, cada turno é sintetizado à parte — [Gemini speech generation](https://aistudio.google.com/docs/speech-generation)
- Desenho de voz por descrição (`type="prompted"`) e "remix" de uma voz-base com instruções em linguagem natural, só nos modelos 3.8 — [Gemini speech generation](https://aistudio.google.com/docs/speech-generation)

**Google Chirp 3 HD**
- SSML limitado, só em requisições síncronas. Pausas com `[pause short]`, `[pause long]` e `[pause]`, só no campo `markup`. `speaking_rate` de 0.25 a 2.0. Pronúncia custom em IPA/X-SAMPA. As seções de SSML e de controles estão em Preview. A página não descreve controle de emoção — [Chirp 3 HD docs](https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd)

**Azure: vozes neurais "Standard" em pt-BR**
- Só a Francisca tem estilo (`calm`). As outras, inclusive a Antonio, não têm nenhum. Em pt-PT, a Raquel tem `sad` e `whispering` — [Azure language support (TTS)](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=tts)

**Azure: MAI-Voice-2.1 (preview)**
- O controle é "SSML with `mstts:express-as` and `style`" — [Azure MAI voices](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/mai-voices)
- Estilos das vozes pt-BR — [Azure MAI voices](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/mai-voices)
  - **Caio e Luana:** `angry`, `confused`, `determined`, `disgusted`, `embarrassed`, `excited`, `fearful`, `happy`, `hopeful`, `jealous`, `joyful`, `neutral`, `regretful`, `relieved`, `sad`, `shouting`, `softvoice`, `surprised` e `whispering`.
  - **Pedro:** subconjunto, sem `angry`, `fearful` e `whispering`.
  - **Rafael:** subconjunto com `angry`, sem `fearful` e `whispering`.
  - **Harper:** `audiobook`, `narrator` e `neutral`.
  - **Grant:** `agent`, `customer_call_center`, `educational` e `neutral`.
- O MAI-Voice-2.1 é indicado para "Expressive long-form content, educational content, audiobooks/podcasts, voice overs", com "long-form generation with speaker consistency" — [Azure MAI voices](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/mai-voices)
- A página não traz a tabela de elementos SSML (prosody, break, emphasis) aceitos pelo MAI-Voice.

**Azure: vozes HD (DragonHD e Dragon HD Omni)**
- As vozes HD "automatically detect emotions in input text, and adjust speaking tone". O parâmetro `temperature` vai de 0 a 1 — [Azure HD voices](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/high-definition-voices)
- DragonHD **não** aceita `express-as`, `prosody` nem `emphasis`. Aceita `break`, `phoneme` e `say-as` — [Azure HD voices](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/high-definition-voices)
- O Dragon HD Omni aceita `express-as` com mais de 60 estilos e tags entre colchetes, mas "Styles are available on all English content". As paralinguísticas (`sighing`, `breathing` etc.) valem "on all voices with all languages". O Omni não aceita `break`, `prosody` nem `emphasis`. Os parâmetros são `temperature`, `top_p`, `top_k` e `cfg_scale` — [Azure HD voices](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/high-definition-voices)

**Amazon Polly**
- O estilo Newscaster existe só para algumas vozes neurais em inglês e espanhol, marcadas com ** na tabela, e "is not supported in the Generative engine" — [Polly available voices](https://docs.aws.amazon.com/polly/latest/dg/available-voices.html); [Polly generative voices](https://docs.aws.amazon.com/polly/latest/dg/generative-voices.html)
- O motor generativo aceita "Many (but not all) SSML tags". `<break>` vai até 10 s, e `<prosody rate>` não aceita valor abaixo de -80% — [Polly generative voices](https://docs.aws.amazon.com/polly/latest/dg/generative-voices.html); [Polly quotas](https://docs.aws.amazon.com/polly/latest/dg/limits.html)
- O FAQ cita só `prosody` (velocidade, tom e volume) como controle — [Polly FAQ](https://aws.amazon.com/polly/faqs/)

### Inferences
- Para controle por passagem no fluxo do canal (uma requisição por cena), dá para mudar o tom a cada cena:
  - Gemini 3.8: `style` por turno, mais tags inline no meio da frase. O projeto já usa `<short pause>`, que é sintaxe do Gemini.
  - Azure MAI: `express-as` por trecho de SSML.
  - OpenAI: `instructions` por chamada.
- Nos três casos, o estilo vem de um rótulo ou instrução. Nenhum garante a curva de entonação: o resultado depende do texto.
- Os rótulos do Azure MAI cobrem bem "tensão" (`fearful`, `whispering`) e "calor" (`softvoice`, `hopeful`). Não há um estilo "suspense" literal em nenhum provedor. No Gemini ele se pede em linguagem livre.
- O DragonHD em pt-BR (Thalita, Macerio) só tem emoção automática e temperatura. Não dá para pedir emoção por trecho.

### Gaps
- Faltou o suporte exato de SSML (`prosody`, `break`, `emphasis`, `phoneme`) no MAI-Voice-2.1: não encontrado.
- Faltou a lista exata de tags SSML aceitas pelo motor generativo do Polly. A página só remete à lista geral.
- A documentação não traz evidência de quão bem o `instructions` do OpenAI e o `style` do Gemini funcionam em pt-BR.

## 3. Clonagem de voz e voz personalizada: disponibilidade, requisitos e restrições

### Takeaway
A clonagem mais acessível é a **replicação do Gemini 3.8**: exige Paid Tier 1+, sem allowlist, com consentimento gravado em pt-BR e 10–30 s de referência. As demais são gated:
- Google Instant Custom Voice: allowlist via vendas.
- OpenAI, voz a partir de gravação: clientes elegíveis via vendas.
- Azure Personal Voice, MAI cloning e Custom Neural Voice: Limited Access com formulário e casos de uso restritos.
- Polly Brand Voice: projeto sob consulta.

### Cited Findings

**Gemini 3.8 (replicação de voz)**
- Referência: "A 10–30 second clip of clean, natural speech", WAV 24 kHz mono 16-bit recomendado. As duas gravações vêm do "same adult speaker" e "must be authentic human recordings" — [Gemini voice replication](https://aistudio.google.com/docs/voice-replication)
- Consentimento: frase exata, como "I am the owner of this voice and I consent to Google using this voice to create a synthetic voice model". São 30 locais aceitos, **incluindo Portuguese (Brazil)** — [Gemini voice replication](https://aistudio.google.com/docs/voice-replication)
- Acesso: "Paid Tier (Tier 1 or higher)" e "no separate allowlist is required" — [Gemini voice replication](https://aistudio.google.com/docs/voice-replication)
- Áudio sintético ou com SynthID/C2PA "is rejected during verification" — [Gemini voice replication](https://aistudio.google.com/docs/voice-replication)
- Limites de armazenamento: 200 vozes por projeto, apagadas depois de 1 ano sem uso. As chaves sem estado (`voicekey_...`) valem 7 dias — [Gemini speech generation](https://aistudio.google.com/docs/speech-generation)
- Uma manchete da imprensa diz que o AI Studio bloqueia o recurso no Reino Unido. A página oficial diz o contrário (disponível no EEA, no Reino Unido e na Suíça) — [Mixed News (secundária, só manchete)](https://mixed-news.com/en/?p=34782); [Gemini voice replication](https://aistudio.google.com/docs/voice-replication)

**Google Cloud: Chirp 3 Instant Custom Voice**
- "Access to Instant Custom Voice is restricted to allow-listed users", com pedido feito pela equipe de vendas — [Chirp 3 Instant Custom Voice](https://docs.cloud.google.com/text-to-speech/docs/chirp3-instant-custom-voice)
- Referência de "up to 10 seconds" e consentimento de até 10 s com o roteiro fixo. pt-BR suportado — [Chirp 3 Instant Custom Voice](https://docs.cloud.google.com/text-to-speech/docs/chirp3-instant-custom-voice)
- Não há controle de estilo dedicado. A página orienta que o áudio de referência seja "more excited and energetic than monotone" — [Chirp 3 Instant Custom Voice](https://docs.cloud.google.com/text-to-speech/docs/chirp3-instant-custom-voice)

**OpenAI**
- Vozes a partir de gravação são "limited to eligible customers", com contato via vendas. Funcionam no GPT-Live, na Text to Speech API, na Realtime e no Chat Completions com áudio — [OpenAI custom voices](https://developers.openai.com/api/docs/guides/custom-voices)
- A amostra tem até 60 s, com ≥ 5 s de fala e ≥ 15 tokens transcritos, em arquivo de até 10 MiB. O máximo é de 20 vozes por organização — [OpenAI custom voices](https://developers.openai.com/api/docs/guides/custom-voices)
- O consentimento é aceito em 16 idiomas, entre eles o português. A frase é "Eu sou o proprietário desta voz e autorizo o OpenAI a usá-la para criar um modelo de voz sintética." — [OpenAI custom voices](https://developers.openai.com/api/docs/guides/custom-voices)
- Vozes desenhadas por prompt são GA e grátis para criar, mas "aren't supported by the Text to Speech, Realtime, or Chat Completions APIs", só no GPT-Live. O `gpt-live-1` "supports custom voices with English accents" — [OpenAI custom voices](https://developers.openai.com/api/docs/guides/custom-voices)
- Restrições: "Children's voices aren't allowed" e "Don't request imitation of a named person, public figure, or fictional character" — [OpenAI custom voices](https://developers.openai.com/api/docs/guides/custom-voices)

**Azure**
- Personal Voice: amostra de 5 a 90 s mais declaração verbal do falante. "Access to the API is restricted to eligible customers and approved use cases", com pedido pelo formulário de intake. "Restricted to limited use cases", conforme a transparency note — [Azure personal voice](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/personal-voice-overview)
- O pt-BR consta nos locais da Personal Voice e da Professional Voice (CNV), incluindo "Custom voice lite" — [Azure language support, aba Custom TTS](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=tts)
- Instant Voice Cloning no MAI-Voice-2.1: clipe de 5 a 60 s. "Only authorized, licensed voices can be synthesized in production". O pedido passa pela "Limited Access Review" (aka.ms/customneural) — [Azure MAI voices](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/mai-voices)
- Para quem oferece a voz a usuários externos, o Code of Conduct pede roteiros dinâmicos, proíbe gravações pré-existentes e exige uma declaração de consentimento fornecida pela Microsoft — [Microsoft AI Code of Conduct](https://learn.microsoft.com/en-us/legal/ai-code-of-conduct)
- A Professional Voice (CNV) "can only use ... after access is approved", com acesso limitado por "eligibility and usage criteria" — [Azure personal voice](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/personal-voice-overview)

**Amazon Polly**
- Brand Voice: "please reach out to your AWS Account Manager". Não há preço nem prazo publicado — [Polly FAQ](https://aws.amazon.com/polly/faqs/)

**NVIDIA**
- O Magpie TTS Zeroshot clona voz a partir de áudio de referência e cobre português — [NVIDIA Speech NIM release notes 26.07](https://docs.nvidia.com/nim/speech/26.07.0/about/release-notes.html)

### Inferences
- Para o canal, que já tem gravação de referência do dono (ADR 024), a replicação do Gemini 3.8 seria uma ponte direta para "voz do dono com prompt de emoção". Exige conta paga, o que esbarra na regra de custo zero do projeto, e o envio da gravação ao Google, que a ADR 024 hoje proíbe fora do Modal. Ambos são decisões do dono.
- No Azure, o caso de uso "criador narrando o próprio canal" não aparece explicitamente como aprovado nas páginas lidas. A aprovação é incerta.

### Gaps
- Não encontrei os casos de uso aprovados da Personal Voice (estão na transparency note, não aberta).
- Não encontrei o prazo típico de aprovação do Azure Limited Access nem do OpenAI.
- A página de replicação não diz se as vozes replicadas do Gemini aceitam o mesmo `style` por turno.
- Não verifiquei a licença comercial nem a API hospedada do Magpie.

## 4. Termos para uso comercial e monetização no YouTube; exigência de divulgação de voz sintética

### Takeaway
Nenhum dos quatro proíbe usar o áudio em vídeo monetizado. As divulgações diferem:
- **OpenAI:** exige divulgação clara ao ouvinte de que a voz é de IA.
- **Microsoft:** o Code of Conduct obriga divulgar a natureza sintética da voz, de modo que ninguém seja enganado. A obrigação vale para todos os serviços de IA, não só para voz custom.
- **Google:** os termos da Gemini API não têm cláusula de voz, mas o áudio leva marca d'água SynthID.
- **AWS:** diz que o áudio "belongs to you" e que não há restrição para guardar e reutilizar.

### Cited Findings

**OpenAI**
- As políticas de uso "require you to provide a clear disclosure to end users that the TTS voice they are hearing is AI-generated and not a human voice" — [OpenAI TTS guide](https://developers.openai.com/api/docs/guides/text-to-speech)
- Nas vozes custom: informar que a fala é gerada por IA e preservar metadados de proveniência e marca d'água. As vozes por gravação seguem o "Text-to-Speech Supplemental Agreement" — [OpenAI custom voices](https://developers.openai.com/api/docs/guides/custom-voices)

**Microsoft**
- O Code of Conduct (v4.0 de 01/05/2026) é unificado e "replaces" o código antigo de TTS. Exige "Disclose when the output ... [is] generated by AI, including the synthetic nature of generated voices ... such that users are not likely to be deceived" — [Microsoft AI Code of Conduct](https://learn.microsoft.com/en-us/legal/ai-code-of-conduct)
- Proíbe "impersonate any person without explicit and valid consent" e simular a voz de políticos, "even with their consent". Vídeo gerado por IA pede revisão ou marca d'água visível antes da distribuição. Isso vale para vídeo gerado pelo serviço, não para áudio — [Microsoft AI Code of Conduct](https://learn.microsoft.com/en-us/legal/ai-code-of-conduct)
- Sobre o MAI-Voice: "Available for third-party developers. Microsoft holds full licensing rights for commercial use." — [Azure MAI voices](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/mai-voices)

**Google**
- Termos da Gemini API (vigentes desde 23/03/2026): "Google won't claim ownership over that content". Os serviços são para "professional or business purposes". Idade mínima de 18 anos. Nenhuma cláusula específica de voz ou de divulgação — [Gemini API Additional Terms](https://aistudio.google.com/docs/terms)
- No serviço não pago, o Google pode usar as entradas e saídas para melhorar produtos, e "human reviewers may read, annotate, and process". No pago, não usa — [Gemini API Additional Terms](https://aistudio.google.com/docs/terms); [Gemini pricing](https://aistudio.google.com/docs/pricing)
- Na página de replicação, o áudio sintetizado "includes an imperceptible SynthID audio watermark" — [Gemini voice replication](https://aistudio.google.com/docs/voice-replication)

**AWS**
- "As between you and AWS, your Polly output belongs to you". "Available for virtually any use case, with no restrictions on storing and reusing generated speech". "Cache and replay ... at no additional cost" — [Polly FAQ](https://aws.amazon.com/polly/faqs/)
- O Polly pode armazenar o texto de entrada para melhorar seus modelos, com opt-out via AWS Organizations — [Polly FAQ](https://aws.amazon.com/polly/faqs/)

### Inferences
- O canal já segue a política do YouTube de divulgar conteúdo sintético quando aplicável (CLAUDE.md §5). Com OpenAI ou Azure, a divulgação ao espectador deixa de ser só boa prática e passa a ser obrigação contratual. Um aviso fixo na descrição ("narração com voz sintética") provavelmente atende os dois, mas isso é interpretação, não está escrito nas fontes.
- A marca SynthID do Gemini torna o áudio detectável como sintético por ferramentas do Google. Isso é relevante se o YouTube passar a ler essa marca. Não encontrei fonte de que já leia.

### Gaps
- Não li o texto integral dos termos de serviço da AWS (seção do Polly) nem a AWS Responsible AI Policy sobre divulgação: não verificado.
- Não li o "Text-to-Speech Supplemental Agreement" do OpenAI.
- A política de divulgação de conteúdo sintético do próprio YouTube não foi pesquisada aqui (fora do escopo dos provedores).

## 5. Preços, free tiers e custo mensal estimado (100 min finais, 2x geração = 180 mil caracteres ou 12 mil s)

### Takeaway
Todas as opções pagas ficam **abaixo de US$ 11 por mês** no cenário. As mais baratas com emoção:
- **Gemini 3.8 Flash TTS:** ~US$ 0,0135/min até 31/12/2026, dobrando para ~US$ 0,027/min em 2027. Cerca de US$ 2,70 por mês em 2026 e US$ 5,40 em 2027.
- **Azure Neural HD:** US$ 22/1M, cerca de US$ 0,0198/min e US$ 3,96 por mês. Que o MAI-Voice seja cobrado nessa linha é uma inferência.

Free tiers que cobrem o cenário inteiro sem pagar:
- **Chirp 3 HD:** 1M de caracteres por mês, mas sem emoção.
- **Azure F0:** 0,5M de caracteres neurais por mês, mas o F0 não inclui HD.
- **Polly Neural:** 1M por mês nos 12 primeiros meses.

O Gemini API tem free tier, com limites que o Google não publica mais.

### Cited Findings

**OpenAI**
- `gpt-4o-mini-tts`: US$ 0,60 por 1M de tokens de texto de entrada e US$ 12,00 por 1M de tokens de áudio de saída. `tts-1`: US$ 15,00 por 1M de caracteres. `tts-1-hd`: US$ 30,00 por 1M de caracteres. `gpt-live-1`: US$ 0,05/min — [OpenAI pricing](https://developers.openai.com/api/docs/pricing)
- A página de preços não dá estimativa por minuto nem a taxa de tokens por segundo do `gpt-4o-mini-tts` — [OpenAI pricing](https://developers.openai.com/api/docs/pricing)

**Gemini API** (Standard tier, por 1M de tokens) — [Gemini pricing](https://aistudio.google.com/docs/pricing); [Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing)

| Modelo | Free tier | Texto (entrada) | Áudio (saída) |
|---|---|---|---|
| `gemini-3.8-flash-tts` | sim | US$ 0,50 até 31/12/2026; US$ 1,00 a partir de 01/01/2027 | US$ 9,00 até 31/12/2026; US$ 18,00 a partir de 01/01/2027 |
| `gemini-3.8-flash-lite-tts` | sim | US$ 0,50, depois US$ 1,00 | US$ 6,00, depois US$ 12,00 |
| `gemini-3.1-flash-tts-preview` | sim | US$ 1,00 | US$ 20,00 |
| `gemini-2.5-flash-preview-tts` | sim | US$ 0,50 | US$ 10,00 |
| `gemini-2.5-pro-preview-tts` | não | US$ 1,00 | US$ 20,00 |

- Taxa de conversão: "Audio tokens correspond to 25 tokens per second of audio" — [Gemini pricing](https://aistudio.google.com/docs/pricing); [Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing)
- Pelo Cloud TTS, o Gemini-TTS tem "Free usage limit: Not available" — [Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing)
- Limites do free tier: a página só diz que podem ser vistos no AI Studio. Ela não lista RPM, TPM nem RPD dos modelos TTS — [Gemini rate limits](https://aistudio.google.com/docs/rate-limits)
- Num relato de 07/10/2026 no fórum oficial, a API aplicava 100 requisições por dia ao `gemini-3.8-flash-tts`, enquanto o AI Studio mostrava 10.000. O tier do autor não foi informado. Uma pessoa do Google respondeu em 13/10: "This should have been resolved" — [Fórum Google AI (relato de usuário)](https://discuss.ai.google.dev/t/gemini-3-8-flash-tts-api-enforces-100-rpd-despite-ai-studio-showing-10k-rpd/187223)
- O dado anterior do canal (~10 chamadas por dia na Charon, ver CLAUDE.md §6) é da era 2.5/3.1 e está desatualizado.

**Google Cloud TTS** — [Cloud TTS pricing](https://cloud.google.com/text-to-speech/pricing)
- Chirp 3 HD: US$ 30 por 1M de caracteres, com 0 a 1 milhão de caracteres grátis por mês.
- Instant custom voice: US$ 60 por 1M, sem free tier.
- Studio: US$ 160 por 1M, com 1M grátis.
- Neural2: US$ 16 por 1M, com 1M grátis.
- WaveNet e Standard: US$ 4 por 1M, com 4M grátis. Para WaveNet, o valor está assim na página, mais baixo que o histórico. Pode ser erro da página.

**Azure** (lista USD, eastus, pela Retail Prices API pública; a página de preços mostra "$-" no lugar dos valores)
- Neural: US$ 15 por 1M. Neural HD: US$ 22 por 1M, vigente desde 01/03/2026 — [Azure Retail Prices API](https://prices.azure.com/api/retail/prices)
- Personal Voice: US$ 24 por 1M, mais US$ 600 de armazenamento por "1K" perfis por mês — [Azure Retail Prices API](https://prices.azure.com/api/retail/prices)
- Custom Neural (pro):
  - síntese em tempo real: US$ 24 por 1M;
  - CNV Neural HD: US$ 48 por 1M;
  - treino: US$ 52 por hora de computação;
  - hospedagem: US$ 4,032 por hora de modelo.

  Fonte: [Azure Retail Prices API](https://prices.azure.com/api/retail/prices)
- Long audio: US$ 100 por 1M — [Azure Retail Prices API](https://prices.azure.com/api/retail/prices)
- Free (F0): "0.5 million characters free per month" para vozes neurais. A página não lista franquia grátis para HD, Custom ou Personal — [Azure Speech pricing](https://azure.microsoft.com/en-us/pricing/details/speech/)
- A página lista "Neural, Neural HD Flash, Neural HD, MAI-Voice" como cobrados por 1M de caracteres, sem os valores — [Azure Speech pricing](https://azure.microsoft.com/en-us/pricing/details/speech/)

**Amazon Polly** — [Polly pricing](https://aws.amazon.com/polly/pricing/)

| Motor | Preço por 1M de caracteres | Free tier |
|---|---|---|
| Standard | US$ 4 | 5M/mês |
| Neural | US$ 16 | 1M/mês nos primeiros 12 meses |
| Long-Form | US$ 100 | 500 mil/mês nos primeiros 12 meses |
| Generative | US$ 30 | 100 mil/mês nos primeiros 12 meses |

- Contas novas desde 15/07/2025 podem ganhar até US$ 200 em créditos do AWS Free Tier.

### Inferences (cálculos próprios a partir dos preços acima)

| Opção | US$/min de áudio | 180 mil caracteres ou 12 mil s por mês, bruto | Com free tier |
|---|---|---|---|
| Gemini 3.8 Flash TTS, 2026 | 0,0135 | 2,70 + entrada ≤ 0,09 | free tier da API com limite desconhecido |
| Gemini 3.8 Flash TTS, a partir de 2027 | 0,027 | 5,40 + entrada ≤ 0,18 | idem |
| Gemini 3.8 Flash-Lite TTS, 2026 / 2027 | 0,009 / 0,018 | 1,80 / 3,60 | idem |
| Gemini 3.1 Flash TTS preview / 2.5 Pro TTS | 0,03 | 6,00 | 2.5 Pro sem free tier |
| Gemini 2.5 Flash TTS preview | 0,015 | 3,00 | — |
| OpenAI `tts-1` | 0,0135 | 2,70 | sem free tier encontrado |
| OpenAI `tts-1-hd` | 0,027 | 5,40 | — |
| OpenAI `gpt-4o-mini-tts` | não calculável (taxa de tokens por segundo não publicada) | — | — |
| Google Chirp 3 HD | 0,027 | 5,40 | **0** (1M grátis por mês) |
| Google Instant Custom Voice | 0,054 | 10,80 | não há |
| Azure Neural (ex.: Antonio, Francisca) | 0,0135 | 2,70 | **0** no F0 (0,5M por mês) |
| Azure Neural HD (DragonHD; MAI provavelmente) | 0,0198 | 3,96 | sem franquia listada |
| Azure Personal Voice | 0,0216 | 4,32 + ~US$ 0,60 por perfil por mês | — |
| Azure CNV pro | 0,0216 (síntese) | 4,32 + hospedagem ~US$ 2.943 por mês se o modelo ficar 24x7 (730 h × 4,032) + treino | — |
| Polly Generative (Camila, Carolina, Leo) | 0,027 | 5,40 | 2,40 no 1º ano (100 mil grátis) |
| Polly Neural | 0,0144 | 2,88 | **0** no 1º ano (1M grátis) |
| Polly Long-Form | 0,09 | — | não existe para pt-BR |

- Notas da tabela:
  - Na linha "Gemini 3.8 Flash TTS, 2026", "entrada ≤ US$ 0,09" é um limite superior, assumindo no máximo 1 token por caractere: 180 mil tokens × US$ 0,50 por 1M. Em 2027 a conta usa US$ 1,00 por 1M. Prompts de estilo somam pouco.
  - Na linha Azure Personal Voice, "~US$ 0,60 por perfil" sai de US$ 600 divididos por 1.000 perfis.
- No cenário, a diferença entre o mais barato e o mais caro dos realistas é de menos de US$ 9 por mês. O custo não decide a escolha: decidem a qualidade em pt-BR, o controle e os termos.
- O aumento do Gemini 3.8 em 01/01/2027 dobra o custo. O desligamento do `gpt-4o-mini-tts` em 06/01/2027 torna arriscado adotá-lo agora.
- Pela regra do projeto (`MAX_API_SPEND_USD=0`), as opções viáveis sem gasto seriam:
  - Chirp 3 HD, até 1M de caracteres por mês;
  - Azure F0, só vozes neurais "Standard" e sem HD;
  - Polly Neural ou Generative dentro da franquia do 1º ano;
  - free tier do Gemini API, com limite incerto e com uso dos dados para treino.

  As opções com emoção forte em pt-BR (MAI-Voice e Gemini 3.8 pago, replicação) exigem gasto.

### Gaps
- Faltou o preço específico do MAI-Voice-2/2.1: não aparece na Retail Prices API filtrada por "Neural/HD/Personal", e a página de preços esconde os valores. A cobrança como "Neural HD" é inferência, porque a página de idiomas classifica essas vozes como "Neural HD".
- O preço da Dragon HD Omni não foi encontrado separado.
- Faltou a taxa de tokens de áudio por segundo do `gpt-4o-mini-tts` (a estimativa antiga de ~US$ 0,015/min do anúncio de mar/2025 não foi verificada: página bloqueada, 403).
- Faltaram os limites oficiais do free tier do Gemini TTS (RPM e RPD): não publicados.
- Não sei se a franquia F0 do Azure vale para as vozes MAI em preview.

## 6. Limites de API, formatos de saída e tamanho máximo de entrada

### Takeaway
A entrada máxima por chamada vai de ~3–4 mil caracteres (OpenAI: 4096; Polly síncrono: 3000 cobrados) até 100 mil (Polly assíncrono). O Gemini e o Chirp não publicam limite. Gemini e OpenAI saem em 24 kHz mono, e o Azure chega a 48 kHz. Como o canal sintetiza por cena (poucas centenas de caracteres), nenhum limite de tamanho atrapalha. O que pesa é a cota diária do Gemini.

### Cited Findings

**OpenAI**
- `input`: "The maximum length is 4096 characters". `response_format`: mp3, opus, aac, flac, wav e pcm. `stream_format`: audio ou sse — [API reference](https://developers.openai.com/api/reference/resources/audio/subresources/speech/methods/create)
- O PCM sai a 24 kHz, 16-bit, sem cabeçalho. Streaming via chunked transfer — [OpenAI TTS guide](https://developers.openai.com/api/docs/guides/text-to-speech)

**Gemini**
- Unário: "Complete WAV file with a RIFF header (24 kHz, mono, 16-bit PCM)". Streaming: PCM cru. Também há `audio/l16`, `audio/mulaw` e `audio/alaw`. O `sample_rate` padrão é 24000 — [Gemini speech generation](https://aistudio.google.com/docs/speech-generation)
- A página não informa a entrada máxima. O lote (batch) enfileira 25.000 tokens no 2.5 Pro TTS e 100.000 no 2.5 Flash TTS, no Tier 1 — [Gemini speech generation](https://aistudio.google.com/docs/speech-generation); [Gemini rate limits](https://aistudio.google.com/docs/rate-limits)

**Google Chirp 3 HD**
- Saída padrão em LINEAR16. Streaming em ALAW, MULAW, OGG_OPUS e PCM. Lote em ALAW, MULAW, MP3, OGG_OPUS e PCM. Entrada máxima não informada. Instant Custom Voice: "10 voice cloning keys per minute per project" — [Chirp 3 HD docs](https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd); [Chirp 3 Instant Custom Voice](https://docs.cloud.google.com/text-to-speech/docs/chirp3-instant-custom-voice)

**Azure**
- As vozes HD do Azure Speech são "Real-time only" (sem síntese em lote), com saída a 8, 16, 24 e 48 kHz em opus, mp3, pcm ou truesilk. As vozes não HD fazem tempo real e lote — [Azure HD voices](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/high-definition-voices)
- O MAI-Voice-2.1 é servido em 14 regiões, entre elas `eastus`, `westeurope` e `francecentral`. O exemplo usa `audio-24khz-160kbitrate-mono-mp3` — [Azure MAI voices](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/mai-voices)

**Amazon Polly**
- `SynthesizeSpeech`: "up to 3000 billed characters (6000 total characters)", com áudio limitado a 10 min por chamada. `StartSpeechSynthesisTask` (assíncrono): até 100.000 caracteres cobrados — [Polly quotas](https://docs.aws.amazon.com/polly/latest/dg/limits.html)
- Generativo: 8 TPS síncrono, 1 TPS assíncrono e até 26 requisições concorrentes — [Polly quotas](https://docs.aws.amazon.com/polly/latest/dg/limits.html)
- Formatos: MP3, OGG (Vorbis) e PCM. O generativo sai por padrão a 24 kHz. Speech marks não estão disponíveis no generativo — [Polly generative voices](https://docs.aws.amazon.com/polly/latest/dg/generative-voices.html)
- Vozes generativas pt-BR estão em us-east-1, eu-central-1, us-west-2, Tóquio, Seul, Singapura, Sydney e também em Londres, Canadá e Zurique — [Polly generative voices](https://docs.aws.amazon.com/polly/latest/dg/generative-voices.html)

### Inferences
- O Azure HD é "real-time only", mas o fluxo por cena do canal já é de chamadas curtas, então isso não atrapalha.
- Um episódio de ~8.000 caracteres caberia numa única tarefa assíncrona do Polly, mas o controle por passagem pede uma chamada por cena em qualquer provedor.
- A cota de ~100 requisições por dia relatada no Gemini 3.8 bastaria para ~1 episódio por dia com retomadas (cerca de 50 cenas × 2). Fica apertada para três longos e Shorts por semana se tudo for gerado no mesmo dia.

### Gaps
- Entrada máxima por requisição no Gemini TTS e no Chirp 3 HD: não encontrada.
- Tamanho máximo de SSML e duração máxima por requisição em tempo real no Azure: não verificados.
- RPD e RPM oficiais por tier do Gemini 3.8 TTS: não publicados. Só há relato de usuário.
