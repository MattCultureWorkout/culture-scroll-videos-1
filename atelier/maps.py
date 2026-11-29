"""Animated maps (rendered from Natural Earth coastlines and Cliopatria 1812 borders)."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from lib import *

CACHE = f'{PROC}/maps_v4'
os.makedirs(CACHE, exist_ok=True)

def view_bbox(lon_c, lat_c, lon_span):
    """bbox whose Mercator aspect matches the 9:16 frame."""
    xc, yc = merc(lon_c, lat_c)
    ys = lon_span * H / W
    def inv(y):
        return math.degrees(2 * math.atan(math.exp(math.radians(y))) - math.pi / 2)
    return (lon_c - lon_span / 2, inv(yc - ys / 2), lon_c + lon_span / 2, inv(yc + ys / 2))

class AnimMap:
    def __init__(self, key, bbox, px_w=3000, borders=False, fills=()):
        self.mv = MapView(bbox, px_w)
        # données du fond de carte déclarées même quand l'image est déjà en cache (contrôle des droits)
        use('/home/claude/land10.geojson', 'carte')
        if borders:
            use('/home/claude/borders10.geojson', 'carte')
        p = f'{CACHE}/{key}_base.png'
        if not os.path.exists(p):
            self.mv.base(borders=borders).save(p)
        self.base = Image.open(p).convert('RGB')
        self.layers = {}
        for name, feats, color, alpha, outline in fills:
            lp = f'{CACHE}/{key}_{name}.png'
            if not os.path.exists(lp):
                self.mv.fill_layer(feats, color, alpha, outline).save(lp)
            self.layers[name] = Image.open(lp).convert('RGBA')

    def cam(self, lon, lat, zoom):
        """Affine for camera centred on lon/lat with zoom (1 = whole bbox covers frame)."""
        px, py = self.mv.xy(lon, lat)
        return cam_affine(self.mv.pw, self.mv.ph, (0, 0, W, H), zoom, px / self.mv.pw, py / self.mv.ph)

    def to_screen(self, aff, lon, lat):
        px, py = self.mv.xy(lon, lat)
        a, _, c, _, e, f = aff
        return ((px - c) / a, (py - f) / e)

    def frame(self, aff, layer_alpha=None, layer_masks=None):
        fr = np.asarray(self.base.transform((W, H), Image.AFFINE, aff, resample=Image.BICUBIC), np.float32)
        for name, lay in self.layers.items():
            al = (layer_alpha or {}).get(name, 0)
            if al <= 0.003:
                continue
            l = np.asarray(lay.transform((W, H), Image.AFFINE, aff, resample=Image.BILINEAR), np.float32)
            m = l[..., 3:4] / 255 * al
            if layer_masks and name in layer_masks:
                m = m * layer_masks[name]
            fr = fr * (1 - m) + l[..., :3] * m
        return fr

def radial_mask(cx, cy, radius, feather=160):
    y, x = np.ogrid[0:H, 0:W]
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    return np.clip((radius - d) / feather, 0, 1)[..., None].astype(np.float32)

def draw_route(d, pts, progress, color, width=9, dash=None, head=True):
    """Draw polyline up to fraction `progress` of its length."""
    if progress <= 0 or len(pts) < 2:
        return None
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    total = sum(seg); target = total * clamp(progress)
    acc, out = 0, [pts[0]]
    for i, s in enumerate(seg):
        if acc + s >= target:
            t = (target - acc) / s if s else 0
            out.append((lerp(pts[i][0], pts[i + 1][0], t), lerp(pts[i][1], pts[i + 1][1], t)))
            break
        out.append(pts[i + 1]); acc += s
    if dash:
        # dashed rendering
        L, on = 0, True
        for i in range(len(out) - 1):
            p0, p1 = out[i], out[i + 1]
            s = math.dist(p0, p1); pos = 0
            while pos < s:
                step = min(dash - (L % dash), s - pos)
                if (L // dash) % 2 == 0:
                    a = (lerp(p0[0], p1[0], pos / s), lerp(p0[1], p1[1], pos / s))
                    b = (lerp(p0[0], p1[0], (pos + step) / s), lerp(p0[1], p1[1], (pos + step) / s))
                    d.line([a, b], fill=color, width=width)
                pos += step; L += step
    else:
        d.line(out, fill=(0, 0, 0, 120), width=width + 8, joint='curve')
        d.line(out, fill=color, width=width, joint='curve')
    if head and len(out) >= 2:
        (x0, y0), (x1, y1) = out[-2], out[-1]
        ang = math.atan2(y1 - y0, x1 - x0); L = width * 3.2
        tri = [(x1 + math.cos(ang) * L * 0.6, y1 + math.sin(ang) * L * 0.6),
               (x1 + math.cos(ang + 2.5) * L, y1 + math.sin(ang + 2.5) * L),
               (x1 + math.cos(ang - 2.5) * L, y1 + math.sin(ang - 2.5) * L)]
        d.polygon(tri, fill=color)
    return out[-1]

def marker(base, x, y, t, color=GOLD2, label=None, sub=None, side='right', size=46, alpha=1.0):
    """Pulsing point marker with label, drawn onto float frame."""
    if alpha <= 0:
        return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for k in range(2):
        ph = (t * 0.9 + k * 0.5) % 1.0
        r = 14 + ph * 46
        a = int(200 * (1 - ph) * alpha)
        d.ellipse([x - r, y - r, x + r, y + r], outline=color + (a,), width=4)
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(20, 14, 8, int(255 * alpha)))
    d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=color + (int(255 * alpha),))
    arr = np.asarray(lay, np.float32)
    m = arr[..., 3:4] / 255
    base[:] = base * (1 - m) + arr[..., :3] * m
    if label:
        im = draw_text_rgba(label, font('cinzel', size), fill=CREAM, shadow=10, stroke=2, stroke_fill=(20, 14, 8))
        dx = im.width / 2 - 40 + 26 if side == 'right' else -(im.width / 2 - 40 + 26)
        paste_rgba(base, im, x + dx, y - 6, alpha)
        if sub:
            im2 = draw_text_rgba(sub, font('corm_i', int(size * 0.85)), fill=GOLD2, shadow=8, stroke=1, stroke_fill=(20, 14, 8))
            dx2 = im2.width / 2 - 40 + 26 if side == 'right' else -(im2.width / 2 - 40 + 26)
            paste_rgba(base, im2, x + dx2, y + size * 0.95, alpha)

def map_label(base, txt, x, y, size=44, alpha=1.0, color=CREAM, tracking=10, f='cinzel'):
    im = draw_text_rgba(txt, font(f, size), fill=color, tracking=tracking, shadow=10, stroke=2, stroke_fill=(18, 12, 8))
    paste_rgba(base, im, x, y, alpha)
