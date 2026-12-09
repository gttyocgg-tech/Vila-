from PIL import Image, ImageDraw
import os
def icone(tam, maskable=False):
    im = Image.new("RGB", (tam, tam), (8, 6, 20))
    d = ImageDraw.Draw(im)
    m = tam * (0.22 if maskable else 0.12)
    # grade cyberpunk
    for i in range(0, tam, max(tam // 16, 8)):
        d.line([(i, 0), (i, tam)], fill=(22, 14, 46), width=1)
        d.line([(0, i), (tam, i)], fill=(22, 14, 46), width=1)
    # moldura neon
    d.rectangle([m, m, tam - m, tam - m], outline=(0, 240, 255), width=max(tam // 40, 3))
    # "V" neon magenta
    w = max(tam // 14, 5)
    a = (tam * 0.5, tam - m * 1.7)
    d.line([(m * 1.7, m * 1.7), a], fill=(255, 0, 200), width=w)
    d.line([(tam - m * 1.7, m * 1.7), a], fill=(255, 0, 200), width=w)
    return im
os.makedirs("icons", exist_ok=True)
icone(192).save("icons/icon-192.png")
icone(512).save("icons/icon-512.png")
icone(512, True).save("icons/maskable-512.png")
icone(180).save("icons/apple-touch-icon.png")
print("ok")
