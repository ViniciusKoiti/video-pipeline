# Série da ilha, capítulo 1, cena 1 (falas 1.1 e 1.2) · rascunho v1 (03/12)

`saida/v1.mp4`: 19,2 s, 1280x720, -15,6 LUFS, pico -4,4 dBFS. Refazer: `voz.py` (Kokoro local) e depois
`render.py video <nome>`; `render.py quadros <nome> t1,t2` para conferir parado.

- Texto: o de `../storyboard-v2.md`, sem mudança.
- Elenco e cenário: Kenney Mini Characters 2.0 e Pirate Kit 2.1 (CC0; links e hashes em `../arte-3d/FONTES.md`).
  Olhos, sobrancelhas, boca, chapéu, aventais, lenha, peixe, panela, fogueira e o pé com a sandália: feitos aqui.
  Camisas do Pescador e do Lenhador recoloridas; olhos e óculos originais removidos desses dois.
- Voz: **rascunho** Kokoro local (`pm_alex` Pescador, `pm_santa` narração). A final seria o Caio, só com pedido.
- Efeitos: SFX Kit (`data/sfx/kit`, CC0). Mar: ruído filtrado gerado em `voz.py`.
- Legenda: o destaque por palavra é estimado pela posição das letras, não medido no áudio.
- Render: 21 min; a sonda de CPU deu 0,91 (máquina ocupada) e o render rodou mesmo assim.
- `saida/v1-mar.mp4`: a imagem do v1 (copiada, sem novo render) com o mar contínuo; antes ele quase sumia entre
  uma onda e outra (-65 dBFS numa pausa; agora -40). O áudio anterior ficou em `saida/mix-v1.wav`.

## Para o render definitivo (pedido do dono, 03/12)

- Sem a etiqueta "C · Kenney" no canto superior esquerdo. Ela só existe nos testes de `../arte-3d/`; esta cena não a
  desenha (conferido num quadro do v1). Não copiar o `legenda()` de lá.
- Mar/ondas bem baixinho junto com a narração (já no `voz.py`). Com a voz final, medir de novo as pausas.
- Rodar a sonda de CPU antes e só renderizar se der até 0,3 s.
