"""Albert Camus — Face à l'absurde (charte DIRECTION_ARTISTIQUE.md, Guidelines V1.14).

Squelette de films/victor-hugo (par films/darwin et films/croisades) ; découpage de la planche V2 validée par l'éditeur
le 11/12/2026, avec ses corrections : Camus né à Mondovi et élevé à Alger (aucune image ni légende ne situe sa naissance
à Alger : « Algérie » sur le premier plan, « Alger » seulement quand la voix dit « quartier populaire d'Alger ») ;
procès de Meursault par les seuls détails de la cigarette et du café (dactylographe retirée). Amphore et Tipasa : seulement
une fois VÉRIFIÉ, sinon remplacements automatiques (REMPLACE). Voix Vivienne (une requête, 11/12/2026), minutage mot à
mot minutage_vivienne.json (minutage.py) ; musique score.py.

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
MAG = os.environ.get('CW_MAG', os.path.join(BIB, '..', 'culture-scroll-bibliotheque-fichiers-1'))
OUT = os.environ.get('VH_OUT', '/home/claude/films/camus/out')
AUDIO = os.environ.get('VH_AUDIO', '/home/claude/films/camus/mix.wav')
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
from ressources import IMG
def img(k): return R(IMG[k])
OK = lambda k: REG[IMG[k]]['statut'] == 'VÉRIFIÉ'
AMPHORE, TIPASA = OK('vase'), OK('tipasa')     # sinon : dessin du Met / port d'Alger et von Stuck (VÉRIFIÉ)

MIN = json.load(open(os.path.join(ICI, 'minutage_vivienne.json')))
DUREE = json.load(open(os.path.join(ICI, 'audio_vivienne.json')))['duree']
TOTAL = DUREE  # attendu par render.py (relevé du contrôle avant rendu)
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

# ------------------------------------------------------------------ outils de plan
# Contrôle permanent des visages (charte § 8.3) : tout plan d'image déclare le visage du personnage identifié
# (visage = (u0, v0, u1, v1) en fractions de l'image, ou une liste ; [] si aucun personnage identifié) ;
# outils/lecture_surimpressions.py vérifie qu'aucune surimpression ne le recouvre, du début à la fin du mouvement.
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

def photo(key, c0, z0, c1=None, z1=None, sur=None, visage=NON_DECLARE):
    ph = cached(('ph', key, c0, z0, c1, z1), lambda: Photo(img(key), c0, z0, c1, z1))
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

# ------------------------------------------------------------------ visages déclarés (fractions de l'image)
V_CAMUS = (0.60, 0.17, 0.75, 0.37)        # PHO-0108, Uppsala
V_PUPITRE = (0.61, 0.19, 0.74, 0.38)      # PHO-0109, profil au pupitre
V_PRESSE = (0.27, 0.14, 0.41, 0.31)       # PHO-0123, Stockholm
V_NOBEL = (0.43, 0.37, 0.54, 0.52)        # PHO-0122, banquet

def noir(t_a, t_b, maxi=0.92):
    """Fondu lent au noir (mort de Camus) : de t_a à t_b."""
    def f(fr, t):
        a = smooth(clamp((t - t_a) / max(0.1, t_b - t_a))) * maxi
        if a > 0: fr.alpha_composite(Image.new('RGBA', fr.size, (0, 0, 0, int(255 * a))))
    return f

def construire():
    # 1. Sisyphe (von Stuck) : le dos sous le rocher, les jambes qui poussent, le tableau entier et son nom
    a1, a2, a3 = cut('sisyphe', 'Chaque'), cut('sisyphe', 'Pour'), cut('camus', 'Et')
    plan(0.0, a1, 'stuck', (0.45, 0.28), 1.2, (0.45, 0.28), 1.28, visage=None)
    plan(a1, a2, 'stuck', (0.40, 0.62), 1.1, (0.55, 0.62), 1.1, visage=None)
    plan(a2, a3, 'stuck', (0.50, 0.50), 1.0, sur=ET('Sisyphe', 'peinture, 1920', a2 + 0.2, a3 + 0.1, y0=1500), visage=None)
    # 2. l'écrivain (Stockholm, presse, entière sur fond clair), puis le titre dit par la voix sur Camus à Uppsala
    t_tit = S('titre') - 0.15; t_fin_tit = wt('titre', "l'absurde.", end=True) + 0.35; e0 = cut('enfance', 'Albert')
    doc(a3, t_tit - 0.35, 'presse', box=(230, 1250), marge=40, z0=1.0, z1=1.03, foyer=(0.35, 0.3), visage=V_PRESSE)
    def ouv(fr, t):
        g = fade(t, t_tit - 0.3, 0.5) * (1 - fade(t, t_fin_tit, 0.6))
        if g > 0:
            d = degrade_bas().copy(); d.putalpha(d.getchannel('A').point(lambda v: int(v * g))); fr.alpha_composite(d)
            tmp = Image.new('RGBA', fr.size, (0, 0, 0, 0)); ouverture(tmp, t, t_tit, 'Albert Camus', 'Face à l’absurde')
            if g < 1: tmp.putalpha(tmp.getchannel('A').point(lambda v: int(v * g)))
            fr.alpha_composite(tmp)
    plan(t_tit - 0.35, e0, 'camus', (0.68, 0.40), 1.12, (0.68, 0.40), 1.12, sur=ouv, visage=V_CAMUS)
    # 3. l'Algérie (naissance : pas de lieu précis à l'écran), puis Alger quand la voix le nomme
    e1, e2, c0 = cut('enfance', 'Son'), cut('enfance', 'Il'), cut('ecole', 'Grâce')
    plan(e0, e1, 'port', (0.30, 0.50), 1.0, (0.52, 0.50), 1.0, sur=ET('Algérie', 'vers 1890', e0 + 0.3, e1 + 0.1), visage=None)
    plan(e1, e2, 'alger', (0.40, 0.78), 1.5, (0.40, 0.78), 1.58, visage=None)
    plan(e2, c0, 'alger', (0.30, 0.55), 1.0, (0.55, 0.55), 1.0,
         sur=ET('Alger', 'vers 1890', e2 + 0.2, wt('enfance', 'et') + 0.4), visage=None)
    # 4. l'école et la philosophie
    c1, q0 = cut('ecole', 'puis'), cut('question', 'Une')
    plan(c0, c1, 'classe', (0.36, 0.50), 1.0, (0.36, 0.50), 1.08, visage=None)
    plan(c1, q0, 'lecture', (0.58, 0.50), 1.0, (0.58, 0.50), 1.04, visage=None)
    # 5. la question ; Le Mythe de Sisyphe
    q1, m0, r0 = cut('question', 'Quel'), cut('mythe', 'En'), cut('routine', 'Se')
    plan(q0, q1, 'pupitre', (0.66, 0.35), 1.1, visage=V_PUPITRE)
    if TIPASA: plan(q1, m0, 'tipasa', (0.50, 0.58), 1.0, (0.62, 0.58), 1.0, visage=None)
    else: plan(q1, m0, 'port', (0.58, 0.24), 1.3, (0.66, 0.24), 1.3, visage=None)
    mt = ET('Le Mythe de Sisyphe', '1942', m0 + 0.1, r0 + 0.15, y0=1480)
    if AMPHORE: plan(m0, r0, 'vase', (0.60, 0.42), 1.0, (0.60, 0.42), 1.05, sur=mt, visage=None)
    else: plan(m0, r0, 'met', (0.72, 0.32), 1.25, (0.72, 0.32), 1.32, sur=mt, visage=None)
    # 6. la routine, la rupture (validées)
    r1, r2, b0, s0 = cut('routine', 'rentrer'), cut('routine', 'Recommencer'), cut('aquoibon', "Jusqu'au"), cut('absurde', "L'être")
    plan(r0, r1, 'tram', (0.45, 0.45), 1.05, (0.45, 0.45), 1.1, visage=None)
    plan(r1, r2, 'gare', (0.45, 0.60), 1.1, visage=None)
    plan(r2, b0, 'bureau', (0.40, 0.50), 1.0, (0.62, 0.50), 1.0, visage=None)
    plan(b0, s0, 'bureau', (0.84, 0.38), 1.8, visage=None)
    film.coupes = {b0}
    # 7. l'absurde
    s1, s2, x0 = cut('absurde', 'Le'), cut('absurde', "C'est"), cut('etranger', 'La')
    plan(s0, s1, 'lecture', (0.64, 0.62), 1.55, visage=None)
    plan(s1, s2, 'alger', (0.62, 0.24), 1.35, (0.62, 0.24), 1.42, visage=None)
    ab = ET('L’absurde', None, wt('absurde', 'entre') - 0.1, x0 + 0.15, y0=1040)
    if TIPASA: plan(s2, x0, 'tipasa', (0.86, 0.62), 1.45, sur=ab, visage=None)
    else: plan(s2, x0, 'stuck', (0.36, 0.32), 1.18, (0.36, 0.32), 1.25, sur=ab, visage=None)
    # 8. L'Étranger : le rivage, puis les seuls détails de la cigarette et du café
    x1, x2, x3, x4, k0 = cut('etranger', 'Au'), cut('etranger', 'On'), cut('etranger', 'fumé'), cut('etranger', 'Meursault', 2), cut('comment', 'Mais')
    plan(x0, x1, 'port', (0.20, 0.72), 1.35, (0.28, 0.72), 1.35, sur=ET('L’Étranger', '1942', x0 + 0.2, wt('etranger', 'Sur') + 1.6, y0=1480), visage=None)
    plan(x1, x2, 'cigarette', (0.32, 0.55), 1.0, (0.32, 0.55), 1.06, visage=None)
    plan(x2, x3, 'cafe', (0.55, 0.55), 1.25, (0.55, 0.55), 1.38, visage=None)
    plan(x3, x4, 'cigarette', (0.22, 0.66), 1.45, (0.22, 0.66), 1.52, visage=None)
    plan(x4, k0, 'cafe', (0.45, 0.50), 1.0, (0.52, 0.50), 1.0, visage=None)
    # 9. comment vivre ; la Résistance et Combat
    k1, p0 = cut('resistance', 'Pendant'), cut('peste', 'En')
    plan(k0, k1, 'camus', (0.67, 0.40), 1.1, visage=V_CAMUS)
    plan(k1, p0, 'rotative', (0.55, 0.45), 1.0, (0.55, 0.45), 1.1, visage=None)
    # 10. La Peste : Oran (vue du début du XXe siècle, datée à l'écran), le départ impossible, les soignants
    p1, p2, p3, g0 = cut('peste', 'Les'), cut('peste', 'Un'), cut('peste', 'Le'), cut('reponse', 'À')
    p1 = cut('peste', 'frappe')
    plan(p0, p1, 'oran', (0.62, 0.42), 1.1, (0.62, 0.42), 1.16, sur=ET('La Peste', '1947', p0 + 0.15, p1 + 0.15, y0=1480), visage=None)
    plan(p1, p2, 'oran', (0.30, 0.52), 1.3, (0.42, 0.52), 1.3, sur=ET('Oran', 'début du XXe siècle', p1 + 0.15, p2 + 0.15, y0=150), visage=None)
    plan(p2, p3, 'gare', (0.30, 0.55), 1.1, (0.50, 0.55), 1.1, visage=None)
    plan(p3, g0, 'infirmieres', (0.50, 0.55), 1.0, (0.50, 0.55), 1.06, visage=None)
    # 11. la réponse
    g1, n0 = cut('reponse', 'Même'), cut('nobel', 'En')
    plan(g0, g1, 'pupitre', (0.62, 0.45), 1.0, (0.62, 0.45), 1.05, visage=V_PUPITRE)
    plan(g1, n0, 'chirurgie', (0.55, 0.50), 1.0, (0.55, 0.50), 1.1, visage=None)
    # 12. le Nobel (banquet, Stockholm, entier sur fond clair) ; 44 ans ; fondu lent au noir
    n1, h0 = cut('nobel', 'Il'), cut('heureux', 'Quant')
    doc(n0, n1, 'nobel', box=(230, 1250), marge=40, z0=1.0, z1=1.03, foyer=(0.5, 0.45),
        sur=ET('Albert Camus', 'prix Nobel de littérature', n0 + 0.15, n1 + 0.15, y0=30), visage=V_NOBEL)
    plan(n1, h0, 'pupitre', (0.68, 0.30), 1.1, sur=noir(wt('nobel', 'Un') - 0.2, h0), visage=V_PUPITRE)
    # 13. Sisyphe heureux : retour au mythe, fin sur le portrait de Camus
    h1, q9 = cut('heureux', 'Pourtant'), cut('essentiel', 'Ce', d=0.30)
    if AMPHORE: plan(h0, h1, 'vase', (0.32, 0.48), 1.0, (0.58, 0.48), 1.0, visage=None)
    else: plan(h0, h1, 'met', (0.84, 0.34), 1.4, (0.78, 0.34), 1.4, visage=None)
    plan(h1, q9, 'camus', (0.67, 0.42), 1.0, (0.67, 0.42), 1.12, visage=V_CAMUS)
    # 14. ce qu'il faut retenir (intitulés à l'écran, la voix dit les phrases)
    w = lambda x, occ=1: wt('essentiel', x, occ)
    items = [('L’ABSURDE', 'Chercher un sens dans un monde', 'qui ne répond pas.', w("L'être")),
             ('LA RÉVOLTE', 'En prendre conscience et vivre', 'pleinement malgré tout.', w('Prendre')),
             ('LA SOLIDARITÉ', 'Donner une valeur à ses actes', 'aux côtés des autres.', w('Donner'))]
    t_f = w('Ce') - 0.1
    film.plan(q9, DUREE + 1, lambda t, ts, te: fiche(t, t_f, 'Albert Camus', '1913 – 1960', t_f + 0.6, t_f + 0.9, items,
                                                     frise=False, y_titre=130, y0=760, pas=300), fond_blanc=True)
construire()

from sous_titres import CHUNKS
film.st = SousTitres(film, CHUNKS)

# ------------------------------------------------------------------ commandes (reprises de films/darwin)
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
        open(f'{OUT}/camus.srt', 'w', encoding='utf-8').write('\n'.join(lignes)); print(f'{OUT}/camus.srt', len(lignes))
    elif cmd == 'video':
        film.rendre(f'{OUT}/camus', AUDIO, OUT)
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
            fr = Photo(img('camus'), (0.68, 0.40), 1.12).frame(0.5); fr.alpha_composite(degrade_bas())
            ouverture(fr, 10.0, 0.0, 'Albert Camus', 'Face à l’absurde')
            fr.convert('RGB').save(f'{OUT}/vignette.jpg', quality=92)
            nom = 'vignette.usage.json'
        REGT = {r['sha256']: r for r in REG.values()}
        def kind(p, h): return 'carte' if REGT.get(h, {}).get('categorie', '') == 'carte' else 'visuel'
        chemins = sorted(set(USED.values())) if cmd == 'usage' else [R(IMG['camus'])]
        res = [dict(chemin=p, sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest()) for p in chemins]
        for x in res: x['type'] = kind(x['chemin'], x['sha256'])
        res.append(dict(chemin=POLICE, sha256=hashlib.sha256(open(POLICE, 'rb').read()).hexdigest(), type='police'))
        u = {'ressources': res, 'textes': sorted(TXT)}
        if cmd == 'usage':
            P = sorted(film.plans, key=lambda s: s[0])
            def scene(t): return max((k for k in MIN if MIN[k]['debut'] <= t + 0.3), key=lambda k: MIN[k]['debut'], default='sisyphe')
            u['plans'] = [dict(image=os.path.basename(R(IMG[fn.cle])), t0=round(a, 2), t1=round(b, 2), scene=scene(a), credit=None)
                          for a, b, fn, _ in P if getattr(fn, 'cle', None) in IMG]
        json.dump(u, open(f'{OUT}/{nom}', 'w'), ensure_ascii=False, indent=0)
        print(nom, len(res), 'ressources,', len(TXT), 'textes')
