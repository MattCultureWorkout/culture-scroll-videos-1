"""La guerre froide — Quarante ans au bord de l'affrontement (charte DIRECTION_ARTISTIQUE.md, Guidelines V1.13).

Structure de code reprise du squelette films/victor-hugo (outils de plan, rendu), découpage propre au sujet.
Voix Vivienne (une requête, 08/12/2026), minutage mot à mot minutage_vivienne.json (minutage.py, depuis vo/timing.json
et les respirations SCENE_GAP de script.py) ; musique originale score.py ; mixage mix.py de l'atelier.
Cartes et schémas animés : cartes.py (V1) et cartes_v2.py (V2 : carte polaire commune, zoom continu jusqu'à Berlin).

  python3 film.py info | images t1 t2 ... | planche | usage | vignette | video
"""
import csv, json, math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'da'))
sys.path.insert(0, ICI)
from charte import *
from PIL import Image, ImageDraw
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))   # (charte définit aussi ICI)

BIB = os.environ.get('CW_BIB', os.path.join(ICI, '..', '..', '..', '..', 'culture-scroll-bibliotheque'))
MAG = os.environ.get('CW_MAG', os.path.join(BIB, '..', 'culture-scroll-bibliotheque-fichiers-1'))
OUT = os.environ.get('GF_OUT', os.path.join(ICI, 'out'))
AUDIO = os.environ.get('GF_AUDIO', os.path.join(ICI, 'mix.wav'))
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ ressources (registre, statut VÉRIFIÉ exigé)
REG = {r['id']: r for r in csv.DictReader(open(os.path.join(BIB, 'registre.csv'), encoding='utf-8'))}
USED = {}
def R(rid):
    r = REG[rid]
    if r['statut'] != 'VÉRIFIÉ': raise SystemExit(f'{rid} n’est pas VÉRIFIÉ ({r["statut"]})')
    if r['fichier']: p = os.path.join(MAG, r['fichier'].split(':', 1)[1])
    else: p = os.path.join('/home/claude', r['fichier_original'])   # fonds Natural Earth régénérés par setup.sh
    USED[rid] = p
    return p
from ressources import IMG, RECADRAGE, NOIR_ET_BLANC
def img(k): return R(IMG[k])

MIN = json.load(open(os.path.join(ICI, 'minutage_vivienne.json')))
DUREE = json.load(open(os.path.join(ICI, 'audio_vivienne.json')))['duree']
film = Film(MIN, DUREE)
wt, S, E = film.wt, film.debut, film.fin

# ------------------------------------------------------------------ photographies : bord de film retiré en mémoire
class PhotoR(Photo):
    """Photo de la charte ; RECADRAGE retire les bords de négatif ou de tirage (le fichier du registre n'est pas
    modifié) ; NOIR_ET_BLANC restitue le noir et blanc d'un original monochrome numérisé en couleur."""
    def __init__(self, key, c0, z0=1.0, c1=None, z1=None):
        self.c0, self.z0 = c0, z0; self.c1 = c1 or c0; self.z1 = z1 if z1 is not None else z0
        im = Image.open(img(key)).convert('RGB')
        if key in RECADRAGE:
            x0, y0, x1, y1 = RECADRAGE[key]; im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
        if key in NOIR_ET_BLANC: im = im.convert('L').convert('RGB')
        self.w0, self.h0 = im.size; self.b = max(W / im.width, H / im.height)
        s = min(1.0, self.b * max(self.z0, self.z1) * 1.15)
        self.s = s; self.im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)

def photo(key, c0, z0, c1=None, z1=None, sur=None, grad=False):
    ph = cached(('ph', key, c0, z0, c1, z1), lambda: PhotoR(key, c0, z0, c1, z1))
    def fn(t, ts, te):
        fr = ph.frame(clamp((t - ts) / (te - ts)))
        if grad: fr.alpha_composite(degrade_bas(*grad) if isinstance(grad, tuple) else degrade_bas())   # tuple : (y0, h, opacité)
        if sur: sur(fr, t)
        return fr
    fn.cle = key
    fn.agr = lambda: ph.b * max(ph.z0, ph.z1)
    return fn

def plan(t0, t1, key, c0, z0, c1=None, z1=None, sur=None, grad=False):
    film.plan(t0, t1, photo(key, c0, z0, c1, z1, sur, grad))

def doc(t0, t1, key, sur=None, **k):
    """Caricature d'époque présentée entière (charte : Document), fond clair, textes noirs."""
    dc = cached(('doc', key, tuple(sorted(k.items()))), lambda: Document(img(key), **k))
    def fn(t, ts, te):
        fr = dc.frame(clamp((t - ts) / (te - ts)))
        if sur: sur(fr, t)
        return fr
    fn.cle = key; fn.agr = lambda: 1.0
    film.plan(t0, t1, fn, fond_blanc=True)

def D(txt, mot, scene, legende=None, mot_leg=None, occ=1, **k):
    t0 = wt(scene, mot, occ) - 0.10
    tl = wt(scene, mot_leg) if mot_leg else None
    return lambda fr, t: date(fr, t, t0, txt, legende, tl, **k)

def ET(titre, sous, t0, fin, **k):
    return lambda fr, t: etiquette(fr, t, t0, fin, titre, sous, **k)

# ------------------------------------------------------------------ cartes et schémas animés (cartes.py)
import cartes
def carte(t0, t1, etat, donnees=('terres', 'pays', 'blocs'), zoom=0.025, cle=None):
    """etat(t) → image ; léger zoom avant continu (≤ 2,5 %) centré sur l'écran ; plan fond_blanc."""
    def fn(t, ts, te):
        for k in donnees: R(IMG[k])
        fr = etat(t)
        if zoom:
            z = 1.0 + zoom * clamp((t - ts) / (te - ts)); cx, cy = W / 2, 800
            fr = fr.transform((W, H), Image.EXTENT, (cx - cx / z, cy - cy / z, cx - cx / z + W / z, cy - cy / z + H / z), Image.BICUBIC)
        return fr
    fn.cle = cle; fn.agr = lambda: 1.0
    film.plan(t0, t1, fn, fond_blanc=True)
def rampe(t, t0, d=0.8): return ease((t - t0) / d)

# ------------------------------------------------------------------ découpage
if os.environ.get('GF_PLANS') == 'v4':
    from plans_v4 import construire  # V4 : BROUILLON (crise de Cuba en archives), en attente de validation de l'éditeur
else:
    from plans_v2 import construire  # V2/V3 (08/12/2026) ; découpage V1 : plans.py
construire(sys.modules[__name__])

# ------------------------------------------------------------------ sous-titres
from sous_titres import CHUNKS
film.st = SousTitres(film, CHUNKS)

# ------------------------------------------------------------------ commandes
def planche(times=None, nom='planche'):
    P = sorted(film.plans, key=lambda s: s[0])
    ts = times or [round(x, 2) for a, b, _, _ in P for x in (a + 0.2, (a + b) / 2, b - 0.2)]
    th = [film.frame(t).resize((216, 384), Image.LANCZOS) for t in ts]
    n = 15; rows = math.ceil(len(th) / n)
    pl = Image.new('RGB', (n * 220, rows * 410), BLANC); d = ImageDraw.Draw(pl)
    for i, (t, im) in enumerate(zip(ts, th)):
        x, y = (i % n) * 220, (i // n) * 410; pl.paste(im, (x, y)); d.text((x + 4, y + 388), f'{t:.1f}', font=F(18, 500), fill=NOIR)
    pl.save(f'{OUT}/{nom}.jpg', quality=88); print(f'{OUT}/{nom}.jpg', len(ts))

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'info':
        P = sorted(film.plans, key=lambda s: s[0])
        for a, b, fn, bl in P:
            print(f'{a:7.2f} {b:7.2f} {b - a:5.2f} {str(getattr(fn, "cle", "-")):24s} agr={fn.agr() if hasattr(fn, "agr") else 0:.2f}')
        for (a, b, _, _), (c, d, _, _) in zip(P, P[1:]):
            if abs(b - c) > 0.01: print('TROU/CHEVAUCHEMENT', b, c)
        d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
        for s in film.st.subs:
            wmax = max(d0.textlength(l, font=F(SUB_SIZE, SUB_WGHT)) for l in s['lines'])
            alerte = ('  << LARGE' if wmax > 958 else '') + ('  << COURT' if s['t1'] - s['t0'] < 0.97 else '')
            print(f"  {s['t0']:7.2f} {s['t1']:7.2f} {wmax:4.0f} {' / '.join(s['lines'])}{alerte}")
    elif cmd == 'images':
        for t in map(float, sys.argv[2:]): film.frame(t).save(f'{OUT}/f_{t:07.2f}.png'); print(f'{OUT}/f_{t:07.2f}.png')
    elif cmd == 'planche':
        planche()
    elif cmd == 'srt':
        def tc(x): h, r = divmod(max(0.0, x), 3600); mi, se = divmod(r, 60); return f'{int(h):02d}:{int(mi):02d}:{se:06.3f}'.replace('.', ',')
        lignes = [f"{i}\n{tc(s['t0'])} --> {tc(s['t1'])}\n" + '\n'.join(s['lines']) + '\n' for i, s in enumerate(film.st.subs, 1)]
        open(f'{OUT}/guerre_froide.srt', 'w', encoding='utf-8').write('\n'.join(lignes)); print(f'{OUT}/guerre_froide.srt', len(lignes))
    elif cmd == 'video':
        # même chaîne que Film.rendre (charte), découpée en 12 morceaux sur 4 processus : les cartes lourdes
        # (zoom vers Berlin) ne pèsent plus sur un seul processus
        import charte as _ch, subprocess
        from multiprocessing import Pool
        N = int(math.ceil(film.duree * FPS)); step = math.ceil(N / 12)
        jobs = [(i, min(N, i + step), f'{OUT}/seg_{j:02d}.mp4') for j, i in enumerate(range(0, N, step))]
        _ch._FILM = film
        refaire = [int(x) for x in os.environ.get('GF_SEGS', '').split(',') if x]   # morceaux à refaire (corrections ciblées)
        a_faire = [jb for j, jb in enumerate(jobs) if not refaire or j in refaire]
        if os.environ.get('GF_ASSEMBLER') != '1':                                     # GF_ASSEMBLER=1 : réassemblage seul
            with Pool(4) as pool: pool.map(_ch._worker, a_faire)
        parts = [jb[2] for jb in jobs]
        open(f'{OUT}/segs.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
        sortie, sil = f'{OUT}/guerre_froide', f'{OUT}/muet.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/segs.txt', '-c', 'copy', sil], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sil, '-i', AUDIO, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow',
                        '-b:v', '9M', '-maxrate', '12M', '-bufsize', '18M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                        '-movflags', '+faststart', '-shortest', f'{sortie}_1080p.mp4'], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{sortie}_1080p.mp4', '-vf', 'scale=720:1280:flags=lanczos', '-c:v', 'libx264',
                        '-preset', 'slow', '-crf', '23', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart',
                        f'{sortie}_720p.mp4'], check=True)
    elif cmd in ('usage', 'vignette'):
        import hashlib
        from PIL import ImageDraw as _ID
        TXT = set(); _txt = _ID.ImageDraw.text
        def _rec(self, xy, text, *a, **k):
            if isinstance(text, str) and text.strip(): TXT.add(text)
            return _txt(self, xy, text, *a, **k)
        _ID.ImageDraw.text = _rec
        _fiche = fiche
        def _fiche_rec(t, *a, **k):
            TXT.add(' '.join(k.get('titre', ('Ce qu’il faut', 'retenir')))); return _fiche(t, *a, **k)
        globals()['fiche'] = _fiche_rec
        if cmd == 'usage':
            for t in np.arange(0, DUREE, 0.25): film.frame(float(t))
            nom = 'usage.json'
        else:
            fr = photo('titan_silo', (0.45, 0.42), 1.08, grad=True)(0, 0, 1)
            ouverture(fr, 10.0, 0.0, 'La guerre froide', 'Quarante ans au bord de l’affrontement', taille_min=100)
            fr.convert('RGB').save(f'{OUT}/vignette.jpg', quality=92)
            nom = 'vignette.usage.json'
        REGT = {r['sha256']: r for r in REG.values()}
        def kind(p, h):
            return 'carte' if REGT.get(h, {}).get('categorie', '') == 'carte' else 'visuel'
        chemins = sorted(set(USED.values())) if cmd == 'usage' else [R(IMG['titan_silo'])]
        res = [dict(chemin=p, sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest()) for p in chemins]
        for x in res: x['type'] = kind(x['chemin'], x['sha256'])
        res.append(dict(chemin=POLICE, sha256=hashlib.sha256(open(POLICE, 'rb').read()).hexdigest(), type='police'))
        u = {'ressources': res, 'textes': sorted(TXT)}
        if cmd == 'usage':
            P = sorted(film.plans, key=lambda s: s[0])
            def scene(t): return max((k for k in MIN if MIN[k]['debut'] <= t + 0.3), key=lambda k: MIN[k]['debut'], default='intro')
            u['plans'] = [dict(image=os.path.basename(R(IMG[fn.cle])), t0=round(a, 2), t1=round(b, 2), scene=scene(a), credit=None)
                          for a, b, fn, _ in P if getattr(fn, 'cle', None) in IMG]
        json.dump(u, open(f'{OUT}/{nom}', 'w'), ensure_ascii=False, indent=0)
        print(nom, len(res), 'ressources,', len(TXT), 'textes')
