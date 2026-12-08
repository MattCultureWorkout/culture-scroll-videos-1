"""Cartes et animation pédagogiques de « La guerre froide » (charte : da/charte.py, Carte ; DIRECTION_ARTISTIQUE.md § 9).

Couleurs constantes tout le film, sans signification morale : bleu canard = États-Unis et leurs alliés,
corail = Union soviétique et pays sous sa domination ; terre = pays neutres ou non alignés.
Quatre fonds seulement : Europe (blocs, rideau de fer, Allemagne, effondrement de 1989), vue polaire (dissuasion,
puis disparition de l'URSS), Caraïbes (Cuba, deux échelles), Asie (guerres indirectes).
Chaque fonction `etat_*` renvoie l'image d'un état de l'animation (0 ≤ p ≤ 1 : progression) ; le film les anime."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..'))
from da.charte import (W, H, CORAIL, CANARD, SAFRAN, TERRE, BLANC, NOIR, GRIS, FILET, F, Carte, cached, text_layer,
                       put, carte_titre, carte_legende, carte_point, pastille, ease, clamp)
from shapely.geometry import shape, box, mapping, Point

BLOCS = os.path.join(ICI, 'donnees', 'blocs.geojson')
def feats(): return cached('gf_blocs', lambda: json.load(open(BLOCS))['features'])
def sel(cls=None, noms=None):
    return [f for f in feats() if (cls is None or f['properties']['cls'] == cls) and (noms is None or f['properties']['nom'] in noms)]
LEG_BLOCS = lambda a=1, b=1, c=1: [(CANARD, 'Alliés des États-Unis', a), (CORAIL, 'Domination soviétique', b),
                                     (TERRE, 'Pays neutres ou non alignés', c)]
def blanc_terre(): return Image.new('RGB', (W, H), BLANC)

def tirets(d, pts, col, w, on=22, off=14):
    """Polyligne en tirets (blocus)."""
    L = [0] + list(np.cumsum([math.dist(a, b) for a, b in zip(pts, pts[1:])]))
    s = 0.0
    while s < L[-1]:
        e = min(s + on, L[-1]); seg = []
        for a, b, la, lb in zip(pts, pts[1:], L, L[1:]):
            for u in (s, e):
                pass
        def at(x):
            for a, b, la, lb in zip(pts, pts[1:], L, L[1:]):
                if la <= x <= lb: f = (x - la) / max(lb - la, 1e-9); return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            return pts[-1]
        seg = [at(s)] + [p for p, l in zip(pts, L) if s < l < e] + [at(e)]
        d.line(seg, fill=col, width=w); s += on + off

def fleche(d, pts, col, w=8, tete=30):
    d.line(pts, fill=col, width=w, joint='curve')
    (x0, y0), (x1, y1) = pts[-2], pts[-1]; a = math.atan2(y1 - y0, x1 - x0)
    d.polygon([(x1 + 6 * math.cos(a), y1 + 6 * math.sin(a)), (x1 - tete * math.cos(a - 0.45), y1 - tete * math.sin(a - 0.45)),
               (x1 - tete * math.cos(a + 0.45), y1 - tete * math.sin(a + 0.45))], fill=col)

def bezier(p0, p1, p2, n=60, jusqu_a=1.0):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])
            for u in np.linspace(0, jusqu_a, max(2, int(n * jusqu_a)))]

def lignes(geom):
    g = geom['coordinates']
    return [g] if geom['type'] == 'LineString' else g

def nom(fr, x, y, txt, taille=42, col=NOIR, wght=560, centre=True, a=1.0, droite=False):
    f = F(taille, wght); lay = cached(('gf_nom', txt, taille, col, wght), lambda: text_layer(txt, f, col))
    w = ImageDraw.Draw(Image.new('L', (1, 1))).textlength(txt, font=f)
    put(fr, lay, x - (w if droite else w / 2 if centre else 0), y - taille * 0.62, a)

def derouler(fs):
    """Coupe à l'antiméridien (la pointe de la Tchoukotka au-delà de 180° est omise : hors cadre dans tous les plans)."""
    from shapely.geometry import MultiPolygon
    b = box(-179.99, -89, 179.99, 89); out = []
    for f in fs:
        g = shape(f['geometry']).buffer(0).intersection(b)
        parts = [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.bounds[2] - q.bounds[0] < 180]
        out.append({'geometry': mapping(MultiPolygon(parts))})
    return out

def legende(fr, items, y=1560):
    """carte_legende de la charte ; le carré « terre » reçoit un filet gris pour rester visible sur les terres."""
    carte_legende(fr, items, y)
    d = ImageDraw.Draw(fr)
    for i, (col, txt, a) in enumerate(items):
        if col == TERRE and a > 0: d.rectangle((72, y + 8 + i * 66, 111, y + 47 + i * 66), outline=GRIS + (int(255 * a),), width=2)

# ====================================================================== 1. Europe divisée
EUR = Carte(15.0, 51.0, 21.5, yc=1010)
def europe_calques():
    C = EUR; M0 = C.fond()
    M1 = C.aplat(M0, sel('neutre'), TERRE)
    M1 = C.aplat(M1, sel('ouest'), CANARD)
    M1 = C.aplat(M1, sel('est') + derouler(sel('urss')), CORAIL)
    return M0, M1
def etat_europe(p_blocs=1.0, p_rideau=0.0, chute=()):
    """p_blocs : apparition des aplats ; p_rideau : tracé du rideau de fer du nord au sud ;
    chute : noms des pays dont le régime communiste tombe (retour à la couleur terre, 1989)."""
    M0, M1 = cached('gf_eur', lambda: tuple(EUR.reduire(m) for m in europe_calques()))
    arr = M0 + (M1 - M0) * p_blocs
    if chute:
        Mc = cached(('gf_chute', tuple(chute)), lambda: EUR.reduire(EUR.aplat(EUR.aplat(europe_calques()[1],
                    sel(noms=list(chute)), TERRE), sel(noms=['RFA']), CANARD)))
        arr = Mc
    fr = Image.fromarray(arr.astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(fr)
    if p_rideau > 0:
        L = sel('rideau')[0]['geometry']; lat_min = 55.5 - (55.5 - 39.0) * ease(p_rideau)
        for l in lignes(L):
            seg = [EUR.P(*q) for q in l if q[1] >= lat_min]
            if len(seg) > 1: d.line(seg, fill=NOIR, width=7, joint='curve')
    carte_titre(fr, 0, -1, 'L’Europe divisée')
    legende(fr, LEG_BLOCS(p_blocs, p_blocs, p_blocs), y=1560)
    if p_rideau > 0.6:
        x, y = EUR.P(15.2, 56.0); nom(fr, x, y, 'Rideau de fer', 44, NOIR, 620, a=clamp((p_rideau - 0.6) / 0.3))
    return fr

# ====================================================================== 2. Allemagne divisée, Berlin
ALL = Carte(11.0, 51.0, 74, yc=1060)
def etat_allemagne(p=1.0, berlin=1.0):
    def calques():
        C = ALL; M0 = C.fond()
        M1 = C.aplat(M0, sel('neutre'), TERRE); M1 = C.aplat(M1, sel('ouest'), CANARD); M1 = C.aplat(M1, sel('est') + derouler(sel('urss')), CORAIL)
        return C.reduire(M1)
    M = cached('gf_all', calques)
    fr = Image.fromarray(M.astype(np.uint8)).convert('RGBA')
    x, y = ALL.P(8.6, 50.4); nom(fr, x, y, 'RFA', 64, BLANC, 640, a=p)
    nom(fr, x, y + 62, 'Allemagne de l’Ouest', 36, BLANC, 480, a=p)
    x, y = ALL.P(12.9, 51.15); nom(fr, x, y + 40, 'RDA', 64, BLANC, 640, a=p)
    nom(fr, x, y + 102, 'Allemagne de l’Est', 36, BLANC, 480, a=p)
    bx, by = ALL.P(13.40, 52.52)
    if berlin > 0:
        pastille(fr, bx, by, 13, NOIR, berlin); nom(fr, bx + 26, by, 'Berlin', 46, NOIR, 620, centre=False, a=berlin)
    carte_titre(fr, 0, -1, 'L’Allemagne divisée')
    return fr

# ====================================================================== 3. Vue polaire : dissuasion, puis fin de l'URSS
POL_C, POL_S, POL_LON0 = (540, 870), 11.0, -95.0      # États-Unis en bas, URSS en haut, face à face par le pôle Nord
def PP(lon, lat):
    r = (90 - lat) * POL_S; a = math.radians(lon - POL_LON0)
    return POL_C[0] + r * math.sin(a), POL_C[1] + r * math.cos(a)
def _poly_pol(d, g, col, k):
    for poly in Carte.polys(g):
        pts = [tuple(v * k for v in PP(*q[:2])) for q in poly[0]]
        if len(pts) > 2: d.polygon(pts, fill=col); d.line(pts + [pts[0]], fill=BLANC, width=2 * k)
def polaire_calques():
    k = 2; hemi = box(-180, 8, 180, 90)
    def fond():
        im = Image.new('RGB', (W * k, H * k), BLANC); d = ImageDraw.Draw(im)
        for f in json.load(open('/home/claude/land10.geojson'))['features']:
            g = shape(f['geometry']).buffer(0).intersection(hemi)
            if not g.is_empty:
                for poly in Carte.polys(mapping(g)):
                    pts = [tuple(v * k for v in PP(*q[:2])) for q in poly[0]]
                    if len(pts) > 2: d.polygon(pts, fill=TERRE)
        return im
    M0 = fond()
    def plus(im, fs, col):
        im = im.copy(); d = ImageDraw.Draw(im)
        for f in fs:
            g = shape(f['geometry']).buffer(0).intersection(hemi)
            if not g.is_empty: _poly_pol(d, mapping(g), col, k)
        return im
    usa = [f for f in json.load(open('/home/claude/countries10.geojson'))['features'] if f['properties']['name'] == 'United States of America']
    M1 = plus(plus(M0, usa, CANARD), derouler(sel('urss')), CORAIL)
    M2 = plus(plus(M0, usa, CANARD), sel('rep'), CORAIL)          # républiques séparées par le filet blanc
    rd = lambda m: np.asarray(m.resize((W, H), Image.LANCZOS), np.float32)
    return rd(M1), rd(M2)
def etat_dissuasion(p_ouest=1.0, p_est=1.0, notion=0.0):
    """p_ouest / p_est : progression des deux trajectoires, tracées EN MÊME TEMPS (aucun des deux n'est l'agresseur)."""
    M1, _ = cached('gf_pol', polaire_calques)
    fr = Image.fromarray(M1.astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(fr)
    wa, mo = PP(-77.04, 38.90), PP(37.62, 55.75)
    for p, a, b, c in ((p_ouest, wa, mo, (wa[0] - 190, (wa[1] + mo[1]) / 2)), (p_est, mo, wa, (mo[0] + 190, (wa[1] + mo[1]) / 2))):
        if p > 0: fleche(d, bezier(a, c, b, jusqu_a=ease(p)), NOIR, 8)
    carte_point(fr, *wa, 'Washington', 'dessous'); carte_point(fr, *mo, 'Moscou', 'droite')
    x, y = PP(-100, 45); nom(fr, x, y, 'États-Unis', 46, BLANC, 640)
    x, y = PP(80, 58); nom(fr, x, y, 'URSS', 52, BLANC, 640)
    carte_titre(fr, 0, -1, 'La dissuasion nucléaire')
    return fr
def etat_fin_urss(p=1.0):
    M1, M2 = cached('gf_pol', polaire_calques)
    fr = Image.fromarray((M1 + (M2 - M1) * p).astype(np.uint8)).convert('RGBA')
    x, y = PP(-100, 45); nom(fr, x, y, 'États-Unis', 46, BLANC, 640)
    lab = [('Russie', 95, 63), ('Ukraine', 31, 49), ('Kazakhstan', 67, 48)]
    for n, lo, la in lab:
        x, y = PP(lo, la); nom(fr, x, y, n, 36, BLANC, 560, a=clamp((p - 0.5) * 2))
    x, y = PP(80, 58); nom(fr, x, y, 'URSS', 52, BLANC, 640, a=clamp(1 - p * 2))
    carte_titre(fr, 0, -1, 'La fin de l’URSS')
    return fr

# ====================================================================== 4. Cuba (deux échelles)
CUB = Carte(-81.0, 27.5, 52, yc=880)
SITES = [(-83.1, 22.7), (-82.6, 22.9), (-80.0, 22.6), (-79.6, 22.3)]      # sites de missiles (approx. : San Cristóbal, Guanajay, Sagua la Grande, Remedios)
def cercle_geo(lon, lat, km, n=180):
    R = 6371.0; d = km / R; la1, lo1 = math.radians(lat), math.radians(lon); out = []
    for i in range(n + 1):
        b = 2 * math.pi * i / n
        la2 = math.asin(math.sin(la1) * math.cos(d) + math.cos(la1) * math.sin(d) * math.cos(b))
        lo2 = lo1 + math.atan2(math.sin(b) * math.sin(d) * math.cos(la1), math.cos(d) - math.sin(la1) * math.sin(la2))
        out.append((math.degrees(lo2), math.degrees(la2)))
    return out
def missile(d, x, y, col, s=1.0):
    d.polygon([(x, y - 26 * s), (x + 9 * s, y - 8 * s), (x + 9 * s, y + 18 * s), (x - 9 * s, y + 18 * s), (x - 9 * s, y - 8 * s)], fill=col)
def etat_cuba(missiles=1.0, portee=0.0, blocus=0.0, retrait=0.0):
    def calques():
        C = CUB; M0 = C.fond()
        usa = [f for f in json.load(open('/home/claude/countries10.geojson'))['features'] if f['properties']['name'] in ('United States of America',)]
        cuba = [f for f in json.load(open('/home/claude/countries10.geojson'))['features'] if f['properties']['name'] == 'Cuba']
        M1 = C.aplat(M0, usa, CANARD)
        return C.reduire(M1), cuba
    M, cuba = cached('gf_cub', calques)
    fr = Image.fromarray(M.astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(fr, 'RGBA')
    if portee > 0:
        pts = [CUB.P(*q) for q in cercle_geo(-82.9, 22.8, 2000)]
        tirets(d, pts, CORAIL + (int(255 * portee),), 7)
    if blocus > 0:
        pts = [CUB.P(*q) for q in cercle_geo(-79.5, 22.0, 900)][int(180 * 0.18): int(180 * 0.18) + int(180 * 0.62 * ease(blocus))]
        if len(pts) > 1: tirets(d, pts, NOIR, 6)
    a = missiles * (1 - retrait)
    for x, y in SITES:
        if a > 0: missile(d, *CUB.P(x, y), CORAIL + (int(255 * a),), 1.4)
    wa = CUB.P(-77.04, 38.90); carte_point(fr, *wa, 'Washington', 'droite')
    mi = CUB.P(-80.19, 25.76); carte_point(fr, *mi, 'Miami', 'droite')
    x, y = CUB.P(-78.6, 21.0); nom(fr, x, y + 60, 'Cuba', 52, NOIR, 640)
    x, y = CUB.P(-89.0, 33.5); nom(fr, x, y, 'États-Unis', 52, BLANC, 640)
    carte_titre(fr, 0, -1, 'La crise de Cuba')
    if portee > 0.3: legende(fr, [(CORAIL, 'Portée des missiles soviétiques', portee)], y=1560)
    if blocus > 0.5: x, y = CUB.P(-73.2, 24.6); nom(fr, x, y, 'Blocus', 44, NOIR, 620, a=clamp((blocus - 0.5) * 2))
    return fr
MON = Carte(-32.0, 36.0, 7.6, yc=1000)
def etat_compromis(p_cuba=1.0, p_turquie=1.0):
    """Le compromis : retrait des missiles de Cuba et, par un accord secret, des missiles américains de Turquie."""
    def calques():
        C = MON; M0 = C.fond(); cc = json.load(open('/home/claude/countries10.geojson'))['features']
        M1 = C.aplat(M0, [f for f in cc if f['properties']['name'] in ('United States of America', 'Canada')] , TERRE)
        M1 = C.aplat(M1, [f for f in cc if f['properties']['name'] == 'United States of America'], CANARD)
        M1 = C.aplat(M1, sel('ouest'), CANARD)
        M1 = C.aplat(M1, sel('est') + derouler(sel('urss')), CORAIL)
        return C.reduire(M1)
    M = cached('gf_mon', calques)
    fr = Image.fromarray(M.astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(fr, 'RGBA')
    cx, cy = MON.P(-79.5, 22.0); tx, ty = MON.P(27.2, 38.4)
    missile(d, cx, cy - 40, CORAIL + (int(255 * (1 - p_cuba)),), 1.3)
    missile(d, tx, ty + 70, CANARD + (int(255 * (1 - p_turquie)),), 1.3)
    nom(fr, cx, cy + 40, 'Cuba', 44, NOIR, 640); nom(fr, tx, ty + 130, 'Turquie', 44, NOIR, 640)
    carte_titre(fr, 0, -1, 'Le compromis')
    return fr

# ====================================================================== 5. Guerres indirectes
ASI = Carte(97.0, 32.0, 14.0, yc=960)
CONFLITS = [('Corée', '1950 – 1953', 127.5, 38.3, 'gauche'), ('Vietnam', '1955 – 1975', 106.0, 16.0, 'droite'),
            ('Afghanistan', '1979 – 1989', 66.0, 33.9, 'droite')]
def etat_monde(n=3):
    def calques():
        C = ASI; M0 = C.fond(); M1 = C.aplat(M0, derouler(sel('urss')), CORAIL)
        return C.reduire(M1)
    M = cached('gf_asi', calques)
    fr = Image.fromarray(M.astype(np.uint8)).convert('RGBA')
    x, y = ASI.P(90, 60); nom(fr, x, y, 'URSS', 52, BLANC, 640)
    for i, (n_, dt, lo, la, cote) in enumerate(CONFLITS[:n]):
        x, y = ASI.P(lo, la); pastille(fr, x, y, 22, SAFRAN); pastille(fr, x, y, 9, NOIR)
        if cote == 'droite': nom(fr, x + 36, y - 8, n_, 46, NOIR, 640, centre=False); nom(fr, x + 36, y + 42, dt, 36, GRIS, 500, centre=False)
        elif cote == 'gauche': nom(fr, x - 36, y - 8, n_, 46, NOIR, 640, centre=False, droite=True); nom(fr, x - 36, y + 42, dt, 36, GRIS, 500, centre=False, droite=True)
        else: nom(fr, x, y + 60, n_, 46, NOIR, 640); nom(fr, x, y + 110, dt, 36, GRIS, 500)
    carte_titre(fr, 0, -1, 'Des guerres indirectes')
    return fr

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, 'apercus')
    os.makedirs(out, exist_ok=True)
    etats = [('01_europe_blocs', lambda: etat_europe(1, 0)), ('02_europe_rideau', lambda: etat_europe(1, 1)),
             ('03_allemagne', lambda: etat_allemagne()), ('04_dissuasion', lambda: etat_dissuasion(1, 1)),
             ('05_cuba_proximite', lambda: etat_cuba(1, 0, 0)), ('06_cuba_portee', lambda: etat_cuba(1, 1, 0)),
             ('07_cuba_blocus', lambda: etat_cuba(1, 0.35, 1)), ('08_compromis', lambda: etat_compromis(0.5, 0.0)),
             ('09_guerres', lambda: etat_monde()), ('10_effondrement', lambda: etat_europe(1, 1, ('Poland', 'Hungary', 'RDA'))),
             ('11_fin_urss', lambda: etat_fin_urss(1))]
    for n, f in etats:
        f().convert('RGB').save(os.path.join(out, n + '.png')); print(n)
