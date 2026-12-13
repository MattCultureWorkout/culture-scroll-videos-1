"""Giuseppe Garibaldi — Le héros des deux mondes : mise au format DA Poulitos (11/12/2026, Guidelines V1.15).

Squelette de films/camus (lui-même issu de films/victor-hugo). Texte du brief de 2026-11 inchangé (deux adaptations de
format : phrase-titre et « Ce qu’il faut retenir. »), nouvelle voix Vivienne (une requête, 11/12/2026), minutage mot à
mot minutage_vivienne.json ; archives du Rijksmuseum et du Met (droits commerciaux vérifiés, registre) ; trois cartes
animées (MAP-0005) ; musique score.py.

  python3 film.py info | images t1 t2 ... | planche | srt | usage | vignette | video
"""
import csv, json, math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'da')); sys.path.insert(0, '/home/claude/atelier/da'); sys.path.insert(0, ICI)
from charte import *
from PIL import Image, ImageDraw
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))

BIB = os.environ.get('CW_BIB', '/home/user/culture-scroll-bibliotheque')
MAG = os.environ.get('CW_MAG', os.path.join(BIB, '..', 'culture-scroll-bibliotheque-fichiers-1'))
OUT = os.environ.get('VH_OUT', '/home/claude/films/garibaldi/out')
AUDIO = os.environ.get('VH_AUDIO', '/home/claude/films/garibaldi/mix.wav')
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
from ressources import IMG, ZONES
def img(k): return R(IMG[k])

MIN = json.load(open(os.path.join(ICI, 'minutage_vivienne.json')))
DUREE = json.load(open(os.path.join(ICI, 'audio_vivienne.json')))['duree']
TOTAL = DUREE  # attendu par render.py (relevé du contrôle avant rendu)
class FilmCoupes(Film):
    """Film de la charte, avec des coupes franches (sans fondu) aux instants listés dans self.coupes."""
    coupes = set()
    def frame(self, t):
        P = sorted(self.plans, key=lambda s: s[0])
        k = max(i for i, s in enumerate(P) if s[0] <= t + 1e-6)
        franc = lambda x: any(abs(x - c) < 1e-6 for c in self.coupes)
        t0, t1, fn, blanc = P[k]
        if (k + 1 < len(P) and t > t1 - DISS / 2 and franc(t1)) or (k > 0 and t < t0 + DISS / 2 and franc(t0)):
            fr = fn(t, t0, t1)
            for a0, a1, f in self.surs:
                if a0 <= t <= a1: f(fr, t)
            if self.st: self.st.draw(fr, t, fond_blanc=blanc)
            return fr.convert('RGB')
        return Film.frame(self, t)
film = FilmCoupes(MIN, DUREE)
wt, S, E = film.wt, film.debut, film.fin
cut = lambda scene, word, occ=1, d=0.15: wt(scene, word, occ) - d

# ------------------------------------------------------------------ outils de plan
# Contrôle permanent des visages (charte § 8.3) : tout plan d'image déclare le visage du personnage identifié
# (visage = (u0, v0, u1, v1) en fractions de l'image, ou une liste ; [] si aucun personnage identifié) ;
# outils/lecture_surimpressions.py vérifie qu'aucune surimpression ne le recouvre, du début à la fin du mouvement.
NON_DECLARE = object()
def _visages(fn, visage, ecran, avance):
    if visage is NON_DECLARE: return
    vs = [] if visage is None else ([visage] if isinstance(visage[0], (int, float)) else list(visage))
    fn.visages = vs
    def vis(t, ts, te):
        p = avance(t, ts, te); out = []
        for u0, v0, u1, v1 in vs:
            (xa, ya), (xb, yb) = ecran(u0, v0, p), ecran(u1, v1, p); out.append((xa, ya, xb, yb))
        return out
    fn.visage_ecran = vis

def zone(key):
    """Partie utile de l'image (13/12/2026, règle du 12/12/2026) : déclarée dans ressources.ZONES, sinon zone_utile()."""
    return ZONES.get(key) or cached(('zone', key), lambda: zone_utile(img(key)))

def photo(key, c0, z0, c1=None, z1=None, sur=None, visage=NON_DECLARE):
    zn = zone(key)
    ph = cached(('ph', key, c0, z0, c1, z1, zn), lambda: Photo(img(key), c0, z0, c1, z1, zone=zn))
    avance = lambda t, ts, te: smooth(clamp((t - ts) / (te - ts)))
    def fn(t, ts, te):
        fr = ph.frame(avance(t, ts, te))
        if sur: sur(fr, t)
        return fr
    fn.cle = key; fn.agr = lambda: ph.b * max(ph.z0, ph.z1)
    _visages(fn, visage, ph.ecran, avance)
    return fn

def plan(t0, t1, key, c0, z0, c1=None, z1=None, sur=None, visage=NON_DECLARE):
    film.plan(t0, t1, photo(key, c0, z0, c1, z1, sur, visage))

def doc(t0, t1, key, sur=None, visage=NON_DECLARE, **k):
    dc = cached(('doc', key, tuple(sorted(k.items()))), lambda: Document(img(key), **k))
    avance = lambda t, ts, te: clamp((t - ts) / (te - ts))
    def fn(t, ts, te):
        fr = dc.frame(avance(t, ts, te))
        if sur: sur(fr, t)
        return fr
    fn.cle = key; fn.agr = lambda: 1.0
    _visages(fn, visage, dc.ecran, avance)
    film.plan(t0, t1, fn, fond_blanc=True)

def ET(titre, sous, t0, t1, **k): return lambda fr, t: etiquette(fr, t, t0, t1, titre, sous, **k)

# ------------------------------------------------------------------ visages déclarés (fractions de l'image)
V_KOEL = (0.44, 0.12, 0.68, 0.48)      # ART-0160
V_MAZJ = (0.40, 0.06, 0.60, 0.36)      # ILL-0082
V_FARCY = (0.40, 0.22, 0.62, 0.50)     # ILL-0084
V_BAYOT = (0.56, 0.32, 0.66, 0.43)     # ILL-0085 (Garibaldi à cheval)
V_MAZ = (0.38, 0.05, 0.62, 0.31)       # ILL-0086
V_CAV = (0.40, 0.18, 0.58, 0.40)       # ILL-0087
V_VEM = (0.36, 0.05, 0.62, 0.30)       # ILL-0088
V_COMB = (0.36, 0.15, 0.62, 0.42)      # ILL-0089
V_CHEM = (0.14, 0.12, 0.60, 0.52)      # ILL-0091
V_TEANO = (0.38, 0.06, 0.60, 0.25)     # ILL-0090
V_N3 = (0.41, 0.21, 0.56, 0.34)        # PHO-0140
KOEL = ((0.55, 0.45), 1.15, (0.55, 0.45), 1.21)

# ------------------------------------------------------------------ cartes (MAP-0005, Natural Earth)
CI = Carte(12.6, 41.6, 64, yc=850)
def _blanc_bas(fr):
    """Aucun élément cartographique derrière les sous-titres : fondu blanc sous y ≈ 1300 ; mention de la source des
    frontières exigée par la licence CC BY 4.0 de MAP-0005 (gris, en bas de la carte)."""
    m = cached('blancbas', lambda: Image.fromarray(np.array([[int(255 * smooth((y - 1250) / 70))] * W for y in range(H)], np.uint8)))
    fr.alpha_composite(Image.merge('RGBA', (*Image.new('RGB', (W, H), BLANC).split(), m)))
    put(fr, cached('src_clio', lambda: text_layer('Frontières d’après Cliopatria (Seshat, CC BY 4.0)', F(30, 400), GRIS)), 72, 1836)
def _etats(cls):
    G = cached('mapitalie', lambda: json.load(open(img('italie'))))
    return [f for f in G['features'] if f['properties']['cls'] in cls]
ETATS = ('sardaigne', 'parme', 'modene', 'toscane', 'papal', '2sic')
def _cam(fr, t, ts, te, lon, lat):
    z = 1.0 + 0.025 * clamp((t - ts) / (te - ts)); x, y = CI.P(lon, lat)
    fr = fr.transform((W, H), Image.EXTENT, (x - x / z, y - y / z, x - x / z + W / z, y - y / z + H / z), Image.BICUBIC).convert('RGBA')
    return fr, (lambda px, py: (x + (px - x) * z, y + (py - y) * z))

def carte_division():
    """« La péninsule est divisée en plusieurs États, dont certains sont sous domination étrangère. » Les États italiens
    vers 1850 (safran, séparés par un filet blanc) apparaissent sur « divisée » ; la Lombardie-Vénétie autrichienne
    (corail) sur « domination »."""
    def calques():
        img('terres'); M0 = CI.fond(); M1 = CI.aplat(M0, _etats(ETATS), SAFRAN); M2 = CI.aplat(M1, _etats(('autriche',)), CORAIL)
        return CI.reduire(M0), CI.reduire(M1), CI.reduire(M2)
    def fn(t, ts, te):
        M0, M1, M2 = cached('div', calques)
        a1 = fade(t, wt('intro', 'divisée') - 0.05, 0.6); a2 = fade(t, wt('intro', 'domination') - 0.05, 0.6)
        fr = Image.fromarray((M0 + (M1 - M0) * a1 + (M2 - M1) * a2).astype(np.uint8)).convert('RGBA')
        fr, X = _cam(fr, t, ts, te, 12.5, 41.9)
        _blanc_bas(fr)
        carte_titre(fr, t, ts + 0.1, 'L’Italie vers 1850')
        carte_legende(fr, [(SAFRAN, 'États italiens', a1), (CORAIL, 'Domination autrichienne', a2)])
        return fr
    fn.cle = 'italie'; fn.agr = lambda: 1.0
    return fn

ROUTE_MER = [(9.03, 44.38), (10.2, 43.4), (11.13, 42.55), (11.5, 41.3), (11.9, 39.2), (12.44, 37.80)]   # Quarto → Talamone → Marsala
ROUTE_SIC = [(12.44, 37.80), (12.87, 37.91), (13.36, 38.12)]                                          # Marsala → Calatafimi → Palerme
ROUTE_MES = [(13.36, 38.12), (14.1, 38.05), (15.24, 38.22), (15.55, 38.19)]                            # Palerme → Milazzo → Messine
ROUTE_NAP = [(15.55, 38.19), (15.65, 38.11), (16.15, 38.85), (16.1, 39.6), (15.75, 40.15), (14.77, 40.68), (14.25, 40.85)]   # → Naples
def _trace(d, pts, p):
    P = [CI.P(*q) for q in pts]; L = [math.dist(a, b) for a, b in zip(P, P[1:])]; reste = p * sum(L); Q = [P[0]]
    for a, b, l in zip(P, P[1:], L):
        if reste <= 0: break
        f = min(1, reste / l); Q.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); reste -= l
    if p > 0 and len(Q) > 1: d.line(Q, fill=NOIR, width=7, joint='curve')

def carte_mille():
    """« ... il débarque en Sicile. Son armée remporte plusieurs victoires, conquiert l'île, traverse le détroit de Messine
    et entre à Naples en septembre 1860. Le royaume des Deux-Siciles s'effondre. C'est la célèbre expédition des Mille. »
    Même cadrage que la carte d'ouverture (continuité) : Gênes, tout l'itinéraire et Naples restent dans l'écran. Le royaume
    des Deux-Siciles (safran) disparaît sur « s'effondre » ; l'itinéraire reste affiché jusqu'à la fin du plan."""
    def calques():
        img('terres'); M0 = CI.fond(); M1 = CI.aplat(M0, _etats(('2sic',)), SAFRAN)
        return CI.reduire(M0), CI.reduire(M1)
    T = lambda m, occ=1: wt('mille', m, occ)
    def fn(t, ts, te):
        M0, M1 = cached('mille', calques)
        a = 1 - smooth((t - (T("s'effondre.") - 0.05)) / 0.8)
        fr = Image.fromarray((M0 + (M1 - M0) * a).astype(np.uint8)).convert('RGBA')
        d = ImageDraw.Draw(fr)
        _trace(d, ROUTE_MER, ease((t - (ts + 0.15)) / (T('Sicile.') + 0.3 - ts - 0.15)))
        _trace(d, ROUTE_SIC, ease((t - T('remporte')) / (T("l'île,") - T('remporte'))))
        _trace(d, ROUTE_MES, ease((t - T("l'île,")) / (T('Messine') - T("l'île,"))))
        _trace(d, ROUTE_NAP, ease((t - (T('Messine') + 0.3)) / (T('Naples') + 0.2 - T('Messine') - 0.3)))
        fr, X = _cam(fr, t, ts, te, 13.6, 39.6)
        for nom, lon, lat, cote, t0 in (('Gênes', 8.93, 44.41, 'gauche', ts), ('Marsala', 12.44, 37.80, 'gauche', T('Sicile.') - 0.1),
                                        ('Palerme', 13.36, 38.12, 'dessus', T('conquiert') - 0.1),
                                        ('Messine', 15.55, 38.19, 'droite', T('Messine') - 0.1), ('Naples', 14.25, 40.85, 'gauche', T('Naples') - 0.05)):
            x, y = X(*CI.P(lon, lat))
            if cote == 'dessus':
                a = fade(t, t0, 0.4); carte_point(fr, x, y, '', 'droite', a)
                put(fr, cached(('pt', nom, 36), lambda: text_layer(nom, F(36, 560), NOIR)), x - text_width(nom, F(36, 560)) / 2, y - 62, a)
            else: carte_point(fr, x, y, nom, cote, fade(t, t0, 0.4))
        _blanc_bas(fr)
        carte_titre(fr, t, ts + 0.1, 'L’expédition des Mille')
        carte_legende(fr, [(SAFRAN, 'Royaume des Deux-Siciles', a), ])
        put(fr, cached('m1860', lambda: text_layer('mai – septembre 1860', F(42, 460), GRIS)), 72, 336, fade(t, ts + 0.3, 0.5))
        return fr
    fn.cle = 'italie'; fn.agr = lambda: 1.0
    return fn

def carte_unite():
    """« Le 17 mars 1861, le royaume d'Italie est officiellement proclamé. La Vénétie le rejoint en 1866, puis Rome en
    1870. [...] Rome devient la capitale du pays en 1871. » Aplats au mot qui les nomme ; Rome nommée sur « capitale »."""
    def calques():
        img('terres'); M0 = CI.fond(); M1 = CI.aplat(M0, _etats(('it1861',)), CORAIL)
        M2 = CI.aplat(M1, _etats(('venetie',)), SAFRAN); M3 = CI.aplat(M2, _etats(('rome',)), CANARD)
        return [CI.reduire(m) for m in (M0, M1, M2, M3)]
    def fn(t, ts, te):
        M0, M1, M2, M3 = cached('unite', calques)
        a1 = fade(t, wt('italie', 'royaume') - 0.05, 0.6); a2 = fade(t, wt('italie', 'Vénétie') - 0.05, 0.6)
        a3 = fade(t, wt('italie', 'Rome') - 0.05, 0.6)
        fr = Image.fromarray((M0 + (M1 - M0) * a1 + (M2 - M1) * a2 + (M3 - M2) * a3).astype(np.uint8)).convert('RGBA')
        fr, X = _cam(fr, t, ts, te, 12.5, 41.9)
        x, y = X(*CI.P(12.50, 41.90)); carte_point(fr, x, y, 'Rome, capitale', 'gauche', fade(t, wt('italie', 'capitale') - 0.1, 0.4), taille=44)
        _blanc_bas(fr)
        carte_titre(fr, t, ts + 0.1, 'L’unité italienne')
        carte_legende(fr, [(CORAIL, 'Royaume d’Italie, 1861', a1), (SAFRAN, 'Vénétie, 1866', a2), (CANARD, 'Rome, 1870', a3)])
        return fr
    fn.cle = 'italie'; fn.agr = lambda: 1.0
    return fn

def construire():
    """Découpage de la mise au format (11/12/2026 ; Guidelines V1.15 § 8.2 et § 10) : une image, une séquence ;
    chaque coupe sur les mots qui justifient l'image (relevé : controle/coupes.txt)."""
    w = wt
    # 1. l'Italie divisée (carte), puis Garibaldi (Koelman) ; titre sur la phrase-titre
    i1 = cut('intro', 'Un')
    film.plan(0.0, i1, carte_division(), fond_blanc=True)
    t_tit = S('titre') - 0.15; t_fin_tit = w('titre', 'mondes.', end=True) + 0.35; o0 = cut('origines', 'Garibaldi')
    def ouv(fr, t):
        g = fade(t, t_tit, 0.4) * (1 - fade(t, t_fin_tit, 0.6))  # 13/12/2026 : fondu d'entrée après le dernier sous-titre (V1.17 § 5)
        if g > 0:
            d = degrade_bas().copy(); d.putalpha(d.getchannel('A').point(lambda v: int(v * g))); fr.alpha_composite(d)
            tmp = Image.new('RGBA', fr.size, (0, 0, 0, 0)); ouverture(tmp, t, t_tit, 'Giuseppe Garibaldi', 'Le héros des deux mondes', taille_min=96)
            if g < 1: tmp.putalpha(tmp.getchannel('A').point(lambda v: int(v * g)))
            fr.alpha_composite(tmp)
    plan(i1, o0, 'koelman', *KOEL, sur=ouv, visage=V_KOEL)
    # 2. Nice (naissance), Mazzini (1833, 1834), Marseille (« Il se réfugie en France »)
    o1, o2, o3, a0 = cut('origines', 'devient'), cut('origines', 'Giuseppe'), cut('origines', '1834,', d=0.3), cut('origines', 'condamné')
    plan(o0, o1, 'nice', (0.54, 0.50), 1.0, (0.54, 0.50), 1.06, sur=ET('Nice', 'vers 1890', w('origines', 'Nice,') - 0.1, o1 + 0.1), visage=None)
    plan(o1, o2, 'nice', (0.78, 0.62), 1.25, (0.78, 0.62), 1.32, visage=None)
    plan(o2, o3, 'mazzini_j', (0.50, 0.30), 1.25, (0.50, 0.30), 1.33,
         sur=ET('Giuseppe Mazzini', 'révolutionnaire italien', o2 + 0.2, o3 + 0.1), visage=V_MAZJ)
    plan(o3, a0, 'mazzini_j', (0.50, 0.42), 1.0, (0.50, 0.42), 1.05,
         sur=lambda fr, t: date(fr, t, w('origines', '1834,') - 0.1, '1834', 'Insurrection manquée', None, base=1180, t1=a0 + 0.15), visage=V_MAZJ)
    a1 = cut('ameriques', '1835,', d=0.3)
    plan(a0, a1, 'marseille', (0.66, 0.45), 1.0, (0.66, 0.45), 1.06, sur=ET('Marseille', 'vers 1890', a0 + 0.15, a1 + 0.2), visage=None)
    # 3. l'Amérique du Sud : Rio (Brésil), Montevideo (Uruguay, Anita), Farcy 1849 (« héros des deux mondes »)
    a2, a3 = cut('ameriques', 'puis'), cut('ameriques', 'Ces')
    plan(a1, a2, 'rio', (0.46, 0.55), 1.0, (0.46, 0.55), 1.06,
         sur=ET('Rio de Janeiro', 'Brésil', w('ameriques', 'partir') - 0.1, a2 + 0.1), visage=None)
    plan(a2, a3, 'montevideo', (0.30, 0.55), 1.0, (0.30, 0.55), 1.06,
         sur=lambda fr, t: (etiquette(fr, t, a2 + 0.15, w('ameriques', '1839,') - 0.2, 'Montevideo', 'Uruguay'),
                            date(fr, t, w('ameriques', '1839,') - 0.05, '1839', 'Rencontre avec Anita', None, base=1180, t1=a3 + 0.15)), visage=None)
    r0 = cut('risorgimento', '1848,', d=0.3)
    plan(a3, r0, 'farcy', (0.51, 0.40), 1.15, (0.51, 0.40), 1.25, visage=V_FARCY)
    # 4. 1848 et le Risorgimento (Bayot), puis les quatre hommes
    r1, r2, m1 = cut('risorgimento', 'Ce'), cut('risorgimento', 'Mazzini,'), cut('risorgimento', 'Cavour,')
    plan(r0, r1, 'bayot', (0.55, 0.45), 1.0, (0.55, 0.45), 1.06,
         sur=lambda fr, t: date(fr, t, w('risorgimento', '1848,') - 0.05, '1848', None, None, base=1180, t1=r1 + 0.1), visage=V_BAYOT)
    plan(r1, r2, 'bayot', (0.36, 0.55), 1.35, (0.36, 0.55), 1.41,
         sur=ET('Risorgimento', '« renaissance »', w('risorgimento', 'Risorgimento,') - 0.1, r2 + 0.15), visage=None)
    m2, m3, m4 = cut('risorgimento', 'Victor-Emmanuel'), cut('risorgimento', 'Garibaldi', 2), cut('mille', 'mai')
    plan(r2, m1, 'mazzini', (0.50, 0.25), 1.2, (0.50, 0.25), 1.26, visage=V_MAZ)
    plan(m1, m2, 'cavour', (0.49, 0.33), 1.25, (0.49, 0.33), 1.31, visage=V_CAV)
    plan(m2, m3, 'vem', (0.49, 0.24), 1.15, (0.49, 0.24), 1.21, visage=V_VEM)
    plan(m3, m4, 'combattant', (0.49, 0.33), 1.15, (0.49, 0.33), 1.21, visage=V_COMB)
    # 5. l'expédition des Mille : chemise rouge (mai 1860), carte animée jusqu'à « expédition des Mille »
    k1, k2 = cut('mille', 'il'), cut('italie', 'octobre', d=0.3)
    plan(m4, k1, 'chemise', (0.42, 0.45), 1.5, (0.42, 0.45), 1.6, visage=V_CHEM)
    film.plan(k1, k2, carte_mille(), fond_blanc=True)
    # 6. Teano (Victor-Emmanuel II en pied), puis l'unité (carte), tenue jusqu'à « capitale »
    u0, u1 = cut('italie', 'accepte'), cut('italie', '17', d=0.3)
    plan(k2, u0, 'teano', (0.50, 0.40), 1.0, (0.50, 0.40), 1.05,
         sur=ET('Teano', '26 octobre 1860', w('italie', 'roi') - 0.1, u0 + 0.15, y0=1080), visage=V_TEANO)
    plan(u0, u1, 'teano', (0.49, 0.22), 1.6, (0.49, 0.22), 1.68, visage=V_TEANO)
    f0 = cut('france', 'Garibaldi')
    film.plan(u1, f0, carte_unite(), fond_blanc=True)
    # 7. la France : Nice (1860), Napoléon III, la guerre de 1870
    f1, f2, h0 = cut('france', 'Pourtant,'), cut('france', 'Troisième', d=0.3), cut('heritage', 'Garibaldi')
    plan(f0, f1, 'nice1860', (0.50, 0.55), 1.0, (0.50, 0.55), 1.06,
         sur=lambda fr, t: date(fr, t, w('france', '1860,') - 0.05, '1860', 'Nice rattachée à la France', None, base=1180, t1=f1 + 0.15), visage=None)
    plan(f1, f2, 'n3', (0.50, 0.30), 1.5, (0.50, 0.30), 1.58,
         sur=ET('Napoléon III', 'chute du Second Empire, 1870', f1 + 0.2, f2 + 0.15), visage=V_N3)
    plan(f2, h0, 'prusse', (0.49, 0.50), 1.0, (0.49, 0.50), 1.06,
         sur=ET('Guerre de 1870', 'contre la Prusse', w('france', 'République,') + 0.3, h0 + 0.15), visage=None)
    # 8. Caprera, le monument de New York, la planche de Barcelone (symbole international)
    h1, h2, q9 = cut('heritage', "Aujourd'hui"), cut('heritage', 'reste'), cut('essentiel', 'Ce', d=0.30)
    plan(h0, h1, 'caprera', (0.62, 0.50), 1.0, (0.62, 0.50), 1.06,
         sur=lambda fr, t: (etiquette(fr, t, h0 + 0.2, w('heritage', 'meurt') - 0.1, 'Caprera', 'au large de la Sardaigne'),
                            date(fr, t, w('heritage', 'meurt'), '1882', None, None, base=1180, t1=h1 + 0.15)), visage=None)
    doc(h1, h2, 'monument', crop=(0, 0, 1, 0.86), box=(230, 1250), marge=40, z0=1.0, z1=1.04, foyer=(0.5, 0.4), visage=None,
        sur=ET('New York', 'monument à Garibaldi', h1 + 0.2, h2 + 0.15, y0=1060))
    doc(h2, q9, 'llorens', box=(230, 1250), marge=40, z0=1.0, z1=1.05, foyer=(0.5, 0.1), visage=None,
        sur=ET('Barcelone, 1862', 'sa vie en 48 images', h2 + 0.3, q9 + 0.15, y0=1060))
    # 9. ce qu'il faut retenir (intitulés à l'écran, la voix dit les phrases)
    e = lambda x, occ=1: wt('essentiel', x, occ)
    items = [('UN RÉVOLUTIONNAIRE', 'Marin, exilé, général :', 'le héros des deux mondes.', e('Un')),
             ('LES MILLE, 1860', 'L’expédition qui conquiert', 'le royaume des Deux-Siciles.', e('Son')),
             ('L’ITALIE UNIFIÉE', 'Le royaume d’Italie', 'est proclamé en 1861.', e('dont'))]
    t_f = e('Ce') - 0.1
    film.plan(q9, DUREE + 1, lambda t, ts, te: fiche(t, t_f, 'Giuseppe Garibaldi', '1807 – 1882', e('Giuseppe') - 0.1, e('1807-1882.') - 0.1,
                                                     items, frise=False, y_titre=130, y0=760, pas=300), fond_blanc=True)
construire()

from sous_titres import CHUNKS
film.st = SousTitres(film, CHUNKS)

# ------------------------------------------------------------------ commandes (reprises de films/darwin)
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
            ag = fn.agr() if hasattr(fn, 'agr') else 1
            print(f'{a:7.2f} {b:7.2f} {b - a:5.2f} {getattr(fn, "cle", "-"):14s} ×{ag:.2f}')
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
        open(f'{OUT}/garibaldi.srt', 'w', encoding='utf-8').write('\n'.join(lignes)); print(f'{OUT}/garibaldi.srt', len(lignes))
    elif cmd == 'video':
        film.rendre(f'{OUT}/garibaldi', AUDIO, OUT)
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
            fr = Photo(img('koelman'), *KOEL).frame(0.5); fr.alpha_composite(degrade_bas())
            ouverture(fr, 10.0, 0.0, 'Giuseppe Garibaldi', 'Le héros des deux mondes', taille_min=96)
            fr.convert('RGB').save(f'{OUT}/vignette.jpg', quality=92)
            nom = 'vignette.usage.json'
        REGT = {r['sha256']: r for r in REG.values()}
        def kind(p, h): return 'carte' if REGT.get(h, {}).get('categorie', '') == 'carte' else 'visuel'
        chemins = sorted(set(USED.values())) if cmd == 'usage' else [R(IMG['koelman'])]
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
