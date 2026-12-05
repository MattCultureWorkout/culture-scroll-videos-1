"""L'INFLATION — Pourquoi tout devient plus cher (première capsule d'économie contemporaine, 05/12/2026).
Direction artistique contemporaine (brief de l'éditeur) : photographies documentaires, typographie Montserrat, accent
jaune « étiquette de prix », fonds neutres sombres ; aucune texture ancienne, aucun ornement, aucun pictogramme.
Caméra : zooms avant, panoramiques latéraux, plans fixes (Guidelines V1.9 § 9). Montants fictifs, conventions françaises."""
import os, sys
sys.path.insert(0, os.environ.get('CW_CODE', '/home/claude/atelier'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from lib import *
from engine import *
from kit import *
from fiche_retenir import fiche

S, E = sstart, send
shots, ovs, LECTURES, NOSUB = [], [], [], []
TAG_Y = 1150
YEL = (255, 204, 38)           # jaune « étiquette de prix »
INK = (16, 17, 20)
WHITE = (250, 250, 247)
RED2 = (255, 92, 80)
NB = ' '
M = lambda size, w=800: font('mont', size, w)

def have(name):
    return os.path.exists(f'{SRC}/{name}')
def fn(t0, t1, f, xf=XF):
    shots.append(FuncShot(t0, t1, f, credit=None, xf=xf))
def ov(t0, t1, f, lecture=None):
    ovs.append(Overlay(t0, t1, f))
    if lecture:
        LECTURES.append((t0, t1, lecture))

# ------------------------------------------------------------------ caméra (repris de Jules César, V1.9 § 9)
def dims(name, crop=None):
    w, h = Image.open(f'{SRC}/{name}').size
    if crop:
        w, h = w * (crop[2] - crop[0]), h * (crop[3] - crop[1])
    return w, h
def cpos(name, crop, fx, fy, sx, sy, z):
    iw, ih = dims(name, crop)
    s = max(W / iw, H / ih) * z
    return ((fx * iw - (sx - 0.5) * W / s) / iw, (fy * ih - (sy - 0.5) * H / s) / ih)
def K(t0, t1, name, a=(0.5, 0.5), at=(0.5, 0.5), z=(1.0, 1.06), dx=0.0, crop=None, **k):
    """Plan : le point a=(fx, fy) de l'image est placé en at=(sx, sy) de l'écran ; zoom avant z0 → z1 ; dx : panoramique."""
    assert z[1] >= z[0], name
    iw, ih = dims(name, crop)
    s0 = max(W / iw, H / ih) * z[0]
    hx, hy = W / 2 / s0 / iw, H / 2 / s0 / ih
    c0 = cpos(name, crop, a[0], a[1], at[0], at[1], z[0])
    c0 = (min(max(c0[0], hx), 1 - hx), min(max(c0[1], hy), 1 - hy))
    sy = 0.5 + (a[1] - c0[1]) * ih * s0 / H
    sx = 0.5 + (a[0] - c0[0]) * iw * s0 / W
    c1 = cpos(name, crop, a[0] + dx, a[1], sx, sy, z[1])
    sh = ImgShot(t0, t1, name, mode='color', z=z, c0=c0, c1=c1, crop=crop, credit=None, ease='io', **k)
    sh.anchor = (a, (sx, sy), dx, crop)
    shots.append(sh)
    return sh

# ------------------------------------------------------------------ éléments graphiques contemporains
def rrect(w, h, r, fill):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=fill)
    return im
def shadowed(im, blur=18, alpha=150, pad=40):
    out = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    a = im.split()[3].point(lambda v: int(v * alpha / 255))
    sh.paste((0, 0, 0, 255), (pad, pad + 8), a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out = Image.alpha_composite(out, sh); out.alpha_composite(im, (pad, pad))
    return out
def pill(text, size=64, bg=YEL, fg=INK, padx=34, pady=18, w=900):
    """Étiquette pleine (fond jaune, texte sombre) : le « prix » ou le mot-clé."""
    f = M(size, w)
    tw = int(f.getlength(text)); asc, desc = f.getmetrics()
    im = rrect(tw + 2 * padx, asc + desc + 2 * pady - 8, 14, bg + (255,))
    ImageDraw.Draw(im).text((padx, pady - 6), text, font=f, fill=fg)
    return shadowed(im)
def arrow(up=True, size=46, col=WHITE):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    s = size
    if up:
        d.polygon([(s * 0.5, 0), (s, s * 0.5), (s * 0.66, s * 0.5), (s * 0.66, s), (s * 0.34, s), (s * 0.34, s * 0.5), (0, s * 0.5)], fill=col)
    else:
        d.polygon([(s * 0.5, s), (s, s * 0.5), (s * 0.66, s * 0.5), (s * 0.66, 0), (s * 0.34, 0), (s * 0.34, s * 0.5), (0, s * 0.5)], fill=col)
    return im
def text_im(text, size, w=800, col=WHITE, tracking=0, shadow=12):
    return draw_text_rgba(text, M(size, w), fill=col, tracking=tracking, shadow=shadow, shadow_alpha=200, stroke=1, stroke_fill=(0, 0, 0))
def shade(fr, y0, y1, k=0.55, feather=160):
    """Assombrissement localisé (bande horizontale) pour la lisibilité d'une surimpression."""
    y = np.arange(H, dtype=np.float32)
    m = np.clip(np.minimum(y - (y0 - feather), (y1 + feather) - y) / feather, 0, 1)
    fr *= (1 - k * m)[:, None, None]

def tag(text, sub=None, y=TAG_Y, size=70):
    """Mot-clé : capitales Montserrat blanches, filet jaune, éventuellement une ligne secondaire."""
    def f(fr, t, dur):
        a = min(ease_out(t / 0.35), 1 - ease_io((t - (dur - 0.35)) / 0.35))
        if a <= 0:
            return
        im = cached(('tag', text, size), lambda: text_im(text, size, 800, WHITE, tracking=3, shadow=16))
        if im.width > W - 40:
            im = cached(('tag2', text, size), lambda: im.resize((W - 40, int(im.height * (W - 40) / im.width)), Image.LANCZOS))
        paste_rgba(fr, halo(min(W, im.width + 80), size * 2.8, 0.7), W / 2, y + (24 if sub else 0), a)
        paste_rgba(fr, im, W / 2 + 30 * (1 - ease_out(t / 0.5)), y, a)
        lw = int(min(im.width / 2 - 40, 220) * ease_out((t - 0.15) / 0.45))
        if lw > 2:
            yy = int(y + size * 0.62)
            fr[yy:yy + 6, W // 2 - lw:W // 2 + lw] = np.array(YEL, np.float32) * a + fr[yy:yy + 6, W // 2 - lw:W // 2 + lw] * (1 - a)
        if sub:
            s_im = cached(('tags', sub), lambda: text_im(sub, 44, 500, (235, 235, 230)))
            paste_rgba(fr, s_im, W / 2, y + size * 1.15, a * ease_out((t - 0.25) / 0.4))
    return f
def lab(t0, t1, text, sub=None, y=TAG_Y, size=70):
    ov(t0, t1, tag(text, sub, y, size), text + ' ' + (sub or ''))

# ------------------------------------------------------------------ étiquette de prix 100 € → 110 € (même photographie)
def prix_fn(t_100, t_110, x=W / 2, y=560):
    def f(fr, t, dur):
        T = t + t_100 - 0.1                      # temps absolu (l'overlay commence à t_100 - 0.1)
        a = min(ease_out(t / 0.3), 1 - ease_io((t - (dur - 0.4)) / 0.4))
        if a <= 0:
            return
        shade(fr, y - 90, y + 90, 0.3 * a)
        k = ease_io((T - t_110 + 0.05) / 0.35)
        if k < 1:
            p1 = cached(('px', 100), lambda: pill(f'100{NB}€', 120, bg=INK, fg=YEL))
            paste_rgba(fr, p1, x, y - 60 * k, a * (1 - k), (1 + 0.08 * math.exp(-t * 9)) * (1 - 0.1 * k))
        if k > 0:
            p2 = cached(('px', 110), lambda: pill(f'110{NB}€', 120, bg=INK, fg=YEL))
            paste_rgba(fr, p2, x, y + 60 * (1 - k), a * k, 1 + 0.1 * math.exp(-max(0, T - t_110) * 7))
            c = cached(('pxc',), lambda: pill(f'+10{NB}%', 52, bg=RED2, fg=WHITE))
            paste_rgba(fr, c, x + 250, y - 92, a * ease_out((T - t_110 - 0.2) / 0.4))
    return f

# ------------------------------------------------------------------ « +5 % en un an »
def cinq_fn(fr, t, dur):
    a = min(ease_out(t / 0.35), 1 - ease_io((t - (dur - 0.4)) / 0.4))
    if a <= 0:
        return
    shade(fr, 360, 640, 0.45 * a)
    p = cached(('cinq',), lambda: pill(f'5{NB}%', 150))
    paste_rgba(fr, p, W / 2, 450, a, 1 + 0.1 * math.exp(-t * 8))
    s = cached(('cinqs',), lambda: text_im('EN UN AN', 64, 800, WHITE, tracking=6))
    paste_rgba(fr, s, W / 2, 610, a * ease_out((t - 0.3) / 0.4))

# ------------------------------------------------------------------ épargne : le montant reste, ce qu'il permet d'acheter diminue
def epargne_fn(t_reste, t_moins, t_fin):
    def f(fr, t, dur):
        T = t + t_reste - 0.1
        a = min(ease_out(t / 0.35), 1 - ease_io((t - (dur - 0.4)) / 0.4))
        if a <= 0:
            return
        shade(fr, 300, 760, 0.55 * a)
        s0 = cached(('ep0',), lambda: text_im('SUR LE COMPTE', 40, 700, (225, 225, 220), tracking=5))
        paste_rgba(fr, s0, W / 2, 330, a)
        p = cached(('ep1',), lambda: pill(f'1\u00a0000{NB}€', 120))
        paste_rgba(fr, p, W / 2, 440, a)
        b = ease_out((T - t_moins + 0.2) / 0.5)
        if b > 0:
            s1 = cached(('ep2',), lambda: text_im('CE QU’ILS PERMETTENT D’ACHETER', 40, 700, (225, 225, 220), tracking=3))
            paste_rgba(fr, s1, W / 2, 600, a * b)
            frac = 1 - 0.32 * ease_io((T - t_moins - 0.3) / max(0.5, t_fin - t_moins - 0.3))
            x0, bw, y0 = 190, W - 380, 662
            fr[y0:y0 + 34, x0:x0 + bw] = fr[y0:y0 + 34, x0:x0 + bw] * (1 - 0.35 * a * b) + 255 * 0.35 * a * b
            fr[y0:y0 + 34, x0:x0 + int(bw * frac)] = np.array(YEL, np.float32) * a * b + fr[y0:y0 + 34, x0:x0 + int(bw * frac)] * (1 - a * b)
            ar = cached(('epd',), lambda: arrow(False, 44, RED2))
            paste_rgba(fr, ar, x0 + bw * frac + 40, y0 + 17, a * clamp((T - t_moins - 0.6) / 0.4))
    return f

# ------------------------------------------------------------------ chaîne : taux ↑ → crédit plus cher → demande ↓ → hausse des prix ralentie
def chaine_fn(times, t_start):
    steps = [('TAUX D’INTÉRÊT', True), ('CRÉDIT PLUS CHER', None), ('DEMANDE', False), ('HAUSSE DES PRIX RALENTIE', None)]
    def f(fr, t, dur):
        T = t + t_start
        a = 1 - ease_io((t - (dur - 0.45)) / 0.45)
        y0, dy = 300, 150
        n_vis = sum(1 for tt in times if T >= tt - 0.15)
        if n_vis == 0:
            return
        shade(fr, y0 - 60, y0 + dy * (n_vis - 1) + 60, 0.55 * a * ease_out((T - times[0] + 0.15) / 0.4))
        for i, ((txt, up), tt) in enumerate(zip(steps, times)):
            b = ease_out((T - tt + 0.15) / 0.45) * a
            if b <= 0:
                continue
            y = y0 + i * dy
            hi = i == n_vis - 1
            im = cached(('ch', txt, hi), lambda: (pill(txt, 54) if hi else text_im(txt, 54, 800, WHITE, tracking=2)))
            extra = 70 if up is not None else 0
            cx = W / 2 - extra / 2
            paste_rgba(fr, im, cx + 40 * (1 - b), y, b)
            if up is not None:
                ar = cached(('cha', up), lambda: arrow(up, 52, YEL if up else RED2))
                paste_rgba(fr, ar, cx + im.width / 2 + 10, y, b)
            if i > 0:
                yy = int(y - dy / 2)
                c = cached(('chv',), lambda: arrow(False, 40, (235, 235, 230)))
                paste_rgba(fr, c, W / 2, yy, b * 0.9)
    return f

# ------------------------------------------------------------------ « l'inflation baisse ≠ les prix baissent »
def confusion_fn(fr, t, dur):
    a = min(ease_out(t / 0.35), 1 - ease_io((t - (dur - 0.4)) / 0.4))
    if a <= 0:
        return
    shade(fr, 330, 700, 0.55 * a)
    l1 = cached(('cf1',), lambda: text_im('INFLATION EN BAISSE', 62, 800, WHITE, tracking=2))
    paste_rgba(fr, l1, W / 2, 400, a)
    ne = cached(('cf2',), lambda: pill('≠', 80, bg=RED2, fg=WHITE, padx=40, pady=8))
    paste_rgba(fr, ne, W / 2, 515, a * ease_out((t - 0.5) / 0.4))
    l2 = cached(('cf3',), lambda: text_im('PRIX EN BAISSE', 62, 800, WHITE, tracking=2))
    paste_rgba(fr, l2, W / 2, 630, a * ease_out((t - 0.9) / 0.4))

# ------------------------------------------------------------------ boucle finale : 100 € → 110 € → 112,20 €
def boucle_fn(t_start, times):
    rows = [('AU DÉPART', f'100{NB}€', None, 100.0), ('ANNÉE 1', f'110{NB}€', f'+10{NB}%', 110.0), ('ANNÉE 2', f'112,20{NB}€', f'+2{NB}%', 112.2)]
    def f(fr, t, dur):
        T = t + t_start
        a = 1 - ease_io((t - (dur - 0.45)) / 0.45)
        n_vis = sum(1 for tt in times if T >= tt - 0.15)
        if n_vis == 0:
            return
        y0, dy = 330, 215
        shade(fr, y0 - 110, y0 + dy * 2 + 80, 0.62 * a * ease_out((T - times[0] + 0.2) / 0.5))
        x0, bmax = 90, 560
        for i, ((lbl, val, chip, v), tt) in enumerate(zip(rows, times)):
            b = ease_out((T - tt + 0.15) / 0.45) * a
            if b <= 0:
                continue
            y = y0 + i * dy
            hi = i == n_vis - 1
            l = cached(('bl', lbl), lambda: text_im(lbl, 42, 700, (230, 230, 225), tracking=4))
            paste_tl(fr, l, x0 - 40, y - 112, b)
            if chip:
                c = cached(('bc', chip), lambda: pill(chip, 40, bg=RED2, fg=WHITE, padx=22, pady=12))
                paste_tl(fr, c, x0 + l.width - 60, y - 112 + (l.height - c.height) / 2, b * ease_out((T - tt - 0.4) / 0.4))
            g = ease_out((T - tt) / 0.7)
            bw = int(bmax * (v / 112.2) * max(g, 0))
            col = np.array(YEL if hi else (165, 165, 160), np.float32)
            fr[y - 6:y + 50, x0:x0 + bw] = col * b + fr[y - 6:y + 50, x0:x0 + bw] * (1 - b)
            pv = cached(('bv', val), lambda: text_im(val, 76, 900, WHITE))
            paste_tl(fr, pv, x0 + bmax + 30 - 40, y + 22 - pv.height / 2, b)
    return f

# ------------------------------------------------------------------ « Objectif de la BCE : 2 % »
def objectif_fn(fr, t, dur):
    a = min(ease_out(t / 0.35), 1 - ease_io((t - (dur - 0.4)) / 0.4))
    if a <= 0:
        return
    shade(fr, 1000, 1200, 0.5 * a)
    l = cached(('ob1',), lambda: text_im('Objectif de la BCE', 56, 600, WHITE))
    paste_rgba(fr, l, W / 2, 1040, a)
    p = cached(('ob2',), lambda: pill(f'2{NB}%', 110))
    paste_rgba(fr, p, W / 2, 1160, a * ease_out((t - 0.3) / 0.4), 1 + 0.08 * math.exp(-max(0, t - 0.3) * 8))

# ------------------------------------------------------------------ « 2022 »
def annee_fn(fr, t, dur):
    a = min(ease_out(t / 0.3), 1 - ease_io((t - (dur - 0.4)) / 0.4))
    if a <= 0:
        return
    shade(fr, 360, 560, 0.4 * a)
    p = cached(('an',), lambda: text_im('2022', 170, 900, WHITE, tracking=6, shadow=20))
    paste_rgba(fr, p, W / 2, 450, a, 1 + 0.06 * math.exp(-t * 8))
    lw = int(150 * ease_out((t - 0.2) / 0.4))
    fr[548:554, W // 2 - lw:W // 2 + lw] = np.array(YEL, np.float32)

# ------------------------------------------------------------------ mini-générique : affiche de documentaire contemporain
HERO = 'c_chariots_nuit.jpg'
HERO_CAM = dict(a=(0.7, 0.55), at=(0.5, 0.55))
def generique(fr, t, dur):
    if t > 3.2:
        return
    fade = 1 - ease_io((t - 2.35) / 0.6)
    if fade <= 0:
        return
    y = np.arange(H, dtype=np.float32)
    fr *= (1 - 0.74 * fade * np.clip(1 - (y - 160) / 760, 0, 1) ** 1.1)[:, None, None]
    a = ease_out(t / 0.35) * fade
    tt = cached(('gt',), lambda: text_im('L’INFLATION', 128, 900, WHITE, tracking=4, shadow=22))
    paste_rgba(fr, tt, W / 2, 300, a, lerp(1.04, 1.0, ease_out(t / 1.2)))
    lw = int(170 * ease_out((t - 0.25) / 0.6))
    if lw > 2:
        fr[392:400, W // 2 - lw:W // 2 + lw] = np.array(YEL, np.float32) * fade + fr[392:400, W // 2 - lw:W // 2 + lw] * (1 - fade)
    st = cached(('gst',), lambda: text_im('Pourquoi tout devient plus cher', 56, 600, (244, 244, 240)))
    paste_rgba(fr, st, W / 2, 460, ease_out((t - 0.3) / 0.5) * fade)

# ================================================================== PLANS (calés sur la voix)
w = wt
# 1. ACCROCHE — la même photographie : 100 € puis 110 €
# V2 : 110 € et +10 % restent lisibles ≈ 3 s (bascule sur « il te faut », sans rien dévoiler plus tôt) ; plan prolongé
t1 = w('accroche', "l'économie,") - 0.1
K(0, t1, HERO, z=(1.0, 1.1), **HERO_CAM)
ov(0, 3.2, generique)
ov(w('accroche', '100') - 0.1, t1 + 0.2, prix_fn(w('accroche', '100'), w('accroche', 'faut') - 0.1), f'100 € 110 €')
t2 = w('accroche', "d'inflation") - 0.15
K(t1, t2, 'c_port_rotterdam.jpg', a=(0.5, 0.5), z=(1.0, 1.05), dx=0.08)
t3 = S('mesure') - 0.25
K(t2, t3, 'c_rayon_client.jpg', a=(0.5, 0.55), z=(1.02, 1.08))
lab(w('accroche', "d'inflation") - 0.05, t3 + 0.2, 'INFLATION', None, y=360, size=96)

# 2. LA MESURE — rayons, produits, prix
t4 = w('mesure', 'En') - 0.2
K(t3, t4, 'c_rayon_conserves.jpg', a=(0.4, 0.5), z=(1.0, 1.04), dx=0.12)
t5 = w('mesure', 'Si') - 0.25
K(t4, t5, 'c_panier.jpg', a=(0.55, 0.5), z=(1.0, 1.07))
t6 = S('couts') - 0.25
K(t5, t6, 'c_marche.jpg', a=(0.5, 0.6), z=(1.25, 1.3))
ov(w('mesure', '5') - 0.1, w('mesure', '5', 2) + 0.9, cinq_fn, '5 % EN UN AN')

# 3. COÛTS DE PRODUCTION — le boulanger
t7 = w('couts', "L'une") - 0.2
K(t6, t7, 'c_baguettes_prix.jpg', a=(0.5, 0.45), z=(1.0, 1.06))
t8 = w('couts', 'Si') - 0.2
K(t7, t8, 'c_boulangers.jpg', a=(0.5, 0.45), z=(1.0, 1.06), dx=0.05)
lab(w('couts', 'coûts') - 0.2, t8 + 1.3, 'COÛTS DE PRODUCTION', None, y=330, size=72)
t9 = w('couts', "l'électricité") - 0.15
K(t8, t9, 'c_four.jpg', a=(0.66, 0.42), at=(0.55, 0.42), z=(1.0, 1.05))
t10 = w('couts', 'augmenter') - 0.2
K(t9, t10, 'c_croissants_four.jpg', a=(0.5, 0.5), z=(1.0, 1.07))
t11 = S('demande') - 0.2
K(t10, t11, 'c_baguettes_marche.jpg', a=(0.62, 0.5), z=(1.0, 1.06), dx=-0.05)

# 4. OFFRE ET DEMANDE
t12 = w('demande', 'lorsque') - 0.2
K(t11, t12, 'c_caisses.jpg', a=(0.5, 0.5), z=(1.0, 1.05), dx=0.08)
lab(w('demande', "l'offre") - 0.15, t12 + 1.0, 'OFFRE ET DEMANDE', None, y=330, size=76)
t13 = w('demande', 'disponible') - 0.2
K(t12, t13, 'c_caisses_foule.jpg', a=(0.62, 0.5), z=(1.08, 1.12), dx=-0.06)
t14 = S('covid') - 0.2
K(t13, t14, 'c_rayons_vides2.jpg', a=(0.5, 0.5), z=(1.0, 1.06))

# 5. COVID — pénuries du printemps 2020 (photographie authentique), reprise de la consommation, usines au ralenti
t15 = w('covid', 'consommation') - 0.3
K(t14, t15, 'c_rayons_vides.jpg', a=(0.5, 0.5), z=(1.0, 1.06), dx=0.05)
t16 = w('covid', 'alors') - 0.2
K(t15, t16, 'c_terrasse.jpg', a=(0.5, 0.5), z=(1.0, 1.06))
t17 = w('covid', 'Face') - 0.2
K(t16, t17, 'c_usine.jpg', a=(0.5, 0.5), z=(1.0, 1.06))
t18 = w('covid', 'vendeurs') - 0.3
K(t17, t18, 'c_port_lb.jpg', a=(0.5, 0.5), z=(1.0, 1.06), dx=0.06)
t19 = S('ukraine') - 0.15
K(t18, t19, 'c_port_nuit.jpg', a=(0.5, 0.5), z=(1.04, 1.1))

# 6. UKRAINE 2022 — énergie, blé, transport (aucune image de combat)
t20 = w('ukraine', 'contribué') - 0.2
K(t19, t20, 'c_moisson.jpg', a=(0.55, 0.5), z=(1.0, 1.06), dx=0.06)
ov(w('ukraine', '2022') - 0.1, w('ukraine', '2022') + 2.4, annee_fn, '2022')
t21 = w('ukraine', 'et', 1) - 0.1
K(t20, t21, 'c_flamme.jpg', a=(0.48, 0.55), z=(1.0, 1.06))
t22 = S('pouvoir') - 0.2
K(t21, t22, 'c_ble.jpg', a=(0.5, 0.55), z=(1.0, 1.06))

# 7. POUVOIR D'ACHAT
t23 = w('pouvoir', 'Si') - 0.2
K(t22, t23, 'c_pieces_ticket.jpg', a=(0.45, 0.5), z=(1.0, 1.06))
t24 = w('pouvoir', "C'est") - 0.2
K(t23, t24, 'c_rayon_sombre.jpg', a=(0.62, 0.5), z=(1.0, 1.06))
t25 = S('epargne') - 0.2
K(t24, t25, 'c_tiroir_euros.jpg', a=(0.5, 0.5), z=(1.0, 1.06))
lab(w('pouvoir', 'pouvoir') - 0.4, t25 + 0.8, 'POUVOIR D’ACHAT', None, y=330, size=82)

# 8. ÉPARGNE — 1 000 € restent 1 000 €
t26 = S('bce') - 0.25
K(t25, t26, 'c_piece_euro.jpg', a=(0.5, 0.5), z=(1.0, 1.07))
ov(w('epargne', '1') - 0.1, t26 + 0.2, epargne_fn(w('epargne', '1'), w('epargne', 'mais'), w('epargne', 'rien.')),
   'SUR LE COMPTE 1 000 € CE QU’ILS PERMETTENT D’ACHETER')

# 9. LA BCE
t27 = w('bce', 'Banque') - 0.3
K(t26, t27, 'c_bce_soir.jpg', a=(0.5, 0.5), z=(1.0, 1.05), dx=0.04)
t28 = S('taux') - 0.2
K(t27, t28, 'c_bce.jpg', a=(0.5, 0.4), z=(1.0, 1.06))
lab(w('bce', 'BCE.') - 0.1, w('bce', 'Lorsque') + 1.9, 'BCE', 'Banque centrale européenne · Francfort', y=330, size=96)
lab(w('bce', 'taux') - 0.1, w('taux', 'pourcentage') + 0.6, 'TAUX D’INTÉRÊT', None, y=330, size=76)

# 10. LES TAUX — crédit, logement, consommation, investissement
t29 = w('taux', 'augmentant') - 0.35
K(t28, t29, 'c_contrat.jpg', a=(0.5, 0.62), z=(1.3, 1.4))   # V2 : l'emprunt (contrat de prêt à signer) au lieu des grues
t30 = w('taux', 'ménages') - 0.35
K(t29, t30, 'c_logements.jpg', a=(0.5, 0.5), z=(1.0, 1.06))
t31 = w('taux', 'investissent') - 0.25
K(t30, t31, 'c_caisses.jpg', a=(0.3, 0.5), z=(1.1, 1.15), dx=0.05)
t32 = w('taux', 'demande') - 0.3
K(t31, t32, 'c_chantier.jpg', a=(0.5, 0.5), z=(1.0, 1.06))
t33 = w('taux', "L'objectif") - 0.25
K(t32, t33, 'c_rayon_client.jpg', a=(0.5, 0.55), z=(1.1, 1.14), dx=-0.04)
CH_T = [w('taux', 'augmentant'), w('taux', 'crédit'), w('taux', 'demande'), w('taux', 'freiner')]
ov(CH_T[0] - 0.2, t33 + 0.2, chaine_fn(CH_T, CH_T[0] - 0.2), 'TAUX D’INTÉRÊT CRÉDIT PLUS CHER DEMANDE HAUSSE DES PRIX RALENTIE')
t34 = S('confusion') - 0.25
K(t33, t34, 'c_bce_soir.jpg', a=(0.55, 0.5), z=(1.12, 1.18), dx=-0.03)
ov(w('taux', '2') - 1.2, t34 + 0.2, objectif_fn, 'Objectif de la BCE 2 %')

# 11. LA CONFUSION — puis la boucle : le même chariot
t35 = w('confusion', 'Reprenons') - 0.25
K(t34, t35, 'c_baguettes_prix.jpg', a=(0.5, 0.5), z=(1.12, 1.18), dx=0.04)
ov(w('confusion', 'Quand') - 0.1, t35 + 0.2, confusion_fn, 'INFLATION EN BAISSE ≠ PRIX EN BAISSE')
t36 = S('retenir') - 0.3
K(t35, t36, HERO, z=(1.0, 1.08), **HERO_CAM)
B_T = [w('confusion', '100'), w('confusion', '110'), w('confusion', '112,20')]
ov(B_T[0] - 0.3, t36 + 0.2, boucle_fn(B_T[0] - 0.3, B_T), 'AU DÉPART 100 € ANNÉE 1 110 € +10 % ANNÉE 2 112,20 € +2 %')

# 12. CE QU'IL FAUT RETENIR — dernière image (sans sous-titres)
FICHE = [('L’INFLATION', 'Hausse générale et durable des prix', ('retenir', "L'inflation")),
         ('SES CAUSES', 'Coûts de production en hausse ou\ndemande supérieure à l’offre', ('retenir', 'Elle')),
         ('LE POUVOIR D’ACHAT', 'Il diminue si les revenus\nne suivent pas les prix', ('retenir', 'réduit')),
         ('LE RÔLE DE LA BCE', 'Elle peut agir sur les taux d’intérêt', ('retenir', 'BCE')),
         ('ATTENTION', 'Une baisse de l’inflation ne signifie pas\nforcément une baisse des prix', ('retenir', 'baisse'))]
m_fiche = fiche(nom='', dates='', role='', etapes=FICHE, message=None, fond=HERO, fond_cadre=(1.15, 0.72, 0.55),
                couleurs={'or': YEL, 'or_clair': YEL, 'creme': (238, 238, 234), 'axe': (120, 120, 116),
                          'fond': ((30, 31, 34), (14, 15, 17)), 'teinte_fond': (0.9, 0.92, 0.95)},
                polices={'titre': ('mont', 66, 800), 'date': ('mont', 48, 800), 'txt': ('mont', 44, 500)},
                titre='Ce qu’il faut retenir.', interligne=54, frise=(100, 470, 255))
fn(t36, TOTAL, m_fiche, xf=0.5)
NOSUB.append((t36, TOTAL))

# ================================================================== étalonnage : léger, contemporain
def post(fr, t):
    if t < 0.4:
        fr *= ease_out(t / 0.4)

CHUNKS = [c for c in build_chunks() if not any(a <= c['s'] < b for a, b in NOSUB)]
film = Film(shots, ovs, CHUNKS, post=[post], vignette={'strength': 0.3, 'bottom': 0.07, 'top': 0.05})

def verifier_camera():
    pb = []
    for s in shots:
        if not hasattr(s, 'anchor'):
            continue
        (fx, fy), (sx, sy), dx, crop = s.anchor
        iw, ih = dims(s.name, crop)
        ys = []
        for e in (0.0, 0.25, 0.5, 0.75, 1.0):
            z = lerp(s.z[0], s.z[1], e); cx = lerp(s.c0[0], s.c1[0], e); cy = lerp(s.c0[1], s.c1[1], e)
            a, _, c, _, ee, f = cam_affine(iw, ih, (0, 0, W, H), z, cx, cy)
            ys.append((fy * ih - f) / ee)
        if max(ys) - min(ys) > 30:
            pb.append(f'{s.name} {s.t0:.1f}s : dérive verticale {max(ys) - min(ys):.0f} px')
        if abs(ys[0] - sy * H) > 60:
            pb.append(f'{s.name} {s.t0:.1f}s : point visé à {ys[0]:.0f} px au lieu de {sy * H:.0f} (bord de l’image)')
    return pb

# ================================================================== vignette indépendante (affiche)
def VIGNETTE(fr):
    src = treat(HERO, 'color', 3000)
    im = np.asarray(render_cam(src, (0, 0, W, H), 1.12, 0.5, 0.58), np.float32)
    y = np.arange(H, dtype=np.float32)
    dark = (1 - 0.7 * np.clip((y - 1050) / 500, 0, 1))[:, None, None]
    fr[:] = im * dark
    t1 = text_im('L’INFLATION', 150, 900, WHITE, tracking=4, shadow=24)
    paste_rgba(fr, t1, W / 2, 1450)
    fr[1548:1556, W // 2 - 200:W // 2 + 200] = np.array(YEL, np.float32)
    st = text_im('Pourquoi tout devient plus cher', 58, 600, (240, 240, 236))
    paste_rgba(fr, st, W / 2, 1625)
    p = pill(f'100{NB}€ → 110{NB}€', 70)
    paste_rgba(fr, p, W / 2, 1280)

if __name__ == '__main__':
    print('shots', len(shots), 'overlays', len(ovs), 'total', round(TOTAL, 2))
    ss = sorted(shots, key=lambda s: s.t0)
    for a_, b_ in zip(ss, ss[1:]):
        if b_.t0 > a_.t1 + 1e-3:
            print('GAP', round(a_.t1, 2), round(b_.t0, 2))
        if b_.t0 < a_.t1 - 1e-3:
            print('OVERLAP', round(a_.t1, 2), round(b_.t0, 2))
        if b_.t0 - a_.t0 < 1.0:
            print('COURT', round(a_.t0, 2), round(b_.t0 - a_.t0, 2), getattr(a_, 'name', ''))
    for s in ss:
        if hasattr(s, 'name') and not have(s.name):
            print('MISSING', s.name)
    for p in verifier_camera():
        print('CAMÉRA', p)
    for t0, t1, txt in sorted(LECTURES):
        mots = len([m for m in txt.split() if m not in ('«', '»', '·', ':', '≠')]); mini = max(2.0, 0.5 + 0.3 * mots)
        if t1 - t0 < mini:
            print(f'LECTURE {t0:6.1f}s  {t1 - t0:.1f} s < {mini:.1f} s  « {txt} »')
