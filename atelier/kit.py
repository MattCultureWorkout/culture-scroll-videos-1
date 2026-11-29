"""Briques réutilisables d'un film de la collection (graphiques, cartons, frise, écran final).
Tout ce qui est propre à un sujet reste dans film.py ; ce qui sert à plusieurs films vit ici."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from lib import *
from engine import *


def to_f(img_):
    return np.asarray(img_, np.float32)


def blur_bg(name, mode='sepia', dim=0.28, blur=14, crop=None):
    """Fond flou et assombri tiré d'une œuvre (pour cartons et graphiques)."""
    def mk():
        im = treat(name, mode, 1400, crop=crop)
        iw, ih = im.size
        s = max(W / iw, H / ih)
        im = im.resize((int(iw * s) + 1, int(ih * s) + 1), Image.BICUBIC)
        x0, y0 = (im.width - W) // 2, (im.height - H) // 2
        im = im.crop((x0, y0, x0 + W, y0 + H)).filter(ImageFilter.GaussianBlur(blur))
        return to_f(im) * dim
    return cached(('blurbg', name, mode, dim, blur, crop), mk)


def noise_bg(seed=11, tint=(26, 20, 16)):
    def mk():
        rng = np.random.default_rng(seed)
        n = rng.normal(0, 1, (H // 24, W // 24)).astype(np.float32)
        n = np.asarray(Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
        return np.stack([tint[0] + 14 * n, tint[1] + 11 * n, tint[2] + 8 * n], -1)
    return cached(('noisebg', seed, tint), mk)


def card(title, year, y, color=GOLD2, size=54):
    """Cartouche « TITRE  année » qui glisse depuis la gauche."""
    def f(fr, t, dur):
        a = min(ease_out(t / 0.35), 1 - ease_io((t - (dur - 0.3)) / 0.3))
        if a <= 0:
            return
        dx = (1 - ease_out(t / 0.45)) * -80
        def mk():
            ft = font('cinzel9', size)
            tw = int(ft.getlength(title)) + (int(ft.getlength(year)) + 40 if year else 0)
            im = Image.new('RGBA', (tw + 90, int(size * 1.93)), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle([2, 2, im.width - 3, im.height - 3], radius=14, fill=(12, 10, 8, 200), outline=GOLD + (255,), width=3)
            d.text((44, int(size * 0.37)), title, font=ft, fill=CREAM)
            if year:
                d.text((44 + int(ft.getlength(title)) + 40, int(size * 0.37)), year, font=ft, fill=color)
            if im.width > W - 40:
                im = im.resize((W - 40, int(im.height * (W - 40) / im.width)), Image.LANCZOS)
            return im
        im = cached(('card', title, year, size, color), mk)
        paste_rgba(fr, im, W / 2 + dx, y, a)
    return f


def legend(fr, items, y0=300, alpha=1.0, x=120):
    for i, (txt, col, al) in enumerate(items):
        a = alpha * al
        if a <= 0:
            continue
        y = y0 + i * 70
        sw = np.array(col, np.float32)
        fr[int(y - 18):int(y + 18), x:x + 54] = fr[int(y - 18):int(y + 18), x:x + 54] * (1 - a) + sw * a
        im = cached(('leg', txt), lambda: draw_text_rgba(txt, font('cinzel', 40), fill=CREAM, tracking=3, shadow=10, stroke=2, stroke_fill=(10, 8, 6)))
        paste_rgba(fr, im, x + 80 + im.width / 2 - 40, y - 4, a)


def text_lines(fr, t, lines):
    """lines = [(texte, police, taille, couleur, y, t_apparition)]"""
    for txt, f, sz, col, y, t0 in lines:
        a = ease_out((t - t0) / 0.6)
        if a > 0:
            im = cached(('tl', txt, f, sz, col), lambda: draw_text_rgba(txt, font(f, sz), fill=col, shadow=10, stroke=1, stroke_fill=(8, 6, 4)))
            if im.width > W - 40:
                im = cached(('tl2', txt, f, sz, col), lambda: im.resize((W - 40, int(im.height * (W - 40) / im.width)), Image.LANCZOS))
            paste_rgba(fr, im, W / 2, y, a, lerp(1.04, 1.0, ease_out((t - t0) / 0.8)))


def flag_shot(cols, vertical=True, pole=True):
    """Drapeau tricolore qui flotte (bandes verticales)."""
    COLS = [np.array(c, np.float32) for c in cols]
    def fn(t, sh):
        fr = np.zeros((H, W, 3), np.float32)
        yy = np.linspace(0, 1, H)[:, None, None]
        fr += (np.array([18, 20, 26.]) * (1 - yy) + np.array([6, 6, 8.]) * yy)
        hw, hh = W // 2, H // 2
        fx0, fx1, fy0, fy1 = 150, 1010, 640, 1210
        ys, xs = np.mgrid[0:hh, 0:hw].astype(np.float32) * 2
        u = (xs - fx0) / (fx1 - fx0); v = (ys - fy0) / (fy1 - fy0)
        ph = u * 7.5 - t * 4.2 + v * 1.4
        amp = 26 * np.clip(u, 0, 1) ** 0.8
        v2 = v - np.sin(ph) * amp / (fy1 - fy0)
        inside = (u >= 0) & (u <= 1) & (v2 >= 0) & (v2 <= 1)
        band = np.clip((u * 3).astype(int), 0, 2)
        col = np.zeros((hh, hw, 3), np.float32)
        for i in range(3):
            col[band == i] = COLS[i]
        col = col * (0.78 + 0.26 * np.cos(ph + 0.6))[..., None]
        col *= (0.94 + 0.06 * np.sin(xs * 1.7) * np.sin(ys * 1.3))[..., None]
        small = np.zeros((hh, hw, 3), np.float32); small[inside] = col[inside]
        big = np.asarray(Image.fromarray(np.clip(small, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)
        mb = np.asarray(Image.fromarray((inside * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)[..., None] / 255
        a = ease_out(t / 0.6)
        fr = fr * (1 - mb * a) + big * mb * a
        if pole:
            fr[520:1700, 134:150] = np.array([92, 72, 44.]) * np.linspace(1.2, 0.5, 1180)[:, None, None]
        return fr
    return fn


def quad_portraits(items, times, title=None, bg=None):
    """Grille 2×2 de portraits qui apparaissent un par un : items = [(image, nom, rôle, (cx, cy, zoom))]."""
    cells = [(0, 0), (1, 0), (0, 1), (1, 1)]
    CW, CH = 500, 430
    X0, Y0, GAP = 30, 330, 20
    def fn(t, sh):
        fr = (bg.copy() if bg is not None else noise_bg(5, (16, 13, 11)).copy())
        if title:
            im = cached(('qt', title), lambda: gradient_text(title, font('cinzel9', 64), tracking=8, glow=12))
            paste_rgba(fr, im, W / 2, 255, ease_out(t / 0.5))
        for i, (name, nm, role, (cx, cy, z)) in enumerate(items):
            ti = times[i]
            a = ease_out((t - ti) / 0.45)
            if a <= 0:
                continue
            col, row = cells[i]
            x0 = X0 + col * (CW + GAP); y0 = Y0 + row * (CH + GAP)
            src = cached(('qsrc', name), lambda: treat(name, 'sepia', 1600))
            zz = lerp(z * 1.08, z, ease_out((t - ti) / 1.2))
            im = to_f(render_cam(src, (0, 0, CW, CH), zz, cx, cy, out_size=(CW, CH)))
            hl = 1.0
            if i < len(items) - 1 and t > times[i + 1]:
                hl = 0.72
            fr[y0:y0 + CH, x0:x0 + CW] = fr[y0:y0 + CH, x0:x0 + CW] * (1 - a) + im * a * hl
            # gold frame
            g = np.array(GOLD, np.float32)
            for (ya, yb, xa, xb) in [(y0, y0 + 3, x0, x0 + CW), (y0 + CH - 3, y0 + CH, x0, x0 + CW), (y0, y0 + CH, x0, x0 + 3), (y0, y0 + CH, x0 + CW - 3, x0 + CW)]:
                fr[ya:yb, xa:xb] = fr[ya:yb, xa:xb] * (1 - a) + g * a
            def mkn():
                im_ = draw_text_rgba(nm, font('cinzel9', 46), fill=GOLD2, tracking=4, shadow=10, stroke=2, stroke_fill=(10, 8, 6))
                if im_.width - 60 > CW - 20:
                    im_ = im_.resize((CW + 40, int(im_.height * (CW + 40) / im_.width)), Image.LANCZOS)
                return im_
            n_im = cached(('qn', nm), mkn)
            r_im = cached(('qr', role), lambda: draw_text_rgba(role, font('corm_i', 44), fill=CREAM, shadow=10, stroke=1, stroke_fill=(10, 8, 6)))
            paste_rgba(fr, halo(CW, 150, 0.7), x0 + CW / 2, y0 + CH - 50, a)
            paste_rgba(fr, n_im, x0 + CW / 2, y0 + CH - 78, a)
            paste_rgba(fr, r_im, x0 + CW / 2, y0 + CH - 26, a * ease_out((t - ti - 0.2) / 0.4))
        return fr
    return fn


def timeline_shot(span, events, header, sub, centuries, bg_fn, hl_years=(), hl_times=None, ax=360, y_top=470, y_len=760, even=False, notes=None):
    """Frise verticale : events = [(année, libellé)] ; centuries = [(année_frontière, 'XIXe', couleur_avant, couleur_après)]."""
    y0, y1 = span
    def y_of(yr):
        return y_top + (yr - y0) / (y1 - y0) * y_len
    def fn(t, sh):
        fr = bg_fn().copy()
        a0 = ease_out(t / 0.5)
        hd = cached(('tlh', header), lambda: gradient_text(header, font('cinzel9', 76), tracking=6, glow=12))
        paste_rgba(fr, hd, W / 2, 255, a0)
        if sub:
            s_im = cached(('tls', sub), lambda: draw_text_rgba(sub, font('corm_i', 46), fill=CREAM, shadow=8))
            paste_rgba(fr, s_im, W / 2, 335, a0)
        prog = ease_io(t / 1.2)
        ytop, ybot = y_of(y0), y_of(y1)
        cur = ytop + (ybot - ytop) * prog
        fr[int(ytop):int(cur), ax - 4:ax + 4] = np.array([214, 178, 112.])
        if prog > 0.55:
            ac = ease_out((prog - 0.55) / 0.3)
            for (yb, label_before, label_after) in centuries:
                yy = y_of(yb)
                if label_before:
                    for txt, dy in [(label_before, -22), ('siècle', 26)]:
                        im = cached(('cent', txt, 'b'), lambda: draw_text_rgba(txt, font('cinzel', 40), fill=(196, 150, 90), shadow=8))
                        paste_rgba(fr, im, 190, (ytop + yy) / 2 + dy, ac * 0.95)
                if label_after:
                    for txt, dy in [(label_after, -22), ('siècle', 26)]:
                        im = cached(('cent', txt, 'a'), lambda: draw_text_rgba(txt, font('cinzel', 40), fill=(240, 220, 170), shadow=8))
                        paste_rgba(fr, im, 190, (yy + ybot) / 2 + dy, ac * 0.95)
                if y0 < yb < y1:
                    fr[int(yy) - 1:int(yy) + 2, ax - 150:ax - 10] = fr[int(yy) - 1:int(yy) + 2, ax - 150:ax - 10] * (1 - ac) + np.array(CREAM) * ac
                    im = cached(('ycent', yb), lambda: draw_text_rgba(str(yb), font('corm_i', 36), fill=CREAM, shadow=6))
                    paste_rgba(fr, im, ax - 80, yy + 26, ac)
        for i, (yr, lab) in enumerate(events):
            y = y_top + i * y_len / max(1, len(events) - 1) if even else y_of(yr)
            a = ease_out((t - 0.15 - i * 0.16) / 0.35)
            if a <= 0:
                continue
            hi = 0.0
            if yr in hl_years:
                th = (hl_times or {}).get(yr)
                hi = clamp(1 - abs(t - th - 0.4) / 1.2) if th is not None else 1.0
                hi = max(hi, 0.65)
            r = 11 + 6 * hi
            yy = int(y)
            Y, X = np.ogrid[yy - 24:yy + 25, ax - 24:ax + 25]
            dm = ((X - ax) ** 2 + (Y - yy) ** 2) <= r * r
            sl = fr[yy - 24:yy + 25, ax - 24:ax + 25]
            sl[dm] = sl[dm] * (1 - a) + np.array(GOLD2 if hi > 0.2 else CREAM, np.float32) * a
            big = hi > 0.2
            yim = cached(('tly', yr, big), lambda: draw_text_rgba(str(yr), font('cinzel9', 60 if big else 50), fill=GOLD2 if big else (236, 214, 170), shadow=8))
            paste_rgba(fr, yim, ax + 40 + yim.width / 2 - 40, y - 4, a, 1 + 0.06 * hi)
            lim = cached(('tll', lab, big), lambda: draw_text_rgba(lab, font('corm', 50 if big else 46), fill=GOLD2 if big else CREAM, shadow=8))
            paste_rgba(fr, lim, ax + 220 + lim.width / 2 - 40, y + 2, a)
            if notes and yr in notes:
                nim = cached(('tln', notes[yr]), lambda: draw_text_rgba(notes[yr], font('corm_i', 38), fill=(214, 196, 160), shadow=8))
                paste_rgba(fr, nim, ax + 220 + nim.width / 2 - 40, y + 46, a)
        return fr
    return fn


def end_card(lines, dates, tagline, bg_fn, sizes=(120,)):
    """Écran final sans signature : titre, dates, phrase d'accroche."""
    def fn(t, sh):
        fr = bg_fn().copy()
        a1 = ease_out((t - 0.2) / 0.8)
        n = len(lines)
        y = 760 - (n - 1) * 70
        for i, ln in enumerate(lines):
            sz = sizes[min(i, len(sizes) - 1)]
            im = cached(('endl', ln, sz), lambda: gradient_text(ln, font('cinzel9', sz), tracking=10, glow=20))
            if im.width > W - 30:
                im = cached(('endl2', ln, sz), lambda: im.resize((W - 30, int(im.height * (W - 30) / im.width)), Image.LANCZOS))
            paste_rgba(fr, im, W / 2, y, a1, lerp(1.06, 1.0, ease_out(t / 1.4)))
            y += sz * 1.17
        d_im = cached(('endd', dates), lambda: draw_text_rgba(dates, font('cinzel', 76), fill=CREAM, tracking=10, shadow=12))
        paste_rgba(fr, d_im, W / 2, y + 20, ease_out((t - 0.6) / 0.7))
        a2 = ease_out((t - 1.6) / 0.8)
        if a2 > 0:
            lw = int(220 * a2); yl = int(y + 120)
            fr[yl:yl + 3, W // 2 - lw:W // 2 + lw] = fr[yl:yl + 3, W // 2 - lw:W // 2 + lw] * (1 - a2) + np.array(GOLD) * a2
            tg = cached(('endt', tagline), lambda: draw_text_rgba(tagline, font('corm_i', 60), fill=GOLD2, shadow=12))
            if tg.width > W - 60:
                tg = cached(('endt2', tagline), lambda: tg.resize((W - 60, int(tg.height * (W - 60) / tg.width)), Image.LANCZOS))
            paste_rgba(fr, tg, W / 2, yl + 85, a2, lerp(0.95, 1.0, ease_out((t - 1.6) / 0.6)))
        fade = 1 - ease_io((t - (sh.t1 - sh.t0 - 0.9)) / 0.9)
        return fr * fade
    return fn


def cam_path(m, t, d, a, b):
    """Caméra de carte (lon, lat, zoom) interpolée de a à b ; zoom en échelle log."""
    e = ease_io(t / d)
    lon = lerp(a[0], b[0], e); lat = lerp(a[1], b[1], e)
    z = math.exp(lerp(math.log(a[2]), math.log(b[2]), e))
    return m.cam(lon, lat, z)


def scene_weight(t, scene, ramp=0.6):
    a, b = sstart(scene) - 0.3, send(scene) + 0.3
    return clamp((t - a) / ramp) * clamp((b - t) / ramp)


def overlay_routes(fr, draw_fn):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(lay))
    arr = np.asarray(lay, np.float32); al = arr[..., 3:4] / 255
    return fr * (1 - al) + arr[..., :3] * al
