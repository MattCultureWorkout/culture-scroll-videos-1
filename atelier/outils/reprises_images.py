#!/usr/bin/env python3
"""Contrôle des reprises d'images et relevé des coupes (Guidelines V1.15 § 8.2 et § 14).

  python3 outils/reprises_images.py <dossier_film>          contrôle ; code 0 = conforme, 1 = reprise non déclarée

Lit le relevé de rendu `<film>/out/usage.json` (plans : image, t0, t1), produit par `film.py usage`.

1. **Une image, une séquence** : des plans consécutifs sur la même image forment une séquence (plusieurs cadrages
   successifs admis). Une image qui revient après une autre image est une **reprise**, refusée sauf **rappel narratif
   explicite** déclaré dans `<film>/rappels_narratifs.json` : {"PHO-0108": "retour au portrait de l'ouverture", ...}.
2. **Recadrages enregistrés sous des noms distincts** : deux ressources différentes qui viennent du même fichier source
   (même `fichier_original`, même `url_fichier`, `derive_de` commun au registre) ou dont les images se ressemblent
   (empreinte perceptive dHash) sont signalées, et comptées comme une seule image pour la règle 1.
3. **Coupes et voix** (relevé pour contrôle humain, non bloquant) : pour chaque plan, les mots déjà entendus avant
   la coupe et les mots entendus pendant la première seconde du plan (`minutage_vivienne.json`), écrits dans
   `<film>/controle/coupes.txt` : lire la séquence jusqu'à l'apparition du plan, puis se demander si les mots déjà
   entendus suffisent à comprendre le choix de l'image.
"""
import csv, json, os, sys
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))
BIBLIO = os.path.realpath(os.path.join(ICI, '..', '..', '..', 'culture-scroll-bibliotheque'))
SEUIL_DHASH = 6   # bits différents sur 64 : au-dessous, deux fichiers montrent la même image


def dhash(chemin, n=8):
    im = Image.open(chemin).convert('L').resize((n + 1, n), Image.LANCZOS)
    p = list(im.tobytes())
    return sum(1 << i for i in range(n * n) if p[(i // n) * (n + 1) + i % n] > p[(i // n) * (n + 1) + i % n + 1])


def registre():
    p = os.path.join(BIBLIO, 'registre.csv')
    return {r['id']: r for r in csv.DictReader(open(p, encoding='utf-8'))} if os.path.exists(p) else {}


def main(film):
    film = os.path.realpath(film)
    u = json.load(open(os.path.join(film, 'out', 'usage.json')))
    plans = sorted(u.get('plans', []), key=lambda p: p['t0'])
    rp = os.path.join(film, 'rappels_narratifs.json')
    rappels = json.load(open(rp)) if os.path.exists(rp) else {}
    reg = registre()
    ident = lambda img: os.path.splitext(img)[0]
    chemins = {os.path.basename(r['chemin']): r['chemin'] for r in u.get('ressources', []) if r.get('type') == 'visuel'}

    # 2. même source sous des identifiants distincts
    ids = sorted({ident(p['image']) for p in plans})
    groupe = {i: i for i in ids}
    def racine(i):
        while groupe[i] != i: i = groupe[i]
        return i
    def unir(a, b, motif):
        ra, rb = racine(a), racine(b)
        if ra != rb:
            groupe[rb] = ra; alertes.append(f'même source : {a} et {b} ({motif}) — comptées comme une seule image')
    alertes = []
    for k in ('fichier_original', 'url_fichier', 'derive_de'):
        vus = {}
        for i in ids:
            v = (reg.get(i, {}).get(k) or '').strip()
            if v and not v.endswith('/'):
                if v in vus: unir(vus[v], i, k)
                else: vus[v] = i
    h = {}
    for i in ids:
        c = chemins.get(i + '.jpg') or chemins.get(i + '.png')
        if c and os.path.exists(c): h[i] = dhash(c)
    for a in h:
        for b in h:
            if a < b and bin(h[a] ^ h[b]).count('1') <= SEUIL_DHASH: unir(a, b, 'images presque identiques')

    # 1. une image, une séquence
    seqs = []
    for p in plans:
        g = racine(ident(p['image']))
        if seqs and seqs[-1][0] == g: seqs[-1][2] = p['t1']
        else: seqs.append([g, p['t0'], p['t1']])
    vues, reprises = {}, []
    for g, a, b in seqs:
        if g in vues:
            justif = rappels.get(g)
            reprises.append((g, vues[g], (a, b), justif))
        vues.setdefault(g, (a, b))
    print(f'{os.path.basename(film)} : {len(plans)} plans, {len(seqs)} séquences, {len(vues)} images distinctes')
    for x in alertes: print('  ' + x)
    bloquant = 0
    for g, (a0, b0), (a, b), justif in reprises:
        if justif:
            print(f'  rappel narratif déclaré : {g} ({a0:.1f}–{b0:.1f} s puis {a:.1f}–{b:.1f} s) — {justif}')
        else:
            bloquant += 1
            print(f'  REPRISE NON DÉCLARÉE : {g} ({a0:.1f}–{b0:.1f} s puis {a:.1f}–{b:.1f} s)')

    # 3. relevé des coupes
    mp = os.path.join(film, 'minutage_vivienne.json')
    if os.path.exists(mp):
        m = json.load(open(mp))
        mots = sorted((w['s'], w['w']) for s in m.values() if isinstance(s, dict) for w in s.get('words', []))
        L = []
        for p in plans:
            avant = ' '.join(w for t, w in mots if p['t0'] - 4 <= t < p['t0'])
            debut = ' '.join(w for t, w in mots if p['t0'] <= t < p['t0'] + 1.0)
            L.append(f"{p['t0']:7.2f} {ident(p['image']):9s} … {avant[-60:]:>60s} ‖ {debut}")
        os.makedirs(os.path.join(film, 'controle'), exist_ok=True)
        open(os.path.join(film, 'controle', 'coupes.txt'), 'w').write(
            'Coupes : temps, image, mots déjà entendus ‖ mots de la première seconde du plan\n' + '\n'.join(L) + '\n')
        print(f'  relevé des coupes : controle/coupes.txt ({len(L)} plans, à relire avec la voix)')
    print('CONFORME' if not bloquant else f'BLOQUÉ : {bloquant} reprise(s) non déclarée(s)')
    return 1 if bloquant else 0


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print(__doc__); sys.exit(2)
    sys.exit(main(sys.argv[1]))
