"""Garibaldi : plans, cartes, graphiques et surimpressions calés sur la voix off."""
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
NOSUB = [(wt('intro', 'Giuseppe') - 0.1, E('intro') + 0.7), (S('essentiel') - 0.1, wt('essentiel', 'Un') - 0.2)]
TAG_Y = 1152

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

# ------------------------------------------------------------------ cartes
GEO = json.load(open(f'{WORK}/italie.geojson'))
FEAT = {}
for f in GEO['features']:
    FEAT.setdefault(f['properties']['cls'], []).append(f)
CTRY = json.load(open('/home/claude/countries10.geojson'))
ITALY_NOW = [f for f in CTRY['features'] if f['properties']['name'] == 'Italy']
STATES = [('sardaigne', (70, 104, 160)), ('autriche', (150, 150, 150)), ('parme', (132, 84, 128)), ('modene', (92, 128, 84)),
          ('toscane', (176, 128, 66)), ('papal', (206, 178, 92)), ('2sic', (170, 72, 58))]
GOLDF = (218, 168, 74)
MAPS = ['italie', 'nice', 'atl', 'sud', 'sicile', 'caprera', 'monde']
_maps = {}
def getmap(key):
    if key in _maps:
        return _maps[key]
    if key == 'italie':
        fills = [('now', ITALY_NOW, (196, 160, 96), 0.75, (255, 230, 170))]
        fills += [(k, FEAT[k], c, 0.82, (236, 222, 194)) for k, c in STATES]
        fills += [('it1861', FEAT['it1861'], GOLDF, 0.9, (255, 230, 165)), ('venetie', FEAT['venetie'], (232, 196, 110), 0.9, (255, 236, 180)),
                  ('rome', FEAT['rome'], (240, 210, 130), 0.92, (255, 240, 190)), ('nicesavoie', FEAT['nicesavoie'], (90, 120, 190), 0.85, (200, 214, 240))]
        m = AnimMap('italie', view_bbox(12.4, 42.0, 15.5), px_w=3600, fills=fills)
    elif key == 'nice':
        m = AnimMap('nice', view_bbox(6.5, 43.0, 13), px_w=3600, borders=True)
    elif key == 'atl':
        m = AnimMap('atl', view_bbox(-22, 8, 76), px_w=3400)
    elif key == 'sud':
        m = AnimMap('sud', view_bbox(-53, -31, 24), px_w=3400, borders=True)
    elif key == 'sicile':
        m = AnimMap('sicile', view_bbox(14.2, 39.3, 9.5), px_w=3600, fills=[('2sic', FEAT['2sic'], (170, 72, 58), 0.7, (236, 200, 180))])
    elif key == 'monde':
        m = AnimMap('monde2', view_bbox(-22, -6, 130), px_w=3400)
    elif key == 'caprera':
        m = AnimMap('caprera', view_bbox(10.5, 41.3, 9), px_w=3600)
    _maps[key] = m
    return m

NICE = (7.27, 43.70); GENES = (8.93, 44.41); MARS = (5.37, 43.30); RIO = (-43.2, -22.9); MONTE = (-56.19, -34.9); PORTO = (-51.2, -30.03)

# ================================================================== 1. INTRO
LABELS = [('ROYAUME DE', 'SARDAIGNE', 8.1, 45.2, 'sardaigne'), ('AUTRICHE', None, 11.3, 45.7, 'autriche'), ('TOSCANE', None, 11.1, 43.4, 'toscane'),
          ('ÉTATS', 'PONTIFICAUX', 12.9, 42.7, 'papal'), ('DEUX-', 'SICILES', 15.6, 40.4, '2sic')]
def m_intro(t, sh):
    m = getmap('italie'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (12.4, 42.4, 1.22), (12.0, 42.2, 1.05))
    tp = wt('intro', 'péninsule') - sh.t0 - 0.2
    td = wt('intro', 'domination') - sh.t0 - 0.2
    a_now = 1 - ease_io((t - tp) / 0.8)
    al = {'now': a_now * ease_out(t / 0.6)}
    for i, (k, _) in enumerate(STATES):
        al[k] = ease_out((t - tp - 0.15 * i) / 0.5)
    if t > td:  # foreign domination : Austria glows
        al['autriche'] = 1.0
    fr = m.frame(aff, al)
    if t > td:
        pul = 0.5 + 0.5 * math.sin((t - td) * 5)
        x, y = m.to_screen(aff, 11.3, 45.6)
        paste_rgba(fr, halo(560, 300, 0.25 * pul), x, y, ease_out((t - td) / 0.4))
    x, y = m.to_screen(aff, 12.6, 42.4)
    map_label(fr, 'ITALIE', x + 60, y, size=74, alpha=a_now * ease_out((t - 0.3) / 0.6), tracking=22)
    for i, (l1, l2, lon, lat, k) in enumerate(LABELS):
        a = ease_out((t - tp - 0.4 - 0.15 * i) / 0.5)
        if a <= 0:
            continue
        x, y = m.to_screen(aff, lon, lat)
        col = (255, 236, 190) if (k == 'autriche' and t > td) else CREAM
        map_label(fr, l1, x, y, size=36, alpha=a, tracking=4, color=col)
        if l2:
            map_label(fr, l2, x, y + 42, size=36, alpha=a, tracking=4, color=col)
    lab = cached('now', lambda: draw_text_rgba('AUJOURD’HUI', font('cinzel9', 56), fill=GOLD2, tracking=8, shadow=12, stroke=2, stroke_fill=(10, 8, 6)))
    paste_rgba(fr, lab, W / 2, 330, a_now * ease_out((t - 0.2) / 0.5))
    lab2 = cached('1850', lambda: draw_text_rgba('VERS 1850', font('cinzel9', 56), fill=GOLD2, tracking=8, shadow=12, stroke=2, stroke_fill=(10, 8, 6)))
    paste_rgba(fr, lab2, W / 2, 330, ease_out((t - tp - 0.3) / 0.6))
    if t > td:
        im = cached('dom', lambda: draw_text_rgba('sous domination autrichienne', font('corm_i', 44), fill=(255, 236, 190), shadow=10, stroke=1, stroke_fill=(10, 8, 6)))
        x, y = m.to_screen(aff, 11.3, 45.7)
        paste_rgba(fr, im, x, y + 50, ease_out((t - td - 0.2) / 0.4))
    return fr
t1a = wt('intro', 'Un') - 0.25
fn(0.0, t1a, m_intro, credit=None)
ov(0.4, t1a, credit_fn('Carte animée · frontières d’après Cliopatria'))
t1b = wt('intro', 'Son') - 0.2
img(t1a, t1b, 'induno_marsala.jpg', mode='color', z=(1.25, 1.45), c0=(0.47, 0.34), c1=(0.47, 0.28), credit='Gerolamo Induno · Garibaldi à Marsala · 1861')
t1c = wt('intro', 'Giuseppe') - 0.12
img(t1b, t1c, 'garibaldi_1861_photo.jpg', z=(1.9, 2.3), c0=(0.48, 0.22), c1=(0.48, 0.2), credit='Garibaldi à Naples · photographie, 1861')
img(t1c, S('origines') - 0.1, 'loforte_portrait.jpg', mode='color', z=(1.25, 1.4), c0=(0.5, 0.3), c1=(0.5, 0.27), credit='Salvatore Lo Forte · Portrait de Giuseppe Garibaldi · 1860', xf=0.45)
ov(t1c + 0.05, S('origines') + 0.1, big_title(['GIUSEPPE', 'GARIBALDI'], y=1180, sizes=(124, 124)))

# ================================================================== 2. ORIGINES
def m_nice(t, sh):
    m = getmap('nice'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d * 0.9, (3.0, 44.6, 1.0), (7.0, 43.8, 2.1))
    fr = m.frame(aff)
    ta = wt('origines', 'Nice') - sh.t0
    x, y = m.to_screen(aff, *NICE)
    marker(fr, x, y, t, label='Nice', side='right', alpha=ease_out((t - ta + 0.3) / 0.4))
    tf = wt('origines', 'française') - sh.t0
    xf_, yf_ = m.to_screen(aff, 4.6, 45.2)
    map_label(fr, 'EMPIRE FRANÇAIS', xf_, yf_, size=50, alpha=ease_out((t - tf + 0.2) / 0.5), tracking=10)
    im = cached('nicefr', lambda: draw_text_rgba('Nice est française de 1793 à 1814', font('corm_i', 44), fill=GOLD2, shadow=10, stroke=1, stroke_fill=(10, 8, 6)))
    paste_rgba(fr, im, W / 2, 1180, ease_out((t - tf - 0.3) / 0.5))
    return fr
t2a = wt('origines', 'Napoléon') - 0.2
fn(S('origines') - 0.1, t2a, m_nice, credit='Carte animée · frontières actuelles')
ov(wt('origines', '1807') - 0.05, wt('origines', '1807') + 2.3, date_stamp(1807, 'NAISSANCE', y=380))
t2b = wt('origines', 'devient') - 0.25
img(t2a, t2b, 'gerard_napoleon.jpg', crop=(0.04, 0.03, 0.96, 0.95), z=(1.5, 1.65), c0=(0.5, 0.2), c1=(0.5, 0.17), credit='François Gérard · Napoléon Ier en costume du sacre · 1805')
ov(t2a + 0.1, t2b + 0.1, tag('NAPOLÉON IER', 'empereur des Français de 1804 à 1815', y=TAG_Y))
t2c = wt('origines', 'mouvement') - 0.15
img(t2b, t2c, pick('navire_1830.jpg', 'sbarco_marsala_1860.jpg'), layout='band', crop=(0, 0, 1, 0.9) if not have('navire_1830.jpg') else None, z=(1.02, 1.16), c0=(0.35, 0.5), c1=(0.6, 0.5),
    credit='Navires de la marine à vapeur et à voile · gravure, 1860' if not have('navire_1830.jpg') else 'Voilier de commerce · XIXe s.')
ov(wt('origines', 'marin') - 0.1, t2c + 0.1, tag('MARIN', 'de la marine marchande', y=TAG_Y))
t2d = wt('origines', 'En', 3) - 0.15
img(t2c, t2d, 'mazzini_gravure.jpg', layout='band', band=(250, 1280), z=(1.0, 1.1), c0=(0.5, 0.4), c1=(0.5, 0.35), credit='Giuseppe Mazzini · gravure, XIXe s.')
ov(wt('origines', 'Mazzini') - 0.15, t2d + 0.1, tag('GIUSEPPE MAZZINI', '1805 – 1872 · fondateur de la Jeune Italie', y=TAG_Y + 20))
ov(wt('origines', '1833') - 0.05, wt('origines', '1833') + 1.8, date_stamp(1833, None, y=360, size=150))
def m_death(t, sh):
    fr = blur_bg('garibaldi_builders.jpg', 'grey', 0.3, 10).copy()
    text_lines(fr, t, [('CONDAMNÉ', 'cinzel9', 110, (255, 120, 104), 860, 0.0 + wt('origines', 'condamné') - sh.t0 - 0.1),
                       ('À MORT', 'cinzel9', 110, (255, 120, 104), 990, wt('origines', 'mort') - sh.t0 - 0.1),
                       ('par contumace, à Gênes, en 1834', 'corm_i', 48, (226, 210, 184), 1100, wt('origines', 'mort') - sh.t0 + 0.4)])
    text_lines(fr, t, [('Une insurrection manquée', 'corm_i', 54, CREAM, 640, 0.3)])
    return fr
t2e = wt('origines', 'Il', 2) - 0.15
fn(t2d, t2e, m_death, credit=None)
ov(wt('origines', '1834') - 0.05, wt('origines', '1834') + 2.6, date_stamp(1834, None, y=380, color='red'))
def m_exil(t, sh):
    m = getmap('nice'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (7.4, 44.1, 2.0), (6.6, 43.9, 1.75))
    fr = m.frame(aff)
    pts = [m.to_screen(aff, *p) for p in [GENES, (8.0, 43.95), NICE, (6.5, 43.25), MARS]]
    fr = overlay_routes(fr, lambda dr: draw_route(dr, pts, ease_io((t - 0.2) / 1.2), (235, 186, 92, 255), width=10))
    x, y = m.to_screen(aff, *GENES); marker(fr, x, y, t, label='Gênes', side='right', size=38)
    x, y = m.to_screen(aff, *MARS); marker(fr, x, y, t, label='Marseille', side='left', size=40, alpha=ease_out((t - 1.2) / 0.4))
    x, y = m.to_screen(aff, 4.8, 44.6); map_label(fr, 'FRANCE', x, y, size=60, tracking=16, alpha=ease_out((t - 0.4) / 0.5))
    return fr
fn(t2e, S('ameriques') - 0.05, m_exil, credit='Carte animée · frontières actuelles')

# ================================================================== 3. AMÉRIQUES
def m_atl(t, sh):
    m = getmap('atl'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (-2.0, 38.0, 2.4), (-20.0, 6.0, 1.05))
    fr = m.frame(aff)
    VOY = [MARS, (0.5, 37.5), (-6.0, 36.0), (-14, 28), (-24, 12), (-32, -2), (-36, -12), RIO]
    pts = [m.to_screen(aff, *p) for p in VOY]
    fr = overlay_routes(fr, lambda dr: draw_route(dr, pts, ease_io((t - 0.3) / 2.2), (230, 220, 200, 255), width=7, dash=24, head=False))
    x, y = m.to_screen(aff, *MARS); marker(fr, x, y, t, label='Marseille', side='left', size=36)
    x, y = m.to_screen(aff, *RIO); marker(fr, x, y, t, label='Rio de Janeiro', side='right', size=40, alpha=ease_out((t - 2.4) / 0.4))
    x, y = m.to_screen(aff, -50, -8); x = min(max(x, 260), W - 260)
    map_label(fr, 'AMÉRIQUE', x, y, size=52, tracking=14, alpha=ease_out((t - 1.0) / 0.6))
    map_label(fr, 'DU SUD', x, y + 60, size=52, tracking=14, alpha=ease_out((t - 1.0) / 0.6))
    x, y = m.to_screen(aff, 2, 49); x = min(max(x, 200), W - 200)
    map_label(fr, 'EUROPE', x, y, size=52, tracking=14, alpha=ease_out((t - 0.2) / 0.6))
    x, y = m.to_screen(aff, -30, 18); map_label(fr, 'OCÉAN ATLANTIQUE', x, y, size=40, tracking=10, color=(160, 196, 220), alpha=ease_out((t - 1.4) / 0.6))
    return fr
t3a = wt('ameriques', 'partir') - 0.4
fn(S('ameriques') - 0.05, t3a, m_atl, credit='Carte animée · littoraux actuels')
ov(wt('ameriques', '1835') - 0.05, wt('ameriques', '1835') + 2.2, date_stamp(1835, 'EXIL', y=360))
def m_sud(t, sh):
    m = getmap('sud'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (-50, -28, 1.2), (-53, -31, 1.55))
    fr = m.frame(aff)
    tb = wt('ameriques', 'Brésil') - sh.t0 - 0.2
    tu = wt('ameriques', 'Uruguay') - sh.t0 - 0.2
    x, y = m.to_screen(aff, -48, -20); map_label(fr, 'BRÉSIL', x, y, size=66, tracking=16, alpha=ease_out((t - tb) / 0.5))
    x, y = m.to_screen(aff, *PORTO); marker(fr, x, y, t, label='Rio Grande do Sul', sub='à partir de 1836', side='right', size=36, alpha=ease_out((t - tb) / 0.5))
    x, y = m.to_screen(aff, -56.0, -32.8); map_label(fr, 'URUGUAY', x, y, size=56, tracking=12, alpha=ease_out((t - tu) / 0.5))
    x, y = m.to_screen(aff, *MONTE); marker(fr, x, y, t, label='Montevideo', sub='années 1840', side='right', size=36, alpha=ease_out((t - tu) / 0.5))
    return fr
t3b = wt('ameriques', '1839') - 0.35
fn(t3a, t3b, m_sud, credit='Carte animée · frontières actuelles')
t3c = wt('ameriques', 'Ces') - 0.15
img(t3b, t3c, 'gallino_anita.jpg', mode='color', z=(1.2, 1.35), c0=(0.5, 0.3), c1=(0.5, 0.26), credit='Gaetano Gallino · Portrait d’Anita Garibaldi · 1845')
ov(wt('ameriques', '1839') - 0.05, wt('ameriques', '1839') + 2.0, date_stamp(1839, None, y=360, size=150))
ov(wt('ameriques', 'Anita') - 0.1, t3c + 0.1, tag('ANITA GARIBALDI', '1821 – 1849', y=TAG_Y))
img(t3c, S('risorgimento') - 0.05, pick('garibaldi_montevideo.jpg', 'garibaldi_1859_gravure.jpg'), layout='band', band=(220, 1290), z=(1.0, 1.12), c0=(0.5, 0.38),
    credit='Garibaldi · gravure d’après une photographie, 1859' if not have('garibaldi_montevideo.jpg') else None)
ov(wt('ameriques', 'héros') - 0.15, E('ameriques') + 0.4, big_title(['LE HÉROS', 'DES DEUX MONDES'], y=1210, sizes=(84, 70)))

# ================================================================== 4. RISORGIMENTO
t4a = wt('risorgimento', 'Ce') - 0.2
img(S('risorgimento') - 0.05, t4a, pick('cinque_giornate.jpg', 'garibaldi_builders.jpg'), layout='band', z=(1.02, 1.15), c0=(0.45, 0.5), c1=(0.55, 0.45),
    credit='Les révolutions de 1848 en Italie' if have('cinque_giornate.jpg') else 'Garibaldi · photographie, vers 1860')
ov(wt('risorgimento', '1848') - 0.05, wt('risorgimento', '1848') + 2.6, date_stamp(1848, 'RETOUR EN ITALIE', y=360))
ITA = [(0, 146, 70), (244, 240, 230), (206, 43, 55)]
t4b = wt('risorgimento', 'Quatre') - 0.2
fn(t4a, t4b, flag_shot([(40, 120, 70), (232, 226, 210), (178, 40, 46)]), credit='Animation · drapeau tricolore italien')
ov(wt('risorgimento', 'Risorgimento') - 0.15, t4b + 0.2, big_title(['RISORGIMENTO'], y=420, sizes=(108,)))
ov(wt('risorgimento', 'renaissance') - 0.1, t4b + 0.2, tag('« RENAISSANCE » en italien', 'XIXe siècle', y=560))
QT = [wt('risorgimento', 'Mazzini'), wt('risorgimento', 'Cavour'), wt('risorgimento', 'Victor-Emmanuel'), wt('risorgimento', 'Garibaldi', 2)]
fn(t4b, S('mille') - 0.05, lambda t, sh: quad_portraits(
    [('mazzini_gravure.jpg', 'MAZZINI', 'le révolutionnaire', (0.5, 0.36, 1.25)), ('cavour_gravure.jpg', 'CAVOUR', 'le stratège', (0.5, 0.38, 1.3)),
     (pick('gordigiani_ve2.jpg', 've2_gravure.jpg'), 'VICTOR-EMMANUEL II', 'le roi', (0.5, 0.3, 1.25)), ('garibaldi_builders.jpg', 'GARIBALDI', 'le combattant', (0.5, 0.25, 1.3))],
    [x - sh.t0 - 0.1 for x in QT], title='QUATRE HOMMES')(t, sh), credit=None)
ov(t4b + 0.3, S('mille'), tag('Portraits gravés, XIXe siècle', None, y=1235, color=(214, 200, 176)))

# ================================================================== 5. LES MILLE
t5a = wt('mille', 'Avec') - 0.2
img(S('mille') - 0.05, t5a, pick('quarto.jpg', 'induno_marsala.jpg'), mode='color', z=(1.0, 1.1) if have('quarto.jpg') else (1.5, 1.7),
    c0=(0.4, 0.5) if have('quarto.jpg') else (0.25, 0.62), c1=(0.6, 0.5) if have('quarto.jpg') else (0.22, 0.58),
    layout='band' if have('quarto.jpg') else 'cover', credit='Le départ des Mille de Quarto, près de Gênes' if have('quarto.jpg') else 'Gerolamo Induno · Garibaldi à Marsala (détail) · 1861')
ov(wt('mille', '1860') - 0.05, wt('mille', '1860') + 2.5, date_stamp(1860, 'MAI', y=360))
t5b = wt('mille', 'débarque') - 0.2
img(t5a, t5b, pick('fattori_palermo.jpg', 'loforte_portrait.jpg'), mode='color', layout='band' if have('fattori_palermo.jpg') else 'cover',
    z=(1.02, 1.15) if have('fattori_palermo.jpg') else (1.0, 1.08), c0=(0.4, 0.5) if have('fattori_palermo.jpg') else (0.5, 0.75), c1=(0.6, 0.5) if have('fattori_palermo.jpg') else (0.5, 0.7),
    credit='Giovanni Fattori · Garibaldi à Palerme · 1860-1861' if have('fattori_palermo.jpg') else 'Salvatore Lo Forte · 1860 (détail de la chemise rouge)')
ov(wt('mille', 'environ') - 0.1, t5b + 0.1, tag('ENVIRON 1 000 VOLONTAIRES', 'les « chemises rouges »', y=TAG_Y, color=(255, 150, 130)))
t5c = wt('mille', 'Son') - 0.2
img(t5b, t5c, pick('matania_marsala.jpg', 'sbarco_marsala_1860.jpg'), layout='band', crop=None if have('matania_marsala.jpg') else (0, 0, 1, 0.9), z=(1.04, 1.2), c0=(0.4, 0.5), c1=(0.55, 0.5),
    credit='Le débarquement des Mille à Marsala · gravure de 1888' if have('matania_marsala.jpg') else 'Le débarquement des Mille à Marsala · gravure de 1860')
ov(wt('mille', 'Sicile') - 0.15, t5c + 0.1, tag('MARSALA · 11 MAI 1860', None, y=TAG_Y))
ROUTE = [(8.98, 44.39), (8.4, 42.5), (10.2, 39.5), (12.0, 38.2), (12.44, 37.8)]
SIC = [(12.44, 37.8), (12.88, 37.93), (13.36, 38.12), (14.0, 38.1), (15.23, 38.22), (15.56, 38.2), (15.65, 38.1), (16.2, 39.1), (15.6, 40.4), (14.25, 40.85)]
CITIES = [('Marsala', 12.44, 37.8, 'left', 0.0), ('Calatafimi', 12.88, 37.93, 'right', 0.12), ('Palerme', 13.36, 38.12, 'left', 0.25), ('Milazzo', 15.23, 38.22, 'left', 0.45),
          ('Messine', 15.56, 38.19, 'right', 0.55), ('Naples', 14.25, 40.85, 'right', 0.98)]
def m_sicile(t, sh):
    m = getmap('sicile'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (13.6, 38.6, 1.35), (14.2, 39.4, 1.0))
    t_fall = wt('mille', 'royaume') - sh.t0
    a2 = 1 - ease_io((t - t_fall - 0.4) / 1.4)
    fr = m.frame(aff, {'2sic': a2})
    t0 = wt('mille', 'remporte') - sh.t0 - 0.3; t1_ = wt('mille', 'Naples') - sh.t0 + 0.1
    p = (t - t0) / (t1_ - t0)
    pts = [m.to_screen(aff, *q) for q in SIC]
    fr = overlay_routes(fr, lambda dr: draw_route(dr, pts, ease_io(p), (235, 186, 92, 255), width=10))
    for nm, lon, lat, side, pp in CITIES:
        x, y = m.to_screen(aff, lon, lat)
        sub = '7 septembre 1860' if nm == 'Naples' else None
        marker(fr, x, y, t, label=nm, sub=sub, side=side, size=36 if nm != 'Naples' else 44, alpha=ease_out((p - pp + 0.05) / 0.08) if nm != 'Marsala' else 1.0)
    x, y = m.to_screen(aff, 15.62, 38.5)
    map_label(fr, 'détroit de Messine', x + 160, y - 10, size=34, f='corm_i', tracking=0, alpha=ease_out((p - 0.6) / 0.1) * (1 - ease_io((p - 0.9) / 0.1)))
    x, y = m.to_screen(aff, 15.2, 41.6)
    lab = cached('2s', lambda: draw_text_rgba('ROYAUME DES DEUX-SICILES', font('cinzel', 40), fill=(255, 196, 180), tracking=6, shadow=10, stroke=2, stroke_fill=(10, 8, 6)))
    paste_rgba(fr, lab, W / 2, 360, ease_out(t / 0.5) * max(a2, 0.0))
    if t > t_fall:
        ww = int(lab.width * 0.8 * ease_out((t - t_fall) / 0.5))
        fr[358:364, W // 2 - ww // 2:W // 2 + ww // 2] = np.array([255, 110, 96.]) * a2 + fr[358:364, W // 2 - ww // 2:W // 2 + ww // 2] * (1 - a2)
    return fr
t5d = wt('mille', "C'est") - 0.2
fn(t5c, t5d, m_sicile, credit=None)
ov(t5c + 0.2, t5d, credit_fn('Carte animée · itinéraire des Mille, mai – septembre 1860'))
img(t5d, S('italie') - 0.05, pick('legat_calatafimi.jpg', 'induno_marsala.jpg'), mode='color', layout='band' if have('legat_calatafimi.jpg') else 'cover',
    z=(1.04, 1.18), c0=(0.45, 0.5) if have('legat_calatafimi.jpg') else (0.45, 0.4), credit='Remigio Legat · La bataille de Calatafimi · 1860' if have('legat_calatafimi.jpg') else 'Gerolamo Induno · Garibaldi à Marsala · 1861')
ov(wt('mille', 'expédition') - 0.2, E('mille') + 0.45, big_title(['L’EXPÉDITION', 'DES MILLE'], y=1190, sizes=(92, 92)))

# ================================================================== 6. NAISSANCE DE L'ITALIE
t6a = wt('italie', 'Bien') - 0.15
img(S('italie') - 0.05, t6a, 'aldi_teano.jpg', mode='color', z=(2.0, 2.3), c0=(0.55, 0.5), c1=(0.58, 0.52), credit='Pietro Aldi · La rencontre de Teano · 1886')
ov(wt('italie', 'Teano') - 0.15, t6a + 0.1, tag('TEANO · 26 OCTOBRE 1860', None, y=TAG_Y))
t6b = wt('italie', '17') - 0.35
img(t6a, t6b, 'aldi_teano.jpg', mode='color', z=(3.3, 3.7), c0=(0.6, 0.53), c1=(0.61, 0.52), credit='Pietro Aldi · 1886 (détail : Garibaldi et le roi)')
ov(wt('italie', 'républicain') - 0.15, t6b + 0.1, tag('IL REMET SES CONQUÊTES AU ROI', 'au nom de l’unité nationale', y=TAG_Y))
def m_unif(t, sh):
    m = getmap('italie'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (12.4, 42.3, 1.12), (12.2, 42.4, 1.06))
    tk = wt('italie', 'royaume') - sh.t0 - 0.3
    tv = wt('italie', 'Vénétie') - sh.t0 - 0.2
    tr = wt('italie', 'Rome') - sh.t0 - 0.2
    al = {k: (1 - ease_io((t - tk) / 0.7)) for k, _ in STATES}
    al.update({'it1861': ease_out((t - tk) / 0.7), 'venetie': ease_out((t - tv) / 0.5), 'rome': ease_out((t - tr) / 0.5)})
    xc, yc = m.to_screen(aff, 9.2, 45.1)
    masks = {'it1861': radial_mask(xc, yc, ease_io((t - tk) / 1.5) * 2200 + 1, 260)}
    fr = m.frame(aff, al, masks)
    xt, yt = m.to_screen(aff, 7.68, 45.07); marker(fr, xt, yt, t, label='Turin', sub='capitale en 1861', side='left', size=36, alpha=ease_out((t - tk - 0.5) / 0.4))
    xv, yv = m.to_screen(aff, 12.0, 46.0); map_label(fr, 'VÉNÉTIE 1866', xv + 40, yv - 40, size=40, tracking=6, color=(255, 236, 180), alpha=ease_out((t - tv - 0.2) / 0.4))
    xr, yr = m.to_screen(aff, 12.5, 41.9); marker(fr, xr, yr, t, label='Rome 1870', side='left', size=40, alpha=ease_out((t - tr - 0.2) / 0.4))
    legend(fr, [('Royaume d’Italie, 1861', GOLDF, ease_out((t - tk) / 0.5)), ('Vénétie, 1866', (232, 196, 110), ease_out((t - tv) / 0.5)),
                ('Rome, 1870', (240, 210, 130), ease_out((t - tr) / 0.5))], y0=1470, x=110)
    return fr
t6c = wt('italie', "L'essentiel") - 0.2
fn(t6b, t6c, m_unif, credit=None)
ov(t6b + 0.3, t6c, credit_fn('Carte animée · frontières d’après Cliopatria'))
ov(wt('italie', '1861') - 0.05, wt('italie', '1861') + 2.6, date_stamp(1861, 'ROYAUME D’ITALIE', y=340))
t6d = wt('italie', 'Rome', 2) - 0.2
fn(t6c, t6d, flag_shot([(40, 120, 70), (232, 226, 210), (178, 40, 46)]), credit='Animation · drapeau du royaume d’Italie (sans les armoiries)')
img(t6d, S('france') - 0.05, pick('porta_pia.jpg', 'rome_vue.jpg'), layout='band', z=(1.03, 1.16), c0=(0.45, 0.5), c1=(0.55, 0.45),
    credit='La brèche de la Porta Pia, Rome, 20 septembre 1870' if have('porta_pia.jpg') else 'Rome, Saint-Pierre et le château Saint-Ange · dessin, 1895')
ov(wt('italie', 'capitale') - 0.15, E('italie') + 0.4, tag('ROME, CAPITALE DE L’ITALIE', '1871', y=TAG_Y))

# ================================================================== 7. LA FRANCE
t7a = wt('france', 'En') - 0.2
img(S('france') - 0.05, t7a, pick('garibaldi_nadar.jpg', 'garibaldi_1859_gravure.jpg'), layout='band', band=(200, 1300), z=(1.0, 1.1), c0=(0.5, 0.35),
    credit='Félix Nadar · Garibaldi · photographie' if have('garibaldi_nadar.jpg') else 'Garibaldi · gravure d’après photographie, 1859')
def m_niceg(t, sh):
    m = getmap('italie'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (8.4, 44.6, 1.7), (7.8, 44.8, 1.9))
    tn = wt('france', 'rattachement') - sh.t0 - 0.2
    fr = m.frame(aff, {'it1861': 0.75, 'nicesavoie': ease_out((t - tn) / 0.5)})
    x, y = m.to_screen(aff, *NICE); marker(fr, x, y, t, label='Nice', side='right', size=46)
    x, y = m.to_screen(aff, 6.3, 45.55); map_label(fr, 'SAVOIE', x, y, size=46, tracking=10, alpha=ease_out((t - tn) / 0.5))
    x, y = m.to_screen(aff, 9.4, 45.0); map_label(fr, 'ROYAUME', x, y - 22, size=38, tracking=8, alpha=ease_out(t / 0.5)); map_label(fr, 'DE SARDAIGNE', x, y + 24, size=38, tracking=8, alpha=ease_out(t / 0.5))
    x, y = m.to_screen(aff, 5.2, 46.6); map_label(fr, 'FRANCE', x, y, size=52, tracking=14, alpha=ease_out(t / 0.5), color=(200, 214, 240))
    im = cached('ns', lambda: draw_text_rgba('Nice et la Savoie deviennent françaises', font('corm_i', 46), fill=(200, 214, 240), shadow=10, stroke=1, stroke_fill=(10, 8, 6)))
    paste_rgba(fr, im, W / 2, 1180, ease_out((t - tn - 0.3) / 0.5))
    return fr
t7b = wt('france', 'Pourtant') - 0.2
fn(t7a, t7b, m_niceg, credit=None)
ov(t7a + 0.3, t7b, credit_fn('Carte animée · traité de Turin, 24 mars 1860'))
ov(wt('france', '1860') - 0.05, wt('france', '1860') + 2.4, date_stamp(1860, None, y=340, size=170))
t7c = wt('france', 'proclamation') - 0.15
img(t7b, t7c, pick('napoleon3.jpg', 'napoleon3_buste.jpg'), layout='band', band=(220, 1290), z=(1.0, 1.1), c0=(0.5, 0.3),
    credit='Alexandre Cabanel · Napoléon III · vers 1865' if have('napoleon3.jpg') else 'Napoléon III · buste par Albert Bruce-Joy')
ov(wt('france', '1870') - 0.05, wt('france', '1870') + 2.3, date_stamp(1870, 'CHUTE DE NAPOLÉON III', y=340, sub_size=40))
t7d = wt('france', 'vient') - 0.2
if have('proclamation_1870.jpg'):
    img(t7c, t7d, 'proclamation_1870.jpg', layout='band', z=(1.03, 1.16), c0=(0.45, 0.5), credit='Proclamation de la République à Paris, 4 septembre 1870')
else:
    def m_rep(t, sh):
        fr = blur_bg('gerard_napoleon.jpg', 'grey', 0.22, 16, crop=(0.04, 0.03, 0.96, 0.95)).copy()
        text_lines(fr, t, [('4 SEPTEMBRE 1870', 'cinzel9', 70, GOLD2, 780, 0.0), ('Proclamation de la', 'corm', 64, CREAM, 900, 0.3),
                           ('TROISIÈME RÉPUBLIQUE', 'cinzel9', 70, CREAM, 990, 0.5)])
        return fr
    fn(t7c, t7d, m_rep, credit=None)
img(t7d, S('heritage') - 0.05, pick('dijon_1870.jpg', 'garibaldi_builders.jpg'), mode='color' if have('dijon_1870.jpg') else 'sepia', layout='band', z=(1.03, 1.18), c0=(0.4, 0.5), c1=(0.6, 0.5),
    credit='La bataille de Dijon · peinture, vers 1872' if have('dijon_1870.jpg') else 'Garibaldi · photographie, vers 1860')
ov(wt('france', 'défendre') - 0.15, E('france') + 0.4, tag('ARMÉE DES VOSGES', 'guerre franco-prussienne · 1870 – 1871', y=TAG_Y))

# ================================================================== 8. HÉRITAGE
CAP = (9.46, 41.21)
def m_cap(t, sh):
    m = getmap('caprera'); d = sh.t1 - sh.t0 + sh.xf
    aff = cam_path(m, t, d, (11.5, 41.8, 1.0), (9.6, 41.0, 2.0))
    fr = m.frame(aff)
    x, y = m.to_screen(aff, *CAP); marker(fr, x, y, t, label='Caprera', side='right', size=46, alpha=ease_out((t - 0.6) / 0.4))
    x, y = m.to_screen(aff, 9.0, 40.1); map_label(fr, 'SARDAIGNE', x, y, size=54, tracking=14, alpha=ease_out((t - 0.8) / 0.5))
    x, y = m.to_screen(aff, 9.1, 42.2); map_label(fr, 'Corse', x, y, size=40, f='corm', tracking=0, alpha=ease_out((t - 0.3) / 0.5), color=(200, 186, 160))
    return fr
t8a = wt('heritage', 'où') - 0.2
fn(S('heritage') - 0.05, t8a, m_cap, credit='Carte animée · littoraux actuels')
t8b = wt('heritage', "Aujourd'hui") - 0.2
img(t8a, t8b, pick('garibaldi_vieux.jpg', 'garibaldi_builders.jpg'), layout='band', band=(200, 1300), z=(1.0, 1.12), c0=(0.5, 0.3),
    credit='Garibaldi à la fin de sa vie · photographie' if have('garibaldi_vieux.jpg') else 'Garibaldi · photographie')
ov(wt('heritage', '1882') - 0.05, t8b + 0.1, date_stamp(1882, 'MORT À CAPRERA', y=340))
t8d = wt('heritage', 'reste') - 0.3
if have('statue1.jpg') and have('statue2.jpg'):
    t8c = wt('heritage', 'monuments') - 0.1
    img(t8b, t8c, 'statue1.jpg', layout='band', z=(1.02, 1.14), c0=(0.5, 0.4), credit=STATUE1_CREDIT)
    img(t8c, t8d, 'statue2.jpg', layout='band', z=(1.02, 1.14), c0=(0.5, 0.4), credit=STATUE2_CREDIT)
else:
    MON = [('Nice', 7.27, 43.70, '1891', 'left'), ('Rome', 12.47, 41.89, '1895', 'right'), ('New York', -74.0, 40.73, '1888', 'right'),
           ('Buenos Aires', -58.42, -34.58, '1904', 'right')]
    def m_monde(t, sh):
        m = getmap('monde'); d = sh.t1 - sh.t0 + sh.xf
        aff = cam_path(m, t, d, (-22, -4, 1.04), (-22, -6, 1.0))
        fr = m.frame(aff)
        for i, (nm, lon, lat, sub, side) in enumerate(MON):
            x, y = m.to_screen(aff, lon, lat)
            marker(fr, x, y, t, label=nm, sub=sub, side=side, size=38, alpha=ease_out((t - 0.3 - i * 0.55) / 0.4))
        return fr
    fn(t8b, t8d, m_monde, credit='Carte animée · quelques monuments à Garibaldi dans le monde')
ov(wt('heritage', 'places') - 0.1, t8d + 0.1, tag('PLACES, RUES, MONUMENTS', 'en Italie comme à l’étranger', y=TAG_Y if have('statue1.jpg') else 640))
img(t8d, S('essentiel') - 0.05, 'loforte_portrait.jpg', mode='color', z=(1.05, 1.2), c0=(0.5, 0.35), c1=(0.5, 0.3), credit='Salvatore Lo Forte · Portrait de Giuseppe Garibaldi · 1860')
ov(wt('heritage', 'pères') - 0.15, E('heritage') + 0.4, tag('UN PÈRE FONDATEUR DE L’ITALIE', 'symbole de liberté et d’engagement', y=TAG_Y))

# ================================================================== 9. L'ESSENTIEL
ESS_BG = lambda: blur_bg('loforte_portrait.jpg', 'sepia', 0.22, 16)
t9a = wt('essentiel', 'Un') - 0.3
fn(S('essentiel') - 0.05, t9a, lambda t, sh: ESS_BG().copy(), credit=None)
ov(S('essentiel') - 0.05, t9a + 0.2, big_title(['GIUSEPPE', 'GARIBALDI', '1807 — 1882'], y=700, sizes=(116, 116, 96)))
TL = [(1807, 'Naissance à Nice'), (1834, 'Condamné à mort, il fuit'), (1835, 'Exil en Amérique du Sud'), (1848, 'Retour en Italie'),
      (1860, 'Expédition des Mille'), (1861, 'Royaume d’Italie'), (1870, 'Rome rattachée'), (1882, 'Mort à Caprera')]
fn(t9a, END_CARD, lambda t, sh: timeline_shot((1807, 1882), TL, '1807 — 1882', 'il y a plus de 160 ans', [(1807, None, 'XIXe')], ESS_BG,
                                              hl_years=(1860, 1861), hl_times={1860: wt('essentiel', '1860') - sh.t0, 1861: wt('essentiel', '1861') - sh.t0},
                                              even=True, notes={1807: 'sous Napoléon Ier'})(t, sh), credit=None, xf=0.6)

# ================================================================== ÉCRAN FINAL
END_BG = lambda: blur_bg('loforte_portrait.jpg', 'color', 0.3, 5)
fn(END_CARD, TOTAL, end_card(['GIUSEPPE', 'GARIBALDI'], '1807 — 1882', 'L’un des pères de l’Italie moderne.', END_BG), credit=None, xf=0.01)

# ================================================================== étalonnage
def post(fr, t):
    if t < 0.5:
        fr *= ease_out(t / 0.5)
    w = scene_weight(t, 'origines') * clamp((t - wt('origines', '1834') + 0.5) / 0.5) * clamp((wt('origines', 'réfugie') - t) / 0.5)
    if w > 0:
        lum = fr.mean(axis=2, keepdims=True)
        fr[:] = fr * (1 - 0.5 * w) + lum * 0.5 * w
    for tf in FLASHES:
        dt = t - tf
        if 0 <= dt < 0.35:
            fr += 70 * (1 - dt / 0.35) ** 2
FLASHES = [wt('origines', '1807') - 0.03, wt('mille', '1860') - 0.03, wt('italie', '1861') - 0.03, wt('heritage', '1882') - 0.03]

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
