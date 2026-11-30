"""Jules César — Le conquérant qui a fait basculer Rome (V2, retours de l'éditeur du 30/11/2026, Guidelines V1.4) :
plans, cartes et surimpressions calés sur la voix off (voix, script, musique, générique et rythme de la V1 conservés).
V2 : illustrations historiquement plus justes, grammaire de caméra simplifiée (zoom avant, panoramique latéral, plan fixe),
portraits cadrés au-dessus des sous-titres, surimpressions épurées, précisions courtes et lisibles au lieu des crédits
systématiques (crédits complets dans « Sources et crédits »), fiche finale « Ce qu’il faut retenir. »."""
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
def fn(t0, t1, f, cap=None, xf=XF):
    shots.append(FuncShot(t0, t1, f, credit=None, xf=xf))
    if cap:
        caption(t0, t1 + xf * 0.5, cap)
def ov(t0, t1, f):
    ovs.append(Overlay(t0, t1, f))
def stamp(word_scene, word, year, label, color='gold', y=430, dur=2.6, occ=1, size=190):
    t = wt(word_scene, word, occ)
    ov(t - 0.05, t + dur, date_stamp(year, label, y=y, color=color, size=size))

# ------------------------------------------------------------------ précisions à l'écran (V1.4 § 11.3) : courtes et lisibles
def caption_fn(text):
    def f(fr, t, dur):
        a = min(ease_out((t - 0.3) / 0.5), 1 - ease_io((t - (dur - 0.35)) / 0.35))
        if a <= 0:
            return
        im = cached(('cap', text), lambda: draw_text_rgba(text, font('corm_i', 44), fill=(246, 236, 214), shadow=10, shadow_alpha=230,
                                                         stroke=2, stroke_fill=(8, 6, 4), pad=24))
        if im.width > W - 60:
            im = cached(('cap2', text), lambda: im.resize((W - 60, int(im.height * (W - 60) / im.width)), Image.LANCZOS))
        paste_rgba(fr, im, 44 + im.width / 2 - 24, 205, a)
    return f
def caption(t0, t1, text):
    ov(t0, t1, caption_fn(text))

# précision utile par ressource : date d'une représentation postérieure, nature d'un objet, identification incertaine
CAP = {
 'met_192717.jpg': 'Buste sculpté vers 1512', 'cleveland_2009-271.jpg': 'Relief sculpté vers 1460',
 'aic_5588.jpg': 'Monnaie romaine · 42 av. J.-C.', 'aic_9934.jpg': 'Monnaie romaine · 43 av. J.-C.',
 'met_732433.jpg': 'Gravure vers 1570 · série des « Douze Césars »', 'cleveland_1994-102.jpg': 'Gravure vers 1595, d’après Mantegna',
 'met_634341.jpg': 'Gravure de 1599, d’après Mantegna', 'met_247008.jpg': 'Fresque romaine · vers 50-40 av. J.-C.',
 'met_247009.jpg': 'Fresque romaine · vers 50-40 av. J.-C.', 'met_248800.jpg': 'Un Romain anonyme · Ier s. av. J.-C.',
 'met_363420.jpg': 'Le Forum en ruine, gravé vers 1775', 'aic_84247.jpg': 'Dessin de la Renaissance, vers 1560',
 'aic_61392.jpg': 'Statuette romaine de licteur', 'met_707456.jpg': 'Gravure vers 1800',
 'cleveland_1925-442.jpg': 'Gravure de la fin du XVe s., d’après Mantegna', 'cleveland_1930-583-9.jpg': 'Gravure vers 1595, d’après Mantegna',
 'met_438541.jpg': 'Peinture de Théodore Chassériau, vers 1840', 'met_470298.jpg': 'Épée gauloise · vers 60 av. J.-C.',
 'c_royer_g41040.jpg': 'Lionel Royer, 1899 · scène imaginée', 'met_254853.jpg': 'Monnaie d’or de César · 46 av. J.-C.',
 'met_684492.jpg': 'Casque de type Montefortino, celui des légionnaires', 'met_249595.jpg': 'Verre romain, Ier s. · captifs au pied d’un trophée',
 'cleveland_1930-583-8.jpg': 'Gravure vers 1595, d’après Mantegna', 'cleveland_1930-583-4.jpg': 'Gravure vers 1595, d’après Mantegna', 'met_366647.jpg': 'Le Forum, gravé au XVIIIe s.',
 'c_crassus.jpg': 'Portrait présumé de Crassus · Ier s. av. J.-C.', 'c_pompee.jpg': 'Portrait de Pompée · copie du Ier s.',
 'aic_4302.jpg': 'Gravure vers 1495, d’après Mantegna', 'c_boulanger_rubicon.jpg': 'Gustave Boulanger, 1854',
 'met_330161.jpg': 'Monnaie de César · 49-48 av. J.-C.', 'c_yvon_rubicon.jpg': 'Adolphe Yvon, 1875 · allégorie',
 'aic_151038.jpg': 'Tapisserie vers 1680 · scène imaginée', 'met_287106.jpg': 'Temple de Dendérah · photographie de 1850',
 'aic_194522.jpg': 'Monnaie d’époque · 37-33 av. J.-C.', 'met_547702.jpg': 'Statue de reine, peut-être Cléopâtre VII',
 'aic_4299.jpg': 'Gravure vers 1495, d’après Mantegna', 'aic_53262.jpg': 'Le Forum, gravé vers 1755',
 'aic_39277.jpg': 'Gravure vers 1633, d’après un buste antique', 'met_338349.jpg': 'Dessin de Vincenzo Camuccini, vers 1795',
 'c_gerome_mort.jpg': 'Jean-Léon Gérôme, vers 1867', 'met_259194.jpg': 'Monnaie d’époque · 43-42 av. J.-C.',
 'met_401177.jpg': 'Gravure d’Antonio Tempesta, 1606', 'aic_147056.jpg': 'Tapisserie vers 1680 · scène imaginée',
 'aic_133737.jpg': 'Monnaie d’époque · vers 38 av. J.-C.', 'aic_5597.jpg': 'Monnaie d’époque · 37-33 av. J.-C.',
 'met_248119.jpg': 'Portrait d’Auguste · Ier s. apr. J.-C.', 'cleveland_1943-270.jpg': 'Le Forum, dessiné en 1665',
}
MAPCAP = 'Carte animée · frontières : Cliopatria (CC BY 4.0)'

# ------------------------------------------------------------------ caméra (V1.4 § 9.1) : zoom avant, panoramique latéral, plan fixe
def dims(name, crop=None):
    w, h = Image.open(f'{SRC}/{name}').size
    if crop:
        w, h = w * (crop[2] - crop[0]), h * (crop[3] - crop[1])
    return w, h
def cpos(name, crop, fx, fy, sx, sy, z):
    """Centre caméra (normalisé) qui place le point (fx, fy) de l'image au point (sx, sy) de l'écran, au zoom z."""
    iw, ih = dims(name, crop)
    s = max(W / iw, H / ih) * z
    return ((fx * iw - (sx - 0.5) * W / s) / iw, (fy * ih - (sy - 0.5) * H / s) / ih)
def K(t0, t1, name, a=(0.5, 0.5), at=(0.5, 0.5), z=(1.0, 1.06), dx=0.0, mode='color', crop=None, cap='auto', **k):
    """Plan « Ken Burns » : le point a=(fx, fy) de l'image est placé en at=(sx, sy) ; zoom avant z0 → z1 (z1 ≥ z0) ;
    dx : panoramique latéral (déplacement du point visé dans l'image) ; jamais de mouvement vertical."""
    assert z[1] >= z[0], name
    iw, ih = dims(name, crop)
    s0 = max(W / iw, H / ih) * z[0]
    hx, hy = W / 2 / s0 / iw, H / 2 / s0 / ih
    c0 = cpos(name, crop, a[0], a[1], at[0], at[1], z[0])
    c0 = (min(max(c0[0], hx), 1 - hx), min(max(c0[1], hy), 1 - hy))          # cadre bloqué par les bords de l'image
    sy = 0.5 + (a[1] - c0[1]) * ih * s0 / H                                  # position réellement atteinte, conservée
    sx = 0.5 + (a[0] - c0[0]) * iw * s0 / W
    c1 = cpos(name, crop, a[0] + dx, a[1], sx, sy, z[1])
    at = (sx, sy)
    sh = ImgShot(t0, t1, name, mode=mode, z=z, c0=c0, c1=c1, crop=crop, credit=None, ease='io', **k)
    sh.anchor = (a, at, dx, crop)
    shots.append(sh)
    text = CAP.get(name) if cap == 'auto' else cap
    if text:
        caption(t0, t1 + sh.xf * 0.5, text)
    return sh

# ------------------------------------------------------------------ surimpressions : nom + précision utile, halo localisé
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
        if st_.width > im.width + 20:
            st_ = cached(('labst2', text, size), lambda: st_.resize((im.width, int(st_.height * im.width / st_.width)), Image.LANCZOS))
        paste_rgba(fr, st_, W / 2, y + 2, a * 0.8)
        paste_rgba(fr, im, W / 2, y, a)
        if sub:
            s_im = cached(('labs', sub), lambda: draw_text_rgba(sub, font('corm_i', 46), fill=CREAM, shadow=10, stroke=1, stroke_fill=(10, 8, 6)))
            if s_im.width > W - 30:
                s_im = cached(('labs2', sub), lambda: s_im.resize((W - 30, int(s_im.height * (W - 30) / s_im.width)), Image.LANCZOS))
            paste_rgba(fr, s_im, W / 2, y + size * 0.95, a * ease_out((t - 0.2) / 0.4))
    return f
def lab(t0, t1, text, sub=None, y=TAG_Y, size=60):
    ov(t0, t1, label(text, sub, y, size))

# ------------------------------------------------------------------ portrait entier sur le fond prolongé de sa photographie
def bust_shot(name, eye, chin, eyes_y=600, chin_y=1120, z=(1.0, 1.05)):
    """Buste photographié sur fond uni : le regard est placé en eyes_y et le menton en chin_y (au-dessus des sous-titres)."""
    def mk():
        im = treat(name, 'color', 3000)
        a = np.asarray(im, np.float32)
        edge = np.concatenate([a[:10].reshape(-1, 3), a[:, :10].reshape(-1, 3), a[:, -10:].reshape(-1, 3)])
        bgc = np.median(edge, axis=0)
        s = (chin_y - eyes_y) / ((chin - eye[1]) * im.height)
        im2 = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        m = Image.new('L', im2.size, 0); k = 90
        ImageDraw.Draw(m).rectangle([k, k, im2.width - k, im2.height - k], fill=255)
        m = np.asarray(m.filter(ImageFilter.GaussianBlur(k * 0.6)), np.float32)[..., None] / 255
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((x - W / 2) / W) ** 2 + ((y - eyes_y) / H) ** 2)
        bg = bgc[None, None, :] * (1.05 - 0.4 * np.clip(r, 0, 0.9))[..., None]
        return bg, im2, m, s
    def f(t, sh):
        bg, im2, m0, s = cached(('bust', name), mk)
        d = sh.t1 - sh.t0 + sh.xf
        zz = lerp(z[0], z[1], ease_io(t / d))
        im3 = im2.resize((int(im2.width * zz), int(im2.height * zz)), Image.BICUBIC)
        mm = np.asarray(Image.fromarray((m0[..., 0] * 255).astype(np.uint8)).resize(im3.size, Image.BILINEAR), np.float32)[..., None] / 255
        a = np.asarray(im3, np.float32)
        x0 = int(W / 2 - eye[0] * im3.width); y0 = int(eyes_y - eye[1] * im3.height)    # zoom avant centré sur le regard
        fr = bg.copy()
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + im3.width), min(H, y0 + im3.height)
        mk_ = mm[ya - y0:yb - y0, xa - x0:xb - x0]
        fr[ya:yb, xa:xb] = fr[ya:yb, xa:xb] * (1 - mk_) + a[ya - y0:yb - y0, xa - x0:xb - x0] * mk_
        return fr
    return f
def bust(t0, t1, name, eye, chin, cap='auto', **k):
    shots.append(FuncShot(t0, t1, bust_shot(name, eye, chin, **k), credit=None))
    if cap == 'auto' and CAP.get(name):
        caption(t0, t1 + XF * 0.5, CAP[name])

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
def coin(t0, t1, name, box, size=960, cy=760, z=(1.0, 1.08), xf=XF):
    shots.append(FuncShot(t0, t1, obj_shot(name, box, size, cy, z), credit=None, xf=xf))
    if CAP.get(name):
        caption(t0, t1 + xf * 0.5, CAP[name])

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
    aff = cam_path(m, t, d, (14.0, 40.0, 1.45), (14.0, 40.0, 1.55))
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
    aff = cam_path(m, t, d, (10.4, 44.1, 2.0), (10.4, 44.1, 2.15))
    fr = m.frame(aff, {'r100': 0.35, 'prov': ease_out((t - 0.2) / 0.8)})
    for txt, lon, lat in [('Narbonnaise', 3.8, 43.9), ('Gaule cisalpine', 10.2, 45.6), ('Illyricum', 16.6, 43.6)]:
        x, y = m.to_screen(aff, lon, lat)
        map_label(fr, txt, x, y, size=50, alpha=ease_out((t - 0.5) / 0.5), f='corm_i', tracking=2)
    legend(fr, [('Provinces confiées à César (59 av. J.-C.)', OR_, 1.0)], y0=1560, alpha=ease_out(t / 0.6), x=90)
    return fr

def m_gaule(t, sh):
    """58-50 av. J.-C. : la conquête de la Gaule ; la France actuelle en pointillés."""
    m = getmap('gaule'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (3.4, 46.8, 1.05), (3.4, 46.8, 1.12))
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
    aff = cam_path(m, t, d, (12.0, 43.3, 1.3), (12.0, 43.3, 1.38))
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
    aff = cam_path(m, t, d, (24.5, 36.3, 1.15), (24.5, 36.3, 1.22))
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
    aff = cam_path(m, t, d, (15, 40, 1.1), (15, 40, 1.18))
    fr = m.frame(aff, {'e27': ease_out(t / 0.9)})
    x, y = m.to_screen(aff, *P_ROME)
    marker(fr, x, y, t, label='ROME', side='left', alpha=ease_out(t / 0.4))
    legend(fr, [('Empire romain en 27 av. J.-C.', VIOLET, 1.0)], y0=1560, alpha=ease_out(t / 0.5), x=90)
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


# ------------------------------------------------------------------ triumvirat : trois portraits, trois noms (V2 : légendes homogènes)
TRI = [('aic_39277.jpg', 'CÉSAR', None, (0.36, 0.3, 1.7)),
       ('c_pompee.jpg', 'POMPÉE', None, (0.5, 0.47, 1.0)),
       ('c_crassus.jpg', 'CRASSUS', 'portrait présumé', (0.52, 0.55, 1.0))]
def m_triumvirat(t, sh):
    times = [wt('triumvirat', 'César') - sh.t0, wt('triumvirat', 'Pompée') - sh.t0 - 0.1, wt('triumvirat', 'Crassus') - sh.t0 - 0.1]
    t_title = wt('triumvirat', 'premier') - sh.t0 - 0.3
    fr = np.zeros((H, W, 3), np.float32) + np.array([14, 11, 9], np.float32)
    PW, PH, X0, Y0, G = 344, 700, 12, 430, 12
    d = sh.t1 - sh.t0 + sh.xf
    for i, (name, nm, note, (cx, cy, z)) in enumerate(TRI):
        a = ease_out((t - times[i]) / 0.5)
        if a <= 0:
            continue
        src = cached(('tri', name), lambda: treat(name, 'color' if i else 'sepia', 2000))
        zz = z * lerp(1.0, 1.05, ease_io((t - times[i]) / max(0.1, d - times[i])))      # zoom avant lent
        im = np.asarray(render_cam(src, (0, 0, PW, PH), zz, cx, cy, out_size=(PW, PH)), np.float32)
        x0 = X0 + i * (PW + G)
        fr[Y0:Y0 + PH, x0:x0 + PW] = fr[Y0:Y0 + PH, x0:x0 + PW] * (1 - a) + im * a
        g = np.array(GOLD, np.float32)
        for (ya, yb, xa, xb) in [(Y0, Y0 + 3, x0, x0 + PW), (Y0 + PH - 3, Y0 + PH, x0, x0 + PW), (Y0, Y0 + PH, x0, x0 + 3), (Y0, Y0 + PH, x0 + PW - 3, x0 + PW)]:
            fr[ya:yb, xa:xb] = fr[ya:yb, xa:xb] * (1 - a) + g * a
        n_im = cached(('trn', nm), lambda: gradient_text(nm, font('cinzel9', 46), tracking=2, glow=8))
        paste_rgba(fr, n_im, x0 + PW / 2, Y0 + PH + 48, a)
        if note:
            r_im = cached(('trr', note), lambda: draw_text_rgba(note, font('corm_i', 38), fill=(226, 214, 190), shadow=8))
            paste_rgba(fr, r_im, x0 + PW / 2, Y0 + PH + 98, a * ease_out((t - times[i] - 0.3) / 0.4))
    a = ease_out((t - t_title) / 0.6)
    if a > 0:
        tt = cached(('trt',), lambda: gradient_text('PREMIER TRIUMVIRAT', font('cinzel9', 70), tracking=6, glow=14))
        paste_rgba(fr, tt, W / 2, 330, a, lerp(1.08, 1.0, ease_out((t - t_title) / 0.8)))
        lw = int(480 * a)
        fr[384:387, W // 2 - lw:W // 2 + lw] = fr[384:387, W // 2 - lw:W // 2 + lw] * (1 - a) + np.array(GOLD) * a
    return fr

# ------------------------------------------------------------------ « Ce qu'il faut retenir. » : fiche de révision (V1.4 § 5.1)
FICHE = [('58-52 av. J.-C.', 'Conquête de la Gaule', ('retenir', 'Conquérant')),
         ('52 av. J.-C.', 'Alésia : Vercingétorix vaincu', ('retenir', 'Vercingétorix')),
         ('49 av. J.-C.', 'Le Rubicon : la guerre civile', ('retenir', 'pouvoir')),
         ('44 av. J.-C.', 'Dictateur à vie, puis assassiné', ('retenir', 'dictateur')),
         ('27 av. J.-C.', 'Auguste, premier empereur', ('retenir', 'naissance'))]
def m_fiche(t, sh):
    T = lambda sc, w_: wt(sc, w_) - sh.t0
    def bg():
        src = treat('met_192717.jpg', 'color', 3000)
        im = np.asarray(render_cam(src, (0, 0, W, H), 1.35, 0.34, 0.33), np.float32)
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        fade = np.clip((x - 320) / 700, 0, 1)[..., None] * 0.27 + 0.05            # buste à droite, à peine présent
        base = np.stack([16 + 10 * (1 - y / H), 12 + 8 * (1 - y / H), 9 + 5 * (1 - y / H)], -1)
        return base * (1 - fade) + im * fade * np.array([1.0, 0.92, 0.8], np.float32)
    fr = cached(('fichebg',), bg).copy()
    # 1. annonce, puis le titre devient l'en-tête
    ta = ease_io((t - (T('retenir', 'Jules') - 0.5)) / 0.7)
    a0 = ease_out(t / 0.5)
    hd = cached(('fh',), lambda: gradient_text('Ce qu’il faut retenir.', font('cinzel9', 84), tracking=4, glow=18))
    sc = lerp(1.0, 0.62, ta)
    paste_rgba(fr, hd, W / 2, lerp(880, 215, ta), a0, sc)
    lw = int(lerp(320, 200, ta) * ease_out((t - 0.3) / 0.6))
    yl = int(lerp(960, 262, ta))
    if lw > 2:
        fr[yl:yl + 3, W // 2 - lw:W // 2 + lw] = np.array(GOLD, np.float32)
    # 2. identité
    ti = T('retenir', 'Jules') - 0.2
    ai = ease_out((t - ti) / 0.6)
    if ai > 0:
        n1 = cached(('fn',), lambda: gradient_text('JULES CÉSAR', font('cinzel9', 112), tracking=10, glow=20))
        paste_rgba(fr, n1, W / 2, 390, ai, lerp(1.06, 1.0, ease_out((t - ti) / 0.9)))
        d1 = cached(('fd',), lambda: draw_text_rgba('vers 100 – 44 av. J.-C.', font('cinzel', 52), fill=CREAM, tracking=6, shadow=10))
        paste_rgba(fr, d1, W / 2, 492, ai)
        tg = T('retenir', 'général') - 0.1
        r1 = cached(('fr1',), lambda: draw_text_rgba('Général et homme politique romain', font('corm_i', 52), fill=GOLD2, shadow=10))
        paste_rgba(fr, r1, W / 2, 566, ease_out((t - tg) / 0.5))
    # 3. frise : chaque étape apparaît avec la voix et reste visible
    ax, y0, dy = 150, 700, 190
    ends = [T(*k[2]) for k in FICHE]
    prog = clamp((t - (ends[0] - 0.4)) / 0.8)
    if prog > 0:
        ylast = y0 + dy * (len(FICHE) - 1)
        cur = y0 - 56 + (ylast - 26 - (y0 - 56)) * ease_io(prog)
        fr[y0 - 56:int(cur), ax - 2:ax + 2] = np.array([176, 132, 70], np.float32)
    for i, (date, txt, key) in enumerate(FICHE):
        te = T(*key) - 0.15
        a = ease_out((t - te) / 0.5)
        if a <= 0:
            continue
        y = y0 + i * dy
        yd = y - 26
        hi = clamp(1 - (t - te - 1.6) / 1.2) if t > te else 1.0          # l'étape en cours brille, puis reste en place
        r = 12 + 5 * hi
        Y, X = np.ogrid[yd - 26:yd + 27, ax - 26:ax + 27]
        dm = ((X - ax) ** 2 + (Y - yd) ** 2) <= r * r
        sl = fr[yd - 26:yd + 27, ax - 26:ax + 27]
        sl[dm] = sl[dm] * (1 - a) + np.array(GOLD2, np.float32) * a
        dx_ = (1 - ease_out((t - te) / 0.6)) * 40
        dt_ = cached(('fdt', date), lambda: draw_text_rgba(date, font('cinzel9', 54), fill=GOLD2, tracking=2, shadow=10))
        paste_rgba(fr, dt_, ax + 40 + dt_.width / 2 - 40 + dx_, y - 26, a, 1 + 0.05 * hi)
        tx = cached(('ftx', txt), lambda: draw_text_rgba(txt, font('corm', 54), fill=CREAM, shadow=10))
        paste_rgba(fr, tx, ax + 40 + tx.width / 2 - 40 + dx_, y + 42, a)
    # 4. message clé
    tk = T('retenir', 'Sans') - 0.1
    ak = ease_out((t - tk) / 0.7)
    if ak > 0:
        lk = int(300 * ak)
        fr[1655:1658, W // 2 - lk:W // 2 + lk] = np.array(GOLD, np.float32)
        k1 = cached(('fk1',), lambda: draw_text_rgba('Jamais empereur,', font('corm_i', 64), fill=GOLD2, shadow=12))
        k2 = cached(('fk2',), lambda: draw_text_rgba('il a ouvert la voie à l’Empire romain.', font('corm_i', 58), fill=CREAM, shadow=12))
        paste_rgba(fr, k1, W / 2, 1712, ak)
        paste_rgba(fr, k2, W / 2, 1782, ease_out((t - tk - 0.4) / 0.7))
    fade = 1 - ease_io((t - (sh.t1 - sh.t0 - 0.9)) / 0.9)
    return fr * fade

# ================================================================== 0. GÉNÉRIQUE + ACCROCHE (générique de la V1 conservé)
t1 = wt('accroche', 'Son') - 0.15
fn(0, t1, m_generique, xf=0.4)
caption(2.6, t1 + 0.1, CAP['met_192717.jpg'])
t2 = wt('accroche', 'Pourtant') - 0.25
coin(t1, t2, 'aic_5588.jpg', (0.03, 0.06, 0.48, 0.97), size=1000, cy=800)
lab(wt('accroche', 'nom'), t2 + 0.1, 'CÆSAR', 'un nom devenu « Kaiser » et « tsar »', y=1560, size=72)
t3 = wt('accroche', 'Comment') - 0.15
K(t2, t3, 'met_732433.jpg', a=(0.6, 0.3), at=(0.5, 0.4), z=(1.15, 1.3))
lab(wt('accroche', 'jamais') - 0.1, t3 + 0.1, 'JAMAIS EMPEREUR', 'malgré sa place en tête des « Douze Césars »', y=TAG_Y)
t4 = S('republique') - 0.15
K(t3, t4, 'met_634341.jpg', a=(0.66, 0.27), at=(0.5, 0.4), z=(1.3, 1.42))

# ================================================================== 1. LA RÉPUBLIQUE
t5 = wt('republique', 'dans') - 0.15
K(t4, t5, 'met_247008.jpg', a=(0.3, 0.5), at=(0.5, 0.5), z=(1.08, 1.12), dx=0.3)
stamp('republique', '100', 'VERS 100', 'av. J.-C. · naissance de César', y=420, size=170, dur=1.3)
t6 = wt('republique', 'À') - 0.2
bust(t5, t6, 'met_248800.jpg', eye=(0.5, 0.45), chin=0.75, eyes_y=560, chin_y=1060)
t7 = wt('republique', 'Mais') - 0.2
fn(t6, t7, m_med, cap=MAPCAP)
t8 = wt('republique', 'Le') - 0.2
K(t7, t8, 'met_363420.jpg', a=(0.3, 0.5), at=(0.5, 0.5), z=(1.02, 1.08), dx=0.25)
lab(wt('republique', 'république') - 0.1, t8 + 0.1, 'LA RÉPUBLIQUE ROMAINE', 'res publica : « la chose publique »', y=TAG_Y)
t9 = wt('republique', 'deux') - 0.25
K(t8, t9, 'aic_84247.jpg', a=(0.5, 0.4), at=(0.5, 0.45), z=(1.1, 1.2))
lab(wt('republique', 'Sénat') - 0.1, t9 + 0.1, 'LE SÉNAT', 'les anciens magistrats, membres à vie', y=TAG_Y)
t10 = wt('republique', 'Mais', 2) - 0.2
K(t9, t10, 'aic_61392.jpg', a=(0.5, 0.3), at=(0.5, 0.35), z=(1.08, 1.15))
lab(wt('republique', 'consuls') - 0.15, t10 + 0.1, 'UN LICTEUR', 'garde qui escortait les consuls', y=TAG_Y)
t11 = S('triumvirat') - 0.15
K(t10, t11, 'met_707456.jpg', a=(0.38, 0.5), at=(0.5, 0.5), z=(1.12, 1.18), dx=0.24)
lab(wt('republique', 'rivalités'), t11 + 0.1, 'GUERRES CIVILES', 'Marius contre Sylla, 88-82 av. J.-C.', y=TAG_Y)

# ================================================================== 2. LE PREMIER TRIUMVIRAT
t12 = wt('triumvirat', 'César') - 0.35
K(t11, t12, 'cleveland_2009-271.jpg', a=(0.55, 0.38), at=(0.5, 0.37), z=(1.3, 1.45))
t13 = wt('triumvirat', 'César', 2) - 0.25
fn(t12, t13, m_triumvirat)
stamp('triumvirat', '60', '60', 'av. J.-C.', y=1530, size=130)
t14 = wt('triumvirat', 'puis') - 0.2
K(t13, t14, 'cleveland_1925-442.jpg', a=(0.5, 0.5), at=(0.5, 0.5), z=(1.08, 1.18))
lab(wt('triumvirat', 'consul') - 0.2, t14 + 0.1, 'CONSUL', 'en 59 av. J.-C.', y=TAG_Y)
t15 = wt('triumvirat', 'Il') - 0.2
fn(t14, t15, m_provinces, cap=MAPCAP)
t16 = S('gaule') - 0.25
K(t15, t16, 'cleveland_1930-583-9.jpg', a=(0.4, 0.33), at=(0.5, 0.4), z=(1.2, 1.25), dx=0.2)

# ================================================================== 3. LA CONQUÊTE DE LA GAULE
t17 = wt('gaule', 'Les') - 0.3
fn(t16, t17, m_gaule, cap=MAPCAP)
stamp('gaule', '58', '58', 'av. J.-C. · guerre des Gaules', y=400, size=170)
t18 = wt('gaule', 'En') - 0.25
K(t17, t18, 'met_438541.jpg', a=(0.62, 0.45), at=(0.5, 0.45), z=(1.08, 1.12), dx=-0.18)
lab(wt('gaule', 'peuples') - 0.1, t18 + 0.1, 'LES PEUPLES GAULOIS', 'une soixantaine de peuples indépendants', y=TAG_Y)
t19 = wt('gaule', 'chef') - 0.5
coin(t18, t19, 'met_470298.jpg', (0.0, 0.0, 1.0, 1.0), size=1300, cy=1000)
stamp('gaule', '52', '52', 'av. J.-C.', y=330, size=150)
t21 = wt('alesia', 'fortune') - 0.75
K(t19, t21, 'c_royer_g41040.jpg', a=(0.30, 0.47), at=(0.5, 0.47), z=(1.38, 1.42), dx=0.5)
lab(wt('gaule', 'Vercingétorix') - 0.1, wt('alesia', 'Mais') - 0.1, 'VERCINGÉTORIX', 'chef arverne · son vrai visage est inconnu', y=TAG_Y)
lab(wt('alesia', 'Alésia') - 0.2, t21 + 0.1, 'ALÉSIA', '52 av. J.-C. · Vercingétorix se rend', y=TAG_Y)

# ================================================================== 4. APRÈS ALÉSIA
t23 = wt('alesia', 'armée') - 0.25
coin(t21, t23, 'met_254853.jpg', (0.15, 0.15, 0.85, 0.85), size=980)
t24 = wt('alesia', 'Pour') - 0.2
coin(t23, t24, 'met_684492.jpg', (0.1, 0.05, 0.9, 0.95), size=1060, cy=780)
t25 = wt('alesia', 'massacres') - 0.4
coin(t24, t25, 'met_249595.jpg', (0.15, 0.05, 0.85, 0.95), size=1000, cy=780)
t26 = S('rubicon') - 0.25
K(t25, t26, 'cleveland_1930-583-8.jpg', a=(0.35, 0.55), at=(0.5, 0.5), z=(1.2, 1.3), dx=0.2)

# ================================================================== 5. LE RUBICON
t27 = wt('rubicon', 'Crassus') - 0.6
K(t26, t27, 'met_366647.jpg', a=(0.62, 0.5), at=(0.5, 0.5), z=(1.02, 1.08), dx=-0.2)
t28 = wt('rubicon', 'Pompée') - 0.1
bust(t27, t28, 'c_crassus.jpg', eye=(0.52, 0.49), chin=0.75, eyes_y=620, chin_y=960, cap=None)
lab(wt('rubicon', 'Crassus') - 0.05, t28 + 0.1, 'CRASSUS', 'portrait présumé · tué en 53 av. J.-C. chez les Parthes', y=TAG_Y)
t29 = wt('rubicon', 'Sénat') - 0.45
bust(t28, t29, 'c_pompee.jpg', eye=(0.5, 0.42), chin=0.68, eyes_y=620, chin_y=1000, cap=None)
lab(wt('rubicon', 'Pompée') - 0.05, t29 + 0.1, 'POMPÉE', None, y=TAG_Y)
t30 = wt('rubicon', 'En') - 0.2
K(t29, t30, 'aic_4302.jpg', a=(0.5, 0.5), at=(0.5, 0.5), z=(1.08, 1.18))
t31 = wt('rubicon', 'Il') - 0.2
K(t30, t31, 'c_boulanger_rubicon.jpg', a=(0.47, 0.3), at=(0.5, 0.38), z=(1.0, 1.08))
stamp('rubicon', '49', '49', 'av. J.-C.', color='red', y=1520, size=170)
t32 = wt('rubicon', 'Selon') - 0.2
fn(t31, t32, m_rubicon, cap=MAPCAP)
t33 = wt('rubicon', 'défiant') - 0.35
K(t32, t33, 'c_boulanger_rubicon.jpg', a=(0.47, 0.14), at=(0.5, 0.42), z=(1.7, 1.9))
ov(wt('rubicon', 'sort') - 0.15, t33 + 0.15, quote)
NOSUB.append((wt('rubicon', 'sort') - 0.2, wt('rubicon', 'jeté', end=True) + 0.3))
t34 = wt('rubicon', 'César', 4) - 0.2
coin(t33, t34, 'met_330161.jpg', (0.0, 0.0, 1.0, 1.0), size=1060, cy=780)
t35 = S('guerre') - 0.2
K(t34, t35, 'c_yvon_rubicon.jpg', a=(0.62, 0.45), at=(0.5, 0.45), z=(1.0, 1.06), dx=0.1)
lab(wt('rubicon', 'guerre') - 0.1, t35 + 0.1, 'GUERRE CIVILE', '49-45 av. J.-C.', y=TAG_Y)

# ================================================================== 6. PHARSALE, L'ÉGYPTE, CLÉOPÂTRE
t36 = wt('guerre', 'en') - 0.2
K(t35, t36, 'aic_151038.jpg', a=(0.62, 0.45), at=(0.5, 0.45), z=(1.08, 1.12), dx=-0.15)
t37 = wt('guerre', 'Égypte') - 0.1
fn(t36, t37 + 0.3, m_pharsale, cap=MAPCAP)
stamp('guerre', '48', '48', 'av. J.-C. · Pharsale', y=380, size=150)
t38 = wt('guerre', 'Cléopâtre') - 0.25
K(t37 + 0.3, t38, 'met_287106.jpg', a=(0.35, 0.5), at=(0.5, 0.5), z=(1.08, 1.12), dx=0.25, crop=(0.08, 0.08, 0.92, 0.62))
t39 = wt('guerre', 'trône') - 0.5
coin(t38, t39, 'aic_194522.jpg', (0.02, 0.04, 0.5, 0.96), size=1000, cy=780)
lab(wt('guerre', 'Cléopâtre') - 0.05, t39 + 0.1, 'CLÉOPÂTRE VII', 'reine d’Égypte', y=1580)
t40 = S('pouvoir') - 0.15
bust(t39, t40, 'met_547702.jpg', eye=(0.5, 0.09), chin=0.125, eyes_y=560, chin_y=720)

# ================================================================== 7. CÉSAR AU POUVOIR
t41 = wt('pouvoir', 'César') - 0.2
K(t40, t41, 'aic_4299.jpg', a=(0.4, 0.35), at=(0.5, 0.4), z=(1.15, 1.2), dx=0.2)
t42 = wt('pouvoir', 'Il') - 0.15
K(t41, t42, 'cleveland_1930-583-4.jpg', a=(0.4, 0.4), at=(0.5, 0.42), z=(1.2, 1.25), dx=0.2)
lab(wt('pouvoir', 'maître') - 0.1, t42 + 0.1, 'MAÎTRE DE ROME', 'triomphes en 46 av. J.-C.', y=TAG_Y)
t43 = wt('pouvoir', 'distribue') - 0.2
K(t42, t43, 'aic_53262.jpg', a=(0.35, 0.55), at=(0.5, 0.5), z=(1.02, 1.06), dx=0.2)
t44 = wt('pouvoir', 'calendrier') - 0.75
K(t43, t44, 'met_247009.jpg', a=(0.45, 0.45), at=(0.5, 0.45), z=(1.12, 1.22))
t45 = wt('pouvoir', 'Mais') - 0.2
fn(t44, t45, m_calendrier, cap='Animation sur une gravure de Claude Lorrain, 1636')
t46 = wt('pouvoir', 'En') - 0.2
K(t45, t46, 'aic_39277.jpg', a=(0.33, 0.27), at=(0.5, 0.36), z=(1.25, 1.35))
t47 = wt('pouvoir', 'Rome', 2) - 0.45
coin(t46, t47, 'aic_9934.jpg', (0.1, 0.12, 0.42, 0.85), size=980)
stamp('pouvoir', '44', '44', 'av. J.-C.', color='red', y=1520, size=170)
lab(wt('pouvoir', 'dictateur') - 0.1, t47 + 0.1, 'DICTATEUR À VIE', 'dictator perpetuo', y=300)
t48 = wt('pouvoir', 'César', 2) - 0.2
K(t47, t48, 'met_363420.jpg', a=(0.55, 0.45), at=(0.5, 0.45), z=(1.3, 1.36), dx=0.15)
lab(wt('pouvoir', 'dictature') - 0.1, t48 + 0.1, 'LA DICTATURE', 'en temps normal : six mois au plus', y=TAG_Y)
t49 = wt('pouvoir', 'Pour') - 0.2
K(t48, t49, 'met_192717.jpg', a=(0.49, 0.215), at=(0.5, 0.36), z=(2.3, 2.45))
t50 = S('ides') - 0.25
K(t49, t50, 'met_338349.jpg', a=(0.2, 0.5), at=(0.5, 0.5), z=(1.6, 1.7), dx=0.12)

# ================================================================== 8. LES IDES DE MARS
t51 = wt('ides', 'groupe') - 0.2
K(t50, t51, 'c_gerome_mort.jpg', a=(0.82, 0.45), at=(0.5, 0.45), z=(1.0, 1.06))
ov(wt('ides', '15') - 0.1, t51 + 1.2, date_stamp('15 MARS', 'an 44 av. J.-C. · les ides de mars', y=400, color='red', size=150))
t52 = wt('ides', 'Brutus') - 0.3
K(t51, t52, 'met_338349.jpg', a=(0.45, 0.5), at=(0.5, 0.5), z=(1.05, 1.12), dx=0.1)
t53 = wt('ides', 'assassine') - 0.2
coin(t52, t53, 'met_259194.jpg', (0.22, 0.22, 0.78, 0.78), size=980)
lab(wt('ides', 'Brutus') - 0.05, t53 + 0.1, 'BRUTUS', 'et Cassius, dont aucun portrait fiable n’est connu', y=1580, size=64)
t54 = wt('ides', 'Ils') - 0.2
K(t53, t54, 'met_401177.jpg', a=(0.4, 0.45), at=(0.5, 0.45), z=(1.0, 1.06))
t56 = S('auguste') - 0.2
K(t54, t56, 'c_gerome_mort.jpg', a=(0.52, 0.6), at=(0.5, 0.5), z=(1.05, 1.08), dx=-0.3, gamma=0.85)

# ================================================================== 9. D'OCTAVE À AUGUSTE
t57 = wt('auguste', 'Octave') - 0.2
K(t56, t57, 'aic_147056.jpg', a=(0.5, 0.45), at=(0.5, 0.45), z=(1.15, 1.25))
lab(wt('auguste', 'guerres') - 0.1, t57 + 0.1, 'ACTIUM', '31 av. J.-C. : Octave bat Antoine et Cléopâtre', y=TAG_Y)
t58 = wt('auguste', 'finit') - 0.2
coin(t57, t58, 'aic_133737.jpg', (0.03, 0.04, 0.5, 0.96), size=1000)
lab(wt('auguste', 'Octave') - 0.05, t58 + 0.1, 'OCTAVE', 'sur cette monnaie : Octave et le « divin Jules »', y=1580)
t59 = wt('auguste', 'En') - 0.2
coin(t58, t59, 'aic_5597.jpg', (0.02, 0.1, 0.5, 0.9), size=960)
lab(wt('auguste', 'rivaux') - 0.6, t59 + 0.1, 'MARC ANTOINE', 'son dernier rival, vaincu en 31 av. J.-C.', y=1580)
t60 = wt('auguste', 'premier') - 0.3
bust(t59, t60, 'met_248119.jpg', eye=(0.52, 0.52), chin=0.77, eyes_y=600, chin_y=1080)
stamp('auguste', '27', '27', 'av. J.-C. · Auguste', y=1520, size=150)
t61 = wt('auguste', 'La') - 0.2
fn(t60, t61, m_empire, cap=MAPCAP)
t62 = S('retenir') - 0.3
K(t61, t62, 'cleveland_1943-270.jpg', a=(0.4, 0.55), at=(0.5, 0.5), z=(1.02, 1.06), dx=0.2)

# ================================================================== 10. CE QU'IL FAUT RETENIR : fiche (jusqu'à la fin, sans sous-titres)
fn(t62, TOTAL, m_fiche, xf=0.5)
NOSUB.append((t62, TOTAL))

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

def verifier_camera():
    """V1.4 § 9.1 : pour chaque plan, le point visé ne doit pas monter ni descendre (> 30 px), ni changer de sens."""
    pb = []
    for s in shots:
        if not hasattr(s, 'anchor'):
            continue
        (fx, fy), (sx, sy), dx, crop = s.anchor
        iw, ih = dims(s.name, crop)
        pos = []
        for e in (0.0, 0.25, 0.5, 0.75, 1.0):
            z = lerp(s.z[0], s.z[1], e); cx = lerp(s.c0[0], s.c1[0], e); cy = lerp(s.c0[1], s.c1[1], e)
            a, _, c, _, ee, f = cam_affine(iw, ih, (0, 0, W, H), z, cx, cy)
            pos.append(((fx + dx * e) * iw - c) / a * 0 + ((fy * ih - f) / ee))
        ys = pos
        if max(ys) - min(ys) > 30:
            pb.append(f'{s.name} {s.t0:.1f}s : dérive verticale {max(ys) - min(ys):.0f} px')
        if abs(ys[0] - sy * H) > 60:
            pb.append(f'{s.name} {s.t0:.1f}s : point visé à {ys[0]:.0f} px au lieu de {sy * H:.0f} (bord de l’image)')
    return pb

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
    for p in verifier_camera():
        print('CAMÉRA', p)
