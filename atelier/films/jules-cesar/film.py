"""Jules César — Le conquérant qui a fait basculer Rome : plans, cartes, graphiques et surimpressions calés sur la voix off.
Capsule pilote Guidelines V1.3 : mini-générique, images en couleur fidèles, aucun fond flou de remplissage, vignettage
haut/bas réduit, textes adaptés aux images (halo localisé), cartes recalées (Cliopatria + limites classiques)."""
import json, math, os, sys
sys.path.insert(0, os.environ.get('CW_CODE', '/home/claude/atelier'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from lib import *
from engine import *
from kit import *
from maps import AnimMap, view_bbox, radial_mask, draw_route, marker, map_label

S, E = sstart, send
shots, ovs = [], []
TAG_Y = 1150
NOSUB = []

def have(name):
    return os.path.exists(f'{SRC}/{name}')
def img(t0, t1, name, mode='color', **k):
    shots.append(ImgShot(t0, t1, name, mode=mode, **k))
def fn(t0, t1, f, credit=None, xf=XF):
    shots.append(FuncShot(t0, t1, f, credit=credit, xf=xf))
def ov(t0, t1, f):
    ovs.append(Overlay(t0, t1, f))
def stamp(word_scene, word, year, label, color='gold', y=430, dur=2.6, occ=1, size=190):
    t = wt(word_scene, word, occ)
    ov(t - 0.05, t + dur, date_stamp(year, label, y=y, color=color, size=size))

MET, AIC, CLE = 'Metropolitan Museum of Art', 'Art Institute of Chicago', 'Cleveland Museum of Art'
MAPCR = 'Carte animée · frontières : Cliopatria (Seshat, CC BY 4.0), limites redessinées · fond : Natural Earth'
CR = {
 'met_192717.jpg': 'Andrea Ferrucci (attr.) · Buste de Jules César · vers 1512 · ' + MET,
 'cleveland_2009-271.jpg': 'Mino da Fiesole · Jules César · vers 1455-1460 · ' + CLE,
 'aic_5588.jpg': 'Denier à l’effigie de Jules César · 42 av. J.-C. · ' + AIC,
 'aic_9934.jpg': 'Denier à l’effigie de Jules César · 43 av. J.-C. · ' + AIC,
 'met_732433.jpg': 'Abraham de Bruyn · Jules César, des « Douze Césars » · vers 1570 · ' + MET,
 'cleveland_1994-102.jpg': 'A. Andreani d’après Mantegna · César triomphant · 1593-1599 · ' + CLE,
 'met_634341.jpg': 'A. Andreani d’après Mantegna · César sur son char de triomphe · 1599 · ' + MET,
 'met_247008.jpg': 'Fresque d’une villa aristocratique de Boscoreale · vers 50-40 av. J.-C. · ' + MET,
 'met_247009.jpg': 'Fresque de la villa de Boscoreale · vers 50-40 av. J.-C. · ' + MET,
 'met_248800.jpg': 'Portrait d’un Romain âgé · Ier s. av. J.-C. · ' + MET,
 'met_363420.jpg': 'G. B. Piranesi · Le Forum romain vu du Capitole · vers 1775 · ' + MET,
 'aic_84247.jpg': 'Atelier de T. Zuccaro · César s’adressant aux sénateurs · 1560-1562 · ' + AIC,
 'aic_61392.jpg': 'Statuette de licteur · art romain · ' + AIC,
 'met_707456.jpg': 'François-Xavier Fabre · Marius à Minturnes · vers 1796-1800 · ' + MET,
 'cleveland_1925-442.jpg': 'G. A. da Brescia d’après Mantegna · Triomphe de César : les sénateurs · ' + CLE,
 'cleveland_1930-583-9.jpg': 'A. Andreani d’après Mantegna · Le Triomphe de César : les étendards · ' + CLE,
 'met_438541.jpg': 'Théodore Chassériau · Scène de la guerre des Gaules · vers 1840 · ' + MET,
 'met_479795.jpg': 'Torque celte en or · ' + MET,
 'c_royer_g41040.jpg': 'Lionel Royer · Vercingétorix jette ses armes aux pieds de César · 1899 · Paris Musées',
 'met_254853.jpg': 'Aureus en or frappé pour César · 46 av. J.-C. · ' + MET,
 'aic_4299.jpg': 'Atelier de Mantegna · Le Triomphe de César : les trophées · vers 1495 · ' + AIC,
 'cleveland_1930-583-4.jpg': 'A. Andreani d’après Mantegna · Le Triomphe de César : les soldats · ' + CLE,
 'aic_8064.jpg': 'Rodolphe Bresdin · César et ses prisonniers · 1878 · ' + AIC,
 'cleveland_1930-583-8.jpg': 'A. Andreani d’après Mantegna · Le Triomphe de César : les captifs · ' + CLE,
 'met_366647.jpg': 'G. B. Piranesi · Vue du Forum romain · XVIIIe s. · ' + MET,
 'c_crassus.jpg': 'Portrait présumé de Crassus · musée du Louvre · photo Gary Todd (CC0)',
 'c_pompee.jpg': 'Pompée le Grand · Ny Carlsberg Glyptotek · photo Richard Mortel (CC BY 2.0)',
 'aic_4302.jpg': 'Atelier de Mantegna · Le Triomphe de César : les sénateurs · vers 1495 · ' + AIC,
 'c_boulanger_rubicon.jpg': 'Gustave Boulanger · Jules César arrivé au Rubicon · 1854 · musée de Picardie',
 'met_330161.jpg': 'Denier de César à l’éléphant · 49-48 av. J.-C. · ' + MET,
 'c_yvon_rubicon.jpg': 'Adolphe Yvon · César · 1875 (scène allégorique)',
 'aic_47601.jpg': 'Atelier d’A. di Giovanni · La bataille de Pharsale · vers 1455 · ' + AIC,
 'cleveland_2012-197.jpg': 'L. Haghe d’après D. Roberts · Obélisque d’Alexandrie · 1846 · ' + CLE,
 'aic_194522.jpg': 'Tétradrachme à l’effigie de Cléopâtre VII · 37-33 av. J.-C. · ' + AIC,
 'met_547702.jpg': 'Reine ptolémaïque, peut-être Cléopâtre VII · IIe-Ier s. av. J.-C. · ' + MET,
 'aic_147054.jpg': 'Tapisserie d’après J. van Egmont · César et Cléopâtre · vers 1680 · ' + AIC,
 'met_287106.jpg': 'Maxime Du Camp · Reliefs du temple de Dendérah · 1850 · ' + MET,
 'cleveland_2012-259.jpg': 'L. Haghe d’après D. Roberts · L’île de Philae · 1846 · ' + CLE,
 'aic_151038.jpg': 'Tapisserie d’après J. van Egmont · César défait les troupes de Pompée · vers 1680 · ' + AIC,
 'aic_43079.jpg': 'Claude Lorrain · Le Forum romain · 1636 · ' + AIC,
 'aic_39277.jpg': 'Boëtius Bolswert · « C. Caesar, dictateur perpétuel » · vers 1633 · ' + AIC,
 'aic_53262.jpg': 'G. B. Piranesi · Le site du Forum romain · 1750-1759 · ' + AIC,
 'met_338349.jpg': 'Vincenzo Camuccini · L’assassinat de Jules César · 1793-1796 · ' + MET,
 'c_gerome_mort.jpg': 'Jean-Léon Gérôme · La Mort de César · 1859-1867 · Walters Art Museum',
 'met_259194.jpg': 'Denier de Marcus Junius Brutus · 43-42 av. J.-C. · ' + MET,
 'met_401177.jpg': 'Antonio Tempesta · Le meurtre de Jules César · 1606 · ' + MET,
 'aic_47599.jpg': 'Atelier d’A. di Giovanni · L’assassinat de César · vers 1455 · ' + AIC,
 'aic_147056.jpg': 'Tapisserie d’après J. van Egmont · La bataille d’Actium · vers 1680 · ' + AIC,
 'aic_133737.jpg': 'Monnaie d’Octave et du « divin Jules » · vers 38 av. J.-C. · ' + AIC,
 'aic_5597.jpg': 'Denier de Marc Antoine · 37-33 av. J.-C. · ' + AIC,
 'met_251114.jpg': 'Tête colossale d’Auguste · vers 14-30 apr. J.-C. · ' + MET,
 'met_248119.jpg': 'Portrait d’Auguste · vers 14-37 apr. J.-C. · ' + MET,
 'cleveland_1943-270.jpg': 'Lievin Cruyl · Le Campo Vaccino (Forum romain) · 1665 · ' + CLE,
 'met_468233.jpg': 'Jules César, tapisserie des Preux · vers 1400-1410 · ' + MET,
 'met_287103.jpg': 'Maxime Du Camp · Temple de Dendérah · 1850 · ' + MET,
}
def I(t0, t1, name, **k):
    img(t0, t1, name, credit=k.pop('credit', CR.get(name)), **k)

# ------------------------------------------------------------------ objets (monnaies, torques) : image entière sur son fond de musée
def obj_shot(name, box, size=980, cy=760, z=(1.0, 1.07), mode='color', light=True):
    """Objet entier (monnaie, bijou) agrandi sur le fond neutre de sa propre photographie de musée (prolongé), éclairage doux."""
    def mk():
        im = treat(name, mode, 2400, crop=box)
        a = np.asarray(im, np.float32)
        edge = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
        bgc = np.median(edge, axis=0)
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((x - W / 2) / W) ** 2 + ((y - cy) / H) ** 2)
        bg = bgc[None, None, :] * (1.08 - 0.55 * np.clip(r, 0, 0.8))[..., None] if light else bgc[None, None, :] * np.ones((H, W, 1))
        s = size / max(im.width, im.height)
        im2 = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        m = Image.new('L', im2.size, 0); iw, ih = im2.size; k = int(0.035 * max(iw, ih))
        ImageDraw.Draw(m).ellipse([k, k, iw - k, ih - k], fill=255)
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(k * 0.8)), np.float32)[..., None] / 255
        return bg, im2, m
    def f(t, sh):
        bg, im2, m0 = cached(('obj', name, box, size, cy), mk)
        fr = bg.copy()
        d = sh.t1 - sh.t0 + sh.xf
        zz = lerp(z[0], z[1], ease_io(t / d))
        im3 = im2.resize((int(im2.width * zz), int(im2.height * zz)), Image.BICUBIC)
        a = np.asarray(im3, np.float32)
        mm = np.asarray(Image.fromarray((m0[..., 0] * 255).astype(np.uint8)).resize(im3.size, Image.BILINEAR), np.float32)[..., None] / 255
        x0, y0 = int(W / 2 - im3.width / 2), int(cy - im3.height / 2)
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + im3.width), min(H, y0 + im3.height)
        mk_ = mm[ya - y0:yb - y0, xa - x0:xb - x0]
        fr[ya:yb, xa:xb] = fr[ya:yb, xa:xb] * (1 - mk_) + a[ya - y0:yb - y0, xa - x0:xb - x0] * mk_
        return fr
    return f
def coin(t0, t1, name, box, size=960, cy=760, z=(1.0, 1.08), credit=None, xf=XF):
    shots.append(FuncShot(t0, t1, obj_shot(name, box, size, cy, z), credit=credit or CR.get(name), xf=xf))

# ------------------------------------------------------------------ textes sur image : halo localisé, jamais de bandeau
def label(text, sub=None, y=TAG_Y, size=60, color=GOLD2):
    def f(fr, t, dur):
        a = min(ease_out(t / 0.4), 1 - ease_io((t - (dur - 0.35)) / 0.35))
        if a <= 0:
            return
        im = cached(('lab', text, size), lambda: gradient_text(text, font('cinzel9', size), tracking=6, glow=10))
        if im.width > W - 30:
            im = cached(('lab2', text, size), lambda: im.resize((W - 30, int(im.height * (W - 30) / im.width)), Image.LANCZOS))
        paste_rgba(fr, halo(min(W, im.width + 60), size * 2.6, 0.85), W / 2, y + (22 if sub else 0), a)
        st_ = cached(('labst', text, size), lambda: draw_text_rgba(text, font('cinzel9', size), fill=(12, 8, 5), tracking=6, stroke=6, stroke_fill=(12, 8, 5), pad=60))
        if st_.width > W - 30 + 40:
            st_ = cached(('labst2', text, size), lambda: st_.resize((im.width, int(st_.height * im.width / st_.width)), Image.LANCZOS))
        paste_rgba(fr, st_, W / 2, y + 2, a * 0.8, lerp(1.06, 1.0, ease_out(t / 0.6)))
        paste_rgba(fr, im, W / 2, y, a, lerp(1.06, 1.0, ease_out(t / 0.6)))
        if sub:
            s_im = cached(('labs', sub), lambda: draw_text_rgba(sub, font('corm_i', 46), fill=CREAM, shadow=10, stroke=1, stroke_fill=(10, 8, 6)))
            if s_im.width > W - 30:
                s_im = cached(('labs2', sub), lambda: s_im.resize((W - 30, int(s_im.height * (W - 30) / s_im.width)), Image.LANCZOS))
            paste_rgba(fr, s_im, W / 2, y + size * 0.95, a * ease_out((t - 0.2) / 0.4))
    return f
def lab(t0, t1, text, sub=None, y=TAG_Y, size=60):
    ov(t0, t1, label(text, sub, y, size))

# ------------------------------------------------------------------ cartes
ROME = load_geo(f'{WORK}/rome.geojson')
RF = {f['properties']['cls']: [f] for f in ROME['features']}
FRANCE = [f for f in load_geo('/home/claude/countries10.geojson')['features'] if f.get('id') in ('250', 250) or f['properties'].get('name') == 'France']
ROUGE, OR_, BLEU, VIOLET = (178, 52, 44), (226, 170, 64), (70, 140, 196), (150, 52, 120)
MAPS = ['med', 'gaule', 'italie', 'est']
_maps = {}
def getmap(key):
    if key in _maps:
        return _maps[key]
    if key == 'med':
        m = AnimMap('jc_med', view_bbox(15, 40, 46), px_w=3600, fills=[
            ('r100', RF['r100'], ROUGE, 0.62, (236, 120, 100)), ('e27', RF['e27'], VIOLET, 0.6, (230, 150, 210)),
            ('prov', RF['narbonnaise'] + RF['cisalpine'] + RF['illyrie'], OR_, 0.7, (255, 220, 140))])
    elif key == 'gaule':
        m = AnimMap('jc_gaule', view_bbox(4.5, 46.2, 19), px_w=3200, fills=[
            ('r58', RF['r58'], ROUGE, 0.6, (236, 120, 100)), ('gaule', RF['gaule'], OR_, 0.62, (255, 220, 140)),
            ('fr', FRANCE, (0, 0, 0), 0.0, (240, 240, 240))])
    elif key == 'italie':
        m = AnimMap('jc_italie', view_bbox(12.0, 43.4, 9), px_w=3000, fills=[
            ('cis', RF['cisalpine'], OR_, 0.55, (255, 220, 140)), ('r44', RF['r44'], ROUGE, 0.45, (236, 120, 100))])
    elif key == 'est':
        m = AnimMap('jc_est', view_bbox(21.5, 37.5, 26), px_w=3200, fills=[('r50', RF['r50'], ROUGE, 0.5, (236, 120, 100)),
            ('eg', RF['egypte'], BLEU, 0.62, (160, 210, 240))])
    _maps[key] = m
    return m
P_ROME = (12.48, 41.89); P_RUB = (12.42, 44.16); P_RAV = (12.20, 44.42); P_RIM = (12.57, 44.06); P_ALES = (4.50, 47.54)
P_PHARS = (22.38, 39.30); P_ALEX = (29.92, 31.20); P_BRIND = (17.94, 40.63); P_DYRR = (19.45, 41.32); P_PELUS = (32.55, 31.04)

def m_med(t, sh):
    """Rome vers 100 av. J.-C. : le bassin méditerranéen."""
    m = getmap('med'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (12.5, 41.5, 3.2), (14.5, 40.0, 1.15))
    fr = m.frame(aff, {'r100': ease_out((t - 0.4) / 1.4)})
    x, y = m.to_screen(aff, *P_ROME)
    marker(fr, x, y, t, label='ROME', side='left', alpha=ease_out((t - 0.2) / 0.5))
    a = ease_out((t - 1.6) / 0.6)
    if a > 0:
        mx, my = m.to_screen(aff, 18.0, 35.2)
        map_label(fr, 'MER MÉDITERRANÉE', mx, my, size=40, alpha=a * 0.9, color=ICE, f='corm_i', tracking=6)
        legend(fr, [('Territoire romain vers 100 av. J.-C.', ROUGE, 1.0)], y0=1560, alpha=a, x=90)
    return fr

def m_provinces(t, sh):
    """59 av. J.-C. : les provinces de César."""
    m = getmap('med'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (10.2, 44.0, 2.0), (10.6, 44.2, 2.25))
    fr = m.frame(aff, {'r100': 0.35, 'prov': ease_out((t - 0.2) / 0.8)})
    for txt, lon, lat in [('Narbonnaise', 3.8, 43.9), ('Gaule cisalpine', 10.2, 45.6), ('Illyricum', 16.6, 43.6)]:
        x, y = m.to_screen(aff, lon, lat)
        map_label(fr, txt, x, y, size=50, alpha=ease_out((t - 0.5) / 0.5), f='corm_i', tracking=2)
    legend(fr, [('Provinces confiées à César (59 av. J.-C.)', OR_, 1.0)], y0=1560, alpha=ease_out(t / 0.6), x=90)
    return fr

def m_gaule(t, sh):
    """58-50 av. J.-C. : la conquête de la Gaule ; la France actuelle en pointillés."""
    m = getmap('gaule'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (5.0, 45.0, 1.25), (3.2, 47.0, 1.05))
    # remplissage progressif du sud vers le nord (avancée des légions)
    prog = ease_io((t - 1.2) / 3.4)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    edge = 1.0 - prog * 1.25
    mask = np.clip((yy - edge) / 0.18, 0, 1)
    fr = m.frame(aff, {'r58': 1.0, 'gaule': 1.0 if prog > 0 else 0}, {'gaule': mask})
    # légions : flèches depuis la Narbonnaise
    def dr(dd):
        for path in [[(4.8, 44.4), (4.8, 46.0), (4.3, 47.6), (3.4, 49.4)], [(5.2, 44.6), (6.0, 46.6), (6.6, 48.6)], [(3.0, 43.6), (1.0, 45.5), (-1.0, 47.4)]]:
            pts = [m.to_screen(aff, *p) for p in path]
            draw_route(dd, pts, ease_io((t - 1.0) / 3.0), (240, 90, 70, 255), width=9)
    fr = overlay_routes(fr, dr)
    tf = wt('gaule', 'France') - S('gaule') + 0.2 - (sh.t0 - S('gaule'))
    a_fr = ease_out((t - tf) / 0.5)
    if a_fr > 0:
        def drf(dd):
            for ft in FRANCE:
                geom = ft['geometry']
                polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
                for poly in polys:
                    ring = poly[0]
                    if max(p[0] for p in ring) < -6 or min(p[1] for p in ring) < 41:
                        continue
                    pts = [m.to_screen(aff, *p) for p in ring[::2]]
                    draw_route(dd, pts, 1.0, (255, 255, 255, int(235 * a_fr)), width=4, dash=16, head=False)
        fr = overlay_routes(fr, drf)
        x, y = m.to_screen(aff, 2.0, 46.4)
        map_label(fr, 'France actuelle', x, y, size=40, alpha=a_fr, color=(255, 255, 255), f='corm_i', tracking=2)
    ag = ease_out((t - 2.0) / 0.6)
    x, y = m.to_screen(aff, 2.6, 48.2)
    map_label(fr, 'GAULE', x, y, size=64, alpha=ag * (1 - a_fr * 0.6), tracking=14)
    legend(fr, [('Territoire romain en 58 av. J.-C.', ROUGE, 1.0), ('Gaule conquise de 58 à 50 av. J.-C.', OR_, ag)], y0=1530, alpha=ease_out(t / 0.6), x=90)
    return fr

def m_rubicon(t, sh):
    """49 av. J.-C. : le Rubicon, limite de la province de César."""
    m = getmap('italie'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (11.6, 44.4, 1.6), (12.2, 43.6, 1.25))
    fr = m.frame(aff, {'cis': 1.0})
    def dr(dd):
        lim = [m.to_screen(aff, *p) for p in [(9.95, 44.05), (10.5, 44.2), (11.5, 44.05), (12.42, 44.16)]]
        draw_route(dd, lim, ease_io(t / 1.2), (255, 236, 180, 255), width=6, dash=20, head=False)
        r = [m.to_screen(aff, *p) for p in [(11.95, 43.95), (12.15, 44.05), (12.30, 44.10), (12.42, 44.16)]]
        draw_route(dd, r, ease_io((t - 0.6) / 0.8), (110, 190, 255, 255), width=8, head=False)
        march = [m.to_screen(aff, *p) for p in [P_RAV, (12.36, 44.22), P_RUB, P_RIM, (12.9, 43.6), (12.6, 42.6), P_ROME]]
        draw_route(dd, march, ease_io((t - 2.4) / (d - 2.8)), (240, 80, 60, 255), width=11)
    fr = overlay_routes(fr, dr)
    x, y = m.to_screen(aff, *P_RUB)
    marker(fr, x, y, t, color=(120, 200, 255), label='RUBICON', side='right', alpha=ease_out((t - 0.8) / 0.5))
    for txt, lon, lat, al in [('Province de César', 10.6, 44.75, 1), ('ITALIE', 11.9, 43.2, 1), ('Ravenne', 12.20, 44.42, 1), ('Rome', 12.48, 41.89, 1)]:
        x, y = m.to_screen(aff, lon, lat)
        map_label(fr, txt, x, y - (40 if txt in ('Ravenne', 'Rome') else 0), size=46 if txt == 'ITALIE' else 38,
                  alpha=ease_out((t - 0.4) / 0.5), f='cinzel' if txt == 'ITALIE' else 'corm_i', tracking=10 if txt == 'ITALIE' else 2)
    a = ease_out((t - 1.4) / 0.5)
    legend(fr, [('Gaule cisalpine : province de César', OR_, 1.0), ('Limite : interdit d’en sortir en armes', (255, 236, 180), a)], y0=1530, alpha=ease_out(t / 0.5), x=90)
    return fr

def m_pharsale(t, sh):
    """48 av. J.-C. : Pharsale, puis la poursuite de Pompée jusqu'en Égypte."""
    m = getmap('est'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (19.5, 40.2, 1.9), (25.0, 36.0, 1.15))
    fr = m.frame(aff, {'r50': 1.0, 'eg': ease_out((t - 1.8) / 0.8)})
    def dr(dd):
        a = [m.to_screen(aff, *p) for p in [P_BRIND, P_DYRR, (20.8, 40.3), P_PHARS]]
        draw_route(dd, a, ease_io(t / 1.3), (240, 80, 60, 255), width=10)
        b = [m.to_screen(aff, *p) for p in [P_PHARS, (23.4, 38.0), (26.5, 34.5), P_ALEX]]
        draw_route(dd, b, ease_io((t - 2.2) / (d - 2.8)), (240, 80, 60, 255), width=10)
    fr = overlay_routes(fr, dr)
    x, y = m.to_screen(aff, *P_PHARS)
    marker(fr, x, y, t, label='PHARSALE', sub='Grèce', side='right', alpha=ease_out((t - 0.6) / 0.5))
    x, y = m.to_screen(aff, *P_ALEX)
    marker(fr, x, y, t, color=(150, 210, 250), label='ALEXANDRIE', sub='Égypte', side='left', alpha=ease_out((t - 2.6) / 0.5))
    x, y = m.to_screen(aff, *P_ROME)
    map_label(fr, 'Rome', x, y - 40, size=38, alpha=ease_out(t / 0.5), f='corm_i', tracking=2)
    legend(fr, [('Territoire romain', ROUGE, 1.0), ('Égypte des Ptolémées', BLEU, ease_out((t - 1.8) / 0.6))], y0=1560, alpha=ease_out(t / 0.6), x=90)
    return fr

def m_empire(t, sh):
    """27 av. J.-C. : l'Empire romain d'Auguste."""
    m = getmap('med'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (13, 41, 1.55), (15, 40, 1.12))
    fr = m.frame(aff, {'e27': ease_out(t / 0.9)})
    x, y = m.to_screen(aff, *P_ROME)
    marker(fr, x, y, t, label='ROME', side='left', alpha=ease_out(t / 0.4))
    legend(fr, [('Empire romain en 27 av. J.-C.', VIOLET, 1.0)], y0=1560, alpha=ease_out(t / 0.5), x=90)
    return fr

# ------------------------------------------------------------------ Alésia : schéma animé du siège (création originale)
def m_alesia(t, sh):
    """Siège d'Alésia (52 av. J.-C.), plan schématique d'après César (Guerre des Gaules, VII, 69-74) et les fouilles du
    mont Auxois : oppidum entre l'Oze et l'Ozerain, plaine des Laumes à l'ouest ; contrevallation env. 15 km, circonvallation env. 21 km."""
    d = sh.t1 - sh.t0 + sh.xf
    INK, RED_, OCH, BLUE_ = (62, 40, 24), (150, 34, 24), (176, 112, 30), (52, 92, 130)
    def base():
        rng = np.random.default_rng(4)
        n = rng.normal(0, 1, (H // 24, W // 24)).astype(np.float32)
        n = np.asarray(Image.fromarray(((n * 30) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((x - W / 2) / W) ** 2 + ((y - H / 2) / H) ** 2)
        par = np.stack([214 + 22 * n, 194 + 20 * n, 152 + 16 * n], -1) * (1.05 - 0.45 * r ** 1.6)[..., None]
        im = Image.fromarray(np.clip(par, 0, 255).astype(np.uint8)); dd = ImageDraw.Draw(im)
        hills = [(560, 820, 250, 100, 6), (540, 470, 330, 90, 4), (600, 1170, 360, 100, 4), (990, 820, 110, 250, 4), (130, 1340, 140, 90, 3)]
        for cx, cy, rx, ry, k in hills:                      # courbes de niveau (relief), à la manière des plans gravés
            for i in range(k):
                f_ = 1 - i / (k + 0.6)
                dd.ellipse([cx - rx * f_, cy - ry * f_, cx + rx * f_, cy + ry * f_], outline=(120, 92, 60), width=2)
        for i in range(0, 360, 6):                           # hachures du plateau du mont Auxois
            ang = math.radians(i); x0, y0 = 560 + 250 * math.cos(ang), 820 + 100 * math.sin(ang)
            dd.line([(x0, y0), (x0 + 26 * math.cos(ang), y0 + 26 * math.sin(ang))], fill=(110, 82, 52), width=2)
        for pts in [[(-10, 650), (180, 668), (380, 700), (620, 668), (900, 646), (1090, 606)],          # l'Oze
                    [(-10, 975), (200, 960), (420, 930), (700, 960), (900, 1010), (1090, 1050)],        # l'Ozerain
                    [(60, 420), (75, 700), (95, 975), (120, 1300)]]:                                     # la Brenne
            dd.line(pts, fill=BLUE_, width=9, joint='curve'); dd.line(pts, fill=(150, 186, 206), width=3, joint='curve')
        im = im.filter(ImageFilter.GaussianBlur(0.6))
        out = np.asarray(im, np.float32)
        for txt, x_, y_, sz in [("l'Oze", 860, 615, 34), ("l'Ozerain", 860, 1060, 34), ('la Brenne', 175, 470, 34), ('Mont Auxois', 560, 865, 36),
                                ('plaine des Laumes', 260, 1250, 32)]:
            ti = draw_text_rgba(txt, font('corm_i', sz), fill=(52, 72, 96) if txt[0] == 'l' and txt != 'la Brenne' else INK, pad=10)
            if txt == 'la Brenne':
                ti = draw_text_rgba(txt, font('corm_i', sz), fill=(52, 72, 96), pad=10)
            paste_rgba(out, ti, x_, y_)
        return out
    fr = cached(('alesia_bg2',), base).copy()
    z = lerp(1.0, 1.08, ease_io(t / d))
    ell = lambda cx, cy, rx, ry, n=200: [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
    p1 = ease_io((t - 0.6) / 1.2); p2 = ease_io((t - 1.5) / 1.3)
    def palisade(pts, p, col, out=1):
        n = int(len(pts) * p)
        if n < 2:
            return
        dd.line(pts[:n], fill=col + (255,), width=6, joint='curve')
        for i in range(0, n - 1, 2):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            ang = math.atan2(y1 - y0, x1 - x0) - out * math.pi / 2
            dd.line([(x0, y0), (x0 + 14 * math.cos(ang), y0 + 14 * math.sin(ang))], fill=col + (255,), width=3)
    palisade(ell(560, 820, 370, 290), p1, RED_, out=1)        # contrevallation, tournée vers l'oppidum
    palisade(ell(560, 820, 500, 400), p2, OCH, out=-1)        # circonvallation, tournée vers l'extérieur
    ac = ease_out((t - 2.4) / 0.4)
    for cx, cy in [(560, 400), (180, 640), (950, 690), (560, 1240), (220, 1040), (900, 1080)]:      # camps romains
        if ac > 0:
            dd.rectangle([cx - 20, cy - 20, cx + 20, cy + 20], fill=(214, 194, 152, int(255 * ac)), outline=RED_ + (int(255 * ac),), width=5)
    ta = t - 2.8                                                                       # armée de secours gauloise
    if ta > 0:
        for (x0, y0), (x1, y1) in [((20, 300), (200, 440)), ((1070, 360), (960, 460)), ((1060, 1500), (900, 1250))]:
            draw_route(dd, [(x0, y0), (x1, y1)], ease_out(ta / 0.6), BLUE_ + (255,), width=11)
    if t > 1.2:
        draw_route(dd, [(560, 820), (790, 760)], ease_out((t - 1.2) / 0.5), BLUE_ + (255,), width=9)
    arr = np.asarray(lay, np.float32); al = arr[..., 3:4] / 255
    fr = fr * (1 - al) + arr[..., :3] * al
    if z != 1.0:
        fr = np.asarray(render_cam(Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)), (0, 0, W, H), z, 0.5, 0.5), np.float32)
    hd = cached(('al_h2',), lambda: gradient_text('ALÉSIA', font('cinzel9', 100), top=(150, 34, 24), bottom=(90, 20, 14), tracking=12))
    paste_rgba(fr, hd, W / 2, 330, ease_out(t / 0.5))
    s1 = cached(('al_s2',), lambda: draw_text_rgba('le siège · 52 av. J.-C.', font('corm_i', 50), fill=INK))
    paste_rgba(fr, s1, W / 2, 415, ease_out((t - 0.2) / 0.5))
    for txt, y, t0, col in [('Vercingétorix assiégé : 80 000 hommes selon César', 1470, 0.3, INK), ('Contrevallation env. 15 km', 1530, 0.8, RED_),
                            ('Circonvallation env. 21 km', 1590, 1.6, OCH), ('Armée de secours gauloise', 1650, 2.8, BLUE_)]:
        im = cached(('al2', txt), lambda: draw_text_rgba(txt, font('cinzel', 38), fill=col, pad=12))
        paste_rgba(fr, im, W / 2, y, ease_out((t - t0) / 0.4))
    return fr

# ------------------------------------------------------------------ triumvirat : les trois hommes
TRI = [('aic_39277.jpg', 'CÉSAR', 'ambitieux, grand orateur', (0.34, 0.33, 1.9)),
       ('c_pompee.jpg', 'POMPÉE', 'général couvert de gloire', (0.5, 0.4, 1.0)),
       ('c_crassus.jpg', 'CRASSUS', 'portrait présumé', (0.49, 0.48, 1.0))]
def m_triumvirat(t, sh):
    times = [wt('triumvirat', 'César') - sh.t0, wt('triumvirat', 'Pompée') - sh.t0 - 0.1, wt('triumvirat', 'Crassus') - sh.t0 - 0.1]
    t_title = wt('triumvirat', 'premier') - sh.t0 - 0.3
    fr = np.zeros((H, W, 3), np.float32) + np.array([14, 11, 9], np.float32)
    PW, PH, X0, Y0, G = 344, 700, 12, 430, 12
    for i, (name, nm, role, (cx, cy, z)) in enumerate(TRI):
        a = ease_out((t - times[i]) / 0.5)
        if a <= 0:
            continue
        src = cached(('tri', name), lambda: treat(name, 'color' if i else 'sepia', 2000))
        zz = lerp(z * 1.1, z, ease_out((t - times[i]) / 2.5))
        im = np.asarray(render_cam(src, (0, 0, PW, PH), zz, cx, cy, out_size=(PW, PH)), np.float32)
        hl = 1.0
        if t_title > t > times[-1] + 0.3 and i != 2:
            hl = 0.85
        x0 = X0 + i * (PW + G)
        dy = int((1 - a) * 60)
        y0 = Y0 + dy
        fr[y0:y0 + PH, x0:x0 + PW] = fr[y0:y0 + PH, x0:x0 + PW] * (1 - a) + im * a * hl
        g = np.array(GOLD, np.float32)
        for (ya, yb, xa, xb) in [(y0, y0 + 3, x0, x0 + PW), (y0 + PH - 3, y0 + PH, x0, x0 + PW), (y0, y0 + PH, x0, x0 + 3), (y0, y0 + PH, x0 + PW - 3, x0 + PW)]:
            fr[ya:yb, xa:xb] = fr[ya:yb, xa:xb] * (1 - a) + g * a
        n_im = cached(('trn', nm), lambda: gradient_text(nm, font('cinzel9', 46), tracking=2, glow=8))
        paste_rgba(fr, n_im, x0 + PW / 2, Y0 + PH + 48, a)
        r_im = cached(('trr', role), lambda: draw_text_rgba(role, font('corm_i', 34), fill=CREAM, shadow=8))
        if r_im.width > PW + 60:
            r_im = cached(('trr2', role), lambda: r_im.resize((PW + 60, int(r_im.height * (PW + 60) / r_im.width)), Image.LANCZOS))
        paste_rgba(fr, r_im, x0 + PW / 2, Y0 + PH + 98, a * ease_out((t - times[i] - 0.3) / 0.4))
    a = ease_out((t - t_title) / 0.6)
    if a > 0:
        tt = cached(('trt',), lambda: gradient_text('PREMIER TRIUMVIRAT', font('cinzel9', 70), tracking=6, glow=14))
        paste_rgba(fr, tt, W / 2, 330, a, lerp(1.08, 1.0, ease_out((t - t_title) / 0.8)))
        lw = int(480 * a)
        fr[384:387, W // 2 - lw:W // 2 + lw] = fr[384:387, W // 2 - lw:W // 2 + lw] * (1 - a) + np.array(GOLD) * a
    return fr

# ------------------------------------------------------------------ calendrier julien (graphique sur une vue du Forum)
def m_calendrier(t, sh):
    bg = cached(('calbg',), lambda: np.asarray(render_cam(treat('aic_43079.jpg', 'sepia', 2400), (0, 0, W, H), 1.0, 0.42, 0.5), np.float32))
    d = sh.t1 - sh.t0 + sh.xf
    fr = bg * lerp(0.95, 0.55, ease_io(t / 0.8))
    MOIS = ['IANVARIVS', 'FEBRVARIVS', 'MARTIVS', 'APRILIS', 'MAIVS', 'IVNIVS', 'QVINCTILIS', 'SEXTILIS', 'SEPTEMBER', 'OCTOBER', 'NOVEMBER', 'DECEMBER']
    cx, cy, R = W / 2, 760, 360
    for i, mo in enumerate(MOIS):
        a = ease_out((t - 0.3 - i * 0.07) / 0.4)
        if a <= 0:
            continue
        ang = -math.pi / 2 + 2 * math.pi * i / 12
        im = cached(('mo', mo), lambda: draw_text_rgba(mo, font('cinzel', 30), fill=CREAM, tracking=2, shadow=8, stroke=1, stroke_fill=(10, 8, 6)))
        paste_rgba(fr, im, cx + R * math.cos(ang), cy + R * math.sin(ang), a)
    a = ease_out((t - 1.0) / 0.5)
    n = cached(('c365',), lambda: gradient_text('365 JOURS', font('cinzel9', 92), tracking=4, glow=14))
    paste_rgba(fr, n, cx, cy - 40, a, lerp(1.15, 1.0, ease_out((t - 1.0) / 0.6)))
    s = cached(('c14',), lambda: draw_text_rgba('+ 1 jour tous les 4 ans', font('corm_i', 52), fill=GOLD2, shadow=10))
    paste_rgba(fr, s, cx, cy + 50, ease_out((t - 1.6) / 0.5))
    s2 = cached(('c45',), lambda: draw_text_rgba('Calendrier julien · en vigueur en 45 av. J.-C.', font('corm', 44), fill=CREAM, shadow=10))
    paste_rgba(fr, s2, cx, 330, ease_out((t - 0.5) / 0.5))
    a3 = ease_out((t - 3.0) / 0.6)
    if a3 > 0:
        s3 = cached(('c1582',), lambda: draw_text_rgba('Corrigé en 1582 : notre calendrier grégorien', font('corm_i', 46), fill=(220, 232, 255), shadow=10))
        paste_rgba(fr, s3, cx, 1200, a3)
    return fr

# ------------------------------------------------------------------ mini-générique d'ouverture (affiche de documentaire)
def m_generique(t, sh):
    src = cached(('gen',), lambda: treat('met_192717.jpg', 'color', 3000))
    z = lerp(1.38, 1.26, ease_out(t / 3.2))
    fr = np.asarray(render_cam(src, (0, 0, W, H), z, 0.5, 0.36), np.float32)
    # éclairage dramatique : douche de lumière chaude sur le visage, bords plus sombres
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - 560) / 620) ** 2 + ((y - 980) / 900) ** 2)
    lit = (1.18 - 0.75 * np.clip(r, 0, 1.1) ** 1.4)[..., None]
    fr = fr * lit * np.array([1.06, 0.98, 0.86], np.float32)
    a = ease_out(t / 0.35)
    tt = cached(('gt',), lambda: gradient_text('JULES CÉSAR', font('cinzel9', 110), tracking=12, glow=24))
    paste_rgba(fr, halo(980, 330, 0.75), W / 2, 330, a)
    paste_rgba(fr, tt, W / 2, 300, a, lerp(1.05, 1.0, ease_out(t / 1.2)))
    lw = int(300 * ease_out((t - 0.25) / 0.6))
    if lw > 2:
        fr[392:395, W // 2 - lw:W // 2 + lw] = np.array(GOLD, np.float32)
    st = cached(('gst',), lambda: draw_text_rgba('Le conquérant qui a fait basculer Rome', font('corm_i', 60), fill=CREAM, shadow=12, stroke=1, stroke_fill=(10, 8, 6)))
    paste_rgba(fr, st, W / 2, 452, ease_out((t - 0.3) / 0.5))
    if t < 2.2:                                     # reflet de lumière sur le titre
        xs = lerp(-300, W + 300, ease_io(t / 1.9))
        xx = np.arange(W, dtype=np.float32)
        band = np.exp(-((xx - xs) / 90) ** 2)[None, :, None] * 0.25
        fr[220:380] = fr[220:380] + band * 255 * (fr[220:380] > 120)
    fade = 1 - ease_io((t - 2.35) / 0.6)            # le titre s'efface au début de l'accroche, l'image reste
    if fade < 1:
        base = np.asarray(render_cam(src, (0, 0, W, H), z, 0.5, 0.36), np.float32) * lit * np.array([1.06, 0.98, 0.86], np.float32)
        fr = base * (1 - fade) + fr * fade
    return fr

# ------------------------------------------------------------------ « Le sort en est jeté »
def quote(fr, t, dur):
    a = min(ease_out(t / 0.5), 1 - ease_io((t - (dur - 0.4)) / 0.4))
    if a <= 0:
        return
    q = cached(('q1',), lambda: gradient_text('« LE SORT', font('cinzel9', 104), tracking=6, glow=20))
    q2 = cached(('q2',), lambda: gradient_text('EN EST JETÉ »', font('cinzel9', 104), tracking=6, glow=20))
    paste_rgba(fr, halo(1000, 420, 0.7), W / 2, 330, a)
    paste_rgba(fr, q, W / 2, 260, a, lerp(1.12, 1.0, ease_out(t / 0.7)))
    paste_rgba(fr, q2, W / 2, 385, a * ease_out((t - 0.15) / 0.5), lerp(1.12, 1.0, ease_out((t - 0.15) / 0.7)))
    la = cached(('q3',), lambda: draw_text_rgba('Alea jacta est', font('corm_i', 54), fill=CREAM, shadow=10, stroke=1, stroke_fill=(10, 8, 6)))
    paste_rgba(fr, la, W / 2, 480, a * ease_out((t - 0.6) / 0.5))

# ================================================================== 0. GÉNÉRIQUE + ACCROCHE
t1 = wt('accroche', 'Son') - 0.15
fn(0, t1, m_generique, credit=None, xf=0.4)
ov(2.6, t1 + 0.1, credit_fn(CR['met_192717.jpg']))
t2 = wt('accroche', 'Pourtant') - 0.25
coin(t1, t2, 'aic_5588.jpg', (0.03, 0.06, 0.48, 0.97), size=1000, cy=800)
lab(wt('accroche', 'nom'), t2 + 0.1, 'CÆSAR', 'un nom devenu « Kaiser » et « tsar »', y=1560, size=72)
t3 = wt('accroche', 'Comment') - 0.15
I(t2, t3, 'met_732433.jpg', z=(1.05, 1.32), c0=(0.55, 0.62), c1=(0.6, 0.32))
lab(wt('accroche', 'jamais') - 0.1, t3 + 0.1, 'JAMAIS EMPEREUR', 'malgré une idée reçue tenace', y=1150)
t4 = S('republique') - 0.15
I(t3, t4, 'cleveland_1994-102.jpg', gamma=0.6, z=(1.1, 1.3), c0=(0.62, 0.22), c1=(0.6, 0.4))

# ================================================================== 1. LA RÉPUBLIQUE
t5 = wt('republique', 'dans') - 0.15
I(t4, t5, 'met_247008.jpg', z=(1.05, 1.18), c0=(0.3, 0.5), c1=(0.6, 0.5))
stamp('republique', '100', 'VERS 100', 'av. J.-C. · naissance de César', y=420, size=170, dur=1.3)
t6 = wt('republique', 'À') - 0.2
I(t5, t6, 'met_248800.jpg', z=(1.15, 1.3), c0=(0.5, 0.42), c1=(0.5, 0.38))
lab(wt('republique', 'aristocratique') - 0.2, t6 + 0.1, 'UNE FAMILLE ARISTOCRATIQUE', 'la gens Julia, à Rome', y=1580, size=52)
t7 = wt('republique', 'Mais') - 0.2
fn(t6, t7, m_med, credit=MAPCR)
t8 = wt('republique', 'Le') - 0.2
I(t7, t8, 'met_363420.jpg', z=(1.0, 1.12), c0=(0.3, 0.5), c1=(0.55, 0.5))
lab(wt('republique', 'république') - 0.1, t8 + 0.1, 'LA RÉPUBLIQUE ROMAINE', 'res publica : « la chose publique »', y=TAG_Y)
t9 = wt('republique', 'deux') - 0.25
I(t8, t9, 'aic_84247.jpg', z=(1.05, 1.2), c0=(0.5, 0.45), c1=(0.5, 0.35))
lab(wt('republique', 'Sénat') - 0.1, t9 + 0.1, 'LE SÉNAT', 'les anciens magistrats, membres à vie', y=TAG_Y)
t10 = wt('republique', 'Mais', 2) - 0.2
I(t9, t10, 'aic_61392.jpg', z=(1.05, 1.15), c0=(0.5, 0.3), c1=(0.5, 0.36))
lab(wt('republique', 'consuls') - 0.15, t10 + 0.1, 'DEUX CONSULS', 'élus pour un an, escortés de licteurs', y=TAG_Y)
t11 = S('triumvirat') - 0.15
I(t10, t11, 'met_707456.jpg', z=(1.05, 1.25), c0=(0.35, 0.5), c1=(0.62, 0.5))
lab(wt('republique', 'rivalités'), t11 + 0.1, 'GUERRES CIVILES', 'Marius contre Sylla, 88-82 av. J.-C.', y=TAG_Y)

# ================================================================== 2. LE PREMIER TRIUMVIRAT
t12 = wt('triumvirat', 'César') - 0.35
I(t11, t12, 'cleveland_2009-271.jpg', z=(1.3, 1.6), c0=(0.52, 0.42), c1=(0.52, 0.38))
t13 = wt('triumvirat', 'César', 2) - 0.25
fn(t12, t13, m_triumvirat, credit='Bolswert, vers 1633 · Pompée : photo R. Mortel (CC BY 2.0) · Crassus (présumé) : photo G. Todd (CC0)')
stamp('triumvirat', '60', '60', 'av. J.-C.', y=1530, size=130)
t14 = wt('triumvirat', 'puis') - 0.2
I(t13, t14, 'cleveland_1925-442.jpg', z=(1.05, 1.2), c0=(0.5, 0.6), c1=(0.5, 0.5))
lab(wt('triumvirat', 'consul') - 0.2, t14 + 0.1, 'CONSUL', 'en 59 av. J.-C.', y=TAG_Y)
t15 = wt('triumvirat', 'Il') - 0.2
fn(t14, t15, m_provinces, credit=MAPCR)
t16 = S('gaule') - 0.25
I(t15, t16, 'cleveland_1930-583-9.jpg', z=(1.1, 1.3), c0=(0.4, 0.35), c1=(0.6, 0.3))

# ================================================================== 3. LA CONQUÊTE DE LA GAULE
t17 = wt('gaule', 'Les') - 0.3
fn(t16, t17, m_gaule, credit=MAPCR)
stamp('gaule', '58', '58', 'av. J.-C. · guerre des Gaules', y=400, size=170)
t18 = wt('gaule', 'En') - 0.25
I(t17, t18, 'met_438541.jpg', z=(1.05, 1.15), c0=(0.62, 0.45), c1=(0.45, 0.45))
lab(wt('gaule', 'peuples') - 0.1, t18 + 0.1, 'LES PEUPLES GAULOIS', 'une soixantaine de peuples indépendants', y=TAG_Y)
t19 = wt('gaule', 'chef') - 0.5
coin(t18, t19, 'met_479795.jpg', (0.05, 0.05, 0.95, 0.95), size=1000, cy=900, credit=CR['met_479795.jpg'])
stamp('gaule', '52', '52', 'av. J.-C.', y=330, size=150)
t20 = S('alesia') - 0.3
I(t19, t20, 'c_royer_g41040.jpg', z=(1.22, 1.32), c0=(0.33, 0.45), c1=(0.37, 0.43))
lab(wt('gaule', 'Vercingétorix') - 0.1, t20 + 0.1, 'VERCINGÉTORIX', 'chef arverne · vu par un peintre en 1899', y=TAG_Y)

# ================================================================== 4. ALÉSIA
t21 = wt('alesia', 'fortune') - 0.75
fn(t20, t21, m_alesia, credit='Animation · siège d’Alésia d’après César, Guerre des Gaules, VII, 69-74, et les fouilles archéologiques')
t22 = wt('alesia', 'prestige') - 0.25
coin(t21, t22, 'met_254853.jpg', (0.15, 0.15, 0.85, 0.85), size=980)
t23 = wt('alesia', 'armée') - 0.25
I(t22, t23, 'aic_4299.jpg', z=(1.1, 1.25), c0=(0.55, 0.3), c1=(0.55, 0.4))
t24 = wt('alesia', 'Pour') - 0.2
I(t23, t24, 'cleveland_1930-583-4.jpg', z=(1.1, 1.25), c0=(0.4, 0.5), c1=(0.6, 0.5))
t25 = wt('alesia', 'massacres') - 0.4
I(t24, t25, 'aic_8064.jpg', z=(1.05, 1.2), c0=(0.35, 0.5), c1=(0.55, 0.55))
t26 = S('rubicon') - 0.25
I(t25, t26, 'cleveland_1930-583-8.jpg', z=(1.15, 1.35), c0=(0.5, 0.6), c1=(0.45, 0.55))
lab(wt('alesia', 'massacres') - 0.1, t26 + 0.1, 'MASSACRES ET ESCLAVAGE', 'des centaines de milliers de victimes', y=TAG_Y, size=54)

# ================================================================== 5. LE RUBICON
t27 = wt('rubicon', 'Crassus') - 0.6
I(t26, t27, 'met_366647.jpg', z=(1.0, 1.12), c0=(0.62, 0.5), c1=(0.4, 0.5))
t28 = wt('rubicon', 'Pompée') - 0.1
I(t27, t28, 'c_crassus.jpg', mode='grey', z=(1.12, 1.2), c0=(0.49, 0.47), c1=(0.49, 0.45))
lab(wt('rubicon', 'Crassus') - 0.05, t28 + 0.1, 'CRASSUS', 'tué en 53 av. J.-C. contre les Parthes', y=TAG_Y)
t29 = wt('rubicon', 'Sénat') - 0.45
I(t28, t29, 'c_pompee.jpg', z=(1.02, 1.12), c0=(0.5, 0.4), c1=(0.5, 0.38))
lab(wt('rubicon', 'Pompée') - 0.05, t29 + 0.1, 'POMPÉE', 'désormais le grand rival', y=TAG_Y)
t30 = wt('rubicon', 'En') - 0.2
I(t29, t30, 'aic_4302.jpg', z=(1.05, 1.2), c0=(0.5, 0.55), c1=(0.5, 0.45))
t31 = wt('rubicon', 'Il') - 0.2
I(t30, t31, 'c_boulanger_rubicon.jpg', z=(1.0, 1.12), c0=(0.5, 0.45), c1=(0.5, 0.35))
stamp('rubicon', '49', '49', 'av. J.-C.', color='red', y=1520, size=170)
t32 = wt('rubicon', 'Selon') - 0.2
fn(t31, t32, m_rubicon, credit=MAPCR)
t33 = wt('rubicon', 'défiant') - 0.35
I(t32, t33, 'c_boulanger_rubicon.jpg', z=(1.6, 2.0), c0=(0.47, 0.28), c1=(0.47, 0.18))
ov(wt('rubicon', 'sort') - 0.15, t33 + 0.15, quote)
NOSUB.append((wt('rubicon', 'sort') - 0.2, wt('rubicon', 'jeté', end=True) + 0.3))
t34 = wt('rubicon', 'César', 4) - 0.2
coin(t33, t34, 'met_330161.jpg', (0.0, 0.0, 1.0, 1.0), size=1060, cy=780)
t35 = S('guerre') - 0.2
I(t34, t35, 'c_yvon_rubicon.jpg', z=(1.0, 1.1), c0=(0.62, 0.45), c1=(0.7, 0.45))
lab(wt('rubicon', 'guerre') - 0.1, t35 + 0.1, 'GUERRE CIVILE', '49-45 av. J.-C.', y=TAG_Y)

# ================================================================== 6. PHARSALE, L'ÉGYPTE, CLÉOPÂTRE
t36 = wt('guerre', 'en') - 0.2
I(t35, t36, 'aic_47601.jpg', z=(1.0, 1.06), c0=(0.3, 0.5), c1=(0.45, 0.5))
t37 = wt('guerre', 'Égypte') - 0.1
fn(t36, t37 + 0.3, m_pharsale, credit=MAPCR)
stamp('guerre', '48', '48', 'av. J.-C. · Pharsale', y=380, size=150)
t38 = wt('guerre', 'Cléopâtre') - 0.25
I(t37 + 0.3, t38, 'met_287106.jpg', z=(1.05, 1.15), c0=(0.35, 0.5), c1=(0.6, 0.5), crop=(0.08, 0.08, 0.92, 0.62))
t39 = wt('guerre', 'trône') - 0.5
coin(t38, t39, 'aic_194522.jpg', (0.02, 0.04, 0.5, 0.96), size=1000, cy=780)
lab(wt('guerre', 'Cléopâtre') - 0.05, t39 + 0.1, 'CLÉOPÂTRE VII', 'reine d’Égypte · monnaie d’époque', y=1580)
t40 = S('pouvoir') - 0.15
I(t39, t40, 'met_547702.jpg', z=(1.05, 1.15), c0=(0.5, 0.3), c1=(0.5, 0.26))

# ================================================================== 7. CÉSAR AU POUVOIR
t41 = wt('pouvoir', 'César') - 0.2
I(t40, t41, 'aic_151038.jpg', z=(1.05, 1.15), c0=(0.55, 0.45), c1=(0.45, 0.45))
t42 = wt('pouvoir', 'Il') - 0.15
I(t41, t42, 'met_634341.jpg', z=(1.25, 1.45), c0=(0.68, 0.3), c1=(0.66, 0.25))
lab(wt('pouvoir', 'maître') - 0.1, t42 + 0.1, 'MAÎTRE DE ROME', 'triomphes en 46 av. J.-C.', y=TAG_Y)
t43 = wt('pouvoir', 'distribue') - 0.2
I(t42, t43, 'aic_53262.jpg', z=(1.0, 1.1), c0=(0.35, 0.55), c1=(0.55, 0.55))
t44 = wt('pouvoir', 'calendrier') - 0.75
I(t43, t44, 'met_247009.jpg', z=(1.1, 1.25), c0=(0.45, 0.55), c1=(0.45, 0.45))
t45 = wt('pouvoir', 'Mais') - 0.2
fn(t44, t45, m_calendrier, credit='Animation · fond : Claude Lorrain, Le Forum romain, 1636, ' + AIC)
t46 = wt('pouvoir', 'En') - 0.2
I(t45, t46, 'aic_39277.jpg', z=(1.2, 1.5), c0=(0.45, 0.96), c1=(0.4, 0.4))
t47 = wt('pouvoir', 'Rome', 2) - 0.45
coin(t46, t47, 'aic_9934.jpg', (0.1, 0.12, 0.42, 0.85), size=980)
stamp('pouvoir', '44', '44', 'av. J.-C.', color='red', y=1520, size=170)
lab(wt('pouvoir', 'dictateur') - 0.1, t47 + 0.1, 'DICTATEUR À VIE', 'dictator perpetuo', y=300)
t48 = wt('pouvoir', 'César', 2) - 0.2
I(t47, t48, 'met_363420.jpg', z=(1.3, 1.45), c0=(0.6, 0.45), c1=(0.7, 0.45))
lab(wt('pouvoir', 'dictature') - 0.1, t48 + 0.1, 'LA DICTATURE', 'en temps normal : six mois au plus', y=TAG_Y)
t49 = wt('pouvoir', 'Pour') - 0.2
I(t48, t49, 'met_192717.jpg', z=(2.3, 2.6), c0=(0.5, 0.22), c1=(0.5, 0.2))
t50 = S('ides') - 0.25
I(t49, t50, 'met_338349.jpg', z=(1.6, 1.8), c0=(0.2, 0.5), c1=(0.3, 0.5))

# ================================================================== 8. LES IDES DE MARS
t51 = wt('ides', 'groupe') - 0.2
I(t50, t51, 'c_gerome_mort.jpg', z=(1.0, 1.08), c0=(0.85, 0.45), c1=(0.6, 0.45))
ov(wt('ides', '15') - 0.1, t51 + 1.2, date_stamp('15 MARS', 'an 44 av. J.-C. · les ides de mars', y=400, color='red', size=150))
t52 = wt('ides', 'Brutus') - 0.3
I(t51, t52, 'met_338349.jpg', z=(1.05, 1.15), c0=(0.45, 0.5), c1=(0.55, 0.5))
t53 = wt('ides', 'assassine') - 0.2
coin(t52, t53, 'met_259194.jpg', (0.22, 0.22, 0.78, 0.78), size=980)
lab(wt('ides', 'Brutus') - 0.05, t53 + 0.1, 'BRUTUS', 'et Cassius, dont aucun portrait fiable n’est connu', y=1580, size=64)
t54 = wt('ides', 'Ils') - 0.2
I(t53, t54, 'met_401177.jpg', z=(1.0, 1.08), c0=(0.38, 0.45), c1=(0.45, 0.45))
t55 = wt('ides', "C'est") - 0.2
I(t54, t55, 'aic_47599.jpg', z=(1.0, 1.05), c0=(0.35, 0.5), c1=(0.5, 0.5))
t56 = S('auguste') - 0.2
I(t55, t56, 'c_gerome_mort.jpg', z=(1.05, 1.15), c0=(0.22, 0.7), c1=(0.18, 0.75), gamma=0.85)

# ================================================================== 9. D'OCTAVE À AUGUSTE
t57 = wt('auguste', 'Octave') - 0.2
I(t56, t57, 'aic_147056.jpg', z=(1.15, 1.3), c0=(0.5, 0.5), c1=(0.5, 0.45), credit=CR['aic_147056.jpg'] + ' (scène imaginée)')
lab(wt('auguste', 'guerres') - 0.1, t57 + 0.1, 'ACTIUM', '31 av. J.-C. : Octave bat Antoine et Cléopâtre', y=TAG_Y)
t58 = wt('auguste', 'finit') - 0.2
coin(t57, t58, 'aic_133737.jpg', (0.03, 0.04, 0.5, 0.96), size=1000)
lab(wt('auguste', 'Octave') - 0.05, t58 + 0.1, 'OCTAVE', 'petit-neveu et fils adoptif de César', y=1580)
t59 = wt('auguste', 'En') - 0.2
coin(t58, t59, 'aic_5597.jpg', (0.02, 0.1, 0.5, 0.9), size=960)
lab(wt('auguste', 'rivaux') - 0.6, t59 + 0.1, 'MARC ANTOINE', 'son dernier rival, vaincu en 31 av. J.-C.', y=1580)
t60 = wt('auguste', 'premier') - 0.3
I(t59, t60, 'met_248119.jpg', z=(1.25, 1.4), c0=(0.5, 0.45), c1=(0.5, 0.42))
stamp('auguste', '27', '27', 'av. J.-C. · Auguste', y=380, size=170)
t61 = wt('auguste', 'La') - 0.2
fn(t60, t61, m_empire, credit=MAPCR)
lab(wt('auguste', 'empereur') - 0.2, t61 + 0.1, 'PREMIER EMPEREUR', 'l’Empire romain commence', y=300)
t62 = S('retenir') - 0.3
I(t61, t62, 'cleveland_1943-270.jpg', z=(1.0, 1.1), c0=(0.5, 0.55), c1=(0.6, 0.55))

# ================================================================== 10. CE QU'IL FAUT RETENIR
t63 = wt('retenir', 'Jules') - 0.2
def m_retenir(t, sh):
    src = cached(('ret',), lambda: treat('met_468233.jpg', 'color', 2600))
    fr = np.asarray(render_cam(src, (0, 0, W, H), lerp(1.55, 1.7, ease_io(t / 2.5)), 0.5, 0.6), np.float32) * 0.62
    a = ease_out(t / 0.5)
    def mk():
        im_ = gradient_text('Ce qu’il faut retenir.', font('cinzel9', 84), tracking=4, glow=18)
        return im_.resize((W - 40, int(im_.height * (W - 40) / im_.width)), Image.LANCZOS) if im_.width > W - 40 else im_
    im = cached(('rt1',), mk)
    paste_rgba(fr, halo(1060, 280, 0.7), W / 2, 820, a * 0.85)
    paste_rgba(fr, im, W / 2, 800, a, lerp(1.08, 1.0, ease_out(t / 0.8)))
    lw = int(320 * ease_out((t - 0.3) / 0.6))
    if lw > 2:
        fr[880:883, W // 2 - lw:W // 2 + lw] = np.array(GOLD, np.float32)
    return fr
fn(t62, t63, m_retenir, credit=CR['met_468233.jpg'])
NOSUB.append((t62, t63))
t64 = wt('retenir', 'Conquérant') - 0.2
I(t63, t64, 'aic_39277.jpg', z=(1.25, 1.35), c0=(0.35, 0.35), c1=(0.35, 0.32))
ovs.append(Overlay(wt('retenir', 'Ier') - 0.1, t64 + 0.1, card('Ier SIÈCLE', 'av. J.-C.', 330, size=58)))
t65 = wt('retenir', 'il') - 0.2
I(t64, t65, 'c_royer_g41040.jpg', z=(1.25, 1.35), c0=(0.55, 0.45), c1=(0.62, 0.45))
ovs.append(Overlay(wt('retenir', 'Alésia') - 0.2, t65 + 0.1, card('ALÉSIA', '52 av. J.-C.', 330, size=58)))
t66 = wt('retenir', 'Nommé') - 0.2
I(t65, t66, 'c_boulanger_rubicon.jpg', z=(1.05, 1.15), c0=(0.5, 0.4), c1=(0.5, 0.35))
ovs.append(Overlay(wt('retenir', 'pouvoir') - 0.2, t66 + 0.1, card('RUBICON', '49 av. J.-C.', 330, size=58)))
t67 = wt('retenir', 'Sans') - 0.2
I(t66, t67, 'c_gerome_mort.jpg', z=(1.0, 1.08), c0=(0.5, 0.45), c1=(0.35, 0.5))
ovs.append(Overlay(wt('retenir', 'dictateur') - 0.2, t67 + 0.1, card('IDES DE MARS', '44 av. J.-C.', 330, size=58)))
I(t67, END_CARD, 'met_251114.jpg', z=(1.25, 1.45), c0=(0.5, 0.45), c1=(0.5, 0.4), xf=0.6)
ovs.append(Overlay(wt('retenir', 'naissance') - 0.4, END_CARD + 0.2, card('AUGUSTE', '27 av. J.-C.', 330, size=58)))

# ================================================================== ÉCRAN FINAL (sans signature)
END_BG = lambda: cached(('endbg',), lambda: np.asarray(render_cam(treat('met_192717.jpg', 'color', 3000), (0, 0, W, H), 1.3, 0.5, 0.4), np.float32) * 0.42)
fn(END_CARD, TOTAL, end_card(['JULES CÉSAR'], 'vers 100 – 44 av. J.-C.', 'Il n’a jamais été empereur, mais il a ouvert la voie à l’Empire.', END_BG, sizes=(120,)), credit=None, xf=0.01)

# ================================================================== étalonnage
FLASHES = [wt('rubicon', '49') - 0.03, wt('pouvoir', '44') - 0.03, wt('ides', '15') - 0.03]
def post(fr, t):
    if t < 0.4:
        fr *= ease_out(t / 0.4)
    w = scene_weight(t, 'ides')                          # l'assassinat : image plus froide et plus sombre
    if w > 0:
        lum = fr.mean(axis=2, keepdims=True)
        fr[:] = fr * (1 - 0.3 * w) + lum * 0.3 * w
        fr *= 1 - 0.06 * w
    for tf in FLASHES:
        dt = t - tf
        if 0 <= dt < 0.35:
            fr += 60 * (1 - dt / 0.35) ** 2

CHUNKS = [c for c in build_chunks() if not any(a <= c['s'] < b for a, b in NOSUB)]
film = Film(shots, ovs, CHUNKS, post=[post], vignette={'strength': 0.4, 'bottom': 0.07, 'top': 0.05})
# ================================================================== vignette indépendante de l'application (Guidelines V1.3 § 7)
def VIGNETTE(fr):
    src = treat('met_192717.jpg', 'color', 3000)
    im = np.asarray(render_cam(src, (0, 0, W, H), 1.9, 0.53, 0.27), np.float32)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    lit = (1.22 - 0.85 * np.clip(np.sqrt(((x - 420) / 900) ** 2 + ((y - 700) / 1100) ** 2), 0, 1.1) ** 1.3)[..., None]
    dark = 1 - 0.55 * np.clip((y - 1250) / 600, 0, 1)[..., None]          # dégradé localisé sous le menton pour le titre
    fr[:] = im * lit * dark * np.array([1.06, 0.97, 0.84], np.float32)
    t1 = gradient_text('JULES', font('cinzel9', 190), tracking=14, glow=26)
    t2 = gradient_text('CÉSAR', font('cinzel9', 190), tracking=14, glow=26)
    paste_rgba(fr, t1, W / 2, 1440)
    paste_rgba(fr, t2, W / 2, 1640)
    fr[1758:1762, W // 2 - 300:W // 2 + 300] = np.array(GOLD, np.float32)
    st = draw_text_rgba('Le conquérant qui a fait basculer Rome', font('corm_i', 58), fill=CREAM, shadow=12, stroke=1, stroke_fill=(10, 8, 6))
    paste_rgba(fr, st, W / 2, 1820)

if __name__ == '__main__':
    print('shots', len(shots), 'overlays', len(ovs), 'total', round(TOTAL, 2))
    ss = sorted(shots, key=lambda s: s.t0)
    for a, b in zip(ss, ss[1:]):
        if b.t0 > a.t1 + 1e-3:
            print('GAP', round(a.t1, 2), round(b.t0, 2))
        if b.t0 < a.t1 - 1e-3:
            print('OVERLAP', round(a.t1, 2), round(b.t0, 2), getattr(a, 'name', a), getattr(b, 'name', b))
        if b.t0 - a.t0 < 1.0:
            print('COURT', round(a.t0, 2), round(b.t0 - a.t0, 2), getattr(a, 'name', ''))
    for s in ss:
        if hasattr(s, 'name') and not have(s.name):
            print('MISSING', s.name)
