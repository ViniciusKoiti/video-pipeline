---
name: conferir-video
description: Confere um vídeo pronto com um comando só (formato, volume, silêncio, preto, imagem parada, clarão, cortes) e gera uma folha de quadros. Use depois de todo render ou montagem, para conferir um clipe baixado ou para ver de perto um instante do vídeo.
---
# Conferir vídeo

O script mede e escolhe os quadros; o olho julga a folha. Um vídeo custa um comando e uma imagem (até três num longo).

## 1. Medir

Da raiz do repositório:

```bash
python3 -I .claude/skills/conferir-video/conferir.py <video.mp4> --formato short
```

- `--formato short` (9:16) ou `longo` (16:9). Sem ele, o script adivinha pelo tamanho e não acusa formato errado.
- `--lufs -16` quando a skill do formato pede outro volume (padrão −14).
- `--saida <pasta>`; sem ela, vai para `data/cache/conferir-video/`, fora do Git.
- Longo de vários minutos: rode em segundo plano.

A última linha é `OK` (código 0) ou `OLHAR:` com motivos e instantes (código 1). Código 2 é erro: nada foi conferido. O `relatorio.json` guarda a lista inteira quando o texto encurta.

## 2. Abrir a folha, uma vez

Cada quadro traz o seu instante. No vertical, o retângulo vermelho é a área segura: fora dele ficam o título e os botões do Shorts e do Reels. Passe a folha inteira por esta lista e anote os instantes suspeitos:

- [ ] texto cortado, pequeno demais ou com erro
- [ ] legenda em cima de rosto, ou fora do retângulo
- [ ] rosto, roupa ou cabelo que muda no mesmo personagem
- [ ] mão, braço ou dedo errado
- [ ] símbolo, placa ou letra sem sentido
- [ ] gesto que pode ser lido como ofensivo
- [ ] primeiro quadro claro e último quadro inteiro

A folha avisa quantos planos curtos ficaram sem quadro. Se o conteúdo deles importa, peça os instantes no passo 3, pela linha `cortes`.

## 3. Ver de perto só o suspeito

```bash
python3 -I .claude/skills/conferir-video/conferir.py <video.mp4> --perto 12.3 40
```

Para cada instante saem `-cheio.jpg` (tamanho original: texto, mão, rosto) e `-vizinhos.jpg` (cinco quadros em volta: movimento, troca, clarão). Abra o que responde à dúvida.

## 4. Fechar

Pronto quando cada motivo do `OLHAR` e cada suspeita da folha virou **defeito** (corrigir e medir de novo) ou **intencional**, com o porquê em uma frase. Conte ao dono os dois. Como interpretar um motivo que parece exagerado: [`limites.md`](limites.md).

## O que esta conferência não garante

- **Não ouve.** Mede volume e silêncio; música, pronúncia, voz trocada e efeito fora do tempo pedem `vp voice --conferir`, `vp audio` ou a escuta do dono.
- **Não confere fatos nem direitos.** Isso é dos gates, do `verificador` e do `vp check`.
- **Não vê todos os quadros.** Defeito rápido entre dois quadros da folha escapa.
- **Não aprova.** `OK` quer dizer "nada fora dos limites medidos"; o gate 4 continua do dono, e os critérios da skill do formato continuam valendo.
