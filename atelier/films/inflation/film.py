"""L'inflation — Pourquoi tout devient plus cher : refonte au format DA Poulitos (13/12/2026, Guidelines V1.17), dernière
capsule à harmoniser. Squelette de films/jules-cesar (lui-même issu de films/victor-hugo), sans carte ni composition.
Texte validé par l'éditeur (script.py, V2 du 05/12/2026, inchangé) ; voix Vivienne de la V2 conservée au bit près
(productions/inflation/vo) ; seule la phrase-titre (scène « titre », Guidelines V1.17 § 5) est synthétisée ; minutage
mot à mot minutage_vivienne.json (minutage.py) ; photographies déjà vérifiées (ressources.py), une par séquence ; un rappel
narratif déclaré (le chariot de l'accroche, rappels_narratifs.json). Sujet thématique : fiche sans dates (frise=False).

  python3 film.py info | images t1 t2 ... | planche | srt | usage | vignette | video
"""
import csv, json, math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'da')); sys.path.insert(0, '/home/claude/atelier/da'); sys.path.insert(0, ICI)
from charte import *
from PIL import Image, ImageDraw
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))   # charte définit aussi ICI

BIB = os.environ.get('CW_BIB', '/home/user/culture-scroll-bibliotheque')
OUT = os.environ.get('VH_OUT', '/home/claude/films/inflation/out')
AUDIO = os.environ.get('VH_AUDIO', '/home/claude/films/inflation/mix.wav')
os.makedirs(OUT, exist_ok=True)
TITRE, SOUS_TITRE = 'L’inflation', 'Pourquoi tout devient plus cher'
C_PORT = (0.42, 0.55)

# ------------------------------------------------------------------ ressources (registre, statut VÉRIFIÉ exigé)
REG = {r['id']: r for r in csv.DictReader(open(os.path.join(BIB, 'registre.csv'), encoding='utf-8'))}
MAGASINS = json.load(open(os.path.join(BIB, 'magasins.json'), encoding='utf-8'))
USED = {}
def R(rid):
    r = REG[rid]
    if r['statut'] != 'VÉRIFIÉ': raise SystemExit(f'{rid} n’est pas VÉRIFIÉ ({r["statut"]})')
    m, rel = r['fichier'].split(':', 1)
    p = os.path.normpath(os.path.join(BIB, MAGASINS[m]['local'], rel))
    if not os.path.exists(p): raise SystemExit(f'{rid} : fichier absent ({p}) — cloner le magasin {m} ({MAGASINS[m]["depot"]})')
    USED[rid] = p
    return p
from ressources import IMG, ZONES
def img(k): return R(IMG[k])

MIN = json.load(open(os.path.join(ICI, 'minutage_vivienne.json')))
DUREE = json.load(open(os.path.join(ICI, 'audio_vivienne.json')))['duree']
TOTAL = DUREE
film = Film(MIN, DUREE)
wt, S, E = film.wt, film.debut, film.fin
cut = lambda scene, word, occ=1, d=0.15: wt(scene, word, occ) - d

# ------------------------------------------------------------------ outils de plan (repris de films/revolution)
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

def zone(key, c):
    return ZONES.get(key) or cached(('zone', key), lambda: zone_utile(img(key)))

def photo(key, c0, z0, c1=None, z1=None, sur=None, visage=NON_DECLARE):
    zn = zone(key, c0)
    ph = cached(('ph', key, c0, z0, c1, z1, zn), lambda: Photo(img(key), c0, z0, c1, z1, zone=zn))
    avance = lambda t, ts, te: smooth(clamp((t - ts) / (te - ts)))
    def fn(t, ts, te):
        fr = ph.frame(avance(t, ts, te))
        if sur: sur(fr, t)
        return fr
    fn.cle = key; fn.agr = lambda: ph.b * max(ph.z0, ph.z1)
    _visages(fn, visage, ph.ecran, avance)
    return fn

def plan(t0, t1, key, c0, z0, c1=None, z1=None, sur=None, visage=NON_DECLARE):
    film.plan(t0, t1, photo(key, c0, z0, c1, z1, sur, visage))

def doc(t0, t1, key, sur=None, visage=NON_DECLARE, **k):
    dc = cached(('doc', key, tuple(sorted(k.items()))), lambda: Document(img(key), **k))
    avance = lambda t, ts, te: clamp((t - ts) / (te - ts))
    def fn(t, ts, te):
        fr = dc.frame(avance(t, ts, te))
        if sur: sur(fr, t)
        return fr
    fn.cle = key; fn.agr = lambda: 1.0
    _visages(fn, visage, dc.ecran, avance)
    film.plan(t0, t1, fn, fond_blanc=True)

def ET(titre, sous, t0, t1, **k): return lambda fr, t: etiquette(fr, t, t0, t1, titre, sous, **k)
def DT(t0, txt, leg=None, t1=None, base=1180, **k): return lambda fr, t: date(fr, t, t0, txt, leg, None, base=base, t1=t1, **k)
def ENS(*fs):
    def f(fr, t):
        for g in fs: g(fr, t)
    return f

# ------------------------------------------------------------------ visages déclarés (fractions de l'image)
V_BOULANGERS = [(0.26, 0.09, 0.34, 0.25), (0.50, 0.11, 0.58, 0.27)]   # PHO-0019 : les deux boulangers

def construire():
    """Découpage (Guidelines V1.16 § 8.2, § 9.1, § 10) : une photographie, une séquence ; chaque coupe sur les mots qui
    justifient l'image ; zooms lents seulement (aucun panoramique) ; un rappel narratif déclaré (le chariot)."""
    w = wt
    # 1. accroche : le chariot (100 €), les mêmes produits (110 €), l'économie entière (le port) ; titre sur le port
    a1, a2, m0 = cut('accroche', 'Cette'), cut('accroche', "l'ensemble"), cut('mesure', 'Mais')
    plan(0.0, a1, 'chariot', (0.36, 0.55), 1.0, (0.36, 0.55), 1.06, visage=None,
         sur=DT(w('accroche', "L'année") - 0.05, '100 €', t1=a1 + 0.1))
    plan(a1, a2, 'sardines', (0.50, 0.50), 1.0, (0.50, 0.50), 1.06, visage=None,
         sur=DT(w('accroche', 'produits,') - 0.05, '110 €', t1=a2 + 0.1))
    t_tit = S('titre') - 0.10; t_fin_tit = w('titre', 'cher.', end=True) + 0.20
    def ouv(fr, t):
        g = fade(t, t_tit, 0.4) * (1 - fade(t, t_fin_tit, 0.6))
        if g > 0:
            d = degrade_bas().copy(); d.putalpha(d.getchannel('A').point(lambda v: int(v * g))); fr.alpha_composite(d)
            tmp = Image.new('RGBA', fr.size, (0, 0, 0, 0))
            ouverture(tmp, t, t_tit, TITRE, SOUS_TITRE, taille_min=80)
            if g < 1: tmp.putalpha(tmp.getchannel('A').point(lambda v: int(v * g)))
            fr.alpha_composite(tmp)
    # « Quand cette hausse des prix touche l'ensemble de l'économie, on parle d'inflation » : le commerce mondial ;
    # notion clé à l'écran, retirée avant le carton du titre (dit par la voix, sans sous-titre)
    plan(a2, m0, 'port', C_PORT, 1.0, C_PORT, 1.08, visage=None,
         sur=ENS(ET('Inflation', 'hausse générale et durable des prix', w('accroche', "d'inflation") - 0.1, t_tit - 0.35, y0=1100), ouv))
    # 2. la mesure : le panier de l'Insee ; 5 % en un an
    m1, c0 = cut('mesure', 'Si'), cut('couts', 'Mais')
    plan(m0, m1, 'panier', (0.55, 0.45), 1.0, (0.55, 0.45), 1.06, visage=None,
         sur=ET('Insee', 'Institut national de la statistique', w('mesure', "l'Insee,") - 0.1, m1 + 0.1, y0=1100))
    plan(m1, c0, 'asperges', (0.50, 0.45), 1.0, (0.50, 0.45), 1.06, visage=None,
         sur=DT(w('mesure', '5') - 0.05, '5 %', 'en un an', t1=c0 + 0.1))
    # 3. les coûts de production : le boulanger, la farine et le four, les baguettes, les croissants
    c1, c2, c3, d0 = cut('couts', 'Si'), cut('couts', 'un'), cut('couts', 'et', 2), cut('demande', 'Une')
    plan(c0, c1, 'boulangers', (0.42, 0.40), 1.08, (0.42, 0.40), 1.14, visage=V_BOULANGERS,
         sur=ET('Coûts de production', None, c0 + 0.2, c1 + 0.1, y0=1100))
    plan(c1, c2, 'four', (0.62, 0.50), 1.0, (0.62, 0.50), 1.06, visage=None)
    plan(c2, c3, 'baguettes', (0.38, 0.62), 1.0, (0.38, 0.62), 1.06, visage=None)
    plan(c3, d0, 'croissants', (0.50, 0.50), 1.0, (0.50, 0.50), 1.03, visage=None)
    # 4. l'offre et la demande : la foule aux caisses ; les rayons vides
    d1, v1 = cut('demande', 'un'), cut('covid', "C'est")
    plan(d0, d1, 'foule', (0.45, 0.55), 1.0, (0.45, 0.55), 1.06, visage=None,
         sur=ET('L’offre et la demande', None, w('demande', "l'offre") - 0.1, d1 + 0.1, y0=1100))
    plan(d1, v1, 'vide', (0.50, 0.55), 1.0, (0.50, 0.55), 1.06, visage=None)
    # 5. la sortie du Covid : la consommation repart (étiquette « Covid-19 ») ; les usines au ralenti ; l'offre insuffisante
    v2, v3, u0 = cut('covid', 'alors'), cut('covid', 'Face'), cut('ukraine', 'En')
    plan(v1, v2, 'restaurant', (0.50, 0.50), 1.0, (0.50, 0.50), 1.06, visage=None,
         sur=ET('Covid-19', 'la sortie de crise', v1 + 0.2, v2 + 0.1, y0=1100))
    plan(v2, v3, 'usine', (0.50, 0.50), 1.0, (0.50, 0.50), 1.06, visage=None)
    plan(v3, u0, 'conteneurs', (0.50, 0.55), 1.0, (0.50, 0.55), 1.06, visage=None)
    # 6. 2022 : l'énergie, les matières premières
    u1, p0 = cut('ukraine', 'et'), cut('pouvoir', 'Quelles')
    plan(u0, u1, 'gaz', (0.60, 0.50), 1.0, (0.60, 0.50), 1.06, visage=None,
         sur=DT(w('ukraine', '2022,') - 0.05, '2022', 'guerre en Ukraine', t1=u1 + 0.1))
    plan(u1, p0, 'ble', (0.55, 0.50), 1.0, (0.55, 0.50), 1.03, visage=None)
    # 7. le pouvoir d'achat ; l'épargne
    p1, e0, b0 = cut('pouvoir', 'tu'), cut('epargne', 'Ton'), cut('bce', 'Alors,')
    plan(p0, p1, 'monnaie', (0.31, 0.50), 1.0, (0.31, 0.50), 1.06, visage=None)
    plan(p1, e0, 'penombre', (0.45, 0.50), 1.0, (0.45, 0.50), 1.06, visage=None,
         sur=ET('Pouvoir d’achat', 'en baisse', p1 + 0.15, e0 + 0.1, y0=1100))
    plan(e0, b0, 'tiroir', (0.33, 0.55), 1.0, (0.33, 0.55), 1.06, visage=None,
         sur=DT(w('epargne', '1') - 0.05, '1 000 €', t1=b0 + 0.1))
    # 8. la BCE : la zone euro ; le siège de Francfort (deux cadrages) ; les taux d'intérêt
    b1, b2, x0 = cut('bce', 'Banque'), cut('bce', 'elle'), cut('taux', 'Un')
    plan(b0, b1, 'euro', (0.27, 0.55), 1.0, (0.27, 0.55), 1.06, visage=None,
         sur=ET('Zone euro', None, w('bce', "l'inflation") - 0.1, b1 + 0.1, y0=1100))
    plan(b1, b2, 'bce', (0.50, 0.50), 1.0, (0.50, 0.50), 1.05, visage=None,
         sur=ET('BCE', 'Banque centrale européenne', b1 + 0.1, b2 + 0.1, y0=1100))
    plan(b2, x0, 'bce', (0.50, 0.38), 1.25, (0.50, 0.36), 1.31, visage=None)
    # 9. les taux : le contrat de prêt (deux cadrages) ; ménages, entreprises ; la demande ralentit ; 2 %
    x1, x2, x3, x4, x5, f0 = (cut('taux', 'En', 2), cut('taux', 'Les', 2), cut('taux', 'consomment'), cut('taux', 'la', 3),
                              cut('taux', "L'objectif"), cut('confusion', 'Et'))
    plan(x0, x1, 'contrat', (0.40, 0.55), 1.0, (0.40, 0.55), 1.06, visage=None,
         sur=ET('Taux d’intérêt', None, w('taux', 'taux') - 0.1, x1 + 0.1, y0=1100))
    plan(x1, x2, 'contrat', (0.33, 0.62), 1.30, (0.33, 0.62), 1.36, visage=None)
    plan(x2, x3, 'logements', (0.60, 0.50), 1.0, (0.60, 0.50), 1.06, visage=None)
    plan(x3, x4, 'chantier', (0.53, 0.45), 1.0, (0.53, 0.45), 1.06, visage=None)
    plan(x4, x5, 'chariots', (0.72, 0.60), 1.0, (0.72, 0.60), 1.06, visage=None)
    plan(x5, f0, 'bce_soir', (0.53, 0.45), 1.0, (0.53, 0.45), 1.06, visage=None,
         sur=DT(w('taux', 'BCE', 2) - 0.05, '2 %', 'objectif de la BCE', t1=f0 + 0.1))
    # 10. la confusion : les prix au marché ; rappel du chariot (110 €, 2 %, 112,20 € : les prix montent, moins vite)
    f1, q9 = cut('confusion', 'Reprenons'), cut('retenir', 'Ce', d=0.30)
    plan(f0, f1, 'marche', (0.50, 0.50), 1.0, (0.50, 0.50), 1.06, visage=None)
    t2 = w('confusion', '2') - 0.05; t3 = w('confusion', '112,20') - 0.05
    # « Les prix continuent donc d'augmenter, mais moins vite » : le chariot reste à l'écran avec 112,20 €
    plan(f1, q9, 'chariot', (0.36, 0.45), 1.20, (0.36, 0.45), 1.28, visage=None,
         sur=ENS(DT(w('confusion', 'passé') - 0.05, '110 €', t1=t2), DT(t2 + 0.35, '2 %', 'l’année suivante', t1=t3),
                 DT(t3 + 0.35, '112,20 €', t1=q9 + 0.1)))
    # 11. ce qu'il faut retenir (la voix dit les phrases) : fiche thématique, cinq idées, sans dates
    e = lambda x, occ=1: wt('retenir', x, occ)
    items = [('La définition', 'Une hausse générale', 'et durable des prix.', e("L'inflation")),
             ('Ses causes', 'Coûts de production, ou demande', 'supérieure à l’offre.', e('Elle')),
             ('Le pouvoir d’achat', 'Il baisse si les revenus', 'ne suivent pas.', e('Elle', 2)),
             ('La BCE', 'Elle agit sur les taux d’intérêt', 'pour maîtriser l’inflation.', e('La')),
             ('Attention', 'Moins d’inflation ne veut pas dire', 'que les prix baissent.', e('Une', 4))]
    t_f = e('Ce') - 0.1
    film.plan(q9, DUREE + 1, lambda t, ts, te: fiche(t, t_f, TITRE, SOUS_TITRE, e('retenir.') - 0.1, e('retenir.') + 0.2,
                                                     items, frise=False, y_titre=130, y0=640, pas=200), fond_blanc=True)
construire()

from sous_titres import CHUNKS
film.st = SousTitres(film, CHUNKS)

# ------------------------------------------------------------------ commandes (reprises de films/revolution)
def planche(times=None, nom='planche'):
    P = sorted(film.plans, key=lambda s: s[0])
    ts = times or [round(x, 2) for a, b, _, _ in P for x in (a + 0.2, (a + b) / 2, b - 0.2)]
    th = [film.frame(t).resize((216, 384), Image.LANCZOS) for t in ts]
    n = 12; rows = math.ceil(len(th) / n)
    pl = Image.new('RGB', (n * 220, rows * 410), BLANC); d = ImageDraw.Draw(pl)
    for i, (t, im) in enumerate(zip(ts, th)):
        x, y = (i % n) * 220, (i // n) * 410; pl.paste(im, (x, y)); d.text((x + 4, y + 388), f'{t:.1f}', font=F(18, 500), fill=NOIR)
    pl.save(f'{OUT}/{nom}.jpg', quality=88); print(f'{OUT}/{nom}.jpg', len(ts))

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
        open(f'{OUT}/inflation.srt', 'w', encoding='utf-8').write('\n'.join(lignes)); print(f'{OUT}/inflation.srt', len(lignes))
    elif cmd == 'video':
        film.rendre(f'{OUT}/inflation', AUDIO, OUT)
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
            fr = Photo(img('port'), C_PORT, 1.0, zone=zone('port', C_PORT)).frame(0.5); fr.alpha_composite(degrade_bas())
            ouverture(fr, 10.0, 0.0, TITRE, SOUS_TITRE, taille_min=80)
            fr.convert('RGB').save(f'{OUT}/vignette.jpg', quality=92)
            nom = 'vignette.usage.json'
        REGT = {r['sha256']: r for r in REG.values()}
        def kind(p, h): return 'carte' if REGT.get(h, {}).get('categorie', '') == 'carte' else 'visuel'
        chemins = sorted(set(USED.values())) if cmd == 'usage' else [R(IMG['port'])]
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
