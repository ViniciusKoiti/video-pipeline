# Serviços especializados pagos de TTS e clonagem de voz para narração expressiva em pt-BR (estado em novembro de 2026)

> Todas as páginas foram acessadas em **2026-11-18**, salvo indicação. "Primária" = página oficial do fornecedor;
> "secundária" = imprensa, agregador, blog de concorrente ou resumo de busca sem a página aberta (marcado como tal).
> Conversão para minutos: os próprios fornecedores usam de 750 a 1.000 caracteres por minuto de áudio (Cartesia diz
> 750–800 créditos/min; ElevenLabs e Inworld usam ~1.000 caracteres/min). As estimativas abaixo usam essa faixa.
> Cenário de custo: 100 min de áudio final por mês × 2 (retomadas) = **200 min gerados ≈ 150 mil a 200 mil caracteres/mês**.

## Quais serviços seguem operando em novembro de 2026 (e quais surgiram)

### Takeaway
Três dos dez nomes da lista não servem mais para cliente novo: **PlayHT** fechou (fim de 2025), **Hume** encerrou as APIs de TTS (Octave) e EVI em 13/11/2026, e a **Resemble AI** parou de vender voz para cliente novo (ago/2026) e virou empresa de detecção de deepfake. Surgiram modelos novos fortes: **Eleven v4** (28/09/2026), **Fish Audio Drama 3** (13/10/2026), **MiniMax speech-2.8**, **Cartesia Sonic 3.6**, **Speechify Simba 3.5** e **Inworld Realtime TTS-2**.

### Cited Findings
- **Hume (Octave):** o changelog oficial traz aviso de *sunset* das APIs de TTS e EVI datado de 2/10/2026: acesso termina em 13/11/2026 às 00:01 EST e os dados da conta são apagados depois dessa data (resumo de busca restrito a hume.ai; página não aberta) — [Hume changelog](https://dev.hume.ai/voice/changelog)
- A página de preços atual da Hume lista só Audio Decision API, Expression APIs, Human Feedback API, User Testing API e Speech Data, sem Octave — [Hume pricing](https://www.hume.ai/pricing)
- A página de docs que antes era a visão geral do TTS hoje descreve só a Audio Decisions API (analisa áudio, não gera fala) — [dev.hume.ai TTS overview](https://dev.hume.ai/docs/text-to-speech-tts/overview)
- Não foi possível confirmar se a Hume adiou o corte; o aviso de 13/11 já passou na data desta pesquisa — [Hume changelog](https://dev.hume.ai/voice/changelog)
- **PlayHT:** a Meta comprou a PlayAI (dona do PlayHT) em julho de 2025; terceiros dão 31/12/2025 como data de encerramento; a Stork.AI diz que o PlayHT nunca publicou o último dia, mas que o banner de encerramento já estava no ar em 6/1/2026; contas, clones e áudios teriam sido apagados sem migração (secundárias, de concorrentes) — [Stork.AI](https://www.stork.ai/blog/playht-alternatives-2026); [Murf, guia de transição](https://murf.ai/blog/play-ai-transition-guide)
- **Resemble AI:** o blog da própria empresa diz "We're not selling voice AI to new customers, we have put the force of the whole company behind detection"; os modelos abertos Chatterbox e DramaBox continuam livres sob o guarda-chuva Voice AI Research — [Resemble blog](https://www.resemble.ai/resources/why-a-former-voice-ai-company-went-all-in-on-deepfake-detection)
- A data (agosto de 2026, anúncio do CEO Zohaib Ahmed) vem de terceiro — [Voiceflow](https://www.voiceflow.com/blog/resemble-ai)
- A página de preços da Resemble hoje lista só detecção de deepfake (Flex US$ 0, Team US$ 350/mês, Business US$ 1.000/mês), sem TTS, clonagem ou speech-to-speech — [Resemble pricing](https://www.resemble.ai/pricing/)
- **ElevenLabs** lançou Eleven v4 e Eleven v4 Turbo: "Eleven v4 provides higher-quality, more expressive speech and improved voice cloning across more than 90 languages" — [ElevenLabs changelog 2026-09-28](https://elevenlabs.io/docs/changelog/2026/9/28)
- **Fish Audio Drama 3** lançado em 13/10/2026 (web, app e API) — [Fish Audio blog](https://fish.audio/blog/fish-audio-drama-3/)
- **Cartesia Sonic 3.6** é o modelo atual da página "latest" — [Cartesia docs](https://docs.cartesia.ai/build-with-cartesia/tts-models/latest)
- **MiniMax speech-2.8-hd/turbo** são os modelos de topo na tabela de preços; speech-2.6 e 02 aparecem como legado — [MiniMax pricing](https://platform.minimax.io/docs/guides/pricing)
- **Ranking de qualidade (secundário, Artificial Analysis, arena de preferência cega):** 1º Eleven v4 (Elo 1341, US$ 80/1M caracteres), 2º Eleven v4 Turbo (1341, US$ 40), 3º Qwen-Audio-3.1-TTS-Plus/Alibaba (1299), 4º Cartesia Sonic 3.6 (1295, US$ 49), 5º Speechify Simba 3.5 (1293, US$ 6,58), 6º Google Gemini 3.8 Flash TTS (1283), 7º Fish Audio Drama 3 (1279, US$ 15), 8º Smallest.ai Lightning V3.1 Pro (1278), 9º Inworld Realtime TTS-2 (1270, US$ 20,83), 15º Eleven v3 Conversational (1217). MiniMax não aparece no top 20. A página só tem filtro de sotaque US/UK, sem filtro de português — [Artificial Analysis leaderboard](https://artificialanalysis.ai/text-to-speech/leaderboard)

### Inferences
- A Chatterbox que o canal usa hoje é da Resemble; a empresa não vende mais voz nem produz modelos comerciais novos, então não há "versão paga da Chatterbox" para onde migrar.
- O ranking da Artificial Analysis mede preferência em inglês (filtro US/UK); serve como sinal de expressividade geral, não de sotaque brasileiro.
- Candidatos reais para a decisão: ElevenLabs (v4/v3/v2), Fish Audio (Drama 3/S2.1 Pro), MiniMax (2.8-hd), Cartesia (Sonic 3.6), Speechify (Simba 3.5), Inworld (TTS-2); Murf e WellSaid ficam como opções de estúdio com menos transparência de preço.

### Gaps
- Se a Hume de fato desligou o TTS em 13/11/2026 ou adiou: não confirmado.
- Data exata do fim do PlayHT: só fontes secundárias e conflitantes.
- Qwen-Audio (Alibaba), Gemini TTS e Smallest.ai não foram perfilados aqui (fora do escopo de "especializados" ou cobertos por outra frente); suporte a pt-BR deles não verificado.

## Suporte a pt-BR com sotaque brasileiro de verdade

### Takeaway
Quase todos dizem suportar "português", mas só **ElevenLabs Multilingual v2** (e o voice changer que herda a mesma lista) e **WellSaid** separam explicitamente Brasil de Portugal; Speechify afirma variantes regionais. Nos modelos mais expressivos (Eleven v3/v4, Fish Drama 3/S2.1, MiniMax 2.8, Cartesia 3.6) o português aparece como `pt` genérico. Não há avaliação independente de sotaque brasileiro: nenhuma fonte de ranking filtra português. A única forma confiável é um teste cego com o mesmo texto.

### Cited Findings
- **ElevenLabs:** Multilingual v2 é o único modelo cujo texto nomeia a divisão regional, "Portuguese (Brazil, Portugal)"; Eleven v3, v3 Conversational, v4 e v4 Turbo listam só "Portuguese (pt)", sem dizer se tratam pt-BR e pt-PT de forma diferente — [ElevenLabs models](https://elevenlabs.io/docs/overview/models)
- Eleven v4: mais de 90 idiomas; v3: mais de 70; Multilingual v2: 29 — [ElevenLabs models](https://elevenlabs.io/docs/overview/models)
- Em clone de voz: se o idioma não for suportado, o clone pode manter o timbre, mas "it will not be able to speak that language" — [ElevenLabs voice cloning](https://elevenlabs.io/docs/product-guides/voices/voice-cloning)
- **Fish Audio:** S2.1 Pro tem 83 idiomas (não listados um a um); S1 (descontinuado) lista 13, incluindo Portuguese, sem dizer se é brasileiro — [Fish models overview](https://docs.fish.audio/developer-guide/models-pricing/models-overview)
- Drama 3 "speaks 83 languages"; a página não nomeia português; a direção pode ser escrita "in whatever language you think in" — [Fish Audio blog Drama 3](https://fish.audio/blog/fish-audio-drama-3/)
- **MiniMax:** o parâmetro `language_boost` aceita "Portuguese" (sem variante regional) — [MiniMax T2A API](https://platform.minimax.io/docs/api-reference/speech-t2a-http)
- Contagem de idiomas do speech-2.8-hd é inconsistente entre revendedores (32 na Replicate, 40 em outros) — [Replicate](https://replicate.com/minimax/speech-2.8-hd) (secundária)
- **Cartesia:** Sonic 3.6 suporta 44 idiomas, português como `pt`; aceita "a supported regional locale code", mas a página não lista os locales — [Cartesia Sonic 3.6](https://docs.cartesia.ai/build-with-cartesia/tts-models/latest)
- Cartesia: cada clone instantâneo é feito de um idioma só; "Record in a language the speaker actually speaks" — [Cartesia clone voices](https://docs.cartesia.ai/build-with-cartesia/capability-guides/clone-voices)
- **Speechify:** Simba 3.5 cobre 48 idiomas num só id; Simba 3.2 é só inglês; Simba 3.0 cobre 6 idiomas em 7 locales — [Speechify pricing](https://speechify.ai/pricing)
- Variantes regionais incluídas ("Brazilian and European Portuguese are both covered") e todas as vozes falam os 48 idiomas (resumo de busca; página não aberta) — [Speechify models](https://speechify.ai/models)
- **WellSaid:** lista "Portuguese (Brazil)" e "Portuguese (Portugal)" — [WellSaid pricing](https://wellsaid.io/pricing)
- **Inworld:** "200+ languages" para TTS; português não nomeado — [Inworld pricing](https://inworld.ai/pricing)
- **Murf:** Falcon com "35+ languages" segundo a listagem da AWS; nenhuma fonte encontrada confirma pt-BR (secundária) — [AWS Marketplace](https://aws.amazon.com/marketplace/pp/prodview-iuh76esvdoirq)
- **Qualidade independente:** nenhum comparativo auditivo focado em sotaque brasileiro foi encontrado; um texto em pt-BR comparando Fish e ElevenLabs alerta que boa colocação geral não garante sotaque brasileiro e recomenda o mesmo roteiro curto nas duas plataformas (secundária) — [Quasa](https://quasa.io/pt/media/fish-audio-ou-elevenlabs-voz-melhor-no-ranking-custa-ate-6-vezes-menos)
- Artificial Analysis só filtra sotaque US/UK — [Artificial Analysis](https://artificialanalysis.ai/text-to-speech/leaderboard)

### Inferences
- Com clone da voz do dono (falante nativo brasileiro), o sotaque tende a vir da referência; o risco maior nos modelos `pt` genéricos é a prosódia e a pronúncia de palavras (vogais abertas/fechadas, "s" chiado), não o timbre. Isso precisa de escuta.
- A trilha mais "segura" em sotaque declarado é ElevenLabs Multilingual v2 (pt-BR explícito), mas é o modelo menos expressivo da casa; o v4, mais expressivo, só declara `pt`.

### Gaps
- Amostras oficiais em pt-BR de cada serviço não foram ouvidas (sem ouvido nesta pesquisa).
- Nenhuma avaliação independente de sotaque pt-BR (MOS, arena ou review) encontrada para nenhum serviço.
- Lista de locales da Cartesia e lista completa de idiomas do Fish S2.1/Drama 3: não encontradas.

## Controle de emoção, estilo e ênfase por trecho

### Takeaway
O controle mais rico e documentado por trecho está em **ElevenLabs v4/v3** (tags de áudio entre colchetes, CAIXA ALTA para ênfase, pontuação) e **Fish Drama 3** (direção em linguagem livre entre colchetes + tag pareada `<emphasis>…</emphasis>` que limita o efeito a palavras específicas; muda de emoção no meio da frase). **MiniMax** oferece um parâmetro de emoção por requisição (9 valores) + interjeições inline + pausas exatas; **Cartesia** tem tags SSML-like de emoção/velocidade/volume marcadas como beta/experimentais. Nenhum desses aceita SSML `<break>` no estilo clássico nos modelos expressivos da ElevenLabs.

### Cited Findings
- **ElevenLabs v4:** tags entre colchetes antes ou depois das palavras, ex.: "[whispers] I never knew it could be this way…"; exemplos: [laughs], [whispers], [sighs], [sarcastic], [curious], [excited], [crying], [mischievously]; não verbais: [short pause], [long pause], [clears throat]; frases descritivas como "[Softening, reflective]" funcionam — [ElevenLabs prompting v4](https://elevenlabs.io/docs/best-practices/prompting/eleven-v4)
- Ênfase por palavra: "Capitalize words to add stress, as in 'It was a VERY long day.'" — [ElevenLabs prompting v4](https://elevenlabs.io/docs/best-practices/prompting/eleven-v4)
- "Eleven v4 and Eleven v3 do not support SSML break tags"; pausas por tags, reticências e estrutura do texto; velocidade de 0,7 a 1,2 — [ElevenLabs prompting v4](https://elevenlabs.io/docs/best-practices/prompting/eleven-v4)
- Como o v4 também gera efeitos sonoros, uma tag vaga pode virar som; o guia recomenda descrever a qualidade da voz, ex. `[low, gravelly voice]`; "tag-following is improved but not perfect" — [ElevenLabs prompting v4](https://elevenlabs.io/docs/best-practices/prompting/eleven-v4)
- Blog do v4: "Start a sentence with an emotion, and Eleven v4 carries that tone across the line"; "Ellipses slow a line down, dashes cut a speaker off mid-sentence, and exclamation marks add intensity"; uma emoção por oração — [ElevenLabs blog v4](https://elevenlabs.io/blog/emotional-text-to-speech-with-eleven-v4)
- Entregas que já estão nos dados de treino da voz saem com mais facilidade; tags fora disso (ex.: sussurro numa voz que nunca sussurrou) são menos confiáveis; recomenda testar a própria voz — [ElevenLabs prompting v4](https://elevenlabs.io/docs/best-practices/prompting/eleven-v4)
- Guias de terceiros: "The voice still matters more than the tag"; amostras de clone monótonas dificultam saída expressiva (secundárias) — [Artlist](https://artlist.io/blog/elevenlabs-audio-tags/); [Jack Righteous](https://jackrighteous.com/es/blogs/ai-creator-tools/elevenlabs-ignoring-emotion-voice-performance)
- **Fish Drama 3:** direção entre colchetes, ex.: "[choked up, crying quietly] I left his jacket by the door."; `<emphasis>…</emphasis>` "directs only the words between the opening and closing tags"; "Add new direction where the mood changes, and the read changes there" — [Fish Audio blog Drama 3](https://fish.audio/blog/fish-audio-drama-3/)
- **Fish S2/S2.1 Pro:** pistas em linguagem natural entre colchetes, "not limited to a fixed set", ex. "[whispers sweetly]"; S2 não interpreta as tags `(parênteses)` do S1 (64+ expressões) — [Fish models overview](https://docs.fish.audio/developer-guide/models-pricing/models-overview)
- Fish diz que o Drama 3 é mais emotivo que o S2.1 Pro e cita 93,2% vs 88,1% no benchmark de robustez de pronúncia da Artificial Analysis (inglês) — [Fish Audio blog Drama 3](https://fish.audio/blog/fish-audio-drama-3/)
- **MiniMax:** `emotion` = happy, sad, angry, fearful, disgusted, surprised, calm, fluent, whisper; `fluent` e `whisper` só nos 2.6; 2.8 não aceita `whisper`; sem o parâmetro, o modelo escolhe a emoção pelo texto — [MiniMax T2A API](https://platform.minimax.io/docs/api-reference/speech-t2a-http)
- MiniMax: interjeições inline só no 2.8-hd/turbo: (laughs), (chuckle), (sighs), (breath), (gasps), (inhale), (exhale), (emm) etc.; pausa exata `<#x#>` de 0,01 a 99,99 s; speed 0,5–2, vol >0–10, pitch −12 a +12 — [MiniMax T2A API](https://platform.minimax.io/docs/api-reference/speech-t2a-http)
- **Cartesia:** Sonic 3.6 "varies its pacing and intonation to match the emotional context of the transcript", "without SSML tags or explicit instructions" — [Cartesia Sonic 3.6](https://docs.cartesia.ai/build-with-cartesia/tts-models/latest)
- Cartesia tem tags inline de speed, volume, emotion, break e spell; speed/volume/emotion em beta; "Emotion control is highly experimental, particularly when emotion shifts occur"; speed e volume chegaram a ficar desativados no sonic-3.5 (resumo de busca das docs) — [Cartesia SSML tags](https://docs.cartesia.ai/build-with-cartesia/capability-guides/ssml-tags); [Cartesia volume/speed/emotion](https://docs.cartesia.ai/build-with-cartesia/capability-guides/volume-speed-emotion)
- **Inworld:** lista "Steering (Realtime TTS-2 only)" sem descrever; outros controles: velocidade, temperatura, pronúncia customizada, voice design — [Inworld pricing](https://inworld.ai/pricing)
- **Speechify:** a página de preços lista "Streaming and SSML" nos planos Free e Starter — [Speechify pricing](https://speechify.ai/pricing)
- **Hume Octave** (descontinuado) era o "emotion by prompt" da lista: instruções de atuação em linguagem natural — [Hume blog Octave 2](https://www.hume.ai/blog/octave-2-launch) (contexto histórico; ver status acima)

### Inferences
- Para "suspense, tensão, calor" por passagem, ElevenLabs v4 e Fish Drama 3 são os únicos com direção livre por trecho e ênfase por palavra documentadas; MiniMax é mais "um estado emocional por chamada", o que obriga a quebrar a narração em mais pedaços.
- A convenção atual do canal (`<short pause>` no texto) não é portável: ElevenLabs usa `[short pause]`, MiniMax `<#0.4#>`, Cartesia tag `break`; o pipeline precisaria de um tradutor de marcação por provedor.
- O CAIXA ALTA que o dono já usa para pedir ênfase coincide com a convenção do ElevenLabs v4.

### Gaps
- Se as tags de áudio da ElevenLabs e a direção do Drama 3 funcionam igualmente bem em texto pt-BR: nenhuma fonte responde.
- Lista oficial de valores de emoção da Cartesia: não extraída.
- O que é o "steering" do Inworld TTS-2: não descrito.

## Clonagem de voz: instantânea × profissional, áudio mínimo, consentimento, propriedade

### Takeaway
**ElevenLabs** é o mais claro: IVC com 1–2 min (mínimo técnico 10 s), PVC com 30–180 min, treino de 3–6 h, verificação obrigatória de que a voz é sua, a partir do plano Creator; o v4 é o recomendado para PVC. **Cartesia** pede 10–60 s (instantâneo) e 30+ min (profissional, só do Startup para cima). **Fish** e **MiniMax** clonam com 10 s a poucos minutos, sem verificação documentada; o MiniMax apaga o clone que não for usado em 7 dias. Em nenhum caso o clone pode ser exportado como arquivo.

### Cited Findings
- **ElevenLabs IVC:** recomendado 1–2 min; cada arquivo ≥ 5 s e total ≥ 10 s; "Having more than 2-3 minutes of audio will yield little improvement"; sem treino — [ElevenLabs voice cloning](https://elevenlabs.io/docs/product-guides/voices/voice-cloning)
- **ElevenLabs PVC:** recomendado 30–180 min; a partir do Creator; treino "Generally fine-tuning takes 3-6 hours" (outras seções citam até 24 h); toda PVC passa por verificação de que a voz é sua (gravar trechos lidos); falhou, espera 24 h — [ElevenLabs voice cloning](https://elevenlabs.io/docs/product-guides/voices/voice-cloning)
- Vagas de PVC: Free/Starter 0; Creator e Pro 1; Scale 3; Business 10 — [ElevenLabs voice cloning](https://elevenlabs.io/docs/product-guides/voices/voice-cloning); [ElevenLabs pricing](https://elevenlabs.io/pricing)
- "You can only create a Professional Voice Clone of your own voice"; "Even with their consent, you cannot clone someone else's voice" — [ElevenLabs voice cloning](https://elevenlabs.io/docs/product-guides/voices/voice-cloning)
- Clones não podem ser baixados como arquivo; ficam na conta e podem ser usados por API; abaixo do Creator a PVC fica guardada mas inutilizável — [ElevenLabs voice cloning](https://elevenlabs.io/docs/product-guides/voices/voice-cloning)
- "PVCs are supported in v4"; PVCs "not fully optimized for Eleven v3"; o guia recomenda v4 para PVC — [ElevenLabs prompting v4](https://elevenlabs.io/docs/best-practices/prompting/eleven-v4)
- PVC treina automaticamente Flash v2.5, Turbo v2.5 e Multilingual v2; FAQ fala em 90+ idiomas na família v4 (há divergência interna entre FAQs) — [ElevenLabs voice cloning](https://elevenlabs.io/docs/product-guides/voices/voice-cloning)
- Changelog do v4: Text to Dialogue pode usar a versão IVC de uma PVC; campo `use_pvc_as_ivc` deixou de ser obsoleto — [ElevenLabs changelog 2026-09-28](https://elevenlabs.io/docs/changelog/2026/9/28)
- IVC incluído a partir do Starter (US$ 6) — [ElevenLabs pricing](https://elevenlabs.io/pricing)
- **Fish Audio:** Plus tem 10 vagas privadas + 1 profissional; Pro 5 profissionais; "Premium subscribers can use verified voices (that you own) for commercial purposes" — [Fish plan](https://fish.audio/plan/)
- Áudio mínimo divergente nas próprias páginas da Fish: 10 s no blog, 15 s na página de clonagem; as docs do SDK recomendam 2–3 amostras de menos de 30 s cada (resumos de busca) — [Fish blog](https://fish.audio/blog/ai-clone-famous-voices-2026-guide/); [Fish voice clone](https://fish.audio/voice-clone/); [Fish SDK docs](https://docs.fish.audio/sdk-reference/python/voice-cloning)
- A licença do Drama 3 proíbe clonar a voz de pessoa real sem consentimento — [Fish Audio blog Drama 3](https://fish.audio/blog/fish-audio-drama-3/)
- **MiniMax:** Rapid Voice Cloning custa US$ 1,5 por voz, cobrado no primeiro uso em síntese — [MiniMax pricing](https://platform.minimax.io/docs/guides/pricing)
- MiniMax: "If a cloned voice is not used within 7 days, the system will delete it" (referência oficial via resumo de busca) — [MiniMax voice cloning](https://platform.minimax.io/docs/api-reference/voice-cloning-clone)
- Áudio de 10 s a 5 min, mp3/m4a/wav, até 20 MB (fontes secundárias concordantes: Alibaba Cloud, Telnyx) — [Alibaba Cloud](https://help.aliyun.com/en/model-studio/mini-clone-api); [Telnyx](https://developers.telnyx.com/docs/voice/voice-design-lab/clone-voice/parameters)
- **Cartesia instantâneo:** "10 seconds of audio is enough to get started, and up to 60 seconds to better retain the speaker's accent" (60 s só no Sonic 3.6+); arquivo ≤ 16 MB; um idioma por clone — [Cartesia clone voices](https://docs.cartesia.ai/build-with-cartesia/capability-guides/clone-voices)
- **Cartesia profissional:** treina com "30 minutes or more of audio from the same speaker"; treino grátis; 2 vagas no Startup, 4 no Scale, nenhuma no Pro — [Cartesia clone voices](https://docs.cartesia.ai/build-with-cartesia/capability-guides/clone-voices); [Cartesia pricing](https://cartesia.ai/pricing)
- A página de clonagem da Cartesia não menciona consentimento — [Cartesia clone voices](https://docs.cartesia.ai/build-with-cartesia/capability-guides/clone-voices)
- **Speechify:** clonagem nos planos Starter e Pro — [Speechify pricing](https://speechify.ai/pricing); clone feito num plano pago funciona no Simba 3.5 com o mesmo id; endpoints de criação de voz devolvem 403 em jurisdições sem clonagem (resumo de busca) — [Speechify models](https://speechify.ai/models)
- **Inworld:** clonagem instantânea listada; clones profissionais: 2 (On-Demand), 4 (Creator), 10 (Builder)…; sem áudio mínimo nem preço na página — [Inworld pricing](https://inworld.ai/pricing)
- **WellSaid:** "Every voice WellSaid licenses for commercial use comes from a professional voice actor who gave consent"; clonagem própria não mencionada — [WellSaid pricing](https://wellsaid.io/pricing)
- **Murf:** fontes secundárias divergem (clonagem só em Business/Enterprise vs só Enterprise) — [Activepieces](https://www.activepieces.com/blog/murf-ai-pricing-2026-plans-limits-and-costs)

### Inferences
- O canal já tem gravações de referência em `data/voice-references/`; uma PVC de 30+ min na ElevenLabs ou Cartesia exigiria gravar bem mais do que hoje existe, enquanto IVC/Fish/MiniMax rodam com o que já há.
- A regra do projeto (referência de voz nunca enviada a provedor, salvo o volume do Modal, ADR 024) bate de frente com qualquer clone hospedado: todos estes serviços exigem subir a gravação. Isso pede decisão explícita do dono e provavelmente ADR nova.
- MiniMax: o clone some se ficar 7 dias sem uso; com 3 vídeos por semana não deve ser problema, mas uma pausa de produção apaga o clone.

### Gaps
- Termos de propriedade do clone e dos dados de voz na Fish, MiniMax, Cartesia e Speechify (o que o fornecedor pode fazer com a gravação): não extraídos dos termos de serviço.
- Se a clonagem da Speechify está disponível a partir do Brasil (geo-restrição): não verificado.
- Exigência de verificação/consentimento formal na MiniMax e na Cartesia: não encontrada.

## Direitos comerciais e monetização no YouTube por plano

### Takeaway
Regra comum: **plano gratuito não monetiza**, plano pago sim. ElevenLabs é explícita (Free exige crédito "elevenlabs.io" no título e proíbe uso comercial; conteúdo gerado durante assinatura paga vale para sempre; saída de "Beta Services" nunca é comercial). Fish tem contradição na própria página para o Free. Speechify e WellSaid não deixam claro por plano.

### Cited Findings
- ElevenLabs: "The free plan does not include a commercial license and cannot be used for any commercial purpose"; no Free, é preciso incluir "elevenlabs.io" ou "11.ai" no título — [ElevenLabs help: publicar conteúdo](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform)
- ElevenLabs: "All paid plans include a commercial license, provided you're not using Beta Services"; "Content generated during a paid subscription can be used commercially, and indefinitely"; "Content created outside of a paid subscription (before or after) cannot be used commercially"; "content generated using Beta Services cannot be used for any commercial purpose or in any production environment" — [ElevenLabs help: publicar conteúdo](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform)
- Licença comercial a partir do Starter (US$ 6) — [ElevenLabs pricing](https://elevenlabs.io/pricing)
- Fish: a lista de recursos do Free diz "Commercial use", mas o FAQ diz "Free plan users can only use generated content for personal, non-commercial projects"; Plus: "Commercial use allowed" — [Fish plan](https://fish.audio/plan/)
- Fish Drama 3 (pesos abertos, Fish Audio Community License v1.0): comercial grátis abaixo de US$ 500 mil de receita anual; acima disso, ou para oferecer como serviço/API, precisa de licença — [Fish Audio blog Drama 3](https://fish.audio/blog/fish-audio-drama-3/)
- Cartesia: uso comercial incluído do Pro (US$ 5) para cima; no Free "Not listed" — [Cartesia pricing](https://cartesia.ai/pricing)
- Inworld: On-Demand (pago por uso, US$ 0 de mensalidade) já inclui "Commercial license" — [Inworld pricing](https://inworld.ai/pricing)
- Speechify: a página de preços lista uso comercial só no Free e não o afirma para os pagos (lacuna/ambiguidade da página) — [Speechify pricing](https://speechify.ai/pricing)
- WellSaid: licenciamento comercial existe, mas não é atrelado a plano na página — [WellSaid pricing](https://wellsaid.io/pricing)
- MiniMax: a página de preços não traz termos de uso comercial — [MiniMax pricing](https://platform.minimax.io/docs/guides/pricing)
- Murf: terceiros dizem que todo plano pago inclui licença comercial (YouTube, anúncios) — [Activepieces](https://www.activepieces.com/blog/murf-ai-pricing-2026-plans-limits-and-costs) (secundária)

### Inferences
- Se a ElevenLabs classificar algum modelo como "Beta Services" (o v3 nasceu como alpha em 2025), a saída dele não pode ir para vídeo monetizado; convém confirmar o status do modelo escolhido no painel antes de produzir.
- Ao cancelar a ElevenLabs, os vídeos já gerados continuam monetizáveis; refazer uma cena depois, sem assinatura, não.
- Voz sintética na narração pode pedir divulgação de conteúdo alterado no YouTube; a política do canal (§5 do projeto) já prevê isso.

### Gaps
- Termos comerciais da MiniMax (propriedade da saída, uso em plataformas): não extraídos.
- Termos de uso comercial dos planos pagos da Speechify API: ambíguos na página; texto dos termos não lido.

## Preço por minuto, plano mínimo com uso comercial e clonagem, e custo mensal estimado (~200 min gerados)

### Takeaway
Para ~200 min gerados por mês (≈150–200 mil caracteres): **Fish Audio** (US$ 15/mês no Plus, ou ~US$ 3–11 via API) e **Speechify** (US$ 10/mês) são os mais baratos; **Cartesia** fica em ~US$ 8–12 (clone instantâneo) ou US$ 49 (clone profissional); **MiniMax** ~US$ 15–20 pago por uso; **ElevenLabs** ~US$ 22–36 no Creator (o mais barato com PVC) ou US$ 99 no Pro. Há divergência na própria ElevenLabs entre a página de planos e a de API.

### Cited Findings
**ElevenLabs** (preços padrão mensais; promoções de Black Friday só nos anuais)
- Planos: Free US$ 0 (10 mil créditos, ~10 min); Starter US$ 6 (US$ 1 no 1º mês; 30 mil, ~30 min; IVC, comercial); Creator US$ 22 (US$ 11 no 1º mês; 121 mil, ~121 min; 1 PVC); Pro US$ 99 (600 mil, ~600 min); Scale US$ 299 (1,8 M); Business US$ 990 (6 M). Minuto extra: ~US$ 0,20 (Starter), ~0,18 (Creator), ~0,17 (Pro+) — [ElevenLabs pricing](https://elevenlabs.io/pricing)
- Multilingual v2: 1 caractere = 1 crédito; custo específico do v3 não informado na página de planos; Voice Changer: 1.000 créditos/min — [ElevenLabs pricing](https://elevenlabs.io/pricing)
- API (pago por uso, igual em todos os planos): v4, v3 e Multilingual v2 US$ 0,08/1 mil caracteres; v4 Turbo e Flash US$ 0,04/1 mil; Voice Changer US$ 0,12/min — [ElevenLabs API pricing](https://elevenlabs.io/pricing/api)
- **Divergência:** a página de API diz que o Creator inclui 275.000 caracteres de v4/v3/v2 (e Pro 1.238.000), enquanto a página de planos diz 121 mil créditos (~121 min) para o Creator — [ElevenLabs API pricing](https://elevenlabs.io/pricing/api); [ElevenLabs pricing](https://elevenlabs.io/pricing)
- Artificial Analysis lista Eleven v4 a US$ 80/1M caracteres e v4 Turbo a US$ 40 (secundária) — [Artificial Analysis](https://artificialanalysis.ai/text-to-speech/leaderboard)

**Fish Audio**
- Free US$ 0 (8.000 créditos, até 7 min); Plus US$ 15/mês (ou US$ 11/mês no anual, US$ 132/ano; 250.000 créditos, até 200 min, 10 vozes privadas + 1 profissional, comercial); Pro US$ 100/mês (ou US$ 75/mês no anual; 2.000.000 créditos, até 1.620 min) — [Fish plan](https://fish.audio/plan/)
- Divergência na página: FAQ diz ~600–625 créditos/min, mas os limites implicam ~1.250 créditos/min — [Fish plan](https://fish.audio/plan/)
- API (por milhão de bytes UTF-8 de texto): `s2.1-pro` US$ 15; `s2-pro` US$ 15; `s2.1-pro-free` US$ 0 (uso justo, sem garantias); `drama-3` US$ 50 (promoção de US$ 10 "through Nov 30, 2026"); `s1` US$ 15, descontinuado, sai em 31/12/2026 — [Fish API pricing](https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits)
- Conflito de data da promoção do Drama 3: o blog diz 13/10 a 12/11; a página de preços da API diz até 30/11/2026 — [Fish Audio blog Drama 3](https://fish.audio/blog/fish-audio-drama-3/); [Fish API pricing](https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits)

**MiniMax** (pago por uso, USD)
- speech-2.8-hd US$ 100/1M caracteres; speech-2.8-turbo US$ 60/1M; 2.6/02 hd US$ 100, turbo US$ 60; Voice Design US$ 3 por voz; Rapid Voice Cloning US$ 1,5 por voz — [MiniMax pricing](https://platform.minimax.io/docs/guides/pricing)
- Pacotes de áudio mensais: Starter US$ 5 (100.000 pontos, 10 vagas de voz, 10 RPM); Standard US$ 30 (300.000; 100; 50 RPM); Pro US$ 99 (1.100.000; 250; 200 RPM); Scale US$ 249; Business US$ 999 — [MiniMax pricing](https://platform.minimax.io/docs/guides/pricing)

**Cartesia**
- Free US$ 0 (20 mil créditos, ~27 min); Pro US$ 5 (100 mil, ~133 min, comercial, clone instantâneo, sem PVC); Startup US$ 49 (1,25 M, ~1.667 min, 2 PVC); Scale US$ 299 (8 M, 4 PVC). Excedente: US$ 65/1M créditos (Pro), US$ 45 (Startup), US$ 38 (Scale); Sonic = 1 crédito por caractere, ~750–800 créditos/min; fala com PVC também 1 crédito/caractere, treino grátis — [Cartesia pricing](https://cartesia.ai/pricing)

**Speechify (API SpeechifyAI)**
- Free US$ 0; Starter US$ 10; Pro US$ 99; Scale US$ 499. Simba 3.5 incluído a partir de 21/11/2026: 333 mil (Free), 1,3 M (Starter), 9 M (Pro), 59,8 M (Scale) caracteres; tarifa a partir de 21/11/2026: US$ 15/12/10 por 1M (Starter/Pro/Scale); até lá, US$ 10/8/6 promocional — [Speechify pricing](https://speechify.ai/pricing)

**Inworld**
- Realtime TTS-2: US$ 25/1M caracteres (On-Demand, sem mensalidade), US$ 20 (Creator, US$ 25/mês), US$ 17,50 (Builder, US$ 100/mês); TTS-2 Flash US$ 15/10/9; a página assume ~1.000 caracteres/min — [Inworld pricing](https://inworld.ai/pricing)

**Murf** (sem página oficial legível; JS)
- Falcon anunciado a "1 cent per minute"; Falcon 2 lançado em 20/08/2026 a US$ 0,01/min gerado (secundárias) — [Murf Falcon](https://murf.ai/falcon); [The Next Web](https://thenextweb.com/news/murf-ai-falcon-2-voice-model-elevenlabs-price)
- Planos de estúdio: Creator a US$ 23 ou 29/mês e Business a US$ 79 ou 99/mês segundo fontes conflitantes (secundárias) — [Activepieces](https://www.activepieces.com/blog/murf-ai-pricing-2026-plans-limits-and-costs)

**WellSaid**
- Sem preço público: "Plans are scoped with our team based on how much voiceover you produce" — [WellSaid pricing](https://wellsaid.io/pricing)

### Inferences
Estimativas para 200 min gerados (≈150–200 mil caracteres), calculadas a partir das tabelas acima (não são preços cotados):
- **ElevenLabs:** pela página de planos, Creator (121 mil créditos) + 29–79 min extras × ~US$ 0,18 ≈ **US$ 27–36/mês**; pela página de API (275 mil caracteres no Creator), **US$ 22** bastariam. Pro (US$ 99) cobre com folga. Plano mínimo com comercial + IVC: Starter US$ 6 (só ~30 min); com PVC: Creator US$ 22. Por minuto: ~US$ 0,06–0,08 (API) a ~US$ 0,18 (plano).
- **Fish Audio:** Plus US$ 15/mês (ou US$ 11 no anual) cobre exatamente "até 200 min", sem folga; pela API, s2.1-pro ≈ **US$ 2,5–3,5/mês** e drama-3 ao preço cheio ≈ **US$ 8–11/mês** (bytes UTF-8 do português acentuado ficam um pouco acima do número de caracteres). Por minuto: ~US$ 0,011–0,016 (s2.1-pro) e ~US$ 0,04–0,05 (drama-3).
- **MiniMax:** speech-2.8-hd ≈ **US$ 15–20/mês** + US$ 1,5 por clone (~US$ 0,075–0,10/min); turbo ≈ US$ 9–12.
- **Cartesia:** Pro US$ 5 + excedente de 50–100 mil créditos × US$ 65/1M ≈ **US$ 8–12/mês** (clone instantâneo); com PVC, Startup **US$ 49/mês**.
- **Speechify:** Starter **US$ 10/mês** cobre (1,3 M caracteres de Simba 3.5) com muita folga.
- **Inworld:** On-Demand TTS-2 ≈ **US$ 4–5/mês**.
- **Speech-to-speech de 200 min na ElevenLabs:** US$ 0,12 × 200 ≈ US$ 24 pela API; o Creator inclui ~183 min de Voice Changer segundo a página de API.
- Qualquer um desses viola a regra atual do projeto (`MAX_API_SPEND_USD=0`, `ALLOW_PAID_API=false`); a escolha é decisão do dono e precisa de registro (ADR) antes de qualquer adapter.

### Gaps
- Custo em créditos do Eleven v3/v4 na página de planos e a razão da divergência créditos × caracteres: não encontrado.
- Conversão "pontos de áudio" → caracteres nos pacotes da MiniMax: não encontrado.
- Preço oficial dos planos e da API da Murf: página não legível; só terceiros.
- Preço da WellSaid: só sob consulta.

## API, limites de taxa e formatos de saída

### Takeaway
Todos os candidatos vivos têm API. Os limites são por concorrência (não por minuto) na maioria; para um canal que gera ~200 min/mês em lote, qualquer plano de entrada basta. O limite por requisição importa para cenas longas: Eleven v3 5.000 caracteres, v4 e MiniMax ~10.000, Fish Plus 15.000 por geração.

### Cited Findings
- **ElevenLabs:** limites por requisição: `eleven_v4` 10.000 caracteres (~10 min), `eleven_v3` 5.000 (~5 min), `eleven_multilingual_v2` 10.000, `eleven_flash_v2_5` 40.000; formato padrão no exemplo `mp3_22050_32` (a página não lista os formatos) — [ElevenLabs models](https://elevenlabs.io/docs/overview/models)
- `eleven_v4` é usado pela API Text to Dialogue ("for content creation and long-form audio"); requisições aceitam texto/ids anteriores e seguintes para continuidade entre gerações — [ElevenLabs changelog 2026-09-28](https://elevenlabs.io/docs/changelog/2026/9/28)
- Concorrência listada só para Realtime: Free 4, Starter 6, Creator 10, Pro 20, Scale 30, Business 40 — [ElevenLabs API pricing](https://elevenlabs.io/pricing/api)
- **Fish:** concorrência por gasto acumulado: 5 (< US$ 100), 15 (≥ US$ 100), 50 (≥ US$ 1.000); 429 sem `Retry-After` — [Fish API pricing](https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits)
- Fish: máximo por geração 500 caracteres (Free), 15.000 (Plus), 30.000 (Pro) — [Fish plan](https://fish.audio/plan/)
- **MiniMax:** "Must be less than 10,000 characters" (streaming recomendado acima de 3.000); formatos mp3, pcm, flac, wav, opus, pcmu; taxas 8–44,1 kHz; bitrate mp3 até 256 kbps; mono ou estéreo; URL de saída vale 24 h — [MiniMax T2A API](https://platform.minimax.io/docs/api-reference/speech-t2a-http)
- MiniMax: RPM dos pacotes 10 (Starter) a 800 (Business); pago por uso sem limite publicado — [MiniMax pricing](https://platform.minimax.io/docs/guides/pricing)
- **Cartesia:** concorrência de TTS 2 (Free), 3 (Pro), 5 (Startup), 15 (Scale); com excedente desligado, requisições são bloqueadas quando os créditos acabam — [Cartesia pricing](https://cartesia.ai/pricing)
- **Inworld:** concorrência 5 (On-Demand), 10 (Creator), 50 (Builder) — [Inworld pricing](https://inworld.ai/pricing)
- **Speechify:** limites e formatos não estão na página de preços (remete a docs.speechify.ai) — [Speechify pricing](https://speechify.ai/pricing)

### Inferences
- O limite de 5.000 caracteres do Eleven v3 e o "Text to Dialogue" do v4 sugerem gerar por cena (como o pipeline já faz), o que também casa com o refazer por cena (`--refazer`).
- WAV/PCM a 44,1 kHz está documentado só na MiniMax; para os outros, confirmar o formato antes de integrar ao nivelamento −16 LUFS (ADR 054).

### Gaps
- Formatos de saída de ElevenLabs, Fish, Cartesia e Speechify: não extraídos das páginas lidas.
- Limites por requisição de Cartesia, Speechify e Inworld: não encontrados.

## Speech-to-speech (gravar com emoção humana e converter para o timbre clonado)

### Takeaway
Só **ElevenLabs** tem speech-to-speech multilíngue documentado com português na lista (`eleven_multilingual_sts_v2`, mesmos 29 idiomas do Multilingual v2, que nomeia pt-BR), com preço claro. **Cartesia** tem um voice changer (API e ferramenta web) que mantém a entonação da gravação, mas sem idiomas nem preço publicados. Murf tem voice changer citado só por terceiros. Fish, MiniMax, Speechify e Inworld: não encontrado. Resemble tinha STS, mas não vende mais.

### Cited Findings
- **ElevenLabs:** `eleven_multilingual_sts_v2`, "State-of-the-art multilingual voice changer model (Speech to Speech)", mesmos 29 códigos do Multilingual v2 (inclui `pt`); `eleven_english_sts_v2` é só inglês — [ElevenLabs models](https://elevenlabs.io/docs/overview/models)
- Multilingual v2 nomeia "Portuguese (Brazil, Portugal)" — [ElevenLabs models](https://elevenlabs.io/docs/overview/models)
- Preço: 1.000 créditos/min na página de planos; US$ 0,12/min na de API; minutos incluídos: 50 (Starter), 183 (Creator), 825 (Pro) — [ElevenLabs pricing](https://elevenlabs.io/pricing); [ElevenLabs API pricing](https://elevenlabs.io/pricing/api)
- **Cartesia:** "Change the voice in a recorded clip"; ferramenta web aceita WAV e MP3; "Voice conversion changes the speaker's voice, not the language of the script"; a página recomenda escolher uma gravação com "the pauses and emphasis you want to keep" e conferir "changes in emphasis"; idiomas, limites e preço não informados — [Cartesia voice conversion](https://www.cartesia.ai/product/voice-conversion)
- Cartesia tem endpoint `voice-changer/bytes` que devolve a fala com a mesma entonação em outra voz (resumo de busca das docs) — [Cartesia API voice changer](https://docs.cartesia.ai/api-reference/voice-changer/bytes)
- A página de preços da Cartesia não diz se o voice changer está em algum plano — [Cartesia pricing](https://cartesia.ai/pricing)
- **Murf:** voice changer a US$ 0,10/min só em agregadores (não confirmado na Murf) — resumo de busca; ver [Activepieces](https://www.activepieces.com/blog/murf-ai-pricing-2026-plans-limits-and-costs)
- **Speechify:** a página de preços não cobre speech-to-speech — [Speechify pricing](https://speechify.ai/pricing)
- **Resemble:** página de preços atual sem speech-to-speech; não vende voz a cliente novo — [Resemble pricing](https://www.resemble.ai/pricing/); [Resemble blog](https://www.resemble.ai/resources/why-a-former-voice-ai-company-went-all-in-on-deepfake-detection)

### Inferences
- O speech-to-speech resolve o problema central ("narração chapada") transferindo a atuação do dono; o custo passa a ser tempo de gravação, não de texto. A ElevenLabs é a única opção com pt documentado e preço claro; a Cartesia exige teste para saber se aceita português.
- A qualidade do STS em pt-BR depende do clone de destino: com PVC do próprio dono, a conversão "gravação do dono → clone do dono" serve mais para limpar e padronizar o timbre do que para mudar a voz.

### Gaps
- Avaliação de qualidade do STS em pt-BR (ElevenLabs ou Cartesia): nenhuma fonte encontrada.
- Se Fish Audio, MiniMax, Speechify ou Inworld oferecem speech-to-speech: não encontrado nas páginas lidas.
- Idiomas, limite de duração e preço do voice changer da Cartesia: não publicados.
