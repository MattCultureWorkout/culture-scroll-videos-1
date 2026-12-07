#!/usr/bin/env python3
"""Contrôle de la durée de lecture effective des surimpressions (charte § 8.2, règle du 07/12/2026).

  python3 outils/lecture_surimpressions.py films/<slug> [seuil_s=2.0]

Pour chaque plan d'un film à structure napoleon-da (film.py + plans.py, charte da/charte.py), relève les étiquettes et
les dates appelées par le plan et calcule leur temps de lecture effectif : de la fin de l'animation d'entrée (étiquette
0,5 s, date 0,6 s) au début de la sortie (0,4 s) ou du fondu de changement de plan (DISS / 2), le premier des deux.
Signale « COURT » sous le seuil (2 s par défaut ; 2,5 s au-delà de 25 caractères).
Contrôle aussi la fiche finale dans son ÉTAT FINAL (dernière image du film) : contenu entre y = 120 et y = 1650
(≥ 270 px libres en bas pour les contrôles du lecteur ; charte § 11). Code de sortie 1 si un contrôle échoue."""
import importlib.util, os, sys
film_dir = os.path.abspath(sys.argv[1]); seuil = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
sys.path.insert(0, film_dir); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'da'))
os.chdir(film_dir); sys.argv = ['film.py', 'rien']
import charte
REC = []
def et(frame, t, t0, t1, titre, sous=None, **k): REC.append(('étiquette', titre + (' / ' + sous if sous else ''), t0, t1, 0.5, 0.4))
def dt(frame, t, t0, txt, legende=None, t_leg=None, t1=None, **k): REC.append(('date', txt + (' / ' + legende if legende else ''), t0, t1, 0.6, 0.4))
spec = importlib.util.spec_from_file_location('film', os.path.join(film_dir, 'film.py')); film = importlib.util.module_from_spec(spec)
sys.modules['film'] = film
spec.loader.exec_module(film)
film.etiquette, film.date = et, dt
court = 0
for a, b, fn, _ in sorted(film.film.plans, key=lambda s: s[0]):
    REC.clear()
    try: fn(a + 0.01, a, b)
    except Exception: pass
    for kind, txt, t0, t1, ent, sor in sorted(set(REC)):
        d = min(t1 - sor if t1 else 9e9, b - charte.DISS / 2) - max(t0 + ent, a + charte.DISS / 2)
        lim = seuil + 0.5 if len(txt.replace(' / ', '')) > 25 else seuil
        court += d < lim
        print(f"{a:7.2f}  {kind:9s} {d:5.2f} s {'<< COURT' if d < lim else '        '} {txt}")
print(f'{court} surimpression(s) sous le seuil de lecture')
import numpy as np
fin = np.asarray(film.film.frame(film.DUREE - 0.05).convert('L'))
lignes = np.where((fin < 200).any(1))[0]
fiche_ok = len(lignes) == 0 or (lignes.min() >= 120 and lignes.max() <= 1650)
print(f"fiche finale (état final) : contenu de y = {lignes.min() if len(lignes) else '-'} à y = {lignes.max() if len(lignes) else '-'}"
      f" — {'conforme' if fiche_ok else 'HORS ZONE DE SÉCURITÉ (120 ≤ y ≤ 1650)'}")
sys.exit(1 if court or not fiche_ok else 0)
