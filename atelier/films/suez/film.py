"""Le canal de Suez — Le raccourci qui a changé la carte du monde (reprise du 17/12/2026, Guidelines V1.17).

Squelette de films/garibaldi (lui-même issu de films/victor-hugo). Texte : script V7 validé par l'éditeur, mot pour mot ;
voix Vivienne (une requête, 17/12/2026), minutage mot à mot minutage_vivienne.json ; archives de la NASA, du Rijksmuseum,
de la Wellcome Collection, de l'album « Voyage pittoresque à travers l'isthme de Suez » (1870) et du Nationaal Archief
(droits commerciaux vérifiés, registre) ; cartes originales sur fond Natural Earth (MAP-0001) là où elles expliquent
les routes ; musique score.py.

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
MAGS = {'f1': os.path.join(BIB, '..', 'culture-scroll-bibliotheque-fichiers-1'), 'f2': os.path.join(BIB, '..', 'culture-scroll-bibliotheque-fichiers-2')}
OUT = os.environ.get('VH_OUT', '/home/claude/films/suez/out')
AUDIO = os.environ.get('VH_AUDIO', '/home/claude/films/suez/mix.wav')
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ ressources (registre, statut VÉRIFIÉ exigé)
REG = {r['id']: r for r in csv.DictReader(open(os.path.join(BIB, 'registre.csv'), encoding='utf-8'))}
USED = {}
def R(rid):
    r = REG[rid]
    if r['statut'] != 'VÉRIFIÉ': raise SystemExit(f'{rid} n’est pas VÉRIFIÉ ({r["statut"]})')
    if r['fichier']:
        mag, rel = r['fichier'].split(':', 1); p = os.path.join(MAGS[mag], rel)
    else: p = os.path.join('/home/claude', r['fichier_original'])   # fonds Natural Earth régénérés par setup.sh
    USED[rid] = p
    return p
from ressources import IMG
def img(k): return R(IMG[k])

MIN = json.load(open(os.path.join(ICI, 'minutage_vivienne.json')))
DUREE = json.load(open(os.path.join(ICI, 'audio_vivienne.json')))['duree']
TOTAL = DUREE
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

# ------------------------------------------------------------------ outils de plan (contrôle des visages : charte § 8.3)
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

def photo(key, c0, z0, c1=None, z1=None, sur=None, visage=NON_DECLARE, zone=None):
    ph = cached(('ph', key, c0, z0, c1, z1, zone), lambda: Photo(img(key), c0, z0, c1, z1, zone=zone))
    avance = lambda t, ts, te: smooth(clamp((t - ts) / (te - ts)))
    def fn(t, ts, te):
        fr = ph.frame(avance(t, ts, te))
        if sur: sur(fr, t)
        return fr
    fn.cle = key; fn.agr = lambda: ph.b * max(ph.z0, ph.z1)
    _visages(fn, visage, ph.ecran, avance)
    return fn

def plan(t0, t1, key, c0, z0, c1=None, z1=None, sur=None, visage=NON_DECLARE, zone=None):
    film.plan(t0, t1, photo(key, c0, z0, c1, z1, sur, visage, zone))

def ET(titre, sous, t0, t1, **k): return lambda fr, t: etiquette(fr, t, t0, t1, titre, sous, **k)
def ET_SUR(titre, sous, t0, t1, **k):
    """Étiquette posée sur le film (et non sur le plan) : elle reste lisible pendant le fondu de sortie."""
    film.sur(t0, t1, ET(titre, sous, t0, t1, **k))
def DT(t0, txt, leg=None, t1=None, **k): return lambda fr, t: date(fr, t, t0, txt, leg, None, base=1180, t1=t1, **k)
def tous(*fs):
    def f(fr, t):
        for g in fs: g(fr, t)
    return f

# zones utiles (hors marges, filets et légendes gravées)
Z_CHALOUF = (0.035, 0.035, 0.965, 0.835)
Z_RIOU = (0.012, 0.012, 0.988, 0.988)
V_LESSEPS = (0.36, 0.16, 0.66, 0.47)   # PHO-0145

# ------------------------------------------------------------------ cartes (Natural Earth, MAP-0001)
def _blanc_bas(fr):
    """Aucun élément cartographique derrière les sous-titres : fondu blanc sous y ≈ 1300."""
    m = cached('blancbas', lambda: Image.fromarray(np.array([[int(255 * smooth((y - 1250) / 70))] * W for y in range(H)], np.uint8)))
    fr.alpha_composite(Image.merge('RGBA', (*Image.new('RGB', (W, H), BLANC).split(), m)))
def _cam(C, fr, t, ts, te, lon, lat, dz=0.025):
    z = 1.0 + dz * clamp((t - ts) / (te - ts)); x, y = C.P(lon, lat)
    fr = fr.transform((W, H), Image.EXTENT, (x - x / z, y - y / z, x - x / z + W / z, y - y / z + H / z), Image.BICUBIC).convert('RGBA')
    return fr, (lambda px, py: (x + (px - x) * z, y + (py - y) * z))
def _fond(C, nom):
    def mk():
        img('terres'); return C.reduire(C.fond())
    return Image.fromarray(cached(('fond', nom), mk).astype(np.uint8)).convert('RGBA')
def _chemin(C, pts, p):
    P = [C.P(*q) for q in pts]; L = [math.dist(a, b) for a, b in zip(P, P[1:])]; reste = p * sum(L); Q = [P[0]]
    for a, b, l in zip(P, P[1:], L):
        if reste <= 0: break
        f = min(1, reste / l); Q.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)); reste -= l
    return Q
def _trace(fr, C, pts, p, col=NOIR, a=1.0, w=7):
    if p <= 0 or a <= 0: return
    Q = _chemin(C, pts, p)
    if len(Q) < 2: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).line(Q, fill=col + (int(255 * a),), width=w, joint='curve')
    fr.alpha_composite(lay)
def _texte(fr, txt, x, y, a=1.0, taille=36, col=GRIS, centre=True):
    if a <= 0: return
    f = F(taille, 560); lay = cached(('ctx', txt, taille, col), lambda: text_layer(txt, f, col))
    put(fr, lay, x - (text_width(txt, f) / 2 if centre else 0), y, a)
def _fleche(fr, C, pts, p, col, a=1.0, w=12):
    """Flèche épaisse (mouvement de troupes) : tracé progressif puis pointe triangulaire."""
    if p <= 0 or a <= 0: return
    Q = _chemin(C, pts, p)
    if len(Q) < 2: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); c = col + (int(255 * a),)
    (x0, y0), (x1, y1) = Q[-2], Q[-1]; ang = math.atan2(y1 - y0, x1 - x0); L = 34
    base = (x1 - L * 0.8 * math.cos(ang), y1 - L * 0.8 * math.sin(ang))
    d.line(Q[:-1] + [base], fill=c, width=w, joint='curve')
    d.polygon([(x1, y1), (x1 - L * math.cos(ang - 0.5), y1 - L * math.sin(ang - 0.5)), (x1 - L * math.cos(ang + 0.5), y1 - L * math.sin(ang + 0.5))], fill=c)
    fr.alpha_composite(lay)

# Cadre « Europe – Afrique – Inde » (route du Cap, route de Suez, détour des pétroliers)
CA = Carte(27.0, 0.0, 8.6, yc=890)
MARSEILLE, BOMBAY, PORTSAID, SUEZ = (5.37, 43.30), (72.83, 18.95), (32.30, 31.26), (32.55, 29.95)
ROUTE_CAP = [MARSEILLE, (2.5, 38.6), (-5.6, 35.95), (-12.0, 31.0), (-18.5, 21.0), (-19.5, 12.0), (-12.5, 3.0), (-2.0, -6.0), (8.0, -20.0),
             (15.5, -32.5), (19.5, -36.0), (26.0, -35.2), (35.0, -29.5), (40.5, -21.0), (42.0, -14.5), (45.5, -9.5), (54.0, 1.0), (64.0, 12.0), BOMBAY]
ROUTE_SUEZ = [MARSEILLE, (8.2, 39.5), (11.2, 37.7), (18.0, 34.8), (26.0, 33.0), PORTSAID, SUEZ, (33.9, 27.5), (37.0, 22.3),
              (40.2, 16.8), (42.6, 13.6), (43.4, 12.55), (46.0, 12.3), (51.5, 12.6), (60.0, 15.0), BOMBAY]
GOLFE, ROTTERDAM = (50.2, 26.7), (4.1, 51.95)
ROUTE_PETROLE_CAP = [GOLFE, (53.0, 26.2), (56.3, 26.6), (58.5, 23.0), (59.0, 17.5), (53.0, 5.0), (46.0, -9.0), (42.0, -14.5), (40.5, -21.0),
                     (35.0, -29.5), (26.0, -35.2), (19.5, -36.0), (15.5, -32.5), (8.0, -20.0), (-2.0, -6.0), (-12.5, 3.0), (-19.5, 12.0),
                     (-18.5, 21.0), (-13.0, 31.0), (-10.8, 38.0), (-10.5, 43.5), (-5.5, 48.3), (-1.5, 50.0), (2.0, 51.2), ROTTERDAM]

def carte_cap():
    """« Autrefois, pour aller de Marseille à Bombay, les navires devaient contourner l'Afrique par le cap de
    Bonne-Espérance. Près de vingt mille kilomètres. Jusqu'à trois mois de voyage. » Marseille au mot, puis Bombay ;
    route tracée de « contourner » à « Bonne-Espérance » ; distance et durée en légende, au mot."""
    T = lambda m: wt('cap', m)
    def fn(t, ts, te):
        fr = _fond(CA, 'A')
        _trace(fr, CA, ROUTE_CAP, ease((t - (T('navires') - 0.1)) / (T('Bonne-Espérance.') + 0.6 - T('navires') + 0.1)))
        fr, X = _cam(CA, fr, t, ts, te, 27.0, 5.0)
        for nom, (lon, lat), cote, t0 in (('Marseille', MARSEILLE, 'gauche', T('Marseille') - 0.1), ('Bombay', BOMBAY, 'gauche', T('Bombay,') - 0.1)):
            x, y = X(*CA.P(lon, lat)); carte_point(fr, x, y, nom, cote, fade(t, t0, 0.4))
        x, y = X(*CA.P(19.5, -36.0)); _texte(fr, 'cap de Bonne-Espérance', x, y + 22, fade(t, T('cap') - 0.1, 0.4), taille=34, col=NOIR)
        _blanc_bas(fr)
        carte_titre(fr, t, ts + 0.1, 'Avant le canal')
        carte_legende(fr, [(NOIR, 'Près de 20 000 km', fade(t, T('Près') - 0.1, 0.45)), (NOIR, 'Jusqu’à 3 mois de voyage', fade(t, T("Jusqu'à") - 0.1, 0.45))])
        return fr
    fn.cle = 'terres'; fn.agr = lambda: 1.0
    return fn

def carte_suez():
    """« De Marseille à Bombay, le voyage prend désormais environ un mois. » La route du Cap reste en gris clair ;
    la route par Suez est tracée en noir ; durée en légende sur « environ un mois »."""
    T = lambda m: wt('ouverture', m)
    def fn(t, ts, te):
        fr = _fond(CA, 'A')
        _trace(fr, CA, ROUTE_CAP, 1.0, col=(200, 196, 188), w=5)
        _trace(fr, CA, ROUTE_SUEZ, ease((t - (ts + 0.3)) / (T('mois.') - ts - 0.2)))
        fr, X = _cam(CA, fr, t, ts, te, 30.0, 25.0)
        for nom, (lon, lat), cote in (('Marseille', MARSEILLE, 'gauche'), ('Suez', PORTSAID, 'droite'), ('Bombay', BOMBAY, 'gauche')):
            x, y = X(*CA.P(lon, lat)); carte_point(fr, x, y, nom, cote, fade(t, ts + 0.1, 0.4))
        _blanc_bas(fr)
        carte_titre(fr, t, ts + 0.1, 'Après 1869')
        carte_legende(fr, [(NOIR, 'Par Suez : environ 1 mois', fade(t, T('environ') - 0.1, 0.45)), ((200, 196, 188), 'Par le cap : jusqu’à 3 mois', fade(t, ts + 0.4, 0.45))])
        return fr
    fn.cle = 'terres'; fn.agr = lambda: 1.0
    return fn

def carte_fermeture():
    """« La guerre des Six Jours le ferme en 1967. Pendant huit ans, les pétroliers reprennent la route du cap. »
    Le canal barré (corail) au mot « ferme » ; route des pétroliers du Golfe vers l'Europe par le Cap, tracée de
    « pétroliers » à « cap »."""
    T = lambda m: wt('fermeture', m)
    def fn(t, ts, te):
        fr = _fond(CA, 'A')
        _trace(fr, CA, ROUTE_PETROLE_CAP, ease((t - (T('pétroliers') - 0.1)) / (T('cap.') + 0.8 - T('pétroliers') + 0.1)))
        fr, X = _cam(CA, fr, t, ts, te, 27.0, 5.0)
        a = fade(t, T('ferme') - 0.1, 0.4); x, y = X(*CA.P(32.4, 30.6))
        if a > 0:
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); c = CORAIL + (int(255 * a),)
            d.line((x - 22, y - 22, x + 22, y + 22), fill=c, width=10); d.line((x - 22, y + 22, x + 22, y - 22), fill=c, width=10)
            fr.alpha_composite(lay)
            _texte(fr, 'Canal fermé', x - 34 - text_width('Canal fermé', F(36, 560)), y - 26, a, taille=36, col=NOIR, centre=False)
        for nom, (lon, lat), cote, t0 in (('Golfe Persique', GOLFE, 'droite', T('pétroliers') - 0.1), ('Europe', ROTTERDAM, 'droite', T('pétroliers') - 0.1)):
            x, y = X(*CA.P(lon, lat)); carte_point(fr, x, y, nom, cote, fade(t, t0, 0.4))
        _blanc_bas(fr)
        carte_titre(fr, t, ts + 0.1, 'Le canal fermé')
        carte_legende(fr, [(CORAIL, 'Canal fermé de 1967 à 1975', fade(t, T('ferme') - 0.1, 0.45)), (NOIR, 'Route des pétroliers par le cap', fade(t, T('route') - 0.1, 0.45))])
        return fr
    fn.cle = 'terres'; fn.agr = lambda: 1.0
    return fn

# Isthme de Suez (projet de 1854-1859)
CI = Carte(32.4, 30.6, 380, yc=760)
CANAL = [(32.305, 31.255), (32.31, 31.05), (32.30, 30.85), (32.32, 30.68), (32.30, 30.59), (32.34, 30.50), (32.38, 30.40),
         (32.47, 30.30), (32.53, 30.20), (32.57, 30.08), (32.56, 29.93)]
def carte_isthme():
    """« Saïd Pacha, de relier la Méditerranée à la mer Rouge. Il faut ouvrir un passage de cent soixante-quatre
    kilomètres en plein désert. » Mers nommées, puis le tracé du canal de Port-Saïd à Suez, de « ouvrir » à
    « kilomètres », et sa longueur."""
    T = lambda m: wt('projet', m)
    def fn(t, ts, te):
        fr = _fond(CI, 'I')
        _trace(fr, CI, CANAL, ease((t - (T('ouvrir') - 0.1)) / (T('kilomètres') + 0.2 - T('ouvrir') + 0.1)), w=9)
        fr, X = _cam(CI, fr, t, ts, te, 32.4, 30.6)
        x, y = X(*CI.P(31.75, 31.42)); _texte(fr, 'Méditerranée', x, y, fade(t, ts + 0.1, 0.45), taille=42)
        x, y = X(*CI.P(32.95, 29.55)); _texte(fr, 'mer Rouge', x, y, fade(t, ts + 0.3, 0.45), taille=42)
        x, y = X(*CI.P(33.15, 30.55)); _texte(fr, 'désert', x, y, fade(t, T('désert.') - 0.1, 0.45), taille=38)
        for nom, (lon, lat), cote in (('Port-Saïd', PORTSAID, 'droite'), ('Suez', SUEZ, 'gauche')):
            x, y = X(*CI.P(lon, lat)); carte_point(fr, x, y, nom, cote, fade(t, T('ouvrir') - 0.1, 0.4), taille=40)
        a = fade(t, T('soixante-quatre') - 0.1, 0.45); x, y = X(*CI.P(32.30, 30.62))
        put(fr, cached('164', lambda: text_layer('164 km', F(56, 620), NOIR)), x - text_width('164 km', F(56, 620)) - 30, y - 34, a)
        _blanc_bas(fr)
        carte_titre(fr, t, ts + 0.1, 'L’isthme de Suez')
        return fr
    fn.cle = 'terres'; fn.agr = lambda: 1.0
    return fn

# Crise de Suez, 1956
CS = Carte(33.0, 30.2, 150, yc=760)
def carte_crise():
    """« Après un accord secret avec Paris et Londres, Israël envahit le Sinaï. La France et le Royaume-Uni
    interviennent à leur tour. Sous la pression internationale, les trois pays se retirent. » Offensive israélienne
    (corail) sur « envahit » ; débarquement franco-britannique à Port-Saïd (canard) sur « interviennent » ;
    les deux flèches s'effacent sur « retirent »."""
    T = lambda m: wt('crise', m)
    ISR = [(34.45, 30.9), (33.8, 30.55), (32.75, 30.45)]
    ISR2 = [(34.9, 29.6), (34.0, 29.0), (33.0, 28.95), (32.75, 29.6)]
    DEB = [(32.35, 32.55), (32.32, 31.95), (32.31, 31.40)]
    def fn(t, ts, te):
        fr = _fond(CS, 'S')
        _trace(fr, CS, CANAL, 1.0, w=6)
        fo = 1 - 0.8 * smooth((t - (T('retirent.') - 0.1)) / 0.6)
        p1 = ease((t - (T('envahit') - 0.1)) / 1.0); p2 = ease((t - (T('interviennent') - 0.1)) / 0.9)
        _fleche(fr, CS, ISR, p1, CORAIL, fo); _fleche(fr, CS, ISR2, p1, CORAIL, fo); _fleche(fr, CS, DEB, p2, CANARD, fo)
        fr, X = _cam(CS, fr, t, ts, te, 33.0, 30.2)
        x, y = X(*CS.P(33.75, 29.35)); _texte(fr, 'SINAÏ', x, y, fade(t, T('Sinaï.') - 0.15, 0.45), taille=44, col=NOIR)
        x, y = X(*CS.P(35.05, 31.35)); _texte(fr, 'ISRAËL', x, y, fade(t, T('Israël') - 0.1, 0.45), taille=40, col=NOIR)
        x, y = X(*CS.P(30.9, 29.2)); _texte(fr, 'ÉGYPTE', x, y, fade(t, ts + 0.2, 0.45), taille=40, col=NOIR)
        x, y = X(*CS.P(31.3, 31.85)); _texte(fr, 'Méditerranée', x, y, fade(t, ts + 0.2, 0.45), taille=38)
        for nom, (lon, lat), cote in (('Port-Saïd', PORTSAID, 'gauche'), ('Suez', SUEZ, 'gauche'), ('Le Caire', (31.24, 30.04), 'dessous')):
            x, y = X(*CS.P(lon, lat)); carte_point(fr, x, y, nom, cote, fade(t, ts + 0.2, 0.4))
        _blanc_bas(fr)
        carte_titre(fr, t, ts + 0.1, 'La crise de Suez')
        put(fr, cached('c1956', lambda: text_layer('octobre – novembre 1956', F(42, 460), GRIS)), 72, 336, fade(t, ts + 0.3, 0.5))
        carte_legende(fr, [(CORAIL, 'Offensive israélienne', fade(t, T('envahit') - 0.1, 0.45) * fo),
                           (CANARD, 'Débarquement franco-britannique', fade(t, T('interviennent') - 0.1, 0.45) * fo)])
        return fr
    fn.cle = 'terres'; fn.agr = lambda: 1.0
    return fn

# Routes d'aujourd'hui (Golfe et Asie vers l'Europe)
CB = Carte(58.0, 25.0, 7.2, yc=860)
SHANGHAI = (121.6, 31.0)
ROUTE_GOLFE = [GOLFE, (53.0, 26.2), (56.3, 26.6), (58.5, 23.0), (57.0, 17.0), (51.5, 13.4), (46.0, 12.4), (43.4, 12.55), (42.6, 13.6),
               (40.2, 16.8), (37.0, 22.3), (33.9, 27.5), SUEZ, PORTSAID, (26.0, 33.0), (18.0, 34.8), (11.2, 37.4), (2.0, 37.4), (-5.6, 35.95),
               (-9.8, 37.5), (-10.0, 43.5), (-5.5, 48.3), (-1.5, 50.0), (2.0, 51.2), ROTTERDAM]
ROUTE_ASIE = [SHANGHAI, (122.5, 28.0), (119.8, 24.4), (115.0, 20.5), (110.0, 12.0), (105.5, 3.5), (103.8, 1.2), (100.5, 3.8), (97.0, 6.2),
              (88.0, 5.8), (80.5, 5.4), (73.0, 9.0), (60.0, 13.6), (51.5, 13.4), (46.0, 12.4), (43.4, 12.55)]
def carte_aujourdhui():
    """« Le pétrole du Golfe et les conteneurs venus d'Asie empruntent aujourd'hui le canal pour gagner l'Europe. »
    Route du pétrole (corail) sur « pétrole », route des conteneurs (canard) sur « conteneurs » ; les deux rejoignent
    la mer Rouge, Suez et l'Europe."""
    T = lambda m: wt('aujourdhui', m)
    def fn(t, ts, te):
        fr = _fond(CB, 'B')
        _trace(fr, CB, ROUTE_ASIE, ease((t - (T('conteneurs') - 0.1)) / 1.6), col=CANARD)
        _trace(fr, CB, ROUTE_GOLFE, ease((t - (T('pétrole') - 0.1)) / (T("l'Europe.") + 0.4 - T('pétrole') + 0.1)), col=CORAIL)
        fr, X = _cam(CB, fr, t, ts, te, 58.0, 25.0)
        for nom, (lon, lat), cote, t0 in (('Golfe', GOLFE, 'droite', T('Golfe') - 0.1), ('Asie', SHANGHAI, 'gauche', T("d'Asie") - 0.1),
                                          ('Suez', PORTSAID, 'droite', T('canal') - 0.1), ('Europe', ROTTERDAM, 'droite', T("l'Europe.") - 0.1)):
            x, y = X(*CB.P(lon, lat)); carte_point(fr, x, y, nom, cote, fade(t, t0, 0.4))
        _blanc_bas(fr)
        carte_titre(fr, t, ts + 0.1, 'Aujourd’hui')
        carte_legende(fr, [(CORAIL, 'Pétrole du Golfe', fade(t, T('pétrole') - 0.1, 0.45)), (CANARD, 'Conteneurs venus d’Asie', fade(t, T('conteneurs') - 0.1, 0.45))])
        return fr
    fn.cle = 'terres'; fn.agr = lambda: 1.0
    return fn

def schema_agrandir():
    """« L'Égypte doit élargir et approfondir le canal. » Coupe transversale schématique (sans échelle ni chiffre) :
    le profil du canal s'élargit sur « élargir », se creuse sur « approfondir » ; un pétrolier à pleine charge, dont la
    coque dépassait le fond, y trouve sa place. Schéma original de l'atelier."""
    T = lambda m: wt('fermeture', m)
    def fn(t, ts, te):
        fr = Image.new('RGBA', (W, H), BLANC + (255,)); d = ImageDraw.Draw(fr)
        pe = ease((t - (T('élargir') - 0.1)) / 0.7); pp = ease((t - (T('approfondir') - 0.1)) / 0.7)
        yl = 760                                              # niveau de l'eau
        dx = 130 * pe; dy = 170 * pp
        top, bot, prof = 210 + dx, 100 + dx, 190 + dy        # demi-largeurs en surface et au fond, profondeur
        cx = W / 2
        d.line((cx - top - 30, yl, cx + top + 30, yl), fill=CANARD, width=4)
        # pétrolier à pleine charge (coque immergée profonde), dessiné AVANT le terrain : tant que le canal est trop
        # étroit et trop peu profond, la coque disparaît dans les berges et le fond
        hl, tir = 170, 330
        d.polygon([(cx - hl, yl - 70), (cx + hl, yl - 70), (cx + hl - 20, yl + tir), (cx - hl + 20, yl + tir)], fill=NOIR)
        d.rectangle((cx + hl - 100, yl - 150, cx + hl - 35, yl - 70), fill=NOIR)
        g0 = yl - 60
        d.polygon([(0, g0), (cx - top - 60, g0), (cx - bot, yl + prof), (cx - bot, 1240), (0, 1240)], fill=TERRE)
        d.polygon([(W, g0), (cx + top + 60, g0), (cx + bot, yl + prof), (cx + bot, 1240), (W, 1240)], fill=TERRE)
        d.rectangle((cx - bot, yl + prof, cx + bot, 1240), fill=TERRE)
        a = fade(t, T('élargir') - 0.1, 0.4)
        if a > 0:
            for s in (-1, 1):
                x0 = cx + s * (top + 70); x1 = x0 + s * 70
                d.line((x0, yl - 110, x1, yl - 110), fill=CORAIL, width=8)
                d.polygon([(x1 + s * 18, yl - 110), (x1, yl - 126), (x1, yl - 94)], fill=CORAIL)
            _texte(fr, 'Élargir', cx, yl - 230, a, taille=52, col=NOIR)
        b = fade(t, T('approfondir') - 0.1, 0.4)
        if b > 0:
            y0 = yl + prof + 20
            d.line((cx, y0, cx, y0 + 60), fill=CORAIL, width=8); d.polygon([(cx, y0 + 80), (cx - 16, y0 + 60), (cx + 16, y0 + 60)], fill=CORAIL)
            _texte(fr, 'Approfondir', cx, y0 + 100 if y0 + 160 < 1240 else y0 - 300, b, taille=52, col=NOIR)
        _blanc_bas(fr)
        carte_titre(fr, t, ts + 0.1, 'Agrandir le canal')
        put(fr, cached('coupe', lambda: text_layer('coupe schématique, sans échelle', F(42, 460), GRIS)), 72, 336, fade(t, ts + 0.3, 0.5))
        return fr
    fn.cle = 'schema'; fn.agr = lambda: 1.0
    return fn

def carton_1956():
    """« En 1956, le président Nasser la nationalise. Il veut reprendre les péages pour financer le barrage
    d'Assouan. » Carton allégé (correction de l'éditeur du 31/12/2026, version de travail) : seulement la date et le nom
    de Nasser, à l'instant où il est prononcé ; la voix et les sous-titres expliquent la nationalisation et Assouan.
    Aucune image de Nasser aux droits établis à ce jour (photo Commons de 1955 : CC0 déclaré par le seul déposant,
    filigrane du musée ; actualités Universal du 30/07/1956 : « Restricted - Possibly », copyright, à la NARA)."""
    T = lambda m: wt('crise', m)
    def fn(t, ts, te):
        fr = Image.new('RGBA', (W, H), FOND_DOC + (255,))
        date(fr, t, T('1956,') - 0.1, '1956', None, None, base=900, sombre=True)
        a = fade(t, T('Nasser') - 0.1, 0.45)
        put(fr, cached('c56n', lambda: text_layer('Gamal Abdel Nasser', F(64, 560), NOIR)), 156, 980 + 10 * (1 - a), a)
        return fr
    fn.cle = 'carton'; fn.agr = lambda: 1.0
    return fn

# ------------------------------------------------------------------ chiffre final (rapport annuel 2025 de l'Autorité du canal)
def chiffres(t0, t1):
    T = lambda m: wt('aujourdhui', m)
    def f(fr, t):
        fo = 1 - smooth((t - (t1 - 0.4)) / 0.4)
        if fo <= 0: return
        fr.alpha_composite(veil_layer((0, 640, 1000, 1290), op=0.42 * fo, rad=60))
        ga = 1 - smooth((t - (t1 - 0.4)) / 0.4)
        put(fr, cached('pres', lambda: text_layer('Près de', F(60, 520), BLANC, SH_LEGENDE)), 158, 790, fade(t, t0, 0.45) * ga)
        date(fr, t, t0, '13 000', 'navires en 2025', None, base=1070, t1=t1)
    return f
def cadence(t0, t1):
    def f(fr, t):
        fo = 1 - smooth((t - (t1 - 0.4)) / 0.4)
        if fo <= 0: return
        fr.alpha_composite(veil_layer((0, 640, 1000, 1290), op=0.42 * fo, rad=60))
        put(fr, cached('cad', lambda: text_layer('Un passage toutes les', F(60, 520), BLANC, SH_LEGENDE)), 158, 790, fade(t, t0, 0.45) * fo)
        date(fr, t, t0, '41 min', 'en moyenne', None, base=1070, t1=t1)
    return f

def construire():
    """Découpage de la reprise (17/12/2026 ; Guidelines V1.17 § 8.2, § 9.1, § 10) : une image, une séquence ; chaque
    coupe sur les mots qui justifient l'image (relevé : controle/coupes.txt)."""
    w = wt
    # 1. accroche : navires en attente (Landsat, 27 mars 2021), puis le canal, trait étroit dans le désert
    a1, a2 = cut('accroche', 'Pendant'), cut('accroche', 'Comment')
    plan(0.0, a1, 'eo2021', (0.45, 0.50), 1.0, (0.45, 0.50), 1.08,
         sur=ET('Golfe de Suez', '27 mars 2021, vu par satellite', 2.9, a1 + 0.1), visage=None)
    plan(a1, a2, 'eo2021', (0.42, 0.63), 2.0, (0.42, 0.63), 2.12,
         sur=ET('Navires en attente', 'au sud du canal', a1 + 0.2, a2 + 0.1), visage=None)
    t_tit = S('titre') - 0.15; t_fin_tit = w('titre', 'monde.', end=True) + 0.35; c0 = cut('cap', 'Autrefois', d=0.3)
    plan(a2, t_tit - 0.25, 'iss2023', (0.42, 0.46), 1.0, (0.42, 0.46), 1.08,
         sur=ET('Le canal de Suez', 'vu de la Station spatiale, 2023', w('accroche', 'passage') - 0.1, t_tit - 0.15), visage=None)
    def ouv(fr, t):
        g = fade(t, t_tit, 0.4) * (1 - fade(t, t_fin_tit, 0.6))
        if g > 0:
            d = degrade_bas().copy(); d.putalpha(d.getchannel('A').point(lambda v: int(v * g))); fr.alpha_composite(d)
            tmp = Image.new('RGBA', fr.size, (0, 0, 0, 0)); ouverture(tmp, t, t_tit, 'Le canal de Suez', 'Le raccourci qui a changé la carte du monde', taille_min=110)
            if g < 1: tmp.putalpha(tmp.getchannel('A').point(lambda v: int(v * g)))
            fr.alpha_composite(tmp)
    plan(t_tit - 0.25, c0, 'portsaid', (0.42, 0.45), 1.0, (0.42, 0.45), 1.06, sur=ouv, visage=None, zone=Z_RIOU)
    # 2. la route du Cap (carte)
    p0 = cut('projet', 'Au', d=0.3)
    film.plan(c0, p0, carte_cap(), fond_blanc=True)
    # 3. Lesseps (Nadar), puis l'isthme (carte)
    p1 = cut('projet', 'Il')
    plan(p0, p1, 'lesseps', (0.51, 0.46), 1.1, (0.51, 0.46), 1.18,
         sur=ET('Ferdinand de Lesseps', 'diplomate français', w('projet', 'Ferdinand') - 0.1, p1 + 0.1), visage=V_LESSEPS)
    k0 = cut('chantier', 'Le', d=0.3)
    film.plan(p1 - 0.0, k0, carte_isthme(), fond_blanc=True)
    # 4. le chantier : la tranchée de Chalouf (trois cadrages), puis remorqueur et chalands
    k1, k2, k3 = cut('chantier', 'Des'), cut('chantier', 'Sous'), cut('chantier', 'compagnie', d=0.3)
    plan(k0, k1, 'chalouf', (0.42, 0.60), 1.6, (0.42, 0.60), 1.68, zone=Z_CHALOUF,
         visage=None)
    film.sur(k0 + 0.1, k1 + 0.5, DT(k0 + 0.1, '1859', 'Début du chantier', t1=k1 + 0.5))
    plan(k1, k2, 'chalouf', (0.20, 0.62), 1.9, (0.20, 0.62), 2.0, zone=Z_CHALOUF,
         sur=ET('Chantier de Chalouf', 'gravure, vers 1864', w('chantier', 'paysans') - 0.1, k2 + 0.1, y0=1100), visage=None)
    plan(k2, k3, 'chalouf', (0.33, 0.55), 1.45, (0.33, 0.55), 1.55, zone=Z_CHALOUF,
         visage=None)
    film.sur(w('chantier', "l'Égypte") - 0.1, k3 + 0.5, DT(w('chantier', "l'Égypte") - 0.1, '1864', 'Fin des réquisitions', t1=k3 + 0.5))
    o0 = cut('ouverture', 'Le', d=0.3)
    plan(k3, o0, 'chalands', (0.66, 0.40), 1.3, (0.66, 0.40), 1.37, zone=Z_RIOU,
         sur=ET('Chantier du canal', 'remorqueur à vapeur, 1869', w('chantier', 'compagnie') + 0.2, o0 + 0.1, y0=1100), visage=None)
    # 5. l'ouverture (1869) : arrivée des navires, route par Suez, vapeurs, voilier, voile et vapeur
    o1, o2, o3, o4 = cut('ouverture', 'De'), cut('ouverture', 'raccourci', d=0.3), cut('ouverture', 'Les'), cut('ouverture', 'Sur')
    plan(o0, o1, 'inaug', (0.50, 0.76), 1.9, (0.50, 0.76), 2.0, zone=Z_RIOU,
         visage=None)
    film.sur(o0 + 0.1, o1 + 0.5, DT(o0 + 0.1, '1869', 'Ouverture du canal', t1=o1 + 0.5))
    film.plan(o1, o2, carte_suez(), fond_blanc=True)
    plan(o2, o3, 'vapeurs', (0.36, 0.76), 2.4, (0.36, 0.76), 2.5, zone=Z_RIOU, visage=None)
    ET_SUR('Vapeurs dans le canal', '1869', o2 + 0.05, o3 + 0.3, y0=1100)
    plan(o3, o4, 'voilier', (0.62, 0.42), 1.4, (0.62, 0.42), 1.5, zone=Z_RIOU,
         sur=ET('Un voilier dans le canal', '1869', o3 + 0.25, o4 + 0.1, y0=1100), visage=None)
    r0 = cut('crise', 'Les', d=0.3)
    plan(o4, r0, 'voile_vapeur', (0.22, 0.70), 2.1, (0.40, 0.70), 2.1, zone=Z_RIOU, visage=None)
    # 6. la compagnie (siège de Port-Saïd, 1948), 1875, 1956, la crise, le canal gardé par l'Égypte
    r1, r2, r3 = cut('crise', 'En'), cut('crise', 'Français'), cut('crise', 'En', 2)
    plan(r0, r1, 'compagnie', (0.42, 0.67), 1.5, (0.42, 0.67), 1.57, visage=None)
    ET_SUR('Port-Saïd', 'siège de la Compagnie du canal (1948)', r0 + 0.1, r1 + 0.35, y0=1100)
    plan(r1, r2, 'compagnie', (0.47, 0.66), 2.1, (0.47, 0.66), 2.2,
         sur=DT(w('crise', '1875,') - 0.1, '1875', 'Parts vendues au Royaume-Uni', t1=r2 + 0.15), visage=None)
    plan(r2, r3, 'compagnie', (0.62, 0.64), 1.7, (0.62, 0.64), 1.78, visage=None)
    r4 = cut('crise', 'Après')
    film.plan(r3, r4, carton_1956(), fond_blanc=True)
    r5 = cut('crise', "L'Égypte", 2)
    film.plan(r4, r5, carte_crise(), fond_blanc=True)
    f0 = cut('fermeture', 'La', d=0.07)    # la carte du canal fermé arrive avec « La guerre des Six Jours »
    # « L'Égypte garde le canal. » : vue d'archive du canal (paquebot dans le canal, 1948 ; date de la photo affichée,
    # distincte de 1956). Remplace le portrait de Mahmoud Younès (1963) à la demande de l'éditeur (31/12/2026).
    plan(r5, f0, 'orontes', (0.55, 0.46), 1.2, (0.55, 0.46), 1.27, visage=None)
    ET_SUR('Le canal de Suez', 'photographie de 1948', r5 + 0.05, f0 + 0.35, y0=1100)
    # 7. la fermeture (1967-1975) : carte, pétroliers géants, réouverture, agrandissement
    f1, f2, f3 = cut('fermeture', 'Pour'), cut('fermeture', 'Quand'), cut('fermeture', "L'Égypte")
    film.plan(f0, f1, carte_fermeture(), fond_blanc=True)
    plan(f1, f2, 'melania1', (0.62, 0.67), 1.7, (0.62, 0.67), 1.78,
         sur=ET('Un pétrolier géant', 'le Melania, 1968', f1 + 0.2, f2 + 0.1, y0=1100), visage=None)
    plan(f2, f3, 'melania2', (0.50, 0.67), 1.7, (0.50, 0.67), 1.78,
         sur=DT(w('fermeture', '1975,') - 0.1, '1975', 'Réouverture du canal', t1=f3 + 0.15), visage=None)
    j0 = cut('aujourdhui', 'Le', d=0.3)
    film.plan(f3, j0, schema_agrandir(), fond_blanc=True)
    # 8. aujourd'hui : les routes, le convoi de Port-Saïd, le chiffre de 2025
    j1, j2 = cut('aujourdhui', 'Plus'), cut('aujourdhui', 'En')
    film.plan(j0, j1, carte_aujourdhui(), fond_blanc=True)
    q9 = cut('retenir', 'Ce', d=0.30)
    plan(j1, j2, 'convoi', (0.42, 0.50), 1.0, (0.42, 0.50), 1.08,
         sur=ET('Port-Saïd', 'convoi sortant du canal, 2006', j1 + 0.3, j2 + 0.1, y0=1100), visage=None)
    tc = w('aujourdhui', 'Ça') - 0.1
    plan(j2, q9, 'convoi', (0.44, 0.55), 1.6, (0.44, 0.55), 1.72,
         sur=tous(chiffres(w('aujourdhui', '2025,') - 0.1, tc + 0.3), cadence(tc + 0.3, q9 + 0.2)), visage=None)
    # 9. ce qu'il faut retenir (la voix dit les phrases)
    e = lambda x, occ=1: wt('retenir', x, occ)
    items = [('1869', 'Suez raccourcit la route maritime', 'entre l’Europe et l’Asie.', e('1869.')),
             ('1956', 'L’Égypte nationalise la compagnie', 'et garde la maîtrise du passage.', e('1956.')),
             ('Aujourd’hui', 'Pétrole du Golfe et marchandises', 'd’Asie passent encore par Suez.', e("Aujourd'hui."))]
    t_f = e('Ce') - 0.1
    film.plan(q9, DUREE + 1, lambda t, ts, te: fiche(t, t_f, 'Le canal de Suez', 'de la Méditerranée à la mer Rouge', e('retenir.') - 0.1, e('retenir.') + 0.2,
                                                     items, frise=True, y_titre=130, y0=760, pas=300), fond_blanc=True)
construire()

from sous_titres import CHUNKS
film.st = SousTitres(film, CHUNKS)
# Recalage sur la parole réellement prononcée (correction du 31/12/2026, du retrait de 1956 au passage à 1967) :
# débuts et fins de parole mesurés sur l'enveloppe de vo/crise.wav et vo/fermeture.wav (fenêtres de 10 ms, seuil 3 %
# du maximum ; voix placée à 0 ms près dans mix.wav, vérifié par corrélation). Même avance que le moteur (0,08 s).
PAROLE_MESUREE = {
    'Sous la pression internationale,': (96.55, 97.92),
    'les trois pays se retirent.': (98.23, 99.34),
    'L’Égypte garde le canal.': (99.77, 101.09),
    'La guerre des Six Jours|le ferme en 1967.': (101.76, None),
}
for _s in film.st.subs:
    _m = PAROLE_MESUREE.get('|'.join(_s['lines']))
    if _m:
        _s['t0'] = _m[0] - 0.08
        if _m[1] is not None: _s['t1'] = _m[1] + 0.30
for _a, _b in zip(film.st.subs, film.st.subs[1:]):
    if _b['t0'] - _a['t1'] < 0.5: _a['t1'] = _b['t0']

# ------------------------------------------------------------------ commandes (reprises de films/garibaldi)
def planche(times=None, nom='planche'):
    P = sorted(film.plans, key=lambda s: s[0])
    ts = times or [round(x, 2) for a, b, _, _ in P for x in (a + 0.2, (a + b) / 2, b - 0.2)]
    th = [film.frame(t).resize((216, 384), Image.LANCZOS) for t in ts]
    n = 12; rows = math.ceil(len(th) / n)
    pl = Image.new('RGB', (n * 220, rows * 410), BLANC); d = ImageDraw.Draw(pl)
    for i, (t, im) in enumerate(zip(ts, th)):
        x, y = (i % n) * 220, (i // n) * 410; pl.paste(im, (x, y)); d.text((x + 4, y + 388), f'{t:.1f}', font=F(18, 500), fill=NOIR)
    pl.save(f'{OUT}/{nom}.jpg', quality=88); print(f'{OUT}/{nom}.jpg', len(ts))

def vignette_img():
    fr = Photo(img('portsaid'), (0.42, 0.45), 1.0, zone=Z_RIOU).frame(0.5); fr.alpha_composite(degrade_bas())
    ouverture(fr, 10.0, 0.0, 'Le canal de Suez', 'Le raccourci qui a changé la carte du monde', taille_min=110)
    return fr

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
        open(f'{OUT}/suez.srt', 'w', encoding='utf-8').write('\n'.join(lignes)); print(f'{OUT}/suez.srt', len(lignes))
    elif cmd == 'video':
        film.rendre(f'{OUT}/suez', AUDIO, OUT)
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
            vignette_img().convert('RGB').save(f'{OUT}/vignette.jpg', quality=92)
            nom = 'vignette.usage.json'
        REGT = {r['sha256']: r for r in REG.values()}
        def kind(p, h): return 'carte' if REGT.get(h, {}).get('categorie', '') == 'carte' else 'visuel'
        chemins = sorted(set(USED.values())) if cmd == 'usage' else [R(IMG['portsaid'])]
        res = [dict(chemin=p, sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest()) for p in chemins]
        for x in res: x['type'] = kind(x['chemin'], x['sha256'])
        res.append(dict(chemin=POLICE, sha256=hashlib.sha256(open(POLICE, 'rb').read()).hexdigest(), type='police'))
        u = {'ressources': res, 'textes': sorted(TXT)}
        if cmd == 'usage':
            P = sorted(film.plans, key=lambda s: s[0])
            def scene(t): return max((k for k in MIN if MIN[k]['debut'] <= t + 0.3), key=lambda k: MIN[k]['debut'], default='accroche')
            u['plans'] = [dict(image=os.path.basename(R(IMG[fn.cle])), t0=round(a, 2), t1=round(b, 2), scene=scene(a), credit=None)
                          for a, b, fn, _ in P if getattr(fn, 'cle', None) in IMG]
        json.dump(u, open(f'{OUT}/{nom}', 'w'), ensure_ascii=False, indent=0)
        print(nom, len(res), 'ressources,', len(TXT), 'textes')
