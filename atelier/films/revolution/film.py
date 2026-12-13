"""La Révolution française — Dix ans qui ont changé le monde : refonte au format DA Poulitos (12/12/2026, Guidelines V1.15).

Squelette de films/garibaldi (lui-même issu de films/camus et films/victor-hugo). Texte validé par l'éditeur le 12/12/2026
(script.py, inchangé) ; voix Vivienne (deux requêtes, autorisation écrite de l'éditeur du 12/12/2026), minutage mot à mot
minutage_vivienne.json ; archives vérifiées (Rijksmuseum, Met CC0, Paris Musées CC0, ressources fournies par l'éditeur) ;
planche iconographique validée le 12/12/2026 avec corrections (Letourneur, Olympe de Gouges, trois ordres, boulanger,
Maillart, Le Barbier) ; carte de l'Europe en 1792 (MAP-0006, Cliopatria, mention à l'écran) ; musique score.py.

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
OUT = os.environ.get('VH_OUT', '/home/claude/films/revolution/out')
AUDIO = os.environ.get('VH_AUDIO', '/home/claude/films/revolution/mix.wav')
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
from ressources import IMG, ZONES, OVALES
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
# (visage = (u0, v0, u1, v1) en fractions de l'image, ou une liste ; None si aucun personnage identifié) ;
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

def zone_ovale(key, c, marge=0.02):
    """Plus grand rectangle 9:16 (à l'écran) inscrit dans l'ovale du médaillon, centré au plus près de c."""
    w0, h0 = Image.open(img(key)).size; cu, cv, a, b = OVALES[key]
    A, B, X, Y = a * w0 * (1 - marge), b * h0 * (1 - marge), cu * w0, cv * h0
    px = min(max(c[0] * w0, X - A * .5), X + A * .5); py = min(max(c[1] * h0, Y - B * .5), Y + B * .5)
    lo, hi = 0.0, A
    for _ in range(40):
        hw = (lo + hi) / 2; hh = hw * H / W
        ok = ((abs(px - X) + hw) / A) ** 2 + ((abs(py - Y) + hh) / B) ** 2 <= 1
        lo, hi = (hw, hi) if ok else (lo, hw)
    hw = lo; hh = hw * H / W
    return ((px - hw) / w0, (py - hh) / h0, (px + hw) / w0, (py + hh) / h0)

def zone(key, c):
    if key in OVALES: return zone_ovale(key, c)
    return ZONES.get(key) or cached(('zone', key), lambda: zone_utile(img(key)))

def photo(key, c0, z0, c1=None, z1=None, sur=None, visage=NON_DECLARE):
    zn = zone(key, c0)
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
def DT(t0, txt, leg=None, t1=None, base=1180, **k): return lambda fr, t: date(fr, t, t0, txt, leg, None, base=base, t1=t1, **k)
def ENS(*fs):
    def f(fr, t):
        for g in fs: g(fr, t)
    return f

# ------------------------------------------------------------------ visages déclarés (fractions de l'image)
V_BONA = (0.40, 0.15, 0.68, 0.42)      # ART-0028
V_SACRE = (0.42, 0.27, 0.53, 0.37)     # ART-0116
V_WASH = (0.18, 0.24, 0.32, 0.38)      # ILL-0096
V_MONT = (0.38, 0.20, 0.62, 0.47)      # ILL-0097
V_VOLT = (0.45, 0.18, 0.68, 0.48)      # ILL-0098
V_ROUS = (0.38, 0.18, 0.68, 0.55)      # ILL-0099
V_L16 = (0.35, 0.15, 0.62, 0.38)       # ART-0163
V_MARIE = (0.25, 0.12, 0.65, 0.50)     # ART-0026
V_ROB = (0.25, 0.15, 0.62, 0.45)       # ILL-0113
V_DANT = (0.30, 0.17, 0.65, 0.47)      # ILL-0114
V_ARC = (0.52, 0.12, 0.72, 0.40)       # ART-0001
V_OLY = (0.25, 0.15, 0.60, 0.55)       # ART-0167
V_TOUS = (0.44, 0.13, 0.56, 0.26)      # ILL-0127
V_CONS = (0.40, 0.15, 0.75, 0.48)      # ILL-0122

# ------------------------------------------------------------------ carte : l'Europe en 1792 (MAP-0006, Natural Earth)
CE = Carte(9.0, 47.5, 30, yc=840)
def _blanc_bas(fr):
    """Aucun élément cartographique derrière les sous-titres : fondu blanc sous y ≈ 1300 ; mention de la source des
    frontières exigée par la licence CC BY 4.0 de MAP-0006 (gris, en bas de la carte)."""
    m = cached('blancbas', lambda: Image.fromarray(np.array([[int(255 * smooth((y - 1250) / 70))] * W for y in range(H)], np.uint8)))
    fr.alpha_composite(Image.merge('RGBA', (*Image.new('RGB', (W, H), BLANC).split(), m)))
    put(fr, cached('src_clio', lambda: text_layer('Frontières d’après Cliopatria (Seshat, CC BY 4.0)', F(30, 400), GRIS)), 72, 1836)
def _etats(cls):
    G = cached('mapeurope', lambda: json.load(open(img('europe'))))
    return [f for f in G['features'] if f['properties']['cls'] in cls]
COALITION = ('autriche', 'prusse', 'gb', 'espagne', 'sardaigne', 'naples', 'portugal', 'hre', 'pb')
def _cam(fr, t, ts, te, lon, lat):
    z = 1.0 + 0.025 * clamp((t - ts) / (te - ts)); x, y = CE.P(lon, lat)
    return fr.transform((W, H), Image.EXTENT, (x - x / z, y - y / z, x - x / z + W / z, y - y / z + H / z), Image.BICUBIC).convert('RGBA')

def carte_guerre():
    """« En 1792, la France entre en guerre contre l'Autriche, puis la Prusse. » La France (corail) sur « France »,
    la monarchie des Habsbourg (safran) sur « l'Autriche », la Prusse (canard) sur « Prusse »."""
    def calques():
        img('terres'); M0 = CE.fond(); M1 = CE.aplat(M0, _etats(('france',)), CORAIL)
        M2 = CE.aplat(M1, _etats(('autriche',)), SAFRAN); M3 = CE.aplat(M2, _etats(('prusse',)), CANARD)
        return [CE.reduire(m) for m in (M0, M1, M2, M3)]
    def fn(t, ts, te):
        M0, M1, M2, M3 = cached('guerre', calques)
        a1 = fade(t, wt('guerre', 'France') - 0.05, 0.6); a2 = fade(t, wt('guerre', "l'Autriche,") - 0.05, 0.6)
        a3 = fade(t, wt('guerre', 'Prusse.') - 0.05, 0.6)
        fr = Image.fromarray((M0 + (M1 - M0) * a1 + (M2 - M1) * a2 + (M3 - M2) * a3).astype(np.uint8)).convert('RGBA')
        fr = _cam(fr, t, ts, te, 9.0, 47.5)
        _blanc_bas(fr)
        carte_titre(fr, t, ts + 0.1, 'L’Europe en 1792')
        carte_legende(fr, [(CORAIL, 'France', a1), (SAFRAN, 'Monarchie autrichienne', a2), (CANARD, 'Prusse', a3)])
        return fr
    fn.cle = 'europe'; fn.agr = lambda: 1.0
    return fn

def carte_menaces():
    """Rappel narratif déclaré (rappels_narratifs.json) : « La jeune République est alors menacée de toutes parts. Aux
    guerres contre les monarchies européennes… » Même carte : la République (corail) d'emblée, puis, sur « monarchies »,
    les États en guerre contre elle en 1793 (safran ; Provinces-Unies comprises, la Russie n'y figure pas)."""
    def calques():
        img('terres'); M0 = CE.aplat(CE.fond(), _etats(('france',)), CORAIL); M1 = CE.aplat(M0, _etats(COALITION), SAFRAN)
        return CE.reduire(M0), CE.reduire(M1)
    def fn(t, ts, te):
        M0, M1 = cached('menaces', calques)
        a = fade(t, wt('menaces', 'monarchies') - 0.05, 0.6)
        fr = Image.fromarray((M0 + (M1 - M0) * a).astype(np.uint8)).convert('RGBA')
        fr = _cam(fr, t, ts, te, 9.0, 47.5)
        _blanc_bas(fr)
        carte_titre(fr, t, ts + 0.1, 'La République menacée')
        carte_legende(fr, [(CORAIL, 'République française', 1.0), (SAFRAN, 'En guerre contre elle, 1793', a)])
        return fr
    fn.cle = 'europe'; fn.agr = lambda: 1.0
    return fn

# ------------------------------------------------------------------ le Directoire : les cinq premiers directeurs (maquette validée)
DIRECTEURS = [('Paul', 'Barras', 'barras', (0.25, 0.08, 0.77, 0.60), (0.40, 0.17, 0.62, 0.40)),
              ('Lazare', 'Carnot', 'carnot', (0.20, 0.02, 0.80, 0.66), (0.40, 0.10, 0.60, 0.38)),
              ('Jean-François', 'Reubell', 'reubell', (0.10, 0.10, 0.75, 0.56), (0.28, 0.17, 0.55, 0.42)),
              ('Louis-Marie de', 'La Révellière-\nLépeaux', 'revelliere', (0.22, 0.03, 0.80, 0.58), (0.38, 0.10, 0.62, 0.42)),
              ('Étienne-François', 'Letourneur', 'letourneur', (0.32, 0.10, 0.97, 0.62), (0.55, 0.22, 0.85, 0.55))]
TW, TH = 300, 370
POS = [(68 + i * (TW + 22), 290) for i in range(3)] + [(68 + 161 + i * (TW + 22), 290 + TH + 140) for i in range(2)]
def compo_directoire():
    """Composition validée par l'éditeur (maquette du 12/12/2026) : « Le Directoire, 1795 », les cinq premiers
    directeurs, portraits (gris, recadrés sur le visage) avec prénom et nom lisibles sur mobile ; zoom très lent."""
    def base():
        im = Image.new('RGBA', (W, H), BLANC + (255,)); d = ImageDraw.Draw(im)
        put(im, text_layer('Le Directoire, 1795', F(64, 640), NOIR), 68, 120)
        put(im, text_layer('Les cinq premiers directeurs', F(38, 400), GRIS), 68, 206)
        faces = []
        for (pre, nom, key, box, vis), (x, y) in zip(DIRECTEURS, POS):
            p = Image.open(img(key)).convert('L'); w0, h0 = p.size
            bx = (int(box[0] * w0), int(box[1] * h0), int(box[2] * w0), int(box[3] * h0)); p = p.crop(bx)
            r = max(TW / p.width, TH / p.height); pw, ph = round(p.width * r), round(p.height * r)
            p = p.resize((pw, ph), Image.LANCZOS); ox, oy = (pw - TW) // 2, (ph - TH) // 2
            p = p.crop((ox, oy, ox + TW, oy + TH)); im.paste(p.convert('RGB'), (x, y))
            fx = lambda u: x + ((u * w0 - bx[0]) * r - ox); fy = lambda v: y + ((v * h0 - bx[1]) * r - oy)
            faces.append((fx(vis[0]), fy(vis[1]), fx(vis[2]), fy(vis[3])))
            d.rectangle((x, y + TH + 10, x + 56, y + TH + 16), fill=CORAIL)
            put(im, text_layer(pre, F(30, 420), GRIS), x, y + TH + 26)
            for i, ln in enumerate(nom.split('\n')):
                put(im, text_layer(ln, F(36, 620), NOIR), x, y + TH + 62 + i * 44)
        return im, faces
    Z0, Z1, FOY = 1.0, 1.025, (W / 2, 760)
    def zoom(t, ts, te): return Z0 + (Z1 - Z0) * smooth(clamp((t - ts) / (te - ts)))
    def fn(t, ts, te):
        im, _ = cached('compo_dir', base); z = zoom(t, ts, te); fx, fy = FOY
        x0, y0 = fx - fx / z, fy - fy / z
        return im.transform((W, H), Image.EXTENT, (x0, y0, x0 + W / z, y0 + H / z), Image.BICUBIC)
    fn.cle = 'directoire'; fn.agr = lambda: 1.0
    fn.visages = [d[4] for d in DIRECTEURS]
    def vis(t, ts, te):
        _, faces = cached('compo_dir', base); z = zoom(t, ts, te); fx, fy = FOY
        return [((a - fx) * z + fx, (b - fy) * z + fy, (c - fx) * z + fx, (e - fy) * z + fy) for a, b, c, e in faces]
    fn.visage_ecran = vis
    return fn

def compo_conseils():
    """Les deux assemblées du Directoire (consigne de l'éditeur, 12/12/2026) : dessin de Lesueur (Carnavalet, CC0)
    présenté en document, les deux figures entières ; sous chacune, son nom (même typographie que les directeurs) :
    à gauche le Conseil des Cinq-Cents, à droite le Conseil des Anciens (identification du dessinateur, vérifiée)."""
    CROP, BOX = (0.138, 0.09, 0.515, 0.83), (150, 1090)
    dc = cached(('doc', 'deuxconseils'), lambda: Document(img('deuxconseils'), crop=CROP, box=BOX, marge=70, z0=1.0, z1=1.03, foyer=(0.5, 0.45)))
    NOMS = [('Conseil des', 'Cinq-Cents', (0.227 - 0.138) / 0.377), ('Conseil des', 'Anciens', (0.415 - 0.138) / 0.377)]
    avance = lambda t, ts, te: clamp((t - ts) / (te - ts))
    def fn(t, ts, te):
        p = avance(t, ts, te); fr = dc.frame(p); d = ImageDraw.Draw(fr)
        for pre, nom, u in NOMS:
            x, y = dc.ecran(u, 1.0, p)
            a, b = text_layer(pre, F(36, 460), GRIS), text_layer(nom, F(50, 640), NOIR)
            d.rectangle((x - 28, y + 22, x + 28, y + 28), fill=CORAIL)
            put(fr, a, int(x - (a[0].width - 2 * a[1]) / 2), int(y + 40)); put(fr, b, int(x - (b[0].width - 2 * b[1]) / 2), int(y + 84))
        return fr
    fn.cle = 'deuxconseils'; fn.agr = lambda: 1.0
    _visages(fn, [((0.215 - 0.138) / 0.377, 0.108, (0.245 - 0.138) / 0.377, 0.176), ((0.40 - 0.138) / 0.377, 0.101, (0.43 - 0.138) / 0.377, 0.169)], dc.ecran, avance)
    return fn

def construire():
    """Découpage (12/12/2026 ; Guidelines V1.15 § 8.2 et § 10) : une image, une séquence ; chaque coupe sur les mots qui
    justifient l'image (relevé : controle/coupes.txt) ; deux rappels narratifs déclarés (carte de l'Europe, Déclaration)."""
    w = wt
    # 1. ouverture : la monarchie (Versailles), le roi guillotiné, Bonaparte, les bouleversements ; titre sur Thévenin
    i1, i2, i3, t0_ = cut('intro', 'Dix'), cut('intro', 'et'), cut('intro', 'Entre-temps,'), S('titre') - 0.35
    doc(0.0, i1, 'versailles', box=(250, 1250), marge=40, z0=1.0, z1=1.04, foyer=(0.5, 0.5), visage=None)
    doc(i1, i2, 'inhumation', crop=(0, 0, 1, 0.62), fondu_bas=0.12, box=(180, 1280), marge=110, z0=1.0, z1=1.04, foyer=(0.5, 0.2), visage=None)
    plan(i2, i3, 'bonaparte', (0.55, 0.30), 1.10, (0.55, 0.30), 1.16, visage=V_BONA)
    plan(i3, t0_, 'juin92', (0.52, 0.55), 1.0, (0.52, 0.55), 1.06, visage=None)
    t_tit = S('titre') - 0.15; t_fin_tit = w('titre', 'monde.', end=True) + 0.35; m0 = cut('monarchie', 'À')
    def ouv(fr, t):
        g = fade(t, t_tit, 0.4) * (1 - fade(t, t_fin_tit, 0.6))  # 13/12/2026 : fondu d'entrée après le dernier sous-titre (V1.17 § 5)
        if g > 0:
            d = degrade_bas().copy(); d.putalpha(d.getchannel('A').point(lambda v: int(v * g))); fr.alpha_composite(d)
            tmp = Image.new('RGBA', fr.size, (0, 0, 0, 0))
            ouverture(tmp, t, t_tit, 'La Révolution française', 'Dix ans qui ont changé le monde', taille_min=80)
            if g < 1: tmp.putalpha(tmp.getchannel('A').point(lambda v: int(v * g)))
            fr.alpha_composite(tmp)
    plan(t0_, m0, 'thevenin', (0.50, 0.55), 1.0, (0.50, 0.55), 1.05, sur=ouv, visage=None)
    # 2. la monarchie absolue (Louis XVI en grand costume) ; les trois ordres (caricature de 1789, « 98 % »)
    m1, o0 = cut('monarchie', "C'est"), cut('ordres', 'La')
    plan(m0, m1, 'louis16_sacre', (0.50, 0.45), 1.0, (0.50, 0.45), 1.06,
         sur=ET('Louis XVI', 'roi de France', m0 + 0.1, m1 + 0.1), visage=V_SACRE)
    plan(m1, o0, 'louis16_sacre', (0.48, 0.36), 1.9, (0.48, 0.36), 2.0, visage=V_SACRE)
    o1, c0 = cut('ordres', 'Le', 2), cut('crise', 'Or,')
    doc(o0, o1, 'ordres', box=(150, 1290), marge=60, z0=1.0, z1=1.03, foyer=(0.5, 0.45), visage=None)
    plan(o1, c0, 'ordres', (0.50, 0.48), 1.0, (0.50, 0.48), 1.06, visage=None,
         sur=DT(w('ordres', '98') - 0.1, '98 %', 'de la population', t1=c0 + 0.1))
    # 3. la crise : la dette (soutien aux Américains), le prix du pain
    c1, l0 = cut('crise', 'En'), cut('lumieres', 'Depuis')
    plan(c0, c1, 'washington', (0.30, 0.42), 1.10, (0.30, 0.42), 1.16,
         sur=ET('George Washington', 'guerre d’indépendance américaine', c0 + 0.3, c1 + 0.1), visage=V_WASH)
    plan(c1, l0, 'boulanger', (0.50, 0.38), 1.05, (0.50, 0.38), 1.11, visage=None,
         sur=ET('Un boulanger', 'estampe du XVIIIe siècle', c1 + 0.2, l0 + 0.1, y0=1100))
    # 4. les Lumières : un portrait à chaque nom, puis l'indépendance américaine (1776)
    l1, l2, l3, e0 = cut('lumieres', 'pouvoirs,', d=-0.2), cut('lumieres', 'Rousseau'), cut('lumieres', 'américaine,'), cut('etats', 'Pour')
    # portraits en médaillon ovale : présentés entiers (document) ; plein écran, le cadrage resterait collé au visage
    doc(l0, l1, 'montesquieu', box=(150, 1290), marge=70, z0=1.0, z1=1.04, foyer=(0.5, 0.35), visage=V_MONT)
    doc(l1, l2, 'voltaire', crop=(0.04, 0.02, 0.96, 0.83), box=(150, 1290), marge=70, z0=1.0, z1=1.04, foyer=(0.5, 0.35),
        visage=(0.446, 0.198, 0.696, 0.568))
    doc(l2, l3, 'rousseau', box=(150, 1290), marge=70, z0=1.0, z1=1.04, foyer=(0.5, 0.35), visage=V_ROUS)
    plan(l3, e0, 'independance', (0.56, 0.50), 1.0, (0.56, 0.50), 1.06, visage=None,
         sur=DT(w('lumieres', '1776,') - 0.05, '1776', 'Indépendance américaine', t1=e0 + 0.1))
    # 5. 1789 : les États généraux, le Jeu de paume
    e1, a0 = cut('etats', 'Chaque'), cut('assemblee', 'Le')
    plan(e0, e1, 'etats', (0.32, 0.55), 1.0, (0.55, 0.55), 1.0, visage=None,
         sur=DT(e0 + 0.3, '1789', 'États généraux, 5 mai', t1=e1 + 0.1))
    plan(e1, a0, 'etats', (0.72, 0.50), 1.35, (0.72, 0.50), 1.42, visage=None)
    a1, b0 = cut('assemblee', 'lors'), cut('bastille', 'À')
    plan(a0, a1, 'paume', (0.50, 0.60), 1.0, (0.50, 0.60), 1.05, visage=None,
         sur=ET('Assemblée nationale', '17 juin 1789', a0 + 0.2, a1 + 0.1))
    plan(a1, b0, 'paume', (0.50, 0.66), 1.35, (0.50, 0.66), 1.42, visage=None,
         sur=ET('Serment du Jeu de paume', '20 juin 1789', w('assemblee', 'serment') - 0.1, b0 + 0.1))
    # 6. la Bastille ; les campagnes
    b1, b2, b3, d0 = cut('bastille', 'Le'), cut('bastille', 'Cette'), cut('bastille', 'Dans'), cut('aout', 'Dans')
    plan(b0, b1, 'alerte', (0.62, 0.60), 1.0, (0.62, 0.60), 1.06, visage=None,
         sur=ET('Paris', 'juillet 1789', b0 + 0.2, b1 + 0.1))
    plan(b1, b2, 'bastille', (0.50, 0.55), 1.0, (0.50, 0.55), 1.05, visage=None,
         sur=DT(w('bastille', '14') - 0.05, '1789', '14 juillet', t1=b2 + 0.1))
    plan(b2, b3, 'bastille', (0.20, 0.35), 1.25, (0.20, 0.35), 1.32, visage=None)
    plan(b3, d0, 'campagnes', (0.55, 0.55), 1.0, (0.55, 0.55), 1.05, visage=None,
         sur=ET('Les campagnes', 'été 1789', b3 + 0.15, d0 + 0.1))
    # 7. août 1789 : la nuit du 4 août ; la Déclaration (Le Barbier)
    d1, x0 = cut('aout', 'Le'), cut('octobre', 'En')
    plan(d0, d1, 'aout4', (0.50, 0.60), 1.0, (0.50, 0.60), 1.05, visage=None,
         sur=ET('Nuit du 4 août', '1789', d0 + 0.15, d1 + 0.1))
    doc(d1, x0, 'declaration', box=(130, 1290), marge=80, z0=1.0, z1=1.04, foyer=(0.5, 0.35), visage=None,
        sur=ET('Déclaration des droits', 'de l’homme et du citoyen, 26 août 1789', w('aout', 'Déclaration') - 0.1, w('aout', 'nation.') + 0.2, y0=1100))
    # 8. octobre 1789 : la marche des femmes, le roi à Paris, « toujours roi »
    x1, x2, v0 = cut('octobre', 'contraint'), cut('octobre', 'Mais'), cut('varennes', 'En')
    plan(x0, x1, 'femmes', (0.45, 0.52), 1.0, (0.45, 0.52), 1.05, visage=None,
         sur=ET('Marche sur Versailles', None, x0 + 0.15, x1 + 0.1))
    plan(x1, x2, 'roiparis', (0.32, 0.60), 1.0, (0.32, 0.60), 1.05, visage=None)
    plan(x2, v0, 'louis16', (0.485, 0.30), 1.0, (0.485, 0.30), 1.05, visage=V_L16)
    # 9. Varennes ; la monarchie constitutionnelle
    v1, k0 = cut('varennes', 'il'), cut('constitution', 'En')
    plan(v0, v1, 'varennes', (0.50, 0.60), 1.0, (0.50, 0.60), 1.06, visage=None,
         sur=ET('Varennes', 'juin 1791', v0 + 0.3, v1 + 0.1))
    plan(v1, k0, 'retour', (0.50, 0.60), 1.0, (0.50, 0.60), 1.05, visage=None)
    g0 = cut('guerre', 'En')
    doc(k0, g0, 'constitution', box=(130, 960), marge=70, z0=1.0, z1=1.04, foyer=(0.5, 0.4), visage=None,
        sur=DT(w('constitution', 'septembre,') - 0.05, '1791', 'Monarchie constitutionnelle', t1=g0 + 0.1, base=1190, sombre=True))
    # 10. la guerre (carte) ; le 10 août ; la République ; l'exécution du roi, Marie-Antoinette
    g1, r0 = cut('guerre', 'Soupçonné'), cut('republique', 'Le')
    film.plan(g0, g1, carte_guerre(), fond_blanc=True)
    plan(g1, r0, 'dixaout', (0.50, 0.55), 1.0, (0.50, 0.55), 1.05, visage=None,
         sur=DT(g1 + 0.3, '1792', '10 août', t1=r0 + 0.1))
    x9 = cut('execution', 'Jugé')
    doc(r0, x9, 'liberte', crop=(0.12, 0.04, 0.89, 0.87), box=(140, 1010), marge=90, z0=1.0, z1=1.04, foyer=(0.5, 0.45), visage=None,
         sur=ET('Première République', '21 septembre 1792', w('republique', '21') - 0.1, x9 + 0.1))
    x10, n0 = cut('execution', 'Marie-Antoinette'), cut('menaces', 'La')
    plan(x9, x10, 'mortroi', (0.42, 0.55), 1.0, (0.42, 0.55), 1.06, visage=None,
         sur=DT(x9 + 0.4, '1793', '21 janvier', t1=x10 + 0.1))
    plan(x10, n0, 'marie', (0.46, 0.34), 1.0, (0.46, 0.34), 1.06, visage=V_MARIE,
         sur=ET('Marie-Antoinette', None, x10 + 0.1, n0 + 0.1))
    # 11. la République menacée : carte (rappel narratif), la Vendée, la crise économique (assignat)
    n1, n2, q0 = cut('menaces', 'les', 2), cut('menaces', 'et'), cut('terreur', 'Pour')
    film.plan(n0, n1, carte_menaces(), fond_blanc=True)
    plan(n1, n2, 'vendee', (0.50, 0.36), 1.0, (0.50, 0.36), 1.06, visage=None)
    doc(n2, q0, 'assignat', box=(330, 1200), marge=70, z0=1.0, z1=1.04, foyer=(0.5, 0.5), visage=None)
    # 12. la Terreur : l'arrêté du Comité de salut public, les arrestations, Robespierre ; les libertés (rappel)
    q1, q2, q3, h0 = cut('terreur', 'Les'), cut('terreur', "C'est"), cut('terreur', 'Au'), cut('thermidor', 'Danton,')
    doc(q0, q1, 'arrete', box=(160, 1290), marge=80, z0=1.0, z1=1.04, foyer=(0.5, 0.3), visage=None,
        sur=ET('Comité de salut public', 'arrêté de 1793', q0 + 0.3, q1 + 0.1, y0=1080))
    plan(q1, q2, 'prison', (0.50, 0.50), 1.0, (0.50, 0.50), 1.05, visage=None)
    # médaillons ovales : présentés entiers (document), un cadrage plein écran resterait collé au visage
    doc(q2, q3, 'robespierre', crop=(0.06, 0.11, 0.94, 0.72), box=(150, 1030), marge=80, z0=1.0, z1=1.04, foyer=(0.45, 0.35),
        sur=ET('Robespierre', None, q2 + 0.1, q3 + 0.1, y0=1080), visage=(0.216, 0.066, 0.636, 0.557))
    doc(q3, h0, 'declaration', crop=(0.10, 0.03, 0.90, 0.52), box=(160, 1290), marge=80, z0=1.0, z1=1.04, foyer=(0.5, 0.4), visage=None)
    # 13. Thermidor : Danton, l'arrestation de Robespierre, la chute
    h1, h2, h3 = cut('thermidor', 'Devenu'), cut('thermidor', 'Robespierre', 2), cut('thermidor', 'Sa')
    doc(h0, h2, 'danton', crop=(0.06, 0.07, 0.95, 0.76), box=(130, 1010), marge=80, z0=1.0, z1=1.05, foyer=(0.47, 0.36),
        sur=ET('Danton', None, h0 + 0.15, h1 + 0.1), visage=(0.27, 0.145, 0.663, 0.58))
    plan(h2, h3, 'arrestrob', (0.45, 0.60), 1.0, (0.45, 0.60), 1.06, visage=None)
    j0 = E('thermidor') + 0.25
    plan(h3, j0, 'thermidor', (0.50, 0.55), 1.0, (0.50, 0.55), 1.05, visage=None)
    # 14. le Directoire : les cinq directeurs (≈ 9 s), les deux Conseils, l'éventail aux assignats
    j1, j2, u0 = cut('directoire', 'tandis', d=0.3), cut('directoire', 'difficultés'), cut('brumaire', 'Pendant')
    film.plan(j0, j1, compo_directoire(), fond_blanc=True)
    film.plan(j1, j2, compo_conseils(), fond_blanc=True)
    doc(j2, u0, 'eventail', box=(380, 1180), marge=50, z0=1.0, z1=1.04, foyer=(0.5, 0.5), visage=None)
    # 15. Bonaparte : Arcole, le 18 Brumaire, la fin de la Révolution
    u1, u2, y0_ = cut('brumaire', 'Le'), cut('brumaire', "C'est"), cut('heritage', 'En')
    plan(u0, u1, 'arcole', (0.58, 0.30), 1.0, (0.58, 0.30), 1.06, visage=V_ARC,
         sur=ET('Bonaparte', 'au pont d’Arcole, 1796', u0 + 0.15, u1 + 0.1, y0=1100))
    plan(u1, u2, 'brumaire', (0.55, 0.60), 1.0, (0.55, 0.60), 1.06, visage=None,
         sur=DT(w('brumaire', '9') - 0.05, '1799', '18 Brumaire', t1=u2 + 0.1))
    plan(u2, y0_, 'brumaire', (0.55, 0.62), 1.4, (0.55, 0.62), 1.48, visage=None)
    # 16. l'héritage : les départements, la Fédération ; les limites : Olympe de Gouges, l'esclavage
    y1, z0 = cut('heritage', 'Le'), cut('limites', 'Mais')
    doc(y0_, y1, 'departements', box=(330, 1250), marge=40, z0=1.0, z1=1.05, foyer=(0.5, 0.5), visage=None)
    plan(y1, z0, 'federation', (0.40, 0.55), 1.0, (0.58, 0.55), 1.0, visage=None,
         sur=ET('Fête de la Fédération', '14 juillet 1790', y1 + 0.2, z0 + 0.1))
    z1, z2, z3, f0 = cut('limites', 'les', 2), cut('limites', "L'esclavage,"), cut('limites', 'est', 2), cut('diffusion', 'Les')
    plan(z0, z2, 'olympe', (0.45, 0.42), 1.0, (0.45, 0.42), 1.03, visage=V_OLY,
         sur=ET('Olympe de Gouges', 'femme de lettres', w('limites', 'Olympe') - 0.1, z1 - 0.15, y0=1110))
    plan(z2, z3, 'toussaint', (0.50, 0.40), 1.05, (0.50, 0.40), 1.11, visage=V_TOUS,
         sur=ET('Toussaint Louverture', 'Saint-Domingue', z2 + 0.15, z3 + 0.1, y0=1100))
    plan(z3, f0, 'consul', (0.56, 0.36), 1.0, (0.56, 0.36), 1.06, visage=V_CONS)
    # 17. la diffusion : les droits de l'homme proclamés à La Haye (1795)
    q9 = cut('essentiel', 'Ce', d=0.30)
    doc(f0, q9, 'batave', box=(160, 1290), marge=80, z0=1.0, z1=1.05, foyer=(0.5, 0.25), visage=None,
        sur=ET('La Haye, 1795', 'les droits de l’homme proclamés', f0 + 0.3, q9 + 0.1, y0=1080))
    # 18. ce qu'il faut retenir (la voix dit les phrases)
    e = lambda x, occ=1: wt('essentiel', x, occ)
    items = [('1789', 'La prise de la Bastille et la', 'Déclaration des droits de l’homme.', e('1789')),
             ('1792', 'La chute de la monarchie et la', 'naissance de la Première République.', e('1792')),
             ('1799', 'Le coup d’État de Bonaparte', 'marque la fin de la Révolution.', e('1799'))]
    t_f = e('Ce') - 0.1
    film.plan(q9, DUREE + 1, lambda t, ts, te: fiche(t, t_f, 'La Révolution française', '1789 – 1799', e('retenir.') - 0.1, e('retenir.') + 0.2,
                                                     items, frise=True, y_titre=130, y0=760, pas=300), fond_blanc=True)
construire()

from sous_titres import CHUNKS
film.st = SousTitres(film, CHUNKS)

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
        open(f'{OUT}/revolution.srt', 'w', encoding='utf-8').write('\n'.join(lignes)); print(f'{OUT}/revolution.srt', len(lignes))
    elif cmd == 'video':
        film.rendre(f'{OUT}/revolution', AUDIO, OUT)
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
            fr = Photo(img('thevenin'), (0.48, 0.45), 1.0).frame(0.5); fr.alpha_composite(degrade_bas())
            ouverture(fr, 10.0, 0.0, 'La Révolution française', 'Dix ans qui ont changé le monde', taille_min=80)
            fr.convert('RGB').save(f'{OUT}/vignette.jpg', quality=92)
            nom = 'vignette.usage.json'
        REGT = {r['sha256']: r for r in REG.values()}
        def kind(p, h): return 'carte' if REGT.get(h, {}).get('categorie', '') == 'carte' else 'visuel'
        chemins = sorted(set(USED.values())) if cmd == 'usage' else [R(IMG['thevenin'])]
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
