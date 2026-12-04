# Modelos abertos de TTS / clonagem de voz para narração expressiva em pt-BR (estado em novembro de 2026)

> Notas de pesquisa de 2026-11-18. Todas as páginas foram acessadas em 2026-11-18. "Primária" = repositório oficial, card oficial no Hugging Face, arquivo LICENSE, post oficial ou página de preços. "Secundária" = blog, agregador, benchmark de terceiros, Reddit. Onde a fonte não diz, está escrito "não encontrado". Não sou advogado: as leituras de licença resumem o texto, não são parecer jurídico.
>
> Contexto do pedido: o canal usa hoje o Chatterbox Multilingual (Resemble AI, MIT) numa GPU do Modal, com `exaggeration` e `cfg_weight`, clonando a voz do dono, e acha a narração em pt-BR sem emoção.

## 1. Suporte a pt-BR (oficial ou de comunidade), sotaque brasileiro × europeu e evidência de qualidade

### Takeaway
Entre os modelos com pt confirmado em fonte primária, só três têm algo explicitamente brasileiro: o pacote **Chatterbox-Multilingual-pt-br** (ajuste fino oficial da Resemble, MIT), as vozes pt-BR do **Kokoro** (sem clonagem) e o ajuste fino comunitário **F5-TTS-pt-br** (não comercial). Qwen3-TTS, Higgs TTS 3, VoxCPM2, OmniVoice, Pocket TTS, XTTS-v2, Voxtral e Fish S2 Pro dizem só "Portuguese", sem separar a variante. IndexTTS2/2.5, Zonos, CosyVoice 3, Spark-TTS, MaskGCT, Llasa, Kyutai TTS 1.6B, Sesame CSM, Dia e Step-Audio-EditX não listam português. Não achei nenhuma avaliação independente de sotaque brasileiro: as métricas de pt que existem são WER/CER e similaridade publicadas pelos próprios autores.

### Cited Findings

**Chatterbox (Resemble AI) — modelo atual do canal**
- O Multilingual V3 (500M parâmetros, "23+ languages") é o modelo multilíngue geral, e a lista inclui "Portuguese (pt)". O V2 ficou como checkpoint legado, carregado com `t3_model="v2"` — [README do GitHub](https://github.com/resemble-ai/chatterbox)
- Existe um "Single Language Pack" com seis ajustes finos de 500M: chinês, espanhol latino-americano, **português do Brasil**, espanhol da Espanha, português de Portugal e híndi — [README do GitHub](https://github.com/resemble-ai/chatterbox)
- O repositório `ResembleAI/Chatterbox-Multilingual-pt-br` (MIT) se descreve como tendo "language- and region-specific behavior for expressive text-to-speech and voice cloning". Arquivos: `t3_pt_br.safetensors`, `s3gen_v3`, `grapheme_mtl_merged_expanded_v1.json`; o T3 vem do passo 137400. O card não informa horas de dados pt-BR nem métricas — [card no HF](https://huggingface.co/ResembleAI/Chatterbox-Multilingual-pt-br)
- No post de lançamento do V3, o pt base tem 3,85% de CER e os pacotes de dialeto (pt-pt, pt-br) ficam entre 3,01% e 3,77% ("Portuguese shows a more modest improvement from the base model (3.85%) to the dialect packs (3.01-3.77%)"). A tabela do card no HF dá outros números (pt-br 0,35%, pt-pt 0,38%), e a divergência não é explicada — [post da Resemble, 10/06/2026](https://www.resemble.ai/resources/chatterbox-multilingual-v3-tts-with-embedded-watermarking-for-25-languages)
- O próprio Resemble diz que o pacote pt-BR busca comportamento de dialeto e controle de prosódia mais fortes (secundária, via resumo de busca) — [model page da Resemble](https://www.resemble.ai/learn/models/chatterbox-multilingual)
- Existe também um ajuste fino comunitário não oficial, `gorack/Chatterbox-TTS-Portuguese` (não avaliado) — [HF](https://huggingface.co/gorack/Chatterbox-TTS-Portuguese)

**Qwen3-TTS (Alibaba/Qwen) — novato forte**
- Suporta 10 línguas: chinês, inglês, japonês, coreano, alemão, francês, russo, português, espanhol e italiano. O README não separa pt-BR de pt-PT — [GitHub QwenLM/Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS)
- No teste zero-shot multilíngue em português (WER menor é melhor, SIM maior é melhor): 1.7B-Base WER 1,526 / SIM 0,817; 0.6B-Base 2,254 / 0,794; MiniMax 1,877 / 0,805; ElevenLabs 1,331 / 0,711 (números dos próprios autores). No CustomVoice, a WER em pt é 3,219 (0.6B) e 2,681 (1.7B) — [GitHub QwenLM/Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS); relatório técnico [arXiv 2601.15621](https://arxiv.org/abs/2601.15621)
- Um nó do ComfyUI diz usar um "checkpoint brasileiro" nos modos PT-BR. Não achei lançamento oficial pt-BR do Qwen3-TTS, então trato a afirmação como não verificada (secundária) — [comfy.icu](https://comfy.icu/node/Lyonir_Qwen3TTSVoiceClone)
- Num relato de uso em **francês** (não português), o blogueiro precisou fixar a seed, aparar o áudio, dar instrução por língua e ajustar parâmetros com cuidado, e diz que o Chatterbox não exigia nada disso (secundária, uma pessoa) — [archy.net](https://archy.net/from-qwen3-tts-to-chatterbox-finally-getting-voice-cloning-right/)
- Outro guia recomenda o Chatterbox para narração em inglês e o Qwen3-TTS para clonagem multilíngue (secundária) — [popularai.org](https://www.popularai.org/p/local-elevenlabs-alternative-qwen3-tts-chatterbox)

**Higgs TTS 3 / Higgs Audio v3 (Boson AI) — novato forte**
- O card fala em 102 línguas em duas faixas: 85 "polished, production-quality" e 17 "usable, but less polished". **O português está na faixa de cima**, numa única entrada com as bandeiras de Portugal e do Brasil, sem separar pt-BR. Não há números por língua (os benchmarks são médias macro) — [card bosonai/higgs-tts-3-4b](https://huggingface.co/bosonai/higgs-tts-3-4b)
- O Higgs Audio v2 (3B base, renomeado) traz a etiqueta "4 languages", sem dizer quais; o português não aparece — [card v2](https://huggingface.co/bosonai/higgs-audio-v2-generation-3B-base)

**VoxCPM2 (OpenBMB) — novato**
- 30 línguas oficiais, **português incluído**, mais nove dialetos chineses. A variante de pt não é informada — [GitHub OpenBMB/VoxCPM](https://github.com/OpenBMB/VoxCPM)

**OmniVoice (k2-fsa) — novato**
- "Over 600 languages". O português está na lista com cerca de 16.855 h de treino ("| 463 | Portuguese | pt | por | 16855.05 |"), sem variante — [docs/languages.md](https://raw.githubusercontent.com/k2-fsa/OmniVoice/master/docs/languages.md); [GitHub](https://github.com/k2-fsa/OmniVoice)

**Fish Audio S2 Pro e Drama 3**
- No S2 Pro, o português está na **faixa 2** (com coreano, espanhol, árabe, russo, francês e alemão); a faixa 1 é japonês, inglês e chinês — [card fishaudio/s2-pro](https://huggingface.co/fishaudio/s2-pro)
- O Drama 3 traz a etiqueta "83 languages" sem lista, e o card não menciona português — [card fishaudio/drama-3](https://huggingface.co/fishaudio/drama-3). Uma fonte secundária relata empate com o ElevenLabs v4 em clonagem em português, num teste de 24 línguas — [Magica](https://magica.com/news/fish-audio-drama-3-open-weights-commercial-limits)

**Voxtral TTS (Mistral)**
- 9 línguas: inglês, francês, espanhol, alemão, italiano, português, holandês, árabe e híndi. A variante não é informada, e o card não lista vozes prontas em pt — [card mistralai/Voxtral-4B-TTS-2603](https://huggingface.co/mistralai/Voxtral-4B-TTS-2603)

**XTTS-v2 (Coqui)**
- 17 línguas, entre elas "Portuguese (pt)", sem variante — [card coqui/XTTS-v2](https://huggingface.co/coqui/XTTS-v2)

**F5-TTS e ajuste fino pt-BR da comunidade**
- O F5-TTS oficial não informa as línguas dos checkpoints; o nome "F5-TTS_Emilia-ZH-EN" sugere chinês e inglês — [GitHub SWivid/F5-TTS](https://github.com/SWivid/F5-TTS)
- O `firstpixel/F5-TTS-pt-br` é ajuste fino sobre o F5-TTS, com etiquetas pt-br/brasil, e se diz "preliminary test" ("It only speaks portuguese as it is a preliminary test"). Dados: Common Voice pt mais um conjunto rotulado "facebook"; a etapa final tem cerca de 448 h e 90.947 clipes, mas os números se contradizem entre seções. Não há avaliação de sotaque. O texto de entrada precisa estar em minúsculas e com números por extenso (num2words pt_BR). 7.434 downloads no último mês e 75 likes — [card firstpixel/F5-TTS-pt-br](https://huggingface.co/firstpixel/F5-TTS-pt-br)

**Kokoro-82M**
- Três vozes de português brasileiro (`lang_code='p'`): `pf_dora` (feminina), `pm_alex` e `pm_santa` (masculinas). O G2P é "espeak-ng pt-br". A tabela de pt-BR não traz nota de qualidade, e o aviso geral diz que o suporte fora do inglês pode ser fraco — [VOICES.md](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md)

**Pocket TTS (Kyutai) — CPU**
- Línguas: "english, french, german, portuguese, italian, spanish, dutch". A voz portuguesa se chama "rafael", sem variante — [GitHub kyutai-labs/pocket-tts](https://github.com/kyutai-labs/pocket-tts)

**VibeVoice (Microsoft)**
- O português aparece só nas vozes experimentais do VibeVoice-Realtime-0.5B (nove línguas, código "PT", adicionadas em 16/12/2025). O TTS-1.5B fala em inglês, chinês e "other languages" sem lista — [GitHub microsoft/VibeVoice](https://github.com/microsoft/VibeVoice)

**Sem português listado (fonte primária)**
- IndexTTS-2.5: chinês, inglês, japonês, espanhol e árabe; o português não aparece; o IndexTTS-2 não traz lista — [GitHub index-tts](https://github.com/index-tts/index-tts)
- Zonos v0.1: "supports English, Japanese, Chinese, French, and German" — [GitHub Zyphra/Zonos](https://github.com/Zyphra/Zonos)
- CosyVoice 3: chinês, inglês, japonês, coreano, alemão, espanhol, francês, italiano e russo, mais de 18 dialetos chineses; o português não aparece — [GitHub FunAudioLLM/CosyVoice](https://github.com/FunAudioLLM/CosyVoice)
- Spark-TTS: inglês e chinês — [card SparkAudio/Spark-TTS-0.5B](https://huggingface.co/SparkAudio/Spark-TTS-0.5B)
- MaskGCT: treino só com o inglês e o chinês do Emilia (100 mil h) — [card amphion/MaskGCT](https://huggingface.co/amphion/MaskGCT)
- Llasa-1B: chinês e inglês, 250 mil h — [card HKUSTAudio/Llasa-1B](https://huggingface.co/HKUSTAudio/Llasa-1B)
- Kyutai TTS 1.6B: "English and French" — [card kyutai/tts-1.6b-en_fr](https://huggingface.co/kyutai/tts-1.6b-en_fr)
- Sesame CSM-1B: inglês; o card diz que o modelo tem "some capacity for non-English languages" por vazamento nos dados, mas que "likely won't do well" — [card sesame/csm-1b](https://huggingface.co/sesame/csm-1b)
- Dia: "The model only supports English generation at the moment" — [GitHub nari-labs/dia](https://github.com/nari-labs/dia)
- Step-Audio-EditX: mandarim, inglês, sichuanês e cantonês, com japonês e coreano desde 28/11/2025; o português não aparece, nem no roadmap — [GitHub stepfun-ai/Step-Audio-EditX](https://github.com/stepfun-ai/Step-Audio-EditX)
- Orpheus: modelos em inglês; o README não nomeia as línguas da família multilíngue (7 pares de pesquisa) — [GitHub canopyai/Orpheus-TTS](https://github.com/canopyai/Orpheus-TTS)
- Breeze TTS 2: o card no HF tem etiquetas só de inglês e chinês, embora a BreezeBlue fale em 50 línguas (secundária) — [MindStudio](https://www.mindstudio.ai/blog/breeze-tts-2-license-commercial-use)

**Rankings e benchmarks comparativos (secundários)**
- O ranking de pesos abertos do Artificial Analysis (Provider Voice), consultado em 18/11/2026, não traz nada específico de português; o filtro de sotaque cobre só US e UK. Topo dos pesos abertos: Fish Audio Drama 3 (Elo 1279, out/2026), Drama 3 Preview (1237), Breeze TTS 2 (1229, ago/2026), Ming-3.0-tts da Ant Group (1182, out/2026), Phonon 31M (1110, só inglês), Step Audio EditX (1101), Fish Audio S2 Pro (1101), Voxtral TTS (1094), Magpie-Multilingual 357M (1063), Kokoro 82M (1060) — [Artificial Analysis](https://artificialanalysis.ai/text-to-speech/leaderboard?open_weights=true)
- O benchmark de clonagem da Soniqo (julho de 2026, feito por fornecedor, 10 clipes por língua) testou OmniVoice, VoxCPM2, Chatterbox ML, Fish S2 Pro, Qwen3-TTS Base, F5-TTS, Higgs TTS 3 e IndexTTS2 em EN/DE/AR/ES/ZH, **sem português**, com controles de emoção neutros (expressividade não testada) — [Soniqo](https://soniqo.audio/blog/voice-cloning-benchmarks)

### Inferences
- O teste mais barato e de menor risco para o canal é trocar o Multilingual V3 genérico pelo **pacote pt-BR oficial do Chatterbox**: mesma família, mesma licença MIT, mesma infraestrutura no Modal. O ganho de CER que a Resemble declara para o pt é modesto (3,85% → 3,01–3,77%) e fala de inteligibilidade, não de emoção.
- Para trocar de família com pt confirmado e licença que permita monetizar, os candidatos são Qwen3-TTS, Higgs TTS 3 (pela concessão a criadores), VoxCPM2 e, com reservas de licença dos pesos, OmniVoice. Em todos o sotaque brasileiro depende do áudio de referência: nenhum separa pt-BR, então a voz clonada do dono em pt-BR vira a âncora de sotaque.
- Sem avaliação independente em pt-BR, qualquer escolha precisa de um teste cego local com a mesma referência e o mesmo trecho de roteiro, como o projeto já fez com o ritmo da voz.

### Gaps
- Não achei avaliação de ouvintes brasileiros (MOS, teste A/B, fórum ou Reddit brasileiro) para nenhum modelo aberto. As buscas por "Qwen3-TTS português brasileiro" só trouxeram páginas de SEO sem teste.
- Horas de pt-BR no pacote do Chatterbox: não encontrado. A divergência de CER entre o post e o card do HF ficou sem resposta.
- Línguas da família multilíngue do Orpheus: não confirmadas no README (o português não foi verificado).
- Lista de línguas do Drama 3 (83): não encontrada no card; o português não está confirmado em fonte primária.
- Magpie TTS Multilingual (NVIDIA): uma busca secundária diz que inclui português e que a clonagem foi removida; não verifiquei na fonte primária.
- Audio8-TTS-Realistic (Edge0, 0.6B, 23 línguas, Apache 2.0, segundo uma única fonte secundária: [artrealmai](https://artrealmai.com/article/audio8-tts-realistic-open-0-6b-voice-cloning-23-languages)): não verificado.
- Ming-3.0-tts (Ant Group): aparece no ranking, mas não pesquisei línguas nem licença.

## 2. Controle de emoção e estilo (como funciona e se vale para o português)

### Takeaway
O Chatterbox só tem dois botões globais (`exaggeration` e `cfg_weight`), e as tags paralinguísticas são do Turbo e do Nano, que só falam inglês. Isso combina com a queixa de narração chapada. Entre os modelos com português, os de controle mais rico são o **Higgs TTS 3** (tags em linha: 21 emoções, estilos, prosódia), o **Fish S2 Pro** (tags livres em linguagem natural, mas a licença não permite uso comercial), o **VoxCPM2** (orientação de estilo na própria clonagem) e o **Qwen3-TTS** (instrução em texto, mas só nos modelos sem clonagem). O controle mais fino de todos, o vetor de 8 emoções do IndexTTS2, não fala português.

### Cited Findings
- **Chatterbox:** os padrões `exaggeration=0.5` e `cfg_weight=0.5` "work well for most prompts across all languages". Para fala expressiva, o README sugere `cfg_weight` perto de 0,3 e `exaggeration` perto de 0,7 ou mais; exagero alto acelera a fala. Com referência em outra língua, `cfg_weight=0`. Esses parâmetros estão documentados só na seção do Chatterbox original. As tags paralinguísticas ([laugh], [chuckle], [cough]) "are now native to the Turbo model", e o Nano também as aceita; ambos são só inglês — [README](https://github.com/resemble-ai/chatterbox)
- **Chatterbox Multilingual V3:** o post de lançamento não descreve controle novo de emoção; a expressividade aparece só como meta de treino ("a stronger focus on high-quality, expressive, conversational data") — [post da Resemble](https://www.resemble.ai/resources/chatterbox-multilingual-v3-tts-with-embedded-watermarking-for-25-languages)
- **Qwen3-TTS:** o controle é um argumento `instruct` em linguagem natural (o exemplo pede tom raivoso). A tabela marca instrução para o VoiceDesign 1.7B e o CustomVoice 1.7B, e não para o 0.6B-CustomVoice nem para os Base (os que clonam). O código lista `instruct` como opcional nos dois CustomVoice, o que contradiz a tabela — [GitHub](https://github.com/QwenLM/Qwen3-TTS). A clonagem só funciona no modelo Base (secundária) — [Qwen3-TTS na busca: soniqo/guia](https://soniqo.audio/pt/guides/voice-cloning)
- **Higgs TTS 3:** tags em linha no formato `<|category:value|>`: 21 emoções (raiva, tristeza, diversão…), 3 estilos (canto, grito, sussurro), 9 efeitos (riso, suspiro, espirro…) e prosódia com velocidade (4 níveis), pausa (2), tom (2) e entrega (2). As tags de emoção, estilo e velocidade/tom/entrega vão no início; pausa e efeito, no ponto onde devem acontecer. O card não diz se funcionam igual em todas as línguas — [card](https://huggingface.co/bosonai/higgs-tts-3-4b)
- **Higgs Audio v2:** não tem parâmetro explícito de emoção; o card cita "automatic prosody adaptation during narration" e descrição de cena no prompt de sistema — [card v2](https://huggingface.co/bosonai/higgs-audio-v2-generation-3B-base)
- **VoxCPM2:** o Voice Design cria uma voz "from a natural-language description alone", com a descrição entre parênteses no início do texto; o Controllable Cloning traz "optional style guidance to steer emotion, pace, and expression". O README avisa que o resultado varia entre execuções e sugere tentar de 1 a 3 gerações — [GitHub](https://github.com/OpenBMB/VoxCPM)
- **Fish Audio S2 Pro:** tags entre colchetes em linha, com "free-form textual descriptions" (ex.: "[whisper in small voice]"), mais de 15.000 tags únicas — [card](https://huggingface.co/fishaudio/s2-pro). **Drama 3:** tags pontuais (suspiro, riso), até 16 falantes, e "natural-language control" sem detalhe — [card](https://huggingface.co/fishaudio/drama-3)
- **IndexTTS2/2.5:** emoção por (1) áudio de referência de emoção separado do timbre (`emo_audio_prompt`, força `emo_alpha` 0–1), (2) vetor de 8 emoções (feliz, raiva, triste, medo, nojo, melancólico, surpreso, calmo), (3) emoção tirada do texto (`use_emo_text`) e (4) descrição explícita (`emo_text`). O controle de duração exata do IndexTTS-2 "is not yet enabled in this release"; o 2.5 tem `duration_factor` de 0,5 a 2,0 (velocidade, não duração-alvo) — [GitHub](https://github.com/index-tts/index-tts)
- **Zonos:** condicionamento por taxa de fala, tom, frequência máxima, qualidade de áudio e emoções (felicidade, raiva, tristeza, medo) — [GitHub](https://github.com/Zyphra/Zonos)
- **CosyVoice 3:** "Supports various instructions such as languages, dialects, emotions, speed, volume, etc."; a sintaxe não está documentada no README — [GitHub](https://github.com/FunAudioLLM/CosyVoice)
- **Step-Audio-EditX:** edição com 14 tags de emoção, 32 de estilo (inclui "story", "warm", "comfort", "gentle", "news"), 22 paralinguísticas e velocidade; sem português — [GitHub](https://github.com/stepfun-ai/Step-Audio-EditX)
- **OmniVoice:** design por atributos (gênero, idade, tom, sussurro, sotaques do inglês, dialetos chineses), sem atributo de emoção; tags [laughter] e [sigh]. "Voice design is trained on Chinese and English data only" — [GitHub](https://github.com/k2-fsa/OmniVoice)
- **F5-TTS-pt-br:** a emoção não é recurso do modelo e depende de gravar referências no tom desejado — [card](https://huggingface.co/firstpixel/F5-TTS-pt-br)
- **Orpheus:** tags `<laugh>`, `<chuckle>`, `<sigh>`, `<cough>`, `<sniffle>`, `<groan>`, `<yawn>`, `<gasp>` (inglês) — [GitHub](https://github.com/canopyai/Orpheus-TTS)
- **Dia:** 21 tags não verbais entre parênteses, com o aviso "Use non-verbal tags sparingly" (só inglês) — [GitHub](https://github.com/nari-labs/dia)
- **Voxtral TTS:** o card promete "natural prosody and emotional range", sem controle explícito — [card](https://huggingface.co/mistralai/Voxtral-4B-TTS-2603)
- **Spark-TTS:** gênero, tom e taxa de fala para criar vozes; sem emoção — [GitHub](https://github.com/SparkAudio/Spark-TTS)
- **Kokoro, Pocket TTS, Kyutai TTS:** nenhum controle de emoção documentado — [VOICES.md](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md); [Pocket TTS](https://github.com/kyutai-labs/pocket-tts)
- O benchmark da Soniqo deixou os controles de emoção e estilo neutros, ou seja, ninguém mediu expressividade em pt (secundária) — [Soniqo](https://soniqo.audio/blog/voice-cloning-benchmarks)

### Inferences
- Para a voz clonada do dono, o caminho comum aos modelos de clonagem por referência (Chatterbox, Qwen3-TTS Base, F5) é gravar referências em vários registros (calmo, grave, curioso) e escolher por cena. O projeto já faz isso com `delivery` → referência (ADR 053), e é a alavanca que existe hoje sem trocar de modelo.
- O Higgs TTS 3 é o único candidato com português de primeira faixa, clonagem e tags de emoção por trecho ao mesmo tempo. Se as tags funcionam em pt é afirmação não verificada: o card não dá números por língua.
- O `instruct` do Qwen3-TTS não se aplica à voz clonada (o Base não tem instrução, segundo a tabela). Para o canal, ele só traria emoção por instrução numa voz desenhada ou numa voz pronta, não na voz do dono.

### Gaps
- Nenhuma fonte mostra se as tags de emoção do Higgs TTS 3, do VoxCPM2 ou do Fish funcionam em português com o mesmo efeito que em inglês ou chinês.
- O README do Chatterbox não confirma se `exaggeration` e `cfg_weight` têm efeito no pacote pt-BR; o card do pacote mostra só o uso básico.
- O texto completo de PROMPTING.md (Higgs) e de CONDITIONING_README.md (Zonos) não foi lido.

## 3. Clonagem a partir de áudio de referência (duração mínima e qualidade)

### Takeaway
Quase todos clonam com poucos segundos, mas nenhum documenta um mínimo rígido. As faixas declaradas vão de cerca de 3 s (Qwen3-TTS, Voxtral, OmniVoice) a 10–30 s (Zonos, Fish S2 Pro). Vários pedem a transcrição da referência para dar o melhor resultado (Qwen3-TTS, Higgs TTS 3, VoxCPM2 "Ultimate", Spark-TTS, Dia). Kokoro, VibeVoice-Realtime e Kyutai TTS 1.6B não clonam a partir de áudio do usuário.

### Cited Findings
- **Chatterbox:** clona por `audio_prompt_path`; o README não dá duração mínima — [README](https://github.com/resemble-ai/chatterbox); [card pt-BR](https://huggingface.co/ResembleAI/Chatterbox-Multilingual-pt-br)
- **Qwen3-TTS:** o README não declara mínimo; "3-second rapid voice clone" é texto de divulgação do Base. Pede `ref_text`, salvo com `x_vector_only_mode=True`, o que "may reduce quality" — [GitHub](https://github.com/QwenLM/Qwen3-TTS)
- **Higgs TTS 3:** duração não informada; fornecer a transcrição "materially improves cloning fidelity" — [card](https://huggingface.co/bosonai/higgs-tts-3-4b)
- **VoxCPM2:** clona "from a short reference clip", sem duração; o modo Ultimate Cloning pede transcrição; 5–10 min valem para ajuste fino, não para clonagem — [GitHub](https://github.com/OpenBMB/VoxCPM)
- **OmniVoice:** "Use a 3–10 seconds reference audio clip"; clipes mais longos deixam a inferência lenta e podem piorar a qualidade; referência em outra língua passa o sotaque dela — [GitHub](https://github.com/k2-fsa/OmniVoice)
- **Fish S2 Pro:** 10–30 s de referência, segundo o README do repositório — [GitHub fish-speech](https://github.com/fishaudio/fish-speech). **Drama 3:** o exemplo usa "a 3.9 s clip", sem mínimo — [card](https://huggingface.co/fishaudio/drama-3)
- **Zonos:** a lista de recursos fala em "10-30s speaker sample", e a introdução diz que funciona com "just a few seconds" — [GitHub](https://github.com/Zyphra/Zonos)
- **XTTS-v2:** "just a quick 6-second audio clip", sem mínimo formal — [card](https://huggingface.co/coqui/XTTS-v2)
- **F5-TTS-pt-br:** recomenda referência de cerca de 5 a 9 s — [card](https://huggingface.co/firstpixel/F5-TTS-pt-br)
- **Dia:** referência de cerca de 5 a 10 s, com a transcrição antes do roteiro — [GitHub](https://github.com/nari-labs/dia)
- **Voxtral TTS:** a Mistral fala em "3 seconds" (secundária), mas o card dos pesos abertos não confirma clonagem com áudio do usuário e manda a personalização para o AI Studio hospedado. O Slator diz que a versão aberta tem vozes fixas — [card](https://huggingface.co/mistralai/Voxtral-4B-TTS-2603); [Slator](https://slator.com/mistral-text-to-speech-model/)
- **Pocket TTS:** clona com um WAV em `--voice`, sem duração oficial; "the audio quality of the sample is also reproduced" — [GitHub](https://github.com/kyutai-labs/pocket-tts)
- **Kyutai TTS 1.6B:** a voz vem de embeddings pré-calculados num repositório de vozes; o card não fala em liberar o codificador — [card](https://huggingface.co/kyutai/tts-1.6b-en_fr)
- **Orpheus:** anuncia clonagem zero-shot, mas o modelo pré-treinado "hasn't been explicitly trained on the zero-shot voice cloning objective" — [GitHub](https://github.com/canopyai/Orpheus-TTS)
- **IndexTTS2:** clona o timbre por referência, e o README avisa que a amostragem aleatória de emoção "reduces the voice cloning fidelity" — [GitHub](https://github.com/index-tts/index-tts)
- **Similaridade de falante medida pela Soniqo** (cosseno do encoder próprio, sem pt; secundária): em espanhol, Chatterbox ML 0,708, Qwen3-TTS Base 0,710, Fish S2 Pro 0,633, Higgs TTS 3 0,623, VoxCPM2 0,641, OmniVoice 0,758; em inglês, IndexTTS2 0,738, F5-TTS 0,698, Chatterbox ML 0,642 — [Soniqo](https://soniqo.audio/blog/voice-cloning-benchmarks)
- **Qwen3-TTS em pt (números dos autores):** SIM 0,817 (1.7B-Base) contra 0,711 do ElevenLabs no mesmo teste — [GitHub](https://github.com/QwenLM/Qwen3-TTS)

### Inferences
- As gravações de referência do dono que o Chatterbox já usa (`data/voice-references/`) devem servir para qualquer candidato. Para Qwen3-TTS, Higgs TTS 3 e VoxCPM2 vale guardar a transcrição exata de cada WAV, já que os três dizem clonar melhor com ela.
- Pelas medidas secundárias (sem pt), o Chatterbox clona o timbre tão bem quanto os rivais. A queixa do canal tende a ser de prosódia e emoção, não de semelhança de voz.

### Gaps
- Nenhuma fonte mede similaridade de falante em português, exceto o Qwen3-TTS (números próprios).
- A duração mínima efetiva por modelo segue sem teste controlado em fonte primária.

## 4. Licença do código e dos pesos; uso comercial (YouTube monetizado)

### Takeaway
Para um canal monetizado, os candidatos com português que **permitem** uso comercial são: **Chatterbox, incluindo o pacote pt-BR** (MIT); **Qwen3-TTS** (Apache-2.0 no repositório; licença dos pesos não confirmada à parte); **VoxCPM2** (Apache-2.0 para código **e** pesos, "free for commercial use"); **Higgs TTS 3**, pela Creator Use Grant, que libera conteúdo monetizado com crédito obrigatório; **Kokoro** (Apache-2.0); e o **Fish Drama 3**, pela Fish Audio Community License, comercial abaixo de US$ 500 mil de receita anual, mas com o português não confirmado. **Não permitem** (ou exigem licença paga à parte): XTTS-v2 (CPML, não comercial inclusive para as saídas), F5-TTS e o ajuste fino pt-BR (CC-BY-NC), Fish S2 Pro (Research License), Voxtral (CC BY-NC 4.0), Spark-TTS (CC BY-NC-SA), MaskGCT e Llasa (CC BY-NC) e Breeze TTS 2 (pesquisa e não comercial). O IndexTTS2 permite uso comercial abaixo de limites enormes, mas não fala português.

### Cited Findings
- **Chatterbox:** o README diz que o código fica público "as an archive under the MIT license"; o card do pacote pt-BR traz MIT; o post da Resemble diz que o V3 sai "under MIT license". Toda saída leva marca d'água Perth ("imperceptible neural watermarks that survive MP3 compression"), e nenhuma das páginas diz se ela pode ser desligada — [README](https://github.com/resemble-ai/chatterbox); [card pt-BR](https://huggingface.co/ResembleAI/Chatterbox-Multilingual-pt-br); [post](https://www.resemble.ai/resources/chatterbox-multilingual-v3-tts-with-embedded-watermarking-for-25-languages)
- **Qwen3-TTS:** código Apache-2.0; o README não declara licença à parte para os pesos — [GitHub](https://github.com/QwenLM/Qwen3-TTS). A Gigazine e um espelho no Gitee dão Apache-2.0 (secundárias) — [Gigazine](https://gigazine.net/gsc_news/en/20260123-qwen3-tts-family-opensource)
- **VoxCPM2:** "VoxCPM model weights and code are open-sourced under the Apache-2.0 license"; os destaques falam em "free for commercial use" — [GitHub](https://github.com/OpenBMB/VoxCPM)
- **Higgs TTS 3:** "BOSON HIGGS TTS 3 RESEARCH AND NON-COMMERCIAL LICENSE AGREEMENT". A Seção II-A, "CREATOR USE GRANT (FREE FOR DIGITAL CREATORS)", permite "to use the Higgs Materials to create, reproduce, publish, distribute, and monetize Creator Content", "including ad-supported, sponsored, subscription, or otherwise monetized creator channels", só em canais próprios ("An entity acts as a Digital Creator only with respect to Creator Content published on its own channels"). **Crédito obrigatório**: "You must acknowledge Boson AI's Higgs Audio" no próprio áudio ou em texto "displayed prominently together with the content", com a sugestão "This audio was created with Boson AI's Higgs Audio — https://www.boson.ai/higgs-audio". A concessão não tem teto de inscritos nem de receita. Exigem licença comercial à parte: hospedar ou servir o modelo a terceiros, redistribuí-lo e embuti-lo em produto. Clonar pessoa real exige "explicit, verifiable consent", e usos públicos ou comerciais exigem guardar registros desse consentimento. Treinar ou destilar modelos não Boson é proibido — [LICENSE](https://huggingface.co/bosonai/higgs-tts-3-4b/raw/main/LICENSE); [card](https://huggingface.co/bosonai/higgs-tts-3-4b)
- **Higgs Audio v2:** "BOSON HIGGS AUDIO 2 COMMUNITY LICENSE AGREEMENT", derivada da Llama 3. Acima de "100,000 annual active users in the preceding calendar year" é preciso pedir licença ampliada. Exige exibir "Built with Higgs Materials licensed from Boson AI USA, Inc." e proíbe usar as saídas para melhorar outros LLMs — [LICENSE v2](https://huggingface.co/bosonai/higgs-audio-v2-generation-3B-base/raw/main/LICENSE). A barra lateral do repositório no GitHub mostra Apache-2.0 sem explicar a relação com essas licenças — [GitHub](https://github.com/boson-ai/higgs-audio)
- **Fish Audio Community License v1.0 (Drama 3 e código do fish-speech):** uso comercial "but only while Your Annual Revenue is less than USD 500,000", contando a receita bruta do licenciado e das afiliadas. As saídas são do usuário ("You own any outputs generated from the Models"), e gerar fala para conteúdo próprio não conta como Hosted Service. É proibido imitar a voz de pessoa identificável sem consentimento prévio. Quem distribui os materiais ou produto que os usa deve exibir "Built with Fish Audio" — [LICENSE](https://raw.githubusercontent.com/fishaudio/fish-speech/main/LICENSE). No card do Drama 3 a etiqueta diz "fish-audio-research-license", mas a seção de licença cita a Community License: conflito não resolvido — [card](https://huggingface.co/fishaudio/drama-3)
- **Fish S2 Pro:** "Fish Audio Research License"; "Commercial use requires a separate license from Fish Audio" — [card](https://huggingface.co/fishaudio/s2-pro)
- **IndexTTS2/2.5:** "bilibili Model Use License Agreement", cobrindo pesos e código, com "royalty-free limited license". Licença separada só para quem tem "more than 100 million monthly active users" ou receita anual acima de RMB 1 bilhão. Proíbe usar o modelo "to improve any AI model" (com exceções), exige manter avisos e uma cópia do acordo, e a versão em chinês prevalece. O README também diz "For commercial usage and cooperation, please contact indexspeech@bilibili.com" — [LICENSE](https://raw.githubusercontent.com/index-tts/index-tts/main/LICENSE); [GitHub](https://github.com/index-tts/index-tts)
- **XTTS-v2:** "Coqui Public Model License 1.0.0": "This license allows only non-commercial use of a machine learning model and its outputs". O uso não comercial vale só "so far as you do not receive any direct or indirect payment arising from the use of the model or its output"; "Use for revenue-generating activity" não é propósito não comercial — [LICENSE.txt](https://huggingface.co/coqui/XTTS-v2/raw/main/LICENSE.txt)
- **F5-TTS:** "Our code is released under MIT License"; "The pre-trained models are licensed under the CC-BY-NC license due to the training data Emilia" — [GitHub](https://github.com/SWivid/F5-TTS). O ajuste fino `firstpixel/F5-TTS-pt-br` herda cc-by-nc-4.0 — [card](https://huggingface.co/firstpixel/F5-TTS-pt-br)
- **Zonos:** repositório Apache-2.0; o README não declara licença à parte para os pesos — [GitHub](https://github.com/Zyphra/Zonos)
- **CosyVoice:** código Apache-2.0; licença dos pesos não declarada no README; aviso: "The content provided above is for academic purposes only" — [GitHub](https://github.com/FunAudioLLM/CosyVoice)
- **VibeVoice:** licença MIT, mas o README diz "We do not recommend using VibeVoice in commercial or real-world applications without further testing and development" e "This model is intended for research and development purposes only" — [GitHub](https://github.com/microsoft/VibeVoice)
- **Kokoro-82M:** Apache-2.0 nos metadados do card — [HF](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md)
- **Pocket TTS:** código MIT; licença dos pesos não encontrada no README; as licenças das vozes variam por voz; proíbe clonar "without explicit and lawful consent" — [GitHub](https://github.com/kyutai-labs/pocket-tts)
- **Kyutai TTS 1.6B:** "Model weights are licensed under CC-BY 4.0" (só en/fr) — [card](https://huggingface.co/kyutai/tts-1.6b-en_fr)
- **Orpheus:** Apache-2.0 — [GitHub](https://github.com/canopyai/Orpheus-TTS)
- **Spark-TTS:** pesos CC BY-NC-SA 4.0; a licença saiu de Apache 2.0 por causa dos termos de parte dos dados de treino — [card](https://huggingface.co/SparkAudio/Spark-TTS-0.5B)
- **MaskGCT:** cc-by-nc-4.0 — [card](https://huggingface.co/amphion/MaskGCT). **Llasa-1B:** CC BY-NC 4.0, que "prohibits free commercial use" — [card](https://huggingface.co/HKUSTAudio/Llasa-1B)
- **Sesame CSM-1B:** apache-2.0, acesso controlado, proíbe imitar pessoa real sem consentimento — [card](https://huggingface.co/sesame/csm-1b). **Dia:** Apache 2.0 no repositório — [GitHub](https://github.com/nari-labs/dia)
- **Voxtral TTS:** cc-by-nc-4.0 — [card](https://huggingface.co/mistralai/Voxtral-4B-TTS-2603)
- **Step-Audio-EditX:** código Apache-2.0; licença dos pesos não declarada no README — [GitHub](https://github.com/stepfun-ai/Step-Audio-EditX)
- **OmniVoice:** código Apache-2.0 na barra lateral; licença dos pesos não encontrada; "Users are strictly prohibited from using this model for unauthorized voice cloning" — [GitHub](https://github.com/k2-fsa/OmniVoice)
- **Breeze TTS 2:** código Apache 2.0; pesos sob "BreezeBlue Research and Non-Commercial License", que cobre também as saídas auto-hospedadas (secundária) — [MindStudio](https://www.mindstudio.ai/blog/breeze-tts-2-license-commercial-use)

### Inferences
- A regra do projeto já veta ativo CC-BY-SA ou NC no render (CLAUDE.md §2.3). Por coerência, um modelo com pesos NC (XTTS-v2, F5 pt-BR, Voxtral, Fish S2 Pro, Spark, MaskGCT, Llasa, Breeze) não deveria gerar a voz de um vídeo monetizado.
- O Higgs TTS 3 é usável no canal desde que o crédito vá junto do conteúdo. A forma mais simples seria a linha "This audio was created with Boson AI's Higgs Audio — https://www.boson.ai/higgs-audio" na descrição e no `credits.txt`. Se a descrição conta como "displayed prominently together with the content" é questão de interpretação a registrar como decisão do dono. A licença também pede registro do consentimento de quem empresta a voz; para a voz do próprio dono, basta uma declaração guardada.
- O Fish Drama 3 caberia no teto de US$ 500 mil, mas com o português não confirmado e o conflito de etiqueta de licença no card, fica como "acompanhar", não como candidato imediato.
- A licença dos pesos do Qwen3-TTS no card do HF precisa ser conferida antes de adotar (o README só fala do código).

### Gaps
- O card do Qwen3-TTS no Hugging Face não foi acessado; a licença dos pesos fica como "Apache-2.0 segundo fontes secundárias".
- O estado da Coqui (empresa) e a possibilidade de comprar licença comercial do XTTS-v2: não encontrado nas páginas lidas (o card não tem data nem preço).
- Licença dos pesos do OmniVoice, do Zonos, do CosyVoice 3, do Step-Audio-EditX e do Pocket TTS: não encontrada nos READMEs.
- O texto integral da Fish Audio Research License (S2 Pro) não foi lido.

## 5. Hardware (VRAM), velocidade e custo aproximado por minuto de áudio numa GPU alugada (Modal)

### Takeaway
Os preços do Modal, consultados em 18/11/2026 e cobrados por segundo, vão de US$ 0,000222/s na L4 a US$ 0,001097/s na H100, e o plano Starter dá US$ 30 por mês em créditos. Com o RTF publicado pelos autores, o custo de GPU fica na casa de **US$ 0,01 por minuto de áudio** para os modelos grandes rápidos (Higgs TTS 3 na H100, Drama 3 na H200). Para modelos de 0,5–2B numa L4 ou A10 deve ser da mesma ordem ou menor. Um ensaio de cerca de 9 min com três tomadas por cena custa centavos de GPU, sem contar o arranque a frio. Numa máquina fraca só com CPU, os únicos viáveis com português são o **Kokoro** (sem clonagem) e o **Pocket TTS** (100M, clona, sem emoção).

### Cited Findings
- **Preços do Modal (por segundo; por hora = ×3600, cálculo meu):** B200 US$ 0,001736 (US$ 6,25/h); H200 US$ 0,001261 (US$ 4,54/h); H100 US$ 0,001097 (US$ 3,95/h); RTX PRO 6000 US$ 0,000842 (US$ 3,03/h); A100 80 GB US$ 0,000694 (US$ 2,50/h); A100 40 GB US$ 0,000583 (US$ 2,10/h); L40S US$ 0,000542 (US$ 1,95/h); A10 US$ 0,000306 (US$ 1,10/h; a página diz "A10", não "A10G"); L4 US$ 0,000222 (US$ 0,80/h); T4 US$ 0,000164 (US$ 0,59/h). CPU a US$ 0,0000131 por núcleo por segundo; memória a US$ 0,00000222 por GiB por segundo. Plano Starter com "$30 / month free credits" — [Modal Pricing, acesso em 18/11/2026](https://modal.com/pricing)
- **Higgs TTS 3:** na H100, bf16, concorrência 1: RTF 0,147 e 617 ms de latência média; concorrência 16: RTF 0,262. A metadata indica 5B parâmetros (BF16), e o texto fala em backbone de ~4B. VRAM não informada — [card](https://huggingface.co/bosonai/higgs-tts-3-4b). A Soniqo mediu pico de RSS de 8,0 GB e RTF mediano de 0,78 em hardware não informado (secundária) — [Soniqo](https://soniqo.audio/blog/voice-cloning-benchmarks)
- **Fish Drama 3:** 35B no total, 3B ativos (MoE), especialistas em FP8; na H200, fluxo único: RTF médio 0,131 e primeiro áudio em 88,9 ms (mediana). VRAM não informada no card — [card](https://huggingface.co/fishaudio/drama-3). Uma fonte secundária diz que precisa de 48 GB ou mais de memória NVIDIA em FP8 (não confirmado no card) — [resumo via MarkTechPost/Magica](https://www.marktechpost.com/2026/10/14/fish-audio-drama-3-open-weight-tts-model/)
- **Fish S2 Pro:** 5B (BF16); na H200, RTF 0,195 e cerca de 100 ms até o primeiro áudio — [card](https://huggingface.co/fishaudio/s2-pro)
- **VoxCPM2:** cerca de 8 GB de VRAM; RTF ~0,30 numa RTX 4090 com PyTorch e ~0,13 com Nano-vLLM; ~1,76 em GGUF Q8_0 num Apple M4 Pro (Metal) — [GitHub](https://github.com/OpenBMB/VoxCPM)
- **OmniVoice:** numa H100 fp16, clonando, lote 1: RTF 0,0899 (0,0367 com FlashInfer e CUDA graphs). Testado em Intel Arc A310 (4 GB) — [GitHub](https://github.com/k2-fsa/OmniVoice)
- **Qwen3-TTS:** o README não informa VRAM; sugere FlashAttention 2 para reduzir memória e usa bfloat16 em `cuda:0` — [GitHub](https://github.com/QwenLM/Qwen3-TTS). A Soniqo mediu pico de RSS de 1,8 GB e RTF de ~1,7 no 1.7B, hardware não informado (secundária) — [Soniqo](https://soniqo.audio/blog/voice-cloning-benchmarks)
- **Chatterbox:** 500M no Multilingual V3 e nos pacotes de língua; Nano de 110M "built for CPU and on-device use" (só inglês). O README não informa VRAM — [README](https://github.com/resemble-ai/chatterbox)
- **IndexTTS-2.5:** 0,8B; FP16/BF16 reduzem VRAM com "very small quality loss"; benchmarks numa RTX 4090; VRAM não informada — [GitHub](https://github.com/index-tts/index-tts). A Soniqo mediu pico de RSS de 2,9 GB no IndexTTS2 (secundária) — [Soniqo](https://soniqo.audio/blog/voice-cloning-benchmarks)
- **Zonos:** pede ao menos 6 GB de VRAM; a variante híbrida exige NVIDIA série 3000 ou mais nova; RTF de ~2x em tempo real numa RTX 4090; CPU possível, mas muito mais lento — [GitHub](https://github.com/Zyphra/Zonos)
- **Voxtral TTS:** "can run on a single GPU with >= 16GB memory", servido com vLLM-Omni ≥ 0.18.0 — [card](https://huggingface.co/mistralai/Voxtral-4B-TTS-2603)
- **Step-Audio-EditX:** 12 GB recomendados (16 GB por segurança) para o 3B; AWQ 4-bit em ~8–10 GB — [GitHub](https://github.com/stepfun-ai/Step-Audio-EditX)
- **Dia:** ~4,4 GB em bf16/fp16 numa RTX 4090 — [GitHub](https://github.com/nari-labs/dia)
- **Pocket TTS (CPU):** ~100M parâmetros; "~6x real-time on a CPU of MacBook Air M4"; primeiro trecho em cerca de 200 ms com 2 núcleos; numa VM de 4 vCPU, ~2,3–2,5x o tempo real — [GitHub](https://github.com/kyutai-labs/pocket-tts)
- **Kokoro:** 82M parâmetros (nome do modelo) — [HF](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md)
- **RTF medianos da Soniqo** (hardware não informado; menor é mais rápido; secundária): OmniVoice 0,17–0,22; F5-TTS 0,57; Higgs TTS 3 0,78; IndexTTS2 1,0; VoxCPM2 ~1,1; Qwen3-TTS ~1,7; Fish S2 Pro ~2,8 — [Soniqo](https://soniqo.audio/blog/voice-cloning-benchmarks)

### Inferences
- **Fórmula de custo:** custo por minuto de áudio = RTF × 60 s × preço por segundo da GPU. Por minuto de GPU: L4 US$ 0,0133; A10 US$ 0,0184; L40S US$ 0,0325; A100 40 GB US$ 0,0350; A100 80 GB US$ 0,0416; H100 US$ 0,0658; H200 US$ 0,0757 (cálculo sobre a página do Modal).
- **Exemplos com os RTF dos próprios autores** (só GPU, sem arranque a frio, CPU nem memória):
  - Higgs TTS 3 na H100: 0,147 × 0,0658 ≈ US$ 0,010 por minuto de áudio.
  - Drama 3 na H200: 0,131 × 0,0757 ≈ US$ 0,010/min, mas o carregamento de 36B parâmetros a cada arranque a frio deve dominar o custo real (inferência minha, não medida).
  - OmniVoice na H100: 0,0899 × 0,0658 ≈ US$ 0,006/min.
  - VoxCPM2 a RTF ~0,30, numa GPU de desempenho parecido com a 4090 (a L40S é da mesma geração Ada; a equivalência é suposição): ≈ US$ 0,010/min.
  - Modelo de 0,5–2B a RTF 1,0 numa L4: ≈ US$ 0,013/min.
- Um ensaio de ~9 min com 3 tomadas por cena dá ~27 min de áudio, ou cerca de US$ 0,3–0,4 de GPU, muito abaixo dos US$ 30 de crédito mensal do Modal. Isso combina com a regra de custo zero na validação enquanto couber no crédito gratuito. O custo dominante tende a ser o arranque a frio dos modelos grandes (4–36B), não a síntese.
- Na máquina local só com CPU, Higgs TTS 3, Drama 3, Voxtral, Qwen3-TTS 1.7B e VoxCPM2 não são práticos. Ficam Kokoro e Pocket TTS, ambos sem controle de emoção.

### Gaps
- VRAM oficial do Chatterbox V3, do Qwen3-TTS, do IndexTTS2 e do Higgs TTS 3: não encontrada em fonte primária (só o RSS de terceiros).
- Nenhuma fonte dá RTF medido numa L4 ou A10 para os candidatos; os valores do Modal acima são extrapolação.
- Tempo de arranque a frio no Modal por tamanho de modelo: não pesquisado.

## 6. Maturidade: última versão, data e estado de manutenção

### Takeaway
O fato mais importante para o canal: **o Chatterbox foi aposentado pela Resemble AI em agosto de 2026** ("retired research and is no longer maintained"). Segue utilizável sob MIT, mas sem correções. Os candidatos com atividade recente em 2026 são Qwen3-TTS (jan/2026), Higgs TTS 3 (jun/2026), VoxCPM2 (abr/2026), OmniVoice (2026), IndexTTS-2.5 (2026, sem pt), Fish S2 Pro (mar/2026) e Drama 3 (out/2026), Pocket TTS (relatórios até out/2026) e Voxtral (mar/2026). Vários dos modelos pedidos estão parados desde o 1º semestre de 2025 (F5-TTS, Spark-TTS, Orpheus, CSM, Llasa), e o código de TTS do VibeVoice foi retirado.

### Cited Findings
- **Chatterbox:** "As of August 2026, Chatterbox is retired research and is no longer maintained"; o código fica público "as an archive under the MIT license, with no support, updates, or paid tier"; "this repository is not a Resemble AI product". O repositório ainda não aparece arquivado (sem faixa do GitHub) e mostra 290 issues e 94 PRs abertos — [README](https://github.com/resemble-ai/chatterbox)
- O post do V3 está datado de 10/06/2026 e tem uma atualização de agosto: a Resemble não vende mais TTS nem clonagem de voz e passou a focar em detecção de deepfake. Os próximos checkpoints prometidos em junho ficaram superados — [post da Resemble](https://www.resemble.ai/resources/chatterbox-multilingual-v3-tts-with-embedded-watermarking-for-25-languages). Um guia japonês confirma (secundária) e aponta outra data de lançamento no card da NVIDIA (26/05/2026) — [issoh.co.jp](https://www.issoh.co.jp/md/tech/7231)
- O V3 manteve a arquitetura do V2 (0,5B, estilo Llama), e o treino multilíngue cresceu de 25,6 mil para 36,7 mil horas — [post da Resemble](https://www.resemble.ai/resources/chatterbox-multilingual-v3-tts-with-embedded-watermarking-for-25-languages)
- **Qwen3-TTS:** única notícia no README em 22/01/2026 (séries 0.6B e 1.7B, tokenizer de 12 Hz); variantes de 25 Hz "not yet released"; pasta de ajuste fino no repositório — [GitHub](https://github.com/QwenLM/Qwen3-TTS)
- **Higgs:** o v3 é independente do repositório antigo; v2 e v2.5 seguem disponíveis — [GitHub](https://github.com/boson-ai/higgs-audio). Data de 04/06/2026 (secundária) — [ComfyUI Wiki](https://comfyui-wiki.com/ja/news/2026-06-04-higgs-tts-3-4b-boson). O ID no HF aparece como `bosonai/higgs-audio-v3-tts-4b` no README e como `bosonai/higgs-tts-3-4b` no card (o primeiro redireciona para o segundo, pelo que observei) — [card](https://huggingface.co/bosonai/higgs-tts-3-4b)
- **VoxCPM2:** lançado em "2026.04", marcado como "Latest"; o 1.5 ficou como "Stable" — [GitHub](https://github.com/OpenBMB/VoxCPM)
- **OmniVoice:** arXiv 2604.00688 e citação de 2026; data de lançamento não informada — [GitHub](https://github.com/k2-fsa/OmniVoice)
- **IndexTTS:** IndexTTS-2.5 em 10/08/2026 (cinco línguas, vLLM, controle de velocidade); IndexTTS-2 em 08/09/2025. O arXiv 2601.03888 sugere janeiro, o que não bate com a data do README — [GitHub](https://github.com/index-tts/index-tts)
- **Fish:** S2 (relatório arXiv 2603.08823, mar/2026) e Drama 3 (arXiv 2610.18010; relatório publicado em 13/10) — [GitHub fish-speech](https://github.com/fishaudio/fish-speech); [card Drama 3](https://huggingface.co/fishaudio/drama-3). O OpenAudio S1-mini nem aparece mais no README — [GitHub fish-speech](https://github.com/fishaudio/fish-speech)
- **VibeVoice:** o código do VibeVoice-TTS foi retirado em 05/09/2025 depois de usos "inconsistent with the stated intent"; o Realtime-0.5B saiu em 03/12/2025; a notícia mais recente é de 03/09/2026 (ASR-Streaming) — [GitHub](https://github.com/microsoft/VibeVoice)
- **Pocket TTS:** relatórios técnicos de jan, set e out/2026 — [GitHub](https://github.com/kyutai-labs/pocket-tts)
- **Voxtral TTS:** artigo arXiv 2603.25551 (26/03); na documentação da Mistral, o nome de API `voxtral-mini-tts-2603` aparece como Deprecated (secundária) — [card](https://huggingface.co/mistralai/Voxtral-4B-TTS-2603); [docs Mistral](https://docs.mistral.ai/models/voxtral-tts-26-03.md)
- **CosyVoice:** o item datado mais recente é Fun-CosyVoice3-0.5B-2512 (dez/2025) — [GitHub](https://github.com/FunAudioLLM/CosyVoice)
- **Step-Audio-EditX:** modelo novo em 29/01/2026 — [GitHub](https://github.com/stepfun-ai/Step-Audio-EditX)
- **Zonos:** versão mais recente mostrada v0.1 ("beta release"), sem data e sem aviso de manutenção — [GitHub](https://github.com/Zyphra/Zonos)
- **Desatualizados (última novidade datada):** F5-TTS v1 em 12/03/2025 — [GitHub](https://github.com/SWivid/F5-TTS); Spark-TTS em 12/03/2025 — [GitHub](https://github.com/SparkAudio/Spark-TTS); Orpheus em maio/2025, com pendências abertas (inclusive "Fix voice cloning Colab notebook implementation") — [GitHub](https://github.com/canopyai/Orpheus-TTS); Sesame CSM-1B em 13/03/2025 — [card](https://huggingface.co/sesame/csm-1b); Llasa com última atualização do card em 10/05/2025 — [card](https://huggingface.co/HKUSTAudio/Llasa-1B); MaskGCT com artigo de 01/09/2024 — [card](https://huggingface.co/amphion/MaskGCT); Dia2 lançado em "11/19", sem ano no README — [GitHub](https://github.com/nari-labs/dia); XTTS-v2 sem data no card — [card](https://huggingface.co/coqui/XTTS-v2); Kokoro 82M v1.0 listado como de jan/2025 no ranking — [Artificial Analysis](https://artificialanalysis.ai/text-to-speech/leaderboard?open_weights=true)
- **Kyutai TTS 1.6B:** card sem data de lançamento; artigo de 10/09/2025 — [card](https://huggingface.co/kyutai/tts-1.6b-en_fr)

### Inferences
- **Quadro de decisão para o canal** (síntese das seções acima; as fontes estão nos itens citados):

| Modelo | pt confirmado | Variante BR | Emoção controlável | Clona a voz do dono | Uso comercial (YouTube) | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Chatterbox ML V3 (atual) | sim | não (genérico) | `exaggeration`/`cfg_weight` | sim | sim (MIT) | aposentado em ago/2026 |
| Chatterbox pacote pt-BR | sim | **sim (oficial)** | idem (não confirmado no pacote) | sim | sim (MIT) | aposentado em ago/2026 |
| Higgs TTS 3 (4–5B) | sim (1ª faixa) | não separa | **tags de 21 emoções + prosódia** | sim | sim, pela Creator Use Grant com crédito obrigatório | ativo (jun/2026) |
| Qwen3-TTS 1.7B | sim (WER/SIM próprios) | não separa | `instruct` só nos modelos sem clonagem | sim (Base) | sim (Apache-2.0; pesos a conferir) | jan/2026 |
| VoxCPM2 | sim | não informado | design por texto + orientação de estilo na clonagem | sim | sim (Apache-2.0, código e pesos) | abr/2026 |
| OmniVoice | sim (16,8 mil h) | não informado | sem emoção (design só zh/en) | sim | código Apache; pesos não encontrados | 2026 |
| Fish Drama 3 | não confirmado | — | tags + linguagem natural | sim | sim abaixo de US$ 500 mil/ano (conflito de etiqueta) | out/2026 |
| Fish S2 Pro | sim (2ª faixa) | não separa | tags livres | sim | **não** (Research License) | mar/2026 |
| Voxtral TTS | sim | não informado | sem controle explícito | não confirmado nos pesos | **não** (CC BY-NC) | mar/2026 |
| XTTS-v2 | sim | não separa | só via referência | sim | **não** (CPML) | sem data |
| F5-TTS-pt-br | sim (comunidade) | sim (rótulo) | só via referência | sim | **não** (CC-BY-NC) | preliminar |
| Kokoro | sim | **sim** | não | **não** | sim (Apache) | jan/2025 |
| Pocket TTS | sim | não informado | não | sim | código MIT; pesos não encontrados | out/2026 |
| IndexTTS2/2.5, Zonos, CosyVoice 3, Step-Audio-EditX, Spark, MaskGCT, Llasa, Kyutai 1.6B, CSM, Dia, Orpheus | **não** listado | — | (vários ricos, sem pt) | — | varia | — |

- **Ordem sugerida de teste** (inferência minha):
  1. Pacote pt-BR do Chatterbox, em troca direta e com custo quase nulo de integração, sabendo que o projeto não recebe mais atualizações.
  2. Higgs TTS 3, pela única combinação de pt de primeira faixa, clonagem e tags de emoção, com uso monetizado permitido mediante crédito.
  3. Qwen3-TTS 1.7B-Base e VoxCPM2 como alternativas Apache.
- Um adapter novo segue o padrão do projeto (porta + `config/providers.toml`). O crédito do Higgs exigiria um campo novo em `credits.txt` ou na descrição, e cada um depende de decisão do dono.
- A aposentadoria do Chatterbox reforça que convém ter uma segunda família de voz final registrada, mesmo que o Chatterbox continue rodando no Modal.

### Gaps
- Data exata do último commit dos repositórios: não visível nas páginas lidas (o GitHub capturado não mostrou datas de commit).
- Data de lançamento exata do Higgs TTS 3 em fonte primária: não encontrada (04/06/2026 vem de fonte secundária).
- Se o repositório do Chatterbox será formalmente arquivado no GitHub: não encontrado.
