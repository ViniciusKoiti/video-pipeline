# Americanas v5: entrega final (voz do Azure)

## Entrega
- MP4: `/home/viniciusk/projetos/auto-play/renders/americanas-3d-122s/americanas-v5.mp4`
- Folha: `.../americanas-3d-122s/folha-v5.jpg`; conferência técnica: `.../conferencia-v5.json` (sha256 cb36ff2dc947d8b1...).
- Duração: 108,5 s (1:48,5), 2604 quadros, 1080×1920, 24 fps, H.264 yuv420p; AAC estéreo 48 kHz.
- Volume: -13,9 LUFS integrado, -1,5 dBTP.
- v4 e v3 intactos ao lado.

## Voz
- Azure (Caio), ritmo natural, sem esticar. Frases e palavras da narração aprovada, inclusive o fecho.
- Medida de entonação (altura por frase, sem ouvido): interrogações subindo no fim 6 de 10 (Kokoro: 0 de 10). Inclinação mediana do fim das interrogações +4,9 semitons/s (Kokoro: -16,4). Afirmações caindo (-3,9). A faixa média por frase ficou parecida (7,7 contra 8,3 semitons): o ganho está nas perguntas e nas marcas de estilo, não numa faixa maior.

## Itens da conferência da v4
1. Moeda fora do texto da placa: feito. 2. PAGA DEPOIS inteira: feito (enquadramento abre a partir de 14 s lógicos). 3. PAGO substitui RECEBE HOJE, e a placa some quando o dinheiro começa a sair: feito. 4. Lâmpada (copa) removida da auditoria: feito. 5. RISCO SACADO sem corte (tira acima do trilho) e lupa na mesa desde o começo: feito; lupa em repouso ajustada para dentro da borda. 6. Lupa passa e volta antes do carimbo TUDO OK: feito. 7. Carta sobe e voa à frente da tampa: feito. 8. Carimbos VERBA DE PROPAGANDA em fileira, inteiros na tela: feito. 9. Boletos transbordam ao abrir o alçapão; rachadura 1,5× maior; maleta 1,35× com crachá maior: feito. 10. Legendas quebram por largura, tamanho padrão: feito. 11. Legenda não cobre RECUPERAÇÃO JUDICIAL: feito. 12. Trilha sem corte na subida; ~1 s de silêncio antes do estalo: feito. 13. Trilha +5 dB de 0 a 71 s: feito. 14. Efeitos no pouso da maleta e no carimbo TUDO OK: feito. 15. Regravações: cancelado pela coordenação. 16. Mergulho suave da câmera: NÃO feito. 17. Lista de credores no piso e balão menor: feito. Extra: fecho com CAIXA sem cortar o visor, e a legenda de PORÃO sem cobrir o hatch.

## Conferido
- Placas, títulos e legendas em amostras de quadro em 270 px e em 540 px nos momentos mais sensíveis (bordas incluídas): moeda, PAGA/PAGO, carimbos, lupa, TUDO OK, maleta, rachadura, petição, credores e fecho.
- Trilha: +5 dB nos trechos de 0 a 71 s; trilha 14,3 dB abaixo da voz na fala; nenhuma janela de 1 s abaixo de -48 dB; pausas entre -28 e -37 dB.
- Reconhecedor local (Whisper), frases isoladas: "E o banco?" certo; "E o lucro?" saiu "Eu lucro."; "No caixa?" saiu "Lucasha?". Na cena inteira o mesmo reconhecedor lê "e o lucro" e "no caixa". Precisa de ouvido.

## O que não conferi / pendências
- Não ouvi o áudio. Não assisti o vídeo em movimento. Conferi quadros em pontos escolhidos, não todos.
- "pra" no texto: a voz diz "para" nas frases em que o reconhecedor ouviu isso. O sentido é o mesmo, a legenda mostra "pra". Mudar exige nova geração.
- Alinhamento de palavras: algumas palavras não foram reconhecidas e ficaram estimadas (por exemplo "dois", "alçapão", "pra"). O gatilho do alçapão cai no tempo estimado.
- Mergulho da câmera (item 16) não feito.

## Gasto
- Render em 24 partes (13 + 2 + 6 + 3), uns 40 s cada, mais 3 amostras. Montagem final 4 vezes (3 a 4 min cada).
- Contador de tokens do ambiente nesta tarefa: de cerca de 14,99 M para 14,92 M.
