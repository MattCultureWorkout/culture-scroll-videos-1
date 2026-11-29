"""The film: shots, maps, graphics and overlays, timed on the voice-over."""
import json, math, os, sys
sys.path.insert(0, os.environ.get('CW_CODE', '/home/claude/atelier'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from lib import *
from engine import *
from maps import AnimMap, view_bbox, radial_mask, draw_route, marker, map_label

S, E = sstart, send
shots, ovs = [], []
NOSUB = [(wt('intro', 'Napoléon') - 0.1, E('intro') + 0.7), (wt('essentiel', 'Napoléon') - 0.1, wt('essentiel', '1769', end=True) + 0.3)]
TAG_Y = 1192

def img(t0, t1, name, **k):
    shots.append(ImgShot(t0, t1, name, **k))
def fn(t0, t1, f, credit=None, xf=XF):
    shots.append(FuncShot(t0, t1, f, credit=credit, xf=xf))
def ov(t0, t1, f):
    ovs.append(Overlay(t0, t1, f))

GEO = json.load(open(f'{CODE}/europe1812.geojson'))
EMP = [f for f in GEO['features'] if f['properties']['cls'] == 'empire']
SAT = [f for f in GEO['features'] if f['properties']['cls'] == 'sat']
RUS = [f for f in GEO['features'] if f['properties']['cls'] == 'russia']

MAPS = ['corse', 'europe', 'russie', 'elbe', 'waterloo', 'atlantique']
_maps = {}
def getmap(key):
    if key in _maps:
        return _maps[key]
    if key == 'corse':
        m = AnimMap('corse', view_bbox(5.5, 45.0, 17), px_w=4200)
    elif key == 'europe':
        m = AnimMap('europe', view_bbox(11, 47, 46), px_w=3400,
                    fills=[('sat', SAT, (172, 104, 60), 0.70, (236, 196, 128)), ('emp', EMP, (218, 168, 74), 0.90, (255, 230, 165))])
    elif key == 'russie':
        m = AnimMap('russie', view_bbox(29, 53.5, 26), px_w=3400,
                    fills=[('sat', SAT, (172, 104, 60), 0.6, (236, 196, 128)), ('emp', EMP, (218, 168, 74), 0.85, (255, 230, 165))])
    elif key == 'elbe':
        m = AnimMap('elbe', view_bbox(6.5, 45.3, 13), px_w=4200)
    elif key == 'waterloo':
        m = AnimMap('waterloo', view_bbox(4.4, 50.3, 6.5), px_w=4200, borders=True)
    elif key == 'atlantique':
        m = AnimMap('atlantique', view_bbox(-8, 18, 70), px_w=3400)
    _maps[key] = m
    return m

def to_f(img_):
    return np.asarray(img_, np.float32)

def cam_path(m, t, d, a, b):
    """Interpolate camera (lon,lat,zoom) from a to b with ease; zoom interpolated in log space."""
    e = ease_io(t / d)
    lon = lerp(a[0], b[0], e); lat = lerp(a[1], b[1], e)
    z = math.exp(lerp(math.log(a[2]), math.log(b[2]), e))
    return m.cam(lon, lat, z)

def legend(fr, items, y0=300, alpha=1.0):
    for i, (txt, col, al) in enumerate(items):
        a = alpha * al
        if a <= 0:
            continue
        y = y0 + i * 70
        x = 120
        sw = np.array(col, np.float32)
        fr[int(y - 18):int(y + 18), x:x + 54] = fr[int(y - 18):int(y + 18), x:x + 54] * (1 - a) + sw * a
        im = cached(('leg', txt), lambda: draw_text_rgba(txt, font('cinzel', 42), fill=CREAM, tracking=4, shadow=10, stroke=2, stroke_fill=(10, 8, 6)))
        paste_rgba(fr, im, x + 80 + im.width / 2 - 40, y - 4, a)

# ================================================================== 1. INTRO
t_35 = wt('intro', '35') - 0.25
img(0.0, t_35, 'gros_arcole.jpg', z=(1.22, 1.38), c0=(0.47, 0.34), c1=(0.46, 0.30), credit='Antoine-Jean Gros · Bonaparte au pont d’Arcole · 1796', xf=0.3)
t_q = wt('intro', 'Quelques') - 0.2
img(t_35, t_q, 'gerard_sacre.jpg', z=(1.3, 1.42), c0=(0.5, 0.42), c1=(0.5, 0.2), credit='François Gérard · Napoléon Ier en costume du sacre · 1805')
t_et = wt('intro', 'Et') - 0.15
img(t_q, t_et, 'meissonier_friedland.jpg', z=(1.0, 1.1), c0=(0.2, 0.55), c1=(0.72, 0.5), credit='Ernest Meissonier · 1807, Friedland · 1875')
t_h = wt('intro', 'héritage') - 0.1
img(t_et, t_h, 'arc_photo.jpg', z=(1.08, 1.22), c0=(0.5, 0.42), c1=(0.5, 0.4), credit='L’Arc de Triomphe de l’Étoile · photographie, v. 1913')
t_son = wt('intro', 'Son', 2) - 0.25
img(t_h, t_son, 'paris_panorama.jpg', z=(1.0, 1.08), c0=(0.28, 0.5), c1=(0.62, 0.5), credit='Panorama de Paris · photographie, v. 1913')
t_nap = wt('intro', 'Napoléon') - 0.12
img(t_son, t_nap, 'meissonier_1814.jpg', z=(2.3, 2.75), c0=(0.585, 0.42), c1=(0.585, 0.40), gamma=1.25, credit='Ernest Meissonier · Campagne de France, 1814 · 1864', xf=0.25)
img(t_nap, S('origines') - 0.1, 'david_cabinet.jpg', mode='color', z=(1.55, 1.75), c0=(0.49, 0.2), c1=(0.49, 0.17), credit='Jacques-Louis David · Napoléon dans son cabinet de travail · 1812', xf=0.45)
ov(t_nap + 0.05, S('origines') + 0.1, big_title(['NAPOLÉON', 'BONAPARTE'], y=1210, sizes=(124, 124)))

# ================================================================== 2. ORIGINES
def m_corse(t, sh):
    m = getmap('corse'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d * 0.9, (3.0, 46.6, 1.0), (8.6, 42.6, 2.4))
    fr = m.frame(aff)
    ta = wt('origines', 'Ajaccio') - sh.t0
    x, y = m.to_screen(aff, 8.738, 41.919)
    marker(fr, x, y, t, label='Ajaccio', side='left', alpha=ease_out((t - ta + 0.3) / 0.4))
    tc = wt('origines', 'Corse') - sh.t0
    x2, y2 = m.to_screen(aff, 9.15, 42.25)
    map_label(fr, 'CORSE', x2 + 120, y2 - 40, size=58, alpha=ease_out((t - tc + 0.2) / 0.5), tracking=16)
    xp, yp = m.to_screen(aff, 2.35, 48.86)
    a_fr = 1 - ease_io((t - 1.6) / 0.8)
    if a_fr > 0:
        map_label(fr, 'FRANCE', xp, yp + 140, size=64, alpha=a_fr * ease_out(t / 0.6), tracking=20)
    return fr
t2a = wt('origines', 'cette') - 0.3
fn(S('origines') - 0.1, t2a, m_corse, credit='Carte animée · littoraux actuels')
ov(wt('origines', '1769') - 0.05, wt('origines', '1769') + 2.4, date_stamp(1769, 'NAISSANCE', y=380))
t2b = wt('origines', 'Le') - 0.1
img(t2a, t2b, 'ajaccio_maison.jpg', layout='band', z=(1.0, 1.1), c0=(0.5, 0.55), c1=(0.5, 0.45), credit='Maison natale des Bonaparte, Ajaccio · gravure, XIXe s.')
ov(wt('origines', 'monarchie') - 0.1, t2b + 0.1, tag('ROYAUME DE FRANCE', '1769 : règne de Louis XV', y=TAG_Y - 40))
t2c = wt('origines', 'pour') - 0.05
img(t2b, t2c, 'jeune_lieutenant.jpg', layout='band', z=(1.0, 1.08), c0=(0.5, 0.35), credit='Bonaparte jeune · attribué à Jean-Baptiste Greuze')
img(t2c, S('revolution') - 0.05, 'brienne.jpg', layout='band', z=(1.02, 1.14), c0=(0.45, 0.5), c1=(0.6, 0.5), credit='Maurice Réalier-Dumas · Bonaparte à Brienne · fin XIXe s.')
ov(wt('origines', 'formation') - 0.1, E('origines') + 0.3, tag('ÉCOLE MILITAIRE DE BRIENNE', '1779 – 1784', y=TAG_Y - 40))

# ================================================================== 3. RÉVOLUTION
t3b = wt('revolution', 'La', 2) - 0.15
img(S('revolution') - 0.05, t3b, 'bal_bastille.jpg', layout='band', band=(160, 1260), z=(1.0, 1.12), c0=(0.5, 0.62), c1=(0.5, 0.45), credit='Bal sur les ruines de la Bastille, 1790 · estampe du XVIIIe s.')
ov(wt('revolution', '1789') - 0.05, wt('revolution', '1789') + 2.7, date_stamp(1789, 'RÉVOLUTION FRANÇAISE', y=400))

FLAG_COLS = [np.array([38, 62, 128.]), np.array([228, 222, 206.]), np.array([182, 36, 44.])]
def m_flag(t, sh):
    fr = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    fr += (np.array([18, 20, 26.]) * (1 - yy) + np.array([6, 6, 8.]) * yy)
    hw, hh = W // 2, H // 2
    fx0, fx1, fy0, fy1 = 150, 1010, 640, 1210
    ys, xs = np.mgrid[0:hh, 0:hw].astype(np.float32) * 2
    u = (xs - fx0) / (fx1 - fx0); v = (ys - fy0) / (fy1 - fy0)
    ph = u * 7.5 - t * 4.2 + v * 1.4
    amp = 26 * np.clip(u, 0, 1) ** 0.8
    dv = np.sin(ph) * amp / (fy1 - fy0)
    v2 = v - dv
    inside = (u >= 0) & (u <= 1) & (v2 >= 0) & (v2 <= 1)
    band = np.clip((u * 3).astype(int), 0, 2)
    col = np.zeros((hh, hw, 3), np.float32)
    for i in range(3):
        col[band == i] = FLAG_COLS[i]
    shade = 0.78 + 0.26 * np.cos(ph + 0.6)
    col = col * shade[..., None]
    # cloth weave / age
    col *= (0.94 + 0.06 * np.sin(xs * 1.7) * np.sin(ys * 1.3))[..., None]
    small = np.zeros((hh, hw, 3), np.float32)
    small[inside] = col[inside]
    m = inside.astype(np.float32)
    big = np.asarray(Image.fromarray(np.clip(small, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)
    mb = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)[..., None] / 255
    a = ease_out(t / 0.6)
    fr = fr * (1 - mb * a) + big * mb * a
    # pole
    fr[520:1700, 134:150] = np.array([92, 72, 44.]) * np.linspace(1.2, 0.5, 1180)[:, None, None]
    return fr
t3c = wt('revolution', 'Dans') - 0.15
fn(t3b, t3c, m_flag, credit='Animation · drapeau tricolore')
ov(wt('revolution', '1792') - 0.05, t3c + 0.2, date_stamp(1792, 'LA RÉPUBLIQUE', y=380))
t3d = wt('revolution', 'Ses') - 0.1
img(t3c, t3d, 'gros_arcole.jpg', z=(1.02, 1.14), c0=(0.45, 0.5), c1=(0.5, 0.36), credit='Antoine-Jean Gros · Bonaparte au pont d’Arcole · 1796')
ov(wt('revolution', 'gravit') - 0.1, t3d + 0.1, tag('GÉNÉRAL À 24 ANS', '1793 · siège de Toulon', y=TAG_Y - 40))
t3e = wt('revolution', 'rendent') - 0.1
img(t3d, t3e, 'reveil_arcole.jpg', layout='band', z=(1.05, 1.2), c0=(0.4, 0.5), c1=(0.55, 0.45), gamma=1.3, credit='La bataille d’Arcole (1796) · gravure de Réveil, v. 1830')
ov(t3d + 0.05, t3e + 0.2, tag('ITALIE · 1796', y=TAG_Y - 40))
img(t3e, S('pouvoir') - 0.05, 'reveil_pyramides.jpg', layout='band', z=(1.05, 1.2), c0=(0.5, 0.5), c1=(0.6, 0.5), gamma=1.3, credit='La bataille des Pyramides (1798) · gravure de Réveil, v. 1830')
ov(t3e + 0.1, E('revolution') + 0.4, tag('ÉGYPTE · 1798', y=TAG_Y - 40))

# ================================================================== 4. POUVOIR
t4b = wt('pouvoir', 'Il') - 0.1
img(S('pouvoir') - 0.05, t4b, 'reveil_revue_consul.jpg', layout='band', z=(1.0, 1.25), c0=(0.3, 0.55), c1=(0.6, 0.5), gamma=1.3, credit='Le Premier consul passe les troupes en revue · gravure de Réveil, v. 1830')
ov(wt('pouvoir', '1799') - 0.05, wt('pouvoir', '1799') + 3.0, date_stamp(1799, 'COUP D’ÉTAT DU 18 BRUMAIRE', y=330, sub_size=40))
t4c = wt('pouvoir', 'dirige') - 0.1
img(t4b, t4c, 'couder_consul.jpg', layout='band', z=(1.04, 1.16), c0=(0.35, 0.5), c1=(0.5, 0.45), credit='Auguste Couder · Installation du Conseil d’État, 25 décembre 1799 · 1856')
ov(wt('pouvoir', 'Premier') - 0.1, E('pouvoir') + 0.3, tag('PREMIER CONSUL', '1799 – 1804', y=TAG_Y - 40))
img(t4c, S('empereur') - 0.05, 'david_cabinet.jpg', mode='color', z=(1.35, 1.48), c0=(0.62, 0.6), c1=(0.55, 0.45), credit='Jacques-Louis David · Napoléon dans son cabinet de travail · 1812')

# ================================================================== 5. EMPEREUR
t5b = wt('empereur', 'Napoléon') - 0.15
img(S('empereur') - 0.05, t5b, 'reveil_sacre.jpg', layout='band', z=(1.0, 1.45), c0=(0.35, 0.5), c1=(0.47, 0.52), gamma=1.25, credit='D’après J.-L. David, Le Sacre de Napoléon (1805-1807) · gravure de Réveil')
ov(wt('empereur', '1804') - 0.05, wt('empereur', '1804') + 2.5, date_stamp(1804, 'EMPEREUR DES FRANÇAIS', y=330))
t5c = wt('empereur', 'Il', 2) - 0.12
img(t5b, t5c, 'gerard_sacre.jpg', z=(1.5, 1.62), c0=(0.5, 0.2), c1=(0.5, 0.18), credit='François Gérard · Napoléon Ier en costume du sacre · 1805')
t5d = wt('empereur', 'La') - 0.1
img(t5c, t5d, 'notredame_photo.jpg', layout='band', z=(1.02, 1.15), c0=(0.48, 0.45), credit='Notre-Dame de Paris · photographie, v. 1913')
ov(wt('empereur', 'Notre-Dame') - 0.1, t5d + 0.1, tag('NOTRE-DAME DE PARIS', '2 décembre 1804', y=TAG_Y - 40))

REG = [('MONARCHIE', 'jusqu’en 1792', 0), ('RÉPUBLIQUE', '1792 – 1804', 1), ('EMPIRE', '1804 – 1815', 2)]
def m_regime(t, sh):
    bg = cached('regbg', lambda: to_f(treat('gerard_sacre.jpg', 'sepia', 1400).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(14))) * 0.28)
    fr = bg.copy()
    times = [0.0, wt('empereur', 'République') - sh.t0 - 0.15, wt('empereur', "l'Empire") - sh.t0 - 0.1]
    ys = [480, 760, 1040]
    for i, (name, dates, _) in enumerate(REG):
        a = ease_out((t - times[i]) / 0.45)
        if a <= 0:
            continue
        hi = i == 2 and t > times[2]
        col_top, col_bot = (GOLD2, (178, 118, 46)) if hi else ((236, 226, 206), (150, 140, 124))
        im = cached(('reg', name, hi), lambda: gradient_text(name, font('cinzel9', 100 if i == 2 else 84), col_top, col_bot, tracking=10, glow=20 if hi else 0))
        sc = lerp(1.15, 1.0, ease_out((t - times[i]) / 0.6))
        dim = 0.55 if (i < 2 and t > times[2]) else 1.0
        paste_rgba(fr, im, W / 2, ys[i], a * dim, sc)
        im2 = cached(('regd', dates), lambda: draw_text_rgba(dates, font('corm_i', 46), fill=CREAM, shadow=8))
        paste_rgba(fr, im2, W / 2, ys[i] + 78, a * dim)
        if i < 2:
            ta = ease_out((t - times[i + 1] + 0.25) / 0.4)
            if ta > 0:
                arr = cached('arrow', lambda: draw_text_rgba('▼', font('mont', 44, 700), fill=GOLD, pad=10))
                paste_rgba(fr, arr, W / 2, ys[i] + 150, ta)
    return fr
fn(t5d, S('conquerant') - 0.05, m_regime, credit=None)

# ================================================================== 6. CONQUÉRANT
t6b = wt('conquerant', 'En') - 0.15
img(S('conquerant') - 0.05, t6b, 'reveil_alpes.jpg', layout='band', band=(150, 1270), z=(1.0, 1.12), c0=(0.5, 0.55), c1=(0.5, 0.38), gamma=1.3, credit='D’après J.-L. David, Bonaparte franchissant les Alpes (1801) · gravure de Réveil')
t6c = wt('conquerant', 'Austerlitz') - 0.05
img(t6b, t6c, 'dawant_austerlitz.jpg', layout='band', z=(1.04, 1.18), c0=(0.5, 0.5), c1=(0.55, 0.45), credit='Albert Dawant · La veille d’Austerlitz · fin XIXe s.')
ov(wt('conquerant', '1805') - 0.05, wt('conquerant', '1805') + 2.6, date_stamp(1805, 'AUSTERLITZ', y=330))
t6d = wt('conquerant', 'apogée') - 0.4
img(t6c, t6d, 'reveil_austerlitz.jpg', layout='band', z=(1.0, 1.25), c0=(0.3, 0.5), c1=(0.7, 0.5), gamma=1.3, credit='D’après François Gérard, La Bataille d’Austerlitz (1810) · gravure de Réveil')
ov(t6c + 0.1, t6d + 0.15, tag('2 DÉCEMBRE 1805', 'victoire sur l’Autriche et la Russie', y=TAG_Y - 40))

PARIS = (2.35, 48.86)
def m_europe(t, sh, static=False):
    m = getmap('europe'); d = sh.t1 - sh.t0 + sh.xf
    if static:
        aff = cam_path(m, t, d, (12, 47.5, 1.38), (12, 47.5, 1.30))
        te, ts = -10, -10
    else:
        aff = cam_path(m, t, d, (5.0, 47.5, 2.1), (12.0, 47.5, 1.38))
        te = wt('conquerant', "l'Empire") - sh.t0 - 0.2
        ts = wt('conquerant', 'États') - sh.t0 - 0.1
    xp, yp = m.to_screen(aff, *PARIS)
    masks = {'emp': radial_mask(xp, yp, ease_io((t - te) / 1.4) * 1400 + 1, 220),
             'sat': radial_mask(xp, yp, ease_io((t - ts) / 1.4) * 1700 + 1, 260)}
    fr = m.frame(aff, {'emp': 1.0 if t > te else 0, 'sat': 1.0 if t > ts else 0}, masks)
    marker(fr, xp, yp, t, label='Paris', size=40)
    for name, lon, lat in [('Rome', 12.5, 41.9), ('Madrid', -3.7, 40.4), ('Varsovie', 21.0, 52.23), ('Amsterdam', 4.9, 52.37)]:
        x, y = m.to_screen(aff, lon, lat)
        a = ease_out((t - ts - 0.6) / 0.5)
        if a > 0:
            fr[int(y) - 5:int(y) + 5, int(x) - 5:int(x) + 5] = np.array(CREAM, np.float32)
            im = cached(('city', name), lambda: draw_text_rgba(name, font('corm', 40), fill=CREAM, shadow=8, stroke=2, stroke_fill=(10, 8, 6)))
            paste_rgba(fr, im, x, y + 34, a)
    legend(fr, [('Empire français', (218, 168, 74), ease_out((t - te) / 0.5)), ('États sous son influence', (172, 104, 60), ease_out((t - ts) / 0.5))], y0=440)
    im = cached('apogee', lambda: draw_text_rgba('L’EUROPE EN 1812', font('cinzel9', 64), fill=GOLD2, tracking=8, shadow=12, stroke=2, stroke_fill=(10, 8, 6)))
    paste_rgba(fr, im, W / 2, 345, ease_out((t - 0.2) / 0.6))
    return fr
fn(t6d, S('reformes') - 0.05, m_europe, credit=None)
ov(t6d + 0.4, S('reformes'), credit_fn('Carte animée · frontières de 1812 (données Cliopatria)'))

# ================================================================== 7. RÉFORMES
t7a = wt('reformes', 'conquérant') - 0.1
img(S('reformes') - 0.05, t7a, 'meissonier_friedland.jpg', z=(1.6, 1.75), c0=(0.78, 0.55), c1=(0.72, 0.52), credit='Ernest Meissonier · 1807, Friedland · 1875')
t7b = wt('reformes', 'Il') - 0.12
img(t7a, t7b, 'david_cabinet.jpg', mode='color', z=(1.12, 1.25), c0=(0.5, 0.32), c1=(0.5, 0.28), credit='Jacques-Louis David · Napoléon dans son cabinet de travail · 1812')
t7c = wt('reformes', 'Il', 2) - 0.12
img(t7b, t7c, 'couder_consul.jpg', layout='band', z=(1.05, 1.2), c0=(0.3, 0.5), c1=(0.62, 0.5), credit='Auguste Couder · Installation du Conseil d’État · 1856')
ov(t7b + 0.2, t7c + 0.1, tag('MODERNISER LA FRANCE', 'Consulat et Empire', y=TAG_Y - 40))
t7d = wt('reformes', 'Il', 3) - 0.12
img(t7c, t7d, 'david_cabinet.jpg', mode='color', z=(1.5, 2.6), c0=(0.7, 0.52), c1=(0.86, 0.505), credit='J.-L. David, 1812 · sur le bureau, le rouleau du « Code »')
def card(title, year, y, color=GOLD2):
    def f(fr, t, dur):
        a = min(ease_out(t / 0.35), 1 - ease_io((t - (dur - 0.3)) / 0.3))
        if a <= 0:
            return
        dx = (1 - ease_out(t / 0.45)) * -80
        key = ('card', title, year)
        def mk():
            ft = font('cinzel9', 54); fy = font('cinzel9', 54)
            tw = int(ft.getlength(title)) + (int(fy.getlength(year)) + 40 if year else 0)
            im = Image.new('RGBA', (tw + 90, 104), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle([2, 2, im.width - 3, im.height - 3], radius=14, fill=(12, 10, 8, 200), outline=GOLD + (255,), width=3)
            d.text((44, 20), title, font=ft, fill=CREAM)
            if year:
                d.text((44 + int(ft.getlength(title)) + 40, 20), year, font=fy, fill=color)
            return im
        im = cached(key, mk)
        paste_rgba(fr, im, W / 2 + dx, y, a)
    return f
ov(wt('reformes', 'Code') - 0.1, t7d + 0.15, card('CODE CIVIL', '1804', 360))
ov(wt('reformes', 'famille') - 0.05, t7d + 0.15, tag('famille · propriété · contrats', None, y=470))
t7e = wt('reformes', 'Il', 4) - 0.1
img(t7d, t7e, 'rivoli_photo.jpg', layout='band', band=(560, 1260), z=(1.02, 1.16), c0=(0.4, 0.5), c1=(0.6, 0.5), credit='Rue de Rivoli, percée sous Napoléon · photographie, v. 1913')
ov(wt('reformes', 'lycées') - 0.1, t7e + 0.15, card('LYCÉES', '1802', 300))
ov(wt('reformes', 'préfets') - 0.1, t7e + 0.15, card('PRÉFETS', '1800', 410))
ov(wt('reformes', 'Banque') - 0.1, t7e + 0.15, card('BANQUE DE FRANCE', '1800', 520))
t7f = wt('reformes', 'construction') - 0.1
img(t7e, t7f, 'reveil_arc_reveil.jpg', layout='band', z=(1.05, 1.18), c0=(0.5, 0.45), gamma=1.2, credit='L’Arc de Triomphe de l’Étoile · gravure de Réveil, v. 1836')
img(t7f, S('sombre') - 0.05, 'arc_dexter.jpg', mode='color', layout='band', band=(170, 1270), z=(1.02, 1.12), c0=(0.5, 0.42), credit='Walter Dexter · L’Arc de Triomphe · 1909')
ov(t7f + 0.1, E('reformes') + 0.4, tag('ARC DE TRIOMPHE', 'commandé en 1806 · achevé en 1836', y=TAG_Y - 40))

# ================================================================== 8. FACE SOMBRE
t8a = wt('sombre', 'Son') - 0.15
img(S('sombre') - 0.05, t8a, 'david_cabinet.jpg', mode='colordark', z=(1.7, 1.55), c0=(0.49, 0.17), c1=(0.49, 0.19), credit='Jacques-Louis David · 1812 (détail)', xf=0.5)
t8b = wt('sombre', 'la', 1) - 0.1
img(t8a, t8b, 'david_aigles.jpg', mode='grey', layout='band', z=(1.04, 1.2), c0=(0.6, 0.45), credit='J.-L. David · La Distribution des aigles (1810) · d’après')
def m_press(t, sh):
    bg = cached('pressbg', lambda: to_f(treat('david_cabinet.jpg', 'grey', 1600, crop=(0.0, 0.45, 1.0, 0.85)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(10))) * 0.3)
    fr = bg.copy()
    hd = cached('presshd', lambda: draw_text_rgba('JOURNAUX POLITIQUES À PARIS', font('cinzel', 46), fill=CREAM, tracking=6, shadow=10))
    paste_rgba(fr, hd, W / 2, 470, ease_out(t / 0.3))
    steps = [(0.0, '73', '1799'), (0.55, '13', '1800'), (1.1, '4', '1811')]
    cur = [s for s in steps if t >= s[0]][-1]
    k = steps.index(cur)
    age = t - cur[0]
    num = cached(('pn', cur[1]), lambda: gradient_text(cur[1], font('cinzel9', 300), (255, 150, 130), (150, 30, 26), glow=16))
    paste_rgba(fr, num, W / 2, 760, 1.0, lerp(1.25, 1.0, ease_out(age / 0.3)))
    yr = cached(('py', cur[2]), lambda: draw_text_rgba(cur[2], font('cinzel', 64), fill=GOLD2, tracking=8, shadow=10))
    paste_rgba(fr, yr, W / 2, 990, ease_out(age / 0.2))
    if k == 2:
        ct = cached('censure', lambda: draw_text_rgba('CENSURE', font('cinzel9', 70), fill=(235, 70, 60), tracking=22, shadow=10, stroke=2, stroke_fill=(30, 6, 6)))
        paste_rgba(fr, ct, W / 2, 1110, ease_out((age - 0.1) / 0.3), lerp(1.4, 1.0, ease_out((age - 0.1) / 0.25)))
    return fr
t8c = wt('sombre', 'et') - 0.05
fn(t8b, t8c, m_press, credit=None, xf=0.25)
ov(t8b + 0.1, t8c + 0.2, credit_fn('Sources : arrêté du 17 janvier 1800 · décret de 1811'))
t8d = wt('sombre', 'victimes') - 0.1
img(t8c, t8d, 'reveil_eylau.jpg', mode='grey', layout='band', z=(1.05, 1.2), c0=(0.5, 0.55), c1=(0.45, 0.6), gamma=1.3, credit='D’après A.-J. Gros, Napoléon sur le champ de bataille d’Eylau (1808) · gravure')
t8e = wt('sombre', 'En') - 0.15
img(t8d, t8e, 'glazebrook_empereur.jpg', mode='grey', layout='band', z=(1.04, 1.16), c0=(0.45, 0.5), credit='Hugh de T. Glazebrook · « C’est l’Empereur ! » · XIXe s.')
ov(wt('sombre', 'grand') - 0.1, t8e + 0.1, tag('ENVIRON 3 MILLIONS DE SOLDATS MORTS', 'estimations · guerres de 1800 à 1815', y=TAG_Y - 40, color=(255, 150, 130)))
def m_slavery(t, sh):
    def mkbg():
        rng = np.random.default_rng(11)
        n = rng.normal(0, 1, (H // 24, W // 24)).astype(np.float32)
        n = np.asarray(Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
        return np.stack([26 + 14 * n, 20 + 11 * n, 16 + 8 * n], -1)
    fr = cached('slbg', mkbg).copy()
    lines = [('Rétablissement de l’esclavage', 'corm', 70, CREAM, 830, 0.5), ('dans les colonies françaises', 'corm', 70, CREAM, 915, 0.7),
             ('La Révolution l’avait aboli en 1794.', 'corm_i', 46, (210, 196, 176), 1040, 1.6), ('Il ne sera aboli définitivement qu’en 1848.', 'corm_i', 46, (210, 196, 176), 1100, 2.0)]
    for txt, f, sz, col, y, t0 in lines:
        a = ease_out((t - t0) / 0.6)
        if a > 0:
            im = cached(('sl', txt), lambda: draw_text_rgba(txt, font(f, sz), fill=col, shadow=10))
            paste_rgba(fr, im, W / 2, y, a)
    return fr
fn(t8e, S('chute') - 0.05, m_slavery, credit=None, xf=0.4)
ov(wt('sombre', '1802') - 0.05, E('sombre') + 0.4, date_stamp(1802, 'LOI DU 20 MAI', y=560, color='red'))

# ================================================================== 9. CHUTE
ADV = [(23.9, 54.9), (25.28, 54.69), (30.2, 55.19), (32.05, 54.78), (35.82, 55.52), (37.62, 55.75)]
RET = [(37.62, 55.75), (36.47, 55.01), (34.3, 55.21), (32.05, 54.78), (28.35, 54.33), (25.28, 54.69), (23.9, 54.9)]
def m_russie(t, sh):
    m = getmap('russie'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (28.0, 54.5, 1.25), (31.0, 55.0, 1.45))
    fr = m.frame(aff, {'sat': 1, 'emp': 1})
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    ta = wt('chute', 'lance') - sh.t0 - 0.2
    tb = wt('chute', 'Russie') - sh.t0 + 0.2
    pa = [m.to_screen(aff, *p) for p in ADV]
    draw_route(dr, pa, (t - ta) / (tb - ta), (235, 186, 92, 255), width=12)
    tr0 = wt('chute', 'Mais') - sh.t0
    pr = [m.to_screen(aff, *p) for p in RET]
    pr = [(x, y + 26) for x, y in pr]
    draw_route(dr, pr, (t - tr0) / 1.3, (170, 210, 240, 255), width=9, dash=None)
    arr = np.asarray(lay, np.float32); al = arr[..., 3:4] / 255
    fr = fr * (1 - al) + arr[..., :3] * al
    xm, ym = m.to_screen(aff, 37.62, 55.75)
    marker(fr, xm, ym, t, label='Moscou', sub='septembre 1812', side='left', alpha=ease_out((t - tb + 0.2) / 0.4))
    xn, yn = m.to_screen(aff, 23.9, 54.9)
    map_label(fr, 'NIÉMEN', xn - 30, yn - 70, size=38, alpha=ease_out((t - ta) / 0.4), tracking=8)
    xr, yr = m.to_screen(aff, 40, 57.5)
    map_label(fr, 'EMPIRE RUSSE', xr - 420, yr - 120, size=50, alpha=ease_out((t - 0.3) / 0.6), color=(196, 220, 236), tracking=12)
    return fr
t9a = wt('chute', 'notamment') - 0.15
fn(S('chute') - 0.05, t9a, m_russie, credit=None)
ov(S('chute') + 0.2, t9a, credit_fn('Carte animée · itinéraire de la Grande Armée, 1812'))
ov(wt('chute', '1812') - 0.05, wt('chute', '1812') + 2.4, date_stamp(1812, 'CAMPAGNE DE RUSSIE', y=330, color='ice'))
t9b = wt('chute', 'manque') - 0.1
img(t9a, t9b, 'vereshchagin_retraite.jpg', mode='cold', layout='band', z=(1.04, 1.18), c0=(0.45, 0.5), c1=(0.55, 0.5), credit='Vassili Verechtchaguine · La Retraite de Russie · série « 1812 »')
t9c = wt('chute', 'maladies') - 0.1
img(t9b, t9c, 'adam_retraite.jpg', mode='cold', layout='band', z=(1.05, 1.2), c0=(0.4, 0.5), c1=(0.6, 0.5), credit='Albrecht Adam · La retraite de Russie · XIXe s.')
t9d = wt('chute', 'Ses') - 0.1
img(t9c, t9d, 'berezina.jpg', mode='cold', layout='band', z=(1.05, 1.22), c0=(0.55, 0.5), credit='Le passage de la Bérézina, novembre 1812 · peinture du XIXe s.')
ov(wt('chute', 'froid') - 0.1, t9d + 0.1, tag('600 000 HOMMES AU DÉPART', 'seule une petite partie reviendra', y=TAG_Y - 40, color=ICE))
t9e = wt('chute', 'En', 2) - 0.12
img(t9d, t9e, 'meissonier_1814.jpg', mode='cold', z=(1.0, 1.1), c0=(0.35, 0.5), c1=(0.58, 0.48), credit='Ernest Meissonier · Campagne de France, 1814 · 1864')
ov(t9d + 0.2, t9e + 0.1, tag('LES ALLIÉS ENVAHISSENT LA FRANCE', '1813 – 1814', y=TAG_Y - 40, color=ICE))
t9f = wt('chute', 'exilé') - 0.1
img(t9e, t9f, 'reveil_adieux_fontainebleau.jpg', layout='band', z=(1.05, 1.2), c0=(0.5, 0.5), gamma=1.3, credit='Les Adieux de Fontainebleau, 20 avril 1814 · gravure de Réveil')
ov(wt('chute', '1814') - 0.05, t9f + 0.2, date_stamp(1814, 'ABDICATION', y=330))
ELBA = (10.25, 42.78)
def m_elbe(t, sh):
    m = getmap('elbe'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (5.0, 46.5, 1.0), (9.6, 43.2, 2.2))
    fr = m.frame(aff)
    x, y = m.to_screen(aff, *ELBA)
    marker(fr, x, y, t, label='Île d’Elbe', sub='1814 – 1815', side='left', alpha=ease_out((t - 0.4) / 0.5))
    xp, yp = m.to_screen(aff, *PARIS)
    map_label(fr, 'Paris', xp, yp + 40, size=40, alpha=1 - ease_io((t - 0.6) / 0.6), f='corm', tracking=0)
    return fr
fn(t9f, S('centjours') - 0.05, m_elbe, credit=None)

# ================================================================== 10. CENT-JOURS
t10a = wt('centjours', 'Il') - 0.12
img(S('centjours') - 0.05, t10a, 'steuben_elbe.jpg', mode='color', layout='band', z=(1.04, 1.2), c0=(0.45, 0.5), c1=(0.55, 0.42), credit='Charles de Steuben · Le Retour de l’île d’Elbe · 1818')
ROUTE = [(10.33, 42.81), (8.6, 43.1), (7.08, 43.57), (6.23, 44.09), (5.72, 45.19), (4.83, 45.76), (3.9, 47.0), (2.35, 48.86)]
def m_vol(t, sh):
    m = getmap('elbe'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d * 0.8, (8.0, 44.5, 1.5), (6.4, 46.0, 1.0))
    fr = m.frame(aff)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    tp0 = wt('centjours', "s'échappe") - sh.t0 - 0.1
    tp1 = wt('centjours', '1815') - sh.t0
    pts = [m.to_screen(aff, *p) for p in ROUTE]
    draw_route(dr, pts, (t - tp0) / (tp1 - tp0), (235, 186, 92, 255), width=11)
    arr = np.asarray(lay, np.float32); al = arr[..., 3:4] / 255
    fr = fr * (1 - al) + arr[..., :3] * al
    xe, ye = m.to_screen(aff, *ELBA)
    marker(fr, xe, ye, t, label='Île d’Elbe', side='left', size=38)
    xg, yg = m.to_screen(aff, 7.08, 43.57)
    p = (t - tp0) / (tp1 - tp0)
    map_label(fr, 'Golfe-Juan · 1er mars', xg + 40, yg + 60, size=38, alpha=ease_out((p - 0.25) / 0.1), f='corm_i', tracking=0)
    xp, yp = m.to_screen(aff, *PARIS)
    marker(fr, xp, yp, t, label='Paris', sub='20 mars 1815', side='right', alpha=ease_out((p - 0.95) / 0.1))
    return fr
t10b = wt('centjours', 'Cette') - 0.12
fn(t10a, t10b, m_vol, credit=None)
ov(t10a + 0.2, t10b, credit_fn('Carte animée · le retour de l’île d’Elbe, mars 1815'))
ov(wt('centjours', '1815') - 0.05, t10b + 0.25, date_stamp(1815, None, y=330))
t10c = wt('centjours', 'Elle') - 0.1
img(t10b, t10c, 'reveil_retour_elbe.jpg', layout='band', z=(1.04, 1.2), c0=(0.5, 0.5), c1=(0.55, 0.45), gamma=1.3, credit='Le retour de l’île d’Elbe, 1815 · gravure de Réveil, v. 1830')
ov(wt('centjours', 'Cent-Jours') - 0.15, t10c + 0.2, big_title(['LES CENT-JOURS'], y=330, sizes=(96,), shimmer=True))
ov(wt('centjours', 'Cent-Jours') + 0.3, t10c + 0.2, tag('mars – juin 1815', None, y=440))
t10d = wt('centjours', 'définitive') - 0.05
img(t10c, t10d, 'waterloo_color.jpg', mode='color', layout='band', z=(1.04, 1.2), c0=(0.4, 0.5), c1=(0.55, 0.5), credit='La bataille de Waterloo · illustration ancienne')
t10e = wt('centjours', 'dans') - 0.15
img(t10d, t10e, 'woodville_waterloo.jpg', layout='band', band=(170, 1270), z=(1.04, 1.18), c0=(0.5, 0.4), credit='Richard Caton Woodville (1856-1927) · Charge des Scots Greys à Waterloo')
WAT = (4.399, 50.715)
def m_waterloo(t, sh):
    m = getmap('waterloo'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (3.6, 49.6, 1.0), (4.4, 50.55, 1.5))
    fr = m.frame(aff)
    x, y = m.to_screen(aff, *WAT)
    marker(fr, x, y, t, label='Waterloo', sub='18 juin 1815', side='right', alpha=ease_out((t - 0.2) / 0.4))
    xb, yb = m.to_screen(aff, 4.35, 50.85)
    map_label(fr, 'Bruxelles', xb, yb - 50, size=38, f='corm', tracking=0, alpha=ease_out((t - 0.4) / 0.5))
    fr[int(yb) - 6:int(yb) + 6, int(xb) - 6:int(xb) + 6] = np.array(CREAM, np.float32)
    xl, yl = m.to_screen(aff, 4.15, 50.3)
    map_label(fr, 'BELGIQUE ACTUELLE', xl, yl + 40, size=46, tracking=12, alpha=ease_out((t - 0.5) / 0.5))
    xf_, yf_ = m.to_screen(aff, 3.2, 49.35)
    map_label(fr, 'FRANCE', xf_, yf_, size=48, tracking=14, alpha=ease_out((t - 0.5) / 0.5), color=(200, 186, 160))
    return fr
fn(t10e, S('exil') - 0.05, m_waterloo, credit=None)
ov(t10e + 0.2, S('exil'), credit_fn('Carte animée · frontières actuelles'))

# ================================================================== 11. EXIL
t11a = wt('exil', 'sur') - 0.15
img(S('exil') - 0.05, t11a, 'orchardson_bellerophon.jpg', mode='cold', z=(1.0, 1.18), c0=(0.45, 0.55), c1=(0.8, 0.55), credit='William Quiller Orchardson · Napoléon à bord du Bellerophon · 1880')
STH = (-5.72, -15.95)
VOY = [(-4.14, 50.37), (-9.5, 44), (-16, 30), (-21, 16), (-17, 2), (-10, -8), STH]
def m_atl(t, sh):
    m = getmap('atlantique'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (0, 46, 2.6), (-6, 17, 1.0))
    fr = m.frame(aff)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    pts = [m.to_screen(aff, *p) for p in VOY]
    draw_route(dr, pts, (t - 0.2) / 1.9, (230, 220, 200, 255), width=6, dash=22, head=False)
    arr = np.asarray(lay, np.float32); al = arr[..., 3:4] / 255
    fr = fr * (1 - al) + arr[..., :3] * al
    xp, yp = m.to_screen(aff, *PARIS)
    marker(fr, xp, yp, t, label='Paris', size=36)
    xs, ys = m.to_screen(aff, *STH)
    marker(fr, xs, ys, t, label='Sainte-Hélène', sub='à plus de 7 000 km de Paris', side='right', size=46, alpha=ease_out((t - 1.9) / 0.4))
    xo, yo = m.to_screen(aff, -24, 8)
    map_label(fr, 'OCÉAN ATLANTIQUE', xo, yo, size=46, tracking=14, color=(160, 196, 220), alpha=ease_out((t - 1.0) / 0.6))
    return fr
t11b = wt('exil', 'Il') - 0.12
fn(t11a, t11b, m_atl, credit=None)
ov(t11a + 0.2, t11b, credit_fn('Carte animée · littoraux actuels'))
t11c = wt('exil', "Aujourd'hui") - 0.1
img(t11b, t11c, 'delaroche_sthelene.jpg', z=(1.05, 1.22), c0=(0.47, 0.32), c1=(0.47, 0.24), credit='Paul Delaroche (1797-1856) · Napoléon à Sainte-Hélène')
ov(wt('exil', '1821') - 0.05, t11c + 0.15, date_stamp(1821, 'MORT À SAINTE-HÉLÈNE', y=330))
t11d = wt('exil', 'aux') - 0.1
img(t11c, t11d, 'invalides_photo.jpg', layout='band', z=(1.02, 1.14), c0=(0.5, 0.45), credit='L’Hôtel des Invalides · photographie, v. 1913')
img(t11d, S('heritage') - 0.05, 'tombeau_photo.jpg', z=(1.0, 1.12), c0=(0.5, 0.5), c1=(0.5, 0.6), credit='Le tombeau de Napoléon, dôme des Invalides · photographie, v. 1913')
ov(t11d + 0.1, E('exil') + 0.5, tag('TOMBEAU DE NAPOLÉON', 'Invalides · Paris · depuis 1861', y=TAG_Y - 40))

# ================================================================== 12. HÉRITAGE
t12a = wt('heritage', 'Napoléon') - 0.15
img(S('heritage') - 0.05, t12a, 'gerard_sacre.jpg', z=(1.4, 1.15), c0=(0.5, 0.2), c1=(0.5, 0.3), credit='François Gérard · Napoléon Ier en costume du sacre · 1805')
t12b = wt('heritage', "l'histoire") - 0.1
img(t12a, t12b, 'david_cabinet.jpg', mode='color', z=(1.0, 1.1), c0=(0.5, 0.45), c1=(0.5, 0.4), credit='Jacques-Louis David · Napoléon dans son cabinet de travail · 1812')
t12c = wt('heritage', 'Génie') - 0.15
img(t12b, t12c, 'gros_arcole.jpg', z=(1.15, 1.25), c0=(0.47, 0.32), credit='Antoine-Jean Gros · Bonaparte au pont d’Arcole · 1796')
def m_split(t, sh):
    L = cached('spl', lambda: treat('reveil_alpes.jpg', 'sepia', 2200, gamma=1.3))
    R = cached('spr', lambda: treat('david_aigles.jpg', 'grey', 2200))
    e = ease_io(t / (sh.t1 - sh.t0 + sh.xf))
    fl = to_f(render_cam(L, (0, 0, W // 2, H), lerp(1.0, 1.08, e), 0.5, 0.45, out_size=(W // 2, H)))
    fr_ = to_f(render_cam(R, (0, 0, W // 2, H), lerp(1.05, 1.15, e), 0.62, 0.45, out_size=(W // 2, H)))
    tr = wt('heritage', 'dirigeant') - sh.t0 - 0.15
    out = np.zeros((H, W, 3), np.float32)
    out[:, :W // 2] = fl
    ar = ease_out((t - tr) / 0.45)
    out[:, W // 2:] = fr_ * ar
    out[:, W // 2 - 3:W // 2 + 3] = np.array(GOLD, np.float32) * max(0.3, ar)
    for txt, x, a, col in [('GÉNIE', W * 0.25, ease_out(t / 0.4), GOLD2), ('MILITAIRE', W * 0.25, ease_out(t / 0.4), GOLD2),
                           ('DIRIGEANT', W * 0.75, ar, (255, 130, 120)), ('AUTORITAIRE', W * 0.75, ar, (255, 130, 120))]:
        if a <= 0:
            continue
        y = 1090 if txt in ('GÉNIE', 'DIRIGEANT') else 1150
        im = cached(('splt', txt), lambda: draw_text_rgba(txt, font('cinzel9', 52), fill=col, tracking=6, shadow=12, stroke=3, stroke_fill=(10, 8, 6)))
        if txt in ('GÉNIE', 'DIRIGEANT'):
            paste_rgba(out, halo(500, 230, 0.75), x, 1120, a)
        paste_rgba(out, im, x, y, a)
    return out
t12d = wt('heritage', 'il') - 0.12
fn(t12c, t12d, m_split, credit=None)
ov(t12c + 0.2, t12d, credit_fn('Gravure d’après David, 1801  |  J.-L. David, La Distribution des aigles, 1810'))
t12e = wt('heritage', 'profondément') - 0.1
fn(t12d, t12e, lambda t, sh: m_europe(t, sh, static=True), credit=None)
t12f = wt('heritage', 'Une') - 0.12
img(t12e, t12f, 'arc_photo.jpg', z=(1.05, 1.18), c0=(0.5, 0.4), credit='L’Arc de Triomphe de l’Étoile · photographie, v. 1913')
img(t12f, S('essentiel') - 0.05, 'paris_panorama.jpg', z=(1.05, 1.15), c0=(0.55, 0.5), c1=(0.4, 0.5), credit='Panorama de Paris · photographie, v. 1913')
base_c = wt('heritage', 'institutions') - 0.2
for i, (nm, yr) in enumerate([('CODE CIVIL', '1804'), ('PRÉFETS', '1800'), ('LYCÉES', '1802'), ('BANQUE DE FRANCE', '1800')]):
    ov(base_c + i * 0.28, E('heritage') + 0.4, card(nm, yr, 330 + i * 112))
ov(wt('heritage', 'existe') - 0.1, E('heritage') + 0.4, tag('TOUJOURS EN PLACE AUJOURD’HUI', None, y=800))

# ================================================================== 13. L'ESSENTIEL
def m_ess_bg(t, sh):
    bg = cached('essbg', lambda: to_f(treat('gerard_sacre.jpg', 'sepia', 1400).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(16))) * 0.22)
    return bg.copy()
t13a = wt('essentiel', 'Il') - 0.3
fn(S('essentiel') - 0.05, t13a, m_ess_bg, credit=None)
ov(S('essentiel'), wt('essentiel', 'Napoléon') - 0.05, big_title(['L’ESSENTIEL'], y=820, sizes=(120,)))
ov(wt('essentiel', 'Napoléon') - 0.1, t13a + 0.2, big_title(['NAPOLÉON', 'BONAPARTE', '1769 — 1821'], y=700, sizes=(116, 116, 96)))
TL = [(1769, 'Naissance', 'essentiel:1769'), (1789, 'Révolution française', 'essentiel:Révolution'), (1799, 'Prise du pouvoir', 'essentiel:pouvoir'),
      (1804, 'Empereur', 'essentiel:1804'), (1815, 'Waterloo', 'essentiel:Waterloo'), (1821, 'Mort', 'essentiel:1769')]
def y_of(yr):
    return 470 + (yr - 1769) / (1821 - 1769) * 700
def m_timeline(t, sh):
    fr = m_ess_bg(t, sh)
    a0 = ease_out(t / 0.5)
    hd = cached('tlh', lambda: gradient_text('1769 — 1821', font('cinzel9', 76), tracking=6, glow=12))
    paste_rgba(fr, hd, W / 2, 255, a0)
    sub = cached('tls', lambda: draw_text_rgba('il y a un peu plus de 200 ans', font('corm_i', 46), fill=CREAM, shadow=8))
    paste_rgba(fr, sub, W / 2, 335, a0)
    ax = 360
    prog = ease_io(t / 1.2)
    ytop, ybot = y_of(1769), y_of(1821)
    y1800 = y_of(1800)
    cur = ytop + (ybot - ytop) * prog
    # century bars
    seg1 = (int(ytop), int(min(cur, y1800)))
    if seg1[1] > seg1[0]:
        fr[seg1[0]:seg1[1], ax - 4:ax + 4] = np.array([176, 126, 60.])
    if cur > y1800:
        fr[int(y1800):int(cur), ax - 4:ax + 4] = np.array([236, 210, 150.])
    if prog > 0.55:
        ac = ease_out((prog - 0.55) / 0.3)
        for txt, yy, col in [('XVIIIe', (ytop + y1800) / 2 - 22, (196, 150, 90)), ('siècle', (ytop + y1800) / 2 + 26, (196, 150, 90)),
                             ('XIXe', (y1800 + ybot) / 2 - 22, (240, 220, 170)), ('siècle', (y1800 + ybot) / 2 + 26, (240, 220, 170))]:
            im = cached(('cent', txt, col), lambda: draw_text_rgba(txt, font('cinzel', 40), fill=col, shadow=8))
            paste_rgba(fr, im, 190, yy, ac * 0.95)
        fr[int(y1800) - 1:int(y1800) + 2, ax - 150:ax - 10] = fr[int(y1800) - 1:int(y1800) + 2, ax - 150:ax - 10] * (1 - ac) + np.array(CREAM) * ac
        im = cached('y1800', lambda: draw_text_rgba('1800', font('corm_i', 36), fill=CREAM, shadow=6))
        paste_rgba(fr, im, ax - 80, y1800 + 26, ac)
    for i, (yr, lab, key) in enumerate(TL):
        y = y_of(yr)
        a = ease_out((t - 0.15 - i * 0.18) / 0.35)
        if a <= 0:
            continue
        sc, wd = key.split(':')
        th = wt(sc, wd) - sh.t0
        hi = clamp(1 - abs(t - th - 0.4) / 0.9) if th > 0.3 else clamp(1 - abs(t - 0.9) / 1.0)
        r = 11 + 6 * hi
        yy = int(y)
        Y, X = np.ogrid[yy - 24:yy + 25, ax - 24:ax + 25]
        dm = ((X - ax) ** 2 + (Y - yy) ** 2) <= r * r
        sl = fr[yy - 24:yy + 25, ax - 24:ax + 25]
        sl[dm] = sl[dm] * (1 - a) + np.array(GOLD2 if hi > 0.2 else CREAM, np.float32) * a
        yim = cached(('tly', yr, hi > 0.2), lambda: draw_text_rgba(str(yr), font('cinzel9', 56), fill=GOLD2 if hi > 0.2 else (236, 214, 170), shadow=8))
        paste_rgba(fr, yim, ax + 40 + yim.width / 2 - 40, y - 4, a, 1 + 0.08 * hi)
        lim = cached(('tll', lab), lambda: draw_text_rgba(lab, font('corm', 50), fill=CREAM, shadow=8))
        paste_rgba(fr, lim, ax + 230 + lim.width / 2 - 40, y + 2, a)
    return fr
fn(t13a, END_CARD, m_timeline, credit=None, xf=0.6)

# ================================================================== END CARD
def m_end(t, sh):
    bg = cached('endbg', lambda: to_f(treat('david_cabinet.jpg', 'colordark', 1800).resize((W, int(W * 1597 / 960)), Image.BICUBIC).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(5))) * 0.33)
    fr = bg.copy()
    a1 = ease_out((t - 0.2) / 0.8)
    t1 = cached('end1', lambda: gradient_text('NAPOLÉON', font('cinzel9', 120), tracking=10, glow=20))
    t2 = cached('end2', lambda: gradient_text('BONAPARTE', font('cinzel9', 120), tracking=10, glow=20))
    t3 = cached('end3', lambda: draw_text_rgba('1769 — 1821', font('cinzel', 76), fill=CREAM, tracking=10, shadow=12))
    paste_rgba(fr, t1, W / 2, 700, a1, lerp(1.06, 1.0, ease_out(t / 1.4)))
    paste_rgba(fr, t2, W / 2, 840, a1, lerp(1.06, 1.0, ease_out(t / 1.4)))
    paste_rgba(fr, t3, W / 2, 975, ease_out((t - 0.6) / 0.7))
    a2 = ease_out((t - 2.0) / 0.8)
    if a2 > 0:
        lw = int(220 * a2)
        fr[1110:1113, W // 2 - lw:W // 2 + lw] = fr[1110:1113, W // 2 - lw:W // 2 + lw] * (1 - a2) + np.array(GOLD) * a2
        sig = cached('sig', lambda: draw_text_rgba('CULTURE WORKOUT', font('mont', 64, 900), fill=(255, 255, 255), shadow=12, pad=30))
        sig_t = cached('sig_t', lambda: [s for s in [sig]][0])
        paste_rgba(fr, sig, W / 2, 1190, a2, lerp(0.92, 1.0, ease_out((t - 2.0) / 0.6)))
    fade = 1 - ease_io((t - (sh.t1 - sh.t0 - 0.9)) / 0.9)
    return fr * fade
fn(END_CARD, TOTAL, m_end, credit=None, xf=0.01)

# ================================================================== post grading
def scene_weight(t, scene, ramp=0.6):
    a, b = S(scene) - 0.3, E(scene) + 0.3
    return clamp((t - a) / ramp) * clamp((b - t) / ramp)
def post(fr, t):
    w_dark = scene_weight(t, 'sombre')
    if w_dark > 0:
        lum = fr.mean(axis=2, keepdims=True)
        fr[:] = fr * (1 - 0.55 * w_dark) + lum * (0.55 * w_dark)
        fr *= 1 - 0.08 * w_dark
    w_cold = scene_weight(t, 'chute')
    if w_cold > 0:
        fr *= (1 + w_cold * np.array([-0.08, -0.02, 0.07], np.float32))
    # gentle fade in at the very start
    if t < 0.5:
        fr *= ease_out(t / 0.5)
    # flashes on big dates
    for tf in FLASHES:
        dt = t - tf
        if 0 <= dt < 0.35:
            fr += 70 * (1 - dt / 0.35) ** 2
FLASHES = [wt('revolution', '1789') - 0.03, wt('empereur', '1804') - 0.03, wt('conquerant', '1805') - 0.03,
           wt('chute', '1812') - 0.03, wt('centjours', '1815') - 0.03]

CHUNKS = [c for c in build_chunks() if not any(a <= c['s'] < b for a, b in NOSUB)]
film = Film(shots, ovs, CHUNKS, post=[post])
if __name__ == '__main__':
    print('shots', len(shots), 'overlays', len(ovs), 'total', TOTAL)
    # sanity: contiguous coverage
    ss = sorted(shots, key=lambda s: s.t0)
    for a, b in zip(ss, ss[1:]):
        if b.t0 > a.t1 + 1e-3:
            print('GAP', round(a.t1, 2), round(b.t0, 2))
        if b.t0 < a.t1 - 1e-3:
            print('OVERLAP', round(a.t1, 2), round(b.t0, 2), getattr(a, 'name', a), getattr(b, 'name', b))
