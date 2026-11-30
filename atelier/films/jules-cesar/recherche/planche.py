import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
fs = sorted(sys.argv[2:]); W, H, cols = 300, 300, 6
rows = (len(fs) + cols - 1) // cols
sheet = Image.new('RGB', (cols * W, rows * (H + 24)), (40, 40, 40)); d = ImageDraw.Draw(sheet)
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
for i, p in enumerate(fs):
    im = Image.open(p); im.thumbnail((W - 6, H - 6)); x, y = (i % cols) * W, (i // cols) * (H + 24)
    sheet.paste(im, (x + (W - im.width) // 2, y + (H - im.height) // 2))
    d.text((x + 4, y + H + 4), os.path.basename(p)[:38], fill=(255, 255, 120), font=f)
sheet.save(sys.argv[1], quality=85)
