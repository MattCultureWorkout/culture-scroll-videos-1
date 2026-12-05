"""planche.py de à sortie.jpg : planche contact numérotée des vignettes th/<de..à>."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
ims = [(i, f'{D}/th/{i:03d}.jpg') for i in range(a, b + 1) if os.path.exists(f'{D}/th/{i:03d}.jpg')]
C, S = 4, 360; R = (len(ims) + C - 1) // C
P = Image.new('RGB', (C * S, R * S), (20, 20, 20)); d = ImageDraw.Draw(P)
F = ImageFont.load_default(size=28)
for k, (i, p) in enumerate(ims):
    im = Image.open(p).convert('RGB'); im.thumbnail((S - 8, S - 8))
    x, y = (k % C) * S, (k // C) * S
    P.paste(im, (x + (S - im.width) // 2, y + (S - im.height) // 2))
    d.rectangle([x, y, x + 60, y + 34], fill=(0, 0, 0)); d.text((x + 6, y + 2), str(i), fill=(255, 220, 0), font=F)
P.save(out, quality=85)
