"""Génère les éléments vectoriels de la charte (quarts d'anneau, géométrie annotée, palette) et vérifie que le module
reproduit les écrans de référence. Usage : python3 references.py <dossier direction_artistique>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charte import *

def hexa(c): return '#%02X%02X%02X' % c

def ecrire(dest):
    v = os.path.join(dest, 'vecteurs'); os.makedirs(v, exist_ok=True)
    for q in ('br', 'bl', 'tl', 'tr'):
        open(f'{v}/quart_anneau_{q}_corail.svg', 'w').write(ring_svg(100, q, CORAIL))
    open(f'{v}/quart_anneau_br_safran.svg', 'w').write(ring_svg(100, 'br', SAFRAN))
    open(f'{v}/quart_anneau_tl_safran_date.svg', 'w').write(ring_svg(96, 'tl', SAFRAN))
    open(f'{v}/quart_anneau_br_fiche_ep042.svg', 'w').write(ring_svg(64, 'br', CORAIL, ep=0.42))
    # géométrie annotée
    R = 200; r0 = R * (1 - EP); X0, Y0 = 90, 70
    path = ring_svg(R, 'br', CORAIL).split('<path d="')[1].split('"')[0]
    g = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="400" viewBox="0 0 900 400" font-family="Outfit, sans-serif">
<rect width="900" height="400" fill="#FFFFFF"/>
<g transform="translate({X0 - R},{Y0 - R})">
<circle cx="{R}" cy="{R}" r="{R}" fill="none" stroke="#CCCCCC" stroke-dasharray="6 6"/>
<circle cx="{R}" cy="{R}" r="{r0:.0f}" fill="none" stroke="#CCCCCC" stroke-dasharray="6 6"/>
<path d="{path}" fill="{hexa(CORAIL)}"/>
<circle cx="{R}" cy="{R}" r="5" fill="#111111"/>
<line x1="{R}" y1="{R}" x2="{2 * R}" y2="{R}" stroke="#111111" stroke-width="2"/>
</g>
<text x="{X0 - 70}" y="{Y0 - 14}" font-size="20" fill="#111111">centre</text>
<text x="{X0 + 215}" y="{Y0 + 8}" font-size="20" fill="#111111">R (rayon extérieur)</text>
<text x="330" y="{Y0 + 170}" font-size="20" fill="#111111">épaisseur 0,40 R · rayon intérieur 0,60 R · bouts radiaux nets</text>
<text x="330" y="{Y0 + 140}" font-size="20" fill="#111111">quadrant « br » · tracé par balayage horaire, 0,55 à 0,75 s</text>
</svg>
'''
    open(f'{v}/quart_anneau_geometrie.svg', 'w').write(g)
    cols = [('Corail', CORAIL), ('Safran', SAFRAN), ('Bleu canard', CANARD), ('Blanc', BLANC), ('Noir', NOIR), ('Gris', GRIS), ('Filet', FILET), ('Terre', TERRE)]
    p = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="190" viewBox="0 0 1040 190" font-family="Outfit, sans-serif"><rect width="1040" height="190" fill="#FFFFFF"/>']
    for i, (n, c) in enumerate(cols):
        x = 20 + i * 127
        p.append(f'<rect x="{x}" y="20" width="110" height="100" fill="{hexa(c)}" stroke="#DDDDDD"/>')
        p.append(f'<text x="{x}" y="145" font-size="17" fill="#111111">{n}</text><text x="{x}" y="168" font-size="15" fill="#6E6E6E">{hexa(c)}</text>')
    p.append('</svg>\n'); open(f'{v}/palette.svg', 'w').write(''.join(p))
    print('vecteurs →', v)

F1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../culture-scroll-bibliotheque-fichiers-1/fichiers')

def _planche(images, legendes, sortie, larg=360):
    """Bande horizontale d'étapes (vignettes 9:16 légendées)."""
    h = int(larg * H / W); pl = Image.new('RGB', (len(images) * (larg + 20) + 20, h + 90), BLANC)
    d = ImageDraw.Draw(pl)
    for i, (im, lg) in enumerate(zip(images, legendes)):
        pl.paste(im.convert('RGB').resize((larg, h), Image.LANCZOS), (20 + i * (larg + 20), 20))
        d.text((20 + i * (larg + 20), h + 34), lg, font=F(26, 500), fill=NOIR)
    pl.save(sortie)

def surimpressions(dest):
    """Exemples de surimpressions et étapes d'animation, rendus par les fonctions mêmes de charte.py."""
    s = os.path.join(dest, 'surimpressions'); os.makedirs(s, exist_ok=True)
    gerard = Photo(f'{F1}/ART-0112.jpg', (0.53, 0.47), 1.06)
    arc = Photo(f'{F1}/PHO-0045.jpg', (0.47, 0.5), 1.0)
    gros = Photo(f'{F1}/ART-0111.jpg', (0.50, 0.44), 1.04)
    def img(ph, fn, t, grad=False):
        fr = ph.frame(0.5)
        if grad: fr.alpha_composite(degrade_bas())
        fn(fr, t); return fr
    # 1. date avec légende : étapes
    fd = lambda fr, t: date(fr, t, 0.0, '1804', 'Empereur des Français', 0.9)
    ts = [0.15, 0.35, 0.6, 1.0, 1.6]
    ims = [img(gerard, fd, t) for t in ts]
    ims[-1].convert('RGB').save(f'{s}/date_avec_legende.png')
    _planche(ims, [f't0 + {t:.2f} s' for t in ts], f'{s}/date_etapes.png')
    # 2. date seule
    img(gerard, lambda fr, t: date(fr, t, 0.0, '1799'), 2.0).convert('RGB').save(f'{s}/date_seule.png')
    # 3. étiquette lieu (dans le ciel, hors du monument) et notion
    fe = lambda fr, t: etiquette(fr, t, 0.0, 9.0, 'L’Arc de Triomphe', 'Paris', y0=330)
    ts = [0.1, 0.3, 0.5, 0.9, 1.5]
    ims = [img(arc, fe, t) for t in ts]
    ims[-1].convert('RGB').save(f'{s}/etiquette_lieu.png')
    _planche(ims, [f't0 + {t:.2f} s' for t in ts], f'{s}/etiquette_etapes.png')
    img(gerard, lambda fr, t: etiquette(fr, t, 0.0, 9.0, 'Premier consul'), 1.5).convert('RGB').save(f'{s}/etiquette_notion.png')
    # 4. ouverture : étapes
    fo = lambda fr, t: ouverture(fr, t, 0.0, 'Napoléon', 'Du général à l’empereur')
    ts = [0.1, 0.3, 0.55, 0.8, 1.4]
    ims = [img(gros, fo, t, grad=True) for t in ts]
    _planche(ims, [f't0 + {t:.2f} s' for t in ts], f'{s}/ouverture_etapes.png')
    # 5. date sur fond blanc (carte) : texte noir sans ombre
    fr = Image.new('RGBA', (W, H), BLANC + (255,)); date(fr, 2.0, 0.0, '1769', 'Naissance', base=560, sombre=True)
    fr.convert('RGB').save(f'{s}/date_sur_fond_blanc.png')
    print('surimpressions →', s)

if __name__ == '__main__':
    ecrire(sys.argv[1])
    surimpressions(sys.argv[1])
