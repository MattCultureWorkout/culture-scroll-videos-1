"""Charte audiovisuelle Culture Scroll : module de référence (identité validée par l'éditeur le 07/12/2026).

Toutes les valeurs de ce module sont NORMATIVES : elles reproduisent exactement les écrans validés
(test animé de Napoléon, écrans corrigés V3). Les modifier change l'identité de la collection :
ne le faire qu'après décision écrite de l'éditeur, puis mettre à jour DIRECTION_ARTISTIQUE.md
(dépôt privé culture-scroll-bibliotheque), qui documente chaque paramètre et chaque raison.

Contenu : constantes (format, couleurs, polices), courbes d'animation, quart d'anneau, calques de texte,
caméra (zoom avant / panoramique latéral / plan fixe), voile localisé, écran d'ouverture, dates,
étiquettes (noms, lieux, notions), sous-titres, cartes, fiche « Ce qu'il faut retenir », montage et rendu.
"""
import json, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ======================================================================== constantes
W, H, FPS = 1080, 1920, 30
ICI = os.path.dirname(os.path.abspath(__file__))
POLICE = os.path.join(ICI, 'polices', 'Outfit[wght].ttf')          # Outfit, SIL OFL 1.1, police variable 100–900

CORAIL = (239, 74, 69)      # #EF4A45 — couleur d'accent principale (quart d'anneau, frise, Empire sur les cartes)
SAFRAN = (242, 182, 29)     # #F2B61D — second accent (anneau des dates, mot clé, territoires secondaires)
CANARD = (14, 106, 115)     # #0E6A73 — troisième couleur (cartes : 3e catégorie ; jamais en aplat décoratif)
BLANC = (255, 255, 255)
NOIR = (17, 17, 17)         # #111111 — textes sur fond blanc, bandeaux
GRIS = (110, 110, 110)      # #6E6E6E — dates de vie, sous-lignes de la fiche
FILET = (226, 226, 226)     # filets fins de la fiche
TERRE = (233, 230, 225)     # terres des cartes ; la mer reste blanche

DISS = 0.30                 # fondu enchaîné entre deux plans (s)
SH_TEXTE = [(26, 0.22), (6, 0.50)]   # ombre douce des grands textes sur image (rayon de flou, opacité)
SH_LEGENDE = [(18, 0.25), (4, 0.50)] # ombre des textes moyens sur image
SH_SOUSTITRE = [(18, 0.16), (4, 0.55)]  # ombre très légère des sous-titres (aucun contour, aucun bandeau)

def F(size, wght=500):
    """Outfit à la taille `size` (px) et à la graisse `wght` (axe variable 100–900)."""
    f = ImageFont.truetype(POLICE, size)
    f.set_variation_by_axes([wght])
    return f

# ======================================================================== courbes
def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3            # sortie douce (toutes les apparitions)
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)        # fondus symétriques
def fade(t, t0, d=0.35): return ease((t - t0) / d)

_cache = {}
def cached(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

# ======================================================================== textes
def sup_split(txt):
    """« Napoléon Ier » : « er » en exposant (les exposants Unicode sont mal dessinés par Outfit)."""
    if 'Ier' not in txt: return [(txt, False)]
    a, b = txt.split('Ier', 1); return [(a + 'I', False), ('er', True), (b, False)]

def text_layer(txt, font, fill, shadow=None, wght_sup=540):
    """Calque RGBA d'un texte (ombre optionnelle : liste (rayon, opacité)). Renvoie (image, marge)."""
    pad = 60; d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    parts = sup_split(txt); fs = F(round(font.size * 0.62), wght_sup)
    wid = sum(d0.textlength(p, font=(fs if s else font)) for p, s in parts)
    asc, desc = font.getmetrics()
    m = Image.new('L', (int(wid) + 2 * pad, asc + desc + 2 * pad), 0); dm = ImageDraw.Draw(m); x = pad
    for p, s in parts:
        dm.text((x, pad - (font.size * 0.02 if s else 0)), p, font=(fs if s else font), fill=255)
        x += dm.textlength(p, font=(fs if s else font))
    lay = Image.new('RGBA', m.size, (0, 0, 0, 0))
    if shadow:
        sh = np.zeros(m.size[::-1], np.float32)
        for rad, op in shadow:
            sh = np.maximum(sh, np.array(m.filter(ImageFilter.GaussianBlur(rad)), np.float32) * op * 1.6)
        lay.putalpha(Image.fromarray(np.clip(sh, 0, 255).astype(np.uint8)))
    col = Image.new('RGBA', m.size, fill + (255,))
    lay = Image.alpha_composite(lay, Image.composite(col, Image.new('RGBA', m.size, (0, 0, 0, 0)), m))
    return lay, pad

def text_width(txt, font):
    d0 = ImageDraw.Draw(Image.new('L', (1, 1))); fs = F(round(font.size * 0.62), 540)
    return sum(d0.textlength(p, font=(fs if s else font)) for p, s in sup_split(txt))

def put(frame, lay, x, y, op=1.0):
    """Pose un calque de text_layer ; (x, y) = coin haut-gauche de la boîte du texte."""
    if op <= 0: return
    im, pad = lay
    if op < 1:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * op)))
    frame.alpha_composite(im, (int(round(x - pad)), int(round(y - pad))))

# ======================================================================== quart d'anneau
EP = 0.40   # épaisseur = 40 % du rayon extérieur (rayon intérieur = 0,60 R)
def ring_layer(R, quad, col, ep=EP, p=1.0, k=4):
    """Quart d'anneau de rayon extérieur R. quad : 'br', 'bl', 'tl', 'tr' (quart du cercle conservé).
    p ∈ [0, 1] : tracé progressif par balayage angulaire (sens horaire). Suréchantillonné ×k."""
    r0 = R * (1 - ep); S = (2 * R + 4) * k; c = S / 2
    m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m)
    a0 = {'br': 0, 'bl': 90, 'tl': 180, 'tr': 270}[quad]
    if p > 0:
        d.pieslice((c - R * k, c - R * k, c + R * k, c + R * k), a0, a0 + 90 * p, fill=255)
        d.ellipse((c - r0 * k, c - r0 * k, c + r0 * k, c + r0 * k), fill=0)
    m = m.resize((2 * R + 4, 2 * R + 4), Image.LANCZOS)
    im = Image.new('RGBA', m.size, col + (255,)); im.putalpha(m)
    return im, R + 2

def put_ring(frame, cx, cy, R, quad, col, p=1.0, op=1.0, ep=EP):
    """(cx, cy) = centre du cercle dont le quart d'anneau est extrait."""
    if p <= 0 or op <= 0: return
    q = round(p * 60) / 60
    put(frame, cached(('ring', R, quad, col, q, ep), lambda: ring_layer(R, quad, col, ep, q)), cx, cy, op)

def ring_svg(R=100, quad='br', col=CORAIL, ep=EP):
    """Quart d'anneau en SVG (élément vectoriel de référence)."""
    r0 = R * (1 - ep); hexa = '#%02X%02X%02X' % col
    a = {'br': (0, 90), 'bl': (90, 180), 'tl': (180, 270), 'tr': (270, 360)}[quad]
    pt = lambda r, deg: (R + r * math.cos(math.radians(deg)), R + r * math.sin(math.radians(deg)))
    (x1, y1), (x2, y2) = pt(R, a[0]), pt(R, a[1]); (x3, y3), (x4, y4) = pt(r0, a[1]), pt(r0, a[0])
    d = f'M{x1:.2f},{y1:.2f} A{R},{R} 0 0 1 {x2:.2f},{y2:.2f} L{x3:.2f},{y3:.2f} A{r0:.2f},{r0:.2f} 0 0 0 {x4:.2f},{y4:.2f} Z'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2 * R} {2 * R}" width="{2 * R}" height="{2 * R}"><path d="{d}" fill="{hexa}"/></svg>\n'

# ======================================================================== images et caméra
class Photo:
    """Image plein cadre 9:16. c = point de l'image (fractions 0–1) placé au centre de l'écran ; z = zoom
    (1 = la plus petite échelle couvrant l'écran). Mouvements admis : zoom avant (z1 > z0, même c),
    panoramique latéral (c0[0] ≠ c1[0], même z), plan fixe. Jamais de mouvement vertical marqué ni d'inversion.
    zone = (u0, v0, u1, v1) : partie utile de l'image (fractions), hors marges de papier, cadre, filet de cuvette,
    légende gravée ou fond de médaillon ; la caméra ne la quitte JAMAIS, du début à la fin du mouvement (règle du
    12/12/2026 : les limites du document restent hors champ). z = 1 est alors la plus petite échelle où la zone
    couvre l'écran. zone=None : image entière (ancien comportement). Voir zone_utile() et outils/cadrages.py."""
    def __init__(self, path, c0, z0=1.0, c1=None, z1=None, zone=None):
        self.c0, self.z0 = c0, z0; self.c1 = c1 or c0; self.z1 = z1 if z1 is not None else z0
        im = Image.open(path).convert('RGB'); self.w0, self.h0 = im.size
        self.zone = zone or (0.0, 0.0, 1.0, 1.0); u0, v0, u1, v1 = self.zone
        self.b = max(W / ((u1 - u0) * im.width), H / ((v1 - v0) * im.height))
        s = min(1.0, self.b * max(self.z0, self.z1) * 1.15)
        self.s = s; self.im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    def box(self, p):
        z = self.z0 + (self.z1 - self.z0) * p
        cx = self.c0[0] + (self.c1[0] - self.c0[0]) * p; cy = self.c0[1] + (self.c1[1] - self.c0[1]) * p
        vw, vh = W / (self.b * z), H / (self.b * z)
        u0, v0, u1, v1 = self.zone
        x0 = min(max(u0 * self.w0, cx * self.w0 - vw / 2), u1 * self.w0 - vw)
        y0 = min(max(v0 * self.h0, cy * self.h0 - vh / 2), v1 * self.h0 - vh)
        return x0, y0, x0 + vw, y0 + vh
    def ecran(self, u, v, p):
        """Position à l'écran (px) du point (u, v) de l'image (fractions), à l'avancement p du mouvement."""
        x0, y0, x1, y1 = self.box(p)
        return (u * self.w0 - x0) / (x1 - x0) * W, (v * self.h0 - y0) / (y1 - y0) * H
    def frame(self, p):
        box = tuple(v * self.s for v in self.box(p))
        return self.im.transform((W, H), Image.EXTENT, box, Image.BICUBIC).convert('RGBA')

def zone_utile(path, inset=0.008):
    """Partie utile d'une image (fractions u0, v0, u1, v1) : retire depuis chaque bord les lignes sans texture et
    claires (papier, marge de numérisation), en tolérant de minces filets sombres (cuvette, trait de cadre) ; une
    plage sombre plus large est du contenu (fond de tableau) et n'est pas retirée. Point de départ automatique :
    les médaillons ovales, cadres larges et légendes gravées se règlent à la main (zone déclarée par plan), et
    outils/cadrages.py vérifie le résultat au début, au milieu et à la fin de chaque mouvement."""
    im = Image.open(path).convert('L'); s = 900 / max(im.size)
    g = np.asarray(im.resize((max(1, round(im.width * s)), max(1, round(im.height * s)))), np.float32)
    def cote(a):
        n, m = a.shape; c = a[:, int(m * .12):int(m * .88)]
        med = np.median(c, axis=1, keepdims=True)
        tex = (np.abs(c - med) > 22).mean(axis=1); moy = c.mean(axis=1)
        i, sombre = 0, 0
        while i < int(n * .35):
            if tex[i] > 0.05: break
            if moy[i] > 150: sombre = 0
            else:
                sombre += 1
                if sombre > max(3, int(n * .025)): i -= sombre - 1; break
            i += 1
        return max(0, i)
    h, w = g.shape
    t, b = cote(g), cote(g[::-1]); l, r = cote(g.T), cote(g.T[::-1])
    return (l / w + inset, t / h + inset, 1 - r / w - inset, 1 - b / h - inset)

FOND_DOC = (241, 239, 235)    # fond clair neutre des documents historiques présentés entiers

class Document:
    """Document historique (page imprimée, manuscrit, affiche) : JAMAIS recadré comme une peinture. La page est
    présentée entière, ou, si elle est trop haute, coupée horizontalement sous les éléments essentiels (titre, en-tête,
    article clé) sur toute sa largeur, avec un fondu vers le fond (fondu_bas) pour ne pas simuler un bord de page.
    Posée sur FOND_DOC avec une ombre portée douce, dans la boîte verticale box = (haut, bas) qui laisse libres les
    zones des sous-titres et des surimpressions ; largeur ≤ W − 2 × marge. Caméra : zoom avant très lent (≤ 1,05)
    vers le foyer (coordonnées relatives dans la partie montrée), jamais de panoramique qui ferait sortir le titre.
    Sur ce fond clair, sous-titres, dates et légendes passent en NOIR (plan déclaré fond_blanc)."""
    def __init__(self, path, crop=(0, 0, 1, 1), box=(110, 1290), marge=70, z0=1.0, z1=1.04, foyer=(0.5, 0.3),
                 fondu_bas=0.0):
        k = 2
        src = Image.open(path); src = src.convert('RGB')
        x0, y0, x1, y1 = crop
        pg = src.crop((int(x0 * src.width), int(y0 * src.height), int(x1 * src.width), int(y1 * src.height)))
        hmax, wmax = (box[1] - box[0]), W - 2 * marge
        s = min(hmax / pg.height, wmax / pg.width)
        pw, ph = int(pg.width * s), int(pg.height * s)
        px, py = (W - pw) // 2, box[0] + (hmax - ph) // 2
        self.rect = (px, py, pw, ph)
        big = Image.new('RGBA', (W * k, H * k), FOND_DOC + (255,))
        pgk = pg.resize((pw * k, ph * k), Image.LANCZOS).convert('RGBA')
        alpha = Image.new('L', pgk.size, 255)
        if fondu_bas > 0:
            n = int(ph * k * fondu_bas)
            g = np.ones(pgk.size[1], np.float32); g[-n:] = np.linspace(1, 0, n) ** 1.4
            alpha = Image.fromarray((np.tile(g[:, None], (1, pgk.size[0])) * 255).astype(np.uint8))
        sh = Image.new('L', big.size, 0)
        sh.paste(alpha.point(lambda v: int(v * 0.30)), (px * k + 6 * k, py * k + 14 * k))
        sh = sh.filter(ImageFilter.GaussianBlur(22 * k))
        ombre = Image.new('RGBA', big.size, (40, 32, 20, 0)); ombre.putalpha(sh); big.alpha_composite(ombre)
        pgk.putalpha(alpha); big.alpha_composite(pgk, (px * k, py * k))
        self.big, self.k = big, k
        self.f = (px + foyer[0] * pw, py + foyer[1] * ph); self.z0, self.z1 = z0, z1
    def ecran(self, u, v, p):
        """Position à l'écran (px) du point (u, v) de la partie montrée (fractions), à l'avancement p."""
        z = self.z0 + (self.z1 - self.z0) * smooth(p); fx, fy = self.f; px, py, pw, ph = self.rect
        return (px + u * pw - (fx - fx / z)) * z, (py + v * ph - (fy - fy / z)) * z
    def frame(self, p):
        z = self.z0 + (self.z1 - self.z0) * smooth(p); fx, fy = self.f; k = self.k
        x0, y0 = fx - fx / z, fy - fy / z
        return self.big.transform((W, H), Image.EXTENT, (x0 * k, y0 * k, (x0 + W / z) * k, (y0 + H / z) * k), Image.BICUBIC)

def veil_layer(box, op=0.36, rad=36):
    """Voile sombre flou et localisé (jamais de bandeau opaque) : seulement sous un texte posé sur une zone claire."""
    def mk():
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle(box, radius=60, fill=int(255 * op))
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.putalpha(m.filter(ImageFilter.GaussianBlur(rad))); return im
    return cached(('veil', box, op, rad), mk)

def degrade_bas(y0=1080, h=640, op=0.62):
    """Dégradé localisé sous le titre d'ouverture (seul dégradé admis : fonctionnel, jamais décoratif)."""
    def mk():
        yy = np.clip((np.arange(H) - y0) / h, 0, 1); yy = yy * yy * (3 - 2 * yy)
        g = np.repeat((yy * op)[:, None], W, 1)
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); L.putalpha(Image.fromarray((g * 255).astype(np.uint8))); return L
    return cached(('grad', y0, h, op), mk)

# ======================================================================== surimpressions
def echelle_titre(titre, x=68, R=270, taille=164, debord=0.06, taille_min=120):
    """Règle de l'écran titre (décision de l'éditeur du 07/12/2026, film Victor Hugo) : le titre et son quart d'anneau
    forment un ENSEMBLE TYPOGRAPHIQUE dont la largeur est contrôlée. L'anneau ne peut déborder du bord droit que de
    debord × R (6 % : il garde sa forme caractéristique) ; sinon titre, anneau et écart sont réduits ensemble, dans la
    même proportion (hiérarchie conservée), jusqu'à taille_min. Renvoie le facteur d'échelle s (1 = valeurs de la charte ;
    « Napoléon » : s = 1, « Victor Hugo » : s ≈ 0,86)."""
    w = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), titre, font=F(taille, 620))[2]
    s = (W - x) / (w + 34 + R * (1 - debord))
    return max(taille_min / taille, min(1.0, s))

def ouverture(frame, t, t0, titre, sous_titre, x=68, y=1352, R=270, taille=164, taille_min=120):
    """Écran d'ouverture : titre Outfit 164/620, sous-titre 60/380, quart d'anneau corail R = 270 tracé une seule
    fois en 0,75 s, qui prolonge le titre ; il touche ou effleure le bord droit sans être coupé au-delà de 6 % de son
    rayon. Titre long : titre, anneau et écarts réduits ensemble (echelle_titre ; taille_min abaissable pour un titre
    très long, décision du 08/12/2026, La guerre froide). Sous-titre trop long pour l'écran (marge droite 40 px) :
    réduit au plus juste, sinon 60 px inchangé. Dégradé localisé sous ce texte."""
    s = echelle_titre(titre, x, R, taille, taille_min=taille_min)
    ts, Rs = round(taille * s), round(R * s)
    ft = F(ts, 620)
    lay = cached(('titre', titre, ts), lambda: text_layer(titre, ft, BLANC, SH_TEXTE))
    tsub = min(60, int(60 * (W - x - 6 - 40) / max(1, text_width(sous_titre, F(60, 380)))))
    sub = cached(('stitre', sous_titre, tsub), lambda: text_layer(sous_titre, F(tsub, 380), BLANC, SH_LEGENDE))
    tw = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((x, y), titre, font=ft)
    put_ring(frame, tw[2] + round(34 * s), y - round(84 * s), Rs, 'br', CORAIL, p=ease((t - t0) / 0.75))
    a = fade(t, t0 + 0.12, 0.5); put(frame, lay, x, y + 18 * (1 - a), a)
    b = fade(t, t0 + 0.45, 0.5); put(frame, sub, x + 6, y + round(208 * s) + 12 * (1 - b), b)

def date(frame, t, t0, txt, legende=None, t_leg=None, x=150, base=1060, couleur=SAFRAN, t1=None, quad='tl', sombre=False):
    """Date en surimpression : chiffre Outfit 210/600, quart d'anneau SAFRAN R = 96 qui encadre l'angle supérieur
    gauche du chiffre (articulé avec lui, jamais isolé) ; légende facultative Outfit 52/460 sous le chiffre.
    base = ligne de base du chiffre (au-dessus de la zone des sous-titres, y ≥ 1352). t1 : fin (fondu 0,4 s).
    sombre=True : sur carte ou fond blanc, texte noir sans ombre."""
    fn = F(210, 600); tc = NOIR if sombre else BLANC
    num = cached(('date', txt, sombre), lambda: text_layer(txt, fn, tc, None if sombre else SH_TEXTE))
    asc = fn.getmetrics()[0]; top = base - asc
    capt = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((x, top), txt, font=fn)
    fo = 1.0 if t1 is None else 1 - smooth((t - (t1 - 0.4)) / 0.4)
    if fo <= 0: return
    R = 96
    put_ring(frame, capt[0] - 14, capt[1] + R * 0.78, R, quad, couleur, p=ease((t - t0) / 0.6), op=fo)
    a = fade(t, t0 + 0.15, 0.45); put(frame, num, x, top + 16 * (1 - a), a * fo)
    if legende:
        lab = cached(('datelab', legende, sombre), lambda: text_layer(legende, F(52, 460), tc, None if sombre else SH_LEGENDE))
        b = fade(t, (t_leg if t_leg is not None else t0 + 0.5) - 0.1, 0.45)
        put(frame, lab, x + 8, capt[3] + 34 + 10 * (1 - b), b * fo)

def rect_date(txt, x=150, base=1060, legende=None, **_):
    """Rectangle (x0, y0, x1, y1) occupé par une date (chiffre, quart d'anneau, légende) : contrôle des visages."""
    fn = F(210, 600); top = base - fn.getmetrics()[0]; d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    c = d0.textbbox((x, top), txt, font=fn); r = [c[0] - 14 - 20, c[1] - 96 * 0.22 - 10, c[2] + 10, c[3] + 10]
    if legende:
        r[2] = max(r[2], x + 8 + d0.textlength(legende, font=F(52, 460))); r[3] = c[3] + 34 + 70
    return tuple(r)

def rect_etiquette(titre, sous=None, y0=1040, R=42, **_):
    """Rectangle (x0, y0, x1, y1) du bandeau d'une étiquette (même calcul que etiquette) : contrôle des visages."""
    ft, fs = F(74, 600), F(44, 400); d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    bb = d0.textbbox((72, y0 + 32 if sous else y0 + 58), titre, font=ft); larg = bb[2] + 14 + R
    if sous: larg = max(larg, d0.textbbox((74, y0 + 128), sous, font=fs)[2])
    return (0, y0, int(larg + 56), y0 + 190)

def etiquette(frame, t, t0, t1, titre, sous=None, y0=1040, R=42, **_):
    """Étiquette (nom de personne, de lieu ou notion clé) : bandeau NOIR à 86 % calé à gauche, hauteur 190, dont la
    LARGEUR S'ADAPTE AU TEXTE (marge gauche 72, marge droite 56) ; entrée en volet 0,5 s ; titre Outfit 74/600 blanc,
    sous-ligne Outfit 44/400. Le quart d'anneau corail (R = 42, épaisseur 0,42 R) vient IMMÉDIATEMENT APRÈS LE TITRE,
    à l'intérieur du bandeau, posé sur sa ligne de base comme une ponctuation typographique (même logique que
    « retenir » sur la fiche finale) ; tracé une fois. Sortie en fondu 0,3 s. Hors des visages et de l'élément montré.
    (Décision de l'éditeur du 07/12/2026 : l'ancien grand anneau R = 130 extérieur au bandeau est abandonné.)"""
    y1 = y0 + 190
    p = ease((t - t0) / 0.5); fo = 1 - smooth((t - (t1 - 0.4)) / 0.3)
    if p <= 0 or fo <= 0: return
    ft, fs = F(74, 600), F(44, 400)
    yt = y0 + 32 if sous else y0 + 58
    d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    bb = d0.textbbox((72, yt), titre, font=ft)                  # boîte réelle du titre (encre)
    gap = 14
    larg = bb[2] + gap + R
    if sous: larg = max(larg, d0.textbbox((74, y0 + 128), sous, font=fs)[2])
    largeur = int(larg + 56)
    w = int(largeur * p)
    if w > 2:
        frame.alpha_composite(Image.new('RGBA', (w, y1 - y0), NOIR + (int(255 * 0.86 * fo),)), (0, y0))
    a = fade(t, t0 + 0.22, 0.4) * fo
    tl = cached(('et_t', titre), lambda: text_layer(titre, ft, BLANC))
    put(frame, tl, 72 - 14 * (1 - a), yt, a)
    if sous:
        sl = cached(('et_s', sous), lambda: text_layer(sous, fs, (235, 235, 235)))
        put(frame, sl, 74 - 14 * (1 - a), y0 + 128, a)
    base = yt + ft.getmetrics()[0]                              # ligne de base (indépendante des jambages)
    put_ring(frame, bb[2] + gap, base - R, R, 'br', CORAIL, p=ease((t - t0 - 0.35) / 0.55), op=fo, ep=0.42)

# ======================================================================== sous-titres
SUB_SIZE, SUB_Y, SUB_WGHT = 63, 1352, 540
def norm(w): return w.replace('’', "'").strip('.,:;?!«»').lower()

class SousTitres:
    """Sous-titres : Outfit 63/540, centrés, interligne 1,30, haut du bloc à y = 1352, blancs, ombre très légère,
    aucun contour ni bandeau. Un mot clé ponctuel en safran (jamais sur fond clair). Entrée : fondu 0,16 s avec
    montée de 8 px ; sortie dans les 0,11 s qui précèdent le suivant (jamais deux sous-titres superposés).
    Voile flou localisé automatique lorsque la zone est claire. Texte noir, sans ombre, sur les fonds blancs."""
    def __init__(self, film, chunks):
        self.film = film; self.subs = []
        for scene, txt, *opt in chunks:
            o = opt[0] if opt else {}
            toks = txt.replace('|', ' ').split(); ws = film.minutage[scene]['words']
            start = o.get('apres', 0)
            for i in range(start, len(ws)):
                if [norm(w['w']) for w in ws[i:i + len(toks)]] == [norm(x) for x in toks]: break
            else: raise SystemExit(f'sous-titre introuvable dans la voix : {txt}')
            self.subs.append(dict(lines=txt.split('|'), t0=ws[i]['s'] - 0.08, t1=ws[i + len(toks) - 1]['e'] + 0.30,
                                  hl=set(o.get('hl', ())), voile=o.get('voile'), fin=o.get('fin')))
        for a, b in zip(self.subs, self.subs[1:]):
            if b['t0'] - a['t1'] < 0.5: a['t1'] = b['t0']
        for s in self.subs:
            if s['fin'] is not None: s['t1'] = s['fin']
    def layer(self, i, sombre):
        s = self.subs[i]; lines = s['lines']
        f = F(SUB_SIZE, SUB_WGHT); fs = F(round(SUB_SIZE * 0.62), SUB_WGHT); lh = round(SUB_SIZE * 1.30)
        d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
        def tl(x): return sum(d0.textlength(p, font=(fs if sp else f)) for p, sp in sup_split(x))
        wid = max(tl(l) for l in lines); pad = 60
        m = Image.new('L', (W, lh * len(lines) + 2 * pad), 0); col = Image.new('RGBA', m.size, (0, 0, 0, 0))
        dm, dc = ImageDraw.Draw(m), ImageDraw.Draw(col)
        for k, line in enumerate(lines):
            x = (W - tl(line)) / 2; y = pad + k * lh
            for w in line.split(' '):
                c = SAFRAN if (w in s['hl'] and not sombre) else (NOIR if sombre else BLANC)
                for p, sp in sup_split(w + ' '):
                    ff = fs if sp else f; yy = y - (SUB_SIZE * 0.02 if sp else 0)
                    dm.text((x, yy), p, font=ff, fill=255); dc.text((x, yy), p, font=ff, fill=c + (255,)); x += d0.textlength(p, font=ff)
        lay = Image.new('RGBA', m.size, (0, 0, 0, 0))
        if not sombre:
            sh = np.zeros(m.size[::-1], np.float32)
            for rad, op in SH_SOUSTITRE: sh = np.maximum(sh, np.array(m.filter(ImageFilter.GaussianBlur(rad)), np.float32) * op * 1.6)
            lay.putalpha(Image.fromarray(np.clip(sh, 0, 255).astype(np.uint8)))
        return Image.alpha_composite(lay, col), pad, wid, lh
    def boite(self, i):
        """Rectangle (x0, y0, x1, y1) du sous-titre i : contrôle des visages."""
        s = self.subs[i]; lay, pad, wid, lh = cached(('sub', id(self), i, False), lambda: self.layer(i, False))
        return (int((W - wid) / 2 - 40), SUB_Y - 8, int((W + wid) / 2 + 40), SUB_Y + lh * len(s['lines']) + 2)
    def draw(self, frame, t, fond_blanc=False):
        for i, s in enumerate(self.subs):
            if not (s['t0'] - 0.01 <= t <= s['t1']): continue
            lay, pad, wid, lh = cached(('sub', id(self), i, fond_blanc), lambda: self.layer(i, fond_blanc))
            a = smooth((t - s['t0']) / 0.16) * (1 - smooth((t - (s['t1'] - 0.11)) / 0.11))
            box = (int((W - wid) / 2 - 40), SUB_Y - 8, int((W + wid) / 2 + 40), SUB_Y + lh * len(s['lines']) + 2)
            if not fond_blanc:
                v = s['voile']
                if v is None:                       # voile automatique : zone claire (luminance moyenne > 150)
                    z = np.asarray(frame.convert('L').crop(box), np.float32); v = float(z.mean()) > 150
                if v: frame.alpha_composite(Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 0)), veil_layer(box), a))
            im = lay
            if a < 1: im = lay.copy(); im.putalpha(lay.getchannel('A').point(lambda q: int(q * a)))
            frame.alpha_composite(im, (0, int(SUB_Y - pad + 8 * (1 - smooth((t - s['t0']) / 0.22)))))

# ======================================================================== cartes
class Carte:
    """Carte en projection de Mercator : mer blanche, terres TERRE, territoires en aplats (corail, safran, canard)
    séparés par un filet blanc, aucun relief, aucune texture, aucun dégradé. Titre Outfit 80/620 noir en haut à gauche,
    légende en carrés 40 px + Outfit 42/460 noir, points noirs de 18 px et noms Outfit 36/560.
    lon0, lat0 : point placé en (W/2, yc) ; sc : pixels par degré de longitude."""
    def __init__(self, lon0, lat0, sc, yc=960, terres='/home/claude/land10.geojson', k=2):
        self.lon0, self.lat0, self.sc, self.yc, self.k = lon0, lat0, sc, yc, k
        self.terres = terres
    def P(self, lon, lat):
        m = lambda la: math.degrees(math.log(math.tan(math.pi / 4 + math.radians(la) / 2)))
        return (W / 2 + (lon - self.lon0) * self.sc, self.yc - (m(lat) - m(self.lat0)) * self.sc)
    @staticmethod
    def polys(g):
        t, c = g['type'], g['coordinates']
        return [c] if t == 'Polygon' else c if t == 'MultiPolygon' else []
    def fond(self):
        k = self.k; LAND = cached(('land', self.terres), lambda: json.load(open(self.terres)))
        LAND = cached(('land_deroule', self.terres), lambda: self.derouler(LAND))
        im = Image.new('RGB', (W * k, H * k), BLANC); d = ImageDraw.Draw(im)
        for f in LAND['features']:
            for poly in self.polys(f['geometry']):
                pts = [tuple(v * k for v in self.P(*p[:2])) for p in poly[0]]
                if len(pts) > 2: d.polygon(pts, fill=TERRE)
                for r in poly[1:]:
                    pts = [tuple(v * k for v in self.P(*p[:2])) for p in r]
                    if len(pts) > 2: d.polygon(pts, fill=BLANC)
        return im
    @staticmethod
    def derouler(G):
        """Polygones qui franchissent l'antiméridien (Eurasie par la Tchoukotka, île Wrangel) : longitudes négatives
        décalées de +360° pour supprimer le grand segment qui traverse la carte (bandes parasites sur les cartes à
        petite échelle). Tous les autres polygones sont inchangés."""
        out = []
        for f in G['features']:
            g = f['geometry']; polys = Carte.polys(g); new = []
            for poly in polys:
                xs = [p[0] for p in poly[0]]
                if max(xs) - min(xs) > 300 and max(abs(b - a) for a, b in zip(xs, xs[1:])) > 300:
                    def unwrap(r):                       # décalage cumulatif à chaque saut de plus de 180°
                        o, off, prev = [], 0, r[0][0]
                        for p in r:
                            if p[0] - prev < -180: off += 360
                            elif p[0] - prev > 180: off -= 360
                            prev = p[0]; o.append([p[0] + off, p[1]])
                        k = round(float(np.median([q[0] for q in o])) / 360) * 360   # l'essentiel reste en place
                        return [[q[0] - k, q[1]] for q in o]
                    poly = [unwrap(r) for r in poly]
                new.append(poly)
            out.append({'geometry': {'type': 'MultiPolygon', 'coordinates': new}})
        return {'features': out}
    def aplat(self, im, features, col):
        im = im.copy(); d = ImageDraw.Draw(im); k = self.k
        for f in features:
            for poly in self.polys(f['geometry']):
                pts = [tuple(v * k for v in self.P(*p[:2])) for p in poly[0]]
                if len(pts) > 2: d.polygon(pts, fill=col); d.line(pts + [pts[0]], fill=BLANC, width=2 * k)
        return im
    def reduire(self, im): return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)

def carte_titre(frame, t, t0, titre):
    put(frame, cached(('c_tit', titre), lambda: text_layer(titre, F(80, 620), NOIR)), 70, 236, fade(t, t0, 0.5))

def carte_legende(frame, items, y=1590):
    """items : [(couleur, texte, opacité)]"""
    for i, (col, txt, a) in enumerate(items):
        if a <= 0: continue
        sq = Image.new('RGBA', (40, 40), col + (int(255 * a),)); frame.alpha_composite(sq, (72, y + 8 + i * 66))
        put(frame, cached(('leg', txt), lambda: text_layer(txt, F(42, 460), NOIR)), 130, y + i * 66, a)

def pastille(frame, x, y, r, col, a=1.0):
    """Disque plein (points des cartes) posé par composition alpha, suréchantillonné ×4."""
    if a <= 0: return
    k = 4; S = int(2 * r + 4) * k
    m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).ellipse((2 * k, 2 * k, S - 2 * k, S - 2 * k), fill=int(255 * a))
    m = m.resize((S // k, S // k), Image.LANCZOS); im = Image.new('RGBA', m.size, col + (255,)); im.putalpha(m)
    frame.alpha_composite(im, (int(round(x - m.width / 2)), int(round(y - m.height / 2))))

def carte_point(frame, x, y, nom, cote='gauche', a=1.0, taille=36):
    """Ville ou lieu : point noir de 18 px et nom Outfit 36/560 (gauche, droite ou dessous)."""
    if a <= 0: return
    pastille(frame, x, y, 9, NOIR, a)
    lay = cached(('pt', nom, taille), lambda: text_layer(nom, F(taille, 560), NOIR))
    w = text_width(nom, F(taille, 560))
    xx = {'gauche': x - w - 18, 'droite': x + 18, 'dessous': x - w / 2}[cote]
    yy = y + 10 if cote != 'dessous' else y + 16
    if cote in ('gauche', 'droite'): yy = y - taille * 0.62
    put(frame, lay, xx, yy, a)

# ======================================================================== fiche « Ce qu'il faut retenir »
FICHE_Y0, FICHE_PAS, FICHE_XT, FICHE_XP = 850, 300, 150, 88
def fiche(t, t0, nom, dates_vie, t_nom, t_dates, items, frise=True, titre=('Ce qu’il faut', 'retenir'), y0=None, pas=None,
          y_titre=270):
    """Fond blanc ; titre Outfit 112/640 sur deux lignes (x 70, y 270 et 392) ; quart d'anneau corail R = 64
    accolé à « retenir » ; nom 58/600 (y 600), dates de vie 46/400 gris (y 676) ; puis les entrées, tous les 300 px
    à partir de y = 850 : date (ou intitulé) 60/640, deux lignes 44/400. frise=True (sujet chronologique) :
    fine ligne corail verticale (3 px, x = 88) reliant de petits points corail (rayon 11) placés en regard de chaque
    date ; frise=False : puces corail indépendantes, sans ligne. Filets fins (2 px, FILET) entre les entrées.
    items : [(date ou intitulé, ligne 1, ligne 2, instant d'apparition)]. Tout reste affiché jusqu'à la fin.
    Fiche thématique (doctrine du 07/12/2026 : 3 à 5 idées essentielles — repères, notions, conséquences, héritages,
    contradictions) : frise=False ; à 4 idées, y0 = 820 et pas = 262 ; à 5 idées, y0 = 800 et pas = 222.
    Zones de sécurité (décision de l'éditeur du 07/12/2026, Victor Hugo) : la composition se vérifie dans son ÉTAT
    FINAL (toutes les entrées affichées) ; marge haute ≈ 150 px (haut des lettres), bas du dernier bloc à y ≤ 1650 (≥ 270 px libres pour
    les contrôles du lecteur). y_titre remonte tout l'en-tête (titre, anneau, nom, dates) ; valeurs à 4 idées sur deux
    lignes : y_titre = 130, y0 = 676, pas = 258 (Napoléon, antérieur à la règle : y_titre = 270 par défaut)."""
    im = Image.new('RGBA', (W, H), BLANC + (255,)); d = ImageDraw.Draw(im); ft = F(112, 640)
    for i, ln in enumerate(titre):
        a = fade(t, t0 + 0.12 * i, 0.5)
        put(im, cached(('ft', ln), lambda: text_layer(ln, ft, NOIR)), 70, y_titre + 122 * i + 16 * (1 - a), a)
    bb = d.textbbox((70, y_titre + 122), titre[-1], font=ft)
    put_ring(im, bb[2] + 18, bb[3] - 64, 64, 'br', CORAIL, p=ease((t - t0 - 0.45) / 0.6), ep=0.42)
    a = fade(t, t_nom - 0.05, 0.45)
    put(im, cached(('nom', nom), lambda: text_layer(nom, F(58, 600), NOIR)), 72, y_titre + 330 + 12 * (1 - a), a)
    if dates_vie:
        a = fade(t, t_dates - 0.05, 0.45)
        put(im, cached(('dv', dates_vie), lambda: text_layer(dates_vie, F(46, 400), GRIS)), 74, y_titre + 406 + 10 * (1 - a), a)
    fiche_points(im, d, t, items, frise, y0 or FICHE_Y0, pas or FICHE_PAS)
    return im

def fiche_points(im, d, t, items, frise=True, y00=FICHE_Y0, pas=FICHE_PAS):
    pts = []
    for i, (dt, l1, l2, ti) in enumerate(items):
        y = y00 + pas * i
        p = ease((t - ti + 0.15) / 0.55)
        x0 = 72 if i == 0 else FICHE_XT          # premier filet pleine largeur, puis filets alignés sur le texte
        if p > 0: d.line((x0, y - 46, x0 + (W - 72 - x0) * p, y - 46), fill=FILET, width=2)
        a = fade(t, ti, 0.45); dx = 16 * (1 - a)
        put(im, cached(('fd', dt), lambda: text_layer(dt, F(60, 640), NOIR)), FICHE_XT + dx, y, a)
        put(im, cached(('fl', l1), lambda: text_layer(l1, F(44, 400), NOIR)), FICHE_XT + dx, y + 82, a)
        if l2: put(im, cached(('fl', l2), lambda: text_layer(l2, F(44, 400), NOIR)), FICHE_XT + dx, y + 138, a)
        pts.append((y + 40, ti, a))
    if frise:
        for k in range(1, len(pts)):
            (ya, _, _), (yb, tb, _) = pts[k - 1], pts[k]
            q = ease((t - tb + 0.25) / 0.5)
            if q > 0: d.line((FICHE_XP, ya, FICHE_XP, ya + (yb - ya) * q), fill=CORAIL, width=3)
    for yc, ti, a in pts:
        if a <= 0: continue
        rr = 11 * (0.6 + 0.4 * a); c = tuple(int(255 + (v - 255) * a) for v in CORAIL)
        d.ellipse((FICHE_XP - rr, yc - rr, FICHE_XP + rr, yc + rr), fill=c)

# ======================================================================== montage et rendu
class Film:
    """Montage : plans (t0, t1, fonction(t, t0, t1) -> image RGBA, fond_blanc) fondus de DISS secondes,
    surimpressions (t0, t1, fonction(frame, t)), sous-titres. Temps = temps de la bande-son."""
    def __init__(self, minutage, duree):
        self.minutage = minutage; self.duree = duree; self.plans = []; self.surs = []; self.st = None
    def wt(self, scene, word, occ=1, end=False):
        ws = self.minutage[scene]['words']
        cands = [w for w in ws if norm(w['w']) == norm(word)]
        w = cands[occ - 1]; i = ws.index(w)
        return (min(w['e'] + 0.25, ws[i + 1]['s']) if i + 1 < len(ws) else w['e'] + 0.4) if end else w['s']
    def debut(self, scene): return self.minutage[scene]['debut']
    def fin(self, scene): return self.minutage[scene]['fin']
    def plan(self, t0, t1, fn, fond_blanc=False): self.plans.append((t0, t1, fn, fond_blanc))
    def sur(self, t0, t1, fn): self.surs.append((t0, t1, fn))
    def frame(self, t):
        P = sorted(self.plans, key=lambda s: s[0])
        k = max(i for i, s in enumerate(P) if s[0] <= t + 1e-6)
        t0, t1, fn, blanc = P[k]; fr = fn(t, t0, t1)
        if k + 1 < len(P) and t > t1 - DISS / 2:
            n0, n1, nf, _ = P[k + 1]; a = smooth((t - (t1 - DISS / 2)) / DISS)
            fr = Image.blend(fr, nf(t, n0, n1), a)
        elif k > 0 and t < t0 + DISS / 2:
            p0, p1, pf, _ = P[k - 1]; a = smooth((t - (t0 - DISS / 2)) / DISS)
            fr = Image.blend(pf(t, p0, p1), fr, a)
        for a0, a1, f in self.surs:
            if a0 <= t <= a1: f(fr, t)
        if self.st: self.st.draw(fr, t, fond_blanc=blanc)
        return fr.convert('RGB')
    def rendre(self, sortie, audio, travail, n_proc=4):
        """Images → x264 CRF 12 par morceaux (n_proc processus), concaténation, puis maître 1080p
        (9 Mb/s, AAC 192 k) et version 720p (CRF 23, lanczos, AAC 128 k). Le son est copié sans retouche."""
        from multiprocessing import Pool
        N = int(math.ceil(self.duree * FPS)); step = math.ceil(N / n_proc)
        jobs = [(i, min(N, i + step), f'{travail}/seg_{j}.mp4') for j, i in enumerate(range(0, N, step))]
        global _FILM; _FILM = self
        with Pool(n_proc) as pool: parts = pool.map(_worker, jobs)
        open(f'{travail}/segs.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
        sil = f'{travail}/muet.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{travail}/segs.txt', '-c', 'copy', sil], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sil, '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow',
                        '-b:v', '9M', '-maxrate', '12M', '-bufsize', '18M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                        '-movflags', '+faststart', '-shortest', f'{sortie}_1080p.mp4'], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{sortie}_1080p.mp4', '-vf', 'scale=720:1280:flags=lanczos', '-c:v', 'libx264',
                        '-preset', 'slow', '-crf', '23', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart',
                        f'{sortie}_720p.mp4'], check=True)

_FILM = None
def _worker(args):
    i0, i1, path = args
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(_FILM.frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); return path
