"""Les croisades (CG-012) — planche de validation (méthode du 09/12/2026) : un écran 9:16 par plan, dans l'ordre du
récit, rendu avec la charte (Photo, cartes, ouverture, date, étiquette, fiche), la phrase de voix off sous l'image, la
ressource, son statut au registre et le facteur d'agrandissement (> 1 = image agrandie). Aucune synthèse vocale.
python3 planche.py <sortie.jpg>"""
import csv, os, sys, textwrap
sys.path.insert(0, '/home/claude/atelier/da'); sys.path.insert(0, '/home/claude/atelier')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from charte import *
from PIL import ImageDraw
import biblio
from cartes import carte_1095, carte_etats, carte_1204, carte_louis

REG = {r['id']: r for r in csv.DictReader(open(biblio.REG))}
def chemin(i): return biblio.chemin_fichier(REG[i])
ENL = {i: ('enluminure, vers 1300' if 'vers 1300' in REG[i]['date_oeuvre'] else 'enluminure, vers 1340')
       for i in REG if REG[i]['premiere_video'] == 'croisades'}

def photo(i, c, z, lab=None, sous=None, dt=None, y0=1040, titre=None, c1=None, z1=None):
    ph = Photo(chemin(i), c, z, c1, z1); fr = ph.frame(0.5)
    if titre:
        fr.alpha_composite(degrade_bas()); ouverture(fr, 10.0, 0.0, *titre)
    if lab: etiquette(fr, 5, 0, 99, lab, sous, y0=y0)
    if dt: date(fr, 5, 0, dt)
    agr = ph.b * max(ph.z0, ph.z1)
    return fr, agr

def carte(fn, etat, dt=None, x=150):
    fr = fn(etat)
    if dt: date(fr, 5, 0, dt, x=x, sombre=True)
    return fr, None

def fiche_finale():
    return fiche(30, 0, 'Les croisades', '1096 – 1291', 0.5, 0.8,
                 [('1099', 'Les premiers croisés prennent', 'Jérusalem et s’installent en Orient.', 1.0),
                  ('1187', 'Saladin reprend Jérusalem.', '', 1.5),
                  ('1204', 'La quatrième croisade aboutit', 'au pillage de Constantinople.', 2.0)],
                 frise=True, y_titre=130, y0=760, pas=300), None

S = ['ILL-00%d' % n for n in range(64, 78)]
I = dict(zip(['f013r', 'f052v', 'f061v', 'f069v', 'f001r', 'f247r', 'f249r', 'f251v', 'f259r', 'f261v', 'f276r',
              'f293r', 'f315v', 'f326r'], S))

# (phrase de voix off, rendu, ressource et cadrage, point à arbitrer ?)
PLANS = [
 ('En 1096, des milliers de chrétiens quittent l’Europe occidentale pour s’emparer de Jérusalem.',
  lambda: photo(I['f013r'], (0.38, 0.50), 1.25, dt='1096', c1=(0.55, 0.50)),
  'ILL-0064 · W.142 fol. 13r : Godefroy de Bouillon et ses compagnons en route (1re croisade) ; panoramique vers la droite', False),
 ('Au cours des 175 années qui suivent, pas moins de sept autres expéditions partiront dans leur sillage. [TITRE]',
  lambda: photo(I['f013r'], (0.50, 0.45), 1.4, titre=('Les croisades', 'De Jérusalem à Constantinople')),
  'ILL-0064 · même initiale, plan plus serré sur les cavaliers ; titre après « sillage »', False),
 ('Tout commence l’année précédente. L’empereur byzantin, Alexis Ier Comnène, demande l’aide de l’Occident',
  lambda: photo(I['f052v'], (0.70, 0.24), 2.2, lab='Alexis Ier Comnène', sous=ENL[I['f052v']]),
  'ILL-0065 · W.142 fol. 52v (haut) : l’empereur de Byzance reçoit des envoyés latins — ARBITRAGE A', True),
 ('face à l’avancée des Turcs seldjoukides. À Clermont, le pape Urbain II appelle les chrétiens à lui porter secours. Il leur fixe aussi un objectif : prendre Jérusalem,',
  lambda: carte(carte_1095, 'jerusalem'),
  'Carte 1 (Cliopatria + Natural Earth) : Empire byzantin, Turcs seldjoukides, puis Clermont, puis Jérusalem au mot — ARBITRAGE B', True),
 ('la ville où, pour les chrétiens, Jésus est mort et ressuscité. Elle est alors sous domination musulmane.',
  lambda: photo(I['f069v'], (0.58, 0.19), 2.4, lab='Le tombeau du Christ', sous='le Saint-Sépulcre'),
  'ILL-0067 · W.142 fol. 69v (haut) : le Saint-Sépulcre à Jérusalem', False),
 ('Urbain II donne à l’expédition un sens religieux : pour ceux qui partent par foi, le voyage tiendra lieu de pénitence.',
  lambda: photo(I['f001r'], (0.55, 0.69), 2.4),
  'ILL-0068 · W.142 fol. 1r (bas) : Pierre l’Ermite conduit un pèlerin par la main ; page usée — ARBITRAGE C', True),
 ('Les croisés mettent trois ans à atteindre Jérusalem.',
  lambda: photo(I['f061v'], (0.42, 0.20), 2.6),
  'ILL-0066 · W.142 fol. 61v (haut) : les croisés en route vers Jérusalem', False),
 ('En juillet 1099, après cinq semaines de siège, ils entrent dans la ville et massacrent une partie de ses habitants.',
  lambda: photo(I['f061v'], (0.42, 0.42), 3.0, dt='1099'),
  'ILL-0066 · même initiale (bas) : le camp devant la ville assiégée — ARBITRAGE D (prise de la ville)', True),
 ('Des seigneurs venus d’Occident s’installent dans la région et prennent le contrôle de territoires qu’ils vont gouverner.',
  lambda: photo(I['f069v'], (0.50, 0.64), 1.9),
  'ILL-0067 · W.142 fol. 69v (bas) : Godefroy de Bouillon acclamé souverain de Jérusalem (nom non affiché, non dit)', False),
 ('Quatre États prennent forme au cours de cette première croisade et dans les années qui suivent. Le plus connu est le royaume de Jérusalem.',
  lambda: carte(carte_etats, '1120a'),
  'Carte 2 (Cliopatria, vers 1120) : le royaume de Jérusalem en corail', False),
 ('Plus au nord se trouvent Antioche, Édesse et Tripoli. Ensemble, on les appelle les États latins d’Orient.',
  lambda: carte(carte_etats, '1120'),
  'Carte 2, même cadrage : Antioche, Édesse, Tripoli apparaissent au mot', False),
 ('Près d’un siècle plus tard, le rapport de force a changé. Saladin, qui règne sur l’Égypte et la Syrie,',
  lambda: photo(I['f247r'], (0.38, 0.57), 2.3, lab='Saladin', sous=ENL[I['f247r']], y0=150),
  'ILL-0069 · W.142 fol. 247r (bas) : Saladin trônant reçoit la clé de Tibériade ; date du document à l’écran', False),
 ('bat l’armée des croisés',
  lambda: photo(I['f247r'], (0.50, 0.25), 2.3),
  'ILL-0069 · même miniature (haut) : croisés captifs amenés devant Saladin', False),
 ('et reprend Jérusalem. Nous sommes alors en 1187.',
  lambda: photo(I['f249r'], (0.45, 0.45), 1.3, dt='1187'),
  'ILL-0070 · W.142 fol. 249r : Saladin assiège Jérusalem', False),
 ('La nouvelle provoque le départ d’une troisième croisade. Parmi ceux qui prennent la route : le roi d’Angleterre, Richard Cœur de Lion.',
  lambda: photo(I['f261v'], (0.33, 0.50), 1.35, lab='Richard Cœur de Lion', sous=ENL[I['f261v']]),
  'ILL-0073 · W.142 fol. 261v : Richard s’embarque pour Acre (identifié par la notice)', False),
 ('Richard remporte plusieurs batailles,',
  lambda: photo(I['f259r'], (0.35, 0.50), 1.3),
  'ILL-0072 · W.142 fol. 259r : Richard reprend Jaffa (armes d’Angleterre sur l’écu)', False),
 ('mais Jérusalem reste aux mains de Saladin.',
  lambda: photo(I['f251v'], (0.42, 0.30), 1.8),
  'ILL-0071 · W.142 fol. 251v (haut) : les Sarrasins gardent Jérusalem', False),
 ('Les deux hommes finissent par conclure un accord. Les croisés gardent une partie de la côte et les pèlerins chrétiens peuvent se rendre à Jérusalem.',
  lambda: carte(carte_etats, '1192'),
  'Carte 2, même cadrage : la côte gardée (Cliopatria 1192), chemin Jaffa → Jérusalem en tirets', False),
 ('Dix ans plus tard, une nouvelle expédition se prépare. Cette fois, son objectif est l’Égypte.',
  lambda: carte(carte_1204, 'egypte'),
  'Carte 3 : de Venise vers l’Égypte (route prévue, en tirets)', False),
 ('En chemin, un prétendant au trône de Constantinople promet une forte somme aux croisés s’ils l’aident à prendre le pouvoir. Ils acceptent. Une fois sur le trône, il ne parvient pas à les payer comme prévu.',
  lambda: carte(carte_1204, 'constantinople'),
  'Carte 3 : le détour vers Constantinople (tracé plein) — ARBITRAGE E (longueur)', True),
 ('En 1204, les croisés prennent Constantinople et pillent la ville.',
  lambda: photo(I['f276r'], (0.50, 0.50), 1.25, dt='1204'),
  'ILL-0074 · W.142 fol. 276r : croisés et Vénitiens se partagent Constantinople conquise (portes, murailles)', False),
 ('La capitale de l’empire dont le premier appel à l’aide avait lancé les croisades est mise à sac par la quatrième d’entre elles.',
  lambda: photo(I['f276r'], (0.50, 0.58), 1.5, lab='Constantinople', sous=ENL[I['f276r']], y0=150),
  'ILL-0074 · même miniature, plan rapproché sur les vainqueurs ; date du document', False),
 ('À Jérusalem, la lutte continue. Les croisés récupèrent la ville par un traité, puis la perdent de nouveau en 1244.',
  lambda: photo(I['f293r'], (0.45, 0.47), 1.5, dt='1244'),
  'ILL-0075 · W.142 fol. 293r : assaut contre Jérusalem après le départ de Frédéric II', False),
 ('Pour la reconquérir, le roi de France Louis IX décide de frapper d’abord en Égypte.',
  lambda: photo(I['f315v'], (0.45, 0.50), 1.2, lab='Louis IX', sous=ENL[I['f315v']]),
  'ILL-0076 · W.142 fol. 315v : navires portant Louis IX vers l’Orient', False),
 ('Il espère pouvoir échanger ses conquêtes contre Jérusalem. Il prend le port de Damiette,',
  lambda: carte(carte_louis, 'damiette'),
  'Carte 4 : Aigues-Mortes → Damiette, Jérusalem situé — ARBITRAGE F', True),
 ('mais son armée est battue et il doit le rendre.',
  lambda: photo(I['f326r'], (0.40, 0.64), 2.5),
  'ILL-0077 · W.142 fol. 326r (bas) : Louis IX et les siens faits prisonniers', False),
 ('Vingt ans plus tard, il repart en croisade, cette fois vers Tunis, où il meurt.',
  lambda: carte(carte_louis, 'tunis'),
  'Carte 4 : Aigues-Mortes → Tunis — ARBITRAGE F', True),
 ('Pendant ce temps, les territoires des croisés se réduisent.',
  lambda: carte(carte_etats, '1280'),
  'Carte 2, même cadrage : ce qui reste des États (Cliopatria, après 1272)', False),
 ('En 1291, ils perdent Saint-Jean-d’Acre, leur dernier grand port sur cette côte. Près de deux siècles après la prise de Jérusalem, c’est la fin des États croisés sur le continent.',
  lambda: carte(carte_etats, '1291', dt='1291', x=560),
  'Carte 2 : Acre seule, puis plus aucun aplat — ARBITRAGE G', True),
 ('Ce qu’il faut retenir. En 1099, les premiers croisés prennent Jérusalem et s’installent en Orient. En 1187, Saladin reprend la ville. En 1204, la quatrième croisade aboutit au pillage de Constantinople.',
  fiche_finale, 'Fiche finale : frise de trois dates (la chronologie est l’essentiel) — ARBITRAGE H', True),
]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'planche_croisades.jpg'
    FW, FH, CAPH, N = 360, 640, 400, 6
    rows = (len(PLANS) + N - 1) // N
    pl = Image.new('RGB', (N * (FW + 30) + 30, 120 + rows * (FH + CAPH)), BLANC); d = ImageDraw.Draw(pl)
    d.text((30, 30), 'Les croisades — De Jérusalem à Constantinople (CG-012) · planche V1 · avant synthèse et montage · 10/12/2026',
           font=F(34, 620), fill=NOIR)
    for k, (voix, fn, src, arb) in enumerate(PLANS):
        x, y = 30 + (k % N) * (FW + 30), 100 + (k // N) * (FH + CAPH)
        fr, agr = fn()
        pl.paste(fr.convert('RGB').resize((FW, FH), Image.LANCZOS), (x, y))
        d.rectangle((x, y, x + FW - 1, y + FH - 1), outline=CORAIL if arb else (200, 200, 200), width=4 if arb else 1)
        d.text((x, y + FH + 8), f'{k + 1}', font=F(30, 700), fill=CORAIL)
        ty = y + FH + 8
        for ln in textwrap.wrap('« ' + voix + ' »', 34)[:8]:
            d.text((x + 40, ty), ln, font=F(21, 500), fill=NOIR); ty += 26
        info = src + (f' · VÉRIFIÉ · agrandissement ×{agr:.2f}' if agr else '')
        for ln in textwrap.wrap(info, 40)[:5]:
            d.text((x + 40, ty + 4), ln, font=F(18, 420), fill=(190, 40, 40) if 'ARBITRAGE' in ln else (90, 90, 90)); ty += 22
    pl.save(out, quality=86); print(out, pl.size)
