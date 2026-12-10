"""Les croisades — De Jérusalem à Constantinople (CG-012 ; charte DIRECTION_ARTISTIQUE.md, Guidelines V1.13).

Squelette de films/victor-hugo (par films/darwin) ; découpage de la planche V2 (retours de l'éditeur du 10/12/2026 sur
la V1 : moins de miniatures successives, titre sur le plan d'ouverture, Saint-Sépulcre, Signol, monnaie de Saladin,
une seule carte pour la quatrième croisade, Sainte-Sophie, Delacroix, Damiette et Tunis sur un même fond, Rouget,
Papety). Passe de retouches du 10/12/2026 : légendes de sujet (artistes et dates des œuvres dans « Sources et crédits »),
fol. 157r (deuxième croisade), Saladin trônant (fol. 251v), Richard et son écu (fol. 259r), siège seul de 1187 (fol. 249r)
avec coupe franche. Voix Vivienne (une requête, 10/12/2026), minutage mot à mot minutage_vivienne.json (minutage.py) ; musique score.py.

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
OUT = os.environ.get('VH_OUT', '/home/claude/films/croisades/out')
AUDIO = os.environ.get('VH_AUDIO', '/home/claude/films/croisades/mix.wav')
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

import cartes as K
K.GEO = {f['properties']['cle']: f for f in json.load(open(img('frontieres')))['features']}   # MAP-0010 du registre

MIN = json.load(open(os.path.join(ICI, 'minutage_vivienne.json')))
DUREE = json.load(open(os.path.join(ICI, 'audio_vivienne.json')))['duree']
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

def photo(key, c0, z0, c1=None, z1=None, sur=None, visage=NON_DECLARE):
    ph = cached(('ph', key, c0, z0, c1, z1), lambda: Photo(img(key), c0, z0, c1, z1))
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

# ------------------------------------------------------------------ cartes animées (aplats et repères au mot qui les nomme)
def calque(cle, fabrique):
    return cached(('calque', cle), fabrique)

def melange(A, B, a):
    if a <= 0: return A.copy()
    if a >= 1: return B.copy()
    return Image.blend(A, B, a)

def partiel(pts, p):
    """Les p premiers pour cent (en longueur) d'un itinéraire (lon, lat)."""
    if p >= 1: return pts
    L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; reste = max(p, 0.001) * sum(L); out = [pts[0]]
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if reste >= l: out.append(b); reste -= l
        else: out.append((a[0] + (b[0] - a[0]) * reste / l, a[1] + (b[1] - a[1]) * reste / l)); break
    return out

def trace(fr, C, pts, p, col=CORAIL, ep=8, tirets=False):
    if p <= 0: return
    q = partiel(pts, p)
    if len(q) > 1: K._trace(fr, C, q, col, ep, tirets=tirets, fleche=p >= 0.98)

def point(fr, C, nom, a, cote='droite', taille=40, txt=None):
    if a <= 0: return
    x, y = C.P(*K.VILLES[nom]); carte_point(fr, x, y, txt or nom, cote, a, taille=taille)

def nom(fr, txt, lon, lat, C, a=1.0, dx=0, dy=0):
    if a <= 0: return
    x, y = C.P(lon, lat); put(fr, cached(('cn', txt), lambda: text_layer(txt, F(44, 600), NOIR)), x + dx, y + dy + 8 * (1 - a), a)

def touche(fn, cle):
    fn.cle = cle; fn.agr = lambda: 1.0; fn.visages = []
    return fn

C95 = K.cadre(1.0, 46.0, 30.0, 47.5)
def carte_1095(t_turcs, t_cl, t_cl1, t_jer):
    """Byzance (corail) ; les Turcs seldjoukides (safran) au mot ; Clermont, bref (au mot, jusqu'à « Il leur fixe ») ;
    Jérusalem au mot « prendre Jérusalem ». Cliopatria 1094 (MAP-0010), fond Natural Earth (MAP-0001)."""
    def fn(t, ts, te):
        R(IMG['terres'])
        A = calque('95a', lambda: K._aplats(C95, K._base('1095', C95), [(['byzance_1095'], CORAIL)]))
        B = calque('95b', lambda: K._aplats(C95, K._base('1095', C95), [(['byzance_1095'], CORAIL), (['seldjoukides_1095'], SAFRAN)]))
        a = fade(t, t_turcs, 0.6); fr = melange(A, B, a)
        nom(fr, 'Empire', 10.5, 37.6, C95, dy=-30); nom(fr, 'byzantin', 10.5, 37.6, C95, dy=20)
        b = fade(t, t_turcs + 0.2, 0.45)
        nom(fr, 'Turcs', 36.8, 35.6, C95, b, dy=-30); nom(fr, 'seldjoukides', 36.8, 35.6, C95, b, dx=-60, dy=20)
        point(fr, C95, 'Constantinople', 1.0, 'droite')
        point(fr, C95, 'Clermont', fade(t, t_cl, 0.4) * (1 - fade(t, t_cl1, 0.4)), 'droite')
        point(fr, C95, 'Jérusalem', fade(t, t_jer, 0.4), 'gauche')
        return fr
    return touche(fn, 'frontieres')

CL = K._levant()
def carte_etats(t_jer, t_noms):
    """Les quatre États latins, un seul plan progressif : la carte vide (titre, Jérusalem), puis le royaume de
    Jérusalem (corail) au mot « royaume », puis Antioche, Édesse et Tripoli (safran) et leurs noms, chacun au mot."""
    def fn(t, ts, te):
        R(IMG['terres'])
        A = calque('lv0', lambda: K._aplats(CL, K._base('levant', CL), []))
        B = calque('lv1', lambda: K._aplats(CL, K._base('levant', CL), [(['jerusalem_1120'], CORAIL)]))
        Cc = calque('lv2', lambda: K._aplats(CL, K._base('levant', CL), [(['jerusalem_1120'], CORAIL),
                                                                          (['antioche_1120', 'edesse_1120', 'tripoli_1120'], SAFRAN)]))
        a, b = fade(t, t_jer, 0.6), fade(t, t_noms[0] - 0.1, 0.6)
        fr = melange(melange(A, B, a), Cc, b)
        carte_titre(fr, t, ts + 0.1, 'Les États latins d’Orient')
        c = fade(t, t_jer + 0.2, 0.45); nom(fr, 'Royaume', 32.45, 33.55, CL, c, dy=-40); nom(fr, 'de Jérusalem', 32.45, 33.55, CL, c, dy=10)
        for (n, lon, lat), tn in zip((('Antioche', 33.9, 36.2), ('Édesse', 38.2, 36.0), ('Tripoli', 33.7, 34.75)), t_noms):
            nom(fr, n, lon, lat, CL, fade(t, tn, 0.45))
        point(fr, CL, 'Jérusalem', 1.0, 'droite')
        return fr
    return touche(fn, 'frontieres')

def carte_accord(t_chemin):
    """Après l'accord (Cliopatria 1188-1192) : la côte gardée par les croisés ; Jérusalem hors de leurs États ;
    le chemin des pèlerins de Jaffa à Jérusalem (tirets) se dessine au mot « pèlerins »."""
    def fn(t, ts, te):
        R(IMG['terres'])
        fr = calque('lv92', lambda: K._aplats(CL, K._base('levant', CL), [(['jerusalem_1192'], CORAIL),
                                                                           (['antioche_1192', 'tripoli_1192'], SAFRAN)])).copy()
        carte_titre(fr, t, ts + 0.1, 'Les États croisés')
        trace(fr, CL, [K.VILLES['Jaffa'], (35.0, 31.9), K.VILLES['Jérusalem']], smooth((t - t_chemin) / 1.2), CORAIL, 6, tirets=True)
        point(fr, CL, 'Jaffa', fade(t, t_chemin, 0.4), 'gauche')
        point(fr, CL, 'Jérusalem', 1.0, 'droite')
        return fr
    return touche(fn, 'frontieres')

def carte_recul(t_recul):
    """Bref repère : les États de 1192, puis ce qu'il en reste après 1272 (fondu au mot « réduisent »), Acre."""
    def fn(t, ts, te):
        R(IMG['terres'])
        A = calque('lv92', lambda: K._aplats(CL, K._base('levant', CL), [(['jerusalem_1192'], CORAIL),
                                                                          (['antioche_1192', 'tripoli_1192'], SAFRAN)]))
        B = calque('lv80', lambda: K._aplats(CL, K._base('levant', CL), [(['jerusalem_1280'], CORAIL), (['tripoli_1280'], SAFRAN)]))
        fr = melange(A, B, fade(t, t_recul, 0.8))
        carte_titre(fr, t, ts + 0.1, 'Les États croisés')
        point(fr, CL, 'Acre', fade(t, t_recul + 0.5, 0.4), 'gauche')
        return fr
    return touche(fn, 'frontieres')

def carte_jerusalem():
    """Repère seul : Jérusalem sur le fond du Levant, sans aplat (phrase du traité ; retours de l'éditeur du 10/12/2026)."""
    def fn(t, ts, te):
        R(IMG['terres'])
        fr = calque('lv0', lambda: K._aplats(CL, K._base('levant', CL), [])).copy()
        point(fr, CL, 'Jérusalem', fade(t, ts + 0.2, 0.4), 'droite')
        return fr
    return touche(fn, 'frontieres')

C04 = K.cadre(10.5, 33.0, 29.5, 46.5)
ROUTE = [K.VILLES['Venise'], (14.3, 43.6), (17.6, 41.2), (19.6, 39.5), (21.5, 37.0), (23.6, 36.2), (25.0, 37.6),
         (26.1, 39.8), (26.5, 40.3), K.VILLES['Constantinople']]
PREVU = ROUTE[:5] + [(24.5, 34.5), (29.5, 32.0), K.VILLES['Damiette']]
def carte_1204(t_prevu, t_egypte, t_detour, t_cst):
    """Une seule carte : la route prévue vers l'Égypte (tirets, se dessine jusqu'à « l'Égypte ») ; « En chemin » :
    elle passe au gris et le détour vers Constantinople se dessine (trait plein) jusqu'au nom de la ville."""
    def fn(t, ts, te):
        R(IMG['terres'])
        fr = calque('c04', lambda: K._aplats(C04, K._base('1204', C04), [])).copy()
        g = fade(t, t_detour, 0.5); col = tuple(int(c * (1 - g) + 200 * g) for c in CORAIL)
        trace(fr, C04, PREVU, smooth((t - t_prevu) / max(0.6, t_egypte - t_prevu)), col, 7, tirets=True)
        trace(fr, C04, ROUTE, smooth((t - t_detour) / max(0.6, t_cst - t_detour)), CORAIL, 8)
        point(fr, C04, 'Venise', 1.0, 'droite')
        nom(fr, 'Égypte', 29.0, 29.5, C04, fade(t, t_egypte - 0.3, 0.45))
        point(fr, C04, 'Constantinople', fade(t, t_cst - 0.2, 0.4), 'gauche')
        return fr
    return touche(fn, 'frontieres')

CLO = K.cadre(2.0, 41.5, 30.0, 45.0)
EGY = [K.VILLES['Aigues-Mortes'], (7.5, 40.5), (12.0, 38.2), (20.0, 35.6), (32.5, 34.8), (33.2, 33.6), K.VILLES['Damiette']]
TUN = [K.VILLES['Aigues-Mortes'], (6.5, 40.5), (9.2, 38.6), K.VILLES['Tunis']]
def carte_louis(t_jer, t_dam0, t_dam, t_gris, t_tun0, t_tun):
    """Damiette et Tunis sur un même fond : Jérusalem (au mot), la route d'Égypte se dessine jusqu'à Damiette (au mot) ;
    elle passe au gris après la défaite ; la route de Tunis se dessine jusqu'à Tunis (au mot)."""
    def fn(t, ts, te):
        R(IMG['terres'])
        fr = calque('clo', lambda: K._aplats(CLO, K._base('louis', CLO), [])).copy()
        g = fade(t, t_gris, 0.6); col = tuple(int(c * (1 - g) + 205 * g) for c in CORAIL)
        trace(fr, CLO, EGY, smooth((t - t_dam0) / max(0.6, t_dam - t_dam0)), col, 8)
        trace(fr, CLO, TUN, smooth((t - t_tun0) / max(0.6, t_tun - t_tun0)), CORAIL, 8)
        point(fr, CLO, 'Aigues-Mortes', 1.0, 'droite', 36)
        point(fr, CLO, 'Jérusalem', fade(t, t_jer, 0.4), 'droite')
        point(fr, CLO, 'Damiette', fade(t, t_dam - 0.2, 0.4), 'gauche')
        point(fr, CLO, 'Tunis', fade(t, t_tun - 0.2, 0.4), 'dessous')
        return fr
    return touche(fn, 'frontieres')

# ------------------------------------------------------------------ découpage
def construire():
    # 1. le départ de Godefroy et de ses compagnons (fol. 13r : cavaliers et chevaux) ; 1096 ; puis le départ pour la
    #    deuxième croisade (fol. 157r : chevaliers en mailles) ; carton après l'accroche, dit par la voix (scène « titre »)
    a00, a0 = cut('intro', 'Au'), cut('appel', 'Tout'); t_tit = wt('intro', 'sillage.', end=True) + 0.15
    plan(0.0, a00, 'depart', (0.56, 0.52), 1.22, (0.46, 0.52), 1.22,
         sur=lambda fr, t: date(fr, t, wt('intro', '1096,') - 0.1, '1096', t1=a00 + 0.2), visage=None)
    t_fin_tit = wt('titre', 'Jérusalem.', end=True) + 0.3
    def ouv(fr, t):
        etiquette(fr, t, a00 + 0.3, t_tit - 0.3, 'Deuxième croisade', 'Conrad III et ses chevaliers partent')
        g = fade(t, t_tit - 0.4, 0.6) * (1 - fade(t, t_fin_tit, 0.6))
        if g > 0:
            d = degrade_bas().copy(); d.putalpha(d.getchannel('A').point(lambda v: int(v * g))); fr.alpha_composite(d)
            if t < t_fin_tit + 0.6:
                tmp = Image.new('RGBA', fr.size, (0, 0, 0, 0))
                ouverture(tmp, t, t_tit, 'Les croisades', 'La lutte pour Jérusalem')
                if g < 1: tmp.putalpha(tmp.getchannel('A').point(lambda v: int(v * g)))
                fr.alpha_composite(tmp)
    plan(a00, a0, 'deuxieme', (0.42, 0.40), 1.45, (0.42, 0.40), 1.58, sur=ouv, visage=(0.49, 0.205, 0.57, 0.30))
    # 2. Alexis Ier : le personnage couronné du fol. 52v (registre haut), identifié pendant son appel ; carte de 1095
    a1, a2 = cut('appel', 'face'), cut('appel', 'pour')
    plan(a0, a1, 'alexis', (0.61, 0.26), 2.4, (0.61, 0.26), 2.5,
         sur=ET('Alexis Ier Comnène', 'empereur byzantin', wt('appel', 'byzantin,') - 0.1, a1 + 0.1), visage=(0.585, 0.10, 0.655, 0.18))
    film.plan(a1, a2, carte_1095(wt('appel', 'Turcs') - 0.1, wt('appel', 'Clermont,') - 0.1, wt('appel', 'Il') - 0.1,
                                  wt('appel', 'prendre') - 0.1), fond_blanc=True)
    # 3. le Saint-Sépulcre aujourd'hui : l'importance de Jérusalem, puis la pénitence (même plan)
    p0 = cut('prise', 'Les')
    plan(a2, p0, 'sepulcre', (0.50, 0.40), 1.0, (0.50, 0.40), 1.12,
         sur=ET('Le Saint-Sépulcre', 'Jérusalem, aujourd’hui', a2 + 0.3, wt('appel', 'Urbain', 2) - 0.1), visage=None)
    # 4. la route et le siège (fol. 61v, registre haut : les croisés se préparent à assiéger Jérusalem), puis Signol
    p1, e0 = cut('prise', 'ils'), cut('etats', "s'installent")
    plan(p0, p1, 'siege', (0.40, 0.31), 1.8, (0.40, 0.31), 2.15,
         sur=lambda fr, t: date(fr, t, wt('prise', '1099,') - 0.1, '1099'), visage=None)
    plan(p1, e0, 'signol', (0.38, 0.50), 1.0, (0.44, 0.50), 1.0, sur=ET('La prise de Jérusalem', None, p1 + 0.3, e0 + 0.1),
         visage=None)
    # 5. Godefroy acclamé (fol. 69v, registre bas ; bandeau au niveau du buste) ; puis les quatre États latins
    e1, s0 = cut('etats', 'Quatre'), cut('saladin', 'Près')
    plan(e0, e1, 'godefroy', (0.50, 0.64), 1.9, (0.50, 0.64), 2.05,
         sur=ET('Godefroy de Bouillon', 'acclamé souverain de Jérusalem', e0, e1 + 0.15, y0=820), visage=(0.485, 0.44, 0.565, 0.535))
    film.plan(e1, s0, carte_etats(wt('etats', 'royaume') - 0.1, (wt('etats', 'Antioche,') - 0.1, wt('etats', 'Édesse') - 0.1,
                                                                  wt('etats', 'Tripoli.') - 0.1)), fond_blanc=True)
    # 6. Saladin et 1187 (fol. 249r et 251v) : ses hommes devant Jérusalem (249r, registre haut) sur « le rapport de force
    #    a changé » ; Saladin trônant (251v, registre bas) à son nom ; la reddition négociée (249r, registre bas, présenté
    #    entier, net et fixe) avec 1187, et coupe franche après le repère
    s1, s2, r0 = cut('saladin', 'Saladin,'), cut('saladin', 'et', 2), cut('richard', 'La')
    doc(s0, s1, 'siege1187', crop=(0.40, 0.09, 0.93, 0.465), box=(200, 1150), marge=30, z0=1.0, z1=1.03, foyer=(0.5, 0.5),
        visage=None)
    plan(s1, s2, 'trone', (0.48, 0.645), 2.45, (0.48, 0.645), 2.6,
         sur=ET('Saladin', 'sultan d’Égypte et de Syrie', s1 + 0.15, s2 + 0.1), visage=(0.445, 0.515, 0.515, 0.58))
    doc(s2, r0, 'siege1187', crop=(0.07, 0.455, 0.93, 0.845), box=(330, 900), marge=30, z0=1.0, z1=1.0, foyer=(0.5, 0.5),
        sur=lambda fr, t: date(fr, t, s2 + 0.3, '1187', sombre=True), visage=None)
    film.coupes = {r0}
    # 7. le départ (fol. 261v, navire) ; Richard Cœur de Lion (Blondel) dès son nom, prolongé sur ses victoires ; l'accord
    r1, r2, c0 = cut('richard', 'Richard'), cut('richard', 'mais'), cut('constantinople', 'Dix')
    plan(r0, r1, 'richard', (0.33, 0.50), 1.35, (0.33, 0.50), 1.45, visage=None)
    doc(r1, r2, 'blondel', crop=(0.02, 0.0, 0.98, 0.80), box=(110, 1130), marge=60, foyer=(0.48, 0.25), z1=1.04,
        sur=ET('Richard Cœur de Lion', 'roi d’Angleterre', r1 + 0.05, r2 + 0.2, y0=1150), visage=(0.42, 0.15, 0.58, 0.36))
    film.plan(r2, c0, carte_accord(wt('richard', 'pèlerins') - 0.1), fond_blanc=True)
    # 8. la quatrième croisade : une seule carte (route prévue, détour), Sainte-Sophie, Delacroix (1204)
    c1, c2, l0 = cut('constantinople', 'promet'), cut('constantinople', '1204,', d=0.35), cut('louis', 'À')
    film.plan(c0, c1, carte_1204(wt('constantinople', 'Cette'), wt('constantinople', "l'Égypte.", end=True),
                                  wt('constantinople', 'En') - 0.1, wt('constantinople', 'Constantinople', end=True)), fond_blanc=True)
    plan(c1, c2, 'sophie', (0.5, 0.33), 1.35, (0.5, 0.33), 1.45,
         sur=ET('Sainte-Sophie', 'Constantinople, aujourd’hui Istanbul', c1 + 0.3, c2 + 0.1), visage=None)
    plan(c2, l0, 'delacroix', (0.52, 0.50), 1.0, (0.40, 0.50), 1.0,
         sur=lambda fr, t: (date(fr, t, c2 + 0.25, '1204', t1=wt('constantinople', 'La') + 0.3),
                            etiquette(fr, t, wt('constantinople', 'La'), l0 + 0.1, 'Les croisés entrent', 'dans Constantinople')),
         visage=None)
    # 9. Louis IX : le repère « Jérusalem » seul pendant la phrase du traité ; Jérusalem attaquée (fol. 293r) quand la
    #    voix annonce la nouvelle perte (1244) ; le départ, puis Damiette et Tunis sur un même fond ; Rouget sur « où il meurt »
    lj, l1, l2, l3, f0 = cut('louis', 'puis'), cut('louis', 'roi'), cut('louis', 'Il'), cut('louis', 'où'), cut('fin', 'Pendant')
    film.plan(l0, lj, carte_jerusalem(), fond_blanc=True)
    plan(lj, l1, 'raid1244', (0.45, 0.47), 1.5, (0.45, 0.47), 1.6,
         sur=lambda fr, t: (etiquette(fr, t, lj + 0.05, l1 + 0.1, 'Jérusalem attaquée', None, y0=150),
                            date(fr, t, lj + 0.3, '1244')), visage=None)
    plan(l1, l2, 'navires', (0.45, 0.50), 1.2, (0.52, 0.50), 1.2, sur=ET('Louis IX', 'part en croisade', l1 + 0.1, l2 + 0.15),
         visage=(0.28, 0.36, 0.62, 0.45))
    film.plan(l2, l3, carte_louis(wt('louis', 'Jérusalem.', 2) - 0.1, wt('louis', 'Il', 2), wt('louis', 'Damiette,'),
                                   wt('louis', 'mais'), wt('louis', 'repart'), wt('louis', 'Tunis,')), fond_blanc=True)
    doc(l3, f0, 'rouget', box=(150, 1110), marge=40, foyer=(0.6, 0.5), z1=1.03,
        sur=ET('Louis IX meurt à Tunis', None, l3 + 0.05, f0 + 0.1, y0=1150), visage=(0.80, 0.29, 0.92, 0.39))
    # 10. le recul des États (bref repère), puis la chute d'Acre (Papety, 1291)
    f1, q0 = cut('fin', 'En'), cut('essentiel', 'Ce', d=0.30)
    film.plan(f0, f1, carte_recul(wt('fin', 'réduisent.') - 0.3), fond_blanc=True)
    plan(f1, q0, 'acre', (0.45, 0.45), 1.0, (0.45, 0.45), 1.1,
         sur=lambda fr, t: (date(fr, t, f1 + 0.25, '1291', t1=wt('fin', 'Près') + 0.2),
                            etiquette(fr, t, wt('fin', 'Près'), q0 + 0.1, 'Le siège', 'de Saint-Jean-d’Acre')), visage=None)
    # 11. ce qu'il faut retenir
    w = lambda x, occ=1: wt('essentiel', x, occ)
    items = [('1099', 'Les premiers croisés prennent', 'Jérusalem et s’installent en Orient.', w('1099,')),
             ('1187', 'Saladin reprend Jérusalem.', '', w('1187,')),
             ('1204', 'La quatrième croisade aboutit', 'au pillage de Constantinople.', w('1204,'))]
    t_f = w('Ce') - 0.1
    film.plan(q0, DUREE + 1, lambda t, ts, te: fiche(t, t_f, 'Les croisades', '1096 – 1291', t_f + 0.6, t_f + 0.9, items,
                                                     frise=True, y_titre=130, y0=760, pas=300), fond_blanc=True)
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
        open(f'{OUT}/croisades.srt', 'w', encoding='utf-8').write('\n'.join(lignes)); print(f'{OUT}/croisades.srt', len(lignes))
    elif cmd == 'video':
        film.rendre(f'{OUT}/croisades', AUDIO, OUT)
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
            fr = Photo(img('deuxieme'), (0.42, 0.40), 1.45).frame(0.5); fr.alpha_composite(degrade_bas())
            ouverture(fr, 10.0, 0.0, 'Les croisades', 'De Jérusalem à Constantinople')
            fr.convert('RGB').save(f'{OUT}/vignette.jpg', quality=92)
            nom = 'vignette.usage.json'
        REGT = {r['sha256']: r for r in REG.values()}
        def kind(p, h): return 'carte' if REGT.get(h, {}).get('categorie', '') == 'carte' else 'visuel'
        chemins = sorted(set(USED.values())) if cmd == 'usage' else [R(IMG['deuxieme'])]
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
