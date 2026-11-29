"""Shot / overlay engine and frame compositor."""
import json, math, re, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from lib import *

XF = 0.32  # default crossfade

# ------------------------------------------------------------------ timeline
TIM = json.load(open(f'{WORK}/vo/timing.json'))
ORDER = list(TIM.keys())
START = 0.7
SCENE_GAP = {k: 0.45 for k in ORDER}
SCENE_GAP['intro'] = 0.75      # let the title breathe
SCENE_GAP['sombre'] = 0.6
SCENE_GAP['heritage'] = 0.6
SCENE_START = {}
_t = START
for k in ORDER:
    SCENE_START[k] = _t
    _t += TIM[k]['dur'] + SCENE_GAP[k]
VO_END = _t - SCENE_GAP[ORDER[-1]]
END_CARD = VO_END + 0.9
TOTAL = END_CARD + 5.6

def norm(s):
    s = unicodedata.normalize('NFD', s.lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')

def wt(scene, needle, occ=1, end=False):
    """Global time of the occ-th word in scene containing needle."""
    n = norm(needle).strip(".,?:;!")
    for exact in (True, False):
        k = 0
        for w in TIM[scene]['words']:
            ww = norm(w['w']).strip(".,?:;!")
            if (ww == n) if exact else (n in ww):
                k += 1
                if k == occ:
                    return SCENE_START[scene] + (w['e'] if end else w['s'])
    raise KeyError((scene, needle, occ))

def sstart(scene):
    return SCENE_START[scene]
def send(scene):
    return SCENE_START[scene] + TIM[scene]['dur']

# ------------------------------------------------------------------ shots
class Shot:
    t0 = 0; t1 = 0; xf = XF; credit = None
    def render(self, t):  # local time since t0
        raise NotImplementedError

class ImgShot(Shot):
    def __init__(self, t0, t1, name, mode='sepia', layout='cover', z=(1.0, 1.12), c0=(0.5, 0.5), c1=None,
                 credit=None, band=None, gamma=1.0, crop=None, ease='io', xf=XF, bgdim=0.42, feather=170):
        self.t0, self.t1, self.xf = t0, t1, xf
        self.name, self.mode, self.layout = name, mode, layout
        self.z, self.c0, self.c1 = z, c0, c1 or c0
        self.credit, self.crop, self.gamma, self.ease, self.bgdim = credit, crop, gamma, ease, bgdim
        self.band, self.feather = band, feather
        self._img = None

    def _prep(self):
        if self._img is not None:
            return
        src = Image.open(f'{SRC}/{self.name}')
        iw, ih = src.size
        if self.crop:
            iw, ih = iw * (self.crop[2] - self.crop[0]), ih * (self.crop[3] - self.crop[1])
        zmax = max(self.z)
        if self.layout == 'cover':
            self.rect = (0, 0, W, H)
        else:
            asp = iw / ih
            if self.band:
                y0, y1 = self.band
            else:
                h = min(1250, W / asp * 1.06 + 2 * 60)
                cy = 800
                y0, y1 = cy - h / 2, cy + h / 2
            self.rect = (0, y0, W, y1 - y0)
            self.mask = band_mask(y0, y1, self.feather)
        rw, rh = self.rect[2], self.rect[3]
        need = max(rw / iw, rh / ih) * zmax
        long_side = int(min(6500, max(iw, ih) * need * 0.92))
        self._img = treat(self.name, self.mode, min_long=max(1400, long_side), gamma=self.gamma, crop=self.crop)
        if self.layout != 'cover':
            small = self._img.copy(); small.thumbnail((700, 700))
            small = small.filter(ImageFilter.GaussianBlur(18))
            a = np.asarray(small, np.float32) * self.bgdim
            self._bg = Image.fromarray(a.astype(np.uint8))

    def render(self, t):
        self._prep()
        d = max(0.01, self.t1 - self.t0 + self.xf)
        p = t / d
        e = ease_io(p) if self.ease == 'io' else p if self.ease == 'lin' else ease_out(p)
        z = lerp(self.z[0], self.z[1], e)
        cx = lerp(self.c0[0], self.c1[0], e); cy = lerp(self.c0[1], self.c1[1], e)
        fg = np.asarray(render_cam(self._img, self.rect, z, cx, cy), np.float32)
        if self.layout == 'cover':
            return fg
        bgz = 1.05 + 0.05 * e
        bg = render_cam(self._bg, (0, 0, W // 4, H // 4), bgz, 0.5 + (cx - 0.5) * 0.3, 0.5, out_size=(W // 4, H // 4))
        bg = np.asarray(bg.resize((W, H), Image.BILINEAR), np.float32)
        return bg * (1 - self.mask) + fg * self.mask

class FuncShot(Shot):
    def __init__(self, t0, t1, fn, credit=None, xf=XF):
        self.t0, self.t1, self.fn, self.credit, self.xf = t0, t1, fn, credit, xf
    def render(self, t):
        return self.fn(t, self)

# ------------------------------------------------------------------ overlays
class Overlay:
    def __init__(self, t0, t1, fn):
        self.t0, self.t1, self.fn = t0, t1, fn

_cache = {}
def cached(key, maker):
    if key not in _cache:
        _cache[key] = maker()
    return _cache[key]

def halo(w, h, strength=0.6):
    def mk():
        pad = 80
        im = Image.new('L', (int(w) + 2 * pad, int(h) + 2 * pad), 0)
        ImageDraw.Draw(im).ellipse([pad, pad, pad + w, pad + h], fill=int(255 * strength))
        im = im.filter(ImageFilter.GaussianBlur(45))
        out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.putalpha(im)
        return out
    return cached(('halo', int(w), int(h), strength), mk)

def date_stamp(year, label=None, y=420, size=200, color='gold', sub_size=46):
    """Big year that lands with a scale/blur settle and a hairline rule."""
    def fn(fr, t, dur):
        a_in = ease_out(t / 0.45); a_out = 1 - ease_io((t - (dur - 0.4)) / 0.4)
        alpha = min(a_in, a_out)
        if alpha <= 0:
            return
        sc = lerp(1.35, 1.0, ease_out(t / 0.55)) * (1 + 0.025 * t / max(dur, 0.1))
        top, bot = (GOLD2, (178, 118, 46)) if color == 'gold' else ((255, 140, 120), (150, 30, 26)) if color == 'red' else ((220, 240, 255), (110, 150, 185))
        im = cached(('ds', year, size, color), lambda: gradient_text(str(year), font('cinzel9', size), top, bot, tracking=6, glow=18))
        paste_rgba(fr, halo(820, size * 1.9), W / 2, y + size * 0.3, alpha)
        paste_rgba(fr, im, W / 2, y, alpha, sc)
        # hairline rules
        lw = int(360 * ease_out((t - 0.15) / 0.6))
        if lw > 2:
            yy = int(y + size * 0.62)
            col = np.array(GOLD if color == 'gold' else (220, 90, 80) if color == 'red' else ICE, np.float32)
            fr[yy:yy + 3, W // 2 - lw: W // 2 - 70] = fr[yy:yy + 3, W // 2 - lw: W // 2 - 70] * (1 - alpha) + col * alpha
            fr[yy:yy + 3, W // 2 + 70: W // 2 + lw] = fr[yy:yy + 3, W // 2 + 70: W // 2 + lw] * (1 - alpha) + col * alpha
            dm = cached(('diamond',), lambda: draw_text_rgba('◆', font('mont', 30, 700), fill=GOLD2, pad=10))
        if label:
            la = alpha * ease_out((t - 0.3) / 0.5)
            im2 = cached(('dsl', label, sub_size), lambda: draw_text_rgba(label, font('cinzel', sub_size), fill=CREAM, tracking=8, shadow=12, stroke=1, stroke_fill=(10, 8, 6)))
            paste_rgba(fr, im2, W / 2, y + size * 0.62 + 52, la)
    return fn

def tag(text, sub=None, y=1560, align='center', color=GOLD2):
    """Lower-third tag (kept above TikTok's caption zone)."""
    def fn(fr, t, dur):
        alpha = min(ease_out(t / 0.35), 1 - ease_io((t - (dur - 0.3)) / 0.3))
        if alpha <= 0:
            return
        dx = (1 - ease_out(t / 0.5)) * 40
        def mk():
            im_ = draw_text_rgba(text, font('cinzel', 44), fill=color, tracking=6, shadow=12, stroke=2, stroke_fill=(12, 9, 6))
            if im_.width > W - 40:
                im_ = im_.resize((W - 40, int(im_.height * (W - 40) / im_.width)), Image.LANCZOS)
            return im_
        im = cached(('tag', text), mk)
        paste_rgba(fr, halo(min(W, im.width + 40), 150, 0.65), W / 2, y + (25 if sub else 0), alpha)
        x = W / 2 if align == 'center' else 90 + im.width / 2 - 40
        paste_rgba(fr, im, x + dx, y, alpha)
        if sub:
            im2 = cached(('tags', sub), lambda: draw_text_rgba(sub, font('corm_i', 42), fill=CREAM, shadow=10, stroke=1, stroke_fill=(12, 9, 6)))
            x2 = W / 2 if align == 'center' else 90 + im2.width / 2 - 40
            paste_rgba(fr, im2, x2 + dx, y + 50, alpha * ease_out((t - 0.15) / 0.4))
    return fn

def big_title(lines, y=900, sizes=(118,), colors=None, tracking=10, glow=22, shimmer=True):
    def fn(fr, t, dur):
        alpha = min(ease_out(t / 0.6), 1 - ease_io((t - (dur - 0.45)) / 0.45))
        if alpha <= 0:
            return
        yy = y
        for i, line in enumerate(lines):
            sz = sizes[min(i, len(sizes) - 1)]
            im = cached(('bt', line, sz), lambda: gradient_text(line, font('cinzel9', sz), tracking=tracking, glow=glow))
            sc = lerp(1.08, 1.0, ease_out((t - i * 0.12) / 0.9))
            paste_rgba(fr, im, W / 2, yy, alpha * ease_out((t - i * 0.15) / 0.5), sc)
            yy += sz * 1.15
        if shimmer and t < 2.2:
            # light sweep across the title zone
            xs = lerp(-300, W + 300, ease_io(t / 1.8))
            xx = np.arange(W, dtype=np.float32)
            band = np.exp(-((xx - xs) / 90) ** 2)[None, :, None] * 0.22 * alpha
            y0 = int(y - sizes[0] * 0.8); y1 = int(yy)
            fr[max(0, y0):y1] = fr[max(0, y0):y1] + band * 255 * (fr[max(0, y0):y1] > 120)
    return fn

def credit_fn(text):
    def fn(fr, t, dur):
        alpha = min(ease_out((t - 0.25) / 0.5), 1 - ease_io((t - (dur - 0.35)) / 0.35)) * 0.92
        if alpha <= 0:
            return
        im = cached(('cr', text), lambda: draw_text_rgba(text, font('corm_i', 36), fill=(236, 224, 200), shadow=8, stroke=1, stroke_fill=(8, 6, 4), pad=20))
        if im.width > W - 120:
            im = cached(('cr2', text), lambda: im.resize((W - 120, int(im.height * (W - 120) / im.width)), Image.LANCZOS))
        paste_rgba(fr, im, 70 + im.width / 2 - 20, 236, alpha)
    return fn

# ------------------------------------------------------------------ subtitles
KEY_GOLD = re.compile(r'^\d{2,4}')
PHRASES = ['napoleon bonaparte', 'revolution francaise', 'premier consul', "coup d'etat", 'napoleon ier', 'notre-dame de paris',
           'code civil', 'banque de france', 'arc de triomphe', "l'ile d'elbe", 'cent-jours', 'sainte-helene', 'grande partie',
           "l'ocean atlantique", 'deux siecles']
CYAN_WORDS = ['napoleon bonaparte', 'ajaccio', 'corse', 'revolution francaise', 'republique', 'monarchie', 'premier consul', "coup d'etat",
              'empereur', 'napoleon ier', 'notre-dame de paris', "l'empire", 'austerlitz', 'code civil', 'lycees', 'prefets', 'banque de france',
              'arc de triomphe', 'russie', "l'ile d'elbe", 'cent-jours', 'waterloo', 'belgique', 'sainte-helene', 'invalides', 'general', 'roi',
              "l'europe", 'stratege', 'genie']
RED_WORDS = ['controverse', 'autoritaire', 'censuree', 'victimes', "l'esclavage", 'decimee', 'froid', 'defaite', 'abdique', 'maladies', 'nourriture']
SUB_Y = 1340
SUB_MAXW = 860

def build_chunks():
    chunks = []
    for sc in ORDER:
        words = TIM[sc]['words']
        # attach lone punctuation tokens
        toks = []
        for w in words:
            if toks and w['w'] in ('?', ':', '!', ';') and toks[-1]['sent'] == w['sent']:
                toks[-1] = dict(toks[-1], w=toks[-1]['w'] + ' ' + w['w'], e=w['e'])
            else:
                toks.append(dict(w))
        # merge phrases
        merged, i = [], 0
        while i < len(toks):
            done = False
            for ph in PHRASES:
                n = len(ph.split(' '))
                cand = ' '.join(norm(t['w']).strip('.,?:;! ') for t in toks[i:i + n])
                if n > 1 and cand == ph and all(t['sent'] == toks[i]['sent'] for t in toks[i:i + n]):
                    merged.append(dict(w=' '.join(t['w'] for t in toks[i:i + n]), s=toks[i]['s'], e=toks[i + n - 1]['e'], sent=toks[i]['sent'], parts=toks[i:i + n]))
                    i += n; done = True; break
            if not done:
                merged.append(dict(toks[i], parts=[toks[i]])); i += 1
        # chunk
        cur = []
        def flush():
            if cur:
                chunks.append({'scene': sc, 'toks': list(cur)}); cur.clear()
        for tk in merged:
            if cur and (cur[-1]['sent'] != tk['sent'] or len(cur) >= 3 or sum(len(c['w']) + 1 for c in cur) + len(tk['w']) > 20):
                flush()
            cur.append(tk)
            if tk['w'][-1] in '.,?:;!':
                flush()
        flush()
    for c in chunks:
        off = SCENE_START[c['scene']]
        c['s'] = off + c['toks'][0]['s']; c['e'] = off + c['toks'][-1]['e']
        for tk in c['toks']:
            tk['gs'] = off + tk['s']
    for i, c in enumerate(chunks):
        nxt = chunks[i + 1]['s'] if i + 1 < len(chunks) else c['e'] + 0.5
        c['hide'] = min(nxt, c['e'] + 0.45)
    return chunks

def word_color(wtext):
    n = norm(wtext).strip('.,?:;!  ')
    if KEY_GOLD.match(n):
        return (255, 201, 74)
    if any(n == r or n.startswith(r) for r in RED_WORDS):
        return (255, 96, 86)
    if any(n == c for c in CYAN_WORDS):
        return (120, 214, 255)
    return (255, 255, 255)

SUBF = None
def render_word(txt, col, dim):
    f = font('mont', 72, 800)
    key = ('sw', txt, col, dim)
    def mk():
        c = tuple(int(v * (0.62 if dim else 1)) for v in col)
        return draw_text_rgba(txt, f, fill=c, stroke=7, stroke_fill=(0, 0, 0), shadow=14, shadow_alpha=190, pad=26)
    return cached(key, mk)

def draw_subs(fr, t, chunks):
    for c in chunks:
        if c['s'] - 0.05 <= t < c['hide']:
            break
    else:
        return
    age = t - c['s']
    pop = 1.0 + 0.10 * math.exp(-age * 14) if age >= 0 else 1.1
    alpha = min(1.0, (t - c['s'] + 0.05) / 0.08) * min(1.0, (c['hide'] - t) / 0.08)
    # layout words (wrap into lines)
    items = []
    for tk in c['toks']:
        col = word_color(tk['w'])
        dim = t < tk['gs'] - 0.02
        items.append(render_word(tk['w'], col, dim))
    space = 18
    lines, cur, cw = [], [], 0
    for im in items:
        w = im.width - 52
        if cur and cw + space + w > SUB_MAXW:
            lines.append((cur, cw)); cur, cw = [], 0
        cur.append(im); cw += (space if cw else 0) + w
    lines.append((cur, cw))
    lh = 88
    y = SUB_Y - (len(lines) - 1) * lh / 2
    for ims, lw in lines:
        x = W / 2 - lw * pop / 2
        for im in ims:
            w = (im.width - 52) * pop
            paste_rgba(fr, im, x + w / 2, y, alpha, pop)
            x += w + space * pop
        y += lh

# ------------------------------------------------------------------ compositor
class Film:
    def __init__(self, shots, overlays, chunks, post=None):
        self.shots = sorted(shots, key=lambda s: s.t0)
        self.overlays = overlays
        self.chunks = chunks
        self.vig = make_vignette()
        self.grain = make_grain()
        self.post = post or []
        # auto credits
        for i, s in enumerate(self.shots):
            if s.credit:
                self.overlays.append(Overlay(s.t0 + 0.1, s.t1 + s.xf * 0.5, credit_fn(s.credit)))

    def frame(self, t, fi):
        act = [s for s in self.shots if s.t0 - 1e-6 <= t < s.t1 + s.xf]
        if not act:
            fr = np.zeros((H, W, 3), np.float32)
        else:
            fr = None
            for s in act:
                img = s.render(t - s.t0)
                if fr is None:
                    fr = img
                else:
                    a = ease_io((t - s.t0) / max(0.01, act[act.index(s) - 1].xf))
                    fr = fr * (1 - a) + img * a
        fr = fr * self.vig
        for o in self.overlays:
            if o.t0 <= t < o.t1:
                o.fn(fr, t - o.t0, o.t1 - o.t0)
        draw_subs(fr, t, self.chunks)
        for p in self.post:
            p(fr, t)
        fr = fr + self.grain[fi % len(self.grain)]
        return np.clip(fr, 0, 255).astype(np.uint8)
