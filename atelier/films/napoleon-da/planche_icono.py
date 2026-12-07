"""Planche contact iconographique : une vignette par plan (milieu du plan), dans l'ordre du documentaire, avec le
passage de la narration, la ressource et son état. NAP_ESSAI=1 python3 planche_icono.py → $NAP_OUT/planche_icono.jpg"""
import os, sys, textwrap
os.environ.setdefault('NAP_ESSAI', '1')
sys.argv = [sys.argv[0], 'aucune']
import film as m
from charte import F, NOIR, BLANC, CORAIL, SAFRAN, CANARD, GRIS
from PIL import Image, ImageDraw
TW, TH, CAP, N = 270, 480, 250, 7
P = sorted(m.film.plans, key=lambda s: s[0])
rows = (len(P) + N - 1) // N
pl = Image.new('RGB', (N * (TW + 16) + 16, rows * (TH + CAP) + 20), BLANC); d = ImageDraw.Draw(pl)
VERT = (40, 140, 70)
for i, (a, b, fn, blanc) in enumerate(P):
    t = (a + b) / 2; k = getattr(fn, 'cle', None)
    im = m.film.frame(t).convert('RGB').resize((TW, TH), Image.LANCZOS)
    x, y = 16 + (i % N) * (TW + 16), 10 + (i // N) * (TH + CAP)
    pl.paste(im, (x, y))
    v = m.IMG.get(k) if k else 'carte'
    if i == len(P) - 1: etat, col, src = 'FICHE', CANARD, 'fiche « Ce qu’il faut retenir » (validée)'
    elif k is None: etat, col, src = 'CARTE', CANARD, 'carte (Natural Earth, MAP-0001/0003/0008)'
    elif isinstance(v, str):
        st = m.REG[v]['statut']; etat = 'DISPONIBLE' if st == 'VÉRIFIÉ' else 'À VÉRIFIER'
        col = VERT if st == 'VÉRIFIÉ' else SAFRAN; src = f"{v} · {m.REG[v]['auteur'][:28]}"
    elif v: etat, col, src = 'À FOURNIR', CORAIL, f"{v['auteur'][:30]} · {v['licence'][:22]}"
    else: etat, col, src = 'SANS SOLUTION', NOIR, k
    narr = ' '.join(' '.join(s['lines']) for s in m.film.st.subs if s['t0'] < b - 0.2 and s['t1'] > a + 0.2) or '(titre / fiche)'
    d.rectangle((x, y + TH, x + TW, y + TH + 30), fill=col)
    d.text((x + 6, y + TH + 4), f'{i + 1:02d} · {a:5.1f} s · {etat}', font=F(19, 600), fill=BLANC)
    yy = y + TH + 36
    for l in textwrap.wrap(src, 34)[:2]: d.text((x + 2, yy), l, font=F(17, 500), fill=NOIR); yy += 21
    for l in textwrap.wrap('« ' + narr + ' »', 36)[:7]: d.text((x + 2, yy), l, font=F(16, 400), fill=GRIS); yy += 19
pl.save(f'{m.OUT}/planche_icono.jpg', quality=88); print(f'{m.OUT}/planche_icono.jpg', len(P), 'plans')
