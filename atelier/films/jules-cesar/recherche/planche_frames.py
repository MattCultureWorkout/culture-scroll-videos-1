import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
fs = sorted(glob.glob(sys.argv[2])); a, b = int(sys.argv[3]), int(sys.argv[4]); fs = fs[a:b]
w, h, cols = 270, 480, 6
rows = (len(fs) + cols - 1) // cols
sh = Image.new('RGB', (cols * w, rows * (h + 20)), (20, 20, 20)); d = ImageDraw.Draw(sh)
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
for i, p in enumerate(fs):
    im = Image.open(p).resize((w - 4, h - 4)); x, y = (i % cols) * w, (i // cols) * (h + 20)
    sh.paste(im, (x + 2, y + 2)); d.text((x + 4, y + h + 2), os.path.basename(p), fill=(255, 255, 100), font=f)
sh.save(sys.argv[1], quality=88)
