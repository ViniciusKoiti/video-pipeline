"""Recorta o personagem do fundo (rembg, isnet-general-use) e salva RGBA.
Uso: python recortar.py origem.png saida.png [x0,y0,x1,y1]"""

import sys

from PIL import Image
from rembg import new_session, remove

img = Image.open(sys.argv[1]).convert("RGB")
if len(sys.argv) > 3:
    img = img.crop(tuple(int(v) for v in sys.argv[3].split(",")))
remove(img, session=new_session("isnet-general-use"), post_process_mask=True).save(sys.argv[2])
