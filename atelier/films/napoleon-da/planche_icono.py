"""Planche iconographique complète : pour chaque plan, l'image au début et à la fin du plan (cadrage et mouvement),
dans l'ordre du documentaire, avec le passage de la narration, la ressource, son statut et le facteur d'agrandissement
de l'image source (> 1,5 : image trop petite pour le plan). NAP_ESSAI=1 python3 planche_icono.py → $NAP_OUT/planche_icono.jpg"""
import os, sys, textwrap
os.environ.setdefault('NAP_ESSAI', '1')
sys.argv = [sys.argv[0], 'aucune']
import film as m
from charte import F, NOIR, BLANC, CORAIL, SAFRAN, CANARD, GRIS
from PIL import Image, ImageDraw
FW, FH, GAP, CAP, N = 200, 356, 6, 236, 5
TW = 2 * FW + GAP
P = sorted(m.film.plans, key=lambda s: s[0])
rows = (len(P) + N - 1) // N
pl = Image.new('RGB', (N * (TW + 24) + 24, 90 + rows * (FH + CAP)), BLANC); d = ImageDraw.Draw(pl)
d.text((24, 22), 'Napoléon — planche iconographique complète (début et fin de chaque plan)', font=F(34, 620), fill=NOIR)
VERT = (40, 140, 70)
for i, (a, b, fn, blanc) in enumerate(P):
    k = getattr(fn, 'cle', None)
    x, y = 24 + (i % N) * (TW + 24), 80 + (i // N) * (FH + CAP)
    for j, t in enumerate((a + min(0.35, (b - a) / 4), b - min(0.35, (b - a) / 4))):
        pl.paste(m.film.frame(t).convert('RGB').resize((FW, FH), Image.LANCZOS), (x + j * (FW + GAP), y))
    v = m.IMG.get(k) if k else 'carte'
    agr = fn.agr() if hasattr(fn, 'agr') else None
    if i == len(P) - 1: etat, col, src = 'FICHE', CANARD, 'fiche « Ce qu’il faut retenir »'
    elif k is None: etat, col, src = 'CARTE', CANARD, 'carte (Natural Earth)'
    elif isinstance(v, str):
        r = m.REG[v]; st = r['statut']
        etat = 'VÉRIFIÉ' if st == 'VÉRIFIÉ' else 'À VÉRIFIER'; col = VERT if st == 'VÉRIFIÉ' else SAFRAN
        if 'SA' in r['licence'].split('-') and st != 'VÉRIFIÉ': etat += ' (BY-SA)'
        src = f"{v} · {r['auteur'][:40]}"
    elif v: etat, col, src = 'À FOURNIR', CORAIL, f"{v['auteur'][:30]}"
    else: etat, col, src = 'SANS SOLUTION', NOIR, k
    if agr and agr > 1.5: etat += f' · ×{agr:.1f}'; col = CORAIL if col == VERT else col
    narr = ' '.join(' '.join(s['lines']) for s in m.film.st.subs if s['t0'] < b - 0.2 and s['t1'] > a + 0.2) or '(titre / fiche)'
    d.rectangle((x, y + FH, x + TW, y + FH + 30), fill=col)
    d.text((x + 6, y + FH + 4), f'{i + 1:02d} · {a:5.1f}–{b:5.1f} s · {etat}', font=F(18, 600), fill=BLANC)
    yy = y + FH + 36
    for l in textwrap.wrap(src, 46)[:2]: d.text((x + 2, yy), l, font=F(16, 500), fill=NOIR); yy += 20
    for l in textwrap.wrap('« ' + narr + ' »', 50)[:7]: d.text((x + 2, yy), l, font=F(15, 400), fill=GRIS); yy += 19
pl.save(f'{m.OUT}/planche_icono.jpg', quality=88); print(f'{m.OUT}/planche_icono.jpg', len(P), 'plans', pl.size)
