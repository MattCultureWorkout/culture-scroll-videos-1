"""Les croisades — cartes de la charte (fond blanc, terres TERRE, aplats corail / safran / bleu canard, filets blancs).
Données : croisades.geojson (Cliopatria, CC BY 4.0, recalé sur Natural Earth : build_carte.py). Chaque fonction rend
un état fixe (planche) ; au montage, les aplats apparaissent en fondu au mot qui les nomme et les tracés se dessinent
progressivement. Rien derrière les sous-titres : tout repère reste au-dessus de y = 1300."""
import json, math, os, sys
sys.path.insert(0, '/home/claude/atelier/da')
from charte import *
from PIL import ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
GEO = {f['properties']['cle']: f for f in json.load(open(os.path.join(ICI, 'croisades.geojson')))['features']}
VILLES = {'Clermont': (3.08, 45.78), 'Constantinople': (28.98, 41.01), 'Jérusalem': (35.23, 31.78),
          'Antioche': (36.16, 36.20), 'Édesse': (38.79, 37.16), 'Tripoli': (35.84, 34.44), 'Acre': (35.07, 32.93),
          'Jaffa': (34.75, 32.05), 'Venise': (12.33, 45.44), 'Damiette': (31.81, 31.42), 'Tunis': (10.17, 36.81),
          'Aigues-Mortes': (4.19, 43.57), 'Le Caire': (31.24, 30.04)}
FILET = 2

def cadre(lon0, lon1, lat0, lat1, y_haut=360, y_bas=1240, marge=80):
    """Carte de Mercator cadrée sur une zone : tout le rectangle tient entre y_haut et y_bas (au-dessus des
    sous-titres) et entre les marges latérales ; le cadrage sert l'objectif pédagogique (charte § 9)."""
    m = lambda la: math.degrees(math.log(math.tan(math.pi / 4 + math.radians(la) / 2)))
    sc = min((W - 2 * marge) / (lon1 - lon0), (y_bas - y_haut) / (m(lat1) - m(lat0)))
    latc = math.degrees(2 * math.atan(math.exp(math.radians((m(lat0) + m(lat1)) / 2))) - math.pi / 2)
    return Carte((lon0 + lon1) / 2, latc, sc, yc=(y_haut + y_bas) / 2)

def _base(cle, C):
    return cached(('crois_fond', cle), lambda: C.fond())

def _aplats(C, base, couches):
    im = base
    for cles, col in couches:
        im = C.aplat(im, [GEO[c] for c in cles], col)
    return Image.fromarray(C.reduire(im).astype(np.uint8)).convert('RGBA')

def _nom(fr, txt, x, y, taille=44, graisse=600, col=NOIR):
    put(fr, text_layer(txt, F(taille, graisse), col), x, y)

def _trace(fr, C, pts, col=CORAIL, ep=8, tirets=False, fleche=True):
    """Itinéraire (lon, lat) dessiné en trait plein ou en tirets, flèche à l'arrivée ; suréchantillonné ×2."""
    k = 2; lay = Image.new('RGBA', (W * k, H * k), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    xy = [tuple(v * k for v in C.P(*p)) for p in pts]
    if tirets:
        seg = []
        for a, b in zip(xy, xy[1:]):
            L = math.dist(a, b); n = max(1, int(L / (34 * k)))
            for i in range(n):
                if i % 2 == 0:
                    t0, t1 = i / n, min(1, (i + 1) / n)
                    d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                            (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=col + (255,), width=ep * k)
    else:
        d.line(xy, fill=col + (255,), width=ep * k, joint='curve')
    if fleche:
        (x0, y0), (x1, y1) = xy[-2], xy[-1]; a = math.atan2(y1 - y0, x1 - x0); L = 30 * k
        d.polygon([(x1 + math.cos(a) * L * .4, y1 + math.sin(a) * L * .4),
                   (x1 - math.cos(a - .5) * L, y1 - math.sin(a - .5) * L),
                   (x1 - math.cos(a + .5) * L, y1 - math.sin(a + .5) * L)], fill=col + (255,))
    fr.alpha_composite(lay.resize((W, H), Image.LANCZOS))

def _point(fr, C, nom, cote='droite', taille=40):
    x, y = C.P(*VILLES[nom]); carte_point(fr, x, y, nom, cote, taille=taille)

# ------------------------------------------------------------------ 1. 1095 : Byzance, les Turcs, Clermont, Jérusalem
def carte_1095(etat):
    """etat : 'byzance' (« L'empereur byzantin ») ; 'turcs' (« Turcs seldjoukides ») ; 'clermont' (« À Clermont ») ;
    'jerusalem' (« prendre Jérusalem »). Cadre : de Clermont à Jérusalem, tous les repères visibles."""
    C = cadre(1.0, 46.0, 30.0, 47.5)
    base = _base('1095', C)
    couches = [(['byzance_1095'], CORAIL)]
    if etat != 'byzance': couches.append((['seldjoukides_1095'], SAFRAN))
    fr = _aplats(C, base, couches)
    x, y = C.P(10.5, 37.6); _nom(fr, 'Empire', x, y - 30); _nom(fr, 'byzantin', x, y + 20)
    if etat != 'byzance':
        x, y = C.P(36.8, 35.6); _nom(fr, 'Turcs', x, y - 30); _nom(fr, 'seldjoukides', x - 60, y + 20)
    _point(fr, C, 'Constantinople', 'droite')
    if etat in ('clermont', 'jerusalem'): _point(fr, C, 'Clermont', 'droite')
    if etat == 'jerusalem': _point(fr, C, 'Jérusalem', 'gauche')
    return fr

# ------------------------------------------------------------------ 2. Les États latins d'Orient (une seule carte, quatre états)
def _levant():
    return cadre(32.6, 40.2, 29.3, 38.8, y_haut=350)

def carte_etats(etat):
    """etat : '1120a' (« Le plus connu est le royaume de Jérusalem ») ; '1120' (« Antioche, Édesse et Tripoli ») ;
    '1192' (« Les croisés gardent une partie de la côte ») ; '1280' (« les territoires des croisés se réduisent ») ;
    '1291' (« Saint-Jean-d'Acre »)."""
    C = _levant(); base = _base('levant', C)
    if etat == '1120a':
        couches = [(['jerusalem_1120'], CORAIL)]
    elif etat == '1120':
        couches = [(['jerusalem_1120'], CORAIL), (['antioche_1120', 'edesse_1120', 'tripoli_1120'], SAFRAN)]
    elif etat == '1192':
        couches = [(['jerusalem_1192'], CORAIL), (['antioche_1192', 'tripoli_1192'], SAFRAN)]
    elif etat == '1280':
        couches = [(['jerusalem_1280'], CORAIL), (['tripoli_1280'], SAFRAN)]
    else:
        couches = []
    fr = _aplats(C, base, couches)
    carte_titre(fr, 5, 0, 'Les États latins d’Orient' if etat in ('1120a', '1120') else 'Les États croisés')
    if etat in ('1120a', '1120'):
        x, y = C.P(32.45, 33.55); _nom(fr, 'Royaume', x, y - 40); _nom(fr, 'de Jérusalem', x, y + 10)
    if etat == '1120':
        for nom, (lon, lat) in {'Tripoli': (33.7, 34.75), 'Antioche': (33.9, 36.2), 'Édesse': (38.2, 36.0)}.items():
            x, y = C.P(lon, lat); _nom(fr, nom, x, y)
    if etat in ('1120a', '1120', '1192'):
        _point(fr, C, 'Jérusalem', 'droite')
    if etat == '1192':
        _trace(fr, C, [VILLES['Jaffa'], (35.0, 31.9), VILLES['Jérusalem']], CORAIL, 6, tirets=True)
        _point(fr, C, 'Jaffa', 'gauche', 40)
    if etat in ('1280', '1291'):
        _point(fr, C, 'Acre', 'gauche') if etat == '1280' else None
    if etat == '1291':
        x, y = C.P(*VILLES['Acre']); carte_point(fr, x, y, 'Saint-Jean-d’Acre', 'gauche', taille=40)
    return fr

# ------------------------------------------------------------------ 3. La quatrième croisade : de Venise à Constantinople
def carte_1204(etat):
    """etat : 'egypte' (« son objectif est l'Égypte » : tracé prévu en tirets) ; 'constantinople' (« un prétendant au
    trône de Constantinople » : tracé réel en trait plein)."""
    C = cadre(10.5, 33.0, 29.5, 46.5); base = _base('1204', C)
    fr = _aplats(C, base, [])
    route = [VILLES['Venise'], (14.3, 43.6), (17.6, 41.2), (19.6, 39.5), (21.5, 37.0), (23.6, 36.2), (25.0, 37.6),
             (26.1, 39.8), (26.5, 40.3), VILLES['Constantinople']]
    prevu = route[:5] + [(24.5, 34.5), (29.5, 32.0), VILLES['Damiette']]
    _trace(fr, C, prevu, CORAIL if etat == 'egypte' else (200, 200, 200), 7, tirets=True)
    if etat == 'constantinople': _trace(fr, C, route, CORAIL, 8)
    _point(fr, C, 'Venise', 'droite'); _point(fr, C, 'Constantinople', 'gauche')
    x, y = C.P(29.0, 29.5); _nom(fr, 'Égypte', x, y)
    return fr

# ------------------------------------------------------------------ 4. Louis IX : l'Égypte (1248), puis Tunis (1270)
def carte_louis(etat):
    """etat : 'egypte' (« frapper d'abord en Égypte ») ; 'damiette' (« Il prend le port de Damiette ») ;
    'tunis' (« cette fois vers Tunis »)."""
    C = cadre(2.0, 41.5, 30.0, 45.0); base = _base('louis', C)
    fr = _aplats(C, base, [])
    egypte = [VILLES['Aigues-Mortes'], (7.5, 40.5), (12.0, 38.2), (20.0, 35.6), (32.5, 34.8), (33.2, 33.6),
              VILLES['Damiette']]
    if etat != 'tunis':
        _trace(fr, C, egypte, CORAIL, 8)
        _point(fr, C, 'Damiette', 'gauche')
        _point(fr, C, 'Jérusalem', 'droite')
    else:
        _trace(fr, C, egypte, (205, 205, 205), 6, fleche=False)
        _trace(fr, C, [VILLES['Aigues-Mortes'], (6.5, 40.5), (9.2, 38.6), VILLES['Tunis']], CORAIL, 8)
        _point(fr, C, 'Tunis', 'dessous')
    _point(fr, C, 'Aigues-Mortes', 'droite', 36)
    return fr

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/cartes.jpg'
    etats = [(carte_1095, 'byzance'), (carte_1095, 'turcs'), (carte_1095, 'jerusalem'), (carte_etats, '1120a'),
             (carte_etats, '1120'), (carte_etats, '1192'), (carte_etats, '1280'), (carte_etats, '1291'),
             (carte_1204, 'egypte'), (carte_1204, 'constantinople'), (carte_louis, 'damiette'), (carte_louis, 'tunis')]
    FW, FH = 360, 640
    pl = Image.new('RGB', (6 * (FW + 10), 2 * (FH + 10)), (200, 200, 200))
    for i, (fn, e) in enumerate(etats):
        pl.paste(fn(e).convert('RGB').resize((FW, FH), Image.LANCZOS), ((i % 6) * (FW + 10), (i // 6) * (FH + 10)))
    pl.save(out, quality=85); print(out)
