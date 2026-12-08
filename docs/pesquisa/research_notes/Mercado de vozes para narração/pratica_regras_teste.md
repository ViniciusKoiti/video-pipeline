# Narração por IA em pt-BR para YouTube: evidência de qualidade, regras da plataforma e fluxos de produção (novembro de 2026)

> Notas de pesquisa para o relatório. Páginas consultadas em 2026-11-18, salvo indicação. Fonte "secundária" =
> blog, marketplace, fornecedor ou agregador; fonte "primária" = página oficial, lei, artigo científico ou documentação
> do próprio produto. Onde a página não tem data visível, isso está dito.

## 1. Evidência de qualidade em pt-BR (rankings, artigos e relatos de criadores)

### Takeaway
Não existe hoje um ranking público e independente de TTS medido em português brasileiro: os dois placares cegos de
referência (Artificial Analysis e TTS Arena do Hugging Face) medem, na prática, inglês. A evidência acadêmica em pt-BR
é pequena e converge num ponto útil para o canal: prosódia emocional é o ponto fraco de todos os sistemas em pt-BR, a
clonagem por áudio de referência "achata" a emoção, e o Chatterbox (motor atual do canal) tem MOS alto em português,
mas erra muitas palavras.

### Cited Findings

**Placares cegos (leaderboards)**
- Artificial Analysis Speech Arena: "Users listen to pairs of speech samples generated from the same text and choose which sounds more natural"; "Rankings are based on blind user votes in the Speech Arena"; compara cada provedor "using each provider's own native voices". A página não diz em que idioma são os textos; os filtros visíveis são sotaque (US e UK), categoria e tipo de modelo, sem filtro de idioma nem resultado em português — [Artificial Analysis, Speech Arena Leaderboard](https://artificialanalysis.ai/text-to-speech/leaderboard) (acesso 2026-11-18).
- Top do placar em 2026-11-18 (Elo; mês de lançamento): 1º Eleven v4 (1341; set/2026), 2º Eleven v4 Turbo (1341), 3º Qwen-Audio-3.1-TTS-Plus (1299), 4º Sonic 3.6 (1295), 5º Simba 3.5 (1293; nov/2026), 6º Gemini 3.8 Flash TTS (1283), 7º Fish Audio Drama 3 (1279), 8º Lightning V3.1 Pro (1278), 9º Realtime TTS-2 (1270), 10º Qwen-Audio-3.0-TTS-Plus (1262), 11º Gemini 3.8 Flash-Lite TTS (1262) — [Artificial Analysis](https://artificialanalysis.ai/text-to-speech/leaderboard) (lido por ferramenta de extração; conferir na página ao vivo).
- O topo muda rápido: Fun-Realtime-TTS (Alibaba) assumiu o 1º lugar em 3 jun 2026 — [Artificial Analysis, artigo de 2026-06-03](https://artificialanalysis.ai/articles/fun-realtime-tts-new-text-to-speech-model-topping-artificial-analysis-leaderboard); em set/2026, relatos secundários punham o Sonic 3.6 em 1º (~1279–1282 Elo) — [Digital Applied, 2026-09-24 (secundária)](https://www.digitalapplied.com/blog/best-text-to-speech-models-september-2026-ranked-priced); o melhor modelo de pesos abertos visto num desses retratos foi o Fish Audio S2 Pro (Elo 1121) — [offlinetts (secundária)](https://offlinetts.pages.dev/blog/tts-arena-leaderboard-2026/). Comunicados do tipo "Simba nº 1" são alegação de fornecedor — [Speechify blog (fornecedor)](https://speechify.ai/blog/simba-3-tops-artificial-analysis-tts-leaderboard).
- TTS Arena V2 (Hugging Face): textos de entrada "English-only for now, capped at 1,000 characters"; modelos só são revelados depois do voto; V1 está congelado — [TTS-AGI docs](https://tts-agi-docs.hf.space/); [TTS Arena 2.0, about](https://tts-agi-tts-arena-v2.hf.space/about).
- O "Open TTS Leaderboard" do Hugging Face é multilíngue, mas a visão padrão é inglês e o ranking é por WER médio (Seed TTS Eval e CV3 Eval); a própria nota adverte que desempenho em inglês não se transfere necessariamente a outros idiomas — [prismix.dev, espelho de post do Hugging Face (secundária)](https://prismix.dev/news/74c2ff7e2707).

**Artigos com pt-BR**
- Tagarela (arXiv 2603.15326, 16 mar 2026; Oliveira, Casanova et al.): corpus de podcasts com 8.130 h de português brasileiro e 842 h de europeu; Orpheus-TTS e Chatterbox treinados no subconjunto limpo de 2.800 h. MOS (50 avaliadores, 40 amostras): áudio real 4,231 ± 1,001; Chatterbox 4,176 ± 0,983; Orpheus 4,155 ± 1,001. WER (Whisper Large V3): Orpheus 0,095; Chatterbox 0,3111 ± 0,442. Os autores falam em "trade-off between Orpheus-TTS's linguistic precision and Chatterbox's focus on prosody"; a diferença de MOS fica dentro do desvio-padrão e não há teste de significância — [arXiv 2603.15326 (HTML)](https://arxiv.org/html/2603.15326).
- "Clonagem de Voz por IA para o Português Brasileiro em Contexto Assistivo: Desafios Comparativos em Cinco Ferramentas de Síntese de Fala" (Santos et al., UFMT; anais do STIL/SBC, cita trabalhos de 2026): avaliou ElevenLabs, XTTS-v2, Piper, StyleTTS 2/Kokoro-82M e F5-TTS+RVC numa voz infantil (170 enunciados, ~2 min 50 s). Painel de só 4 avaliadores da equipe, por consenso qualitativo (naturalidade, inteligibilidade, coerência emocional, precisão fonêmica) — [SOL/SBC, PDF](https://sol.sbc.org.br/index.php/stil/article/download/44625/44388/). Achados:
  - Resumo: "Two challenges persisted across all approaches: emotional prosody and PT-BR phonemes absent from English."
  - ElevenLabs: sem controle prosódico direto, foi preciso usar "estratégias tipográficas (reticências para ritmo mais lento, exclamações para animação, prefixos como 'Com voz muito assustada:')", com efeito "detectável em tristeza e cansaço, porém nulo para medo e surpresa"; geração "estocástica sem semente configurável".
  - XTTS-v2 e F5-TTS (clonagem por áudio de referência): o clipe de referência com emoção "atenuava sistematicamente os extremos prosódicos" ("Estou com medo" com voz tensa saía "próximo ao neutro").
  - Kokoro/StyleTTS 2 (treinados quase só em inglês): vogais nasais "soavam mitigadas ou substituídas por aproximantes ingleses" e o ditongo /ão/ "saía consistentemente comprometido".
  - RVC: "quando a entrada para o RVC era saída de TTS, a artificialidade da síntese era amplificada pelo conversor"; "Com voz humana como entrada, os resultados melhoraram".
  - Revisão citada no artigo: modelos de transferência de estilo "suavizam extremos emocionais" (Barakat et al., 2024) e "a geração prosódica é o componente mais frágil em TTS para PT-BR" (Maia et al., 2023).
- Estudo de diálogo de NPC em pt-BR (IEEE Xplore, documento 11338586): XTTS, Parler TTS, F5-TTS, Fish Speech e Orpheus; 13 falantes nativos; MOS médio 3,29; Parler TTS e XTTS melhores. Ano não visível no resumo; só li o resumo da busca, não o artigo — [IEEE Xplore](https://ieeexplore.ieee.org/document/11338586/).
- Certas Palavras (PROPOR 2026): corpus de rádio brasileira dos anos 1980–90 para testar TTS em diálogo ruidoso; fala sintética inteligível, mas avaliada como menos natural que a real; o MOS humano cobriu só o YourTTS — [ACL Anthology](https://aclanthology.org/2026.propor-1.81/).
- Referência antiga (2020): TTS-Portuguese Corpus, MOS 4,03 com Tacotron 2; segundo o artigo da UFMT, esse desempenho "não se sustenta em condições mais próximas do uso real" — [arXiv 2005.05144](https://arxiv.org/pdf/2005.05144); [SOL/SBC](https://sol.sbc.org.br/index.php/stil/article/download/44625/44388/). **Desatualizado** como retrato do estado da arte.

**Relatos de criadores brasileiros (todos secundários, vários com interesse comercial)**
- Kokoro: teste em issue do GitHub (nov/2026) registrou sotaque de Portugal nas vozes pf_dora, pm_alex e pm_santa "mesmo com fonemas escritos à mão" e "pouco treino em pt-BR"; ainda assim o responsável aprovou a pf_dora — [GitHub alexkads/RavenRS #85](https://github.com/alexkads/RavenRS/issues/85).
- Vozes neurais da Microsoft (Edge/Azure): guia de pt-BR diz que, para narração que precisa "soar brasileiro", Edge Online ou Piper "continuam melhores", e sugere Antônio ou Letícia para narração jornalística — [quick-tts (secundária)](https://quick-tts.com/pt-br/blog/melhores-vozes-tts-portugues-brasileiro-2026.html); guia de "canal dark" diz que Francisca e Antonio "fogem do padrão robótico" e aponta como contra do ElevenLabs o preço em dólar e a cota gratuita baixa para vídeos longos — [Lojinha Global (secundária)](https://lojinhaglobal.com.br/melhores-ias-narracao-canal-dark/).
- ElevenLabs é citado como "referência" de locução de marca em out/2026 em guias de ferramentas — [Escolheria (secundária)](https://www.escolheria.com.br/melhores-ias-para-voz/); [Nação Digital (secundária)](https://nacao.digital/blog/ia-de-voz/).
- Supertonic HD (local): "treinado para português de forma ampla, não marcadamente brasileira" — [quick-tts (secundária)](https://quick-tts.com/pt-br/blog/melhores-vozes-tts-portugues-brasileiro-2026.html).

### Inferences
- O Elo do Artificial Analysis e do TTS Arena não serve como prova de qualidade em pt-BR; serve só para escolher candidatos a testar. A decisão do canal precisa de um teste cego próprio (seção 4).
- O resultado do Tagarela casa com a queixa do dono: o Chatterbox soa natural em média, mas a taxa de erro alta (WER ~31%) e a variação entre tomadas explicam a necessidade do `vp voice --conferir` e de refazer cenas. "Plano" (sem emoção) é coerente com o achado da UFMT de que clonagem por referência atenua extremos.
- Três evidências independentes (UFMT, Barakat et al. citado, relatos de Kokoro) apontam o mesmo risco para modelos treinados majoritariamente em inglês: nasais e /ão/ mal formados, que soam "de Portugal" ou estrangeiros ao ouvido brasileiro.

### Gaps
- Não encontrado: ranking cego independente só com pt-BR (nenhum dos dois placares tem filtro de idioma).
- Não encontrado: avaliação publicada de Eleven v4, Gemini 3.8 Flash TTS, Qwen-Audio-3.1, Fish Audio Drama 3 ou Azure DragonHD em pt-BR.
- Não li: arXiv 2610.13175 ("How Should We Evaluate Naturalness for Synthetic Speech with a Foreign Accent?") e arXiv 2609.23807 (detecção de fala sintética em pt-BR por traços de sotaque); podem ter dados úteis.
- Não consultados: tutoriais em vídeo de criadores brasileiros (YouTube) e fóruns (Reddit/Discord); os relatos acima vêm só de blogs.

## 2. Fluxos que produzem narração com emoção real

### Takeaway
A evidência mais forte de emoção preservada vem da conversão de voz a partir de uma gravação humana (speech-to-speech):
o ElevenLabs Voice Changer aceita pt-BR e declara manter tom, emoção e sotaque da gravação; o Azure tem conversão
equivalente (`mstts:voiceconversion`); o RVC melhora com voz humana na entrada e piora com TTS na entrada. Tags de
emoção e SSML ajudam pouco em pt-BR: os estilos do Azure DragonHD e a ênfase por palavra estão documentados só para
inglês, e o Gemini não confirma variante brasileira. Locução humana custa, nas fontes achadas, de ~R$ 50 por minuto
(marketplace) a US$ 150–400 por 10 min de documentário (tabela internacional).

### Cited Findings

**(a) Speech-to-speech / conversão de voz**
- ElevenLabs Voice Changer: lista "Portuguese (Brazil, Portugal)" entre os 29 idiomas dos modelos multilingual v2 (o `eleven_english_sts_v2` só faz inglês); preserva "the tone and delivery of the original voice", "Greatly improved detection of tone and emotion" e "Language/accent retention" (o sotaque da gravação passa para a saída); máximo "300 seconds or 5 minutes of audio" e 50 MB por pedido; custo "solely duration-based at 1000 characters per minute"; dicas: "Be expressive in your recordings", cuidar do ganho do microfone, usar "Remove Background Noise", dividir gravações longas — [ElevenLabs docs, Voice changer](https://elevenlabs.io/docs/eleven-creative/playground/voice-changer).
- Azure Speech `<mstts:voiceconversion>`: a saída "follows the spoken words in the source audio", mantém "the timing and intonation from the source" e o timbre da voz-alvo; `<prosody>` e `<mstts:express-as>` são ignorados — [Microsoft Learn, SSML voice (atualizado 2026-08-18)](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup-voice).
- Seed-VC (aberto): conversão zero-shot (inclusive tempo real e canto) com referência de "1~30 seconds"; ajuste fino a partir de uma única fala, ~100 passos (~2 min numa T4); o modelo V2 tem `--convert-style` para converter sotaque e emoção; licença GPL-3.0; **repositório arquivado pelo autor em 21 nov 2025** (só leitura; último changelog 2025-03-03) — [GitHub Plachtaa/seed-vc](https://github.com/Plachtaa/seed-vc).
- RVC (aberto): no estudo da UFMT, chegou a resultado usável em 10 a 45 min de treino; converte o timbre "com alta fidelidade quando a entrada é voz humana gravada ao vivo", mas amplifica a artificialidade quando a entrada é TTS — [SOL/SBC](https://sol.sbc.org.br/index.php/stil/article/download/44625/44388/). Tutorial em português de 2023 descreve que o modelo capta "tom, sotaque e ritmo de fala" — [Olhar Digital, 2023 (desatualizado)](https://olhardigital.com.br/2023/07/02/dicas-e-tutoriais/como-usar-a-ia-rvc-que-imita-e-aprende-a-falar/).
- GPT-SoVITS: guia de 2026 diz que ~1 min de áudio basta para ajuste fino com melhor semelhança e controle emocional; licença MIT — [pasqualepillitteri.it (secundária)](https://pasqualepillitteri.it/pt/news/7058/gpt-sovits-clonagem-voz-guia).

**(b) Tags e prompts de emoção**
- Eleven v3: Portuguese entre os 70+ idiomas; tags de emoção ([sad], [angry]), de entrega ([whispers], [shouts]) e não verbais ([laughs], [sighs]); o comportamento das tags "depende da voz e do contexto"; modos de estabilidade Creative/Natural respondem mais às tags e Robust menos — [ElevenLabs v3](https://elevenlabs.io/v3); [ElevenLabs, Prompting Eleven v3](https://cdntest.elevenlabs.io/docs/best-practices/prompting). A ElevenLabs apresenta o Eleven v4 como o modelo "mais expressivo em emoção" até agora (faixa de anúncio na versão em chinês da página de TTS em português, vista só no resultado de busca; alegação do fornecedor) — [ElevenLabs, Portuguese TTS](https://elevenlabs.io/zh/text-to-speech/portuguese).
- Gemini 3.8 Flash TTS: emoção, ritmo e volume vão no campo `style`; o texto é tratado "strictly as a verbatim transcript"; tags inline em ângulo (`<laugh>`, `<sigh>`, `<short pause>`); para transcrições não inglesas, "continue to use English inline tags"; "extra prompt text increases drift"; sotaque se escolhe pela voz, não pelo `style`; a tabela de idiomas tem uma linha "Portuguese" sem variante brasileira — [Google AI Studio docs, speech generation](https://aistudio.google.com/docs/speech-generation).
- Azure DragonHD: lista longa de estilos (`sad`, `reflective`, `reassuring`, `sympathetic` etc.), mas "Styles are available on all English content for all voices"; paralinguísticos (respiração, suspiro, riso) "are available on all voices with all languages" — [Microsoft Learn, SSML voice](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup-voice).

**(c) SSML de pausa e ênfase**
- Azure: "The word-level emphasis tuning is only available for these neural voices: `en-US-GuyNeural`, `en-US-DavisNeural`, and `en-US-JaneNeural`"; `prosody rate` vai de 0,5× a 2×; `mstts:audioduration` até 300 s — [Microsoft Learn, SSML voice](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/speech-synthesis-markup-voice).

**(d) Reescrita do texto para o ritmo falado**
- Estudo da UFMT: reticências desaceleram, exclamações animam e prefixos de instrução mudam um pouco a entrega no ElevenLabs (efeito em tristeza e cansaço, nulo em medo e surpresa) — [SOL/SBC](https://sol.sbc.org.br/index.php/stil/article/download/44625/44388/).
- Anúncio de contratação de locutor (mai/2026) pede ritmo de 140–150 palavras por minuto para conteúdo educacional — [Workana (secundária)](https://www.workana.com/pt/job/locutor-ator-de-voz-para-narracao-de-conteudo-educacional-fintech).

**(e) Locução humana: preços (todos secundários)**
- Marketplace brasileiro: R$ 50,00 por minuto de locução, mais R$ 20,00 de edição com trilha e taxa de 20% — [Vintepila](https://www.vintepila.com.br/servicos/musica-e-audio/eu-vou-fazer-locucao-para-o-seu-comercial-ou-video/).
- Narrador online cobra por peça: R$ 9,69 até 40 s, R$ 16,99 até 1 min 20 s, R$ 24,99 até 2 min; peças longas sob orçamento — [Locutores On](https://locutoreson.com.br/narrador).
- Fiverr: locutora em português a US$ 60/hora, gigs de US$ 50–100 — [Fiverr BR](https://br.fiverr.com/yvettevoice).
- Workana: teto de R$ 350,00 num pedido de locução com entrega em um dia (anúncio antigo, 2021–2023) — [Workana](https://www.workana.com/job/locucao-m30).
- Calculadora brasileira estima R$ 28–96/h (Anápolis), R$ 42–144/h (Brasília) e R$ 47–162/h (São Paulo) para locutor autônomo em 2026; direito de uso pesa no preço — [Freelas em Crise (estimativa)](https://www.freelasemcrise.com.br/calculadoras/preco/locutor-narrador).
- Tabela internacional 2026: vídeo de YouTube/rede social de 5 min (~700 palavras) por US$ 80–180; narração de documentário de 10 min por US$ 150–400 — [Voice Bros](https://voicebros.com/en/voice-over-rates).
- Fornecedor de narração por IA afirma que locutor profissional ou sindicalizado fica entre US$ 50 e 300+ por minuto pronto (interesse comercial) — [Falconvid (fornecedor)](https://falconvid.ai/pt/blog/narracao-de-ia-ou-locutor-humano-custo).

**O que canais "faceless" fazem**
- O representante do YouTube (Rene Ritchie) citou como alvo da política de conteúdo inautêntico canais de slideshow "com a mesma narração" — [eWeek](https://www.eweek.com/news/youtube-responds-to-ai-concerns/); [TechCrunch, 2025-07-09](https://techcrunch.com/2025/07/09/youtube-prepares-crackdown-on-mass-produced-and-repetitive-videos-as-concern-over-ai-slop-grows).

### Inferences
- Para o problema "voz plana", o caminho com mais apoio nas fontes é o dono gravar a narração com a emoção que quer e converter para a voz clonada (ou mantê-la): a conversão preserva entonação e ritmo da fonte (ElevenLabs, Azure), e o RVC melhora com voz humana na entrada. Trocar de TTS sem gravar não resolve a emoção, segundo o estudo da UFMT.
- Se o dono grava a própria narração, a conversão de voz pode ser dispensável: a gravação já é a voz dele. A conversão só faz sentido para padronizar timbre, limpar a voz ou trocar a identidade vocal.
- Restrições do projeto: ElevenLabs e Azure são remotos e pagos acima da cota gratuita (regra 2.1 do CLAUDE.md, custo zero); Seed-VC e RVC rodam local, mas o Seed-VC está arquivado (sem manutenção) e é GPL-3.0. Enviar a gravação de referência a um provedor esbarra na ADR 024 (referência só no volume privado do Modal).
- Conta de volume (minha): 3 longos × ~8,5 min × ~4,3 semanas ≈ 110 min de narração por mês. A R$ 50/min (Vintepila) seriam ~R$ 5.500/mês; pela tabela da Voice Bros (US$ 150–400 por 10 min), ~US$ 1.650–4.400/mês. No Voice Changer, 110 min ≈ 110 mil caracteres por mês de cota (preço do plano não conferido).
- Para tags e SSML em pt-BR, as fontes sugerem pouco ganho: ênfase e estilos documentados só em inglês. O que resta é reescrever o texto (pontuação, frases curtas, ritmo de 140–150 ppm) e as pausas.

### Gaps
- Não encontrado: lista de vozes-alvo pt-BR do `mstts:voiceconversion` do Azure (a página remete a outra tabela, não lida).
- Não encontrado: preço atual dos planos do ElevenLabs e cota gratuita do Voice Changer em nov/2026.
- Não encontrado: teste publicado de tags do Eleven v3/v4 especificamente em português.
- Não encontrado: dados confiáveis sobre o que canais faceless profissionais de fato usam (só relatos de fornecedores e guias). Voices.com e 99Freelas: sem preço de pt-BR encontrado.
- Não encontrado: tabela de sindicato (SATED) para locução de vídeo para internet; os números acima são de marketplace e calculadora.

## 3. Políticas do YouTube (2026) e contexto legal brasileiro

### Takeaway
O YouTube dispensa expressamente a divulgação de conteúdo sintético para quem clona a própria voz para locução ou
dublagem; a obrigação vale para conteúdo realista que faça uma pessoa real parecer dizer o que não disse. A política
de monetização mira conteúdo "inautêntico" (produzido em massa, por modelo genérico), não o uso de voz de IA em si. No
Brasil, a voz tem proteção constitucional e pode ser dado biométrico sensível; clonar a própria voz com
consentimento não tem barreira legal identificada. O PL 2338/2023 ainda espera parecer na Câmara.

### Cited Findings

**Divulgação de conteúdo alterado ou sintético**
- Regra: "We require creators to disclose AI-generated or altered content that seems realistic." Precisa divulgar o que "Makes a real person appear to say or do something they didn't do", "Alters footage of a real event or place", "Generates a realistic scene that didn't actually occur" ou "Creates music that's the main focus of the video" — [YouTube Help, Disclosing use of altered or synthetic content](https://support.google.com/youtube/answer/14328491?hl=en) (sem data visível; acesso 2026-11-18).
- Dispensados, na mesma página: "Cloning one's own voice to create voice overs or dubs"; "Production assistance, like using generative AI tools to create or improve a video outline, script"; "Caption creation"; "voice or audio repair" — [YouTube Help](https://support.google.com/youtube/answer/14328491?hl=en).
- Penalidade: quem "consistently choose not to disclose" pode receber rótulo aplicado manualmente e "penalties from YouTube, including removal of content or suspension from the YouTube Partner Program"; e "Disclosing AI content alone won't limit a video's audience or impact its eligibility to earn money" — [YouTube Help](https://support.google.com/youtube/answer/14328491?hl=en).
- Texto mais antigo (blog de 18 mar 2024) dava como exemplo que exige divulgação "synthetically generating a person's voice to narrate a video" — [YouTube Blog, 2024-03-18](https://blog.youtube/news-and-events/disclosing-ai-generated-content/). A página de ajuda atual traz a exceção explícita da própria voz; o blog é anterior.

**Monetização: conteúdo inautêntico e reutilizado**
- Nota de 15 jul 2025: "We are also renaming this policy from 'repetitious content' to 'inauthentic content'"; "There is no change to our reused content policy"; "This type of content has always been ineligible for monetization under our existing policies" — [YouTube Help, YPP monetization policies](https://support.google.com/youtube/answer/1311392?hl=en).
- O corpo ainda usa o título "Generic or Repetitive Content". Não permitido: "AI-generated content made with generic or unoriginal templates giving the impression of mass production"; "Image slideshows, templated storylines, or scrolling text with minimal or no narrative, commentary, or educational value". Permitido: séries em que "each video has a distinct storyline, focus, or concept" e cuja substância seja "materially varied" — [YouTube Help](https://support.google.com/youtube/answer/1311392?hl=en).
- Seção de conteúdo insatisfatório: permitido usar "automated tools or templates", desde que "the final product must still demonstrate your creative vision"; exemplos permitidos: "using AI to edit your video scripts or generate a unique background visual" — [YouTube Help](https://support.google.com/youtube/answer/1311392?hl=en).
- Reutilizado, não permitido: "Content that exclusively features readings of other materials you did not originally create" — [YouTube Help](https://support.google.com/youtube/answer/1311392?hl=en).
- Personas de IA em temas sensíveis: canais com "AI-generated personas to deliver information on sensitive topics" (ex.: "An AI 'doctor' providing medical diagnoses, health advice, or wellness remedies") "will not be allowed to monetize" — [YouTube Help](https://support.google.com/youtube/answer/1311392?hl=en).
- A página não usa as palavras "text-to-speech", "synthetic voice" nem "narration" — [YouTube Help](https://support.google.com/youtube/answer/1311392?hl=en) (verificação da ferramenta de extração).
- Rene Ritchie chamou a mudança de pequena, que formaliza o combate a envios em massa e spam; citou slideshows com a mesma narração; reforçou a divulgação de conteúdo realista "regardless of how the content is created" — [eWeek](https://www.eweek.com/news/youtube-responds-to-ai-concerns/); uma checagem desmentiu o boato de que o YouTube só pagaria "vozes reais" a partir de 15 jul 2025 — [SOCH Fact Check](https://www.sochfactcheck.com/?p=18021).

**Brasil: voz, dados e projeto de lei de IA**
- Constituição, art. 5º, XXVIII, "a": "a proteção às participações individuais em obras coletivas e à reprodução da imagem e voz humanas, inclusive nas atividades desportivas"; art. 5º, X: imagem e honra invioláveis, com indenização — [Planalto, Constituição](https://www.planalto.gov.br/ccivil_03/constituicao/constituicao.htm).
- LGPD, art. 5º, II: dado sensível inclui "dado genético ou biométrico, quando vinculado a uma pessoa natural"; art. 11, I: tratamento de sensível com consentimento "de forma específica e destacada, para finalidades específicas"; art. 4º, I: a lei não se aplica a tratamento "realizado por pessoa natural para fins exclusivamente particulares e não econômicos" — [Planalto, Lei 13.709/2018](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm).
- A LGPD não define biometria tecnicamente; advogado sustenta que a voz só vira dado biométrico sensível quando usada para identificar alguém — [Confidata (secundária)](https://confidata.com.br/blog/lgpd-dados-biometricos-reconhecimento-facial-digital); [Migalhas](https://www.migalhas.com.br/quentes/446476/advogado-destaca-riscos-e-protecao-da-voz-em-jogos-que-usam-ia).
- ANPD: tomada de subsídios sobre dados biométricos de 2 jun a 1º ago 2025, item 5 da agenda regulatória 2025–2026 — [Participa + Brasil](https://www.gov.br/participamaisbrasil/ts-dados-biometricos); estudo técnico sobre deepfakes trata clonagem de voz como mídia sintética — [Machado Meyer (resumo)](https://www.machadomeyer.com.br/pt/inteligencia-juridica/publicacoes-ij/direito-digital/anpd-publica-estudo-tecnico-sobre-deepfakes-e-protecao-de-dados-pessoais). Nenhuma norma da ANPD específica sobre clonagem de voz foi encontrada.
- PL 2338/2023: aprovado no Senado em 10 dez 2024 — [Rádio Senado](https://www12.senado.leg.br/radio/1/noticia/2024/12/10/senado-envia-a-camara-proposta-que-regulamenta-uso-da-ia-no-brasil). Texto do Senado: uso de imagem e voz por IA deve respeitar os direitos da personalidade do Código Civil — [Computer Weekly](https://www.computerweekly.com/br/reportagen/Senado-aprova-projeto-de-lei-de-inteligencia-artificial-no-Brasil) — e depende de "consentimento prévio" — [Forbes Brasil](https://forbes.com.br/forbes-tech/2024/12/projeto-de-regulamentacao-da-ia-foi-aprovado-pelo-senado-o-isso-significa/); conteúdo sintético (inclusive áudio) "deverá conter identificador", com rotulagem a regulamentar — [Computer Weekly](https://www.computerweekly.com/br/reportagen/Senado-aprova-projeto-de-lei-de-inteligencia-artificial-no-Brasil).
- Situação na Câmara: em 7 nov 2026 o projeto seguia "aguardando parecer do relator na comissão especial"; o relator Aguinaldo Ribeiro disse em 24 ago 2026 que a votação ficaria para depois das eleições; o governo queria votar até dezembro — [LCF Consulting, monitor (secundária)](https://monitor.lcfconsulting.com.br/proposicoes/pl-2338-2023/); [Mobile Time, 2026-08-24](https://www.mobiletime.com.br/noticias/24/08/2026/marco-ia-voto-fim-do-ano/); [Rádio Corredor (secundária)](https://radiocorredor.com.br/posts/marco-legal-da-ia-pl-2338-camara).

### Inferences
- Para a voz clonada do próprio dono, a página de ajuda dispensa o rótulo de conteúdo sintético. Para vozes de catálogo (Azure Antonio, Gemini Charon, Kokoro), a página não fala de narração; o critério é "realista + pessoa real dizendo o que não disse", que uma voz genérica sem identidade de pessoa real não parece atender. O aviso de voz sintética do Azure registrado no CLAUDE.md vem dos termos do provedor, não do YouTube.
- O risco de monetização está no formato (modelo repetido, narração genérica, slideshow), não na voz. Pesquisa própria e variação por episódio (já exigidas no §5 do CLAUDE.md) são a defesa. A cláusula de "persona de IA em tema sensível" merece atenção num canal sobre desânimo: uma voz de catálogo apresentada como conselheira de saúde mental se aproxima do exemplo do "AI doctor"; a voz real ou clonada do dono, falando como ele, se afasta.
- Na LGPD, o dono é o titular e consente; o ponto que importa é o provedor que guarda a amostra e o modelo da voz (termos de retenção e de uso para treino), o que confirma a cautela da ADR 024.
- Se o PL 2338 for aprovado como saiu do Senado, áudio sintético poderá exigir identificador técnico (metadado), a regulamentar. Hoje não há obrigação em vigor.

### Gaps
- Não encontrado: data de última atualização das duas páginas de ajuda do YouTube (mostram só "©2026 Google").
- Não encontrado: regra do YouTube específica para Shorts com voz de IA, ou para voz sintética de catálogo usada como narradora.
- Não encontrado: número do artigo sobre imagem e voz no texto do Senado (não li o texto integral) e a página oficial da Câmara com a tramitação de nov/2026.
- Não encontrado: termos atuais de retenção de amostras de voz do ElevenLabs, Azure ou Modal.

## 4. Método de teste cego para comparar motores de TTS

### Takeaway
A literatura recomenda teste pareado (A/B) ou de vários estímulos lado a lado quando os sistemas são parecidos, volume
igualado, mesmo texto e mesmo falante quando possível, perguntas claras e estatística não paramétrica. MOS de testes
diferentes não se compara. Para um criador sozinho, isso vira um teste pequeno, mas com rótulos sorteados, loudness
igualado e uma referência humana escondida.

### Cited Findings
- Good practices for evaluation of synthesized speech (Cooper, Le Maguer, Klabbers, Yamagishi; arXiv 2503.03250, v2 de 8 out 2025): "pairwise comparisons can reveal more fine-grained differences than MOS tests"; "a true MUSHRA test for TTS does not exist since there are no anchors"; MOS de frases isoladas está saturado; citar o protocolo (Blizzard para naturalidade, ITU-T P.800 para qualidade) e os desvios; garantir que ouvintes entendam o que é "naturalidade" — [arXiv 2503.03250 (HTML)](https://arxiv.org/html/2503.03250v2).
- Mesmo guia: "it is necessary to be careful about the volume differences between the systems being compared", com o sv56demo (ITU P.56) como ferramenta comum; "Naturalness evaluations may also depend on speaker characteristics" (falantes diferentes confundem preferência pelo falante com qualidade do modelo) — [arXiv 2503.03250](https://arxiv.org/html/2503.03250v2).
- Mesmo guia: notas de MOS e MUSHRA são ordinais, então testes não paramétricos (Wilcoxon, Mann-Whitney U); para pares, binomial ou intervalo de Clopper-Pearson; "MOS values cannot be meaningfully compared across different papers or across separate listening tests"; relatar número de ouvintes, amostras por sistema, notas por amostra, teste estatístico, pergunta feita e escala; sem mínimo numérico de ouvintes, só "sufficient statistical power"; triar ouvintes não cooperativos — [arXiv 2503.03250](https://arxiv.org/html/2503.03250v2).
- Rethinking MUSHRA (arXiv 2411.12719): MUSHRA permite comparar sistemas em paralelo e capta diferenças sutis melhor que MOS; aponta dois problemas em TTS, viés de casar com a referência e ambiguidade de julgamento; segundo o resumo da busca, com condições controladas, ~20 ouvintes podem bastar; o estudo deles usou 492 ouvintes em hindi e tâmil — [arXiv 2411.12719](https://arxiv.org/html/2411.12719v3) (trecho dos 20 ouvintes não conferido no texto completo).
- Igualar loudness por ITU-R BS.1770-4 aparece como prática em testes de codificação de áudio — [documento de patente USPTO 11688408](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11688408).
- O Tagarela mediu inteligibilidade objetiva com WER do Whisper Large V3, ao lado do MOS — [arXiv 2603.15326](https://arxiv.org/html/2603.15326).
- O estudo da UFMT notou que o ElevenLabs gera saídas diferentes a cada execução, sem semente — [SOL/SBC](https://sol.sbc.org.br/index.php/stil/article/download/44625/44388/).

### Inferences (protocolo adaptado a um criador solo; proposta minha, apoiada nas fontes acima)
1. **Mesmo texto:** 4–6 trechos de 20–40 s do mesmo roteiro, cobrindo os papéis que importam (promessa, trecho reflexivo, pausa de aviso, gancho de retomada, chamada final) e pelo menos um nome estrangeiro.
2. **Referência humana escondida:** incluir o dono lendo os mesmos trechos como mais um "motor" sem rótulo. Substitui a âncora que falta ao MUSHRA em TTS e mostra a distância até a fala real.
3. **Mesmo falante quando der:** comparar a voz clonada do dono em cada motor; quando um motor só tem voz de catálogo, registrar que a diferença mistura falante e modelo.
4. **Várias tomadas:** como ElevenLabs e Chatterbox variam por execução, gerar 2–3 tomadas por motor e sortear qual entra, ou usar a melhor de N para todos os motores, nunca só para um.
5. **Loudness igual:** normalizar tudo ao mesmo alvo (no projeto, −16 LUFS e −1,5 dBTP da ADR 054), mesmo formato e taxa de amostragem, sem trilha, e cortar silêncios do início e do fim.
6. **Rótulos sorteados:** um script troca os nomes por letras aleatórias e guarda a chave num arquivo que só é aberto depois das notas; ordem diferente para cada ouvinte.
7. **Formato:** primeiro uma rodada de vários estímulos lado a lado (nota de 0 a 100 ou 1 a 5 por critério: naturalidade, emoção adequada ao trecho, sotaque brasileiro, erro de pronúncia); depois, A/B pareado só entre os 2 finalistas.
8. **Ouvintes:** o dono sozinho tende a reconhecer a própria voz e os motores. Somar 5–15 pessoas do público-alvo (20 a 30 anos), com fone, e uma pergunta de controle (um par idêntico repetido) para descartar quem vota ao acaso.
9. **Estatística simples (conta minha):** num A/B com 20 julgamentos, 15 vitórias de um lado dão p ≈ 0,021 unilateral (≈ 0,041 bilateral) no teste binomial; 14 de 20 dão p ≈ 0,058 unilateral, ainda não conclusivo. Com poucos ouvintes, tratar o resultado como indicativo e relatar n, pergunta e escala.
10. **Medida objetiva ao lado:** WER do Whisper sobre cada saída (o projeto já tem `vp voice --conferir`, ADR 062) para separar "soa natural" de "fala certo", como no Tagarela.

### Gaps
- Não encontrado: norma ou artigo que diga qual medida de loudness (P.56 ou BS.1770) é preferível para testes de TTS.
- Não li as recomendações ITU-R BS.1534 (MUSHRA) e ITU-T P.800/P.808 nos originais; os números de ouvintes vêm dos artigos citados, não das normas.
- Não encontrado: estudo de quantos ouvintes leigos bastam para detectar diferença entre motores de TTS de ponta em pt-BR.
