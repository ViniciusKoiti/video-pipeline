# Prompt: tons da voz clonada (uma gravação de referência por marca de emoção)

Prompt para abrir a frente de entonação da voz clonada do dono. Escrito em 2026-11-20 a pedido do dono, depois da conferência no
código (`app/providers/tts/`, `app/media/`, `app/pipeline/voice/`, `deploy/`). Não é decisão: cada fase termina numa parada para o
dono ouvir e decidir. A fase 0 é só escuta e vem antes de qualquer código no pipeline.

## Pedido

"Um mecanismo para dar melhor entonação para minha voz, algo como um treinamento para termos diferentes vozes de referência para
cada tom, para podermos falar sussurro e coisas do tipo." É a emenda que a ADR 063 deixou pendente ("a biblioteca de referências
por emoção, uma gravação do dono por marca"). O que existe hoje e o que falta foi conferido no código:

| Item | Hoje | Complexidade |
|---|---|---|
| Marcas no roteiro | Dez marcas (`<sussurro>`, `<raiva>`, `<acolhedor>`…) em `NarrationConstants.EMOTION_TAGS`, validadas pelo `vp check` (ADR 063). Só o Azure as traduz; a voz clonada apaga a marca e fala no tom da cena | Nada a fazer |
| Partir a fala nas marcas | Já existe: `emotion_segments` em `app/media/narration.py`, usada pelo Azure | Nada a fazer |
| Função remota no Modal | Aceita qualquer arquivo do volume e confere o hash a cada pedido (`deploy/modal_chatterbox.py`) | Nada a fazer; sem novo deploy |
| Referência por marca na configuração | `[chatterbox.references.<idioma>]` só conhece as cinco entregas; `ChatterboxSettings.validate_references` recusa o resto | **Pequena** |
| Gerar cada trecho com a referência dele e juntar | O adaptador já gera em pedaços e junta (`split_pauses`, `join_wavs` em `chatterbox.py`), mas com uma referência só por fala | **Média** |
| Cache e registros | `fingerprint`, a porta `ReferencedTTS.reference_for`, o `manifest.json` e o registro do Short assumem uma referência por fala (ADR 053) | **Delicada** |
| Aviso para marca sem gravação | `app/pipeline/script/checks/emotion_marks.py` só confere a forma das marcas | **Pequena** |
| Sessão de gravação guiada (o "treinamento") | Cinco gravações de 14 a 22 s, uma por entrega, com inventário em `data/voice-references/inventario.json`; não há roteiro por tom | **Pequena** |

**Não entra neste pedido:** treinar o modelo com a voz do dono, trocar de motor (Higgs, ElevenLabs e os outros de
`docs/pesquisa/reports/Mercado de vozes para narração.md`) e mexer no caminho do Azure. São o plano B se a fase 0 não passar.

## Fase 0: piloto de escuta (sem código no pipeline)

A pergunta que decide a frente: **a voz clonada pega o tom da gravação de referência?** Não há prova. O teste cego de 2026-11-18
com as cinco entregas (`data/benchmarks/voz-sentimento-light-2026-11-18/`) não convenceu o dono, e o Chatterbox foi aposentado pelo
fabricante em agosto de 2026.

1. O dono grava quatro arquivos pela folha `data/voice-references/piloto-tons-2026-11-20.md` (fora do Git): sussurro de verdade,
   sussurro em voz baixa, raiva e acolhedor. Os originais ficam em `~/projetos/lab-voz/voice-references/pt-BR/`.
2. Converter cada `.m4a` para WAV mono de 48 kHz em `data/voice-references/pt-BR/<tom>-01.wav`, como as cinco atuais, e registrar
   no `inventario.json`. O original não é alterado.
3. O dono sobe os WAVs ao volume privado `voz-dono-referencia`, com o nome `references/pt-BR/<tom>.wav`. Pela ADR 024, só ele
   envia gravações; o agente passa os comandos prontos.
4. Um script em `scripts/provisorio/` (precedente: `teste_chatterbox_ptbr_modal.py`) gera as mesmas duas frases com cada referência
   nova e com a `neutral`, nivela a −16 LUFS e grava em `data/benchmarks/voz-tons-<data>/`, com letras sorteadas e `gabarito.json`.
5. Medir junto, porque decide a fase 1: o volume de cada arquivo antes de nivelar (o sussurro tende a sair mais baixo) e o que o
   Whisper da conferência entende de cada um (ADR 062).

**Parada:** o dono ouve. Passa se, sem o gabarito, ele reconhece o sussurro e a raiva e acha os tons utilizáveis num vídeo. Se não
passar, a frente para aqui e o resultado fica registrado.

## Fase 1: uma referência por marca, no vídeo longo (`vp voice`)

Contexto a ler antes: `app/providers/tts/chatterbox.py` (191 linhas, perto do limite de 200 de código), `chatterbox_text.py`,
`chatterbox_modal_client.py`, `base.py` (porta `ReferencedTTS`), `app/media/narration.py` (`emotion_segments`, `split_pauses`),
`app/settings/models/chatterbox_settings.py`, `app/pipeline/voice/narrator.py`, `app/pipeline/production/voice.py`,
`tests/test_voice_references.py`, `tests/test_chatterbox_modal.py`, `tests/test_narration_emotions.py` e as ADRs 022, 024, 049, 053,
054 e 063.

O que fazer:
1. **Configuração.** O banco de referências aceita o nome de cada marca além das entregas, com a mesma validação de idioma, arquivo
   e extensão. Marca sem linha continua valendo: o trecho fala na entrega da cena, como hoje.
2. **Síntese por trecho.** Para cada trecho de `emotion_segments`, a referência é a da marca, quando gravada, ou a da entrega da
   cena. Cada trecho segue passando pelo corte de pausas e de fala longa. A lógica nova vai para módulo novo: o `chatterbox.py`
   não comporta.
3. **Cache.** A identidade da fala passa a incluir a referência e os parâmetros de cada trecho. Fala sem marca mantém a identidade
   e o nome de arquivo de hoje, para nenhuma voz já gerada ser refeita (ADR 049).
4. **Registros.** A porta ganha a consulta de todas as referências de um pedido, e o `manifest.json` grava cada uma. Quem só
   pergunta se existe banco de referências (`narrator.py`, `production/voice.py`) continua funcionando.
5. **Queda para a entrega da cena nunca é silenciosa:** fica no registro da fala e vira aviso no `vp check` antes da voz.
6. **Testes sem rede:**
   - regressão: fala sem marca gera a mesma identidade de antes;
   - marca com gravação usa a gravação dela; marca sem gravação usa a da cena e avisa;
   - trocar a gravação de uma marca invalida só as cenas que usam aquela marca;
   - o cliente do Modal manda nome e hash de cada trecho, nunca os bytes da gravação.
7. **Documentos no mesmo commit:** emenda da ADR 063 (o Chatterbox passa a traduzir a marca) e da ADR 053 (de uma referência por
   pedido para uma por trecho), e a linha de "Marcas de emoção" do CLAUDE.md §6.

Decisões de desenho que a escuta resolve, não o código:
- **A emenda entre trechos.** Cada trecho é gerado separado, e a entonação pode recomeçar no meio da frase. O intervalo entre
  trechos (nenhum dentro da frase, o de fim de frase entre frases) se calibra de ouvido.
- **O volume do trecho marcado.** O nivelamento é por cena (ADR 054). Decidir se o trecho sussurrado é nivelado antes de juntar.
- **Parâmetros por marca.** `exaggeration` e `cfg_weight` hoje são por entrega. Decidir se a marca herda os da cena ou ganha os dela.

**Parada:** uma cena real com duas marcas, gerada pela voz clonada, para o dono ouvir a emenda antes de qualquer episódio.

## Fase 2: Shorts, as outras marcas e a sessão de gravação

1. O mesmo no `vp short voz`: `app/pipeline/short/voice.py` grava a referência de cada fala no registro do Short.
2. Gravar as sete marcas restantes (suspense, surpresa, tristeza, esperança, firme, arrependimento, empolgação), na ordem em que os
   roteiros as usarem.
3. A folha do piloto vira o roteiro de gravação por tom: um texto por marca, como gravar, como conferir e como registrar no
   inventário. A rotina diária continua sem cadastrar nem enviar gravação (ADR 053).

**Parada:** um Short e um longo com marcas, na escuta do dono, antes de a voz clonada voltar a ser a escolha dos ensaios (hoje é
o Caio, do Azure, por decisão de 2026-11-18).

## O que analisar antes de começar

1. A fase 0 basta como prova, ou vale testar no mesmo piloto o pacote pt-BR do Chatterbox, que o projeto não usa?
2. Se o sussurro de verdade falhar e o de voz baixa passar, a marca `<sussurro>` vira "voz baixa" na voz clonada?
3. O ganho compensa manter um motor aposentado, ou a mesma energia rende mais num motor com marcas de emoção próprias?
4. A mudança do contrato "uma referência por fala" é aceitável nos três fluxos, ou a fase 1 deve aceitar só marca que cobre a fala
   inteira, deixando o trecho no meio da frase para depois?
