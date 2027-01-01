"""Contrôle des cadrages plein écran et des mouvements de caméra (règle du 12/12/2026, Guidelines V1.16 § 8.2, § 9.1, § 10, § 14 ; charte § 10).

Usage : python3 atelier/outils/cadrages.py atelier/films/<slug>     (code 0 = conforme, 1 = défaut à corriger)

Pour chaque plan d'image plein écran (charte.Photo) d'un film à structure DA (film.py, da/charte.py), rend l'image
SANS surimpression au début, au milieu et à la fin du mouvement (p = 0, 0,5, 1) et vérifie que les limites du
document restent hors champ : aucune bande de papier, de marge de scan, de cadre ou de bord d'image sur les quatre
côtés de l'écran. Détecte une bande uniforme (écart-type faible) collée à un bord et nettement différente de
l'intérieur de l'image, ou une bande claire uniforme (papier).

Relève aussi chaque mouvement : zoom (centre fixe), panoramique latéral, plan fixe. Un panoramique latéral n'est
admis que s'il est déclaré utile à la compréhension ou à la découverte de l'image : `travellings.json` du film,
{ "<clé ou id de ressource>": "raison" }. Un panoramique non déclaré est un défaut.
Vérifie aussi que chaque zoom est un zoom AVANT et LENT (charte § 10) : au plus +3,5 % par seconde et +15 % sur le plan,
pour les images plein écran comme pour les documents (charte.Document, zoom ≤ 1,05).
Les documents (charte.Document) sont présentés entiers sur fond uni : leurs marges ne sont pas des défauts.
Exceptions (décision écrite de l'éditeur, 01/01/2027, Michel-Ange) : un fond clair qui fait partie de l'image (ciel, fond
de studio) peut être signalé à tort. `exceptions_cadrage.json` du film le déclare : film, identifiant, cadrage exact,
bords et justification. Seule la « bande claire uniforme » est levée, pour ce film, ce cadrage et ces bords ; tout autre
défaut, ou un cadrage modifié, reste bloquant. Jamais d'exception sans accord écrit de l'éditeur.
Planche de contrôle : <film>/controle/cadrages.jpg (début / milieu / fin de chaque plan, défauts encadrés en rouge).
"""
import importlib.util, json, os, sys
import numpy as np
from PIL import Image, ImageDraw

film_dir = os.path.abspath(sys.argv[1])
sys.path.insert(0, film_dir); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'da'))
os.chdir(film_dir); sys.argv = ['film.py', 'rien']
import charte

spec = importlib.util.spec_from_file_location('film', os.path.join(film_dir, 'film.py')); film = importlib.util.module_from_spec(spec)
sys.modules['film'] = film
spec.loader.exec_module(film)

trav_path = os.path.join(film_dir, 'travellings.json')
TRAV = json.load(open(trav_path)) if os.path.exists(trav_path) else {}

exc_path = os.path.join(film_dir, 'exceptions_cadrage.json')
EXC = json.load(open(exc_path)) if os.path.exists(exc_path) else {}
if EXC and EXC.get('film') != os.path.basename(film_dir):
    print(f"exceptions_cadrage.json ignoré : déclaré pour « {EXC.get('film')} »"); EXC = {}
LEVES = {}
def exception(rid, ph, cote, txt):
    """Exception déclarée par l'éditeur pour ce bord de ce cadrage précis, ou None."""
    if not txt.startswith('bande claire uniforme'): return None
    cad = [list(ph.c0), ph.z0, list(ph.c1), ph.z1, list(ph.zone)]
    for e in EXC.get('exceptions', []):
        if e['ressource'] == rid and e.get('justification') and any(c['cadrage'] == cad and cote in c['bords'] for c in e['cadrages']):
            return e
    return None

def photos(fn, prof=0, cls=None):
    """Instances de charte.Photo (ou cls) tenues par la fonction de plan (fermetures, sur deux niveaux)."""
    cls = cls or charte.Photo; out = []
    for c in (getattr(fn, '__closure__', None) or ()):
        try: v = c.cell_contents
        except ValueError: continue
        if isinstance(v, cls): out.append(v)
        elif callable(v) and prof < 2: out += photos(v, prof + 1, cls)
    return out

VMAX, ZMAX = 0.035, 1.15     # zoom lent : +3,5 % par seconde au plus, +15 % au plus sur un plan
def vitesse(t0, t1, z0, z1, cle, rid, quoi):
    d = []
    if z1 < z0 - 1e-6: d.append(f'{t0:7.2f}  {cle} ({rid}) : zoom arrière ({quoi} {z0} → {z1}) : seul le zoom avant est admis')
    r = max(z0, z1) / min(z0, z1)
    if (r - 1) / max(t1 - t0, 0.1) > VMAX + 1e-9 or r > ZMAX + 1e-9:
        d.append(f'{t0:7.2f}  {cle} ({rid}) : zoom trop rapide ({quoi} {z0} → {z1} en {t1 - t0:.1f} s ; '
                 f'au plus +{VMAX:.1%} par seconde et +{ZMAX - 1:.0%} par plan)')
    return d

BANDE, INT = 6, (14, 44)
def bords(fr):
    """Défauts de bord d'une image 1080 × 1920 rendue : liste de (côté, description)."""
    g = np.asarray(fr.convert('L'), np.float32); d = []
    cotes = {'haut': (g[:BANDE, :], g[INT[0]:INT[1], :]), 'bas': (g[-BANDE:, :], g[-INT[1]:-INT[0], :]),
             'gauche': (g[:, :BANDE], g[:, INT[0]:INT[1]]), 'droite': (g[:, -BANDE:], g[:, -INT[1]:-INT[0]])}
    for cote, (b, i) in cotes.items():
        # profil le long du bord : moyenne par ligne (haut/bas) ou par colonne (gauche/droite)
        prof = b.mean(axis=0) if cote in ('haut', 'bas') else b.mean(axis=1)
        sd, m, mi = float(prof.std()), float(b.mean()), float(i.mean())
        if m > 200 and sd < 16: d.append((cote, f'bande claire uniforme (lum. {m:.0f}, écart {sd:.0f})'))
        elif sd < 10 and abs(m - mi) > 45: d.append((cote, f'limite du document (bord {m:.0f} / intérieur {mi:.0f})'))
    return d

def nom(fn):
    k = getattr(fn, 'cle', '?')
    return k, (film.IMG.get(k, k) if hasattr(film, 'IMG') else k)

plans = sorted(film.film.plans, key=lambda s: s[0])
defauts, pans, lignes, vignettes = [], [], [], []
for t0, t1, fn, _ in plans:
    dcs = photos(fn, cls=charte.Document)
    if dcs:
        cle, rid = nom(fn); defauts += vitesse(t0, t1, dcs[0].z0, dcs[0].z1, cle, rid, 'document')
    ph = photos(fn)
    if not ph: continue
    ph = ph[0]; cle, rid = nom(fn)
    defauts += vitesse(t0, t1, ph.z0, ph.z1, cle, rid, 'plein écran')
    pan = abs(ph.c0[0] - ph.c1[0]) > 1e-6; vert = abs(ph.c0[1] - ph.c1[1]) > 1e-6
    zoom = abs(ph.z0 - ph.z1) > 1e-6
    mvt = ('panoramique latéral' if pan else 'zoom' if zoom else 'fixe') + (' + glissement vertical' if vert else '')
    if pan:
        just = TRAV.get(cle) or TRAV.get(rid)
        pans.append((t0, cle, rid, just))
        if not just: defauts.append(f'{t0:7.2f}  {cle} ({rid}) : panoramique latéral non déclaré dans travellings.json')
    ims = []
    for p in (0.0, 0.5, 1.0):
        fr = ph.frame(p).convert('RGB'); d = []
        for cote, txt in bords(fr):
            e = exception(rid, ph, cote, txt)
            if e: LEVES.setdefault((cle, rid, e['justification']), []).append(cote)
            else: d.append((cote, txt))
        for cote, txt in d: defauts.append(f'{t0:7.2f}  {cle} ({rid}) p={p:.1f} : {cote} — {txt}')
        v = fr.resize((180, 320)); dr = ImageDraw.Draw(v)
        for cote, _ in d:
            r = {'haut': (0, 0, 179, 6), 'bas': (0, 313, 179, 319), 'gauche': (0, 0, 6, 319), 'droite': (173, 0, 179, 319)}[cote]
            dr.rectangle(r, outline=(230, 30, 30), width=3)
        ims.append(v)
    vignettes.append((t0, cle, ims))
    lignes.append(f'{t0:7.2f}–{t1:7.2f}  {cle:<14} {rid:<10} {mvt:<22} c0={ph.c0} z0={ph.z0} → c1={ph.c1} z1={ph.z1}')

print('Mouvements des plans plein écran :'); print('\n'.join(lignes))
print(f'\n{len(lignes)} plan(s) plein écran, {len(pans)} panoramique(s) latéral(aux) :')
for t0, cle, rid, just in pans: print(f'  {t0:7.2f}  {cle} ({rid}) — {just or "NON DÉCLARÉ"}')
os.makedirs(os.path.join(film_dir, 'controle'), exist_ok=True)
n = len(vignettes); col = 4; rows = (n + col - 1) // col
pl = Image.new('RGB', (col * 570, rows * 350), (255, 255, 255)); dr = ImageDraw.Draw(pl)
for i, (t0, cle, ims) in enumerate(vignettes):
    x, y = (i % col) * 570, (i // col) * 350
    for j, v in enumerate(ims): pl.paste(v, (x + j * 185, y + 22))
    dr.text((x + 2, y + 4), f'{t0:.1f} s  {cle}', fill=(0, 0, 0))
pl.save(os.path.join(film_dir, 'controle', 'cadrages.jpg'), quality=85)
for (cle, rid, just), c in LEVES.items():
    print(f"EXCEPTION DE L'ÉDITEUR ({EXC['decision']}) : {cle} ({rid}), {len(c)} signalement(s), bords {', '.join(sorted(set(c)))} — {just}")
if defauts:
    print(f'\n{len(defauts)} défaut(s) de cadrage :'); print('\n'.join(defauts)); print('NON CONFORME'); sys.exit(1)
print('\nCadrages : limites des documents hors champ du début à la fin de chaque mouvement, zooms avant lents, '
      'panoramiques justifiés — CONFORME')
print(f'Contrôle visuel à faire : {os.path.join(film_dir, "controle", "cadrages.jpg")} (début / milieu / fin de chaque plan : '
      'visages, sujet principal identifiable, marges des documents)')
