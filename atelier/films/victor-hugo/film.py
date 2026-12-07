"""Victor Hugo — L'écrivain qui défia le pouvoir (charte DIRECTION_ARTISTIQUE.md, Guidelines V1.12).

Structure de code reprise de films/napoleon-da (outils de plan, documents, rendu), découpage propre au sujet.
Voix Vivienne (une requête, 07/12/2026), minutage mot à mot minutage_vivienne.json (issu de vo/timing.json et des
respirations SCENE_GAP de script.py) ; musique originale score.py ; mixage mix.py de l'atelier.

  python3 film.py info                 plans et sous-titres
  python3 film.py images t1 t2 ...     images de contrôle (dossier $VH_OUT)
  python3 film.py planche              planche contact (début / milieu / fin de chaque plan)
  python3 film.py usage | vignette     relevés pour controle.py ; vignette indépendante
  python3 film.py video                rendu complet (1080p + 720p)
"""
import csv, json, math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'da'))
from charte import *
from PIL import Image, ImageDraw
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))

BIB = os.environ.get('CW_BIB', os.path.join(ICI, '..', '..', '..', '..', 'culture-scroll-bibliotheque'))
MAG = os.environ.get('CW_MAG', os.path.join(BIB, '..', 'culture-scroll-bibliotheque-fichiers-1'))
OUT = os.environ.get('VH_OUT', '/home/claude/films/victor-hugo/out')
AUDIO = os.environ.get('VH_AUDIO', '/home/claude/films/victor-hugo/mix.wav')
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ ressources (registre, statut VÉRIFIÉ exigé)
REG = {r['id']: r for r in csv.DictReader(open(os.path.join(BIB, 'registre.csv'), encoding='utf-8'))}
USED = {}
def R(rid):
    r = REG[rid]
    if r['statut'] != 'VÉRIFIÉ': raise SystemExit(f'{rid} n’est pas VÉRIFIÉ ({r["statut"]})')
    if r['fichier']: p = os.path.join(MAG, r['fichier'].split(':', 1)[1])
    else: p = os.path.join('/home/claude', r['fichier_original'])   # fonds Natural Earth régénérés par setup.sh
    USED[rid] = p
    return p
from ressources import IMG
def img(k): return R(IMG[k])

MIN = json.load(open(os.path.join(ICI, 'minutage_vivienne.json')))
DUREE = json.load(open(os.path.join(ICI, 'audio_vivienne.json')))['duree']
film = Film(MIN, DUREE)
wt, S, E = film.wt, film.debut, film.fin

# ------------------------------------------------------------------ outils de plan
def photo(key, c0, z0, c1=None, z1=None, sur=None, grad=False):
    ph = cached(('ph', key, c0, z0, c1, z1), lambda: Photo(img(key), c0, z0, c1, z1))
    def fn(t, ts, te):
        fr = ph.frame(clamp((t - ts) / (te - ts)))
        if grad: fr.alpha_composite(degrade_bas())
        if sur: sur(fr, t)
        return fr
    fn.cle = key
    fn.agr = lambda: ph.b * max(ph.z0, ph.z1)
    return fn

def doc(t0, t1, key, sur=None, **k):
    """Document historique (charte : Document) : page entière, fond clair, textes noirs (plan fond_blanc)."""
    dc = cached(('doc', key, tuple(sorted(k.items()))), lambda: Document(img(key), **k))
    def fn(t, ts, te):
        fr = dc.frame(clamp((t - ts) / (te - ts)))
        if sur: sur(fr, t)
        return fr
    fn.cle = key; fn.agr = lambda: 1.0
    film.plan(t0, t1, fn, fond_blanc=True)

def plan(t0, t1, key, c0, z0, c1=None, z1=None, sur=None, grad=False):
    film.plan(t0, t1, photo(key, c0, z0, c1, z1, sur, grad))

def D(txt, mot, scene, legende=None, mot_leg=None, occ=1, **k):
    t0 = wt(scene, mot, occ) - 0.10
    tl = wt(scene, mot_leg) if mot_leg else None
    return lambda fr, t: date(fr, t, t0, txt, legende, tl, **k)

def ET(titre, sous, scene, mot, fin, occ=1, **k):
    t0 = wt(scene, mot, occ) - 0.05
    return lambda fr, t: etiquette(fr, t, t0, fin, titre, sous, **k)

# ------------------------------------------------------------------ carte de l'exil
def exil():
    """« Menacé d'arrestation, il doit quitter la France. Son exil durera 19 ans, principalement sur les îles de
    Jersey et de Guernesey. » Objectif pédagogique : situer les deux îles, tout près des côtes françaises, par rapport
    à Paris. Aucun itinéraire tracé (Hugo passe d'abord par Bruxelles : un trait Paris → Jersey serait inexact).
    Paris, Jersey et Guernesey restent dans l'écran pendant toute l'animation."""
    C = Carte(-0.1, 49.3, 128, yc=900)
    def calques():
        R(IMG['terres'])
        return C.reduire(C.fond())
    def fn(t, ts, te):
        M = cached('exil', calques)
        fr = Image.fromarray(M.astype(np.uint8)).convert('RGBA')
        z = 1.0 + 0.025 * clamp((t - ts) / (te - ts)); x, y = C.P(-2.35, 49.33)
        fr = fr.transform((W, H), Image.EXTENT, (x - x / z, y - y / z, x - x / z + W / z, y - y / z + H / z), Image.BICUBIC).convert('RGBA')
        X = lambda v: x + (v - x) * z; Y = lambda v: y + (v - y) * z
        px, py = C.P(2.35, 48.86); carte_point(fr, X(px), Y(py), 'Paris', 'dessous', fade(t, ts + 0.2, 0.4))
        for nom, lon, lat, mot, cote in (('Jersey', -2.13, 49.21, 'Jersey', 'dessous'), ('Guernesey', -2.59, 49.46, 'Guernesey.', 'gauche')):
            a = fade(t, wt('exil', mot) - 0.05, 0.5); jx, jy = C.P(lon, lat)
            pastille(fr, X(jx), Y(jy), 20 * (0.6 + 0.4 * a), CORAIL, a)
            carte_point(fr, X(jx), Y(jy), nom, cote, a, taille=44)
        date(fr, t, wt('exil', '19') - 0.10, '19 ans', '1851 – 1870', wt('exil', '19') + 0.5, x=150, base=600, sombre=True)
        carte_titre(fr, t, ts + 0.1, 'L’exil')
        return fr
    return fn

# ------------------------------------------------------------------ découpage
from plans import construire
construire(sys.modules[__name__])

# ------------------------------------------------------------------ sous-titres
from sous_titres import CHUNKS
film.st = SousTitres(film, CHUNKS)

# ------------------------------------------------------------------ commandes
def planche(times=None, nom='planche'):
    P = sorted(film.plans, key=lambda s: s[0])
    ts = times or [round(x, 2) for a, b, _, _ in P for x in (a + 0.2, (a + b) / 2, b - 0.2)]
    th = [film.frame(t).resize((216, 384), Image.LANCZOS) for t in ts]
    n = 15; rows = math.ceil(len(th) / n)
    pl = Image.new('RGB', (n * 220, rows * 410), BLANC); d = ImageDraw.Draw(pl)
    for i, (t, im) in enumerate(zip(ts, th)):
        x, y = (i % n) * 220, (i // n) * 410; pl.paste(im, (x, y)); d.text((x + 4, y + 388), f'{t:.1f}', font=F(18, 500), fill=NOIR)
    pl.save(f'{OUT}/{nom}.jpg', quality=88); print(f'{OUT}/{nom}.jpg', len(ts))

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'info':
        P = sorted(film.plans, key=lambda s: s[0])
        for a, b, fn, bl in P:
            print(f'{a:7.2f} {b:7.2f} {b - a:5.2f} {getattr(fn, "cle", "-"):24s} agr={fn.agr() if hasattr(fn, "agr") else 0:.2f}')
        for (a, b, _, _), (c, d, _, _) in zip(P, P[1:]):
            if abs(b - c) > 0.01: print('TROU/CHEVAUCHEMENT', b, c)
        d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
        for s in film.st.subs:
            wmax = max(d0.textlength(l, font=F(SUB_SIZE, SUB_WGHT)) for l in s['lines'])
            alerte = ('  << LARGE' if wmax > 958 else '') + ('  << COURT' if s['t1'] - s['t0'] < 0.97 else '')
            print(f"  {s['t0']:7.2f} {s['t1']:7.2f} {wmax:4.0f} {' / '.join(s['lines'])}{alerte}")
    elif cmd == 'images':
        for t in map(float, sys.argv[2:]): film.frame(t).save(f'{OUT}/f_{t:07.2f}.png'); print(f'{OUT}/f_{t:07.2f}.png')
    elif cmd == 'planche':
        planche()
    elif cmd == 'video':
        film.rendre(f'{OUT}/victor_hugo', AUDIO, OUT)
    elif cmd in ('usage', 'vignette'):
        # Relevé pour controle.py (même format que render.py) : fichiers chargés (empreintes), textes affichés, plans.
        import hashlib
        from PIL import ImageDraw as _ID
        TXT = set(); _txt = _ID.ImageDraw.text
        def _rec(self, xy, text, *a, **k):
            if isinstance(text, str) and text.strip(): TXT.add(text)
            return _txt(self, xy, text, *a, **k)
        _ID.ImageDraw.text = _rec
        _fiche = fiche
        def _fiche_rec(t, *a, **k):
            TXT.add(' '.join(k.get('titre', ('Ce qu’il faut', 'retenir')))); return _fiche(t, *a, **k)
        globals()['fiche'] = _fiche_rec
        if cmd == 'usage':
            for t in np.arange(0, DUREE, 0.25): film.frame(float(t))
            nom = 'usage.json'
        else:
            # vignette indépendante (Guidelines § 7, charte § 13) : composition de l'écran d'ouverture, sans sous-titre
            fr = photo('portrait_morot', (0.5, 0.48), 1.10, grad=True)(0, 0, 1)
            ouverture(fr, 10.0, 0.0, 'Victor Hugo', 'L’écrivain qui défia le pouvoir')
            fr.convert('RGB').save(f'{OUT}/vignette.jpg', quality=92)
            nom = 'vignette.usage.json'
        REGT = {r['sha256']: r for r in REG.values()}
        def kind(p, h):
            return 'carte' if REGT.get(h, {}).get('categorie', '') == 'carte' else 'visuel'
        chemins = sorted(set(USED.values())) if cmd == 'usage' else [R(IMG['portrait_morot'])]
        res = [dict(chemin=p, sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest()) for p in chemins]
        for x in res: x['type'] = kind(x['chemin'], x['sha256'])
        res.append(dict(chemin=POLICE, sha256=hashlib.sha256(open(POLICE, 'rb').read()).hexdigest(), type='police'))
        u = {'ressources': res, 'textes': sorted(TXT)}
        if cmd == 'usage':
            P = sorted(film.plans, key=lambda s: s[0])
            def scene(t): return max((k for k in MIN if MIN[k]['debut'] <= t + 0.3), key=lambda k: MIN[k]['debut'], default='intro')
            u['plans'] = [dict(image=os.path.basename(R(IMG[fn.cle])), t0=round(a, 2), t1=round(b, 2), scene=scene(a), credit=None)
                          for a, b, fn, _ in P if getattr(fn, 'cle', None)]
        json.dump(u, open(f'{OUT}/{nom}', 'w'), ensure_ascii=False, indent=0)
        print(nom, len(res), 'ressources,', len(TXT), 'textes')
