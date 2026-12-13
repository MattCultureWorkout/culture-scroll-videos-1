"""Jules César — Le conquérant qui a fait basculer Rome : refonte au format DA Poulitos (12/12/2026, Guidelines V1.16) ;
corrections de l'éditeur du 13/12/2026 (titre dit par la voix sans chevauchement, Crassus, Octave, calendrier en archive,
Cléopâtre VII de Berlin, ordre chronologique de la fiche).

Squelette de films/revolution (lui-même issu de films/garibaldi, films/camus et films/victor-hugo). Texte validé par
l'éditeur (script.py, V3 du 30/11/2026, inchangé) ; voix Vivienne existante (productions/jules-cesar/vo_v3, aucune
nouvelle synthèse), minutage mot à mot minutage_vivienne.json ; bande-son reconstituée à l'identique (music.py et mix.py
sur score.py, voix placée par engine.py) ; archives déjà vérifiées (ressources.py) ; carte MAP-0007 (Cliopatria,
mention à l'écran). Fichiers des ressources : magasin indiqué au registre (f1, f2…), d'après magasins.json.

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
OUT = os.environ.get('VH_OUT', '/home/claude/films/jules-cesar/out')
AUDIO = os.environ.get('VH_AUDIO', '/home/claude/films/jules-cesar/mix.wav')
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ ressources (registre, statut VÉRIFIÉ exigé)
REG = {r['id']: r for r in csv.DictReader(open(os.path.join(BIB, 'registre.csv'), encoding='utf-8'))}
MAGASINS = json.load(open(os.path.join(BIB, 'magasins.json'), encoding='utf-8'))
USED = {}
def R(rid):
    """Chemin du fichier exact : « f2:fichiers/ID.ext » → clone du magasin f2 (magasins.json), quel que soit le magasin."""
    r = REG[rid]
    if r['statut'] != 'VÉRIFIÉ': raise SystemExit(f'{rid} n’est pas VÉRIFIÉ ({r["statut"]})')
    if r['fichier']:
        m, rel = r['fichier'].split(':', 1)
        p = os.path.normpath(os.path.join(BIB, MAGASINS[m]['local'], rel))
        if not os.path.exists(p): raise SystemExit(f'{rid} : fichier absent ({p}) — cloner le magasin {m} ({MAGASINS[m]["depot"]})')
    else: p = os.path.join('/home/claude', r['fichier_original'])   # fonds Natural Earth régénérés par setup.sh
    USED[rid] = p
    return p
from ressources import IMG, ZONES, OVALES
def img(k): return R(IMG[k])

MIN = json.load(open(os.path.join(ICI, 'minutage_vivienne.json')))
DUREE = json.load(open(os.path.join(ICI, 'audio_vivienne.json')))['duree']
TOTAL = DUREE  # attendu par render.py (relevé du contrôle avant rendu)
film = Film(MIN, DUREE)
wt, S, E = film.wt, film.debut, film.fin
cut = lambda scene, word, occ=1, d=0.15: wt(scene, word, occ) - d

# ------------------------------------------------------------------ outils de plan (repris de films/revolution)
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

def zone(key, c):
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
V_TRIOMPHE = (0.62, 0.10, 0.73, 0.22)   # ART-0083, César sur son char
V_BUSTE = (0.40, 0.15, 0.62, 0.40)      # ART-0035
V_RELIEF = (0.40, 0.30, 0.56, 0.50)     # ART-0036
V_POMPEE = (0.30, 0.15, 0.70, 0.85)     # ART-0093
V_CRASSUS = (0.33, 0.20, 0.65, 0.80)    # ART-0092
V_VERCI = (0.27, 0.22, 0.33, 0.31)      # ART-0094, Vercingétorix à cheval
V_CESAR_ROYER = (0.53, 0.27, 0.59, 0.36)
V_DPOMPEE = (0.15, 0.25, 0.32, 0.70)    # ART-0051, avers
V_SENAT = (0.47, 0.05, 0.55, 0.15)      # ART-0046, César debout
V_RUBICON = (0.47, 0.06, 0.54, 0.17)    # ART-0096
V_CLEO = (0.27, 0.27, 0.95, 0.84)      # ART-0169, Cléopâtre VII (fractions du recadrage)
V_YVON = (0.50, 0.21, 0.56, 0.33)       # ART-0097
V_BOLS = (0.15, 0.10, 0.55, 0.45)       # ART-0043
V_DENIER = (0.12, 0.25, 0.36, 0.75)     # ART-0040, avers
V_BRUTUS = (0.35, 0.25, 0.62, 0.65)     # ART-0050
V_OCTAVE = (0.30, 0.10, 0.78, 0.73)    # ART-0042, effigie d'Octave seule (fractions du recadrage de la pièce de gauche)
V_AUGUSTE = (0.20, 0.20, 0.80, 0.80)    # ART-0064

# ------------------------------------------------------------------ cartes : le monde romain (MAP-0007, Natural Earth)
def _blanc_bas(fr):
    """Aucun élément cartographique derrière les sous-titres : fondu blanc sous y ≈ 1300 ; mention de la source des
    frontières exigée par la licence CC BY 4.0 de MAP-0007 (gris, en bas de la carte)."""
    m = cached('blancbas', lambda: Image.fromarray(np.array([[int(255 * smooth((y - 1250) / 70))] * W for y in range(H)], np.uint8)))
    fr.alpha_composite(Image.merge('RGBA', (*Image.new('RGB', (W, H), BLANC).split(), m)))
    put(fr, cached('src_clio', lambda: text_layer('Frontières d’après Cliopatria (Seshat, CC BY 4.0)', F(30, 400), GRIS)), 72, 1836)
def _zones(cls):
    G = cached('maprome', lambda: json.load(open(img('rome'))))
    return [f for f in G['features'] if f['properties']['cls'] in cls]
def _cam(fr, t, ts, te, C, lon, lat):
    z = 1.0 + 0.025 * clamp((t - ts) / (te - ts)); x, y = C.P(lon, lat)
    return fr.transform((W, H), Image.EXTENT, (x - x / z, y - y / z, x - x / z + W / z, y - y / z + H / z), Image.BICUBIC).convert('RGBA')
def _ville(fr, C, lon, lat, nom, a=1.0, dx=26, dy=-24):
    if a <= 0: return
    x, y = C.P(lon, lat); d = ImageDraw.Draw(fr)
    d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=NOIR + (int(255 * a),))
    put(fr, cached(('ville', nom), lambda: text_layer(nom, F(36, 560), NOIR)), x + dx, y + dy, a)

CM = Carte(16.0, 39.0, 16, yc=700)
def carte_mediterranee():
    """« À cette époque, Rome domine déjà une grande partie du bassin méditerranéen. » Le territoire romain vers
    100 av. J.-C. (corail) apparaît sur « Rome » ; Rome située."""
    def calques():
        img('terres'); M0 = CM.fond(); M1 = CM.aplat(M0, _zones(('r100',)), CORAIL)
        return CM.reduire(M0), CM.reduire(M1)
    def fn(t, ts, te):
        M0, M1 = cached('medit', calques)
        a = fade(t, wt('republique', 'Rome') - 0.05, 0.6)
        fr = _cam(Image.fromarray((M0 + (M1 - M0) * a).astype(np.uint8)).convert('RGBA'), t, ts, te, CM, 16.0, 39.0)
        _blanc_bas(fr)
        carte_titre(fr, t, ts + 0.1, 'Rome vers 100 av. J.-C.')
        carte_legende(fr, [(CORAIL, 'Territoire romain', a)])
        return fr
    fn.cle = 'rome'; fn.agr = lambda: 1.0
    return fn

CG = Carte(7.0, 45.0, 34, yc=700)
def carte_gaule():
    """Rappel narratif déclaré (même carte, plus près) : « César devient consul, puis obtient le commandement de
    plusieurs provinces » : provinces de César (safran) sur « provinces » ; « ses légions envahissent la Gaule » :
    la Gaule chevelue (bleu canard) sur « Gaule » ; titre « La guerre des Gaules » au début de la phrase."""
    PROV = ('cisalpine', 'narbonnaise', 'illyrie')
    def calques():
        img('terres'); M0 = CG.aplat(CG.fond(), _zones(('r58',)), CORAIL); M1 = CG.aplat(M0, _zones(PROV), SAFRAN)
        M2 = CG.aplat(M1, _zones(('gaule',)), CANARD)
        return CG.reduire(M0), CG.reduire(M1), CG.reduire(M2)
    t_g = S('gaule')
    def fn(t, ts, te):
        M0, M1, M2 = cached('gaule', calques)
        a1 = fade(t, wt('triumvirat', 'provinces.') - 0.05, 0.6); a2 = fade(t, wt('gaule', 'Gaule,') - 0.05, 0.6)
        fr = Image.fromarray((M0 + (M1 - M0) * a1 + (M2 - M1) * a2).astype(np.uint8)).convert('RGBA')
        fr = _cam(fr, t, ts, te, CG, 7.0, 45.0)
        _ville(fr, CG, 12.48, 41.9, 'Rome', 1.0)
        _blanc_bas(fr)
        if t < t_g - 0.2: carte_titre(fr, t, ts + 0.1, 'Les provinces de César')
        else: carte_titre(fr, t, t_g - 0.2, 'La guerre des Gaules')
        carte_legende(fr, [(CORAIL, 'Territoire romain', 1.0), (SAFRAN, 'Provinces confiées à César', a1),
                           (CANARD, 'Gaule conquise, 58-50 av. J.-C.', a2)])
        return fr
    fn.cle = 'rome'; fn.agr = lambda: 1.0
    return fn

# ------------------------------------------------------------------ compositions de personnages
TW, TH = 300, 560
def compo_triumvirat():
    """« Cette alliance, conclue en 60 avant Jésus-Christ, est appelée le premier triumvirat. » Les trois portraits
    de la séquence (même séquence continue : relief de César, Pompée, Crassus), nom sous chacun ; zoom très lent."""
    PORTS = [('César', 'relief', (0.30, 0.22, 0.66, 0.62), V_RELIEF, None), ('Pompée', 'pompee', (0.27, 0.08, 0.73, 0.90), V_POMPEE, None),
             ('Crassus', 'crassus', (0.30, 0.15, 0.70, 0.90), V_CRASSUS, None)]   # « portrait présumé » : Sources et crédits seulement (13/12/2026)
    POSP = [(68 + i * (TW + 22), 400) for i in range(3)]
    def base():
        im = Image.new('RGBA', (W, H), BLANC + (255,)); d = ImageDraw.Draw(im)
        put(im, text_layer('Le premier triumvirat', F(64, 640), NOIR), 68, 200)
        put(im, text_layer('60 av. J.-C.', F(40, 400), GRIS), 68, 290)
        faces = []
        for (nom, key, box, vis, sous), (x, y) in zip(PORTS, POSP):
            p = Image.open(img(key)).convert('RGB'); w0, h0 = p.size
            bx = (int(box[0] * w0), int(box[1] * h0), int(box[2] * w0), int(box[3] * h0)); p = p.crop(bx)
            r = max(TW / p.width, TH / p.height); pw, ph = round(p.width * r), round(p.height * r)
            p = p.resize((pw, ph), Image.LANCZOS); ox, oy = (pw - TW) // 2, (ph - TH) // 2
            p = p.crop((ox, oy, ox + TW, oy + TH)); im.paste(p, (x, y))
            fx = lambda u: x + ((u * w0 - bx[0]) * r - ox); fy = lambda v: y + ((v * h0 - bx[1]) * r - oy)
            faces.append((max(x, fx(vis[0])), max(y, fy(vis[1])), min(x + TW, fx(vis[2])), min(y + TH, fy(vis[3]))))
            d.rectangle((x, y + TH + 12, x + 56, y + TH + 18), fill=CORAIL)
            put(im, text_layer(nom, F(44, 620), NOIR), x, y + TH + 34)
            if sous: put(im, text_layer(sous, F(32, 460), GRIS), x, y + TH + 94)
        return im, faces
    Z0, Z1, FOY = 1.0, 1.025, (W / 2, 640)
    def zoom(t, ts, te): return Z0 + (Z1 - Z0) * smooth(clamp((t - ts) / (te - ts)))
    def fn(t, ts, te):
        im, _ = cached('compo_tri', base); z = zoom(t, ts, te); fx, fy = FOY
        x0, y0 = fx - fx / z, fy - fy / z
        return im.transform((W, H), Image.EXTENT, (x0, y0, x0 + W / z, y0 + H / z), Image.BICUBIC)
    fn.cle = 'triumvirat'; fn.agr = lambda: 1.0
    fn.visages = [p[3] for p in PORTS]
    def vis(t, ts, te):
        _, faces = cached('compo_tri', base); z = zoom(t, ts, te); fx, fy = FOY
        return [((a - fx) * z + fx, (b - fy) * z + fy, (c - fx) * z + fx, (e - fy) * z + fy) for a, b, c, e in faces]
    fn.visage_ecran = vis
    return fn

def compo_calendrier():
    """« … et fait adopter un nouveau calendrier, le calendrier julien, à l'origine de celui que nous utilisons
    aujourd'hui » : composition fixe et sobre (13/12/2026, demande de l'éditeur) ; l'archive est l'élément visuel
    principal : gravure de la fin du XVIe siècle reproduisant un véritable calendrier romain antique (ART-0168),
    postérieur à la réforme ; les trois informations essentielles au-dessus ; légendes distinctes pour la réforme
    (46 av. J.-C.) et pour la datation du document représenté."""
    CROP = (0.165, 0.025, 0.845, 0.935)            # la tablette seule : ni marge du papier, ni compas, ni adresse gravée
    def base():
        im = Image.new('RGBA', (W, H), BLANC + (255,)); d = ImageDraw.Draw(im)
        put(im, text_layer('Le calendrier julien', F(64, 640), NOIR), 68, 120)
        put(im, text_layer('Réforme de César, 46 av. J.-C.', F(40, 400), GRIS), 68, 208)
        for i, txt in enumerate(('365 jours, 12 mois', 'Une année bissextile tous les quatre ans')):
            y = 292 + i * 66
            d.rectangle((68, y + 22, 68 + 36, y + 27), fill=CORAIL)
            put(im, text_layer(txt, F(44, 500), NOIR), 124, y)
        p = Image.open(img('calendrier')).convert('RGB'); w0, h0 = p.size
        p = p.crop((int(CROP[0] * w0), int(CROP[1] * h0), int(CROP[2] * w0), int(CROP[3] * h0)))
        bw = 940; bh = round(p.height * bw / p.width)
        im.paste(p.resize((bw, bh), Image.LANCZOS), ((W - bw) // 2, 440))
        y = 440 + bh + 14
        put(im, text_layer('Calendrier romain antique, gravé après la réforme', F(30, 400), GRIS), (W - bw) // 2, y)
        put(im, text_layer('(reproduction gravée de la fin du XVIe siècle)', F(30, 400), GRIS), (W - bw) // 2, y + 40)
        return im
    def fn(t, ts, te): return cached('compo_cal', base).copy()
    fn.cle = 'calendrier'; fn.agr = lambda: 1.0; fn.visages = []
    fn.visage_ecran = lambda t, ts, te: []
    return fn

def compo_octave():
    """« Octave, le petit-neveu et héritier adoptif de César » : l'effigie d'Octave seule (pièce de gauche de la
    monnaie ART-0042), agrandie pour que le visage soit bien visible ; son nom dessous (13/12/2026 : seconde effigie
    et mention « César divinisé » retirées, demande de l'éditeur)."""
    dc = cached(('doc', 'octave1'), lambda: Document(img('octave'), crop=(0.07, 0.14, 0.47, 0.91), box=(250, 1180), marge=50,
                                                      z0=1.0, z1=1.04, foyer=(0.55, 0.40)))
    avance = lambda t, ts, te: clamp((t - ts) / (te - ts))
    def fn(t, ts, te):
        p = avance(t, ts, te); fr = dc.frame(p); d = ImageDraw.Draw(fr)
        x, y = dc.ecran(0.5, 1.0, p)
        b = text_layer('Octave', F(50, 640), NOIR)
        d.rectangle((x - 28, y + 22, x + 28, y + 28), fill=CORAIL)
        put(fr, b, int(x - (b[0].width - 2 * b[1]) / 2), int(y + 40))
        return fr
    fn.cle = 'octave'; fn.agr = lambda: 1.0
    _visages(fn, V_OCTAVE, dc.ecran, avance)
    return fn

def construire():
    """Découpage (12/12/2026 ; Guidelines V1.16 § 8.2, § 9.1, § 10) : une image, une séquence ; chaque coupe sur les mots
    qui justifient l'image (relevé : controle/coupes.txt) ; un rappel narratif déclaré (la carte du monde romain)."""
    w = wt
    # 1. accroche : le triomphe (célébrité, pouvoir) ; titre sur le buste de Ferrucci
    a1, r0 = cut('accroche', 'Pourtant,'), cut('republique', 'Jules')
    plan(0.0, a1, 'triomphe', (0.68, 0.30), 1.25, (0.68, 0.30), 1.32, visage=V_TRIOMPHE)
    # titre dit par la voix (scène « titre », 13/12/2026) ; carton visible seulement entre le dernier sous-titre de
    # l'accroche (fin du mot + 0,30 s) et le premier de la République : aucun chevauchement titre / sous-titres
    t_tit = S('titre') - 0.10; t_fin_tit = w('titre', 'Rome.', end=True) + 0.20
    def ouv(fr, t):
        g = fade(t, t_tit, 0.4) * (1 - fade(t, t_fin_tit, 0.5))
        if g > 0:
            d = degrade_bas().copy(); d.putalpha(d.getchannel('A').point(lambda v: int(v * g))); fr.alpha_composite(d)
            tmp = Image.new('RGBA', fr.size, (0, 0, 0, 0))
            ouverture(tmp, t, t_tit, 'Jules César', 'Le conquérant qui a fait basculer Rome', taille_min=80)
            if g < 1: tmp.putalpha(tmp.getchannel('A').point(lambda v: int(v * g)))
            fr.alpha_composite(tmp)
    plan(a1, r0, 'buste', (0.50, 0.30), 1.0, (0.50, 0.30), 1.05, sur=ouv, visage=V_BUSTE)
    # 2. la République : une famille aristocratique (Boscoreale) ; la carte ; le Sénat ; la violence des factions
    r1, r2, r3, k0 = cut('republique', 'À'), cut('republique', "C'est"), cut('republique', 'Mais', 2), cut('triumvirat', 'Ambitieux,')
    plan(r0, r1, 'fresque', (0.45, 0.42), 1.0, (0.45, 0.42), 1.05, visage=None)
    film.plan(r1, r2, carte_mediterranee(), fond_blanc=True)
    plan(r2, r3, 'senateurs', (0.55, 0.62), 1.0, (0.55, 0.62), 1.06, visage=None,
         sur=ET('Le Sénat', None, r2 + 0.4, r3 + 0.1, y0=1100))
    doc(r3, k0, 'marius', crop=(0.15, 0.10, 0.85, 0.80), box=(250, 1250), marge=60, z0=1.0, z1=1.04, foyer=(0.5, 0.45), visage=None)
    # 3. le triumvirat : César, Pompée, Crassus, puis les trois réunis ; consul et provinces (carte, rappel)
    k1, k2, k3, k4 = cut('triumvirat', 'Pompée,'), cut('triumvirat', 'et', 2), cut('triumvirat', 'Cette'), cut('triumvirat', 'César', 2)
    plan(k0, k1, 'relief', (0.50, 0.42), 1.0, (0.50, 0.42), 1.06, visage=V_RELIEF)
    doc(k1, k2, 'pompee', crop=(0.27, 0.06, 0.73, 0.94), box=(160, 1290), marge=60, z0=1.0, z1=1.04, foyer=(0.5, 0.4), visage=((0.33 - 0.27) / 0.46, (0.15 - 0.06) / 0.88, (0.67 - 0.27) / 0.46, (0.80 - 0.06) / 0.88))   # nommé par la voix et la composition
    doc(k2, k3, 'crassus', crop=(0.28, 0.08, 0.72, 0.96), box=(160, 1290), marge=60, z0=1.0, z1=1.04, foyer=(0.5, 0.4), visage=((0.33 - 0.28) / 0.44, (0.20 - 0.08) / 0.88, (0.65 - 0.28) / 0.44, (0.80 - 0.08) / 0.88))  # « portrait présumé » : composition
    film.plan(k3, k4, compo_triumvirat(), fond_blanc=True)
    g1 = cut('gaule', 'Les')
    film.plan(k4, g1, carte_gaule(), fond_blanc=True)
    # 4. la Gaule : les peuples gaulois (Chassériau) ; Vercingétorix et Alésia (Royer) ; butin ; captifs
    g2, l1, l2, l3, b0 = cut('gaule', 'derrière'), cut('alesia', 'remporte'), cut('alesia', 'lui'), cut('alesia', 'Pour'), cut('rubicon', 'À')
    plan(g1, g2, 'gaulois', (0.50, 0.50), 1.0, (0.50, 0.50), 1.05, visage=None,
         sur=DT(w('gaule', 'résister.') - 0.05, '52', 'av. J.-C.', t1=g2 + 0.3))
    plan(g2, l1, 'royer', (0.27, 0.30), 1.25, (0.27, 0.30), 1.31, visage=V_VERCI,
         sur=ET('Vercingétorix', None, g2 + 0.1, l1 + 0.1, y0=1100))
    plan(l1, l2, 'royer', (0.56, 0.42), 1.25, (0.56, 0.40), 1.31, visage=V_CESAR_ROYER,
         sur=ET('Alésia', '52 av. J.-C.', l1 + 0.1, l2 + 0.1, y0=1100))
    plan(l2, l3, 'trophees', (0.62, 0.62), 1.0, (0.62, 0.62), 1.05, visage=None)
    plan(l3, b0, 'captifs', (0.50, 0.55), 1.0, (0.50, 0.55), 1.05, visage=None)
    # 5. le Rubicon : Rome ; Pompée ; le Sénat ; le passage du Rubicon (Boulanger, trois cadrages) ; la guerre civile
    b1, b2, b3, b4, b5, b6, x0 = (cut('rubicon', 'Pompée'), cut('rubicon', 'Le', 2), cut('rubicon', 'En'), cut('rubicon', 'Il'),
                                  cut('rubicon', 'Selon'), cut('rubicon', 'En', 3), cut('guerre', 'Il'))
    plan(b0, b1, 'forum', (0.50, 0.55), 1.0, (0.50, 0.55), 1.05, visage=None,
         sur=ET('Rome', 'le Forum', b0 + 0.1, b1 + 0.1, y0=1100))  # « À Rome, cette puissance inquiète. Crassus est mort »
    doc(b1, b2, 'denier_pompee', crop=(0.03, 0.10, 0.47, 0.85), box=(300, 1200), marge=120, z0=1.0, z1=1.04, foyer=(0.5, 0.45),
        visage=((0.15 - 0.03) / 0.44, (0.25 - 0.10) / 0.75, (0.32 - 0.03) / 0.44, (0.70 - 0.10) / 0.75))   # Pompée : nommé par la voix
    doc(b2, b3, 'senat', box=(160, 1260), marge=50, z0=1.0, z1=1.04, foyer=(0.5, 0.3), visage=V_SENAT)
    plan(b3, b5, 'rubicon', (0.50, 0.45), 1.0, (0.50, 0.42), 1.08, visage=V_RUBICON,
         sur=DT(w('rubicon', '49') - 0.05, '49', 'av. J.-C. · le Rubicon', t1=b4 + 0.1))  # le passage du Rubicon, en entier
    # « Selon la tradition, il prononce alors ces mots » : César, celui qui parle (agrandissement limité : 1 382 px)
    plan(b5, b6, 'rubicon', (0.50, 0.24), 1.30, (0.50, 0.22), 1.36, visage=V_RUBICON)
    plan(b6, x0, 'guerre', (0.62, 0.50), 1.0, (0.62, 0.50), 1.05, visage=None)
    # 6. Pharsale (cassone : la bataille, puis la mort de Pompée en Égypte) ; Cléopâtre
    x1, p0 = cut('guerre', "C'est"), cut('pouvoir', 'Après')
    doc(x0, x1, 'pharsale', crop=(0.55, 0.0, 1.0, 1.0), box=(470, 1290), marge=40, z0=1.0, z1=1.04, foyer=(0.5, 0.5), visage=None,
        sur=DT(w('guerre', '48') - 0.05, '48', 'av. J.-C. · Pharsale', t1=x1 + 0.1, base=330, sombre=True))
    doc(x1, p0, 'cleopatre', crop=(0.06, 0.04, 0.94, 0.92), box=(150, 1060), marge=60, z0=1.0, z1=1.04, foyer=(0.6, 0.45),
        visage=V_CLEO, sur=ET('Cléopâtre VII', 'reine d’Égypte', x1 + 0.1, p0 + 0.1, y0=1110))   # portrait antique (13/12/2026)
    # 7. le pouvoir : le maître de Rome (Yvon) ; réformes, vétérans, calendrier ; dictateur à vie (Bolswert, denier)
    p1, p2, p3, p4 = cut('pouvoir', 'Il'), cut('pouvoir', 'Mais'), cut('pouvoir', 'En', 2), cut('pouvoir', 'Pour')
    doc(p0, p1, 'yvon', crop=(0.30, 0.04, 0.80, 0.96), box=(160, 1290), marge=50, z0=1.0, z1=1.05, foyer=(0.44, 0.33),
        visage=((0.50 - 0.30) / 0.5, (0.21 - 0.04) / 0.92, (0.56 - 0.30) / 0.5, (0.33 - 0.04) / 0.92))
    pc = cut('pouvoir', 'nouveau')    # « et fait adopter un nouveau calendrier » : décision de l'éditeur du 12/12/2026
    plan(p1, pc, 'legion', (0.50, 0.50), 1.0, (0.50, 0.50), 1.05, visage=None)   # « distribue des terres à ses anciens soldats »
    film.plan(pc, p2, compo_calendrier(), fond_blanc=True)
    plan(p2, p3, 'bolswert', (0.42, 0.30), 1.12, (0.42, 0.30), 1.17, visage=V_BOLS)
    doc(p3, p4, 'denier', crop=(0.02, 0.10, 0.50, 0.92), box=(470, 1290), marge=130, z0=1.0, z1=1.05, foyer=(0.5, 0.5),
        visage=((0.12 - 0.02) / 0.48, (0.25 - 0.10) / 0.82, (0.36 - 0.02) / 0.48, (0.75 - 0.10) / 0.82),
        sur=DT(w('pouvoir', '44') - 0.05, '44', 'av. J.-C. · dictateur à vie', t1=w('pouvoir', 'temporaire.', end=True), base=330, sombre=True))
    # 8. les ides de mars : l'assassinat (Camuccini) ; Brutus ; la mort de César (Gérôme)
    i1, i2, u0 = cut('ides', 'Brutus', 2), cut('ides', 'Les'), cut('auguste', 'De')
    doc(p4, i1, 'camuccini', crop=(0.22, 0.22, 0.82, 0.97), box=(470, 1290), marge=40, z0=1.0, z1=1.05, foyer=(0.5, 0.4), visage=None,
        sur=DT(w('ides', '15') - 0.05, '44', 'av. J.-C. · 15 mars', t1=i1 + 0.1, base=330, sombre=True))
    doc(i1, i2, 'brutus', crop=(0.25, 0.25, 0.75, 0.75), box=(300, 1200), marge=150, z0=1.0, z1=1.04, foyer=(0.5, 0.5),
        visage=((0.35 - 0.25) / 0.5, 0.0, (0.62 - 0.25) / 0.5, (0.65 - 0.25) / 0.5),
        sur=ET('Brutus', None, i1 + 0.1, i2 + 0.1, y0=1100))
    doc(i2, u0, 'gerome', crop=(0.40, 0.08, 0.92, 0.78), box=(200, 1290), marge=40, z0=1.0, z1=1.05, foyer=(0.5, 0.5), visage=None)
    # 9. Auguste : les guerres civiles (Actium) ; Octave héritier de César ; Auguste, premier empereur
    u1, u2, q9 = cut('auguste', 'Octave,'), cut('auguste', 'En'), cut('retenir', 'Ce', d=0.30)
    plan(u0, u1, 'actium', (0.45, 0.55), 1.0, (0.45, 0.55), 1.05, visage=None)
    film.plan(u1, u2, compo_octave(), fond_blanc=True)
    doc(u2, q9, 'auguste', crop=(0.08, 0.05, 0.92, 0.95), box=(450, 1290), marge=40, z0=1.0, z1=1.04, foyer=(0.5, 0.4), visage=((0.20 - 0.08) / 0.84, (0.20 - 0.05) / 0.90, (0.80 - 0.08) / 0.84, (0.80 - 0.05) / 0.90),
        sur=DT(w('auguste', '27') - 0.05, '27', 'av. J.-C. · Auguste empereur', t1=q9 + 0.1, base=330, sombre=True))
    # 10. ce qu'il faut retenir (la voix dit les phrases)
    e = lambda x, occ=1: wt('retenir', x, occ)
    items = [('58-52 av. J.-C.', 'Conquête de la Gaule,', 'victoire d’Alésia.', e('Conquérant')),
             ('49 av. J.-C.', 'Le Rubicon : la guerre civile', 'lui donne le pouvoir.', e('il')),   # « il s'empare du pouvoir » (13/12/2026 : e('il', 2) tombait après 44)
             ('44 av. J.-C.', 'Dictateur à vie,', 'puis assassiné.', e('Nommé')),
             ('27 av. J.-C.', 'Auguste, premier empereur :', 'la République a vécu.', e('Sans'))]
    t_f = e('Ce') - 0.1
    film.plan(q9, DUREE + 1, lambda t, ts, te: fiche(t, t_f, 'Jules César', 'vers 100 – 44 av. J.-C.', e('Jules') - 0.1, e('siècle') - 0.1,
                                                     items, frise=True, y_titre=130, y0=676, pas=258), fond_blanc=True)
construire()

from sous_titres import CHUNKS
film.st = SousTitres(film, CHUNKS)

# ------------------------------------------------------------------ commandes (reprises de films/revolution)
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
        open(f'{OUT}/jules-cesar.srt', 'w', encoding='utf-8').write('\n'.join(lignes)); print(f'{OUT}/jules-cesar.srt', len(lignes))
    elif cmd == 'video':
        film.rendre(f'{OUT}/jules-cesar', AUDIO, OUT)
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
            fr = Photo(img('buste'), (0.50, 0.30), 1.0, zone=zone('buste', (0.5, 0.3))).frame(0.5); fr.alpha_composite(degrade_bas())
            ouverture(fr, 10.0, 0.0, 'Jules César', 'Le conquérant qui a fait basculer Rome', taille_min=80)
            fr.convert('RGB').save(f'{OUT}/vignette.jpg', quality=92)
            nom = 'vignette.usage.json'
        REGT = {r['sha256']: r for r in REG.values()}
        def kind(p, h): return 'carte' if REGT.get(h, {}).get('categorie', '') == 'carte' else 'visuel'
        chemins = sorted(set(USED.values())) if cmd == 'usage' else [R(IMG['buste'])]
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
