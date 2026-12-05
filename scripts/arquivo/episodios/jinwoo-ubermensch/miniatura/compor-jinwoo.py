"""Miniatura do vídeo B com Nietzsche (esquerda) e o protagonista de Solo Leveling (direita); script avulso, 1280x720."""
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps
exec(open("miniatura/compor-b.py").read().split('montar("miniatura/miniatura-A')[0])

def versao(saida, texto, fundo="#06101e", jh_frac=0.95, vermelho=False):
    bg = vinheta(Image.new("RGB", (W, H), fundo), 0.55)
    f = Image.open(FOTO).convert("L")
    f = ImageEnhance.Contrast(ImageOps.autocontrast(f, cutoff=0.5)).enhance(1.15)
    h = H; w = round(f.width * h / f.height); f = f.resize((w, h), Image.LANCZOS).convert("RGB")
    m = Image.new("L", (w, h), 255); d = ImageDraw.Draw(m); fade = int(w * 0.18)
    for i in range(fade):
        d.line([(w - 1 - i, 0), (w - 1 - i, h)], fill=int(255 * (i / fade) ** 1.1))
    bg.paste(f, (0, 0), m)
    j = Image.open("miniatura/recorte-jinwoo.png").convert("RGBA"); j = j.crop(j.getbbox())
    jh = int(H * jh_frac); jw = round(j.width * jh / j.height); j = j.resize((jw, jh), Image.LANCZOS)
    bg = bg.convert("RGBA"); bg.alpha_composite(j, (W - jw + 40, 0))   # topo rente: o corte do quadro some
    t = palavra(texto, 900)
    cor = Image.new("RGBA", t.size, (255, 255, 255, 255)); cor.putalpha(t.getchannel("A"))
    sh = Image.new("RGBA", t.size, (0, 0, 0, 255)); sh.putalpha(t.getchannel("A").filter(ImageFilter.GaussianBlur(10)))
    px = (W - t.width) // 2; py = H - t.height - 36
    bg.alpha_composite(sh, (px + 6, py + 8)); bg.alpha_composite(cor, (px, py))
    if vermelho:
        bg.alpha_composite(Image.new("RGBA", (t.width, 12), (216, 0, 0, 255)), (px, py + t.height + 14))
    bg = bg.convert("RGB"); bg.save(saida, quality=92)
    bg.resize((320, 180), Image.LANCZOS).save(saida.replace(".jpg", "-320.jpg"), quality=90)

versao("miniatura/miniatura-D-nietzsche-jinwoo.jpg", "SUPER-HOMEM?")
versao("miniatura/miniatura-E-nietzsche-jinwoo-faixa.jpg", "SUPER-HOMEM?", vermelho=True)
