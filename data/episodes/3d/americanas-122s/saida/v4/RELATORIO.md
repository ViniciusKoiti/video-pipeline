# Americanas v4: relatório da revisão de 19/12

## Entrega
- MP4: `/home/viniciusk/projetos/auto-play/renders/americanas-3d-122s/americanas-v4.mp4`
- Folha de quadros: `/home/viniciusk/projetos/auto-play/renders/americanas-3d-122s/folha-v4.jpg`
- Conferência técnica: `.../americanas-3d-122s/conferencia-v4.json` (sha256 dad53198dd25c68f...)
- Formato: 9:16, 1080x1920, H.264 yuv420p, 24 fps, 2787 quadros; AAC estéreo 48 kHz.
- Duração: 116,125 s (1:56,1). Antes: 2:02.
- Volume: -13,9 LUFS integrado, -1,5 dBTP.
- v3 intacto em renders. Pasta de trabalho: `data/episodes/3d/americanas-122s/saida/v4/`.
- Não publicado. Sem serviço pago (Kokoro e Whisper locais).

## O que mudou em cada ponto da revisão
1. **Rostos.** Saíram todos os closes (fornecedor, auditora, presidente) e o boneco do piso. O presidente virou maleta com crachá NOVO CEO.
2. **00:16.** Caminhão com placa verde RECEBE HOJE (com moeda) e loja com placa cinza PAGA DEPOIS (90 DIAS).
3. **00:29-00:33.** Sem rosto. A carreta sai com a placa PAGO e a câmera empurra para a loja até o corte para a garra no porão, em 31,6 s do novo tempo. Corte seco, não mergulho.
4. **Carreta.** Sai pela direita (para a frente). Ela está virada para a direita; sair pela esquerda exigiria marcha à ré, que era o problema apontado.
5. **00:57-01:00.** Mesa AUDITORIA com lupa. Envelope com "?" voa até o banco, que é o mesmo prédio da cena de 00:21.
6. **01:09-01:10.** A carta chega do banco em branco (só o cabeçalho). A lupa passa, com carimbo verde TUDO OK. O porão cheio fica embaixo.
7. **01:20-01:33.** Maleta NOVO CEO pousa no piso. A rachadura vermelha aparece sob ela e o alçapão abre.
8. **Pausas.** As pausas entre frases iam de 0,23 a 0,52 s e caíram para 0,09 a 0,15 s (-5,9 s). A fala não mudou: a imagem anda na mesma régua, e nas pausas corre mais rápido.
9. **Legenda em algarismos.** R$ 20 BI; DE 2% PRA QUASE 14% AO ANO; 77%; R$ 40 BI; JANEIRO DE 2023. A narração não mudou.
10. **Selo CASO REAL** desde o primeiro quadro, até o fim.
11. **Títulos.** Contorno claro; POLÍCIA FEDERAL legível no fundo escuro.
12. **Garra.** Desce a partir do corte, e a fita FORNECEDOR cobre a faixa inteira (sem o S exposto).
13. **Carimbo.** Não flutua mais; some em 50,4 s.
14. **CAIXA.** A chamada aponta para a gaveta e não cobre o visor. PORÃO aponta para o alçapão.
15. **Tampa da auditoria.** Abaixada para não ler como tela de notebook.
16. **Quadros intrusos.** Os números antigos (799, 2274) não valem mais. Conferi os 10 cortes com o quadro anterior, o corte e o seguinte: nenhum quadro da cena anterior aparece depois do corte.
17. **Trilha.** Uma oitava acima, na faixa do alto-falante do celular. Mais densa na Selic (72-84 s) e no escândalo (84-103 s). Nas pausas, sobe cerca de 10 dB de 60-72 s para 84-96 s. Na fala, fica cerca de 15 dB abaixo da voz (medido em stems, sem ouvido).
18. **Som.** O fogo de 0-9 s ganhou presença. Estalos miúdos acompanham a rachadura. O trinco cai 0,1 s antes. Os cliques da Selic subiram.
19. **Chiado.** O recorte de 47 ms antes de "E o banco?" e "E o lucro?" já estava no som; mantido, não reouvido.

## Proposta de fecho (não aplicada)
"Já conhecia? Comenta CAIXA. Descobriu agora? Comenta PORÃO." poderia virar uma frase só, por exemplo "Comenta CAIXA se já conhecia, PORÃO se descobriu agora." Isso muda a narração, então não mexi.

## Não feito ou pendente
- Voz monótona e prosódia artificial (ponto 1 da revisão): só encurtei as pausas; a voz continua Kokoro pf_dora. O Azure (Caio) é a alternativa, mas trocar a voz muda os tempos e exige render de novo, e a revisão pediu para não trocar.
- Boletos transbordando com força no alçapão (01:20–01:33): não implementado; os montes só crescem.
- Credores 103–108 s: verificado no v4, título legível com "R$ 41,2 BI".
- Regravação de "No caixa?" com a mesma voz (Kokoro pf_dora): é possível, mas as candidatas não se distinguiram no reconhecedor local (Whisper leu "No caixa" nas duas; a variante fonética saiu "No Caixa!"). Mantive a tomada atual. "E o lucro?" não foi regravado.
- Entonação das perguntas (0-2,4 s e 116 s): não subiu no fim. Não corrigi.
- Mergulho suave da câmera para o porão: virou corte seco.
- Legenda curta "A CARTA CHEGA." fica perto de 1 s na tela. Não ajustei.
- Os rostos do fornecedor e da auditora saíram por decisão da revisão. Se o dono quiser voltar a algum personagem, é decisão nova.
- Não ouvi o som nem assisti em movimento: conferi quadros, cortes e medidas.
- As partes de 1200 a 2787 vieram de render em partes de 200 quadros; a GPU do Chrome do Windows falhou três vezes. Ver `render*.log`.

## Gasto
- Render útil: cerca de 7 minutos para 2787 quadros. Perdi cerca de 8 minutos em tentativas que falharam por GPU do Chrome no Windows (memória livre em 1,6 GB). Encerrei 186 processos órfãos de tentativas anteriores, só os com o perfil de render, e os 12 Chromes do dono ficaram.
- Som: quatro rodadas de cerca de 45 s. Encode final: cerca de 2 min.
- Tokens: cerca de 400 mil no contexto desta sessão (contagem do ambiente, de 15,0 M para 14,6 M).
- Sem API paga. Kokoro e Whisper rodam localmente.
- A pasta do episódio segue fora do Git; não commitei.
