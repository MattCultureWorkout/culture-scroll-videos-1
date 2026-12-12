"""Maquette (planche) : les cinq premiers directeurs, 1795 — lisibilité mobile (1080 × 1920)."""
import sys; sys.path.insert(0, '/home/claude/atelier/da')
from charte import F, NOIR, GRIS, BLANC, CORAIL, FILET, FOND_DOC
from PIL import Image, ImageDraw
H = '/tmp/claude-0/s/275371015788/scratchpad/rev/hi/'
P = [('Paul', 'Barras', H + 'RP-P-1911-2355.jpg', (262, 349, 873, 1018)),
     ('Lazare', 'Carnot', H + 'RP-P-2020-1978.jpg', (204, 175, 990, 960)),
     ('Jean-François', 'Reubell', H + 'RP-P-BI-5859.jpg', (262, 291, 786, 1135)),
     ('Louis-Marie de', 'La Révellière-Lépeaux', H + 'RP-P-1911-2445.jpg', (175, 247, 960, 1047)),
     ('Louis-François', 'Letourneur', None, None)]
im = Image.new('RGB', (1080, 1920), BLANC); d = ImageDraw.Draw(im)
d.text((68, 150), 'Le Directoire, 1795', font=F(64, 640), fill=NOIR)
d.text((68, 236), 'Les cinq premiers directeurs', font=F(38, 400), fill=GRIS)
TW, TH = 300, 370
pos = [(68 + i * (TW + 22), 330) for i in range(3)] + [(68 + 161 + i * (TW + 22), 330 + TH + 150) for i in range(2)]
for (pre, nom, f, box), (x, y) in zip(P, pos):
    if f:
        p = Image.open(f).convert('L').crop(box); r = max(TW / p.width, TH / p.height)
        p = p.resize((round(p.width * r), round(p.height * r)), Image.LANCZOS)
        p = p.crop(((p.width - TW) // 2, (p.height - TH) // 2, (p.width - TW) // 2 + TW, (p.height - TH) // 2 + TH))
        im.paste(p.convert('RGB'), (x, y))
    else:
        d.rectangle((x, y, x + TW, y + TH), fill=FOND_DOC)
        d.text((x + TW // 2, y + TH // 2), 'portrait\nà décider', font=F(30, 500), fill=GRIS, anchor='mm', align='center')
    d.rectangle((x, y + TH + 10, x + 56, y + TH + 16), fill=CORAIL)
    d.text((x, y + TH + 26), pre, font=F(30, 420), fill=GRIS)
    d.multiline_text((x, y + TH + 62), nom.replace('La Révellière-', 'La Révellière-\n'), font=F(36, 620), fill=NOIR, spacing=4)
d.text((68, 1352 + 60), 'Le pouvoir exécutif est confié', font=F(46, 560), fill=NOIR)
d.text((68, 1352 + 120), 'à cinq directeurs,', font=F(46, 560), fill=NOIR)
im.save('/home/claude/films/revolution/out/maquette_directoire.png'); print('ok')
