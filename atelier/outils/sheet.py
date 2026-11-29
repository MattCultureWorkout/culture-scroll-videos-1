"""Planche contact : sheet.py out.jpg img1 img2 ... (vignettes 300px avec nom)"""
import sys
from PIL import Image, ImageDraw
out, files = sys.argv[1], sys.argv[2:]
n = len(files); cols = 5; rows = (n + cols - 1) // cols
S = Image.new('RGB', (cols * 310, rows * 340), (30, 30, 30)); d = ImageDraw.Draw(S)
for i, f in enumerate(files):
    try:
        im = Image.open(f).convert('RGB'); sz = im.size; im.thumbnail((300, 300))
    except Exception as e:
        continue
    x, y = (i % cols) * 310 + 5, (i // cols) * 340 + 5
    S.paste(im, (x + (300 - im.width) // 2, y + (300 - im.height) // 2))
    d.text((x, y + 302), f.split('/')[-1][:44], fill=(255, 255, 0))
    d.text((x, y + 318), str(sz), fill=(200, 200, 200))
S.save(out, quality=85)
