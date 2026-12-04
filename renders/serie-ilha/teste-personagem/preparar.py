"""Prepara a textura do personagem: fica só a figura da frente, completa a calça e a copa do chapéu."""

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(__file__).resolve().parent
ORIGEM = AQUI.parents[1] / "causo-onca-teste" / "modelos3d" / "conceitos-v3" / "peao-s1002.png"
TOPO = 90  # folga acima para a copa do chapéu, cortada no desenho original

orig = np.array(Image.open(ORIGEM).convert("RGB"))
alfa = np.array(Image.open(AQUI / "saida" / "recorte-s1002.png"))[:, :, 3]
n, rotulos, info, _ = cv2.connectedComponentsWithStats((alfa > 128).astype(np.uint8))
frente = 1 + int(np.argmax(info[1:, cv2.CC_STAT_AREA]))
perto = cv2.dilate((rotulos == frente).astype(np.uint8), np.ones((5, 5), np.uint8))
alfa = np.where(perto > 0, alfa, 0).astype(np.uint8)
alfa[200:660, 524:] = 0  # a figura de costas encosta na da frente
alfa[:, 558:] = 0
alfa[105:215, 515:] = 0
alfa[660:, 556:] = 0
# fresta de fundo entre o braço e o macacão, que o recorte deixou
mascara = np.zeros((1154, 898), np.uint8)
mascara[:, :] = 1
mascara[800:1030, 130:230] = 0
cv2.floodFill(
    orig.copy(), mascara, (165, 860), 0, (6, 6, 6), (6, 6, 6), cv2.FLOODFILL_MASK_ONLY | (255 << 8) | 4
)
fresta = cv2.dilate((mascara[1:-1, 1:-1] == 255).astype(np.uint8), np.ones((3, 3), np.uint8))
print("fresta", int(fresta.sum()), "px")
alfa[fresta > 0] = 0
calca = np.zeros_like(alfa)
cv2.fillPoly(calca, [np.array([(236, 1030), (519, 1030), (552, 1151), (190, 1151)])], 255)
alfa = np.maximum(alfa, calca)

figura = Image.new("RGBA", (896, 1152 + TOPO), (0, 0, 0, 0))
figura.paste(Image.fromarray(np.dstack([orig, alfa])), (0, TOPO))
d = ImageDraw.Draw(figura)
y = TOPO
copa = [
    (164, y + 3),
    (172, y - 42),
    (192, y - 66),
    (240, y - 74),
    (278, y - 62),
    (320, y - 75),
    (372, y - 66),
    (393, y - 40),
    (405, y + 3),
]
cor = tuple(int(v) for v in np.median(orig[2:9, 180:225].reshape(-1, 3), axis=0))
d.polygon(copa, fill=cor + (255,))
d.polygon([(168, y - 20), (396, y - 22), (402, y - 2), (165, y - 1)], fill=(96, 62, 42, 255))
d.line(copa, fill=(38, 22, 16, 255), width=5, joint="curve")
figura.save(AQUI / "figura.png")
print(figura.size, "copa", cor)
