"""Michel-Ange — Du David au dôme de Saint-Pierre (01/01/2027, Guidelines V1.17).

Squelette de films/suez. Texte : scénario validé par l'éditeur, mot pour mot ; voix Vivienne (une requête, 01/01/2027) ;
images et cadrages : planche validée par l'éditeur le 01/01/2027 (productions/michel-ange/cadrages_plans.py, dépôt privé).
Traitement : une image + les sous-titres (Guidelines § 11.3), aucune étiquette ; musique score.py.

  python3 film.py info | images t1 t2 ... | planche | srt | usage | vignette | video
"""
import csv, json, math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'da')); sys.path.insert(0, '/home/claude/atelier/da'); sys.path.insert(0, ICI)
from charte import *
from PIL import Image, ImageDraw
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))

BIB = os.environ.get('CW_BIB', '/home/user/culture-scroll-bibliotheque')
MAGS = {'f1': os.path.join(BIB, '..', 'culture-scroll-bibliotheque-fichiers-1'), 'f2': os.path.join(BIB, '..', 'culture-scroll-bibliotheque-fichiers-2')}
OUT = os.environ.get('VH_OUT', '/home/claude/films/michel-ange/out')
AUDIO = os.environ.get('VH_AUDIO', '/home/claude/films/michel-ange/mix.wav')
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ ressources (registre, statut VÉRIFIÉ exigé)
REG = {r['id']: r for r in csv.DictReader(open(os.path.join(BIB, 'registre.csv'), encoding='utf-8'))}
USED = {}
def R(rid):
    r = REG[rid]
    if r['statut'] != 'VÉRIFIÉ': raise SystemExit(f'{rid} n’est pas VÉRIFIÉ ({r["statut"]})')
    if r['fichier']:
        mag, rel = r['fichier'].split(':', 1); p = os.path.join(MAGS[mag], rel)
    else: p = os.path.join('/home/claude', r['fichier_original'])   # fonds Natural Earth régénérés par setup.sh
    USED[rid] = p
    return p
from ressources import IMG
def img(k): return R(IMG[k])

MIN = json.load(open(os.path.join(ICI, 'minutage_vivienne.json')))
DUREE = json.load(open(os.path.join(ICI, 'audio_vivienne.json')))['duree']
TOTAL = DUREE
class FilmCoupes(Film):
    """Film de la charte, avec des coupes franches (sans fondu) aux instants listés dans self.coupes."""
    coupes = set()
    def frame(self, t):
        P = sorted(self.plans, key=lambda s: s[0])
        k = max(i for i, s in enumerate(P) if s[0] <= t + 1e-6)
        franc = lambda x: any(abs(x - c) < 1e-6 for c in self.coupes)
        t0, t1, fn, blanc = P[k]
        if (k + 1 < len(P) and t > t1 - DISS / 2 and franc(t1)) or (k > 0 and t < t0 + DISS / 2 and franc(t0)):
            fr = fn(t, t0, t1)
            for a0, a1, f in self.surs:
                if a0 <= t <= a1: f(fr, t)
            if self.st: self.st.draw(fr, t, fond_blanc=blanc)
            return fr.convert('RGB')
        return Film.frame(self, t)
film = FilmCoupes(MIN, DUREE)
wt, S, E = film.wt, film.debut, film.fin
cut = lambda scene, word, occ=1, d=0.15: wt(scene, word, occ) - d

# ------------------------------------------------------------------ outils de plan (contrôle des visages : charte § 8.3)
NON_DECLARE = object()
def _visages(fn, visage, ecran, avance):
    if visage is NON_DECLARE: return
    vs = [] if visage is None else ([visage] if isinstance(visage[0], (int, float)) else list(visage))
    fn.visages = vs
    def vis(t, ts, te):
        p = avance(t, ts, te); out = []
        for u0, v0, u1, v1 in vs:
            (xa, ya), (xb, yb) = ecran(u0, v0, p), ecran(u1, v1, p); out.append((xa, ya, xb, yb))
        return out
    fn.visage_ecran = vis

def _avance(t, ts, te): return smooth(clamp((t - ts) / (te - ts)))
def _p(t, ts, te): return clamp((t - ts) / (te - ts))          # Document.frame applique déjà smooth()

def photo(key, sur=None, visage=NON_DECLARE, **k):
    """Image plein écran : réglages de la planche validée (c0, z0, z1, zone)."""
    ph = cached(('ph', key, repr(sorted(k.items()))), lambda: Photo(img(key), **k))
    def fn(t, ts, te):
        fr = ph.frame(_avance(t, ts, te))
        if sur: sur(fr, t)
        return fr
    fn.cle = key; fn.agr = lambda: ph.b * max(ph.z0, ph.z1)
    _visages(fn, visage, ph.ecran, _avance)
    return fn

def document(key, **k):
    """Document présenté sur fond clair (sous-titres noirs)."""
    dc = cached(('doc', key, repr(sorted(k.items()))), lambda: Document(img(key), **k))
    def fn(t, ts, te): return dc.frame(_p(t, ts, te)).convert('RGBA')
    fn.cle = key; fn.agr = lambda: 1.0
    _visages(fn, None, dc.ecran, _p)
    return fn

TITRE, SOUS_TITRE = 'Michel-Ange', 'Du David au dôme de Saint-Pierre'
def phrase(scene, n):
    """Début de la n-ième phrase (à partir de 0) de la scène, moins 0,15 s."""
    return next(w['s'] for w in MIN[scene]['words'] if w['sent'] == n) - 0.15

def construire():
    """Découpage de la planche validée : chaque coupe tombe sur les mots qui justifient l'image."""
    w = wt
    L = []                                     # (début, fonction de plan, fond clair, coupe franche à l'entrée)
    def P(t, key, franc=False, sur=None, visage=None, **k): L.append((t, photo(key, sur, visage, **k), False, franc))
    def D(t, key, franc=False, **k): L.append((t, document(key, **k), True, franc))

    # 1. accroche
    P(0.0, 'flo_deensel', c0=(.775, .5), z0=1.25, z1=1.32)
    P(cut('accroche', 'un'), 'sargent_carrare', c0=(.66, .5), z0=1.0, z1=1.05, zone=(.02, .02, .98, .97))
    P(phrase('accroche', 1), 'parr_cathedrale', c0=(.33, .5), zone=(.005, .01, .995, .99))
    P(phrase('accroche', 2), 'brogi_david', c0=(.53, .27), z0=1.5, z1=1.55, zone=(.01, .01, .99, .985))
    P(phrase('accroche', 3), 'brogi_david', c0=(.53, .5), z0=1.0, z1=1.05, zone=(.01, .01, .99, .985))
    t_tit = S('titre') - 0.10; t_fin_tit = E('titre') + 0.35
    def ouv(fr, t):
        g = fade(t, t_tit, 0.4) * (1 - fade(t, t_fin_tit, 0.5))
        if g > 0:
            d = degrade_bas().copy(); d.putalpha(d.getchannel('A').point(lambda v: int(v * g))); fr.alpha_composite(d)
            tmp = Image.new('RGBA', fr.size, (0, 0, 0, 0)); ouverture(tmp, t, t_tit, TITRE, SOUS_TITRE)
            if g < 1: tmp.putalpha(tmp.getchannel('A').point(lambda v: int(v * g)))
            fr.alpha_composite(tmp)
    P(phrase('accroche', 4), 'volterra_michelange', sur=ouv, visage=V_MICHELANGE, c0=(.46, .34), z0=1.12, z1=1.2, zone=(.02, .02, .98, .98))

    # 2. formation
    P(phrase('formation', 0) - 0.1, 'silvestre_pontevecchio', c0=(.42, .5), zone=(.085, .15, .90, .86))
    P(phrase('formation', 1), 'brogi_apollon', c0=(.5, .5), zone=(.01, .01, .99, .99))
    P(cut('formation', 'et'), 'pollaiuolo_nus', c0=(.52, .5), zone=(.02, .07, .98, .96))
    Z = (.005, .005, .995, .995)
    P(phrase('formation', 3), 'brogi_pieta', c0=(.47, .5), zone=Z)
    P(phrase('formation', 5), 'brogi_pieta', c0=(.25, .55), z0=1.75, zone=Z)
    P(phrase('formation', 6), 'brogi_pieta', c0=(.70, .52), z0=1.95, zone=Z)
    P(phrase('formation', 7), 'brogi_pieta', c0=(.47, .52), z0=1.12, z1=1.17, zone=Z)

    # 3. la Sixtine
    P(phrase('sixtine', 0) - 0.1, 'page_jules2', c0=(.53, .5), zone=(.01, .01, .99, .99))
    P(cut('sixtine', 'la'), 'loc_sixtine', c0=(.5, .5), zone=(.06, .1, .965, .915))
    P(phrase('sixtine', 2), 'mariannecci_jeremie', c0=(.5, .5), zone=(.062, .05, .935, .93))
    P(phrase('sixtine', 3), 'brogi_eaux', c0=(.5, .5), zone=(.01, .01, .99, .98))
    # la Création d'Adam arrive avec « le premier livre de la Bible » : « occupent le plafond » seul ne laisse qu'une seconde
    P(cut('sixtine', 'premier', d=0.25), 'brogi_adam', c0=(.47, .5), zone=(.01, .01, .99, .98))
    P(phrase('sixtine', 4), 'etude_libyque', c0=(.45, .5), zone=(.02, .03, .98, .98))
    D(cut('sixtine', "l'appui", d=0.25), 'etude_libyque', franc=True, crop=(.60, .66, .87, .985), z0=1.0, z1=1.0)
    P(cut('sixtine', 'fois', d=0.0), 'braun_libyque', franc=True, c0=(.456, .7265), z0=1.86)
    D(phrase('sixtine', 7), 'braun_libyque', crop=(.235, .46, .815, .995), z0=1.0, z1=1.03, foyer=(.5, .5))

    # 4. Saint-Pierre
    P(phrase('saintpierre', 0) - 0.1, 'brogi_jugement', c0=(.5, .5), z0=1.0, z1=1.06, zone=(.01, .01, .99, .955))
    D(phrase('saintpierre', 1), 'duperac_elevation', crop=(.03, .04, .97, .96), z0=1.0, z1=1.04, foyer=(.5, .4))
    P(phrase('saintpierre', 3), 'hcb_tournoi', c0=(.74, .5), zone=(.01, .05, .96, .99))
    P(phrase('saintpierre', 4), 'saintpierre_actuel', c0=(.505, .42), z0=1.42, z1=1.5)

    # 5. Rodin
    P(phrase('rodin', 0) - 0.1, 'maccameron_rodin', visage=V_RODIN, c0=(.55, .3), z0=1.25, z1=1.3, zone=(.02, .02, .98, .98))
    P(phrase('rodin', 1), 'rodin_contrapposto', c0=(.27, .5), zone=(.005, .005, .465, .995))
    P(cut('rodin', 'la', d=0.55), 'rodin_adam', c0=(.5, .3), z0=1.75)
    P(w('rodin', 'épaule') + 0.42, 'rodin_adam', franc=True, c0=(.5, .5))
    P(cut('rodin', "d'une", 2), 'rodin_adam', franc=True, c0=(.36, .56), z0=2.1)

    # 6. ce qu'il faut retenir (fiche validée, sans dates)
    q = S('retenir') - 0.30; r = w('retenir', 'retenir')
    items = [('Un sculpteur de la Renaissance', 'La Pietà à Rome, le David à Florence :', 'le poids et la mobilité d’un corps vivant', phrase('retenir', 1) + 0.05),
             ('Un peintre à la Sixtine', 'La Genèse sur la voûte, puis', 'Le Jugement dernier sur le mur de l’autel', phrase('retenir', 2) + 0.05),
             ('Un architecte à Saint-Pierre', 'La coupole de la basilique,', 'achevée après sa mort', phrase('retenir', 3) + 0.05)]
    fi = lambda t, ts, te: fiche(t, S('retenir') - 0.1, TITRE, None, r - 0.1, r - 0.1, items, frise=False)
    L.append((q, fi, True, False))
    for (a, fn, bl, fr_), b in zip(L, [x[0] for x in L[1:]] + [DUREE + 1]): film.plan(a, b, fn, fond_blanc=bl)
    film.coupes = {a for a, _, _, fr_ in L if fr_}

V_MICHELANGE = (.28, .075, .63, .385)   # visages dans l'image source (contrôle des visages)
V_RODIN = (.40, .10, .70, .40)
construire()

from sous_titres import CHUNKS
film.st = SousTitres(film, CHUNKS)

# ------------------------------------------------------------------ commandes (reprises de films/suez)
def planche(times=None, nom='planche'):
    P = sorted(film.plans, key=lambda s: s[0])
    ts = times or [round(x, 2) for a, b, _, _ in P for x in (a + 0.2, (a + b) / 2, b - 0.2)]
    th = [film.frame(t).resize((216, 384), Image.LANCZOS) for t in ts]
    n = 12; rows = math.ceil(len(th) / n)
    pl = Image.new('RGB', (n * 220, rows * 410), BLANC); d = ImageDraw.Draw(pl)
    for i, (t, im) in enumerate(zip(ts, th)):
        x, y = (i % n) * 220, (i // n) * 410; pl.paste(im, (x, y)); d.text((x + 4, y + 388), f'{t:.1f}', font=F(18, 500), fill=NOIR)
    pl.save(f'{OUT}/{nom}.jpg', quality=88); print(f'{OUT}/{nom}.jpg', len(ts))

def vignette_img():
    fr = Photo(img('volterra_michelange'), (.46, .34), 1.12, zone=(.02, .02, .98, .98)).frame(0); fr.alpha_composite(degrade_bas())
    ouverture(fr, 10.0, 0.0, TITRE, SOUS_TITRE)
    return fr

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'info':
        P = sorted(film.plans, key=lambda s: s[0])
        for a, b, fn, bl in P:
            ag = fn.agr() if hasattr(fn, 'agr') else 1
            print(f'{a:7.2f} {b:7.2f} {b - a:5.2f} {getattr(fn, "cle", "-"):14s} ×{ag:.2f}')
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
        open(f'{OUT}/michel-ange.srt', 'w', encoding='utf-8').write('\n'.join(lignes)); print(f'{OUT}/michel-ange.srt', len(lignes))
    elif cmd == 'video':
        film.rendre(f'{OUT}/michel-ange', AUDIO, OUT)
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
            vignette_img().convert('RGB').save(f'{OUT}/vignette.jpg', quality=92)
            nom = 'vignette.usage.json'
        REGT = {r['sha256']: r for r in REG.values()}
        def kind(p, h): return 'carte' if REGT.get(h, {}).get('categorie', '') == 'carte' else 'visuel'
        chemins = sorted(set(USED.values())) if cmd == 'usage' else [R(IMG['volterra_michelange'])]
        res = [dict(chemin=p, sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest()) for p in chemins]
        for x in res: x['type'] = kind(x['chemin'], x['sha256'])
        res.append(dict(chemin=POLICE, sha256=hashlib.sha256(open(POLICE, 'rb').read()).hexdigest(), type='police'))
        u = {'ressources': res, 'textes': sorted(TXT)}
        if cmd == 'usage':
            P = sorted(film.plans, key=lambda s: s[0])
            def scene(t): return max((k for k in MIN if MIN[k]['debut'] <= t + 0.3), key=lambda k: MIN[k]['debut'], default='accroche')
            u['plans'] = [dict(image=os.path.basename(R(IMG[fn.cle])), t0=round(a, 2), t1=round(b, 2), scene=scene(a), credit=None)
                          for a, b, fn, _ in P if getattr(fn, 'cle', None) in IMG]
        json.dump(u, open(f'{OUT}/{nom}', 'w'), ensure_ascii=False, indent=0)
        print(nom, len(res), 'ressources,', len(TXT), 'textes')
