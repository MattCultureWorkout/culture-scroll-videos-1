"""La Révolution française : plans, cartes, graphiques et surimpressions calés sur la voix off."""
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
NOSUB = [(wt('intro', 'Révolution') - 0.1, E('intro') + 0.7)]
TAG_Y = 1152
BLUE_FR, WHITE_FR, RED_FR = (40, 62, 132), (232, 226, 210), (180, 38, 46)

def have(name):
    return os.path.exists(f'{SRC}/{name}')
def pick(*names):
    for n in names:
        if have(n):
            return n
    raise FileNotFoundError(names)
def img(t0, t1, name, **k):
    shots.append(ImgShot(t0, t1, name, **k))
def fn(t0, t1, f, credit=None, xf=XF):
    shots.append(FuncShot(t0, t1, f, credit=credit, xf=xf))
def ov(t0, t1, f):
    ovs.append(Overlay(t0, t1, f))
ABB = 'gravure de l’Histoire de la Révolution de J. S. C. Abbott, 1887'

# ------------------------------------------------------------------ cartes
EU = json.load(open(f'{WORK}/europe1792.geojson'))
EUF = {}
for f in EU['features']:
    EUF.setdefault(f['properties']['cls'], []).append(f)
MAPS = ['france', 'europe', 'atl']
_maps = {}
def getmap(key):
    if key in _maps:
        return _maps[key]
    if key == 'france':
        m = AnimMap('france', view_bbox(2.6, 46.6, 13), px_w=3600, borders=True)
    elif key == 'europe':
        fills = [('fr', EUF['france'], (60, 86, 160), 0.85, (200, 214, 240)), ('aut', EUF['autriche'], (186, 150, 82), 0.8, (240, 220, 170)),
                 ('pru', EUF['prusse'], (120, 120, 128), 0.85, (220, 220, 226))]
        others = [f for k in ('gb', 'espagne', 'pb', 'sardaigne', 'naples', 'russie', 'portugal', 'hre') for f in EUF.get(k, [])]
        fills.append(('oth', others, (150, 96, 70), 0.6, (220, 180, 150)))
        m = AnimMap('europe', view_bbox(9, 49, 30), px_w=3600, fills=fills)
    elif key == 'atl':
        m = AnimMap('atl', view_bbox(-35, 40, 70), px_w=3400)
    _maps[key] = m
    return m
PARIS = (2.35, 48.86); VERSAILLES = (2.13, 48.80); VARENNES = (5.0, 49.22)

def regime_panel(active, t, fr, y0=600, times=(0, 0, 0)):
    """Les trois régimes, expliqués au moment où ils apparaissent."""
    REG = [('MONARCHIE ABSOLUE', 'le roi décide seul'), ('MONARCHIE CONSTITUTIONNELLE', 'le roi règne, une Constitution limite ses pouvoirs'),
           ('RÉPUBLIQUE', 'plus de roi : le pouvoir appartient à la nation')]
    for i, (name, expl) in enumerate(REG):
        a = ease_out((t - times[i]) / 0.45)
        if a <= 0:
            continue
        hi = i == active
        y = y0 + i * 250
        col_top, col_bot = (GOLD2, (178, 118, 46)) if hi else ((214, 204, 186), (130, 122, 108))
        im = cached(('rg', name, hi), lambda: gradient_text(name, font('cinzel9', 62 if len(name) < 20 else 50), col_top, col_bot, tracking=4, glow=16 if hi else 0))
        if im.width > W - 30:
            im = cached(('rg2', name, hi), lambda: im.resize((W - 30, int(im.height * (W - 30) / im.width)), Image.LANCZOS))
        dim = 1.0 if hi else 0.55
        paste_rgba(fr, im, W / 2, y, a * dim, lerp(1.1, 1.0, ease_out((t - times[i]) / 0.6)) if hi else 1.0)
        e_im = cached(('rge', expl), lambda: draw_text_rgba(expl, font('corm_i', 42), fill=CREAM, shadow=8))
        if e_im.width > W - 40:
            e_im = cached(('rge2', expl), lambda: e_im.resize((W - 40, int(e_im.height * (W - 40) / e_im.width)), Image.LANCZOS))
        paste_rgba(fr, e_im, W / 2, y + 72, a * dim)
        if i < 2 and t > times[i + 1] - 0.2:
            arr = cached('arrow', lambda: draw_text_rgba('▼', font('mont', 40, 700), fill=GOLD, pad=10))
            paste_rgba(fr, arr, W / 2, y + 150, ease_out((t - times[i + 1] + 0.2) / 0.4))

# ================================================================== 1. INTRO
t1a = wt('intro', 'Dix') - 0.2
img(0.0, t1a, 'louis16_callet.jpg', z=(1.25, 1.4), c0=(0.48, 0.33), c1=(0.48, 0.3), credit='D’après Antoine-François Callet · Louis XVI · vers 1786')
ov(wt('intro', '1789') - 0.05, wt('intro', '1789') + 2.4, date_stamp(1789, None, y=380))
t1b = wt('intro', 'guillotiné') - 0.15
img(t1a, t1b, pick('bastille_houel.jpg', 'abbott_42.jpg'), layout='band', z=(1.03, 1.18), c0=(0.5, 0.45), c1=(0.5, 0.35),
    credit='Jean-Pierre Houël · La prise de la Bastille · 1789' if have('bastille_houel.jpg') else 'La prise de la Bastille · ' + ABB)
t1c = wt('intro', 'Napoléon') - 0.2
img(t1b, t1c, 'rapport_louis_capet.jpg', layout='band', band=(200, 1300), z=(1.0, 1.15), c0=(0.5, 0.25), c1=(0.5, 0.35), credit='Rapport sur l’inhumation de « Louis Capet », janvier 1793 · document d’archives')
t1d = wt('intro', 'Entre') - 0.2
img(t1c, t1d, 'david_bonaparte.jpg', z=(1.45, 1.6), c0=(0.52, 0.3), c1=(0.52, 0.27), credit='Jacques-Louis David · Bonaparte (inachevé) · 1797-1798')
t1e = wt('intro', 'Révolution') - 0.15
img(t1d, t1e, 'abbott_26.jpg', layout='band', z=(1.03, 1.15), c0=(0.45, 0.5), c1=(0.55, 0.5), credit='La fête de la Fédération, 14 juillet 1790 · ' + ABB)
if have('ddhc.jpg'):
    img(t1e, S('ancien') - 0.1, 'ddhc.jpg', mode='color', z=(1.2, 1.32), c0=(0.5, 0.42), credit='Jean-Jacques-François Le Barbier · Déclaration des droits de l’homme et du citoyen · 1789', xf=0.45)
else:
    fn(t1e, S('ancien') - 0.1, flag_shot([BLUE_FR, WHITE_FR, RED_FR]), credit='Animation · drapeau tricolore', xf=0.45)
ov(t1e + 0.05, S('ancien') + 0.1, big_title(['LA RÉVOLUTION', 'FRANÇAISE'], y=420, sizes=(104, 104)))
ov(t1e + 0.5, S('ancien') + 0.1, tag('1789 — 1799', None, y=650))

# ================================================================== 2. ANCIEN RÉGIME
t2a = wt('ancien', 'La', 3) - 0.2   # « La société »
img(S('ancien') - 0.1, t2a, pick('versailles.jpg', 'buste_louis16.jpg'), mode='color' if have('versailles.jpg') else 'sepia', layout='band',
    band=None if have('versailles.jpg') else (160, 1300), z=(1.02, 1.15), c0=(0.45, 0.5) if have('versailles.jpg') else (0.5, 0.3),
    credit='Le château de Versailles' if have('versailles.jpg') else 'Louis XVI · buste conservé à Versailles')
ov(wt('ancien', 'monarchie') - 0.15, t2a + 0.1, card('MONARCHIE ABSOLUE', None, 360))
ov(wt('ancien', 'absolue') + 0.2, t2a + 0.1, tag('le roi concentre l’essentiel du pouvoir', None, y=470, color=CREAM))
ov(wt('ancien', 'Louis') - 0.1, t2a + 0.1, tag('LOUIS XVI', 'roi de 1774 à 1792', y=TAG_Y))
ORD_X = [0.2, 0.5, 0.8]
def m_orders(t, sh):
    src = cached('ord', lambda: treat('abbott_05.jpg', 'sepia', 1800, crop=(0, 0, 1, 0.92)))
    e = ease_io(t / (sh.t1 - sh.t0 + sh.xf))
    fr = blur_bg('abbott_05.jpg', 'sepia', 0.3, 16).copy()
    band = to_f(render_cam(src, (0, 300, W, 1000), lerp(1.0, 1.05, e), 0.5, 0.5, out_size=(W, H)))
    m = band_mask(300, 1300, 120)
    fr = fr * (1 - m) + band * m
    for i, (lab, wd, col) in enumerate([('CLERGÉ', 'clergé', CREAM), ('NOBLESSE', 'noblesse', CREAM), ('TIERS ÉTAT', 'tiers', GOLD2)]):
        ti = wt('ancien', wd) - sh.t0 - 0.1
        a = ease_out((t - ti) / 0.4)
        if a > 0:
            im = cached(('ordl', lab), lambda: draw_text_rgba(lab, font('cinzel9', 44), fill=col, tracking=4, shadow=12, stroke=3, stroke_fill=(10, 8, 6)))
            paste_rgba(fr, halo(im.width + 30, 120, 0.7), W * ORD_X[i], 1180, a)
            paste_rgba(fr, im, W * ORD_X[i], 1180, a, lerp(1.2, 1.0, ease_out((t - ti) / 0.4)))
    im = cached('3o', lambda: gradient_text('TROIS ORDRES', font('cinzel9', 72), tracking=8, glow=12))
    paste_rgba(fr, im, W / 2, 300, ease_out((t - 0.2) / 0.5))
    return fr
t2b = wt('ancien', 'Les') - 0.2   # « Les deux premiers »
fn(t2a, t2b, m_orders, credit=None)
ov(t2a + 0.2, t2b, credit_fn('Les trois ordres · ' + ABB))
def m_98(t, sh):
    fr = blur_bg(pick('caricature_tiers.jpg', 'abbott_05.jpg'), 'sepia', 0.22, 18).copy()
    tp = wt('ancien', 'privilèges') - sh.t0 - 0.3
    tt = wt('ancien', 'tiers', 2) - sh.t0 - 0.2
    ti = wt('ancien', 'impôts') - sh.t0 - 0.3
    cols, rows, cs = 10, 10, 56
    x0, y0 = (W - cols * cs) / 2 + cs / 2, 500
    for k in range(100):
        r, c = divmod(k, cols)
        x, y = x0 + c * cs, y0 + r * cs
        priv = k < 2
        if priv:
            a = ease_out((t - 0.1) / 0.4); col = np.array(GOLD2, np.float32) if t > tp else np.array([180, 170, 150.])
        else:
            a = ease_out((t - tt - (k - 2) * 0.012) / 0.3); col = np.array([120, 160, 220.])
            if a <= 0:
                a = 0.25 * ease_out((t - 0.1) / 0.4); col = np.array([90, 84, 76.])
        rr = 20
        yy, xx = int(y), int(x)
        Y, X = np.ogrid[yy - rr:yy + rr + 1, xx - rr:xx + rr + 1]
        dm = ((X - xx) ** 2 + (Y - yy) ** 2) <= (rr - 2) ** 2
        sl = fr[yy - rr:yy + rr + 1, xx - rr:xx + rr + 1]
        sl[dm] = sl[dm] * (1 - a) + col * a
    im = cached('100h', lambda: draw_text_rgba('LA POPULATION EN 100 PERSONNES', font('cinzel', 44), fill=CREAM, tracking=4, shadow=10))
    paste_rgba(fr, im, W / 2, 420, ease_out(t / 0.4))
    if t > tp:
        im = cached('priv', lambda: draw_text_rgba('2 privilégiés : clergé et noblesse', font('corm_i', 46), fill=GOLD2, shadow=10, stroke=1, stroke_fill=(10, 8, 6)))
        paste_rgba(fr, im, W / 2, 1150, ease_out((t - tp) / 0.4) * (1 - ease_io((t - tt) / 0.4)))
    if t > tt:
        im = cached('98', lambda: gradient_text('98 %', font('cinzel9', 120), (190, 220, 255), (90, 130, 200), glow=16))
        paste_rgba(fr, im, W / 2, 1125, ease_out((t - tt) / 0.4), lerp(1.3, 1.0, ease_out((t - tt) / 0.5)))
        im2 = cached('98b', lambda: draw_text_rgba('TIERS ÉTAT', font('cinzel9', 50), fill=(200, 222, 255), tracking=8, shadow=10))
        paste_rgba(fr, im2, W / 2, 1230, ease_out((t - tt - 0.2) / 0.4) * (1 - ease_io((t - ti) / 0.3)))
    if t > ti:
        im = cached('imp', lambda: draw_text_rgba('le tiers état paie l’essentiel des impôts', font('corm_i', 46), fill=CREAM, shadow=10))
        paste_rgba(fr, im, W / 2, 1230, ease_out((t - ti) / 0.4))
    return fr
if have('caricature_tiers.jpg'):
    t2c = wt('ancien', 'tiers', 2) - 0.3
    img(t2b, t2c, 'caricature_tiers.jpg', mode='color', layout='band', z=(1.02, 1.12), c0=(0.5, 0.5), credit='« A faut espérer q’eu s’jeu là finira bentôt » · caricature, 1789')
    fn(t2c, S('crise') - 0.1, m_98, credit=None)
else:
    fn(t2b, S('crise') - 0.1, m_98, credit='Animation · ordre de grandeur, d’après les historiens')

# ================================================================== 3. CRISE
def m_amerique(t, sh):
    m = getmap('atl'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (-20, 44, 1.25), (-35, 40, 1.0))
    fr = m.frame(aff)
    pts = [m.to_screen(aff, *p) for p in [(-4.5, 48.4), (-20, 45), (-45, 40), (-76.5, 37.2)]]
    fr = overlay_routes(fr, lambda dr: draw_route(dr, pts, ease_io((t - 0.4) / 1.6), (235, 186, 92, 255), width=10))
    x, y = m.to_screen(aff, 2.35, 48.86); marker(fr, x, y, t, label='France', side='left', size=40)
    x, y = m.to_screen(aff, -76.5, 37.2); marker(fr, x, y, t, label='Yorktown', sub='victoire de 1781', side='right', size=36, alpha=ease_out((t - 1.9) / 0.4))
    x, y = m.to_screen(aff, -92, 43); map_label(fr, 'ÉTATS-UNIS', x + 60, y - 120, size=46, tracking=10, alpha=ease_out((t - 1.2) / 0.5))
    im = cached('aid', lambda: draw_text_rgba('La France soutient les Américains · 1778 – 1783', font('corm_i', 44), fill=GOLD2, shadow=10, stroke=1, stroke_fill=(10, 8, 6)))
    paste_rgba(fr, im, W / 2, 1190, ease_out((t - 0.8) / 0.5))
    return fr
t3a = wt('crise', 'Les') - 0.2
if have('yorktown.jpg'):
    img(S('crise') - 0.1, t3a, 'yorktown.jpg', mode='color', layout='band', z=(1.02, 1.15), c0=(0.45, 0.5), credit='John Trumbull · La reddition de Yorktown (1781) · 1820')
else:
    fn(S('crise') - 0.1, t3a, m_amerique, credit='Carte animée · littoraux actuels')
t3b = wt('crise', 'En') - 0.2
img(t3a, t3b, 'abbott_15.jpg', layout='band', z=(1.03, 1.15), c0=(0.5, 0.5), credit='Dons patriotiques pour renflouer le Trésor, 1789 · ' + ABB)
t3c = wt('crise', 'La', 2) - 0.15   # « La colère »
img(t3b, t3c, 'abbott_12.jpg', layout='band', z=(1.04, 1.18), c0=(0.45, 0.5), c1=(0.55, 0.45), credit='Colère contre les marchands de grain · ' + ABB)
img(t3c, S('lumieres') - 0.1, 'abbott_04.jpg', layout='band', z=(1.05, 1.15), c0=(0.5, 0.5), credit='Émeute au faubourg Saint-Antoine, 1789 · ' + ABB)
CHAIN = [('DETTE DE L’ÉTAT', 'endetté', 330), ('RÉFORMES BLOQUÉES', 'échouent', 445), ('PAIN TROP CHER', 'pain', 560), ('COLÈRE', 'colère', 675)]
for i, (lab, wd, y) in enumerate(CHAIN):
    ov(wt('crise', wd) - 0.15, E('crise') + 0.35, card(lab, None, y, size=46))
ov(wt('crise', '1788') - 0.05, wt('crise', '1788') + 2.0, date_stamp(1788, None, y=1000, size=130))

# ================================================================== 4. LUMIÈRES
t4a = wt('lumieres', 'Montesquieu') - 0.2
img(S('lumieres') - 0.1, t4a, 'triomphe_voltaire.jpg', layout='band', z=(1.03, 1.16), c0=(0.4, 0.5), c1=(0.6, 0.5), credit='Le triomphe de Voltaire · estampe de 1791')
ov(wt('lumieres', 'Lumières') - 0.2, t4a + 0.15, big_title(['LES LUMIÈRES'], y=380, sizes=(100,)))
ov(wt('lumieres', 'Lumières') + 0.3, t4a + 0.15, tag('philosophes du XVIIIe siècle', None, y=500))
t4b = wt('lumieres', 'Voltaire') - 0.15
img(t4a, t4b, pick('montesquieu.jpg', 'esprit_des_lois.jpg'), layout='band', band=(220, 1290), z=(1.0, 1.1), c0=(0.5, 0.35),
    credit='Montesquieu · portrait anonyme, XVIIIe s.' if have('montesquieu.jpg') else 'De l’esprit des lois (1748) · page d’une édition du XIXe s.')
ov(t4a + 0.1, t4b + 0.1, tag('MONTESQUIEU', 'la séparation des pouvoirs', y=TAG_Y))
t4c = wt('lumieres', 'Rousseau') - 0.15
img(t4b, t4c, 'voltaire_houdon.jpg', z=(1.15, 1.3), c0=(0.48, 0.3), c1=(0.48, 0.25), credit='Jean-Antoine Houdon · Voltaire assis · 1781')
ov(t4b + 0.1, t4c + 0.1, tag('VOLTAIRE', 'la liberté de pensée et la tolérance', y=TAG_Y))
t4d = wt('lumieres', 'En') - 0.2
img(t4c, t4d, 'rousseau.jpg', layout='band', band=(200, 1300), z=(1.0, 1.1), c0=(0.5, 0.35), credit='Jean-Jacques Rousseau · gravure d’après Maurice Quentin de La Tour')
ov(t4c + 0.1, t4d + 0.1, tag('ROUSSEAU', 'la souveraineté du peuple', y=TAG_Y))
if have('declaration_independance.jpg'):
    img(t4d, S('etats') - 0.1, 'declaration_independance.jpg', mode='color', layout='band', z=(1.02, 1.15), c0=(0.45, 0.5), credit='John Trumbull · La Déclaration d’indépendance (1776) · 1819')
else:
    def m_1776(t, sh):
        fr = blur_bg('triomphe_voltaire.jpg', 'sepia', 0.22, 18).copy()
        text_lines(fr, t, [('4 JUILLET 1776', 'cinzel9', 76, GOLD2, 760, 0.2), ('Les treize colonies américaines', 'corm', 58, CREAM, 880, 0.5),
                           ('proclament leur', 'corm', 58, CREAM, 950, 0.6), ('INDÉPENDANCE', 'cinzel9', 84, CREAM, 1060, 0.9)])
        return fr
    fn(t4d, S('etats') - 0.1, m_1776, credit=None)
ov(wt('lumieres', '1776') - 0.05, wt('lumieres', '1776') + 2.2, date_stamp(1776, 'INDÉPENDANCE AMÉRICAINE', y=360, sub_size=40))

# ================================================================== 5. ÉTATS GÉNÉRAUX
t5a = wt('etats', 'Mais') - 0.2
img(S('etats') - 0.1, t5a, pick('etats_generaux.jpg', 'abbott_05.jpg'), mode='color' if have('etats_generaux.jpg') else 'sepia', layout='band', z=(1.02, 1.15), c0=(0.45, 0.5), c1=(0.55, 0.5),
    credit='Ouverture des États généraux à Versailles, 5 mai 1789' if have('etats_generaux.jpg') else 'Les trois ordres · ' + ABB)
ov(wt('etats', 'États') - 0.15, t5a + 0.1, tag('5 MAI 1789 · ÉTATS GÉNÉRAUX', 'Versailles', y=TAG_Y))
def m_vote(t, sh):
    fr = blur_bg('abbott_05.jpg', 'sepia', 0.2, 18).copy()
    tm = wt('etats', 'minorité') - sh.t0 - 0.3
    tj = wt('etats', 'majorité') - sh.t0 - 0.3
    blocks = [('CLERGÉ', 220, (214, 196, 160), 1), ('NOBLESSE', 540, (214, 196, 160), 1), ('TIERS ÉTAT', 860, (150, 186, 236), 1)]
    hd = cached('vh', lambda: draw_text_rgba('UN ORDRE = UNE VOIX', font('cinzel9', 60), fill=GOLD2, tracking=6, shadow=12))
    paste_rgba(fr, hd, W / 2, 380, ease_out(t / 0.4))
    for i, (nm, x, col, v) in enumerate(blocks):
        a = ease_out((t - 0.2 - i * 0.25) / 0.4)
        if a <= 0:
            continue
        im = cached(('vb', nm), lambda: draw_text_rgba(nm, font('cinzel9', 42), fill=col, tracking=3, shadow=10))
        paste_rgba(fr, im, x, 640, a)
        vv = cached(('vv', i), lambda: gradient_text('1', font('cinzel9', 160), glow=12))
        paste_rgba(fr, vv, x, 800, a)
        lab = cached('voix', lambda: draw_text_rgba('voix', font('corm_i', 44), fill=CREAM, shadow=8))
        paste_rgba(fr, lab, x, 900, a)
    if t > tm:
        a = ease_out((t - tm) / 0.4)
        im = cached('2c1', lambda: gradient_text('2 CONTRE 1', font('cinzel9', 96), (255, 150, 130), (150, 30, 26), glow=12))
        paste_rgba(fr, im, W / 2, 1070, a, lerp(1.25, 1.0, a))
    if t > tj:
        im = cached('mj', lambda: draw_text_rgba('alors que le tiers état représente 98 % de la population', font('corm_i', 42), fill=CREAM, shadow=10))
        paste_rgba(fr, im, W / 2, 1185, ease_out((t - tj) / 0.4))
    return fr
t5b = wt('etats', '17') - 0.35
fn(t5a, t5b, m_vote, credit=None)
def m_sov(t, sh):
    fr = blur_bg('abbott_06.jpg', 'sepia', 0.24, 14).copy()
    a1 = ease_out(t / 0.4)
    tn = wt('etats', 'nation') - sh.t0 - 0.4
    r = cached('sroi', lambda: draw_text_rgba('LE ROI', font('cinzel9', 96), fill=(214, 204, 186), tracking=10, shadow=12))
    n = cached('snat', lambda: gradient_text('LA NATION', font('cinzel9', 110), tracking=10, glow=18))
    paste_rgba(fr, r, W / 2, 620, a1 * lerp(1.0, 0.45, ease_io((t - tn) / 0.8)))
    arr = cached('sarr', lambda: draw_text_rgba('▼', font('mont', 70, 700), fill=GOLD, pad=10))
    paste_rgba(fr, arr, W / 2, 800, ease_out((t - tn + 0.6) / 0.4))
    paste_rgba(fr, n, W / 2, 980, ease_out((t - tn) / 0.5), lerp(1.15, 1.0, ease_out((t - tn) / 0.7)))
    s = cached('ssub', lambda: draw_text_rgba('la souveraineté change de camp', font('corm_i', 48), fill=CREAM, shadow=10))
    paste_rgba(fr, s, W / 2, 380, a1)
    return fr
t5c = wt('etats', '20') - 0.35
fn(t5b, t5c, m_sov, credit=None)
ov(t5b + 0.1, t5c + 0.1, tag('17 JUIN 1789', 'le tiers état se proclame Assemblée nationale', y=TAG_Y))
img(t5c, S('bastille') - 0.1, pick('jeu_de_paume.jpg', 'abbott_06.jpg'), mode='color' if have('jeu_de_paume.jpg') else 'sepia', layout='band', z=(1.02, 1.18), c0=(0.5, 0.45), c1=(0.5, 0.4),
    credit='Jacques-Louis David · Le Serment du Jeu de paume (esquisse) · 1791' if have('jeu_de_paume.jpg') else 'Les députés trouvent la salle fermée, 20 juin 1789 · ' + ABB)
ov(wt('etats', 'serment') - 0.15, wt('etats', 'Constitution') - 0.2, tag('20 JUIN 1789', 'le serment du Jeu de paume', y=TAG_Y))
ov(wt('etats', 'Constitution') - 0.15, E('etats') + 0.4, card('CONSTITUTION', None, 360))
ov(wt('etats', "c'est-à-dire") - 0.1, E('etats') + 0.4, tag('les règles qui organisent le pouvoir', None, y=470, color=CREAM))

# ================================================================== 6. BASTILLE
t6a = wt('bastille', '14') - 0.4
img(S('bastille') - 0.1, t6a, 'abbott_07.jpg', layout='band', z=(1.03, 1.16), c0=(0.45, 0.5), c1=(0.55, 0.5), credit='Camille Desmoulins au Palais-Royal, 12 juillet 1789 · ' + ABB)
t6b = wt('bastille', 'Le', 2) - 0.2   # « Le peuple parisien »
img(t6a, t6b, pick('bastille_houel.jpg', 'abbott_42.jpg'), mode='color' if have('bastille_houel.jpg') else 'sepia', layout='band', band=(160, 1300), z=(1.02, 1.2), c0=(0.5, 0.45), c1=(0.5, 0.35),
    credit='Jean-Pierre Houël · La prise de la Bastille · 1789' if have('bastille_houel.jpg') else 'La prise de la Bastille · ' + ABB)
ov(wt('bastille', '14') - 0.05, wt('bastille', '1789') + 2.6, big_title(['14 JUILLET 1789'], y=360, sizes=(100,)))
ov(wt('bastille', 'prison') - 0.1, t6b + 0.1, tag('LA BASTILLE', 'prison, symbole du pouvoir arbitraire du roi', y=TAG_Y))
t6c = wt('bastille', 'Dans') - 0.2
img(t6b, t6c, 'abbott_08.jpg', layout='band', z=(1.03, 1.16), c0=(0.45, 0.5), c1=(0.55, 0.5), credit='Le peuple s’arme aux Invalides, 14 juillet 1789 · ' + ABB)
def m_peur(t, sh):
    m = getmap('france'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (2.6, 46.8, 1.15), (2.6, 46.6, 1.05))
    fr = m.frame(aff)
    rng = np.random.default_rng(3)
    pts = [(-0.5 + rng.random() * 7, 43.6 + rng.random() * 5.2) for _ in range(26)]
    for i, (lo, la) in enumerate(pts):
        x, y = m.to_screen(aff, lo, la)
        a = ease_out((t - 0.2 - i * 0.05) / 0.3)
        if a > 0:
            paste_rgba(fr, halo(90, 90, 0.9), x, y, a * (0.6 + 0.4 * math.sin(t * 6 + i)))
            fr[int(y) - 5:int(y) + 5, int(x) - 5:int(x) + 5] = np.array([255, 140, 90.])
    x, y = m.to_screen(aff, *PARIS); marker(fr, x, y, t, label='Paris', side='right', size=38)
    im = cached('peur', lambda: draw_text_rgba('LA « GRANDE PEUR »', font('cinzel9', 60), fill=(255, 190, 150), tracking=6, shadow=12, stroke=2, stroke_fill=(10, 8, 6)))
    paste_rgba(fr, im, W / 2, 340, ease_out((t - 0.3) / 0.5))
    im2 = cached('peur2', lambda: draw_text_rgba('révoltes paysannes · juillet – août 1789', font('corm_i', 44), fill=CREAM, shadow=10, stroke=1, stroke_fill=(10, 8, 6)))
    paste_rgba(fr, im2, W / 2, 425, ease_out((t - 0.5) / 0.5))
    return fr
t6d = wt('bastille', "Aujourd'hui") - 0.2
fn(t6c, t6d, m_peur, credit='Carte animée · révoltes figurées, emplacements indicatifs')
if have('fete_nationale.jpg'):
    img(t6d, S('aout') - 0.1, 'fete_nationale.jpg', mode='color', layout='band', z=(1.02, 1.12), c0=(0.5, 0.5), credit=FETE_CREDIT)
else:
    fn(t6d, S('aout') - 0.1, flag_shot([BLUE_FR, WHITE_FR, RED_FR]), credit='Animation · drapeau tricolore')
ov(wt('bastille', 'fête') - 0.3, E('bastille') + 0.4, tag('14 JUILLET · FÊTE NATIONALE', 'depuis 1880', y=TAG_Y))

# ================================================================== 7. AOÛT 1789
def m_4aout(t, sh):
    fr = blur_bg('abbott_05.jpg', 'sepia', 0.22, 14).copy()
    text_lines(fr, t, [('NUIT DU 4 AOÛT 1789', 'cinzel9', 64, GOLD2, 640, 0.0), ('L’Assemblée vote', 'corm', 60, CREAM, 780, 0.3), ('l’abolition des', 'corm', 60, CREAM, 850, 0.4)])
    tp = wt('aout', 'privilèges') - sh.t0 - 0.3
    im = cached('privs', lambda: draw_text_rgba('PRIVILÈGES', font('cinzel9', 110), fill=CREAM, tracking=10, shadow=12))
    a = ease_out((t - tp) / 0.4)
    paste_rgba(fr, im, W / 2, 990, a)
    if t > tp + 0.4:
        ww = int((im.width - 100) * ease_out((t - tp - 0.4) / 0.4))
        fr[985:995, W // 2 - ww // 2:W // 2 + ww // 2] = np.array([230, 70, 60.])
    return fr
t7a = wt('aout', '26') - 0.35
fn(S('aout') - 0.1, t7a, m_4aout, credit=None)
def m_art1(t, sh):
    if have('ddhc.jpg'):
        fr = blur_bg('ddhc.jpg', 'sepia', 0.3, 6).copy()
    else:
        fr = noise_bg(21, (60, 50, 36)).copy() * 1.4
    text_lines(fr, t, [('DÉCLARATION DES DROITS', 'cinzel9', 54, GOLD2, 360, 0.0), ('DE L’HOMME ET DU CITOYEN', 'cinzel9', 54, GOLD2, 430, 0.1),
                       ('26 août 1789', 'corm_i', 50, CREAM, 510, 0.3),
                       ('Article premier', 'corm_i', 50, (226, 210, 184), 700, 1.0),
                       ('« Les hommes naissent', 'corm', 74, CREAM, 800, 1.3), ('et demeurent libres', 'corm', 74, CREAM, 890, 1.6),
                       ('et égaux en droits. »', 'corm', 74, CREAM, 980, 1.9)])
    for i, (w_, x) in enumerate([('LIBERTÉ', 0.22), ('ÉGALITÉ', 0.5), ('NATION', 0.78)]):
        tk = wt('aout', ['liberté', 'égalité', 'nation'][i]) - sh.t0 - 0.15
        a = ease_out((t - tk) / 0.4)
        if a > 0:
            im = cached(('lw', w_), lambda: draw_text_rgba(w_, font('cinzel9', 46), fill=GOLD2, tracking=4, shadow=10))
            paste_rgba(fr, im, W * x, 1110, a)
    return fr
t7b = wt('aout', 'octobre') - 0.4
fn(t7a, t7b, m_art1, credit='Article 1er de la Déclaration · texte du 26 août 1789')
t7c = wt('aout', 'Mais') - 0.2
img(t7b, t7c, 'abbott_17.jpg', layout='band', z=(1.03, 1.18), c0=(0.45, 0.5), c1=(0.55, 0.45), credit='La marche des femmes sur Versailles, octobre 1789 · ' + ABB)
ov(wt('aout', 'marche') - 0.1, t7c + 0.1, tag('5 – 6 OCTOBRE 1789', 'le roi doit quitter Versailles pour Paris', y=TAG_Y))
img(t7c, S('chute') - 0.1, 'louis16_callet.jpg', z=(1.5, 1.62), c0=(0.48, 0.28), c1=(0.48, 0.25), credit='D’après A.-F. Callet · Louis XVI')
ov(t7c + 0.2, E('aout') + 0.45, tag('LOUIS XVI EST TOUJOURS ROI', None, y=TAG_Y))

# ================================================================== 8. CHUTE DE LA MONARCHIE
t8a = wt('chute', 'La') - 0.2   # « La confiance »
def m_varennes(t, sh):
    m = getmap('france'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (3.6, 48.9, 2.6), (3.7, 49.0, 3.0))
    fr = m.frame(aff)
    R = [PARIS, (3.07, 48.95), (3.4, 49.05), (4.36, 48.96), (4.9, 49.09), VARENNES]
    pts = [m.to_screen(aff, *p) for p in R]
    p = ease_io((t - 0.3) / (wt('chute', 'arrêté') - sh.t0 - 0.3))
    fr = overlay_routes(fr, lambda dr: draw_route(dr, pts, p, (235, 186, 92, 255), width=10))
    x, y = m.to_screen(aff, *PARIS); marker(fr, x, y, t, label='Paris', sub='nuit du 20 au 21 juin', side='left', size=40)
    x, y = m.to_screen(aff, *VARENNES); marker(fr, x, y, t, label='Varennes', sub='arrêté le 21 juin 1791', side='left', size=42, color=(255, 140, 120), alpha=ease_out((p - 0.95) / 0.05))
    return fr
fn(S('chute') - 0.1, t8a, m_varennes, credit='Carte animée · la fuite à Varennes, juin 1791')
ov(wt('chute', '1791') - 0.05, wt('chute', '1791') + 2.0, date_stamp(1791, 'JUIN', y=340, size=170))
t8b = wt('chute', 'En', 2) - 0.2  # « En septembre »
img(t8a, t8b, 'abbott_33.jpg', layout='band', z=(1.03, 1.16), c0=(0.45, 0.5), c1=(0.55, 0.5), credit='Le retour de la famille royale à Paris, juin 1791 · ' + ABB)
t8c = wt('chute', '1792') - 0.4
fn(t8b, t8c, lambda t, sh: (lambda fr: (regime_panel(1, t, fr, times=(0.0, wt('chute', 'monarchie') - sh.t0 - 0.2, 99)), fr)[1])(blur_bg('abbott_36.jpg', 'sepia', 0.22, 14).copy()), credit=None)
def m_guerre(t, sh):
    m = getmap('europe'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (8, 49.5, 1.35), (9, 49.5, 1.2))
    ta = wt('chute', "l'Autriche") - sh.t0 - 0.2
    tp = wt('chute', 'Prusse') - sh.t0 - 0.2
    fr = m.frame(aff, {'fr': 1.0, 'oth': 0.5, 'aut': ease_out((t - ta) / 0.4), 'pru': ease_out((t - tp) / 0.4)})
    x, y = m.to_screen(aff, 2.4, 47.0); map_label(fr, 'FRANCE', x, y, size=56, tracking=12)
    x, y = m.to_screen(aff, 15.5, 47.8); map_label(fr, 'AUTRICHE', x, y, size=46, tracking=10, alpha=ease_out((t - ta) / 0.4))
    x, y = m.to_screen(aff, 13.5, 52.6); map_label(fr, 'PRUSSE', x, y, size=46, tracking=10, alpha=ease_out((t - tp) / 0.4))
    def dr(d_):
        for (a0, a1, tt) in [((14.0, 48.5), (6.5, 49.6), ta), ((12.5, 52.3), (5.8, 50.1), tp)]:
            P = [m.to_screen(aff, *a0), m.to_screen(aff, *a1)]
            draw_route(d_, P, ease_io((t - tt - 0.2) / 0.8), (255, 120, 100, 255), width=11)
    fr = overlay_routes(fr, dr)
    return fr
t8d = wt('chute', 'Soupçonné') - 0.2
fn(t8c, t8d, m_guerre, credit='Carte animée · frontières de 1792 d’après Cliopatria')
ov(wt('chute', '1792') - 0.05, wt('chute', '1792') + 2.4, date_stamp(1792, 'LA GUERRE', y=340))
t8e = wt('chute', '21') - 0.35
img(t8d, t8e, 'combat_tuileries.jpg', layout='band', z=(1.03, 1.18), c0=(0.45, 0.5), c1=(0.55, 0.5), credit='Combats aux Tuileries, 10 août 1792 · estampe d’époque')
ov(wt('chute', 'renversé') - 0.15, t8e + 0.1, tag('10 AOÛT 1792', 'prise des Tuileries · le roi est renversé', y=TAG_Y))
fn(t8e, S('execution') - 0.1, lambda t, sh: (lambda fr: (regime_panel(2, t, fr, times=(0.0, 0.0, wt('chute', 'République') - sh.t0 - 0.3)), fr)[1])(blur_bg('abbott_36.jpg', 'sepia', 0.22, 14).copy()), credit=None)
ov(wt('chute', '21') - 0.05, E('chute') + 0.45, date_stamp(1792, '21 SEPTEMBRE', y=300, size=140))

# ================================================================== 9. EXÉCUTION DU ROI
t9a = wt('execution', 'Il') - 0.2
img(S('execution') - 0.1, t9a, 'abbott_54.jpg', layout='band', z=(1.03, 1.16), c0=(0.45, 0.5), c1=(0.55, 0.5), credit='Louis XVI et son défenseur Malesherbes · ' + ABB)
ov(wt('execution', 'Convention') - 0.15, t9a + 0.1, tag('LA CONVENTION NATIONALE', 'l’assemblée de la Ire République · le procès du roi', y=TAG_Y))
t9b = wt('execution', 'Marie-Antoinette') - 0.25
img(t9a, t9b, 'lettre_louis16_1793.jpg', layout='band', band=(200, 1300), z=(1.0, 1.12), c0=(0.5, 0.3), c1=(0.5, 0.4), credit='Lettre autographe de Louis XVI, janvier 1793 · document d’archives')
ov(wt('execution', 'guillotiné') - 0.15, t9b + 0.1, date_stamp(1793, '21 JANVIER', y=340, color='red'))
t9c = wt('execution', 'exécutée') + 0.1
img(t9b, t9c, 'ma_vigee.jpg', layout='band', band=(200, 1300), z=(1.0, 1.12), c0=(0.5, 0.35), credit='D’après Élisabeth Vigée Le Brun · Marie-Antoinette')
t9d = wt('execution', 'Ces') - 0.2
img(t9c, t9d, 'ma_kucharski.jpg', layout='band', band=(200, 1300), z=(1.05, 1.15), c0=(0.5, 0.35), credit='Alexandre Kucharski · Marie-Antoinette au Temple · 1793')
ov(wt('execution', '16') - 0.15, t9d + 0.1, date_stamp(1793, '16 OCTOBRE', y=340, color='red'))
def m_coal(t, sh):
    m = getmap('europe'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (9, 49, 1.1), (9, 49.5, 1.0))
    fr = m.frame(aff, {'fr': 1.0, 'aut': 1.0, 'pru': 1.0, 'oth': ease_out(t / 0.6)})
    x, y = m.to_screen(aff, 2.4, 47.0); map_label(fr, 'RÉPUBLIQUE', x, y - 25, size=40, tracking=8); map_label(fr, 'FRANÇAISE', x, y + 25, size=40, tracking=8)
    im = cached('mon', lambda: draw_text_rgba('LES MONARCHIES EUROPÉENNES', font('cinzel9', 50), fill=(255, 196, 160), tracking=4, shadow=12, stroke=2, stroke_fill=(10, 8, 6)))
    paste_rgba(fr, im, W / 2, 340, ease_out((t - 0.2) / 0.5))
    im2 = cached('mon2', lambda: draw_text_rgba('se liguent contre la France', font('corm_i', 46), fill=CREAM, shadow=10, stroke=1, stroke_fill=(10, 8, 6)))
    paste_rgba(fr, im2, W / 2, 420, ease_out((t - 0.5) / 0.5))
    return fr
fn(t9d, S('terreur') - 0.1, m_coal, credit='Carte animée · frontières de 1792 d’après Cliopatria')

# ================================================================== 10. LA TERREUR
VENDEE = (-1.2, 46.7)
def m_menace(t, sh):
    m = getmap('france'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (2.6, 46.8, 1.05), (2.4, 46.7, 1.0))
    fr = m.frame(aff)
    tg = wt('terreur', 'guerre') - sh.t0 - 0.2
    tv = wt('terreur', 'Vendée') - sh.t0 - 0.3
    tc = wt('terreur', 'crise') - sh.t0 - 0.2
    def dr(d_):
        for i, (a0, a1) in enumerate([((7.5, 51.0), (4.0, 50.0)), ((9.5, 49.5), (7.0, 48.8)), ((9.0, 44.6), (6.8, 44.4)), ((-1.0, 41.8), (1.8, 42.9))]):
            P = [m.to_screen(aff, *a0), m.to_screen(aff, *a1)]
            draw_route(d_, P, ease_io((t - tg - i * 0.15) / 0.6), (255, 120, 100, 255), width=10)
    fr = overlay_routes(fr, dr)
    x, y = m.to_screen(aff, *VENDEE)
    a = ease_out((t - tv) / 0.4)
    if a > 0:
        paste_rgba(fr, halo(260, 260, 0.9 * (0.6 + 0.4 * math.sin(t * 5))), x, y, a)
        marker(fr, x, y, t, label='Vendée', sub='révolte de 1793', side='left', size=40, color=(255, 150, 120), alpha=a)
    im = cached('frt', lambda: draw_text_rgba('guerre aux frontières', font('corm_i', 46), fill=(255, 190, 170), shadow=10, stroke=1, stroke_fill=(10, 8, 6)))
    paste_rgba(fr, im, W / 2, 330, ease_out((t - tg) / 0.4))
    im2 = cached('crs', lambda: draw_text_rgba('crise économique', font('corm_i', 46), fill=(255, 190, 170), shadow=10, stroke=1, stroke_fill=(10, 8, 6)))
    paste_rgba(fr, im2, W / 2, 1190, ease_out((t - tc) / 0.4))
    return fr
t10a = wt('terreur', 'Les') - 0.2   # « Les révolutionnaires »
fn(S('terreur') - 0.1, t10a, m_menace, credit='Carte animée · frontières actuelles')
ov(wt('terreur', '1793') - 0.05, wt('terreur', '1793') + 2.0, date_stamp(1793, 'LA RÉPUBLIQUE EN DANGER', y=420, size=150, sub_size=40))
t10b = wt('terreur', 'Pour') - 0.2
img(t10a, t10b, 'abbott_32.jpg', layout='band', z=(1.03, 1.16), c0=(0.45, 0.5), c1=(0.55, 0.5), credit='Une séance au club des Jacobins · ' + ABB)
t10c = wt('terreur', 'arrestations') - 0.2
img(t10b, t10c, 'ordre_comite_salut_public.jpg', layout='band', band=(200, 1300), z=(1.0, 1.12), c0=(0.5, 0.3), c1=(0.5, 0.45), credit='Arrêté du Comité de salut public, 1793 · document d’archives')
ov(wt('terreur', 'gouvernement') - 0.1, t10c + 0.1, tag('LE COMITÉ DE SALUT PUBLIC', 'douze membres · gouvernement révolutionnaire', y=TAG_Y))
t10d = wt('terreur', "C'est") - 0.2
img(t10c, t10d, 'abbott_69.jpg', layout='band', band=(200, 1300), z=(1.02, 1.14), c0=(0.5, 0.4), credit='Appel des détenus dans une prison de Paris · ' + ABB)
t10e = wt('terreur', 'Au') - 0.2
img(t10d, t10e, pick('robespierre.jpg', 'abbott_74.jpg'), mode='color' if have('robespierre.jpg') else 'sepia', layout='band', band=(200, 1300), z=(1.0, 1.12), c0=(0.5, 0.33),
    credit='Robespierre · portrait anonyme, vers 1790 (musée Carnavalet)' if have('robespierre.jpg') else 'Robespierre à la Convention, juillet 1794 · ' + ABB)
ov(wt('terreur', 'Terreur') - 0.2, t10e + 0.15, big_title(['LA TERREUR'], y=360, sizes=(104,), shimmer=False))
ov(wt('terreur', 'Robespierre') - 0.1, t10e + 0.1, tag('ROBESPIERRE', 'l’une des figures du Comité, parmi d’autres', y=TAG_Y))
def m_paradox(t, sh):
    fr = blur_bg('abbott_69.jpg', 'grey', 0.2, 14).copy()
    a = ease_out(t / 0.4)
    l = cached('px1', lambda: gradient_text('1789', font('cinzel9', 110), glow=10)); paste_rgba(fr, l, W * 0.27, 600, a)
    l2 = cached('px2', lambda: draw_text_rgba('libertés', font('corm', 60), fill=CREAM, shadow=10)); paste_rgba(fr, l2, W * 0.27, 730, a)
    l3 = cached('px3', lambda: draw_text_rgba('proclamées', font('corm', 60), fill=CREAM, shadow=10)); paste_rgba(fr, l3, W * 0.27, 800, a)
    tb = wt('terreur', 'restreint') - sh.t0 - 0.3
    b = ease_out((t - tb) / 0.4)
    r = cached('px4', lambda: gradient_text('1793-94', font('cinzel9', 96), (255, 150, 130), (150, 30, 26), glow=10)); paste_rgba(fr, r, W * 0.73, 600, b)
    r2 = cached('px5', lambda: draw_text_rgba('libertés', font('corm', 60), fill=(255, 190, 170), shadow=10)); paste_rgba(fr, r2, W * 0.73, 730, b)
    r3 = cached('px6', lambda: draw_text_rgba('restreintes', font('corm', 60), fill=(255, 190, 170), shadow=10)); paste_rgba(fr, r3, W * 0.73, 800, b)
    fr[520:880, W // 2 - 2:W // 2 + 2] = fr[520:880, W // 2 - 2:W // 2 + 2] * 0.3 + np.array(GOLD, np.float32) * 0.7
    im = cached('pxh', lambda: draw_text_rgba('LE PARADOXE DE LA TERREUR', font('cinzel9', 52), fill=GOLD2, tracking=4, shadow=12))
    paste_rgba(fr, im, W / 2, 380, a)
    im2 = cached('pxs', lambda: draw_text_rgba('au nom de la défense de la République', font('corm_i', 46), fill=CREAM, shadow=10))
    paste_rgba(fr, im2, W / 2, 1000, ease_out((t - 0.4) / 0.4))
    return fr
t10f = wt('terreur', 'Danton') - 0.2
fn(t10e, t10f, m_paradox, credit=None)
t10g = wt('terreur', 'juillet') - 0.4
img(t10f, t10g, 'david_danton.jpg', layout='band', band=(200, 1300), z=(1.0, 1.1), c0=(0.5, 0.4), credit='Jacques-Louis David · Danton (dessin) · 1794')
ov(wt('terreur', 'avril') - 0.15, t10g + 0.1, tag('DANTON', 'exécuté en avril 1794', y=TAG_Y))
t10h = wt('terreur', 'Sa') - 0.2
img(t10g, t10h, 'abbott_74.jpg', layout='band', band=(200, 1300), z=(1.02, 1.14), c0=(0.5, 0.4), credit='Robespierre tente de se défendre à la Convention, 9 thermidor an II · ' + ABB)
ov(wt('terreur', '1794', 2) - 0.05, t10h + 0.1, date_stamp(1794, 'JUILLET', y=340, size=160, color='red'))
def m_fin(t, sh):
    fr = blur_bg('abbott_74.jpg', 'sepia', 0.22, 14).copy()
    text_lines(fr, t, [('FIN DE LA TERREUR', 'cinzel9', 80, GOLD2, 860, 0.1), ('juillet 1794', 'corm_i', 54, CREAM, 970, 0.4)])
    return fr
fn(t10h, S('directoire') - 0.1, m_fin, credit=None)

# ================================================================== 11. DIRECTOIRE
def m_dir(t, sh):
    fr = blur_bg('couder_consul.jpg', 'sepia', 0.2, 16).copy()
    text_lines(fr, t, [('LE DIRECTOIRE', 'cinzel9', 84, GOLD2, 420, 0.2), ('1795 – 1799', 'cinzel', 54, CREAM, 520, 0.4)])
    tc = wt('directoire', 'cinq') - sh.t0 - 0.2
    for i in range(5):
        a = ease_out((t - tc - i * 0.12) / 0.35)
        if a <= 0:
            continue
        x = W / 2 + (i - 2) * 180; y = 800
        lay = Image.new('RGBA', (160, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        d.ellipse([50, 10, 110, 70], fill=GOLD + (230,)); d.rounded_rectangle([25, 80, 135, 210], radius=40, fill=GOLD + (230,))
        paste_rgba(fr, lay, x, y, a)
    im = cached('5d', lambda: draw_text_rgba('cinq directeurs', font('corm_i', 52), fill=CREAM, shadow=10))
    paste_rgba(fr, im, W / 2, 960, ease_out((t - tc - 0.6) / 0.4))
    ti = wt('directoire', 'Mais') - sh.t0 - 0.2
    if t > ti:
        text_lines(fr, t, [('difficultés économiques', 'corm_i', 54, (255, 190, 170), 1080, ti + 0.6), ('instabilité politique', 'corm_i', 54, (255, 190, 170), 1150, ti + 1.6)])
    return fr
t11a = wt('directoire', 'Pendant') - 0.2
fn(S('directoire') - 0.1, t11a, m_dir, credit=None)
t11b = wt('directoire', 'Le', 2) - 0.2   # « Le 9 novembre »
img(t11a, t11b, 'gros_arcole_plate.jpg', crop=(0.04, 0.03, 0.96, 0.95), z=(1.45, 1.62), c0=(0.47, 0.32), c1=(0.47, 0.28), credit='Antoine-Jean Gros · Bonaparte au pont d’Arcole · 1796')
ov(wt('directoire', 'victoires') - 0.15, t11b + 0.1, tag('NAPOLÉON BONAPARTE', 'campagne d’Italie, 1796 – 1797', y=TAG_Y))
t11c = wt('directoire', 'Il', 2) - 0.2   # « Il instaure »
img(t11b, t11c, pick('brumaire_bouchot.jpg', 'david_bonaparte.jpg'), mode='color' if have('brumaire_bouchot.jpg') else 'sepia', layout='band' if have('brumaire_bouchot.jpg') else 'cover',
    z=(1.02, 1.15) if have('brumaire_bouchot.jpg') else (1.2, 1.32), c0=(0.45, 0.5) if have('brumaire_bouchot.jpg') else (0.52, 0.32),
    credit='François Bouchot · Bonaparte au conseil des Cinq-Cents, 18 brumaire · 1840' if have('brumaire_bouchot.jpg') else 'Jacques-Louis David · Bonaparte (inachevé) · 1797-1798')
ov(wt('directoire', '1799') - 0.05, wt('directoire', '1799') + 2.6, date_stamp(1799, 'COUP D’ÉTAT DU 18 BRUMAIRE', y=340, sub_size=40))
t11d = wt('directoire', 'Cet') - 0.2
img(t11c, t11d, 'couder_consul.jpg', layout='band', z=(1.03, 1.16), c0=(0.4, 0.5), c1=(0.55, 0.5), credit='Auguste Couder · Installation du Conseil d’État, 25 décembre 1799 · 1856')
ov(t11c + 0.1, t11d + 0.1, tag('LE CONSULAT', '1799 – 1804', y=TAG_Y))
def m_fin_rev(t, sh):
    fr = blur_bg('david_bonaparte.jpg', 'sepia', 0.25, 10).copy()
    text_lines(fr, t, [('FIN DE LA RÉVOLUTION', 'cinzel9', 66, CREAM, 640, 0.6)])
    im = cached('next', lambda: draw_text_rgba('la suite : notre capsule « Napoléon Bonaparte »', font('corm_i', 44), fill=GOLD2, shadow=10))
    paste_rgba(fr, im, W / 2, 1180, ease_out((t - 1.2) / 0.5))
    return fr
fn(t11d, S('heritage') - 0.1, m_fin_rev, credit=None)
ov(t11d, E('directoire') + 0.4, date_stamp(1799, None, y=420, size=200))

# ================================================================== 12. HÉRITAGE
t12a = wt('heritage', 'Elle', 2) - 0.2   # « Elle crée »
def m_principes(t, sh):
    fr = (blur_bg('ddhc.jpg', 'sepia', 0.3, 8) if have('ddhc.jpg') else blur_bg('abbott_26.jpg', 'sepia', 0.24, 12)).copy()
    text_lines(fr, t, [('FIN DE L’ANCIEN RÉGIME', 'cinzel9', 62, GOLD2, 380, 0.2)])
    return fr
img(S('heritage') - 0.1, t12a, 'abbott_36.jpg', layout='band', band=(160, 1300), z=(1.02, 1.12), c0=(0.5, 0.45), credit='Proclamation de la Constitution sur une place publique, 1791 · ' + ABB)
ov(S('heritage'), t12a + 0.1, tag('FIN DE L’ANCIEN RÉGIME', None, y=330))
for i, (lab, wd) in enumerate([('ÉGALITÉ DEVANT LA LOI', "l'égalité"), ('LIBERTÉS FONDAMENTALES', 'libertés'), ('SOUVERAINETÉ NATIONALE', 'pouvoir')]):
    ov(wt('heritage', wd) - 0.15, t12a + 0.1, card(lab, None, 860 + i * 115, size=46))
t12b = wt('heritage', 'Marseillaise') - 0.3
img(t12a, t12b, 'carte_departements_1790.jpg', mode='color', z=(1.25, 1.4), c0=(0.45, 0.48), c1=(0.47, 0.45), credit='Les départements en 1790 · carte de l’atlas Longmans, 1890')
ov(wt('heritage', '1790') - 0.05, t12b + 0.1, date_stamp(1790, 'LES DÉPARTEMENTS', y=340))
t12c = wt('heritage', 'drapeau') - 0.2
img(t12b, t12c, pick('rouget_de_lisle.jpg', 'abbott_61.jpg'), mode='color' if have('rouget_de_lisle.jpg') else 'sepia', layout='band', z=(1.03, 1.15), c0=(0.45, 0.5),
    credit='Isidore Pils · Rouget de Lisle chantant la Marseillaise (1792) · 1849' if have('rouget_de_lisle.jpg') else 'Départ de volontaires, 1792 · ' + ABB)
ov(wt('heritage', 'Marseillaise') - 0.15, t12c + 0.1, tag('LA MARSEILLAISE', 'composée par Rouget de Lisle en 1792', y=TAG_Y))
t12d = wt('heritage', 'idées') - 0.4
fn(t12c, t12d, flag_shot([BLUE_FR, WHITE_FR, RED_FR]), credit='Animation · drapeau tricolore')
ov(wt('heritage', 'tricolore') - 0.15, t12d + 0.1, tag('BLEU · BLANC · ROUGE', 'symbole national', y=1490))
def m_diff(t, sh):
    m = getmap('europe'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (6, 48.5, 1.25), (9, 49, 1.05))
    fr = m.frame(aff, {'fr': 1.0})
    x, y = m.to_screen(aff, *PARIS)
    ring = cached('ring', lambda: halo(1000, 1000, 0.5))
    for k in range(4):
        ph = ((t * 0.6) + k * 0.25) % 1.0
        sc = 0.12 + ph * 1.8
        paste_rgba(fr, ring, x, y, 0.36 * (1 - ph), sc)
    marker(fr, x, y, t, label='Paris', side='right', size=40)
    im = cached('dif', lambda: draw_text_rgba('Les idées de 1789 traversent les frontières', font('corm_i', 46), fill=GOLD2, shadow=10, stroke=1, stroke_fill=(10, 8, 6)))
    paste_rgba(fr, im, W / 2, 360, ease_out((t - 0.2) / 0.5))
    return fr
fn(t12d, S('limites') - 0.1, m_diff, credit='Carte animée · frontières de 1792 d’après Cliopatria')

# ================================================================== 13. LIMITES
t13a = wt('limites', 'Les') - 0.2
def m_incomplete(t, sh):
    fr = blur_bg('abbott_26.jpg', 'grey', 0.2, 14).copy()
    text_lines(fr, t, [('UNE ÉGALITÉ', 'cinzel9', 90, CREAM, 820, 0.1), ('INCOMPLÈTE', 'cinzel9', 90, (255, 170, 150), 930, 0.4)])
    return fr
fn(S('limites') - 0.1, t13a, m_incomplete, credit=None)
t13b = wt('limites', '1794') - 0.35
if have('olympe_de_gouges.jpg'):
    img(t13a, t13b, 'olympe_de_gouges.jpg', mode='color', layout='band', band=(200, 1300), z=(1.0, 1.12), c0=(0.5, 0.35), credit='Alexandre Kucharski (attribué) · Olympe de Gouges · fin XVIIIe s.')
else:
    def m_olympe(t, sh):
        fr = noise_bg(31, (52, 42, 32)).copy() * 1.3
        text_lines(fr, t, [('OLYMPE DE GOUGES', 'cinzel9', 70, GOLD2, 420, 0.1), ('1748 – 1793', 'cinzel', 46, CREAM, 500, 0.3),
                           ('Déclaration des droits', 'corm', 64, CREAM, 760, 0.8), ('de la femme', 'corm', 64, CREAM, 840, 1.0),
                           ('et de la citoyenne', 'corm', 64, CREAM, 920, 1.2), ('1791', 'cinzel9', 70, GOLD2, 1040, 1.5)])
        return fr
    fn(t13a, t13b, m_olympe, credit='Titre du texte publié par Olympe de Gouges en 1791')
ov(wt('limites', 'exclues') - 0.2, t13b + 0.1, tag('LES FEMMES EXCLUES DU VOTE', 'et des droits politiques', y=TAG_Y if have('olympe_de_gouges.jpg') else 1180, color=(255, 170, 150)))
t13c = wt('limites', '1802') - 0.35
def m_esclav(t, sh):
    fr = noise_bg(11, (26, 20, 16)).copy()
    text_lines(fr, t, [('4 FÉVRIER 1794', 'cinzel9', 70, GOLD2, 640, 0.3), ('Abolition de l’esclavage', 'corm', 66, CREAM, 760, 0.6),
                       ('dans les colonies françaises', 'corm', 66, CREAM, 840, 0.8)])
    tp = wt('limites', 'appliquée') - sh.t0 - 0.4
    text_lines(fr, t, [('mais elle n’est pas appliquée partout', 'corm_i', 50, (226, 200, 170), 980, tp)])
    return fr
fn(t13b, t13c, m_esclav, credit=None)
def m_1802(t, sh):
    fr = noise_bg(11, (26, 20, 16)).copy()
    text_lines(fr, t, [('Bonaparte rétablit l’esclavage', 'corm', 66, (255, 180, 160), 780, 0.3), ('Abolition définitive en 1848', 'corm_i', 50, (214, 196, 170), 900, 0.9)])
    return fr
t13d = wt('limites', 'principes') - 0.4
fn(t13c, t13d, m_1802, credit=None)
ov(wt('limites', '1802') - 0.05, t13d + 0.1, date_stamp(1802, None, y=480, color='red'))
img(t13d, S('conclusion') - 0.1, 'abbott_26.jpg', layout='band', z=(1.03, 1.15), c0=(0.45, 0.5), c1=(0.55, 0.5), credit='La fête de la Fédération, 14 juillet 1790 · ' + ABB)
ov(wt('limites', 'combats') - 0.15, E('limites') + 0.4, tag('1789 : DES PRINCIPES QUI INSPIRENT', 'les combats pour les droits et les libertés', y=TAG_Y))

# ================================================================== 14. CONCLUSION
t14a = wt('conclusion', 'Elle') - 0.2
img(S('conclusion') - 0.1, t14a, pick('bastille_houel.jpg', 'abbott_42.jpg'), mode='color' if have('bastille_houel.jpg') else 'sepia', layout='band', band=(160, 1300), z=(1.05, 1.2), c0=(0.5, 0.42),
    credit='Jean-Pierre Houël · La prise de la Bastille · 1789' if have('bastille_houel.jpg') else 'La prise de la Bastille · ' + ABB)
ov(wt('conclusion', '1789') - 0.05, t14a + 0.1, tag('1789 — 1799', 'dix années de bouleversements', y=360))
t14b = wt('conclusion', 'Plus') - 0.2
if have('ddhc.jpg'):
    img(t14a, t14b, 'ddhc.jpg', mode='color', z=(1.1, 1.25), c0=(0.5, 0.5), c1=(0.5, 0.42), credit='J.-J.-F. Le Barbier · Déclaration des droits de l’homme et du citoyen · 1789')
else:
    fn(t14a, t14b, m_art1, credit=None)
if have('paris_moderne.jpg'):
    img(t14b, END_CARD, 'paris_moderne.jpg', mode='color', layout='band', z=(1.02, 1.12), c0=(0.5, 0.5), credit=PARIS_CREDIT, xf=0.6)
else:
    fn(t14b, END_CARD, flag_shot([BLUE_FR, WHITE_FR, RED_FR]), credit='Animation · drapeau tricolore', xf=0.6)

# ================================================================== ÉCRAN FINAL
END_BG = lambda: blur_bg(pick('bastille_houel.jpg', 'abbott_42.jpg'), 'sepia', 0.3, 6)
fn(END_CARD, TOTAL, end_card(['LA RÉVOLUTION', 'FRANÇAISE'], '1789 — 1799', 'Dix années qui ont changé l’Histoire.', END_BG, sizes=(100,)), credit=None, xf=0.01)

# ================================================================== étalonnage
def post(fr, t):
    if t < 0.5:
        fr *= ease_out(t / 0.5)
    for sc, k in [('execution', 0.35), ('terreur', 0.35)]:
        w = scene_weight(t, sc)
        if w > 0:
            lum = fr.mean(axis=2, keepdims=True)
            fr[:] = fr * (1 - k * w) + lum * k * w
            fr *= 1 - 0.03 * w
    for tf in FLASHES:
        dt = t - tf
        if 0 <= dt < 0.35:
            fr += 70 * (1 - dt / 0.35) ** 2
FLASHES = [wt('intro', '1789') - 0.03, wt('bastille', '14') - 0.03, wt('chute', '1792') - 0.03, wt('directoire', '1799') - 0.03]

CHUNKS = [c for c in build_chunks() if not any(a <= c['s'] < b for a, b in NOSUB)]
film = Film(shots, ovs, CHUNKS, post=[post])
if __name__ == '__main__':
    print('shots', len(shots), 'overlays', len(ovs), 'total', round(TOTAL, 2))
    ss = sorted(shots, key=lambda s: s.t0)
    for a, b in zip(ss, ss[1:]):
        if b.t0 > a.t1 + 1e-3:
            print('GAP', round(a.t1, 2), round(b.t0, 2))
        if b.t0 < a.t1 - 1e-3:
            print('OVERLAP', round(a.t1, 2), round(b.t0, 2), getattr(a, 'name', a), getattr(b, 'name', b))
    for s in ss:
        if hasattr(s, 'name') and not have(s.name):
            print('MISSING', s.name)
