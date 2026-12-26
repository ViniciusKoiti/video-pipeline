# Loja de roupa em loop — versão em espanhol (es-MX, neutro latino)

Mesma história, mesmo vídeo do Muse e mesmos efeitos do `loja-roupa-loop-pt` (ver o storyboard de lá: lição,
cuidados com a evidência, exceções). Feita em 2026-12-16 a pedido do dono, para testar outro idioma com a mesma voz.

- **Texto:** `narracao.json`, traduzido e adaptado pelo Claude a partir da versão B do pt (f5 com "tende"). A emenda do
  loop fica no fim da f8 ("Por eso") e no começo da f1, sem o "que" do pt.
- **Voz:** Azure, o mesmo Caio (`pt-BR-Caio:MAI-Voice-2.1`), com `<empolgacao>` na fala inteira; o idioma vai no
  `xml:lang` (`config/providers.toml`, linha do teste de 16/12). O Whisper local ouviu as 8 falas iguais ao texto.
  **Falta o dono ouvir o sotaque**: o Whisper entende a frase, mas não diz se soa nativo.
- **Velocidade:** 1,20, como o pt. Duração: 34,7 s.
- **Tela:** DEMASIADO CARO · PRUEBA SOCIAL · ESCASEZ ARTIFICIAL · COMPRA IMPULSIVA; barra DESEO / IMPULSO.
- **Planos:** em `short-v1/montar.py` (gerado do montar.py do pt trocando as palavras-âncora). Câmera lenta: f1 a 0,71 (o pt já esticava a 0,86) e f3 a 0,76; a f6 usa o trecho 26,6–30 s do Muse (ele anda com a pilha), que o pt não usou.
- **Saída:** `short-v1/saida/preview-v1.mp4` (com a trilha Champion, só YouTube) e `preview-v1-reel.mp4` (sem trilha).
  1080x1920, 30 fps, −14,1 LUFS, pico ≤ −1,8 dBTP. Folha de quadros: `short-v1/work/folha-v1.png`.

## Pendências

- O dono ouvir o sotaque do Caio neste idioma.
- Decidir onde sai (canal novo ou o mesmo canal) antes de título, descrição e agendamento.
- Faixa de áudio dublada no Short do pt não serve: a legenda e as placas estão gravadas em português na imagem.
