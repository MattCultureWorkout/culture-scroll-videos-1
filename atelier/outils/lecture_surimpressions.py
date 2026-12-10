#!/usr/bin/env python3
"""Contrôle de la durée de lecture effective des surimpressions (charte § 8.2, règle du 07/12/2026).

  python3 outils/lecture_surimpressions.py films/<slug> [seuil_s=2.0]

Pour chaque plan d'un film à structure napoleon-da (film.py + plans.py, charte da/charte.py), relève les étiquettes et
les dates appelées par le plan et calcule leur temps de lecture effectif : de la fin de l'animation d'entrée (étiquette
0,5 s, date 0,6 s) au début de la sortie (0,4 s) ou du fondu de changement de plan (DISS / 2), le premier des deux.
Signale « COURT » sous le seuil (2 s par défaut ; 2,5 s au-delà de 25 caractères).
Contrôle aussi la fiche finale dans son ÉTAT FINAL (dernière image du film) : contenu entre y = 120 et y = 1650
(≥ 270 px libres en bas pour les contrôles du lecteur ; charte § 11).
Contrôle permanent des visages (charte § 8.3, décision de l'éditeur du 10/12/2026) : sur tout plan d'image qui porte une
étiquette, le visage du personnage identifié doit être déclaré (fn.visages : rectangles en fractions de l'image, liste
vide si le plan ne montre aucun personnage identifié ; fn.visage_ecran(t, t0, t1) : rectangles à l'écran) ; toutes les
0,04 s, du début à la fin du mouvement, aucune étiquette, date ni sous-titre ne doit recouvrir un visage déclaré.
Code de sortie 1 si un contrôle échoue."""
import importlib.util, os, sys
film_dir = os.path.abspath(sys.argv[1]); seuil = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
sys.path.insert(0, film_dir); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'da'))
os.chdir(film_dir); sys.argv = ['film.py', 'rien']
import charte
REC = []
GEO = {}
def et(frame, t, t0, t1, titre, sous=None, **k):
    REC.append(('étiquette', titre + (' / ' + sous if sous else ''), t0, t1, 0.5, 0.4))
    GEO[REC[-1]] = charte.rect_etiquette(titre, sous, **k)
def dt(frame, t, t0, txt, legende=None, t_leg=None, t1=None, **k):
    REC.append(('date', txt + (' / ' + legende if legende else ''), t0, t1, 0.6, 0.4))
    GEO[REC[-1]] = charte.rect_date(txt, legende=legende, **k)
spec = importlib.util.spec_from_file_location('film', os.path.join(film_dir, 'film.py')); film = importlib.util.module_from_spec(spec)
sys.modules['film'] = film
spec.loader.exec_module(film)
film.etiquette, film.date = et, dt
court = 0; visages = 0; PAR_PLAN = []
for a, b, fn, _ in sorted(film.film.plans, key=lambda s: s[0]):
    REC.clear()
    try: fn(a + 0.01, a, b)
    except Exception: pass
    PAR_PLAN.append((a, b, fn, [(r, GEO.get(r)) for r in set(REC)]))
    for kind, txt, t0, t1, ent, sor in sorted(set(REC)):
        d = min(t1 - sor if t1 else 9e9, b - charte.DISS / 2) - max(t0 + ent, a + charte.DISS / 2)
        lim = seuil + 0.5 if len(txt.replace(' / ', '')) > 25 else seuil
        court += d < lim
        print(f"{a:7.2f}  {kind:9s} {d:5.2f} s {'<< COURT' if d < lim else '        '} {txt}")
print(f'{court} surimpression(s) sous le seuil de lecture')
def inter(p, q): return p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]
st = film.film.st
for a, b, fn, recs in PAR_PLAN:
    etiq = [r for r, _ in recs if r[0] == 'étiquette']
    if not hasattr(fn, 'visages'):
        if etiq:
            visages += 1
            print(f"{a:7.2f}  VISAGE NON DÉCLARÉ ({getattr(fn, 'cle', '-')}) : plan étiqueté « {etiq[0][1]} » sans fn.visages")
        continue
    if not fn.visages: continue
    vus = set()
    for t in [a + i * 0.04 for i in range(int((b - a) / 0.04) + 1)]:
        faces = fn.visage_ecran(t, a, b)
        actifs = [(r[0] + ' « ' + r[1] + ' »', g) for r, g in recs if g and r[2] <= t <= (r[3] if r[3] else b)]
        if st:
            actifs += [('sous-titre « ' + ' / '.join(s['lines']) + ' »', st.boite(i)) for i, s in enumerate(st.subs) if s['t0'] <= t <= s['t1']]
        for nom, g in actifs:
            if any(inter(f, g) for f in faces) and nom not in vus:
                vus.add(nom); visages += 1
                print(f"{t:7.2f}  VISAGE MASQUÉ ({getattr(fn, 'cle', '-')}) par {nom}")
print(f'{visages} défaut(s) de visage (déclaration ou recouvrement)')
import numpy as np
fin = np.asarray(film.film.frame(film.DUREE - 0.05).convert('L'))
lignes = np.where((fin < 200).any(1))[0]
fiche_ok = len(lignes) == 0 or (lignes.min() >= 120 and lignes.max() <= 1650)
print(f"fiche finale (état final) : contenu de y = {lignes.min() if len(lignes) else '-'} à y = {lignes.max() if len(lignes) else '-'}"
      f" — {'conforme' if fiche_ok else 'HORS ZONE DE SÉCURITÉ (120 ≤ y ≤ 1650)'}")
sys.exit(1 if court or visages or not fiche_ok else 0)
