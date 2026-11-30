"""Shared rendering helpers: fonts, treatments, camera, text, maps."""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageChops

W, H, FPS = 1080, 1920, 30
WORK = os.environ.get('CW_FILM', '/home/claude/work')  # dossier du film en cours
CODE = os.path.dirname(os.path.abspath(__file__))
SRC = f'{WORK}/src'
PROC = f'{WORK}/proc2'
os.makedirs(PROC, exist_ok=True)
OUT_DIR = os.environ.get('CW_OUT', f'{WORK}/out')

# ------------------------------------------------------------------ traçabilité des ressources (contrôle des droits)
# Chaque fichier réellement chargé (image, police, carte) et chaque texte affiché est noté avec son empreinte.
# render.py enregistre ce relevé à côté de chaque segment ; controle.py le compare au registre de la bibliothèque.
_USED, _TEXTS, _HCACHE, _FIRST = {}, set(), {}, {}
T_NOW = [None]          # instant (s) de l'image en cours de rendu, fixé par render.py

def _sha(path):
    import hashlib
    st = os.stat(path)
    k = (path, st.st_size, st.st_mtime)
    if k not in _HCACHE:
        h = hashlib.sha256()
        with open(path, 'rb') as f:
            for b in iter(lambda: f.read(1 << 20), b''):
                h.update(b)
        _HCACHE[k] = h.hexdigest()
    return _HCACHE[k]

def use(path, kind):
    """Déclare une ressource externe utilisée par le rendu (appelé par treat, font, load_geo…)."""
    rp = os.path.realpath(path)
    h = _sha(rp)
    _USED[(rp, h)] = kind
    if T_NOW[0] is not None and (rp, h) not in _FIRST:
        _FIRST[(rp, h)] = round(T_NOW[0], 2)
    return path

def shown(txt):
    _TEXTS.add(txt)

def usage_snapshot():
    return {'ressources': [{'chemin': p, 'sha256': h, 'type': k, 't': _FIRST.get((p, h))} for (p, h), k in sorted(_USED.items())],
            'textes': sorted(_TEXTS)}

FS = '/home/claude/npmw/node_modules/@fontsource'
FONT_FILES = {
    'cinzel': f'{FS}/cinzel/files/cinzel-latin-700-normal.woff2',
    'cinzel9': f'{FS}/cinzel/files/cinzel-latin-900-normal.woff2',
    'cinzel5': f'{FS}/cinzel/files/cinzel-latin-500-normal.woff2',
    'corm_i': f'{FS}/cormorant-garamond/files/cormorant-garamond-latin-600-italic.woff2',
    'corm': f'{FS}/cormorant-garamond/files/cormorant-garamond-latin-600-normal.woff2',
    'mont': '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf',
}
_font_cache = {}
def font(name, size, weight=None):
    key = (name, size, weight)
    if key not in _font_cache:
        f = ImageFont.truetype(use(FONT_FILES[name], 'police'), size)
        if name == 'mont':
            try:
                f.set_variation_by_axes([weight or 800])
            except Exception:
                pass
        _font_cache[key] = f
    return _font_cache[key]

GOLD = (232, 190, 105)
GOLD2 = (255, 222, 150)
CREAM = (244, 233, 212)
RED = (226, 72, 64)
ICE = (160, 205, 235)
BLUE = (126, 176, 255)

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x
def ease_io(x):
    x = clamp(x); return x * x * (3 - 2 * x)
def ease_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3
def ease_in(x):
    x = clamp(x); return x ** 3
def lerp(a, b, t):
    return a + (b - a) * t

# ---------------------------------------------------------------- treatments
def _duotone(img, stops):
    L = np.asarray(img.convert('L'), np.float32) / 255.0
    xs = np.array([s[0] for s in stops], np.float32)
    out = np.zeros(L.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = np.interp(L, xs, np.array([s[1][c] for s in stops], np.float32))
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

SEPIA = [(0.0, (10, 9, 11)), (0.35, (62, 47, 34)), (0.7, (168, 138, 100)), (1.0, (236, 222, 194))]
COLD = [(0.0, (6, 9, 14)), (0.4, (44, 58, 72)), (0.75, (140, 160, 175)), (1.0, (226, 234, 240))]
GREY = [(0.0, (8, 8, 9)), (0.45, (70, 66, 62)), (0.8, (170, 164, 156)), (1.0, (228, 224, 216))]

def treat(name, mode='sepia', min_long=2400, gamma=1.0, autocontrast=True, crop=None, sharpen=True):
    """Load a source image, crop/upscale and colour-grade it. Cached."""
    src_path = use(f'{SRC}/{name}', 'image')
    h8 = _sha(os.path.realpath(src_path))[:8]   # le cache change si le fichier source change
    key = f'{PROC}/{os.path.splitext(name)[0]}_{h8}_{mode}_{min_long}_{gamma}_{crop}.jpg'.replace(' ', '')
    if os.path.exists(key):
        return Image.open(key).convert('RGB')
    im = Image.open(src_path).convert('RGB')
    if crop:
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    w, h = im.size
    s = min_long / max(w, h)
    if s > 1:
        im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
        if sharpen:
            im = im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))
    elif s < 0.75:
        im = im.resize((round(w * s / 0.75), round(h * s / 0.75)), Image.LANCZOS)
    if mode in ('sepia', 'cold', 'grey'):
        g = im.convert('L')
        if autocontrast:
            g = ImageOps.autocontrast(g, cutoff=0.7)
        if gamma != 1.0:
            g = g.point(lambda v: 255 * (v / 255) ** gamma)
        im = _duotone(g, {'sepia': SEPIA, 'cold': COLD, 'grey': GREY}[mode])
    elif mode == 'color':
        a = np.asarray(im, np.float32) / 255
        a = np.clip((a - 0.04) / 0.94, 0, 1)
        a = a ** (1.0 / 1.0) if gamma == 1.0 else a ** gamma
        # gentle filmic contrast + warm highlights / cool shadows
        a = a * a * (3 - 2 * a) * 0.35 + a * 0.65
        lum = a.mean(axis=2, keepdims=True)
        a = a + (lum - 0.5) * np.array([0.04, 0.0, -0.05])
        im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
    elif mode == 'colordark':
        a = np.asarray(im, np.float32) / 255
        lum = a.mean(axis=2, keepdims=True)
        a = lum + (a - lum) * 0.35
        a = a ** 1.25 * np.array([0.85, 0.9, 1.0])
        im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
    im.save(key, quality=93)
    return im

# ---------------------------------------------------------------- camera
def cam_affine(iw, ih, rect, zoom, cx, cy):
    """Affine (output->input) so the image covers rect=(x0,y0,w,h) at zoom, centred at (cx,cy) normalised."""
    x0, y0, rw, rh = rect
    s = max(rw / iw, rh / ih) * zoom
    # clamp centre so the rect stays inside the image
    hw, hh = rw / 2 / s, rh / 2 / s
    px = min(max(cx * iw, hw), iw - hw)
    py = min(max(cy * ih, hh), ih - hh)
    a = 1 / s
    return (a, 0, px - (x0 + rw / 2) * a, 0, a, py - (y0 + rh / 2) * a)

def render_cam(img, rect, zoom, cx, cy, out_size=(W, H)):
    aff = cam_affine(img.width, img.height, rect, zoom, cx, cy)
    return img.transform(out_size, Image.AFFINE, aff, resample=Image.BICUBIC)

# ---------------------------------------------------------------- static layers
def make_vignette(strength=0.55, bottom=0.28, top=0.22):
    """Vignettage. Guidelines V1.3-V1.4 § 9 : réduire les zones assombries en haut et en bas (bottom/top réglables ;
    valeurs par défaut = films antérieurs)."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    nx, ny = (x - W / 2) / (W / 2), (y - H / 2) / (H / 2)
    r = np.sqrt(nx ** 2 * 1.0 + ny ** 2 * 0.75)
    v = 1 - strength * np.clip((r - 0.45) / 0.85, 0, 1) ** 1.6
    # extra darkening top/bottom for text legibility
    v *= 1 - bottom * np.clip((ny - 0.35) / 0.65, 0, 1) ** 1.5
    v *= 1 - top * np.clip((-ny - 0.55) / 0.45, 0, 1) ** 1.5
    return v[..., None]

def make_grain(n=10, amp=7.0, seed=3):
    rng = np.random.default_rng(seed)
    frames = []
    for _ in range(n):
        g = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
        gi = Image.fromarray(np.clip(g * 40 + 128, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
        frames.append(((np.asarray(gi, np.float32) - 128) / 40 * amp).astype(np.float32)[..., None])
    return frames

def band_mask(y0, y1, feather=150):
    y = np.arange(H, dtype=np.float32)
    m = np.clip((y - y0) / feather, 0, 1) * np.clip((y1 - y) / feather, 0, 1)
    m = m * m * (3 - 2 * m)
    return np.repeat(m[:, None], W, axis=1)[..., None]

# ---------------------------------------------------------------- text
def text_size(txt, f, spacing=0):
    b = f.getbbox(txt)
    return b[2] - b[0] + spacing * max(0, len(txt) - 1), b[3] - b[1]

def draw_text_rgba(txt, f, fill=(255, 255, 255), stroke=0, stroke_fill=(0, 0, 0), tracking=0, shadow=0, shadow_alpha=160, pad=40):
    """Render text into its own RGBA image (supports letter tracking)."""
    shown(txt)
    if tracking:
        widths = [f.getlength(c) for c in txt]
        tw = int(sum(widths) + tracking * (len(txt) - 1))
    else:
        tw = int(f.getlength(txt))
    asc, desc = f.getmetrics()
    th = asc + desc
    im = Image.new('RGBA', (tw + 2 * pad, th + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    def put(dd, dx, dy, col, sw, sf):
        if tracking:
            x = pad + dx
            for c, wdt in zip(txt, widths):
                dd.text((x, pad + dy), c, font=f, fill=col, stroke_width=sw, stroke_fill=sf)
                x += wdt + tracking
        else:
            dd.text((pad + dx, pad + dy), txt, font=f, fill=col, stroke_width=sw, stroke_fill=sf)
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        put(ImageDraw.Draw(sh), 0, shadow // 3, (0, 0, 0, shadow_alpha), stroke + 2, (0, 0, 0, shadow_alpha))
        sh = sh.filter(ImageFilter.GaussianBlur(shadow))
        im = Image.alpha_composite(sh, im)
        d = ImageDraw.Draw(im)
    put(d, 0, 0, fill, stroke, stroke_fill)
    return im

def gradient_text(txt, f, top=GOLD2, bottom=(176, 120, 52), tracking=0, glow=0, pad=60):
    mask = draw_text_rgba(txt, f, fill=(255, 255, 255, 255), tracking=tracking, pad=pad)
    a = mask.split()[3]
    w, h = mask.size
    grad = np.zeros((h, w, 3), np.float32)
    t = np.linspace(0, 1, h)[:, None]
    for c in range(3):
        grad[..., c] = top[c] * (1 - t) + bottom[c] * t
    g = Image.fromarray(grad.astype(np.uint8)).convert('RGBA')
    g.putalpha(a)
    if glow:
        gl = Image.new('RGBA', (w, h), (255, 190, 90, 0))
        gl.putalpha(a.filter(ImageFilter.GaussianBlur(glow)).point(lambda v: int(v * 0.55)))
        g = Image.alpha_composite(gl, g)
    # dark soft shadow beneath for legibility
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.75)))
    return Image.alpha_composite(sh, g)

def paste_rgba(base, im, cx, cy, alpha=1.0, scale=1.0):
    """Composite RGBA `im` centred at (cx,cy) onto float RGB base (H,W,3)."""
    if alpha <= 0.003:
        return
    if scale != 1.0:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    x0, y0 = int(round(cx - im.width / 2)), int(round(cy - im.height / 2))
    x1, y1 = x0 + im.width, y0 + im.height
    bx0, by0, bx1, by1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if bx0 >= bx1 or by0 >= by1:
        return
    a = np.asarray(im, np.float32)[by0 - y0:by1 - y0, bx0 - x0:bx1 - x0]
    al = a[..., 3:4] / 255.0 * alpha
    base[by0:by1, bx0:bx1] = base[by0:by1, bx0:bx1] * (1 - al) + a[..., :3] * al

def paste_tl(base, im, x0, y0, alpha=1.0):
    paste_rgba(base, im, x0 + im.width / 2, y0 + im.height / 2, alpha)

# ---------------------------------------------------------------- geo
def merc(lon, lat):
    return lon, math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))

def _rings(geom):
    t = geom['type']
    if t == 'Polygon':
        yield geom['coordinates']
    elif t == 'MultiPolygon':
        for p in geom['coordinates']:
            yield p

_geo_cache = {}
def load_geo(path):
    if path not in _geo_cache:
        _geo_cache[path] = json.load(open(use(path, 'carte')))
    return _geo_cache[path]

class MapView:
    """Mercator map rendered once at high resolution; camera moves over it."""
    def __init__(self, bbox, px_w=3200, style='dark'):
        self.lon0, self.lat0, self.lon1, self.lat1 = bbox
        x0, y0 = merc(self.lon0, self.lat0); x1, y1 = merc(self.lon1, self.lat1)
        self.mx0, self.my0, self.mx1, self.my1 = x0, y0, x1, y1
        self.pw = px_w
        self.ph = int(px_w * (y1 - y0) / (x1 - x0))
        self.style = style

    def xy(self, lon, lat):
        x, y = merc(lon, lat)
        return ((x - self.mx0) / (self.mx1 - self.mx0) * self.pw, (self.my1 - y) / (self.my1 - self.my0) * self.ph)

    def poly_px(self, ring, step=1):
        pts = []
        for i, (lon, lat) in enumerate(ring):
            if i % step and i != len(ring) - 1:
                continue
            lat = max(-85, min(85, lat))
            pts.append(self.xy(lon, lat))
        return pts

    def in_view(self, ring, margin=4):
        lons = [p[0] for p in ring]; lats = [p[1] for p in ring]
        return not (max(lons) < self.lon0 - margin or min(lons) > self.lon1 + margin or max(lats) < self.lat0 - margin or min(lats) > self.lat1 + margin)

    def clipped(self, geom):
        from shapely.geometry import shape, box, mapping
        m = 6
        b = box(self.lon0 - m, max(-84, self.lat0 - m), self.lon1 + m, min(84, self.lat1 + m))
        try:
            g = shape(geom).buffer(0).intersection(b)
        except Exception:
            return []
        if g.is_empty:
            return []
        gs = [g] if g.geom_type == 'Polygon' else [x for x in getattr(g, 'geoms', []) if x.geom_type == 'Polygon']
        return [[list(p.exterior.coords)] + [list(h.coords) for h in p.interiors] for p in gs]

    def base(self, borders=False, land_path=f'/home/claude/land10.geojson'):
        sea_top, sea_bot = np.array([14, 24, 34]), np.array([6, 11, 18])
        t = np.linspace(0, 1, self.ph)[:, None, None]
        sea = (sea_top * (1 - t) + sea_bot * t) * np.ones((1, self.pw, 1))
        img = Image.fromarray(sea.astype(np.uint8))
        land = Image.new('L', (self.pw, self.ph), 0)
        dl = ImageDraw.Draw(land)
        geo = load_geo(land_path)
        polys_all = []
        for ft in geo['features']:
            for poly in _rings(ft['geometry']):
                if not self.in_view(poly[0]):
                    continue
                polys_all += self.clipped({'type': 'Polygon', 'coordinates': poly})
        for poly in polys_all:
            if True:
                dl.polygon(self.poly_px(poly[0]), fill=255)
                for hole in poly[1:]:
                    dl.polygon(self.poly_px(hole), fill=0)
        # parchment land with relief-like noise
        rng = np.random.default_rng(7)
        n = rng.normal(0, 1, (self.ph // 16 + 2, self.pw // 16 + 2)).astype(np.float32)
        n = np.asarray(Image.fromarray(((n * 30) + 128).clip(0, 255).astype(np.uint8)).resize((self.pw, self.ph), Image.BICUBIC), np.float32) / 255
        landc = np.stack([66 + 22 * n, 58 + 19 * n, 48 + 15 * n], -1)
        la = np.asarray(land, np.float32)[..., None] / 255
        base = np.asarray(img, np.float32) * (1 - la) + landc * la
        # coastal glow
        edge = land.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(6))
        e = np.asarray(edge, np.float32)[..., None] / 255
        base = base + e * np.array([30, 52, 66]) * (1 - la)
        out = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(out)
        # coastline ink
        for poly in polys_all:
            d.line(self.poly_px(poly[0]) + [self.poly_px(poly[0])[0]], fill=(132, 112, 82), width=2)
        if borders:
            bg = load_geo('/home/claude/borders10.geojson')
            geom = bg['features'][0]['geometry'] if 'features' in bg else bg
            for line in geom['coordinates']:
                if not self.in_view(line):
                    continue
                d.line(self.poly_px(line), fill=(150, 128, 96), width=2)
        # graticule
        for lon in range(-60, 80, 10):
            pts = [self.xy(lon, la_) for la_ in np.linspace(max(self.lat0, -80), min(self.lat1, 80), 60)]
            d.line(pts, fill=(34, 48, 60), width=1)
        for lat in range(-60, 80, 10):
            pts = [self.xy(lo, lat) for lo in np.linspace(self.lon0, self.lon1, 60)]
            d.line(pts, fill=(34, 48, 60), width=1)
        return out

    def fill_layer(self, features, color, alpha=0.75, outline=None, width=3):
        lay = Image.new('RGBA', (self.pw, self.ph), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        cl = []
        for ft in features:
            for poly in _rings(ft['geometry']):
                if self.in_view(poly[0]):
                    cl += self.clipped({'type': 'Polygon', 'coordinates': poly})
        for poly in cl:
            d.polygon(self.poly_px(poly[0]), fill=color + (int(255 * alpha),))
        if outline:
            for ft in features:
                for poly in _rings(ft['geometry']):
                    if not self.in_view(poly[0]):
                        continue
                    p = self.poly_px(poly[0])
                    d.line(p + [p[0]], fill=outline + (255,), width=width)
        return lay
