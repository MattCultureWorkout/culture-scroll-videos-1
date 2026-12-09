"""Charles Darwin — L'Origine des espèces (charte DIRECTION_ARTISTIQUE.md, Guidelines V1.13).

Squelette de films/victor-hugo (outils de plan, documents, rendu) ; découpage propre au sujet, planche V2 validée par
l'éditeur le 09/12/2026 (retouche : pigeons l'un au-dessus de l'autre, « Floreana, 2026 »).
Voix Vivienne (une requête, 09/12/2026), minutage mot à mot minutage_vivienne.json (minutage.py) ; musique score.py.

  python3 film.py info | images t1 t2 ... | planche | usage | vignette | video
"""
import csv, json, math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'da')); sys.path.insert(0, ICI)
from charte import *
from PIL import Image, ImageDraw
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))

BIB = os.environ.get('CW_BIB', os.path.join(ICI, '..', '..', '..', '..', 'culture-scroll-bibliotheque'))
MAG = os.environ.get('CW_MAG', os.path.join(BIB, '..', 'culture-scroll-bibliotheque-fichiers-1'))
OUT = os.environ.get('VH_OUT', '/home/claude/films/darwin/out')
AUDIO = os.environ.get('VH_AUDIO', '/home/claude/films/darwin/mix.wav')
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
cut = lambda scene, word, occ=1, d=0.15: wt(scene, word, occ) - d

def zoom(fr, z, cx, cy):
    """Zoom z (≥ 1) centré sur (cx, cy), en pixels de l'écran."""
    if z <= 1.0001: return fr
    return fr.transform((W, H), Image.EXTENT, (cx - cx / z, cy - cy / z, cx - cx / z + W / z, cy - cy / z + H / z),
                        Image.BICUBIC).convert('RGBA')

# ------------------------------------------------------------------ outils de plan
def photo(key, c0, z0, c1=None, z1=None, sur=None):
    ph = cached(('ph', key, c0, z0, c1, z1), lambda: Photo(img(key), c0, z0, c1, z1))
    def fn(t, ts, te):
        fr = ph.frame(clamp((t - ts) / (te - ts)))
        if sur: sur(fr, t)
        return fr
    fn.cle = key; fn.agr = lambda: ph.b * max(ph.z0, ph.z1)
    return fn

def plan(t0, t1, key, c0, z0, c1=None, z1=None, sur=None):
    film.plan(t0, t1, photo(key, c0, z0, c1, z1, sur))

def doc(t0, t1, key, sur=None, **k):
    dc = cached(('doc', key, tuple(sorted(k.items()))), lambda: Document(img(key), **k))
    def fn(t, ts, te):
        fr = dc.frame(clamp((t - ts) / (te - ts)))
        if sur: sur(fr, t)
        return fr
    fn.cle = key; fn.agr = lambda: 1.0
    film.plan(t0, t1, fn, fond_blanc=True)

def fixe(t0, t1, cle, fabrique, z1=1.03, centre=(W / 2, 700), sur=None, fond_blanc=True):
    """Composition fixe (cachée) avec zoom lent ; sur(fr, t) pour les éléments animés."""
    def fn(t, ts, te):
        fr = cached(('fixe', cle), fabrique).copy()
        if sur: sur(fr, t, ts, te)
        return zoom(fr, 1 + (z1 - 1) * smooth((t - ts) / (te - ts)), *centre)
    fn.cle = cle; fn.agr = lambda: 1.0
    film.plan(t0, t1, fn, fond_blanc=fond_blanc)

def ET(titre, sous, t0, t1, **k): return lambda fr, t: etiquette(fr, t, t0, t1, titre, sous, **k)

# ------------------------------------------------------------------ compositions
def diptyque():
    """Les deux moqueurs de Gould (1839) en regard, planches entières sans les marges de page."""
    fr = Image.new('RGBA', (W, H), FOND_DOC + (255,))
    for k, x in (('moqueur_isabela', 36), ('moqueur_floreana', 550)):
        im = Image.open(img(k)).convert('RGB')
        im = im.crop((int(im.width * .10), int(im.height * .08), int(im.width * .93), int(im.height * .86)))
        im = im.resize((494, int(im.height * 494 / im.width)), Image.LANCZOS)
        fr.alpha_composite(Image.new('RGBA', im.size, (40, 32, 20, 60)), (x + 6, 380 + 12)); fr.paste(im, (x, 380))
    return fr

ILES = {'Isabela': (-91.1, -0.6), 'Floreana': (-90.43, -1.29)}
def ile(nom):
    from shapely.geometry import shape, Point
    land = json.load(open(img('terres'))); p = Point(*ILES[nom]); best = None
    for f in land['features']:
        for poly in Carte.polys(f['geometry']):
            dd = shape({'type': 'Polygon', 'coordinates': poly}).distance(p)
            if best is None or dd < best[0]: best = (dd, poly)
    return {'geometry': {'type': 'Polygon', 'coordinates': best[1]}}

CG = Carte(-90.55, -0.55, 420, yc=860)
def galapagos(t_date, t_iles):
    """Seule carte du film : l'archipel et la date 1835, puis Isabela (corail) et Floreana (safran), lieux de provenance
    des spécimens de référence des deux moqueurs. Les aplats apparaissent en fondu ; la date sort avant eux."""
    def calques():
        R(IMG['terres']); base = CG.fond()
        return CG.reduire(base), CG.reduire(CG.aplat(CG.aplat(base, [ile('Isabela')], CORAIL), [ile('Floreana')], SAFRAN))
    def fn(t, ts, te):
        A, B = cached('galapagos', calques); a = fade(t, t_iles, 0.6)
        fr = Image.fromarray((A * (1 - a) + B * a).astype(np.uint8)).convert('RGBA')
        carte_titre(fr, t, ts + 0.1, 'Les Galápagos')
        put(fr, cached('ocean', lambda: text_layer('océan Pacifique', F(36, 460), GRIS)), 640, 1060)
        date(fr, t, t_date, '1835', None, None, base=1250, x=150, sombre=True, t1=t_iles)
        b = fade(t, t_iles + 0.2, 0.45)
        x, y = CG.P(-91.0, -1.05); put(fr, cached('lisa', lambda: text_layer('Isabela', F(52, 600), NOIR)), x - 90, y + 40 + 10 * (1 - b), b)
        x, y = CG.P(-90.43, -1.30); put(fr, cached('lflo', lambda: text_layer('Floreana', F(52, 600), NOIR)), x - 100, y + 50 + 10 * (1 - b), b)
        return fr
    fn.cle = 'terres'; fn.agr = lambda: 1.0
    return fn

PIGEONS = (('boulant', (.10, .085, .95, .43), 110),     # boulant : tête, poitrail gonflé, aile
           ('paon', (.12, .095, .86, .41), 690))         # paon blanc : queue en éventail entière, corps
def pigeons():
    """Boulant au-dessus, pigeon paon blanc en dessous (Ludlow, vers 1876), en grand dès le début du plan."""
    fr = Image.new('RGBA', (W, H), FOND_DOC + (255,))
    for k, box, y in PIGEONS:
        im = Image.open(img(k)).convert('RGB'); w, h = im.size
        im = im.crop((int(w * box[0]), int(h * box[1]), int(w * box[2]), int(h * box[3])))
        im = im.resize((1000, int(im.height * 1000 / im.width)), Image.LANCZOS)
        fr.alpha_composite(Image.new('RGBA', im.size, (40, 32, 20, 60)), (46, y + 12)); fr.paste(im, (40, y))
    return fr

def tetes_src():
    src = Image.open(img('pinsons')).convert('L'); w, h = src.size
    def tete(box):
        t = src.crop(box).point(lambda v: 255 if v > 200 else v); t.thumbnail((170, 126)); return t.convert('RGBA')
    return (tete((0, int(h * .075), int(w * .455), int(h * .47))), tete((int(w * .02), int(h * .565), int(w * .455), int(h * .86))))

def generations(t_rangs):
    """Schéma unique et sobre (EXEMPLE ILLUSTRATIF, affiché comme tel) : trois générations de huit oiseaux, 2, puis 4,
    puis 6 becs robustes (point corail sous chacun). Chaque génération apparaît sur la voix (t_rangs)."""
    def fn(t, ts, te):
        gros, fin = cached('tetes', tetes_src)
        fr = Image.new('RGBA', (W, H), BLANC + (255,))
        carte_titre(fr, t, ts + 0.1, 'Au fil des générations')
        a = fade(t, ts + 0.3, 0.45); put(fr, cached('exill', lambda: text_layer('Exemple illustratif', F(48, 500), GRIS)), 72, 362 + 8 * (1 - a), a)
        d = ImageDraw.Draw(fr)
        for r, (n, tr) in enumerate(zip((2, 4, 6), t_rangs)):
            a = fade(t, tr, 0.5)
            if a <= 0: continue
            y0 = 440 + r * 302
            for k in range(8):
                im = gros if k < n else fin; x = 100 + (k % 4) * 240; y = y0 + (k // 4) * 142 + int(14 * (1 - a))
                fr.alpha_composite(Image.blend(Image.new('RGBA', im.size, BLANC + (255,)), im, a), (x, y))
                if k < n:
                    cx, cy = x - 16, y + 58; rr = 7 * a
                    d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=CORAIL)
        return fr
    fn.cle = 'pinsons'; fn.agr = lambda: 1.0
    return fn

PTS = ([(.07, .31), (.105, .355), (.135, .40), (.155, .445), (.16, .495), (.195, .545), (.21, .59), (.233, .63),
        (.248, .68), (.275, .72), (.302, .765)],
       [(.46, .31), (.455, .355), (.445, .40), (.445, .445), (.42, .495), (.40, .545), (.385, .585), (.365, .63),
        (.35, .678), (.325, .72), (.302, .765)])
def diagramme(t_trace, t_fin, z1=1.0, z0=1.0):
    """Diagramme original de 1859 (DOC-0013), page entière ; deux lignées éloignées (a et m) tracées en corail à
    l'envers, du haut jusqu'à l'ancêtre A (t_trace → t_fin) ; z0 → z1 : zoom lent centré sur A (avant ou recul), tracé entier."""
    def base():
        dc = Document(img('diagramme'), box=(160, 1290), marge=40, z0=1.0, z1=1.0, foyer=(0.302, 0.765))
        return dc.frame(1.0), dc.rect
    def fn(t, ts, te):
        fr0, (px, py, pw, ph) = cached('diag', base); fr = fr0.copy(); d = ImageDraw.Draw(fr)
        p = smooth((t - t_trace) / (t_fin - t_trace))
        for pts in PTS:
            P = [(px + a * pw, py + b * ph) for a, b in pts]
            L = [math.dist(P[i], P[i + 1]) for i in range(len(P) - 1)]; reste = p * sum(L); Q = [P[0]]
            for i, l in enumerate(L):
                if reste <= 0: break
                f = min(1, reste / l); Q.append((P[i][0] + (P[i + 1][0] - P[i][0]) * f, P[i][1] + (P[i + 1][1] - P[i][1]) * f)); reste -= l
            if p > 0 and len(Q) > 1: d.line(Q, fill=CORAIL, width=6, joint='curve')
        if p >= 0.98: pastille(fr, px + 0.302 * pw, py + 0.765 * ph, 12, CORAIL, fade(t, t_fin - 0.1, 0.4))
        if max(z0, z1) > 1: fr = zoom(fr, z0 + (z1 - z0) * smooth((t - ts) / (te - ts)), px + 0.302 * pw, py + 0.765 * ph)
        return fr
    fn.cle = 'diagramme'; fn.agr = lambda: 1.0
    return fn

CT = Carte(85.6, 29.6, 80, yc=860)
def tibet(t_nepal, t_plateau):
    """Népal (aplat safran, sur « au Népal » déjà dit) et plateau tibétain (nom posé sur la région, sur « plateau
    tibétain ») ; Lhassa (point), lieu de la photographie précédente. Frontières Natural Earth (MAP-0003)."""
    def calques():
        R(IMG['terres']); base = CT.fond()
        nep = [f for f in json.load(open(img('pays')))['features'] if f['properties'].get('name') == 'Nepal']
        return CT.reduire(base), CT.reduire(CT.aplat(base, nep, SAFRAN))
    def fn(t, ts, te):
        A, B = cached('tibet', calques); a = fade(t, t_nepal, 0.6)
        fr = Image.fromarray((A * (1 - a) + B * a).astype(np.uint8)).convert('RGBA')
        carte_titre(fr, t, ts + 0.1, 'Népal et Tibet')
        b = fade(t, t_nepal + 0.2, 0.45)
        x, y = CT.P(84.3, 28.35); put(fr, cached('lnep', lambda: text_layer('Népal', F(52, 600), NOIR)), x - 75, y - 30 + 10 * (1 - b), b)
        c = fade(t, t_plateau, 0.5)
        x, y = CT.P(88.0, 32.3); put(fr, cached('lpla', lambda: text_layer('Plateau tibétain', F(56, 600), NOIR)), x - 210, y - 30 + 10 * (1 - c), c)
        for nom, lo, la in (('Inde', 82.5, 26.3), ('Chine', 88.5, 34.6)):
            x, y = CT.P(lo, la); put(fr, cached(('lp', nom), lambda: text_layer(nom, F(40, 460), GRIS)), x - 50, y)
        x, y = CT.P(91.13, 29.65); carte_point(fr, x, y, 'Lhassa', 'dessous', fade(t, ts + 0.4, 0.45))
        return fr
    fn.cle = 'pays'; fn.agr = lambda: 1.0
    return fn

# ------------------------------------------------------------------ découpage
def construire():
    # 1. les deux moqueurs, écran titre, puis la carte
    i1, i2, i3, g0 = cut('intro', 'Pourtant'), cut('intro', 'En'), cut('intro', 'Il'), cut('gould', 'De')
    fixe(0.0, i1, 'diptyque_titre', lambda: diptyque(), z1=1.015, centre=(W / 2, 760), fond_blanc=False,
         sur=lambda fr, t, ts, te: (fr.alpha_composite(degrade_bas()), ouverture(fr, t, 0.35, 'Charles Darwin', 'L’Origine des espèces')))
    fixe(i1, i2, 'diptyque', lambda: diptyque(), z1=1.04, centre=(W / 2, 760))
    film.plan(i2, g0, galapagos(wt('intro', '1835,') - 0.1, i3 + 0.1), fond_blanc=True)
    # 2. Gould, puis la question de Darwin
    g1, p0 = cut('gould', 'Darwin'), cut('pigeons', 'Pour')
    plan(g0, g1, 'gould', (0.5, 0.36), 1.0, (0.5, 0.35), 1.06, sur=ET('John Gould', None, g0 + 0.35, g1 + 0.1))
    plan(g1, p0, 'darwin_cameron', (0.45, 0.33), 1.0, (0.45, 0.32), 1.07,
         sur=ET('Charles Darwin', 'photographié en 1868', g1 + 0.35, p0 + 0.1))
    # 3. les pigeons des éleveurs, l'un au-dessus de l'autre
    m0 = cut('ile', 'Mais')
    fixe(p0, m0, 'pigeons', pigeons, z1=1.03, centre=(W / 2, 700))
    # 4. sur une île, pas d'éleveur
    s0 = cut('selection', 'Imagine')
    plan(m0, s0, 'floreana', (0.78, 0.5), 1.0, (0.76, 0.5), 1.06, sur=ET('Floreana, 2026', None, m0 + 0.35, s0 + 0.1))
    # 5. l'exemple des becs, puis le schéma des générations
    s1, l0 = cut('selection', 'Si'), cut('lactose', 'Chez')
    doc(s0, s1, 'pinsons', box=(260, 1200), foyer=(0.25, 0.3), z0=1.0, z1=1.08)
    film.plan(s1, l0, generations((s1 + 0.25, wt('selection', 'transmettent') - 0.1, wt('selection', 'fréquents') - 0.1)), fond_blanc=True)
    # 5 bis. chez l'être humain : la traite (Égypte ancienne), puis la haute altitude
    a0 = cut('altitude', 'Autre')
    doc(l0, a0, 'traite', crop=(0.40, 0.13, 0.615, 0.49), box=(300, 1000), marge=40, foyer=(0.51, 0.62), z0=1.0, z1=1.22,
        sur=ET('La traite', 'Égypte, vers 2050 av. J.-C.', wt('lactose', 'Dans') - 0.1, a0 + 0.1))
    a1, a2, w0 = cut('altitude', 'Des'), cut('altitude', 'Au', 2), cut('wallace', 'En')
    plan(a0, a1, 'pangboche', (0.42, 0.5), 1.0, (0.42, 0.48), 1.07,
         sur=ET('Pangboche, Népal', '4 200 mètres d’altitude', wt('altitude', 'À') - 0.1, a1 + 0.1))
    plan(a1, a2, 'tibetaines', (0.50, 0.55), 1.0, (0.50, 0.55), 1.07,
         sur=ET('Femmes tibétaines', 'Lhassa, vers 1900', a1 + 0.35, a2 + 0.1))
    film.plan(a2, w0, tibet(a2 + 0.3, wt('altitude', 'plateau') - 0.1), fond_blanc=True)
    # 6. Wallace (date 1858, puis étiquette), puis la page de titre de 1859
    w1, w2, b0 = wt('wallace', 'Alfred') - 0.05, cut('wallace', "L'année"), cut('branches', 'Dans')
    plan(w0, w2, 'wallace', (0.5, 0.34), 1.0, (0.5, 0.33), 1.06,
         sur=lambda fr, t: (date(fr, t, w0 + 0.1, '1858', t1=w1), etiquette(fr, t, w1, w2 + 0.1, 'Alfred Russel Wallace', 'photographié en 1889')))
    doc(w2, b0, 'origine_titre', crop=(0, 0.04, 1, 1), box=(130, 1120), foyer=(0.5, 0.2),
        sur=lambda fr, t: date(fr, t, w2 + 0.3, '1859', base=1300, sombre=True))
    # 7. les branches du diagramme, suivies à l'envers jusqu'à l'ancêtre commun
    b1, c0 = cut('branches', "C'est"), cut('creation', 'Dans')
    film.plan(b0, b1, diagramme(wt('branches', 'Suis-les'), wt('branches', 'bas.', end=True)), fond_blanc=True)
    film.plan(b1, c0, diagramme(b0, b0 + 0.1, z1=1.18), fond_blanc=True)
    # 7 bis. l'idée admise (Paley, la Genèse), puis l'être humain (Collier, 1871, Huxley) et retour au diagramme
    c1, h0 = cut('creation', 'Elle'), cut('humain', 'Darwin')
    doc(c0, c1, 'paley', crop=(0.03, 0.02, 0.97, 0.98), box=(120, 1010), foyer=(0.5, 0.35),
        sur=ET('Théologie naturelle', 'William Paley, édition de 1809', c0 + 0.4, c1 + 0.1))
    doc(c1, h0, 'creation', box=(120, 1010), foyer=(0.5, 0.25), z1=1.05,
        sur=ET('La Genèse, chapitre 1', 'gravure, vers 1790', c1 + 0.3, h0 + 0.1))
    h1, h2, h3, e0 = cut('humain', 'En', d=0.3), cut('humain', 'nous', 2), cut('humain', "l'arbre", d=0.05), cut('essentiel', 'Ce', d=0.30)
    plan(h0, h1, 'darwin_collier', (0.47, 0.33), 1.0, (0.47, 0.31), 1.07,
         sur=ET('Charles Darwin', 'portrait par John Collier, 1881', h0 + 0.35, h1 + 0.1))
    doc(h1, h2, 'descent', crop=(0.04, 0.10, 0.90, 0.97), box=(130, 1120), foyer=(0.5, 0.2),
        sur=lambda fr, t: date(fr, t, h1 + 0.05, '1871', base=1300, sombre=True))
    doc(h2, h3, 'huxley', crop=(0.0, 0.0, 1.0, 0.62), box=(420, 900), marge=30, foyer=(0.5, 0.5), z1=1.03,
        sur=ET('Squelettes de primates', 'T. H. Huxley, 1863', h2 + 0.1, h3 + 0.1))
    film.plan(h3, e0, diagramme(b0, b0 + 0.1, z0=1.18, z1=1.0), fond_blanc=True)
    # 8. ce qu'il faut retenir (intitulés de l'éditeur ; la voix lit les trois phrases du script)
    w = lambda x, occ=1: wt('essentiel', x, occ)
    items = [('Des différences entre individus', 'Dans une même espèce, aucun individu', 'n’est identique aux autres.', w('Les')),
             ('La sélection naturelle', 'Une différence héritée qui aide à laisser plus', 'de descendants devient plus fréquente.', w('Si')),
             ('Un ancêtre commun', 'Des espèces différentes peuvent descendre', 'd’un même ancêtre.', w('Au'))]
    t_f = w('Ce') - 0.1
    film.plan(e0, DUREE + 1, lambda t, ts, te: fiche(t, t_f, 'Charles Darwin', '1809 – 1882', t_f + 0.6, t_f + 0.9, items,
                                                     frise=False, y_titre=130, y0=760, pas=300), fond_blanc=True)
construire()

from sous_titres import CHUNKS
film.st = SousTitres(film, CHUNKS)

# ------------------------------------------------------------------ commandes (reprises de films/victor-hugo)
def planche(times=None, nom='planche'):
    P = sorted(film.plans, key=lambda s: s[0])
    ts = times or [round(x, 2) for a, b, _, _ in P for x in (a + 0.2, (a + b) / 2, b - 0.2)]
    th = [film.frame(t).resize((216, 384), Image.LANCZOS) for t in ts]
    n = 12; rows = math.ceil(len(th) / n)
    pl = Image.new('RGB', (n * 220, rows * 410), BLANC); d = ImageDraw.Draw(pl)
    for i, (t, im) in enumerate(zip(ts, th)):
        x, y = (i % n) * 220, (i // n) * 410; pl.paste(im, (x, y)); d.text((x + 4, y + 388), f'{t:.1f}', font=F(18, 500), fill=NOIR)
    pl.save(f'{OUT}/{nom}.jpg', quality=88); print(f'{OUT}/{nom}.jpg', len(ts))

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'info':
        P = sorted(film.plans, key=lambda s: s[0])
        for a, b, fn, bl in P:
            print(f'{a:7.2f} {b:7.2f} {b - a:5.2f} {getattr(fn, "cle", "-"):24s}')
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
    elif cmd == 'srt':
        def tc(x): h, r = divmod(max(0.0, x), 3600); mi, se = divmod(r, 60); return f'{int(h):02d}:{int(mi):02d}:{se:06.3f}'.replace('.', ',')
        lignes = [f"{i}\n{tc(s['t0'])} --> {tc(s['t1'])}\n" + '\n'.join(s['lines']) + '\n' for i, s in enumerate(film.st.subs, 1)]
        open(f'{OUT}/darwin.srt', 'w', encoding='utf-8').write('\n'.join(lignes)); print(f'{OUT}/darwin.srt', len(lignes))
    elif cmd == 'video':
        film.rendre(f'{OUT}/darwin', AUDIO, OUT)
    elif cmd in ('usage', 'vignette'):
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
            fr = diptyque(); fr.alpha_composite(degrade_bas())
            ouverture(fr, 10.0, 0.0, 'Charles Darwin', 'L’Origine des espèces')
            fr.convert('RGB').save(f'{OUT}/vignette.jpg', quality=92)
            nom = 'vignette.usage.json'
        REGT = {r['sha256']: r for r in REG.values()}
        def kind(p, h): return 'carte' if REGT.get(h, {}).get('categorie', '') == 'carte' else 'visuel'
        chemins = sorted(set(USED.values())) if cmd == 'usage' else [R(IMG['moqueur_isabela']), R(IMG['moqueur_floreana'])]
        res = [dict(chemin=p, sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest()) for p in chemins]
        for x in res: x['type'] = kind(x['chemin'], x['sha256'])
        res.append(dict(chemin=POLICE, sha256=hashlib.sha256(open(POLICE, 'rb').read()).hexdigest(), type='police'))
        u = {'ressources': res, 'textes': sorted(TXT)}
        if cmd == 'usage':
            P = sorted(film.plans, key=lambda s: s[0])
            def scene(t): return max((k for k in MIN if MIN[k]['debut'] <= t + 0.3), key=lambda k: MIN[k]['debut'], default='intro')
            u['plans'] = [dict(image=os.path.basename(R(IMG[fn.cle])), t0=round(a, 2), t1=round(b, 2), scene=scene(a), credit=None)
                          for a, b, fn, _ in P if getattr(fn, 'cle', None) in IMG]
        json.dump(u, open(f'{OUT}/{nom}', 'w'), ensure_ascii=False, indent=0)
        print(nom, len(res), 'ressources,', len(TXT), 'textes')
