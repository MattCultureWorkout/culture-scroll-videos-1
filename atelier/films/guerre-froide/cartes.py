"""Cartes et schémas de « La guerre froide » (charte : da/charte.py, Carte ; DIRECTION_ARTISTIQUE.md § 9).

Couleurs constantes tout le film, sans signification morale : bleu canard = États-Unis et leurs alliés (OTAN),
corail = Union soviétique et pays sous sa domination (pacte de Varsovie) ; couleur terre = États hors des deux
alliances (neutres, non-alignés) ; Espagne franquiste hachurée de bleu canard (alliée des États-Unis hors OTAN).
Corrections du 08/12/2026 (éditeur) : cartes datées ; cartouches blancs sous titres, légendes et noms (contraste) ;
légende sous le titre, hors de la zone des sous-titres ; tout contenu utile entre y = 150 et y = 1340 (sous-titres à
partir de y = 1352, contrôles du lecteur sous y = 1650) ; Berlin-Ouest matérialisé ; compromis de Cuba explicite ;
dissolution de l'URSS par la couleur et les frontières ; dissuasion traitée en schéma conceptuel.
Chaque fonction `etat_*` renvoie l'image d'un état de l'animation (p de 0 à 1) ; le film les anime."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..'))
from da.charte import (W, H, CORAIL, CANARD, SAFRAN, TERRE, BLANC, NOIR, GRIS, F, Carte, cached, text_layer, put,
                       pastille, ease, clamp, smooth)
from shapely.geometry import shape, box, mapping, MultiPolygon

BLOCS = os.path.join(ICI, 'donnees', 'blocs.geojson')
Y_MAX = 1340                      # bas du contenu utile (sous-titres à partir de 1352)
FOND_CART = (255, 255, 255)       # cartouche blanc à 92 %
def feats(): return cached('gf_blocs', lambda: json.load(open(BLOCS))['features'])
def sel(cls=None, noms=None):
    return [f for f in feats() if (cls is None or f['properties']['cls'] == cls) and (noms is None or f['properties']['nom'] in noms)]
def pays(*noms):
    return [f for f in cached('gf_cc', lambda: json.load(open('/home/claude/countries10.geojson'))['features']) if f['properties']['name'] in noms]

REPUBLIQUES = ['Russia', 'Ukraine', 'Belarus', 'Moldova', 'Lithuania', 'Latvia', 'Estonia', 'Georgia', 'Armenia',
               'Azerbaijan', 'Kazakhstan', 'Uzbekistan', 'Turkmenistan', 'Kyrgyzstan', 'Tajikistan']
def _deroules(noms):
    """Les 15 républiques, prises dans countries10 (MAP-0003) et déroulées à l'antiméridien par Carte.derouler de la
    charte (longitudes décalées de +360° : la Tchoukotka reste d'un seul tenant au-delà de 180°)."""
    return [dict(f, properties={'nom': n}) for n, f in zip(noms, Carte.derouler({'features': [pays(n)[0] for n in noms]})['features'])]
def reps():
    return cached('gf_reps', lambda: _deroules(REPUBLIQUES))
def urss():
    """L'URSS d'un seul tenant : union des républiques déroulées (aucune frontière intérieure)."""
    from shapely.ops import unary_union
    def mk():
        g = unary_union([shape(f['geometry']).buffer(0) for f in reps()]).buffer(0)
        return [{'geometry': mapping(g if g.geom_type == 'MultiPolygon' else MultiPolygon([g]))}]
    return cached('gf_urss', mk)

# ---------------------------------------------------------------- textes en cartouche (contraste garanti)
def largeur(txt, f): return ImageDraw.Draw(Image.new('L', (1, 1))).textlength(txt, font=f)
def cartouche(fr, x0, y0, x1, y1, a=1.0):
    if a <= 0: return
    fr.alpha_composite(Image.new('RGBA', (int(x1 - x0), int(y1 - y0)), FOND_CART + (int(235 * a),)), (int(x0), int(y0)))
def texte(fr, x, y, txt, taille=40, wght=560, col=NOIR, ancre='g', a=1.0, fond=True):
    """Texte posé à (x, y = haut des capitales) ; ancre g (gauche), c (centre), d (droite) ; cartouche blanc si fond."""
    if a <= 0: return
    f = F(taille, wght); w = largeur(txt, f)
    x0 = x - {'g': 0, 'c': w / 2, 'd': w}[ancre]
    x0 = min(max(x0, 64), W - 64 - w)                             # marges latérales de sécurité
    if fond: cartouche(fr, x0 - 12, y - 10, x0 + w + 12, y + taille * 1.02 + 8, a)
    lay = cached(('gf_t', txt, taille, wght, col), lambda: text_layer(txt, f, col))
    put(fr, lay, x0, y - taille * 0.22, a)
def titre(fr, txt, sous=None, a=1.0):
    """Titre Outfit 80/620 noir (x = 70, y = 236) sur cartouche ; sous-titre (date) Outfit 50/480 gris foncé."""
    f = F(80, 620); w = largeur(txt, f); h = 104
    if sous: w = max(w, largeur(sous, F(50, 480)))
    cartouche(fr, 52, 222, 70 + w + 22, 236 + h + (66 if sous else 0), a)
    put(fr, cached(('gf_tit', txt), lambda: text_layer(txt, f, NOIR)), 70, 236 - 14, a)
    if sous: put(fr, cached(('gf_st', sous), lambda: text_layer(sous, F(50, 480), (60, 60, 60))), 72, 236 + 92, a)
def legende(fr, items, y=None, a=1.0):
    """items : [(couleur ou 'hachures', texte, opacité)] ; sous le titre, dans un cartouche commun."""
    items = [it for it in items if it[2] > 0]
    if not items: return
    y = y or 430; f = F(40, 460); w = max(largeur(t, f) for _, t, _ in items); pas = 58
    cartouche(fr, 52, y - 14, 130 + w + 22, y + pas * len(items) + 2, max(i[2] for i in items) * a)
    d = ImageDraw.Draw(fr)
    for i, (col, txt, op) in enumerate(items):
        yy = y + i * pas; op *= a
        if col == 'hachures':
            sq = Image.new('RGBA', (40, 40), TERRE + (int(255 * op),)); ds = ImageDraw.Draw(sq)
            for k in range(-40, 40, 10): ds.line([(k, 40), (k + 40, 0)], fill=CANARD + (int(255 * op),), width=3)
            fr.alpha_composite(sq, (72, yy + 4))
        else:
            fr.alpha_composite(Image.new('RGBA', (40, 40), col + (int(255 * op),)), (72, yy + 4))
            if col == TERRE: d.rectangle((72, yy + 4, 111, yy + 43), outline=GRIS + (int(255 * op),), width=2)
        put(fr, cached(('gf_leg', txt), lambda: text_layer(txt, f, NOIR)), 130, yy - 4, op)

def hachures(im, C, fs, col, pas=9):
    """Hachures diagonales (Espagne : alliée des États-Unis hors OTAN), suréchantillonnées comme les aplats."""
    k = C.k; m = Image.new('L', im.size, 0); dm = ImageDraw.Draw(m)
    for f in fs:
        for poly in C.polys(f['geometry']):
            pts = [tuple(v * k for v in C.P(*p[:2])) for p in poly[0]]
            if len(pts) > 2: dm.polygon(pts, fill=255)
    h = Image.new('RGB', im.size, TERRE); dh = ImageDraw.Draw(h)
    for x in range(-im.size[1], im.size[0], pas * k): dh.line([(x, im.size[1]), (x + im.size[1], 0)], fill=col, width=2 * k)
    im = im.copy(); im.paste(h, (0, 0), m); return im

def tirets(d, pts, col, w, on=22, off=14):
    L = [0] + list(np.cumsum([math.dist(a, b) for a, b in zip(pts, pts[1:])]))
    def at(x):
        for a, b, la, lb in zip(pts, pts[1:], L, L[1:]):
            if la <= x <= lb: f = (x - la) / max(lb - la, 1e-9); return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        return pts[-1]
    s = 0.0
    while s < L[-1]:
        e = min(s + on, L[-1]); d.line([at(s)] + [p for p, l in zip(pts, L) if s < l < e] + [at(e)], fill=col, width=w); s += on + off
def fleche(d, pts, col, w=8, tete=30):
    d.line(pts, fill=col, width=w, joint='curve')
    (x0, y0), (x1, y1) = pts[-2], pts[-1]; a = math.atan2(y1 - y0, x1 - x0)
    d.polygon([(x1 + 6 * math.cos(a), y1 + 6 * math.sin(a)), (x1 - tete * math.cos(a - 0.45), y1 - tete * math.sin(a - 0.45)),
               (x1 - tete * math.cos(a + 0.45), y1 - tete * math.sin(a + 0.45))], fill=col)
def bezier(p0, p1, p2, n=60, jusqu_a=1.0):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0], (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1])
            for u in np.linspace(0, jusqu_a, max(2, int(n * jusqu_a)))]
def missile(d, x, y, col, s=1.0):
    """Pictogramme de missile (corps, ogive, ailerons)."""
    d.polygon([(x, y - 34 * s), (x + 11 * s, y - 14 * s), (x + 11 * s, y + 20 * s), (x + 20 * s, y + 32 * s), (x - 20 * s, y + 32 * s),
               (x - 11 * s, y + 20 * s), (x - 11 * s, y - 14 * s)], fill=col)
def lignes(geom):
    g = geom['coordinates']; return [g] if geom['type'] == 'LineString' else g

def aplats_blocs(C, M0, espagne=True, chute=()):
    M = C.aplat(M0, sel('neutre'), TERRE)
    M = C.aplat(M, sel('ouest'), CANARD)
    M = C.aplat(M, [f for f in sel('est') if f['properties']['nom'] not in chute] + urss(), CORAIL)
    if chute: M = C.aplat(M, [f for f in sel('est') if f['properties']['nom'] in chute], TERRE)
    if espagne: M = hachures(M, C, sel('espagne'), CANARD)
    return M

# ====================================================================== 1. L'Europe divisée (1955) et 1989
EUR = Carte(15.0, 52.0, 17.0, yc=770)
EST = Carte(21.0, 49.5, 36.0, yc=820)                     # 1989 : Europe centrale et orientale, plus grande
LEG_EUR = lambda a=1: [(CANARD, 'OTAN : alliés des États-Unis', a), (CORAIL, 'Pacte de Varsovie : domination soviétique', a),
                       ('hachures', 'Espagne : alliée des États-Unis hors OTAN', a), (TERRE, 'Hors des deux alliances', a)]
def europe_calques():
    M0 = EUR.fond(); Mo = EUR.aplat(M0, sel('ouest'), CANARD); Mo = EUR.aplat(Mo, sel('neutre'), TERRE)
    return EUR.reduire(M0), EUR.reduire(hachures(Mo, EUR, sel('espagne'), CANARD)), EUR.reduire(aplats_blocs(EUR, M0))
def etat_europe(p_blocs=1.0, p_rideau=0.0, p_ouest=None, p_est=None):
    """p_ouest, p_est (film) : l'Ouest puis l'Est prennent leur couleur sur leurs mots ; p_blocs : les deux ensemble."""
    M0, Mo, M1 = cached('gf_eur', europe_calques)
    po = p_blocs if p_ouest is None else p_ouest; pe = p_blocs if p_est is None else p_est
    fr = Image.fromarray((M0 + (Mo - M0) * po + (M1 - Mo) * pe).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(fr)
    p_blocs = pe
    if p_rideau > 0:
        lat_min = 55.0 - (55.0 - 39.5) * ease(p_rideau)
        for l in lignes(sel('rideau')[0]['geometry']):
            seg = [EUR.P(*q) for q in l if q[1] >= lat_min]
            if len(seg) > 1: d.line(seg, fill=NOIR, width=6, joint='curve')
        x, y = EUR.P(-4.5, 47.2); texte(fr, x, y, 'Rideau de fer', 44, 640, a=clamp((p_rideau - 0.5) / 0.3))
        x0, y0 = x + 270, y + 30; x1, y1 = EUR.P(12.6, 48.8)
        if p_rideau > 0.6: fleche(d, [(x0 + 10, y0), (x1 - 6, y1 + 4)], NOIR, 4, 18)
    x, y = EUR.P(45, 57); texte(fr, x, y, 'URSS', 50, 640, BLANC, 'c', a=p_blocs, fond=False)
    titre(fr, 'L’Europe divisée', 'en 1955')
    lg = LEG_EUR(1); legende(fr, [(lg[0][0], lg[0][1], po), (lg[1][0], lg[1][1], pe), (lg[2][0], lg[2][1], po), (lg[3][0], lg[3][1], po)], y=1130)
    return fr
ORDRE_1989 = [('Poland', 'Pologne'), ('Hungary', 'Hongrie'), ('RDA', 'RDA'), ('Bulgaria', 'Bulgarie'),
              ('Tchécoslovaquie', 'Tchécoslovaquie'), ('Romania', 'Roumanie')]
NOM_POS = {'Poland': (19.4, 52.2), 'Hungary': (19.3, 47.1), 'RDA': (12.6, 52.0), 'Bulgaria': (25.3, 42.7),
           'Tchécoslovaquie': (17.2, 49.4), 'Romania': (24.8, 45.8)}
def etat_effondrement(n=6):
    """1989 : les régimes communistes d'Europe de l'Est tombent les uns après les autres (couleur terre)."""
    def calque(i):
        chute = tuple(k for k, _ in ORDRE_1989[:i])
        return cached(('gf_ch', chute), lambda: EST.reduire(aplats_blocs(EST, EST.fond(), chute=chute)))
    i = int(math.floor(n)); f = n - i
    M = calque(i) if f <= 0 or i >= 6 else calque(i) + (calque(i + 1) - calque(i)) * smooth(f)
    fr = Image.fromarray(M.astype(np.uint8)).convert('RGBA')
    for j, (k, nom) in enumerate(ORDRE_1989):
        a = clamp(n - j)
        if a > 0: x, y = EST.P(*NOM_POS[k]); texte(fr, x, y - 20, nom, 40, 620, NOIR, 'c', a=a)
    x, y = EST.P(31, 54.5); texte(fr, x, y, 'URSS', 56, 660, BLANC, 'c', fond=False)
    titre(fr, 'L’Europe de l’Est', 'en 1989')
    legende(fr, [(CORAIL, 'Régime communiste', 1), (TERRE, 'Fin du régime communiste en 1989', 1)], y=1210)
    return fr

# ====================================================================== 2. Allemagne divisée, Berlin-Ouest
ALL = Carte(11.6, 51.5, 74, yc=820)
BER = Carte(13.40, 52.50, 1150, yc=820)
def _berlin_calques(C):
    M0 = C.fond(); M = aplats_blocs(C, M0, espagne=False)
    M = C.aplat(M, sel('berlin_ouest'), CANARD)
    return C.reduire(M)
def etat_allemagne(p_berlin=1.0):
    M = cached('gf_all', lambda: _berlin_calques(ALL))
    fr = Image.fromarray(M.astype(np.uint8)).convert('RGBA')
    x, y = ALL.P(8.7, 50.6); texte(fr, x, y, 'RFA', 64, 640, BLANC, 'c', fond=False); texte(fr, x, y + 76, 'Allemagne de l’Ouest', 36, 500, BLANC, 'c', fond=False)
    x, y = ALL.P(12.6, 51.25); texte(fr, x, y, 'RDA', 64, 640, BLANC, 'c', fond=False); texte(fr, x, y + 76, 'Allemagne de l’Est', 36, 500, BLANC, 'c', fond=False)
    bx, by = ALL.P(13.25, 52.52)
    if p_berlin > 0:
        d = ImageDraw.Draw(fr); d.ellipse((bx - 34, by - 34, bx + 34, by + 34), outline=NOIR + (int(255 * p_berlin),), width=4)
        texte(fr, bx + 46, by - 74, 'Berlin-Ouest', 40, 640, a=p_berlin)
    titre(fr, 'L’Allemagne divisée', 'deux États depuis 1949')
    return fr
def etat_berlin(p_mur=1.0):
    """Zoom : Berlin-Ouest (bleu canard), enclave dans la RDA ; le Mur (1961) entoure Berlin-Ouest."""
    M = cached('gf_ber', lambda: _berlin_calques(BER))
    fr = Image.fromarray(M.astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(fr)
    if p_mur > 0:
        b = shape(sel('berlin_ouest')[0]['geometry'])
        ring = list(max(getattr(b, 'geoms', [b]), key=lambda g: g.area).exterior.coords)
        pts = [BER.P(*q) for q in ring]; n = max(2, int(len(pts) * ease(p_mur)))
        d.line(pts[:n], fill=NOIR, width=7, joint='curve')
    x, y = BER.P(13.25, 52.50); texte(fr, x, y, 'Berlin-Ouest', 52, 640, BLANC, 'c', fond=False)
    x, y = BER.P(13.56, 52.53); texte(fr, x, y, 'Berlin-Est', 52, 640, BLANC, 'c', fond=False)
    x, y = BER.P(13.40, 52.71); texte(fr, x, y, 'RDA', 48, 640, BLANC, 'c', fond=False)
    titre(fr, 'Berlin, 1961', 'le Mur encercle Berlin-Ouest')
    legende(fr, [(NOIR, 'Mur de Berlin (tracé simplifié)', p_mur)], y=430)
    return fr

# ====================================================================== 3. Dissuasion : schéma conceptuel
def etat_dissuasion(p_armes=1.0, p_fleches=1.0, p_equilibre=0.0):
    """Schéma, pas une carte : deux puissances face à face, chacune son arsenal ; une attaque entraînerait une riposte
    (flèches identiques, simultanées, sans trajectoire géographique) ; puis l'équilibre (fléau horizontal)."""
    fr = Image.new('RGBA', (W, H), BLANC + (255,)); d = ImageDraw.Draw(fr)
    yA, yB = 580, 1210                                       # URSS en haut, États-Unis en bas
    for y, col, nom in ((yA, CORAIL, 'URSS'), (yB, CANARD, 'États-Unis')):
        d.rounded_rectangle((150, y - 105, 930, y + 105), 26, fill=col)
        texte(fr, 540, y - 70, nom, 64, 660, BLANC, 'c', fond=False)
        for k in range(5):
            missile(d, 340 + k * 100, y + 52, BLANC + (int(255 * clamp(p_armes * 5 - k)),), 0.9)
    for sens, dx in ((1, -110), (-1, 110)):
        if p_fleches > 0:
            a, b = (540 + dx, yA + 135), (540 + dx, yB - 135)
            if sens == -1: a, b = b, a
            pts = bezier(a, (540 + dx * 1.9, (yA + yB) / 2), b, jusqu_a=ease(p_fleches))
            fleche(d, pts, NOIR, 9, 34)
    if p_fleches > 0.5 and p_equilibre <= 0:
        texte(fr, 540 - 250, 790, 'attaque', 42, 560, NOIR, 'c', a=clamp((p_fleches - 0.5) * 3))
        texte(fr, 540 + 250, 790, 'riposte', 42, 560, NOIR, 'c', a=clamp((p_fleches - 0.5) * 3))
    if p_equilibre > 0:
        e = ease(p_equilibre); ang = (1 - e) * 0.18
        cx, cy, L = 540, (yA + yB) / 2 - 10, 230
        p1 = (cx - L * math.cos(ang), cy - L * math.sin(ang)); p2 = (cx + L * math.cos(ang), cy + L * math.sin(ang))
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
        do.rectangle((cx - 300, cy - 70, cx + 300, cy + 90), fill=BLANC + (int(245 * e),))
        do.line([p1, p2], fill=NOIR + (int(255 * e),), width=10); do.polygon([(cx, cy), (cx - 30, cy + 60), (cx + 30, cy + 60)], fill=NOIR + (int(255 * e),))
        for (x, y), col in ((p1, CORAIL), (p2, CANARD)): do.ellipse((x - 26, y - 26, x + 26, y + 26), fill=col + (int(255 * e),))
        fr.alpha_composite(ov)
    titre(fr, 'La dissuasion nucléaire', 'l’équilibre de la terreur' if p_equilibre > 0 else 'attaque et riposte')
    return fr

# ====================================================================== 4. Cuba
CUB = Carte(-81.5, 27.0, 48, yc=880)
SITES = [(-83.1, 22.7), (-82.6, 22.9), (-80.0, 22.6), (-79.6, 22.3)]   # San Cristóbal, Guanajay, Sagua la Grande, Remedios (approx.)
def cercle_geo(lon, lat, km, n=180):
    R = 6371.0; dd = km / R; la1, lo1 = math.radians(lat), math.radians(lon); out = []
    for i in range(n + 1):
        b = 2 * math.pi * i / n
        la2 = math.asin(math.sin(la1) * math.cos(dd) + math.cos(la1) * math.sin(dd) * math.cos(b))
        lo2 = lo1 + math.atan2(math.sin(b) * math.sin(dd) * math.cos(la1), math.cos(dd) - math.sin(la1) * math.sin(la2))
        out.append((math.degrees(lo2), math.degrees(la2)))
    return out
def etat_cuba(missiles=1.0, distance=0.0, portee=0.0, blocus=0.0):
    def calques():
        M0 = CUB.fond(); M = CUB.aplat(M0, pays('United States of America'), CANARD)
        return CUB.reduire(CUB.aplat(M, pays('Cuba'), (205, 200, 192)))
    fr = Image.fromarray(cached('gf_cub', calques).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(fr, 'RGBA')
    if portee > 0:
        tirets(d, [CUB.P(*q) for q in cercle_geo(-82.9, 22.8, 2000)], CORAIL + (int(255 * portee),), 7)
    if blocus > 0:
        c = cercle_geo(-79.2, 21.8, 800); pts = [CUB.P(*q) for q in c[95:180]]   # arc sud-est → nord, au large de l'île
        pts = pts[:max(2, int(len(pts) * ease(blocus)))]; tirets(d, pts, NOIR, 7)
    for x, y in SITES:
        if missiles > 0: missile(d, *CUB.P(x, y), CORAIL + (int(255 * missiles),), 0.9)
    if distance > 0:
        a, b = CUB.P(-81.78, 24.56), CUB.P(-81.72, 23.15)
        d.line([a, b], fill=NOIR + (int(255 * distance),), width=4)
        for p in (a, b): d.line([(p[0] - 14, p[1]), (p[0] + 14, p[1])], fill=NOIR + (int(255 * distance),), width=4)
        texte(fr, a[0] + 26, (a[1] + b[1]) / 2 - 22, '150 km', 44, 640, a=distance)
    wa = CUB.P(-77.04, 38.90); pastille(fr, *wa, 9, NOIR); texte(fr, wa[0] + 20, wa[1] - 22, 'Washington', 36, 560)
    mi = CUB.P(-80.19, 25.76); pastille(fr, *mi, 9, NOIR); texte(fr, mi[0] + 20, mi[1] - 22, 'Miami', 36, 560)
    x, y = CUB.P(-78.6, 21.2); texte(fr, x, y + 30, 'Cuba', 50, 660, ancre='c')
    x, y = CUB.P(-87.5, 31.2); texte(fr, x, y, 'États-Unis', 52, 660, BLANC, 'c', fond=False)
    x, y = CUB.P(-84.0, 27.3); texte(fr, x, y, 'Floride', 36, 560, BLANC, 'c', fond=False)
    titre(fr, 'La crise de Cuba', 'octobre 1962')
    legende(fr, [(CORAIL, 'Missiles soviétiques et leur portée', max(missiles, portee) if portee > 0 else 0),
                 (NOIR, 'Blocus naval américain', blocus)], y=430)
    return fr
MON = Carte(-28.0, 33.0, 7.4, yc=900)
def etat_compromis(p_cuba=0.0, p_turquie=0.0):
    """Le compromis : missiles soviétiques retirés de Cuba ; missiles américains retirés de Turquie (accord secret)."""
    def calques():
        M0 = MON.fond(); M = MON.aplat(M0, pays('United States of America'), CANARD)
        M = MON.aplat(M, sel('ouest'), CANARD); M = MON.aplat(M, sel('est') + urss(), CORAIL)
        return MON.reduire(MON.aplat(M, pays('Cuba'), (205, 200, 192)))
    fr = Image.fromarray(cached('gf_mon', calques).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(fr, 'RGBA')
    # pictogrammes posés hors des territoires des deux puissances (mer ou pays tiers), reliés au pays par un filet
    for (lon, lat), (ilon, ilat), col, p, nom, ligne2, cote in (
            ((-79.5, 21.8), (-68.0, 21.0), CORAIL, p_cuba, 'Cuba', 'missiles soviétiques', 'g'),
            ((32.5, 39.0), (31.0, 31.0), CANARD, p_turquie, 'Turquie', 'missiles américains', 'd')):
        x, y = MON.P(lon, lat); ix, iy = MON.P(ilon, ilat)
        d.line([(x, y), (ix, iy + 30)], fill=NOIR + (90,), width=3)
        missile(d, ix, iy - 50 * ease(p), col + (int(255 * (1 - ease(p))),), 1.5)
        if p > 0.15:                                                    # croix de retrait
            a = int(255 * clamp((p - 0.15) * 3)); r = 44
            d.line([(ix - r, iy - r), (ix + r, iy + r)], fill=NOIR + (a,), width=9)
            d.line([(ix - r, iy + r), (ix + r, iy - r)], fill=NOIR + (a,), width=9)
        pastille(fr, x, y, 10, NOIR)
        tx = ix + (70 if cote == 'g' else -70)
        texte(fr, tx, iy - 52, nom, 46, 660, ancre=cote)
        texte(fr, tx, iy + 10, ligne2 + (' retirés' if p > 0.4 else ''), 34, 560, ancre=cote)
    titre(fr, 'Le compromis', 'octobre 1962')
    return fr

# ====================================================================== 5. Guerres indirectes
ASI = Carte(98.0, 34.0, 14.0, yc=880)
CONFLITS = [('Corée', '1950 – 1953', 127.5, 38.3, 'g'), ('Vietnam', '1955 – 1975', 106.0, 16.0, 'd'),
            ('Afghanistan', '1979 – 1989', 66.0, 33.9, 'd')]
def etat_monde(n=3):
    M = cached('gf_asi', lambda: ASI.reduire(ASI.aplat(ASI.fond(), urss(), CORAIL)))
    fr = Image.fromarray(M.astype(np.uint8)).convert('RGBA')
    x, y = ASI.P(95, 56); texte(fr, x, y, 'URSS', 56, 660, BLANC, 'c', fond=False)
    for i, (nom, dt, lo, la, cote) in enumerate(CONFLITS):
        a = clamp(n - i)
        if a <= 0: continue
        x, y = ASI.P(lo, la); pastille(fr, x, y, 24 * (0.6 + 0.4 * ease(a)), SAFRAN, a); pastille(fr, x, y, 9, NOIR, a)
        dx = -36 if cote == 'g' else 36; anc = 'd' if cote == 'g' else 'g'
        texte(fr, x + dx, y - 40, nom, 46, 660, ancre=anc, a=a); texte(fr, x + dx, y + 22, dt, 36, 520, (50, 50, 50), ancre=anc, a=a)
    titre(fr, 'Des guerres indirectes', '1950 – 1989')
    return fr

# ====================================================================== 6. Disparition de l'URSS (1991)
EUA = Carte(88.0, 52.0, 6.9, yc=880)
NOMS_REP = {'Russia': ('Russie', 98, 62), 'Ukraine': ('Ukraine', 31.5, 49.0), 'Kazakhstan': ('Kazakhstan', 67, 48.3),
            'Uzbekistan': ('Ouzbékistan', 63.0, 41.3)}      # les autres États se lisent par leurs frontières
def etat_fin_urss(p=1.0):
    """p ∈ [0, 0.4] : les frontières des 15 républiques apparaissent (filets) ; [0.4, 1] : le corail de l'URSS cède
    la place à la couleur terre (États indépendants, frontières en gris foncé) ; noms des principaux États."""
    def calques():
        M0 = EUA.fond(); RP = reps()
        A = EUA.aplat(M0, urss(), CORAIL)                     # URSS d'un seul tenant
        im = A.copy(); d = ImageDraw.Draw(im); k = EUA.k
        for f in RP:
            for poly in EUA.polys(f['geometry']):
                pts = [tuple(v * k for v in EUA.P(*q[:2])) for q in poly[0]]
                if len(pts) > 2: d.line(pts + [pts[0]], fill=BLANC, width=5 * k)
        B = im                                                              # frontières apparues
        im2 = EUA.aplat(M0, RP, (222, 214, 204)); d2 = ImageDraw.Draw(im2)
        for f in RP:
            for poly in EUA.polys(f['geometry']):
                pts = [tuple(v * k for v in EUA.P(*q[:2])) for q in poly[0]]
                if len(pts) > 2: d2.line(pts + [pts[0]], fill=(70, 70, 70), width=2 * k)
        return EUA.reduire(A), EUA.reduire(B), EUA.reduire(im2)
    A, B, C2 = cached('gf_eua', calques)
    u = clamp(p / 0.4); v = clamp((p - 0.4) / 0.6)
    arr = A + (B - A) * smooth(u); arr = arr + (C2 - arr) * smooth(v)
    fr = Image.fromarray(arr.astype(np.uint8)).convert('RGBA')
    x, y = EUA.P(90, 60); texte(fr, x, y, 'URSS', 60, 660, BLANC, 'c', a=1 - smooth(clamp(p / 0.3)), fond=False)
    for k_, (nom, lo, la) in NOMS_REP.items():
        x, y = EUA.P(lo, la); texte(fr, x, y - 16, nom, 36 if k_ != 'Russia' else 52, 620, NOIR, 'c', a=smooth(v), fond=False)
    titre(fr, 'La fin de l’URSS', 'décembre 1991')
    legende(fr, [(CORAIL, 'Union soviétique', 1 - smooth(v) * 0.0 if v < 1 else 0), ((222, 214, 204), '15 États indépendants', smooth(v))], y=430)
    return fr

# ====================================================================== 7. Deux vainqueurs (1945), une seule superpuissance (1991)
# Deux cartes superposées, chacune à son échelle (le format vertical ne permet pas une carte du monde lisible) :
# en haut l'URSS (Eurasie), en bas les États-Unis ; filet gris entre les deux panneaux (échelles différentes).
P_URSS = Carte(97.0, 61.0, 5.4, yc=640)
P_US = Carte(-97.0, 38.5, 11.8, yc=1110)
Y_SEP = 905
def etat_puissances(p_us=1.0, p_urss=1.0, seule=False):
    """1945 : les deux vainqueurs ; 1991 (seule=True) : l'URSS a laissé place à 15 États (couleur terre), les
    États-Unis restent seuls en couleur."""
    def calques():
        H0 = P_URSS.fond(); B0 = P_US.fond(); us = pays('United States of America'); k = P_URSS.k
        RP = reps()
        H1 = P_URSS.aplat(H0, urss(), CORAIL)
        H2 = P_URSS.aplat(H0, RP, (222, 214, 204)); d2 = ImageDraw.Draw(H2)
        for f in RP:
            for poly in P_URSS.polys(f['geometry']):
                pts = [tuple(v * k for v in P_URSS.P(*q[:2])) for q in poly[0]]
                if len(pts) > 2: d2.line(pts + [pts[0]], fill=(70, 70, 70), width=2 * k)
        B1 = P_US.aplat(B0, us, CANARD)
        def mix(top, bas):
            a = np.concatenate([P_URSS.reduire(top)[:Y_SEP], P_US.reduire(bas)[Y_SEP:]], 0); return a
        return mix(H0, B0), mix(H0, B1), mix(H1, B1), mix(H2, B1)
    M00, M01, M11, M21 = cached('gf_puiss', calques)
    if seule: arr = M21
    else: arr = M00 + (M01 - M00) * p_us + (M11 - M01) * p_urss
    fr = Image.fromarray(arr.astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(fr)
    d.line([(0, Y_SEP), (W, Y_SEP)], fill=(150, 150, 150), width=3)
    x, y = P_US.P(-99, 39.5); texte(fr, x, y - 30, 'États-Unis', 60, 660, BLANC, 'c', a=p_us, fond=False)
    if not seule:
        x, y = P_URSS.P(92, 61); texte(fr, x, y - 30, 'URSS', 66, 660, BLANC, 'c', a=p_urss, fond=False)
        titre(fr, 'Deux vainqueurs', 'en 1945')
    else:
        x, y = P_URSS.P(98, 63); texte(fr, x, y - 26, 'Russie', 54, 640, NOIR, 'c', fond=False)
        titre(fr, 'Une seule superpuissance', 'en 1991')
    texte(fr, W - 70, Y_SEP + 18, 'échelles différentes', 30, 460, (90, 90, 90), 'd', fond=False)
    return fr

# ====================================================================== 8. Deux modèles de société (schéma)
MODELES = [('États-Unis', CANARD, ['Capitalisme', 'Démocratie', 'libérale']), ('URSS', CORAIL, ['Communisme', 'Économie', 'contrôlée par', 'l’État', 'Parti unique'])]
def etat_modeles(p_us=(1, 1), p_urss=(1, 1, 1)):
    """Schéma en deux colonnes (Ouest à gauche, Est à droite) ; chaque notion apparaît sur le mot prononcé.
    p_us = (capitalisme, démocratie libérale) ; p_urss = (communisme, économie contrôlée par l'État, parti unique)."""
    fr = Image.new('RGBA', (W, H), BLANC + (255,)); d = ImageDraw.Draw(fr)
    titre(fr, 'Deux modèles opposés')
    blocs = [(70, CANARD, 'États-Unis', [('Capitalisme',), ('Démocratie', 'libérale')], p_us),
             (560, CORAIL, 'URSS', [('Communisme',), ('Économie', 'contrôlée', 'par l’État'), ('Parti unique',)], p_urss)]
    LH, GAP = 70, 64
    for x0, col, nom, notions, ps in blocs:
        d.rounded_rectangle((x0, 480, x0 + 450, 630), 24, fill=col)
        texte(fr, x0 + 225, 522, nom, 62, 660, BLANC, 'c', fond=False)
        y = 700
        for lignes_, p in zip(notions, ps):
            a = ease(clamp(p))
            if a > 0:
                d.rectangle((x0, y + 6, x0 + 10, y + LH * len(lignes_) - 6), fill=col + (int(255 * a),))
                for k, ln in enumerate(lignes_):
                    lay = cached(('gf_mod2', ln), lambda: text_layer(ln, F(56, 580), NOIR))
                    put(fr, lay, x0 + 34 + 14 * (1 - a), y + k * LH - 4, a)
            y += LH * len(lignes_) + GAP
    return fr

# ====================================================================== 9. Gagarine : premier vol habité (schéma, en attendant la photographie)
def etat_orbite(p=1.0):
    """La Terre (arc en bas d'écran), l'orbite en tirets, la capsule Vostok 1 qui avance (12 avril 1961)."""
    fr = Image.new('RGBA', (W, H), BLANC + (255,)); d = ImageDraw.Draw(fr)
    cx, cy, R = 540, 1650, 900
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=TERRE)
    Ro = 1060; a0, a1 = math.radians(200), math.radians(340)
    pts = [(cx + Ro * math.cos(a), cy + Ro * math.sin(a)) for a in np.linspace(a0, a1, 160)]
    tirets(d, pts, NOIR, 5)
    a = a0 + (a1 - a0) * (0.12 + 0.76 * ease(clamp(p))); x, y = cx + Ro * math.cos(a), cy + Ro * math.sin(a)
    pastille(fr, x, y, 26, CORAIL); pastille(fr, x, y, 10, BLANC)
    texte(fr, 540, 930, 'Vostok 1', 60, 660, ancre='c', fond=False)
    texte(fr, 540, 1010, '108 minutes autour de la Terre', 40, 480, (60, 60, 60), 'c', fond=False)
    titre(fr, 'Le premier homme', 'dans l’espace, 12 avril 1961')
    return fr

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, 'apercus')
    os.makedirs(out, exist_ok=True)
    etats = [('01_europe_1955', lambda: etat_europe(1, 0)), ('02_europe_rideau', lambda: etat_europe(1, 1)),
             ('03_allemagne', lambda: etat_allemagne()), ('04_berlin_mur', lambda: etat_berlin(1)),
             ('05_dissuasion_attaque_riposte', lambda: etat_dissuasion(1, 1, 0)), ('06_dissuasion_equilibre', lambda: etat_dissuasion(1, 1, 1)),
             ('07_cuba_150km', lambda: etat_cuba(1, 1, 0, 0)), ('08_cuba_portee', lambda: etat_cuba(1, 0, 1, 0)),
             ('09_cuba_blocus', lambda: etat_cuba(1, 0, 1, 1)), ('10_compromis_debut', lambda: etat_compromis(0, 0)),
             ('11_compromis_fin', lambda: etat_compromis(1, 1)), ('12_guerres', lambda: etat_monde()),
             ('13_effondrement_1989', lambda: etat_effondrement(6)), ('14_fin_urss_frontieres', lambda: etat_fin_urss(0.4)),
             ('15_fin_urss_etats', lambda: etat_fin_urss(1)), ('16_vainqueurs_1945', lambda: etat_puissances()),
             ('17_superpuissance_1991', lambda: etat_puissances(seule=True)), ('18_modeles', lambda: etat_modeles()),
             ('19_orbite', lambda: etat_orbite(0.5)), ('20_europe_ouest', lambda: etat_europe(0, 0, 1, 0))]
    for n, f in etats:
        f().convert('RGB').save(os.path.join(out, n + '.png')); print(n)
