"""Planche de faisabilité iconographique (avant toute synthèse) : début et fin de chaque plan du découpage envisagé,
rendus avec la charte (Photo, Document, Carte, ouverture, date, étiquette, fiche), passage de la narration, ressource,
statut au registre et facteur d'agrandissement (> 1 = image source agrandie). python3 planche_faisabilite.py <sortie.jpg>"""
import csv, os, sys, textwrap
sys.path.insert(0, '/home/claude/atelier/da'); sys.path.insert(0, '/home/claude/atelier')
from charte import *
from PIL import Image, ImageDraw
import decoupage, ressources, biblio
REG = {r['id']: r for r in csv.DictReader(open(biblio.REG))}
def chemin(k): return biblio.chemin_fichier(REG[ressources.IMG[k]])
VERT = (40, 140, 70)

def carte_exil(p):
    C = Carte(-0.1, 49.3, 128, yc=900)
    fr = Image.fromarray(cached('exil', lambda: C.reduire(C.fond())).astype(np.uint8)).convert('RGBA')
    pa = C.P(2.35, 48.86); je = C.P(-2.13, 49.21); gu = C.P(-2.59, 49.46)
    d = ImageDraw.Draw(fr)
    if p > 0: d.line([pa, (pa[0] + (je[0] - pa[0]) * min(1, p * 1.6), pa[1] + (je[1] - pa[1]) * min(1, p * 1.6))], fill=NOIR, width=6)
    carte_point(fr, *pa, 'Paris', 'dessous')
    carte_point(fr, *je, 'Jersey', 'dessous', a=1 if p > 0.4 else 0)
    carte_point(fr, *gu, 'Guernesey', 'dessus' if False else 'gauche', a=1 if p > 0.7 else 0)
    carte_titre(fr, 5, 0, 'L’exil')
    return fr

def surimp(fr, s, fin):
    t = 5.0 if fin else 0.0
    if s.startswith('OUVERTURE') and fin:
        fr.alpha_composite(degrade_bas()); ouverture(fr, 10.0, 0.0, 'Victor Hugo', 'L’écrivain qui défia le pouvoir')
    elif s.startswith('date') and fin:
        txt = s.split()[1].strip(','); leg = s.split('« ')[1].split(' »')[0] if '«' in s else None
        if 'sous la page' in s: date(fr, t, 0, txt, None, None, base=1300, sombre=True)
        else: date(fr, t, 0, txt, leg, 0.5, sombre='noire' in s)
    elif s.startswith('étiquette') and fin:
        etiquette(fr, t, 0, 99, s.split('« ')[1].split(' »')[0])

def rendu(v, s, p):
    if v[0] == 'photo':
        _, k, c0, z0, c1, z1 = v; ph = cached(('ph', k, c0, z0, c1, z1), lambda: Photo(chemin(k), c0, z0, c1, z1))
        fr = ph.frame(p); agr = ph.b * max(z0, z1)
    elif v[0] == 'doc':
        _, k, kw = v; dc = cached(('dc', k), lambda: Document(chemin(k), **kw)); fr = dc.frame(p)
        im = Image.open(chemin(k)); agr = dc.rect[3] / im.height * 1.04
    elif v[0] == 'carte': fr, agr, k = carte_exil(p), None, None
    else:
        fr = fiche(20 if p else 0.2, 0, 'Victor Hugo', '1802 – 1885', 0.5, 0.8,
                   [('Un écrivain majeur', 'Chef de file du romantisme.', '', 1.0),
                    ('Des œuvres universelles', 'Notre-Dame de Paris, Les Misérables,', 'Les Contemplations.', 1.5),
                    ('Un homme engagé', 'Contre la misère et la peine de mort.', 'Pour les libertés.', 2.0),
                    ('Un opposant politique', '19 ans d’exil après le coup d’État', 'de Louis-Napoléon Bonaparte.', 2.5)],
                   frise=False, y0=820, pas=262); agr = None
    if v[0] in ('photo', 'doc'): surimp(fr, s, p > 0.5)
    return fr.convert('RGB'), agr

FW, FH, GAP, CAP, N = 200, 356, 6, 250, 5
TW = 2 * FW + GAP; P = decoupage.PLANS; rows = (len(P) + N - 1) // N
pl = Image.new('RGB', (N * (TW + 24) + 24, 96 + rows * (FH + CAP)), BLANC); d = ImageDraw.Draw(pl)
d.text((24, 22), 'Victor Hugo — L’écrivain qui défia le pouvoir · faisabilité iconographique (début et fin de chaque plan, ordre narratif)', font=F(32, 620), fill=NOIR)
for i, (sc, narr, v, s) in enumerate(P):
    x, y = 24 + (i % N) * (TW + 24), 86 + (i // N) * (FH + CAP)
    agr = None
    for j, p in enumerate((0.0, 1.0)):
        fr, agr = rendu(v, s, p); pl.paste(fr.resize((FW, FH), Image.LANCZOS), (x + j * (FW + GAP), y))
    if v[0] == 'fiche': etat, col, src = 'FICHE', CANARD, 'fiche « Ce qu’il faut retenir »'
    elif v[0] == 'carte': etat, col, src = 'CARTE', CANARD, 'carte originale (Natural Earth, MAP-0001)'
    else:
        rid = ressources.IMG[v[1]]; r = REG[rid]; etat = 'VÉRIFIÉ' if r['statut'] == 'VÉRIFIÉ' else r['statut']
        col = VERT if etat == 'VÉRIFIÉ' else SAFRAN; src = f"{rid} · {r['auteur'].split(' ;')[0][:34]} · {r['date_oeuvre'][:14]}"
    if agr and agr > 1.05: etat += f' · ×{agr:.1f}'
    if agr and agr > 1.5: col = CORAIL
    if 'NON RÉSOLU' in s or 'À DÉCIDER' in s: col = CORAIL if col == VERT else col
    d.rectangle((x, y + FH, x + TW, y + FH + 30), fill=col)
    d.text((x + 6, y + FH + 4), f'{i + 1:02d} · {sc} · {etat}', font=F(18, 600), fill=BLANC)
    yy = y + FH + 36
    for l in textwrap.wrap(src, 48)[:2]: d.text((x + 2, yy), l, font=F(16, 520), fill=NOIR); yy += 20
    for l in textwrap.wrap('▸ ' + s, 50)[:2]: d.text((x + 2, yy), l, font=F(15, 560), fill=CORAIL if ('NON' in s or 'DÉCIDER' in s) else CANARD); yy += 19
    for l in textwrap.wrap('« ' + narr + ' »', 52)[:6]: d.text((x + 2, yy), l, font=F(15, 400), fill=GRIS); yy += 19
pl.save(sys.argv[1], quality=86); print(sys.argv[1], len(P), 'plans', pl.size)
