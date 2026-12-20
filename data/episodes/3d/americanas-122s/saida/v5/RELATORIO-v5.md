# Americanas v5: consertos da conferência da v4

Estado: parcial. As cenas, placas, efeitos e trilha estão prontos. O MP4 do v5 **não foi gerado**: falta a voz do Azure.

## O que falta para fechar (só o dono)
- `voice/azure/relatorio.json` não existe. O worktree não tem `AZURE_SPEECH_KEY` (o app responde "ausente no .env"). Não usei a chave do checkout principal nem contornei o bloqueio do `.env`.
- Para destravar: colocar `AZURE_SPEECH_KEY` e `AZURE_SPEECH_REGION` no `.env` deste worktree e rodar, na pasta do episódio: `/home/viniciusk/projetos/auto-play/.venv/bin/python voz_azure.py` (46 frases, ~3 min). Alternativa: `python voz_azure.py --raiz /home/viniciusk/projetos/auto-play`.
- Depois da voz: `voz_montar.py` (linha do tempo e alinhamento), `medir_voz.py voice/voz-azure-saida.wav --saida` (entonação), `VERSAO=v5 VOZ=voice/voz-azure-saida.wav python som.py`, render por partes, `VERSAO=v5 python finalizar.py` e `VERSAO=v5 python folha.py`.
- Os tempos abaixo são da v4 (`ritmo-v4.json`). Com a voz natural eles mudam; placas e legendas precisam ser conferidas de novo na v5.
- `saida/v5/mix-final.wav` e os quadros em `saida/v5/quadros/` são de teste com a voz antiga. Não são entrega.

## Itens da conferência
1. **Moeda sobre o R (15,4–28,6 s v4).** A moeda saiu do texto, para cima da placa, e some junto com ela. Conferido em 17,5 s.
2. **PAGA DEPOIS cortada (18,2–19,3 s).** O enquadramento abre a partir de 14 s do tempo lógico, antes da placa. Conferido em 18,8 e 19,6 s: placa inteira.
3. **PAGO sobre RECEBE HOJE (22–28,6 s).** RECEBE HOJE sai quando PAGO entra. Conferido em 23 e 25 s.
4. **Copa de árvore no banco (54–68 s).** Era a lâmpada da mesa da auditoria; foi removida. Conferido em 56,5–60 s.
5. **RISCO SACADO cortado e lupa ausente (54–62,5 s).** A tira subiu acima do trilho da pasta, e a lupa está na mesa desde o começo da cena. Conferido em 58,5 e 60 s.
6. **Lupa tapando RESPOSTA e TUDO OK (66,8–68,4 s).** A lupa passa sobre a carta e volta ao repouso, longe do carimbo. Conferido em 66,8, 67,8 e 70–71 s: TUDO OK legível.
7. **Carta cruzada pela tampa (65–65,8 s).** A carta sobe mais e voa à frente da tampa. Conferido em 65 s, sem cruzamento.
8. **VERBA DE PROPAGANDA sobreposta (45–54 s).** Quatro carimbos em fileira, sem sobreposição. Conferido em 49–53 s.
9. **Boletos, rachadura e NOVO CEO (77–90 s).** Sete pacotes transbordam ao abrir o alçapão; a rachadura ficou 1,5× maior; a maleta ficou 1,35× maior, com crachá maior. Conferido em 84,5–88 s.
10. **Legendas com tamanho diferente (85,3–88,5 e 90,2–94,4 s).** As legendas quebram por largura, no máximo três palavras por bloco, no tamanho padrão. Conferido em 88 e 91 s.
11. **Legenda cobre RECUPERAÇÃO JUDICIAL (94,5–98 s).** O documento foi recuado no plinto. Conferido em 96 s.
12. **Trilha some na subida (76,3–82,3 s).** As notas continuam até 82,7 s; há cerca de 1 s de silêncio antes do estalo grande (83,69 s). Medido.
13. **Trilha fraca para celular (0–68 s).** Subiu 5,0 dB em cada bloco de 0 a 71 s, medido nas pausas. O trecho da Selic e do escândalo ficou igual.
14. **Efeitos faltando.** Impacto no pouso da maleta (81,6 s lógicos) e no carimbo TUDO OK (70,3 s lógicos).
15. **Regravação de "E o lucro?" e "No caixa?".** Cancelado pela coordenação: o v5 usa a voz do Azure.
16. **Mergulho suave da câmera (31,6 s).** Não feito. Exige compor dois estágios num quadro; não coube sem refazer a cena.
17. **Lista de credores atravessando a laje (99,5–102,8 s).** A base da lista ficou no nível do piso e a altura menor. Conferido em 100 e 102 s.
17b. **Balão e telhado atrás do selo (47,6–52,5 s).** O balão ficou menor (0,95×). Conferido em 47,5 e 49–51 s.

## Gasto
- Renders de amostra: 42 quadros no total, cerca de 3 min. Nenhum render final.
- Som de teste: uma rodada de cerca de 1,5 min.
- Contador de tokens do ambiente nesta tarefa: de 15,0 M para 14,99 M.
