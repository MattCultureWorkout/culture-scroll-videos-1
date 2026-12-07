"""Napoléon — refonte dans l'identité audiovisuelle validée le 07/12/2026 (charte DIRECTION_ARTISTIQUE.md).

Script, voix et musique : ceux de la vidéo publiée (videos/napoleon.mp4 du dépôt culture-scroll), conservés à la
demande de l'éditeur ; la bande-son est reprise telle quelle (aucune synthèse, aucune requête Azure).
Minutage mot à mot : voix Vivienne (minutage_vivienne.json, issu de vo/timing.json) ; ancienne voix publiée : NAP_VOIX=publie.

  python3 film.py info                 plans et sous-titres
  python3 film.py images t1 t2 ...     images de contrôle (dossier $NAP_OUT)
  python3 film.py planche              planche contact (début / milieu / fin de chaque plan)
  python3 film.py manifeste            ressources utilisées (registre) → manifeste.json
  python3 film.py video                rendu complet (1080p + 720p)
"""
import csv, json, math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'da'))
from charte import *
from PIL import Image, ImageDraw
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))     # (charte.py définit aussi ICI)

BIB = os.environ.get('CW_BIB', os.path.join(ICI, '..', '..', '..', '..', 'culture-scroll-bibliotheque'))
MAG = os.environ.get('CW_MAG', os.path.join(BIB, '..', 'culture-scroll-bibliotheque-fichiers-1'))
OUT = os.environ.get('NAP_OUT', '/tmp/napoleon-da')
AUDIO = os.environ.get('NAP_AUDIO', os.path.join(ICI, '..', '..', '..', '..', 'culture-scroll', 'videos', 'napoleon.mp4'))
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ ressources (registre, statut VÉRIFIÉ exigé)
REG = {r['id']: r for r in csv.DictReader(open(os.path.join(BIB, 'registre.csv'), encoding='utf-8'))}
USED = {}
ESSAI = os.environ.get('NAP_ESSAI') == '1'          # planche iconographique : ressources À VÉRIFIER tolérées
def R(rid):
    r = REG[rid]
    if r['statut'] != 'VÉRIFIÉ' and not (ESSAI and r['statut'] == 'À VÉRIFIER'):
        raise SystemExit(f'{rid} n’est pas VÉRIFIÉ ({r["statut"]})')
    if r['fichier']: p = os.path.join(MAG, r['fichier'].split(':', 1)[1])
    else: p = os.path.join('/home/claude', r['fichier_original'])   # fonds Natural Earth régénérés par setup.sh
    USED[rid] = p
    return p
from ressources import IMG, CADRE                           # clé → identifiant du registre (ou ressource à fournir)
MANQUE = {}
def carton(k):
    """Carton « À FOURNIR » pour une ressource identifiée mais non récupérée, ou sans solution (rendu interdit)."""
    if not ESSAI: raise SystemExit(f'ressource non disponible pour le plan « {k} » : {IMG.get(k)}')
    e = IMG.get(k); MANQUE[k] = e
    p = f'{OUT}/carton_{k}.png'
    if not os.path.exists(p):
        im = Image.new('RGB', (W, H), (200, 200, 200)); d = ImageDraw.Draw(im)
        d.text((70, 700), 'À FOURNIR' if e else 'SANS SOLUTION', font=F(90, 640), fill=NOIR)
        import textwrap
        txt = (e['titre'] + '  —  ' + e['auteur']) if e else k
        for i, l in enumerate(textwrap.wrap(txt, 30)[:8]): d.text((70, 860 + i * 62), l, font=F(48, 450), fill=NOIR)
        im.save(p)
    return p
def img(k):
    v = IMG.get(k)
    return R(v) if isinstance(v, str) else carton(k)

VOIX = os.environ.get('NAP_VOIX', 'vivienne')       # 'vivienne' (refonte, 07/12/2026) ou 'publie' (voix Piper de la vidéo publiée)
if VOIX == 'vivienne':
    MIN = json.load(open(os.path.join(ICI, 'minutage_vivienne.json')))
    DUREE = json.load(open(os.path.join(ICI, 'audio_vivienne.json')))['duree']
    AUDIO = os.environ.get('NAP_AUDIO', '/home/claude/work/napoleon-da/mix.wav')
else:
    MIN = json.load(open(os.path.join(ICI, 'minutage_publie.json')))
    DUREE = 182.88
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
    fn.agr = lambda: ph.b * max(ph.z0, ph.z1)      # > 1 : image agrandie (contrôle de qualité de la planche)
    return fn

def doc(t0, t1, key, sur=None, **k):
    """Plan de document historique (charte : Document) : page entière ou partie haute pleine largeur, fond clair,
    textes noirs (plan déclaré fond_blanc)."""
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
    """Date : quart d'anneau tracé au mot de la date."""
    t0 = wt(scene, mot, occ) - 0.10
    tl = wt(scene, mot_leg) if mot_leg else None
    return lambda fr, t: date(fr, t, t0, txt, legende, tl, **k)

def ET(titre, sous, scene, mot, fin, occ=1, **k):
    t0 = wt(scene, mot, occ) - 0.05
    return lambda fr, t: etiquette(fr, t, t0, fin, titre, sous, **k)

def both(*fs):
    def f(fr, t):
        for g in fs: g(fr, t)
    return f

# ------------------------------------------------------------------ cartes
EUROPE1812 = os.environ.get('NAP_1812', None)
def carte_fn(build):
    return build

def corse_calques(C):
    def calques():
        R(IMG['terres'])
        base = C.fond()
        cors = [f for f in json.load(open(R(IMG['pays'])))['features'] if f['properties']['name'] == 'France']
        from shapely.geometry import shape, box, mapping
        g = shape(cors[0]['geometry']).intersection(box(8.4, 41.2, 9.7, 43.1))
        M1 = C.aplat(base, [{'geometry': mapping(g)}], CORAIL)
        return C.reduire(base), C.reduire(M1)
    return calques

def corse():
    """« Napoléon Bonaparte naît en 1769 à Ajaccio, en Corse. » La Corse en corail, entre la France et l'Italie."""
    C = Carte(6.2, 44.6, 92, yc=980)
    calques = corse_calques(C)
    def fn(t, ts, te):
        M0, M1 = cached('corse', calques)
        a = fade(t, wt('origines', 'Corse.') - 0.05, 0.6)
        fr = Image.fromarray((M0 + (M1 - M0) * a).astype(np.uint8)).convert('RGBA')
        z = 1.0 + 0.025 * clamp((t - ts) / (te - ts)); x, y = C.P(8.74, 41.92)
        fr = fr.transform((W, H), Image.EXTENT, (x - x / z, y - y / z, x - x / z + W / z, y - y / z + H / z), Image.BICUBIC)
        X = lambda v: x + (v - x) * z; Y = lambda v: y + (v - y) * z
        carte_point(fr, X(x), Y(y), 'Ajaccio', 'gauche', fade(t, wt('origines', 'Ajaccio,') - 0.05, 0.4))
        px, py = C.P(2.35, 48.86); carte_point(fr, X(px), Y(py), 'Paris', 'droite', fade(t, ts + 0.3, 0.4))
        date(fr, t, wt('origines', '1769') - 0.10, '1769', 'Naissance', wt('origines', 'naît') + 0.6, x=150, base=560, sombre=True)
        return fr
    return fn

def continent():
    """« Le jeune Napoléon quitte son île pour suivre une formation militaire sur le continent. » Même carte que la
    naissance : tracé Ajaccio → Brienne (école militaire, 1779-1784)."""
    C = Carte(6.2, 44.6, 92, yc=980)
    def fn(t, ts, te):
        M0, M1 = cached('corse', corse_calques(C))
        fr = Image.fromarray(M1.astype(np.uint8)).convert('RGBA')
        ax, ay = C.P(8.74, 41.92); bx, by = C.P(4.53, 48.39)
        p = ease((t - (wt('origines', 'quitte') - 0.1)) / 1.6)
        if p > 0:
            d = ImageDraw.Draw(fr); d.line([(ax, ay), (ax + (bx - ax) * p, ay + (by - ay) * p)], fill=NOIR, width=7)
        carte_point(fr, ax, ay, 'Ajaccio', 'gauche')
        carte_point(fr, bx, by, 'Brienne', 'droite', fade(t, wt('origines', 'formation') - 0.1, 0.4))
        carte_titre(fr, t, ts + 0.1, 'Vers le continent')
        return fr
    return fn

def europe1812():
    """Carte validée (test animé) : l'Europe en 1812, Empire en corail, États sous influence en safran (MAP-0008)."""
    C = Carte(10.0, 48.6, 27.5, yc=960)
    def calques():
        G = json.load(open(R(IMG['europe1812'])))
        M0 = C.fond(); M1 = C.aplat(M0, [f for f in G['features'] if f['properties']['cls'] == 'empire'], CORAIL)
        M2 = C.aplat(M1, [f for f in G['features'] if f['properties']['cls'] == 'sat'], SAFRAN)
        return C.reduire(M0), C.reduire(M1), C.reduire(M2)
    def fn(t, ts, te):
        M0, M1, M2 = cached('e1812', calques)
        ae = fade(t, wt('conquerant', 'l\'Empire') - 0.05, 0.6); asat = fade(t, wt('conquerant', 'États') - 0.05, 0.6)
        arr = M0 + (M1 - M0) * ae; arr = arr + (M2 - M1) * asat
        im = Image.fromarray(arr.astype(np.uint8))
        z = 1.0 + 0.025 * clamp((t - ts) / (te - ts)); cx, cy = C.P(2.35, 48.86)
        x0 = cx - cx / z; y0 = cy - cy / z
        im = im.transform((W, H), Image.EXTENT, (x0, y0, x0 + W / z, y0 + H / z), Image.BICUBIC).convert('RGBA')
        d = ImageDraw.Draw(im); d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=NOIR)
        put(im, cached('paris', lambda: text_layer('Paris', F(36, 560), NOIR)), cx - 108, cy + 10)
        carte_titre(im, t, ts + 0.1, 'L’Europe en 1812')
        carte_legende(im, [(CORAIL, 'Empire français', ae), (SAFRAN, 'États sous son influence', asat)])
        return im
    return fn

ADV = [(23.9, 54.9), (25.28, 54.69), (30.2, 55.19), (32.05, 54.78), (35.82, 55.52), (37.62, 55.75)]   # Niémen → Moscou
def russie():
    """« En 1812, Napoléon lance une immense campagne militaire contre la Russie. » Itinéraire tracé jusqu'à Moscou.
    Cadrage déterminé par l'objectif pédagogique : départ (Paris), tracé entier et destination (Moscou) restent dans
    l'écran pendant toute l'animation (correction de l'éditeur du 07/12/2026)."""
    C = Carte(20.6, 52.4, 24.5, yc=1000)
    def calques():
        G = json.load(open(R(IMG['europe1812'])))
        M0 = C.fond(); M1 = C.aplat(M0, [f for f in G['features'] if f['properties']['cls'] == 'empire'], CORAIL)
        M1 = C.aplat(M1, [f for f in G['features'] if f['properties']['cls'] == 'sat'], SAFRAN)
        return C.reduire(M1)
    def fn(t, ts, te):
        M = cached('russie', calques)
        fr = Image.fromarray(M.astype(np.uint8)).convert('RGBA')
        d = ImageDraw.Draw(fr)
        pts = [C.P(*p) for p in [(2.35, 48.86), (13.4, 52.5), (21.0, 52.23)] + ADV]
        L = [0] + list(np.cumsum([math.dist(a, b) for a, b in zip(pts, pts[1:])])); tot = L[-1]
        p = ease((t - (wt('chute', 'lance') - 0.1)) / 2.2) * tot
        trace = [pts[0]]
        for a, b, la, lb in zip(pts, pts[1:], L, L[1:]):
            if p >= lb: trace.append(b)
            elif p > la: trace.append((a[0] + (b[0] - a[0]) * (p - la) / (lb - la), a[1] + (b[1] - a[1]) * (p - la) / (lb - la))); break
            else: break
        if len(trace) > 1: d.line(trace, fill=NOIR, width=7, joint='curve')
        px, py = C.P(2.35, 48.86); carte_point(fr, px, py, 'Paris', 'dessous')
        mx, my = C.P(37.62, 55.75); carte_point(fr, mx, my, 'Moscou', 'gauche', fade(t, wt('chute', 'Russie.') - 0.1, 0.4))
        put(fr, cached('ru_lab', lambda: text_layer('Empire russe', F(42, 460), GRIS)), mx - 250, my + 120, fade(t, wt('chute', 'Russie.') - 0.1, 0.4))
        date(fr, t, wt('chute', '1812') - 0.10, '1812', 'Campagne de Russie', wt('chute', 'campagne') , x=150, base=560, sombre=True)
        return fr
    return fn

def sainte_helene():
    """« ... sur l'île de Sainte-Hélène, au milieu de l'océan Atlantique. »"""
    C = Carte(-6.0, 15.0, 19.5, yc=1010)
    def calques():
        return C.reduire(C.fond())
    def fn(t, ts, te):
        M = cached('sth', calques)
        fr = Image.fromarray(M.astype(np.uint8)).convert('RGBA')
        z = 1.0 + 0.025 * clamp((t - ts) / (te - ts)); x, y = C.P(-5.72, -15.94)
        fr = fr.transform((W, H), Image.EXTENT, (x - x / z, y - y / z, x - x / z + W / z, y - y / z + H / z), Image.BICUBIC).convert('RGBA')
        X = lambda v: x + (v - x) * z; Y = lambda v: y + (v - y) * z
        px, py = C.P(2.35, 48.86); carte_point(fr, X(px), Y(py), 'Paris', 'droite', fade(t, ts + 0.2, 0.4))
        a = fade(t, wt('exil', 'Sainte-Hélène,') - 0.05, 0.5)
        pastille(fr, X(x), Y(y), 20 * (0.6 + 0.4 * a), CORAIL, a)
        carte_point(fr, X(x), Y(y), 'Sainte-Hélène', 'droite', a, taille=44)
        b = fade(t, wt('exil', 'Atlantique.') - 0.1, 0.5)
        put(fr, cached('atl', lambda: text_layer('Océan Atlantique', F(44, 400), GRIS)), 90, Y(C.P(-30, 5)[1]), b)
        carte_titre(fr, t, ts + 0.1, 'Sainte-Hélène')
        return fr
    return fn

# ------------------------------------------------------------------ découpage (temps de la bande-son publiée)
from plans import construire
construire(sys.modules[__name__])

# ------------------------------------------------------------------ sous-titres
from sous_titres import CHUNKS
# fin forcée exprimée en (scène, mot, décalage) → temps absolu sur la narration en cours
CHUNKS = [(c[0], c[1], {**c[2], 'fin': wt(*c[2]['fin'][:2]) + c[2]['fin'][2]})
          if len(c) > 2 and isinstance(c[2].get('fin'), tuple) else c for c in CHUNKS]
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
        for a, b, fn, bl in sorted(film.plans, key=lambda s: s[0]): print(f'{a:7.2f} {b:7.2f} {getattr(fn, "__doc__", "")}')
        for s in film.st.subs: print(f"  {s['t0']:7.2f} {s['t1']:7.2f} {' / '.join(s['lines'])}")
    elif cmd == 'images':
        for t in map(float, sys.argv[2:]): film.frame(t).save(f'{OUT}/f_{t:07.2f}.png'); print(f'{OUT}/f_{t:07.2f}.png')
    elif cmd == 'planche':
        planche()
    elif cmd == 'manifeste':
        for t in np.arange(0, DUREE, 0.5): film.frame(float(t))
        import hashlib
        man = {k: dict(chemin=p, sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest()) for k, p in sorted(USED.items())}
        json.dump(man, open(os.path.join(ICI, 'manifeste.json'), 'w'), ensure_ascii=False, indent=1); print(len(man), 'ressources')
    elif cmd == 'video':
        film.rendre(f'{OUT}/napoleon_da', AUDIO, OUT)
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
        def _fiche_rec(t, *a, **k):       # titre de la fiche dessiné sur deux lignes : relevé aussi d'un seul tenant
            TXT.add(' '.join(k.get('titre', ('Ce qu’il faut', 'retenir')))); return _fiche(t, *a, **k)
        globals()['fiche'] = _fiche_rec
        if cmd == 'usage':
            for t in np.arange(0, DUREE, 0.25): film.frame(float(t))
            nom = 'usage.json'
        else:
            # vignette indépendante (Guidelines § 7, charte § 13) : composition de l'écran d'ouverture, sans sous-titre
            fr = photo('gros', (0.50, 0.44), 1.09, grad=True)(0, 0, 1)
            ouverture(fr, 10.0, 0.0, 'Napoléon', 'Du général à l’empereur')
            fr.convert('RGB').save(f'{OUT}/vignette.jpg', quality=92)
            nom = 'vignette.usage.json'
        REGT = {r['sha256']: r for r in REG.values()}
        def kind(p, h):
            c = REGT.get(h, {}).get('categorie', '')
            return 'carte' if c == 'carte' else 'visuel'
        chemins = sorted(set(USED.values())) if cmd == 'usage' else [R(IMG['gros'])]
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
