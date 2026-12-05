"""Fiche finale « Ce qu’il faut retenir. » — modèle graphique de la collection (Guidelines V1.5 § 5.1).

Référence validée par l'éditeur le 30/11/2026 : la fiche de Jules César (V2). Ce module en reprend exactement la
composition, la typographie, les animations et les paramètres, pour toutes les capsules. Il ne contient rien de propre
à un sujet : tout passe par les arguments. Les valeurs par défaut sont celles de Jules César (test de non-régression :
films/jules-cesar, `python3 fiche_retenir.py --test` dans le dossier de l'atelier, avec CW_FILM réglé sur ce film).

Usage dans film.py :
    from fiche_retenir import fiche
    m_fiche = fiche(nom='JULES CÉSAR', dates='vers 100 – 44 av. J.-C.', role='Général et homme politique romain',
                    etapes=[('58-52 av. J.-C.', 'Conquête de la Gaule', ('retenir', 'Conquérant')), …],   # 4 à 6 étapes
                    message=('Jamais empereur,', 'il a ouvert la voie à l’Empire romain.'),
                    fond='met_192717.jpg', fond_cadre=(1.35, 0.34, 0.33),
                    t_identite=('retenir', 'Jules'), t_role=('retenir', 'général'), t_message=('retenir', 'Sans'))
    fn(S('retenir') - 0.3, TOTAL, m_fiche, xf=0.5); NOSUB.append((S('retenir') - 0.3, TOTAL))

Principes (à conserver d'une capsule à l'autre ; adapter seulement le fond, les textes et, si besoin, les couleurs) :
  1. Annonce « Ce qu’il faut retenir. » au centre (Cinzel 900, 84 px, doré), qui glisse ensuite en en-tête (62 %).
  2. Identité : nom (Cinzel 900, 112 px, dégradé doré), dates (Cinzel 52 px, crème), rôle (Cormorant italique 52 px, or).
  3. Frise verticale à gauche (axe x = 150, première étape y = 700, pas de 190 px) : chaque étape = date (Cinzel 900,
     54 px, or) + libellé (Cormorant 54 px, crème) ; apparition synchronisée avec la voix, glissement de 40 px, point qui
     brille puis reste ; tout reste visible jusqu'à la synthèse complète.
  4. Message clé en bas (filet doré à y = 1655 ; deux lignes en Cormorant italique 64 et 58 px).
  5. Fond : image emblématique du sujet à droite, à peine présente (27 % d'opacité), sur un brun très sombre ; pas de
     sous-titres pendant la fiche ; composition maintenue jusqu'à la fin, fondu au noir de 0,9 s.
  6. Formulations synthétiques, complémentaires de la voix ; 5 étapes au plus ; libellés de 30 caractères au plus.
"""
import os, sys
import numpy as np
if os.environ.get('CW_FILM') and os.environ['CW_FILM'] not in sys.path:
    sys.path.insert(0, os.environ['CW_FILM'])          # engine lit script.py et vo/timing.json du film en cours
from lib import *
from engine import wt, cached

COULEURS = {'or': GOLD, 'or_clair': GOLD2, 'creme': CREAM, 'axe': (176, 132, 70), 'fond': ((26, 20, 14), (16, 12, 9)),
            'teinte_fond': (1.0, 0.92, 0.8)}


POLICES = {'titre': ('cinzel9', 84), 'nom': ('cinzel9', 112), 'dates': ('cinzel', 52), 'role': ('corm_i', 52),
           'date': ('cinzel9', 54), 'txt': ('corm', 54), 'k1': ('corm_i', 64), 'k2': ('corm_i', 58)}


def fiche(nom, dates, role, etapes, message, fond, fond_cadre=(1.35, 0.34, 0.33), t_identite=None, t_role=None,
          t_message=None, couleurs=None, titre='Ce qu’il faut retenir.', polices=None, interligne=56,
          frise=(150, 700, 190)):
    """polices : {clé: (police, taille[, graisse])} pour adapter la typographie au sujet (ex. Montserrat pour un sujet
    contemporain, Inflation 05/12/2026) ; un libellé d'étape peut tenir sur deux lignes (« \\n », interligne en px).
    nom vide : pas de bloc d'identité (sujet non biographique) ; message None : pas de message clé ;
    frise : (axe x, y de la première étape, pas vertical)."""
    C = dict(COULEURS, **(couleurs or {}))
    P = dict(POLICES, **(polices or {}))
    Fo = lambda k: font(*P[k])

    def m_fiche(t, sh):
        T = lambda sc, w_: wt(sc, w_) - sh.t0

        def bg():
            src = treat(fond, 'color', 3000)
            im = np.asarray(render_cam(src, (0, 0, W, H), *fond_cadre), np.float32)
            y, x = np.mgrid[0:H, 0:W].astype(np.float32)
            fade = np.clip((x - 320) / 700, 0, 1)[..., None] * 0.27 + 0.05
            haut, bas = np.array(C['fond'][0], np.float32), np.array(C['fond'][1], np.float32)
            base = bas + (haut - bas) * (1 - y / H)[..., None]                        # brun très sombre, plus clair en haut
            return base * (1 - fade) + im * fade * np.array(C['teinte_fond'], np.float32)
        fr = cached(('fichebg', fond, fond_cadre), bg).copy()
        # 1. annonce, puis en-tête
        ta = ease_io((t - (T(*(t_identite or etapes[0][2])) - 0.5)) / 0.7)
        a0 = ease_out(t / 0.5)
        hd = cached(('fh', titre), lambda: gradient_text(titre, Fo('titre'), tracking=4, glow=18))
        paste_rgba(fr, hd, W / 2, lerp(880, 215, ta), a0, lerp(1.0, 0.62, ta))
        lw = int(lerp(320, 200, ta) * ease_out((t - 0.3) / 0.6))
        yl = int(lerp(960, 262, ta))
        if lw > 2:
            fr[yl:yl + 3, W // 2 - lw:W // 2 + lw] = np.array(C['or'], np.float32)
        # 2. identité
        ti = T(*t_identite) - 0.2 if nom else 0
        ai = ease_out((t - ti) / 0.6) if nom else 0
        if ai > 0:
            n1 = cached(('fn', nom), lambda: gradient_text(nom, Fo('nom'), tracking=10, glow=20))
            paste_rgba(fr, n1, W / 2, 390, ai, lerp(1.06, 1.0, ease_out((t - ti) / 0.9)))
            d1 = cached(('fd', dates), lambda: draw_text_rgba(dates, Fo('dates'), fill=C['creme'], tracking=6, shadow=10))
            paste_rgba(fr, d1, W / 2, 492, ai)
            tg = T(*t_role) - 0.1
            if role:
                r1 = cached(('fr1', role), lambda: draw_text_rgba(role, Fo('role'), fill=C['or_clair'], shadow=10))
                paste_rgba(fr, r1, W / 2, 566, ease_out((t - tg) / 0.5))
        # 3. frise
        ax, y0, dy = frise
        ends = [T(*k[2]) for k in etapes]
        prog = clamp((t - (ends[0] - 0.4)) / 0.8)
        if prog > 0:
            ylast = y0 + dy * (len(etapes) - 1)
            cur = y0 - 56 + (ylast - 26 - (y0 - 56)) * ease_io(prog)
            fr[y0 - 56:int(cur), ax - 2:ax + 2] = np.array(C['axe'], np.float32)
        for i, (date, txt, key) in enumerate(etapes):
            te = T(*key) - 0.15
            a = ease_out((t - te) / 0.5)
            if a <= 0:
                continue
            y = y0 + i * dy
            yd = y - 26
            hi = clamp(1 - (t - te - 1.6) / 1.2) if t > te else 1.0
            r = 12 + 5 * hi
            Y, X = np.ogrid[yd - 26:yd + 27, ax - 26:ax + 27]
            dm = ((X - ax) ** 2 + (Y - yd) ** 2) <= r * r
            sl = fr[yd - 26:yd + 27, ax - 26:ax + 27]
            sl[dm] = sl[dm] * (1 - a) + np.array(C['or_clair'], np.float32) * a
            dx_ = (1 - ease_out((t - te) / 0.6)) * 40
            dt_ = cached(('fdt', date), lambda: draw_text_rgba(date, Fo('date'), fill=C['or_clair'], tracking=2, shadow=10))
            paste_rgba(fr, dt_, ax + 40 + dt_.width / 2 - 40 + dx_, y - 26, a, 1 + 0.05 * hi)
            for j, ligne in enumerate(txt.split('\n')):
                tx = cached(('ftx', ligne), lambda: draw_text_rgba(ligne, Fo('txt'), fill=C['creme'], shadow=10))
                paste_rgba(fr, tx, ax + 40 + tx.width / 2 - 40 + dx_, y + 42 + j * interligne, a)
        # 4. message clé
        tk = T(*t_message) - 0.1 if message else 0
        ak = ease_out((t - tk) / 0.7) if message else 0
        if ak > 0:
            lk = int(300 * ak)
            fr[1655:1658, W // 2 - lk:W // 2 + lk] = np.array(C['or'], np.float32)
            k1 = cached(('fk1', message[0]), lambda: draw_text_rgba(message[0], Fo('k1'), fill=C['or_clair'], shadow=12))
            k2 = cached(('fk2', message[1]), lambda: draw_text_rgba(message[1], Fo('k2'), fill=C['creme'], shadow=12))
            paste_rgba(fr, k1, W / 2, 1712, ak)
            paste_rgba(fr, k2, W / 2, 1782, ease_out((t - tk - 0.4) / 0.7))
        fade = 1 - ease_io((t - (sh.t1 - sh.t0 - 0.9)) / 0.9)
        return fr * fade
    return m_fiche


if __name__ == '__main__' and '--test' in __import__('sys').argv:
    # Non-régression : le modèle doit reproduire au pixel près la fiche validée de Jules César.
    import sys, os
    sys.path.insert(0, os.environ['CW_FILM'])
    import film as F
    m = fiche(nom='JULES CÉSAR', dates='vers 100 – 44 av. J.-C.', role='Général et homme politique romain', etapes=F.FICHE,
              message=('Jamais empereur,', 'il a ouvert la voie à l’Empire romain.'), fond='met_192717.jpg',
              t_identite=('retenir', 'Jules'), t_role=('retenir', 'général'), t_message=('retenir', 'Sans'))
    sh = [s for s in F.shots if getattr(s, 'fn', None) is F.m_fiche][0]
    ok = True
    for tt in (0.3, 2.0, 7.0, 12.0, 17.0, 22.0, sh.t1 - sh.t0 - 0.3):
        a, b = F.m_fiche(tt, sh), m(tt, sh)
        ok &= bool(np.array_equal(a, b))
    print('fiche_retenir : identique à la fiche validée de Jules César' if ok else 'ÉCART avec la fiche validée')
    sys.exit(0 if ok else 1)
