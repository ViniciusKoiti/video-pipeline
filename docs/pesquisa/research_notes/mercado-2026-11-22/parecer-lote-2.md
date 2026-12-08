# Parecer do lote 2 (I25, I26, I28)

Agente `validador-de-tema`, sem a conversa, em 2026-11-22. Recebeu só as 3 linhas do banco, o caminho do banco e os
das duas coletas (20/11 e 22/11), com duas notas de procedimento: não refazer a lista de nichos vizinhos (só dizer se
os achados de 22/11 mudam algo nela) e consultar a ADR 055 para o "como era". O texto do agente está inteiro a partir
de "Texto do agente". Mudou só a forma: os títulos desceram um nível e os caminhos absolutos viraram relativos à raiz
do repositório. Nada aqui aprova tema: quem decide é o dono.

## Conferência da sessão principal (2026-11-22, depois do parecer)

- **Conferido nas notas:**
  - os títulos das origens (`mais-vistos.txt`, `busca-recente.txt`, `achados.txt`, `rss-datas.txt`);
  - as medianas (A Psique 16 mil madura e 43 mil do canal inteiro; A Odisseia Interior 23 mil; Mistérios Medievais
    2,65 mil; Reconstrução Histórica 8,1 mil; Artétipos 365 mil; Espelho da Mente 30,5 mil);
  - os quatro longos do Durma no Passado e os dois Dostoiévski recentes do A Psique (10,4 mil e 16,3 mil no feed);
  - o Tinocando com 982 mil e o Espelho da Mente com 615 mil.

  Tudo bate.
- **Uma leitura mistura dois períodos (I28, demanda):** "CTR 4,17% sobre 1.079 impressões" vem do export do Studio
  de 14/11 (seis dias). A leitura D7 do `idade-media-ser-rico/metrics.json` é de 4,2% sobre 1.098 impressões, com
  163 views. O veredito não muda.
- **Artétipos não é narração sem rosto** (correção de 2026-11-22, depois do parecer): as folhas de quadros do
  vídeo `aTKX0sy_3FE` mostram uma apresentadora falando para a câmera
  ([visual-origens.txt](visual-origens.txt)). O grupo "narração sem rosto" proposto pelo agente, na seção de nichos
  vizinhos, fica sem ele. O visual de Espelho da Mente, Mente Abissal e Estoicismo não foi conferido.
- **Fontes acadêmicas e de imprensa** (Judge et al. 2012, Grant, Zajonc, Schurger, Schofield) foram lidas pelo
  agente em resumos. Não foram conferidas aqui. A citação literal é do `pesquisador`, se o tema virar pauta.

## Texto do agente

Parecer do lote 2 (I25, I26, I28), consulta em 2026-11-22. Nenhum arquivo foi escrito. Nenhum vídeo foi assistido; os títulos vêm das notas da coleta.

Convenções. Tipo: fato = fonte com URL lida em 2026-11-22; estimativa = número de terceiros; inferência = raciocínio meu. "Vezes a mediana" = views ÷ mediana do canal em `docs/pesquisa/research_notes/mercado-2026-11-22/achados.txt` e `canais-referencia.txt` (mediana madura, longos com 14 dias ou mais) ou, quando indicado, a do canal inteiro em `banco-de-ideias-2026-11-20/mais-vistos.txt`. A conta é minha e é estimativa de interesse associado, não previsão para o canal. Em fontes acadêmicas li só resumos e páginas secundárias; a citação literal é do `pesquisador`.

### Achados que afetam o lote (erros e lacunas no banco)

1. **I25: nenhuma das duas origens promete o mesmo que a pergunta (fato).** Pela regra da skill, as duas deveriam ser "perto". A pergunta é "o que reage antes de a gente escolher?". Os títulos são:
   - A Psique `6jkfz6kH7Gw`: "Os 12 ARQUÉTIPOS de Jung que CONTROLAM a Sua Vida" (`mais-vistos.txt`).
   - A Odisseia Interior `LYlBfctqWD4`: "As Forças Ocultas Que Controlam Sua Vida | Os Arquétipos De Carl Jung" (`achados.txt`).

   O que promete o mesmo que a pergunta é um vídeo que a coleta não pôs no banco. É o A Psique de 18/11, `HPWI9TMVwIk`, "COMPLEXOS: As Forças Invisíveis Que Controlam Suas Reações", com 10,9 mil views em 4 dias (`rss-datas.txt`). Título lido do feed, sem oEmbed. Isso é sinal de saturação, não de demanda.
2. **I25: a segunda origem está abaixo da mediana do próprio canal (fato e conta).** A Odisseia Interior tem 13 mil views contra 23 mil de mediana, ou seja, 0,57 vez. Não prova demanda.
3. **I26: a origem de A Psique promete outra coisa (fato).** `7dcqp1zuZd4` é "O Paradoxo de Ser uma Boa Pessoa | O Alerta de Dostoiévski para a Sociedade" (`mais-vistos.txt`, `busca-recente.txt`). Promete um paradoxo, não "sair perdendo". Fica como "perto". Tem 8 meses de idade, por isso as 23,3 vezes (1,0 mi ÷ 43 mil, mediana do canal inteiro) não medem o que o A Psique faz hoje. A origem que casa é a da Odisseia Interior (`di4XUBcr954`, "Por Que Pessoas Boas São Humilhadas?"). Casa por aproximação: "humilhadas" não é "perdendo".
4. **I28: a mediana de 328 mil do Durma no Passado é um vídeo só (fato).** O canal tem 20,4 mil inscritos e 4 longos lidos (`achados.txt`). Os outros três, com 1 a 9 dias de idade, têm 1,3 mil, 2,3 mil e 4,3 mil views. Um deles, "COMO ERA SER RICO na IDADE MÉDIA", é o mesmo formato do melhor vídeo do nosso canal.
5. **I28: título em duas línguas (fato).** O `busca.txt` de 20/11 mostra o título em inglês ("HOW WAS IT TO SURVIVE WINTER…") e o oEmbed de 22/11 mostra o original em português. A promessa é a mesma, então a conta de demanda não muda.
6. **Dono precisa saber (fato).** O canal não tem leitura própria para nenhum dos três temas. A única leitura de `metrics.json` em longo é a do `idade-media-ser-rico` (D7, 163 views, CTR 4,2%, 58% aos 30 s). O `idade-media-ter-20-anos` está privado desde 16/11 e não tem `metrics.json`.

### Nichos vizinhos: o que os canais "achado (2026-11-22)" mudam na proposta do lote 1

Não refiz a lista. Mudanças:
- **Nenhum nicho novo.**
- **Psicologia e autoconhecimento filosófico: continua confirmado.** Mas Artétipos, Espelho da Mente, A Odisseia Interior, Mente Abissal e Estoicismo formam um grupo à parte: narração sem rosto sobre pensador, com tom de lei e poder. Eles são concorrência direta do formato, não vizinhos de público. Sugiro registrá-los assim no topo do banco (inferência).
- **Cultura pop com leitura psicológica: reforça o "só como caso".** As medianas recentes de Psicologia dos Animes (0,68 do canal) e Minutos de Sanidade (0,45) caem (`canais-referencia.txt`).
- **História: a evidência do lote 1 fica mais fraca.** Os canais "como era" novos (Reconstrução Histórica, Durma no Passado, Mistérios Medievais) são pequenos e de sucesso único. Eles validam o formato, não um nicho de público. Já o Tinocando (2,89 mi, mediana 468 mil, entretenimento e história) é prova maior de que história e filosofia juntas atraem, mas o público dele é entretenimento.

---

#### I26. Por que quem é bom sai sempre perdendo?

Veredito: segue com ressalvas

| Critério | Leitura | Evidência | Tipo |
|---|---|---|---|
| Público | Fala de quem assiste e tem entrada acolhedora (o cansaço de ajudar e não ser visto). Dois riscos. (a) Reforçar a ideia de que ser bom não compensa, o que alimenta desânimo e ressentimento. (b) Vizinhança de "homem bom" em canais de masculinidade (Mente Abissal: "A sociedade destruiu os bons homens…"; Estoicismo: "…para ser um homem de verdade"). A pergunta, como está, aceita uma premissa que a pesquisa não sustenta ("sempre"). | `achados.txt`; CLAUDE.md §1 | inferência |
| Demanda | Odisseia Interior: 275 mil, 20 min, cerca de 12 vezes a mediana de 23 mil (origem que casa, por aproximação). Perto (não entra na conta): A Psique 1,0 mi, 23 min, cerca de 23 vezes a mediana do canal inteiro, mas com 8 meses de idade. Os dois Dostoiévski recentes da A Psique foram pequenos: 10,3 mil (15/11, "O Perigo de Querer Salvar Todo Mundo") e 16,3 mil (28/10, "Crime e Castigo"), perto da mediana madura de 16 mil. Awake Diego: 293 mil, 13 min, em espanhol, mediana do canal não coletada. Duração das origens: 20 e 23 min, contra 8 a 9 min do canal. No canal, o que se aproxima é Montaigne (pergunta pessoal com pensador): 27% assistido, 262 views. | `achados.txt`; `rss-datas.txt`; `busca-recente.txt`; `studio-export-cena-e-conceito-2026-11-14.md` | estimativa |
| Saturação | Fora da lista a evitar (CLAUDE.md §1). Três canais cobriram (A Psique, Odisseia Interior, Awake Diego) e o Tinocando fez "Dostoiévski: o homem que compreendeu a vida" (982 mil). A pergunta fica perto da I03 (Filosofatos, "gentil com todos menos conosco"), mas promete outra coisa: lá é autocrítica, aqui é o preço de ser bom para os outros. O que o canal acrescentaria: pesquisa que corrige o "sempre" e tom sem culpa. | `achados.txt`; `banco-de-ideias.md` | fato e inferência |
| Evidência | Há 2 fontes independentes, de laboratórios diferentes, e elas desmentem a premissa. (a) Judge, Livingston e Hurst 2012, *J. Personality and Social Psychology* 102(2):390-407: amabilidade ligada a renda menor, mais forte em homens (cerca de US$ 19 mil a menos entre os muito amáveis, amostra de 1.692); os autores dizem que "nice guys" ficam em segundo lugar distante, não em último. No mesmo estudo, amabilidade aparece ligada a maior satisfação com a vida e redes sociais mais fortes. (b) Adam Grant, *Give and Take* (2013): quem dá demais aparece no topo e na base de várias profissões; o que separa os dois grupos são os limites que impõem. Li Grant só em resumos de imprensa; a fonte primária é a fichar. Gap: o romance é de 1868, e a carta de Dostoiévski a Máikov sobre "um homem absolutamente bom" não teve a data confirmada (a busca não achou carta de janeiro de 1868). Sem fonte primária lida, não entra. | [Judge et al. 2012 (PubMed)](https://pubmed.ncbi.nlm.nih.gov/22121889/); [APA Monitor sobre Grant](https://www.apa.org/monitor/2013/10/karma); [Fortune sobre Grant](https://fortune.com/2015/09/27/why-nice-people-finish-last-and-how-to-fix-that/); [New Left Review sobre Míchkin](https://newleftreview.org/issues/ii18/articles/rossana-rossanda-the-defeat-of-goodness) | fato (resumos e secundárias) |
| Promessa | Responde às quatro perguntas. Resultado: compreensão (ser bom custa, mas não sempre, e o que muda a conta é o limite). Confiança: dois estudos e o caso do príncipe Míchkin. Tempo e esforço: não se aplicam. Limites a dizer em voz alta: o primeiro estudo é sobre renda, não sobre felicidade, e o segundo é de divulgação. Sem prometer mudança de vida, só como hipótese ou opinião marcada. | `promessa-e-titulo.md` | inferência |
| Imagem e direitos | Boa. Dostoiévski morreu em 1881 (domínio público). Pintura realista russa do século XIX e o retrato de 1872 de Perov, em domínio público, cobrem o vídeo sem imagem gerada. Cuidado: tradução moderna em português tem direito de tradutor. Citar o romance só em tradução própria, a partir de uma tradução em domínio público, ou em paráfrase. Fora de obra audiovisual, então o teto de Citacao não pesa. | ADR 007 e CLAUDE.md §5 | inferência |
| Originalidade | Ângulo próprio possível: tirar o "sempre", dar o dado e deixar o romance como caso. Risco: a espinha "o idiota, o bom que é humilhado" já está na Odisseia Interior; mudar a ordem e os exemplos (CLAUDE.md §2.2). | `achados.txt` | inferência |

Ressalvas: reescrever a pergunta (a pesquisa não apoia "sempre"). Não repetir o enquadramento dos concorrentes. Evitar linguagem de "homem bom" e de culpa. O estudo de renda é sobre agradabilidade, e o recorte por gênero só entra se a ficha sustentar. A ficha de Grant precisa de fonte primária. Opinião do dono entra de modo orgânico (ADR 019).

Título de prova: "Ser bom custa caro? O que a pesquisa diz, e o que Dostoiévski via" [confiança]. Alternativa: "Por que quem só dá acaba se perdendo (e o que muda isso)" [resultado].

Só o dono decide: se o ensaio fica com Dostoiévski como caso ou sem pensador (precedente do `vazio-de-ter-tudo`: sem), e se quer a história pessoal dele nesse tema (o canal não tem "eu" nos vídeos até hoje, segundo a pauta do `vazio-de-ter-tudo`).

---

#### I25. O que dentro da gente reage antes de a gente escolher?

Veredito: segue com ressalvas (a mais fraca das duas por promessa e evidência)

| Critério | Leitura | Evidência | Tipo |
|---|---|---|---|
| Público | Só em parte. O "forças que controlam a vida" dos títulos de origem é fatalista e, para quem está desanimado, pode soar como "não é culpa minha porque não decido". Um ângulo acolhedor existe (reagir antes de escolher não é defeito de caráter), mas é exatamente o que os concorrentes não fazem e que a pauta teria de construir. Artétipos e Espelho da Mente misturam lei da atração e "poder", o tom que o canal evita. | `achados.txt`; CLAUDE.md §1 | inferência |
| Demanda | Jung é a maior demanda do nicho agora, mas a pergunta em si tem apoio fraco. A Psique 289 mil, 22:44: 6,7 vezes a mediana do canal inteiro (43 mil), 18 vezes a mediana madura (16 mil). Odisseia Interior 13 mil: 0,57 vez a mediana (contra a hipótese). Perto (outra promessa): Artétipos 1,6 mi, 49 min, "Torne-se quem você tem medo de ser", 4,4 vezes a mediana de 365 mil, e 5 vezes mais longo que o formato. Espelho da Mente: 615 mil em um vídeo de Jung sobre "não ter amigos", 20 vezes a mediana de 30,5 mil. O A Psique voltou ao tema em 18/11 com 10,9 mil em 4 dias. No canal: Montaigne com pergunta pessoal ficou em 27% assistido; os longos sobre pensador tiveram 66 a 262 views. | `canais-referencia.txt`; `achados.txt`; `rss-datas.txt`; `studio-export…`; `analise-canal-cena-e-conceito-2026-11-08.md` | estimativa |
| Saturação | Fora da lista a evitar, mas é a busca mais tomada: narração sem rosto sobre Jung em português, espanhol e inglês (ver `mercado-cena-e-conceito-2026-11-22.md` §2). O A Psique, o maior do nicho para Jung, acabou de publicar a mesma promessa. O canal acrescentaria tom e pesquisa, mas Jung está em fim de ciclo para um canal novo. | `rss-datas.txt`; relatório de 22/11 | fato e inferência |
| Evidência | Há 2 tradições independentes, mas uma sustenta pouco. (a) Jung, teoria dos complexos (teste de associação de palavras, Burghölzli, 1900 a 1908): respostas atrasadas ou emocionais a certas palavras revelariam "complexos" que interferem na vontade. A autonomia dos complexos é criticada por falta de base científica; li só obras secundárias. (b) Zajonc 1980, *American Psychologist* 35(2):151-175: julgamentos afetivos podem ser em grande parte independentes da cognição; o próprio Zajonc admitiu que as conclusões iam além da prova, segundo um crítico (resumo secundário). Libet e Schurger não servem: Schurger et al. 2012 (PNAS) reinterpreta o potencial de prontidão como ruído acumulado, não como decisão tomada antes. Nenhuma das duas fontes mostra "uma parte de dentro que escolhe por nós". A promessa só se sustenta como hipótese e leitura. | [Complex (psychology), secundária](https://en.wikipedia.org/wiki/Complex_(psychology)); [IAAP](https://iaap.org/complex-2/) (tradição junguiana, não independente de Jung); [Zajonc 1980 (Stanford)](https://longevity.stanford.edu/feeling-and-thinking-preferences-need-no-inferences/); [Schurger et al. 2012](https://digitalcommons.chapman.edu/psychology_articles/175) | fato (resumos) |
| Promessa | Resultado: compreensão (por que a reação vem antes do pensamento). Confiança: Jung como hipótese de leitura, mais Zajonc. Tempo e esforço: não se aplicam. Dá para responder, mas "o que reage" tem resposta dividida entre emoção rápida (Zajonc) e complexo (Jung), e o vídeo teria de dizer isso em voz alta. | `promessa-e-titulo.md` | inferência |
| Imagem e direitos | Jung morreu em 1961: retratos dele não são domínio público (a conferir ficha a ficha). Arquétipos e inconsciente cabem em gráfico original, peças do kit e pintura de domínio público. Fora de obra audiovisual. | ADR 007 | inferência |
| Originalidade | Há ângulo próprio possível (a reação como "primeira resposta", não como força que domina), mas é exatamente o ângulo oposto ao dos concorrentes, o que ajuda no tom e atrapalha na busca. | `achados.txt` | inferência |

Ressalvas: dizer na fala que complexo e arquétipo são conceitos junguianos de validade debatida. Trocar "controla" por "chega primeiro". Não usar Libet. Segunda fonte independente deve ser pesquisa de afeto rápido (Zajonc e sucessores, a fichar), não Jung de novo. O banco deve rebaixar as duas origens para "perto" e anotar o vídeo de 18/11.

Título de prova: "O que reage em você antes de você escolher?" [resultado]. Alternativa: "Por que a gente reage antes de pensar (e não é falha de caráter)" [confiança].

Só o dono decide: se aceita a tese junguiana como hipótese de leitura, ou se prefere a versão sem Jung (afeto rápido, com Zajonc como eixo).

---

#### I28. Como era atravessar um inverno na Idade Média?

Veredito: segue com ressalvas (o mais fraco dos três por público e por demanda; é o único com um precedente forte dentro do canal)

| Critério | Leitura | Evidência | Tipo |
|---|---|---|---|
| Público | O mais fraco dos três. A privação no título ("frio e muita dificuldade") é o enquadramento "a vida era sofrimento" que a pauta do `idade-media-ter-20-anos` mandou evitar, junto com comparar a vida de hoje com a de antes. O canal pode contar o inverno como cena vivida, sem comparação. Sem a idade do público no título, a identificação é fraca. | `data/episodes/idade-media-ter-20-anos/pauta.md`; CLAUDE.md §1 | inferência |
| Demanda | Fora, só uma origem casa de fato: Durma no Passado 328 mil, 39 min, em um canal de 20,4 mil inscritos; seus três vídeos seguintes não chegaram a 5 mil (1,3 mil, 2,3 mil e 4,3 mil, com 1 a 9 dias). Mistérios Medievais: 13 mil, 13 min, cerca de 4,9 vezes a mediana de 2,65 mil, em canal de 2,74 mil inscritos; o sucesso dele foi o de comida (195 mil). Perto (outra promessa): Reconstrução Histórica, "1709: inverno em Versalhes", 144 mil, 25 min, 17,8 vezes a mediana de 8,1 mil (nobreza, não campo). Origens de 13 a 39 min contra 8:40 do nosso. No canal: o único sinal é o `idade-media-ser-rico` (CTR 4,17% sobre 1.079 impressões, 32,7% assistido, 163 views no D7), e a leitura é de um vídeo só. O `ter-20-anos` ainda não tem leitura. Um terceiro vídeo de Idade Média sem ler o segundo seria apostar no mesmo formato duas vezes. | `achados.txt`; `rss-datas.txt`; `studio-export…`; `idade-media-ser-rico/metrics.json` | estimativa |
| Saturação | Fora da lista a evitar. Mas pelo mesmo mecanismo da regra de "sobrevivência recente" (vira 100% ilustração gerada), "sobreviver ao inverno" pede o vídeo inteiro ilustrado por imagem gerada. O canal já aceita isso no formato (ilustração em desenho, licença `Generated`, `provider: original`). Atenção: os termos do gerador seguem pendentes em `data/benchmarks/termos-chatgpt-imagem.md`, segundo a pauta de 14/11. O que o canal acrescentaria: o "você" no degrau, sem tom de sobrevivência. | `pauta.md` do `ter-20-anos`; CLAUDE.md §1 | inferência |
| Evidência | A ADR 055 dispensa fichas, fontes e claims no "como era ser X", e a skill do roteirista só exige não afirmar com precisão o que não se sustenta. Se o dono quiser base, só achei material de qualidade variada: Schofield sobre segurança alimentar na Inglaterra em torno de 1300; Langland (*Piers Plowman*) sobre famílias famintas; a fome de 1315-16 e o grão de semente comido. Sobre aquecimento, fumaça, vestimenta e construção de casas de camponeses não achei fonte decente (só blogs e uma consultoria de energia). É o ponto onde a ADR 055 mais pesa: a lista de afirmações arriscadas vai para o `outline.md`. | [Schofield, Aberystwyth](https://research.aber.ac.uk/en/publications/peasants-and-food-security-in-england-and-wales-c1300/); [Historic UK](https://www.historic-uk.com/HistoryUK/HistoryofEngland/Surviving-Medieval-Midwinter/); [Medievalists.net](https://www.medievalists.net/2020/12/medieval-peasants-winter/) | fato (secundárias, populares) |
| Promessa | Responde às quatro perguntas na forma do formato (ADR 055: o título promete a experiência narrada, sem afirmar fato). Resultado: viver um inverno como história. Confiança: o formato do canal. Tempo: o próprio tema (um inverno). Esforço: não se aplica. | `promessa-e-titulo.md` | inferência |
| Imagem e direitos | Cabe na ADR 007 só com imagens geradas pelo dono (como os dois vídeos anteriores) ou peças do kit; domínio público (iluminuras, o calendário de trabalhos dos meses) pode complementar. Imagem sintética realista de fato histórico exige divulgação (CLAUDE.md §2.4); o estilo é desenho, como no anterior. | ADR 007; CLAUDE.md §2.4 | inferência |
| Originalidade | Risco real de política de conteúdo repetitivo (CLAUDE.md §5; a pauta do `ter-20-anos` já o aponta): seria o terceiro vídeo no molde em cerca de um mês, e o Durma no Passado e o Mistérios Medievais fazem o mesmo título. A defesa é espinha diferente (um inverno do primeiro frio ao degelo, e não um dia nem uma idade). | pauta do `ter-20-anos` | inferência |

Ressalvas: esperar a leitura do `idade-media-ter-20-anos` antes de decidir. Sem privação como moldura do título. Sem comparar com hoje. Espinha diferente das duas anteriores. Lista curta das afirmações arriscadas no `outline.md` (aquecimento e comida de inverno).

Título de prova: "Como era o primeiro inverno depois dos 20, na Inglaterra do século XIV?" [resultado]. Alternativa: "Como era atravessar um inverno na Idade Média?" (a pergunta do banco, sem a moldura de privação) [resultado].

Só o dono decide: esperar a leitura do `ter-20-anos` antes de um terceiro vídeo no molde, e o ano e o lugar do recorte (o formato de sucesso dos concorrentes usa um ano e um lugar no título).

---

### Ordem e recomendação (inferência)

1. **I26** (com a pergunta reescrita): tem a melhor combinação de demanda recente, fontes que desmentem a premissa e imagem de domínio público. A origem mais forte (1,0 mi) está velha, e os Dostoiévski recentes da A Psique foram pequenos.
2. **I25**: demanda alta para Jung, mas a pergunta não tem origem que a prometa, a busca é a mais tomada e a evidência é a mais frágil.
3. **I28**: único com resultado próprio do canal, mas de um vídeo só, com público fraco e risco de repetição. Esperar o `ter-20-anos`.

### Para o registro no banco

- I26: "validada: segue com ressalvas (2026-11-22)". Mover a origem da A Psique para "perto" (promete "paradoxo de ser boa pessoa").
- I25: "validada: segue com ressalvas (2026-11-22)". Mover as duas origens para "perto" e anotar o A Psique de 18/11 (`HPWI9TMVwIk`, 10,9 mil em 4 dias) como o vídeo mais próximo da promessa.
- I28: "validada: segue com ressalvas (2026-11-22)". Anotar que a mediana de 328 mil do Durma no Passado é um vídeo e que os três seguintes têm até 4,3 mil.

### Arquivos lidos

- `docs/pesquisa/banco-de-ideias.md`
- `docs/pesquisa/mercado-cena-e-conceito-2026-11-22.md`
- `docs/pesquisa/research_notes/mercado-2026-11-22/` (`LEIA.md`, `achados.txt`, `canais-referencia.txt`, `rss-datas.txt`, `busca-recente.txt` por busca de ids)
- `docs/pesquisa/research_notes/banco-de-ideias-2026-11-20/parecer-lote-1.md` e `busca.txt` e `mais-vistos.txt` por busca de ids
- `docs/pesquisa/studio-export-cena-e-conceito-2026-11-14.md`, `retencao-idade-media-2026-11-14.md`, `analise-canal-cena-e-conceito-2026-11-08.md`
- `data/episodes/idade-media-ser-rico/metrics.json`, `idade-media-ter-20-anos/pauta.md`, `vazio-de-ter-tudo/pauta.md`
- `docs/decisions/055-ficcao-historica-declarada.md`
- `.claude/skills/pauta/promessa-e-titulo.md`

### Fontes

[Judge et al. 2012](https://pubmed.ncbi.nlm.nih.gov/22121889/), [APA Monitor](https://www.apa.org/monitor/2013/10/karma), [Fortune](https://fortune.com/2015/09/27/why-nice-people-finish-last-and-how-to-fix-that/), [New Left Review](https://newleftreview.org/issues/ii18/articles/rossana-rossanda-the-defeat-of-goodness), [Complex (psychology)](https://en.wikipedia.org/wiki/Complex_(psychology)), [IAAP](https://iaap.org/complex-2/), [Zajonc 1980](https://longevity.stanford.edu/feeling-and-thinking-preferences-need-no-inferences/), [Schurger et al. 2012](https://digitalcommons.chapman.edu/psychology_articles/175), [Schofield](https://research.aber.ac.uk/en/publications/peasants-and-food-security-in-england-and-wales-c1300/), [Historic UK](https://www.historic-uk.com/HistoryUK/HistoryofEngland/Surviving-Medieval-Midwinter/), [Medievalists.net](https://www.medievalists.net/2020/12/medieval-peasants-winter/).
