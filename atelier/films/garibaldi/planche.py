"""Planche ciblée Garibaldi (mise au format DA) : version en ligne (avant) / nouvelle version (après), changements importants."""
import sys; sys.path.insert(0, '/home/claude/atelier/da')
from charte import F, NOIR, GRIS, CORAIL, BLANC
from PIL import Image, ImageDraw
O = '/tmp/claude-0/s/275371015788/scratchpad/gari/old2/o_{}.jpg'; N = '/home/claude/films/garibaldi/out/f_{:07.2f}.png'
ROWS = [
 ('Ouverture', 'Titre dit par la voix : « Giuseppe Garibaldi. Le héros des deux mondes. » ; dessin de Koelman (Rijksmuseum)', 15, [15.6]),
 ('Carte d’ouverture', 'Charte : mer blanche, aplats ; États italiens (safran) et domination autrichienne (corail), au mot', 3, [8.9]),
 ('Mazzini, 1833-1834', 'Estampe anonyme 1825-1850 (présomption : œuvre antérieure à 1850) ; étiquette, puis date 1834', 27, [27.7]),
 ('Les quatre hommes', 'Un portrait plein cadre par nom, au mot (Mazzini, Cavour*, Victor-Emmanuel II, Garibaldi)', 79, [73.3, 75.4, 77.6, 79.9]),
 ('Les Mille', 'Chemise rouge (carte Allen & Ginter, Met CC0, marque hors cadre) ; itinéraire Gênes → Marsala → Naples', 90, [84, 98]),
 ('Teano et l’unité', 'Victor-Emmanuel II à Teano ; carte 1861 / 1866 / 1870, puis « Rome, capitale »', 103, [104, 125.5]),
 ('La France, 1870', 'Gravure « Les dernières cartouches » (Met, CC0), étiquetée « Guerre de 1870 » : Garibaldi n’y figure pas', 146, [141.5]),
 ('Fiche finale', '« Ce qu’il faut retenir », annoncée par la voix ; trois idées, fond blanc', 170, [182]),
]
TW, TH = 252, 448; X0 = 40
pl = Image.new('RGB', (X0 + 6 * (TW + 12) + 30, 210 + len(ROWS) * (TH + 120)), BLANC); d = ImageDraw.Draw(pl)
d.text((X0, 40), 'Giuseppe Garibaldi — planche ciblée des changements', font=F(60, 640), fill=NOIR)
d.text((X0, 120), 'Colonne grise : version en ligne (3 min 06, voix Piper exclue). À droite : nouvelle version (3 min 05, voix Vivienne).', font=F(30, 400), fill=GRIS)
y = 210
for titre, txt, to, tn in ROWS:
    d.text((X0, y), titre, font=F(40, 620), fill=NOIR); d.text((X0, y + 52), txt, font=F(28, 400), fill=GRIS)
    yy = y + 100
    im = Image.open(O.format(to)).resize((TW, TH)); pl.paste(im, (X0, yy)); d.rectangle((X0, yy, X0 + TW, yy + TH), outline=GRIS, width=3)
    d.text((X0 + 6, yy + TH - 34), 'AVANT', font=F(26, 640), fill=BLANC)
    for i, t in enumerate(tn):
        x = X0 + (i + 1) * (TW + 12) + 18
        pl.paste(Image.open(N.format(t)).convert('RGB').resize((TW, TH), Image.LANCZOS), (x, yy))
    d.rectangle((X0 + TW + 18, yy - 6, X0 + TW + 24, yy + TH + 6), fill=CORAIL)
    y += TH + 120
pl.save('/home/claude/films/garibaldi/out/planche_ciblee.jpg', quality=88); print(pl.size)
