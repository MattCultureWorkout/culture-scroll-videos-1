import sys, os
from PIL import Image, ImageDraw, ImageFont
fs = sys.argv[2:]; W = H = 330; cols = 6
rows = (len(fs) + cols - 1) // cols
sh = Image.new('RGB', (cols * W, rows * (H + 22)), (30, 30, 30)); d = ImageDraw.Draw(sh)
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
for i, p in enumerate(fs):
    im = Image.open(p).convert('RGB'); im.thumbnail((W - 6, H - 6)); dd = ImageDraw.Draw(im)
    for k in (1, 2, 3):
        dd.line([(im.width * k / 4, 0), (im.width * k / 4, im.height)], fill=(255, 0, 0) if k == 2 else (255, 140, 0), width=1)
        dd.line([(0, im.height * k / 4), (im.width, im.height * k / 4)], fill=(255, 0, 0) if k == 2 else (255, 140, 0), width=1)
    x, y = (i % cols) * W, (i // cols) * (H + 22)
    sh.paste(im, (x + 3, y + 3)); d.text((x + 4, y + H + 3), os.path.basename(p)[:40], fill=(255, 255, 120), font=f)
sh.save(sys.argv[1], quality=85)
