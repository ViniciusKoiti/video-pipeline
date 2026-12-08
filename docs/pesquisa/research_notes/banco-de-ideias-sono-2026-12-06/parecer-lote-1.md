<!-- Parecer do agente validador-de-tema (contexto limpo), 2026-12-06, texto integral. A seção "Depois do parecer", no fim, é da sessão principal. -->

# Parecer do lote 1: banco de ideias do @sonocomfonte (S01, S02, S03)

Consulta em 2026-12-06. Todo número de views, mediana e duração vem de `busca.csv` e `mais-vistos.txt` (notas da coleta); são **estimativa** de interesse associado, acumulada por idade do vídeo e não normalizada por ela. Os títulos foram conferidos contra a coluna `titulo` desses arquivos, que é o título do YouTube na coleta. Não refiz o oEmbed. Páginas externas que abri estão com URL e data. Onde só li o resumo da busca, digo.

Ordem: S01, S03, S02.

## Nichos vizinhos propostos

O palpite do banco tem 3 nichos. O dono fecha a lista. Nenhum canal tem dado demográfico coletado, então "público parecido" é **inferência** em todos os casos.

| Nicho | Canal de exemplo (tamanho) | Evidência de público e de formato | Decisão proposta |
|---|---|---|---|
| Divulgação científica de saúde | [Olá, Ciência!](https://www.youtube.com/@olaciencia): mediana 189 mil, 752 vídeos; inscritos não coletados | Fato: top 12 com 8 a 15 min; "o que acontece com quem para de tomar X" e "é tão bom quanto dizem?". No tema, "acordar às 3 da manhã" tem 500 mil (2,6× a mediana, 13:13). A "técnica militar" tem 111 mil (0,6×). Inferência: é o formato mais próximo da nossa diferença (pergunta de saúde respondida por fonte). | **Confirmado** |
| Hábitos, energia e foco | [Bem Facin](https://www.youtube.com/@bemfacin) (15 mil de mediana) e [Tudo Explicadim](https://www.youtube.com/@tudo.explicadim) (15 mil, 42 vídeos) | Fato: o Bem Facin tem 3 de 18 vídeos acima de 400 mil, todos de sono ou energia (4,4 mi, 782 mil, 454 mil). O resto fica entre 7,6 mil e 135 mil. No Tudo Explicadim, "dormir pouco e acordar sem sono" tem 819 mil (54,6×). Inferência: o que o nicho valida é sono dentro de hábitos, não hábitos em geral. O tema de sono puxa mais que a média do canal. | **Confirmado**, com essa ressalva |
| Saúde explicada por médico para a câmera | [Cardio DF](https://www.youtube.com/@CardioDF) (6,34 mi de inscritos, mediana 983 mil); [Dr. Hélio](https://www.youtube.com/@drheliobrasileiro) (281 mil); [Dr. Hiroki](https://www.youtube.com/@HirokiShinkai) | Fato: valida listas e "o que fazer" de 10 a 20 min. Fato: 6 dos 12 vídeos mais vistos do Hiroki são para idosos ou maiores de 60. O Cardio DF trata de infarto, câncer de intestino e "após os 50". Inferência: o público desses canais é mais velho que o nosso (18 a 30). | **Confirmado só como forma**, não como público. Aqui a autoridade vem do rosto. A nossa vem da fonte na tela. |
| Saúde mental e psicologia aplicada ao sono (**nicho novo**) | [Ana Beatriz (Podpeople)](https://www.youtube.com/@podpeopleanabeatriz), tamanho não coletado; [Saúde da Mente](https://www.youtube.com/@saudedamente1548), tamanho não coletado | Fato: "Por que você acorda às 3h da manhã? Pode ser sinal de depressão?" tem 83 mil, 10:26, há 1 mês. "Como voltar a dormir rapidamente quando acordar à noite" tem 1,36 mi, 14:44, há 5 anos. Inferência: junta sono com ansiedade e humor, que tem mais a ver com o público de celular até tarde. Evidência fraca: faltam tamanho e mediana dos dois canais. | **Proposto**; precisa de coleta de canal antes de entrar |

Fora da lista, como pista de forma e não como nicho:
- [Peter Liu](https://www.youtube.com/@drpeterliu) (3,84 mi de inscritos, mediana 21 mil). Só o vídeo de "técnicas de mais de 6 mil anos" estourou (4,7 mi, 224×). É medicina tradicional e remédio caseiro, o que conflita com a regra de fontes de instituições e estudos reais (CLAUDE.md §2.2).
- [Bem fácil, na real](https://www.youtube.com/@bemfacilnareal) (mediana 137 mil). Nenhum dos 12 mais vistos é de sono.

---

### S01: O que fazer quando você acorda de madrugada e não consegue voltar a dormir?

Veredito: **segue com ressalvas**

| Critério | Leitura | Evidência (URL, data) | Tipo |
|---|---|---|---|
| Público | Serve bem: "cena das 3h no celular" é o público do canal. O Bem Facin abre assim, com o espectador olhando o celular e a ansiedade crescendo (`aberturas.txt`). Mas a única fonte sobre tela e idade do público é Chang 2015: iPad, 4 h antes de deitar, 12 adultos de 24,9 anos, em laboratório (F13). Nenhuma fonte mede celular depois de acordar de madrugada. O vídeo pode mostrar a cena, mas não afirmar que o celular piora a madrugada. O tom precisa ficar longe do "faça isso AGORA" do Bem Facin. | `data/episodes/sono-3h-pt/facts.json` (F13, F14, `open_questions`); `aberturas.txt` | inferência (sobre fatos) |
| Demanda | A pergunta tem a demanda mais consistente do lote, vinda de canais pequenos e médios. Bem Facin: 454 mil, 30,3×, 8:26, há 10 meses. Dr. Hiroki: 603 mil, 167,5×, 20:04, há 1 ano. Dr. Hélio: 1,76 mi, ~425×, 10:23, há 2 anos. Saúde da Mente: 1,36 mi, 14:44, há 5 anos (canal sem mediana). Os títulos prometem o mesmo: voltar a dormir, ou as causas e o que fazer. A duração do formato de 8:26 a 10:23 cabe na nossa de 8 a 9 min. Ressalva: o Bem Facin tem sono entre os poucos vídeos que passaram de 400 mil, mas "Dormiu mal? O que fazer…" tem só 7,6 mil (0,5×). Sono não garante views. O Dr. Hiroki e o Dr. Hélio falam para idosos, então parte dessas views pode ser de outro público. | `busca.csv` (linhas de `vyIo-eCKNUw`, `rWtqvH80wD4`, `fMLvHpAGb7c`, `TbelRv8XRb4`), `mais-vistos.txt`, lidos em 2026-12-06 | estimativa |
| Saturação | Fora da lista a evitar do CLAUDE.md §1. O nicho direto já cobriu: o Bem Facin (10 meses), o Hiroki, o Hélio e outros 6 ou mais vídeos na busca "como voltar a dormir de madrugada". Há também um vídeo de "Por que você acorda às 3h (e como voltar a dormir)" de 1 dia, com 13 views. O que o canal acrescenta: fonte na tela, e os limites ditos em voz alta (as diretrizes testaram insônia crônica, não despertar ocasional). Nenhum concorrente da coleta faz isso. | `busca.csv`; Banco (seção "O canal", diferença) | fato (cobertura); inferência (acréscimo) |
| Evidência | **Cobre bem um bloco de "o que fazer"; não cobre um longo inteiro.** Ver "Cobertura do que já existe" abaixo. Fontes reais e independentes para a promessa central: AASM 2021, JAMA/Buysse 2013, diretriz europeia 2023, Bootzin e Perlis 2011. O dono já aceitou a AASM e Buysse como independentes no gate 1 (05/12). O Folheto do Center for Deployment Psychology descende dos mesmos protocolos de controle de estímulos, então pesa menos como terceira voz. | `data/episodes/sono-3h-pt/sources.json`, `facts.json`, `pauta.md` (Gate 1); recuperados em 2026-12-05 | fato |
| Promessa | Dá para responder às 4 perguntas. Resultado: saber o que fazer ao acordar, segundo quem trata insônia (F05 a F08, F16 a F19). Confiança: fonte no rodapé, sem credencial de saúde no canal. Tempo: "10 a 20 min" é de uma fonte só (F06), e as fontes divergem (10 a 15, 10, quarto de hora), então não vira prazo no título. Esforço: tirar o relógio da vista e sair da cama (F12, F18). Título de prova abaixo. | `facts.json` (F05, F06, F12, F16 a F19; `open_questions`) | inferência |
| Imagem e direitos | O visual do longo não está decidido, e há três pontos concretos. **(1)** Os 5 clipes do Short são 720x1280, 10 s, 9:16; não servem num 16:9, então o longo exige gerar tudo de novo. **(2)** Um longo de 8 a 9 min são ~50 clipes de 10 s se for só Muse, com o problema que o Short já teve (o clipe 2 foi refeito porque o rosto e o cabelo mudaram). **(3)** O CLAUDE.md §6 põe teto editorial de 12 imagens geradas por episódio; o teto é escrito para imagem e não diz se vale para clipe, então é decisão do dono. Termos do Muse (leitura de 2026-12-05): nada liberado nem proibido para uso comercial; o C2PA se perde na recodificação; a Meta pode remover o conteúdo ou passar a cobrar. O risco é do dono (já avisado em 05/12). Caminho possível dentro da ADR 007: mistura de Muse para as cenas-chave, stock (Pexels, Pixabay, Unsplash: quarto, relógio, mão com celular, sem marca, texto ou rosto doente) e gráficos originais do kit (relógio, quadro de fonte). Todo ativo precisa de licença registrada. | `data/benchmarks/termos-muse.md`; `data/episodes/sono-3h-pt/assets/muse-clipe-1.json`; `pedidos-muse.md`; CLAUDE.md §2.3, §2.4, §6 | fato (termos, formato); inferência (caminho) |
| Originalidade | Há ângulo próprio: "segundo quem trata insônia", fonte na tela, e a ressalva que o Bem Facin não faz (os números dele aparecem "sem fonte na tela"). Estrutura do canal e pesquisa própria cumprem o CLAUDE.md §5. Risco de saúde (YMYL): o vídeo orienta conduta; precisa do aviso e dos sinais de procurar ajuda (F15). | `aberturas.txt`; `facts.json` (F15) | inferência |

**Cobertura do que já existe (`sono-3h-pt`).**
- **Cobre:** o que é comum e o que é transtorno (F01 a F03). Sair da cama e voltar quando o sono vier (F05 a F07). Repetir durante a noite (F17). Virar o relógio de costas e olhar o relógio como piora (F10 a F12, F16, F18, F19). Terapia como primeira linha (F08, F09). Telas antes de deitar (F13, F14). Quando procurar ajuda (F15). Para um bloco de "o que fazer" de 3 a 5 min, é material suficiente.
- **Faltaria para 8 a 9 min:**
  - O "por que acordo", que o gate 1 do Short cortou porque só tinha a lista genérica do NHS (F04).
  - Alternativas ao "sair da cama": relaxamento (AASM recomenda, condicional), respiração, o que fazer fora da cama.
  - Prova de que as condutas valem para o despertar de madrugada e não só para a hora de deitar. As fichas dizem que isso é lacuna.
  - Qualquer coisa sobre celular depois de acordar.
  - Qualquer base para "3h".
- **Existe nas fontes, ainda sem ficha:** hiperalerta (source-07#E40 e #E45; source-04#E48), horas de sono (source-02#E15 a #E17; source-07#E39), higiene do sono (source-03#E143; source-04#E396), relaxamento (source-03#E138 e #E139, conditional "low quality evidence from 5 studies"; source-06#E572). Isso reduz o trabalho do `pesquisador`.
- **Processo:** é episódio novo, então precisa de novo gate 1; os arquivos aprovados do `sono-3h-pt` não se alteram (ADR 039, CLAUDE.md §2.6).

Ressalvas: (a) as diretrizes avaliaram insônia crônica; o vídeo diz isso ao espectador. (b) Não afirmar efeito do celular na madrugada nem dado para jovens. (c) Resolver o visual do longo (formato, teto, custo de continuidade) antes da pauta. (d) Não usar "10 a 20 min" como regra única.
Título de prova: "Acordar de madrugada: o que fazer, segundo as diretrizes de sono" (puxa Resultado e Confiança). O pedido do dono já usa a palavra-chave; o título provisório do Short ("ACORDOU ÀS 3H E NÃO VOLTA A DORMIR?") está perto do título do Bem Facin ("Acordou de madrugada?…"), então vale não repetir no longo.
Só o dono decide: o visual do longo; se o teto de 12 imagens geradas vale para clipes; se o longo inclui o bloco "por que acordo" (ver S02); qual título.

---

### S03: O truque militar para dormir em 2 minutos funciona?

Veredito: **segue com ressalvas**

| Critério | Leitura | Evidência (URL, data) | Tipo |
|---|---|---|---|
| Público | Serve: mente acelerada na cama, celular e relógio, a abertura do Bem Facin. "Funciona?" como pergunta honesta combina com o tom acolhedor. O risco é o tom de "truque" e "120 segundos", que o Bem Facin usa e que vira promessa de coach. | `aberturas.txt` (`P8ZUKvM0tgg`) | inferência |
| Demanda | **A demanda é pela promessa, não pela verificação.** Bem Facin: 4,49 mi (4,4 mi na listagem, 293×; com 4,49 mi dá ~299×), 8:44, há 10 meses. Você Sabia?: 2,25 mi, 10:10, há 5 anos (o título promete "técnica para dormir em 2 minutos", não cita militar; conta como mesma promessa de tempo, não de método). Mas os vídeos que perguntam se funciona ou checam a técnica pegam bem menos: BBC News Brasil "Método para dormir dos militares pode ajudar…?" 29 mil; BBC "método de sono militar…" 27 mil; Tudo Explicadim 32 mil (a mediana dele é 15 mil, ~2×); Olá, Ciência! "Técnica militar para dormir rápido" 111 mil (0,6× a mediana). O Bem Facin é o outlier de um canal pequeno, 293× a mediana. | `busca.csv` (consulta "truque militar para dormir"); `mais-vistos.txt`, 2026-12-06 | estimativa (números); inferência (leitura "verificar puxa menos") |
| Saturação | Fora da lista a evitar. O nicho direto já fez o tema com o recorde do canal, e a verificação por BBC e Olá, Ciência! já existe, com views modestas. O que o canal acrescentaria é a fonte. Não há como saber se isso muda o clique. | `busca.csv` | fato (cobertura); inferência (acréscimo) |
| Evidência | **A promessa central ("funciona?") ainda não tem 2 fontes reais.** O que achei: Cleveland Clinic diz que não há estudo do método em si e que as partes (relaxamento, respiração, visualização) têm base (resumo da busca em 2026-12-06; não abri a página `health.clevelandclinic.org/military-sleep-method`). Big Think retornou 403 e li só o resumo da busca. A origem (livro "Relax and Win", Lloyd Bud Winter, 1981; os 96% de sucesso em 6 semanas) é só relato; as fontes divergem entre Exército e Marinha. Já em casa: AASM 2021 recomenda terapia de relaxamento com recomendação condicional, evidência de baixa qualidade, 5 estudos (source-03#E138, #E139), e a diretriz europeia fala em relaxamento muscular abreviado (source-06#E572). Harvey e Payne 2002 (imagery distraction) existe, mas só li o resumo; os resultados não confirmei. Ou seja, "funciona?" tem resposta honesta ("ninguém testou o método inteiro; as partes têm apoio modesto"), mas a pesquisa precisa achar fonte primária para o livro e uma segunda independente para a falta de estudo. | https://health.clevelandclinic.org/military-sleep-method (2026-12-06, só resumo da busca); `data/episodes/sono-3h-pt/excerpts/source-03.md` (E138, E139); `source-06.md` (E572) | fato (AASM, ESRS); estimativa (imprensa e Cleveland, não confirmei); inferência (resposta) |
| Promessa | Dá, mas só como "o que se sabe", nunca "durma em 2 minutos". Resultado: saber se o método tem base e o que fazer com isso. Confiança: a fonte e o "não há estudo do método". Tempo e esforço: o "2 minutos" é parte do que se testa, não promessa. | `promessa-e-titulo.md` | inferência |
| Imagem e direitos | Mesmos três pontos do S01 (clipes 9:16 não servem; teto de 12; termos do Muse). Vantagem: o passo a passo (rosto, ombros, respiração, pensamento) ilustra bem em animação ou massinha. "Militar" pede cuidado: nada de farda, brasão, logo ou imagem de arquivo sem licença. Não há obra citada. | `termos-muse.md`; CLAUDE.md §2.3, §6 | inferência |
| Originalidade | Ângulo próprio é o "o que a ciência diz do método que todo mundo copiou", com a distinção entre método e componentes. Não há perda de originalidade, mas o canal precisa de pesquisa real, não só o que a imprensa repete. | `aberturas.txt` | inferência |

**Atenção a um engano possível:** o folheto do Center for Deployment Psychology (source-09) é das Forças Armadas dos EUA, mas é de controle de estímulos, não do "método militar". Não pode entrar como fonte do truque.

Ressalvas: (a) achar fonte primária ou institucional para a origem e a falta de estudo antes da pauta. (b) O título não pode prometer sono em 2 minutos. (c) Os números do Bem Facin (tempo e porcentagem) são ditos sem fonte, não entram. (d) A demanda alta é do formato "promessa", e o canal vai fazer o "teste de verdade".
Título de prova: "O truque militar para dormir em 2 minutos funciona? O que existe de estudo" (puxa Confiança).
Só o dono decide: se o canal assume o "verificar" mesmo com views menores nos concorrentes; o visual; o teto de imagens.

---

### S02: Por que a gente acorda às 3 da manhã?

Veredito: **não segue** como pergunta isolada. Vira "segue com ressalvas" se for o bloco do "por que" do S01 ou se a pergunta for reformulada para o que as fontes sustentam.

| Critério | Leitura | Evidência (URL, data) | Tipo |
|---|---|---|---|
| Público | Fala com o público (3h, celular), mas a abertura típica é de susto ("7 avisos do seu corpo que não deve ignorar", Cardio DF), o oposto do tom acolhedor. Precisaria de abertura própria, sem alarme. | `busca.csv` (`-_7WdDgj0GI`) | inferência |
| Demanda | Os números são altos, mas o efeito vem do tamanho do canal. Cardio DF: 2,26 mi, **2,3×** a mediana, 16:35. Olá, Ciência!: 500 mil, 2,6×, 13:13. BBC News Brasil: 692 mil, 6:42 (sem mediana). O único acima de 100× é o Dr. Hiroki "Você está acordando de madrugada por isso" (381 mil, 105,8×, 18:26), que não fala de 3h e fica como "perto". A busca "acordar às 3 da manhã" está dominada pela leitura espiritual (Márcia Fernandes 2,2 mi; Despertar da Alma 566 mil; TUBACAST 533 mil; Fatos Desconhecidos 380 mil; Irmãos Dias 340 mil), então parte da busca tem outra intenção. Os vídeos têm 7 a 18 min, acima do nosso formato em dois casos. | `busca.csv` (consulta "acordar às 3 da manhã"); `mais-vistos.txt`, 2026-12-06 | estimativa (números); inferência (leitura) |
| Saturação | Fora da lista a evitar. Muito coberto (BBC, Cardio DF, Olá, Hiroki, Ana Beatriz, Dra. Anna Luyza 123 mil, medicina chinesa), e o Bem Facin ainda não fez. O que o canal acrescentaria seria a fonte e a resposta honesta ("a hora não é especial"), se as fontes sustentarem. | `busca.csv` | fato (cobertura); inferência (acréscimo) |
| Evidência | **Fraca.** O gate 1 do Short cortou o "por que acordo" por falta de fonte (só a lista do NHS, F04); nenhuma ficha sustenta "3h" ou horário típico. Achei duas páginas institucionais que se contradizem em parte e não citam estudo nenhum. Cleveland Clinic (22/05/2025, só a Dra. Nancy Foldvary-Schaefer; sem autor nem revisor): para quem dorme ~22h, 3h costuma cair no REM, e há ansiedade, cochilo, álcool, apneia, perna inquieta e horário aprendido. Baptist Health (06/11/2026, Dra. Harneet Walia): "There is nothing medically unique about 3 a.m. itself", com transição de ciclos, cortisol subindo e apneia. As duas são opinião de especialista em página para o público, não estudos. A tabela de cortisol e glicose de outros sites (Texas Health, Oura, Tom's Guide) são blogs de consumo; não usar. O pesquisador teria de começar do zero em fonte primária (ciclos do sono, despertares espontâneos), com ressalva. | https://health.clevelandclinic.org/why-do-you-always-wake-up-at-3-a-m (2026-12-06); https://baptisthealth.net/baptist-health-news/waking-up-at-3-am-a-sleep-expert-explains-why-it-happens-and-when-to-be-concerned (2026-12-06); `facts.json` (F04, `open_questions`); `pauta.md` (Gate 1) | fato (o que as páginas dizem); inferência (peso) |
| Promessa | Como está, a promessa ("por que 3h") não tem resposta que o vídeo entregue: as fontes dizem que a hora não importa. Reformulada ("Acordar às 3 da manhã tem algo de especial?"), a resposta ("a hora é a de transição de sono; muda com a hora em que você dormiu") dependeria de 2 fontes independentes, e hoje são duas opiniões. | acima | inferência |
| Imagem e direitos | Mesmos pontos do S01. Vantagem: ciclo do sono e relógio são fáceis de ilustrar com gráfico original. | `termos-muse.md` | inferência |
| Originalidade | Possível: "a hora que você dormiu muda a hora que você acorda" e a lista sem susto. Só vale com fonte primária. | acima | inferência |

Ressalvas: (a) sem fonte primária, o tema fica em "não segue". (b) O mesmo conteúdo do "por que" é o buraco do S01. (c) A concorrência espiritual pode atrapalhar o clique da busca.
Título de prova (só se reformulado): "Acordar às 3 da manhã tem algo de especial? O que dizem os médicos do sono".
Só o dono decide: fundir o "por que" no S01 (recomendo; hoje o S01 sozinho cobre só "o que fazer"), ou segurar o S02 até haver fonte primária.

---

## Correções para o banco (passo 4 da skill)

- S03: a linha traz "4,49 mi, 293×". A mediana de 15 mil dá ~299× com 4,49 mi (293× vem da listagem em 4,4 mi). Padronizar um dos dois.
- S01, Dr. Hélio: "1,7 mi, 425×" vem da listagem; a busca dá 1,764 mi (~441×).
- S02, Dr. Hiroki (`D5BGDJYtHQ0`): título "Você está acordando de madrugada por isso", sem "3h"; a linha já o conta como origem. Pelo critério "origem que promete outra coisa sai da conta", mover para "perto". O mesmo vale para o Você Sabia? no S03 (título sem "militar"), que serve só para a promessa de tempo.
- S03: acrescentar como "perto" os vídeos de verificação (BBC 29 mil e 27 mil; Tudo Explicadim 32 mil; Olá, Ciência! 111 mil), porque mostram a demanda por "funciona?".
- Nichos: a lista fica "a confirmar" até o dono decidir; a aba "Em alta" não foi lida e o `LEIA.md` já registra isso.

Arquivos lidos: `/home/viniciusk/projetos/auto-play/docs/pesquisa/banco-de-ideias-sono.md`; notas em `/home/viniciusk/projetos/auto-play/docs/pesquisa/research_notes/banco-de-ideias-sono-2026-12-06/` (`LEIA.md`, `busca.csv`, `mais-vistos.txt`, `aberturas.txt`); `/home/viniciusk/projetos/auto-play/data/episodes/sono-3h-pt/` (`sources.json`, `facts.json`, `pauta.md`, `assets/muse-clipe-1.json`, `pedidos-muse.md`, `review.json`, `excerpts/`); `/home/viniciusk/projetos/auto-play/data/benchmarks/termos-muse.md`; `/home/viniciusk/projetos/auto-play/.claude/skills/pauta/promessa-e-titulo.md`. Não escrevi nenhum arquivo.
---

## Depois do parecer (sessão principal, 2026-12-06)

Conferido na `busca.csv`:

- **Duas verificações do método militar são Shorts:** Olá, Ciência! `bUGnFp5avnE` tem 1:03 e BBC `E44eHQUQGZU`
  tem 1:27. A comparação do Olá com a mediana dos longos (0,6×) não vale. Entre os longos de verificação, só o da
  BBC `PAGOy6lrDOo` (29 mil, 10:03, há 7 meses).
- **Tudo Explicadim `eia1OpOa_ts` (32 mil, 5:53, há 9 meses) não é verificação:** o título promete o mesmo que o
  Bem Facin (dormir em 2 minutos com o truque militar). Conta como origem do S03 com a mesma promessa, e rendeu
  cerca de 2× a mediana do canal, não 293×. A leitura "a demanda é pela promessa" fica mais fraca: a mesma promessa,
  em outro canal pequeno, não estourou.
- As correções de número e de "perto" que o parecer pediu entraram no banco.
