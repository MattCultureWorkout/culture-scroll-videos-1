"""Cartes V2 de « La guerre froide » (retour de l'éditeur du 08/12/2026, soir). Complète cartes.py (V1, inchangée).

- Carte mondiale commune, centrée sur le pôle Nord (projection azimutale équidistante) : les États-Unis en bas, l'URSS
  en haut, face à face par-dessus l'Arctique ; sert au début (1945), à la dissuasion (attaque et riposte par la route
  polaire, la plus courte) et à la fin (1991 : une seule superpuissance).
- Europe → Allemagne → Berlin en un seul mouvement de caméra continu (zoom logarithmique, aucun fondu entre cartes),
  puis les quatre secteurs d'occupation, le regroupement des trois secteurs occidentaux et le Mur.
- Lisibilité : aucun élément cartographique dans la zone des sous-titres (fondu blanc sous y = 1300, `blanc_bas`).
Secteurs de Berlin : géométries reconstruites par l'atelier (limites de districts simplifiées, précision ≈ 1 km),
d'après la carte de référence de German History in Documents and Images (GHDI, « Occupation zones and sectors »)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import shape, mapping, box, Polygon, MultiPolygon
from shapely.ops import unary_union
import cartes as K
from cartes import (W, H, CORAIL, CANARD, SAFRAN, TERRE, BLANC, NOIR, GRIS, F, Carte, cached, clamp, ease, smooth,
                    texte, titre, legende, sel, pays, urss, reps, aplats_blocs, hachures, pastille, tirets, fleche)

Y_SOUS = 1300            # sous ce niveau, la carte s'efface vers le blanc (sous-titres à partir de y = 1352)
def blanc_bas(fr, y0=Y_SOUS, y1=1346):
    """Fondu blanc sous la zone utile : aucune terre, aucun tracé ni aplat derrière les sous-titres."""
    m = np.zeros((H, 1), np.float32); r = np.arange(H)
    m[:, 0] = np.clip((r - y0) / (y1 - y0), 0, 1)
    a = (np.repeat(m, W, 1) * 255).astype(np.uint8)
    fr.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 255)] * 3 + [Image.fromarray(a)]))
    return fr
def mix(c, b=BLANC, f=0.5): return tuple(int(c[i] * (1 - f) + b[i] * f) for i in range(3))

# ====================================================================== 1. Carte mondiale commune (pôle Nord)
class Polaire(Carte):
    """Azimutale équidistante polaire nord : pôle en (W/2, yp) ; méridien lon_bas vers le bas de l'écran ; sc px/degré
    de latitude. Terres découpées au-dessus de lat_min et densifiées (les arêtes deviennent des courbes)."""
    def __init__(self, lon_bas=-98.0, yp=805, sc=8.3, lat_min=-5.0, k=2):
        super().__init__(0, 0, sc, yc=yp, k=k); self.lon_bas, self.yp, self.lat_min = lon_bas, yp, lat_min
    def P(self, lon, lat):
        r = (90.0 - lat) * self.sc; a = math.radians(lon - self.lon_bas)
        return (W / 2 + r * math.sin(a), self.yp + r * math.cos(a))
    def _prep(self, G, cle):
        def mk():
            out = []; clip = box(-540, self.lat_min, 540, 90)
            for f in Carte.derouler(G)['features']:
                g = shape(f['geometry']).buffer(0).intersection(clip)
                if g.is_empty: continue
                g = g.segmentize(1.0)
                gs = [g] if g.geom_type == 'Polygon' else [x for x in getattr(g, 'geoms', []) if x.geom_type == 'Polygon']
                if gs: out.append({'geometry': mapping(MultiPolygon(gs))})
            return {'features': out}
        return cached(('pol', cle, self.lat_min), mk)
    def fond(self):
        import json
        LAND = cached(('land', self.terres), lambda: json.load(open(self.terres)))
        L = self._prep(LAND, 'land')
        im = Image.new('RGB', (W * self.k, H * self.k), BLANC); d = ImageDraw.Draw(im); k = self.k
        for f in L['features']:
            for poly in self.polys(f['geometry']):
                pts = [tuple(v * k for v in self.P(*p[:2])) for p in poly[0]]
                if len(pts) > 2: d.polygon(pts, fill=TERRE)
                for r in poly[1:]:
                    pts = [tuple(v * k for v in self.P(*p[:2])) for p in r]
                    if len(pts) > 2: d.polygon(pts, fill=BLANC)
        return im
    def aplat(self, im, features, col, cle=None):
        fs = self._prep({'features': features}, cle) if cle else features
        return super().aplat(im, fs['features'] if isinstance(fs, dict) else fs, col)

POL = Polaire()
USA = lambda: pays('United States of America')
GRIS_ETATS = (222, 214, 204)
def _pol_calques():
    M0 = POL.fond()
    A = POL.aplat(M0, USA(), CANARD, 'usa')
    A = POL.aplat(A, urss(), CORAIL, 'urss')                                   # 1945 : deux superpuissances
    B = POL.aplat(POL.aplat(M0, USA(), CANARD, 'usa'), reps(), GRIS_ETATS, 'reps')  # 1991 : 15 États
    im = B.copy(); d = ImageDraw.Draw(im); k = POL.k
    for f in POL._prep({'features': reps()}, 'reps')['features']:
        for poly in POL.polys(f['geometry']):
            pts = [tuple(v * k for v in POL.P(*q[:2])) for q in poly[0]]
            if len(pts) > 2: d.line(pts + [pts[0]], fill=(70, 70, 70), width=2 * k)
    return POL.reduire(M0), POL.reduire(A), POL.reduire(im)
def gc(a, b, n=90):
    """Grand cercle (route la plus courte) entre deux points (lon, lat)."""
    (lo1, la1), (lo2, la2) = [(math.radians(x), math.radians(y)) for x, y in (a, b)]
    v = lambda lo, la: np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
    p, q = v(lo1, la1), v(lo2, la2); om = math.acos(np.clip(p @ q, -1, 1)); out = []
    for t in np.linspace(0, 1, n):
        r = (math.sin((1 - t) * om) * p + math.sin(t * om) * q) / math.sin(om)
        out.append((math.degrees(math.atan2(r[1], r[0])), math.degrees(math.asin(r[2]))))
    return out
TIR_URSS, CIBLE_US = (84.0, 56.0), (-82.0, 38.5)      # points symboliques (Sibérie occidentale → Est des États-Unis)
TIR_US, CIBLE_URSS = (-104.0, 45.0), (40.0, 54.5)     # Grandes Plaines → Russie d'Europe
def _ogive(d, pts, col, p, w=7):
    """Trajectoire balistique : tracé plein qui progresse, tête en pastille ; p de 0 à 1."""
    n = max(2, int(len(pts) * ease(p))); seg = pts[:n]
    d.line(seg, fill=col, width=w, joint='curve')
    x, y = seg[-1]; d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=col)
def etat_polaire(p_us=1.0, p_urss=1.0, fin=0.0, attaque=0.0, riposte=0.0, equilibre=0.0, mode='1945', a_pole=1.0):
    """mode '1945' : deux vainqueurs ; 'froide' : face à face par l'Arctique ; 'dissuasion' : attaque puis riposte ;
    '1991' (fin de 0 à 1) : l'URSS laisse place à 15 États, les États-Unis seule superpuissance."""
    M0, A, B = cached('gf2_pol', _pol_calques)
    if mode == '1991': arr = A + (B - A) * smooth(fin)
    else:
        arr = M0 + (A - M0) * 0                                               # apparition par pays (masques)
        mU = cached('gf2_mu', lambda: (np.abs(POL.reduire(POL.aplat(POL.fond(), USA(), (0, 0, 0), 'usa')) - M0).sum(2) > 30)[..., None])
        mR = cached('gf2_mr', lambda: (np.abs(POL.reduire(POL.aplat(POL.fond(), urss(), (0, 0, 0), 'urss')) - M0).sum(2) > 30)[..., None])
        arr = M0 + (A - M0) * (mU * p_us + mR * p_urss)
    fr = Image.fromarray(arr.astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(fr, 'RGBA')
    # pôle Nord et cercle polaire arctique (repères géographiques constants)
    px, py = POL.P(0, 90)
    cerc = [POL.P(l, 66.56) for l in range(0, 361, 3)]
    tirets(d, cerc, (150, 150, 150, int(200 * a_pole)), 2, 10, 10)
    pastille(fr, px, py, 8, NOIR, a_pole); texte(fr, px + 18, py - 20, 'pôle Nord', 34, 560, a=a_pole)
    xu, yu = POL.P(-103, 39.5); xr, yr = POL.P(88, 60)
    if mode != '1991' or fin < 1:
        texte(fr, xr, yr - 30, 'URSS', 60, 660, BLANC, 'c', a=p_urss * (1 - smooth(clamp(fin * 2))), fond=False)
    texte(fr, xu, yu - 30, 'États-Unis', 56, 660, BLANC, 'c', a=p_us, fond=False)
    if mode == 'dissuasion':
        def arc(a, b, lift):
            pts = [POL.P(*q) for q in gc(a, b)]; (x0, y0), (x1, y1) = pts[0], pts[-1]
            L = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = -(y1 - y0) / L, (x1 - x0) / L
            return [(x + nx * lift * math.sin(math.pi * i / (len(pts) - 1)), y + ny * lift * math.sin(math.pi * i / (len(pts) - 1)))
                    for i, (x, y) in enumerate(pts)]
        aller = arc(TIR_URSS, CIBLE_US, 120); retour = arc(TIR_US, CIBLE_URSS, 120)
        if attaque > 0: _ogive(d, aller, CORAIL + (255,), attaque)
        if riposte > 0: _ogive(d, retour, CANARD + (255,), riposte)
        ma, mr = aller[len(aller) // 2], retour[len(retour) // 2]
        texte(fr, ma[0] - 30, ma[1] - 24, 'attaque', 44, 640, CORAIL, 'd', a=clamp(attaque * 3 - 1.2))
        texte(fr, mr[0] + 30, mr[1] - 24, 'riposte', 44, 640, CANARD, 'g', a=clamp(riposte * 3 - 1.2))
        if equilibre > 0:
            texte(fr, 70, 452, 'l’équilibre de la terreur', 50, 660, NOIR, 'g', a=smooth(equilibre))
    if mode == '1991':
        a = smooth(clamp((fin - 0.4) / 0.6))
        x, y = POL.P(95, 62); texte(fr, x, y - 20, 'Russie et 14 autres États', 40, 620, NOIR, 'c', a=a)
    t = {'1945': ('Deux vainqueurs', 'en 1945'), 'froide': ('Face à face', 'par-dessus l’Arctique'),
         'dissuasion': ('La dissuasion nucléaire', 'la route la plus courte passe par le pôle'),
         '1991': ('Une seule superpuissance', 'en 1991')}[mode]
    titre(fr, *t)
    return blanc_bas(fr)

# ====================================================================== 2. Europe → Allemagne → Berlin (continu)
# Limites des secteurs dans Berlin-Ouest (lon, lat), tracés simplifiés reconstruits par l'atelier (référence GHDI) :
# français = Reinickendorf + Wedding (nord) ; américain = Zehlendorf, Steglitz, Schöneberg, Tempelhof, Kreuzberg,
# Neukölln (sud) ; britannique = Spandau, Charlottenburg, Wilmersdorf, Tiergarten (ouest et centre).
LIM_FR = [(13.226, 52.72), (13.226, 52.588), (13.248, 52.562), (13.282, 52.549), (13.31, 52.541), (13.338, 52.536),
          (13.362, 52.532), (13.385, 52.528), (13.46, 52.528)]
LIM_US = [(13.08, 52.40), (13.168, 52.425), (13.198, 52.462), (13.25, 52.474), (13.29, 52.476), (13.312, 52.482),
          (13.334, 52.490), (13.346, 52.497), (13.356, 52.502), (13.372, 52.506), (13.40, 52.508), (13.60, 52.515)]
def secteurs():
    def mk():
        wb = shape(sel('berlin_ouest')[0]['geometry']).buffer(0); be = shape(sel('berlin')[0]['geometry']).buffer(0)
        fr_ = wb.intersection(Polygon(LIM_FR + [(13.46, 52.80), (13.226, 52.80)]))
        us = wb.intersection(Polygon(LIM_US + [(13.60, 52.30), (13.08, 52.30)]))
        gb = wb.difference(fr_).difference(us)
        so = be.difference(wb)
        f = lambda g: {'geometry': mapping(g if g.geom_type == 'MultiPolygon' else MultiPolygon([g]) if g.geom_type == 'Polygon'
                                           else MultiPolygon([x for x in g.geoms if x.geom_type == 'Polygon']))}
        return {'fr': f(fr_), 'gb': f(gb), 'us': f(us), 'so': f(so), 'wb': f(wb), 'be': f(be)}
    return cached('gf2_sect', mk)
COL_SECT = {'fr': CANARD, 'gb': mix(CANARD, BLANC, 0.38), 'us': mix(CANARD, NOIR, 0.30), 'so': CORAIL}
NOM_SECT = {'fr': ('secteur', 'français', 13.30, 52.585), 'gb': ('secteur', 'britannique', 13.235, 52.515),
            'us': ('secteur', 'américain', 13.33, 52.452), 'so': ('secteur', 'soviétique', 13.53, 52.545)}
VUES = [(15.0, 52.0, 17.0), (11.6, 51.4, 74.0), (13.40, 52.49, 1300.0)]   # Europe, Allemagne, Berlin (lon, lat, px/°)
def vue(z):
    """z de 0 (Europe) à 2 (Berlin) : échelle interpolée en logarithme ; le centre suit l'échelle de sorte que le point
    visé reste stable à l'écran (aucun saut, aucun fondu)."""
    i = min(int(z), 1); u = smooth(clamp(z - i)) if z < 2 else 1.0
    (lo0, la0, s0), (lo1, la1, s1) = VUES[i], VUES[i + 1]
    s = math.exp(math.log(s0) + (math.log(s1) - math.log(s0)) * u)
    w = (1 / s0 - 1 / s) / (1 / s0 - 1 / s1)
    yc = 820 + 60 * (z - 1 if z > 1 else 0) * w
    return Carte(lo0 + (lo1 - lo0) * w, la0 + (la1 - la0) * w, s, yc=yc)
def _clip_feats(C, fs, marge=0.3):
    """Ne garde que la partie visible (accélère le rendu aux grandes échelles)."""
    lo_a = C.lon0 - (W / 2) / C.sc - marge * 20 / max(C.sc / 17, 1); lo_b = C.lon0 + (W / 2) / C.sc + marge * 20 / max(C.sc / 17, 1)
    dl = (H / C.sc) * 1.2 + 1
    bb = box(lo_a, C.lat0 - dl, lo_b, C.lat0 + dl); out = []
    for f in fs:
        g = shape(f['geometry'])
        if not g.intersects(bb): continue
        try: g = g.intersection(bb)
        except Exception: g = g.buffer(0).intersection(bb)
        if g.is_empty: continue
        gs = [g] if g.geom_type == 'Polygon' else [x for x in getattr(g, 'geoms', []) if x.geom_type == 'Polygon']
        if gs: out.append({'geometry': mapping(MultiPolygon(gs))})
    return out
def etat_vers_berlin(z=0.0, p_all=0.0, p_point=0.0, p_sect=0.0, p_fusion=0.0, p_mur=0.0):
    """Mouvement continu. z : 0 Europe, 1 Allemagne, 2 Berlin ; p_all : RFA / RDA nommées ; p_point : Berlin
    localisée ; p_sect : les quatre secteurs ; p_fusion : les trois secteurs occidentaux forment Berlin-Ouest ;
    p_mur : le Mur se dessine (limite Est-Ouest puis tour complet de Berlin-Ouest)."""
    C = vue(z); C.k = 2
    import json
    LAND = cached(('land', C.terres), lambda: json.load(open(C.terres)))
    LANDd = cached(('land_deroule', C.terres), lambda: Carte.derouler(LAND))
    im = Image.new('RGB', (W * 2, H * 2), BLANC); d = ImageDraw.Draw(im)
    for f in _clip_feats(C, LANDd['features']):
        for poly in C.polys(f['geometry']):
            d.polygon([tuple(v * 2 for v in C.P(*p[:2])) for p in poly[0]], fill=TERRE)
    cl = lambda fs: _clip_feats(C, fs)
    M = C.aplat(im, cl(sel('neutre')), TERRE); M = C.aplat(M, cl(sel('ouest')), CANARD)
    zb = smooth(clamp(z - 1.35))                                    # près de Berlin, la RDA s'éclaircit (repère)
    M = C.aplat(M, cl(sel('est') + urss()), mix(CORAIL, BLANC, 0.45 * zb))
    if z < 1.2: M = hachures(M, C, cl(sel('espagne')), CANARD)
    S = secteurs()
    if p_sect > 0 or p_fusion > 0:
        ps = smooth(p_sect); pf = smooth(p_fusion)
        for k_ in ('so', 'fr', 'gb', 'us'):
            col = COL_SECT[k_]
            if k_ in ('gb', 'us'): col = tuple(int(c + (CANARD[i] - c) * pf) for i, c in enumerate(col))
            base = mix(CORAIL, BLANC, 0.45 * zb)
            col = tuple(int(base[i] + (col[i] - base[i]) * ps) for i in range(3))
            M = C.aplat(M, [S[k_]], col)
        if pf > 0.5:                                                 # plus de limites internes à l'Ouest
            M = C.aplat(M, [S['wb']], CANARD)
    M = C.reduire(M); fr = Image.fromarray(M.astype(np.uint8)).convert('RGBA'); dr = ImageDraw.Draw(fr, 'RGBA')
    # contour de Berlin (repère constant dès qu'il est lisible)
    if z > 1.3:
        a = smooth(clamp((z - 1.3) / 0.4))
        for poly in C.polys(S['be']['geometry']):
            dr.line([C.P(*q[:2]) for q in poly[0]] + [C.P(*poly[0][0][:2])], fill=NOIR + (int(160 * a),), width=3)
    # noms : Europe / Allemagne (s'effacent avec le zoom) ; RDA conservée en repère jusque dans Berlin
    aE = 1 - smooth(clamp(z * 2.5))
    x, y = C.P(45, 57); texte(fr, x, y, 'URSS', 50, 640, BLANC, 'c', a=aE, fond=False)
    if p_all > 0 and z < 1.6:
        a = smooth(p_all) * (1 - smooth(clamp((z - 1.25) / 0.3)))
        x, y = C.P(8.7, 50.6); texte(fr, x, y, 'RFA', 64, 660, BLANC, 'c', a=a, fond=False); texte(fr, x, y + 74, 'Allemagne de l’Ouest', 36, 520, BLANC, 'c', a=a, fond=False)
        x, y = C.P(12.7, 51.15); texte(fr, x, y, 'RDA', 64, 660, BLANC, 'c', a=a, fond=False); texte(fr, x, y + 74, 'Allemagne de l’Est', 36, 520, BLANC, 'c', a=a, fond=False)
    if p_point > 0 and z < 1.55:
        a = smooth(p_point) * (1 - smooth(clamp((z - 1.35) / 0.2)))
        bx, by = C.P(13.40, 52.51); pastille(fr, bx, by, 13, NOIR, a)
        texte(fr, bx + 26, by - 66, 'Berlin', 48, 660, a=a)
    if z > 1.6:
        a = smooth(clamp((z - 1.6) / 0.3))
        x, y = C.P(13.66, 52.66); texte(fr, x, y, 'RDA', 48, 640, NOIR, 'c', a=a)
        x, y = C.P(13.17, 52.355); texte(fr, x, y, 'RDA', 48, 640, NOIR, 'c', a=a)
    if p_sect > 0:
        a_s = smooth(p_sect) * (1 - smooth(p_fusion))
        for k_, (l1, l2, lo, la) in NOM_SECT.items():
            a = a_s if k_ != 'so' else smooth(p_sect)
            x, y = C.P(lo, la)
            if k_ == 'so' and p_fusion > 0.5: l1, l2 = 'Berlin-Est', 'secteur soviétique'
            texte(fr, x, y - 30, l1 if k_ != 'so' or p_fusion <= 0.5 else l1, 38, 560, ancre='c', a=a)
            texte(fr, x, y + 22, l2, 38, 660, ancre='c', a=a)
    if p_fusion > 0:
        x, y = C.P(13.29, 52.505); texte(fr, x, y, 'Berlin-Ouest', 54, 680, BLANC, 'c', a=smooth(clamp(p_fusion * 2 - 1)), fond=False)
    if p_mur > 0:
        ring = list(max(getattr(shape(S['wb']['geometry']), 'geoms', []), key=lambda g: g.area).exterior.coords)
        pts = [C.P(*q) for q in ring]
        # départ au nord de la limite Est-Ouest, puis tour de Berlin-Ouest
        i0 = min(range(len(pts)), key=lambda i: math.dist(pts[i], C.P(13.352, 52.66)))
        pts = pts[i0:] + pts[:i0 + 1]
        n = max(2, int(len(pts) * ease(p_mur))); dr.line(pts[:n], fill=NOIR, width=8, joint='curve')
    # titre : suit l'échelle
    if z < 0.5: titre(fr, 'L’Europe divisée', 'en 1955')
    elif z < 1.5: titre(fr, 'L’Allemagne divisée', 'deux États depuis 1949')
    elif p_mur > 0: titre(fr, 'Le mur de Berlin', 'août 1961 (tracé simplifié)')
    else: titre(fr, 'Berlin', 'quatre secteurs d’occupation')
    return blanc_bas(fr)

# ====================================================================== 3. Cuba : version lisible (V1 + bas blanc)
def etat_cuba(*a, **k): return blanc_bas(K.etat_cuba(*a, **k))
def etat_compromis(*a, **k):
    """V1 avec des noms agrandis (Cuba, Turquie : 46 → 54 px ; légendes 34 → 42 px) : lisibles sur smartphone."""
    import cartes
    tx = cartes.texte
    cartes.texte = lambda fr, x, y, txt, taille=40, *r, **kk: tx(fr, x, y, txt, {46: 54, 34: 42}.get(taille, taille), *r, **kk)
    try: fr = K.etat_compromis(*a, **k)
    finally: cartes.texte = tx
    return blanc_bas(fr)
def etat_monde(*a, **k): return blanc_bas(K.etat_monde(*a, **k))
def etat_effondrement(*a, **k): return blanc_bas(K.etat_effondrement(*a, **k))
def etat_fin_urss(*a, **k): return blanc_bas(K.etat_fin_urss(*a, **k))
def etat_europe(p_blocs=1.0, p_rideau=0.0, p_ouest=None, p_est=None):
    """Europe 1955 (V1) avec la légende remontée sous le titre, loin des sous-titres."""
    import cartes
    leg = cartes.legende
    cartes.legende = lambda fr, items, y=None, a=1.0: leg(fr, items, y=430, a=a)
    try: fr = K.etat_europe(p_blocs, p_rideau, p_ouest, p_est)
    finally: cartes.legende = leg
    return blanc_bas(fr)
