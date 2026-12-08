"""Planche de contrôle de TOUS les états d'animation des cartes de la V2, aux instants réels du film (toutes les
0,4 s dans chaque plan cartographique), sous-titres compris : continuité des transitions, lisibilité, rien de
cartographique derrière les sous-titres. Usage : python3 etats_cartes_v2.py <sortie.jpg>"""
import math, os, sys
sys.argv, ARGS = sys.argv[:1] + ['info'], sys.argv[1:]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import film as m
from PIL import Image, ImageDraw
from charte import F, NOIR, BLANC

P = sorted(m.film.plans, key=lambda s: s[0])
ts = []
for a, b, fn, blanc in P:
    if getattr(fn, 'cle', 'x') is None:                      # plans cartographiques (carte())
        n = max(2, int((b - a) / 0.4))
        ts += [round(a + (b - a) * (i + 0.5) / n, 2) for i in range(n)]
TW, TH, cols = 180, 320, 16
rows = math.ceil(len(ts) / cols)
pl = Image.new('RGB', (cols * (TW + 6) + 6, rows * (TH + 30) + 6), BLANC); d = ImageDraw.Draw(pl)
for i, t in enumerate(ts):
    x, y = 6 + (i % cols) * (TW + 6), 6 + (i // cols) * (TH + 30)
    pl.paste(m.film.frame(t).convert('RGB').resize((TW, TH), Image.LANCZOS), (x, y))
    d.text((x + 2, y + TH + 4), f'{t:.1f}', font=F(18, 500), fill=NOIR)
out = ARGS[0] if ARGS else os.path.join(m.OUT, 'etats_cartes_v2.jpg')
pl.save(out, quality=86); print(out, len(ts), 'états')
