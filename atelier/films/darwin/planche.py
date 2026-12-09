"""Darwin — planche de validation (méthode du 09/12/2026) : un écran 9:16 par plan, dans l'ordre du récit, rendu avec
la charte (Photo, Document, Carte, ouverture, date, étiquette, fiche), la phrase de voix off sous l'image, la ressource
et son statut au registre. Aucune synthèse vocale : les durées ne sont pas encore connues.
python3 planche.py <sortie.jpg>"""
import csv, json, sys, textwrap
sys.path.insert(0, '/home/claude/atelier/da'); sys.path.insert(0, '/home/claude/atelier')
from charte import *
from PIL import Image, ImageDraw
from shapely.geometry import shape, Point, mapping
import biblio

REG = {r['id']: r for r in csv.DictReader(open(biblio.REG))}
def chemin(i): return biblio.chemin_fichier(REG[i])

# ------------------------------------------------------------------ cartes des Galápagos (Natural Earth, MAP-0001)
ILES = {'Isabela': (-91.1, -0.6), 'Floreana': (-90.43, -1.29), 'San Cristóbal': (-89.45, -0.85),
        'Santiago': (-90.75, -0.25), 'Santa Cruz': (-90.35, -0.65), 'Fernandina': (-91.55, -0.37),
        'Española': (-89.68, -1.38)}
def ile(nom):
    """Polygone Natural Earth de l'île (la partie la plus proche du point de repère)."""
    land = json.load(open('/home/claude/land10.geojson')); p = Point(*ILES[nom]); best = None
    for f in land['features']:
        for poly in Carte.polys(f['geometry']):
            g = shape({'type': 'Polygon', 'coordinates': poly}); dd = g.distance(p)
            if best is None or dd < best[0]: best = (dd, poly)
    return {'geometry': {'type': 'Polygon', 'coordinates': best[1]}}

def carte_galapagos(etat):
    """Seule carte du film : l'archipel, puis les deux îles d'où proviennent les spécimens de référence des deux moqueurs
    (Mimus parvulus : Albemarle, aujourd'hui Isabela ; M. trifasciatus : Charles Island, aujourd'hui Floreana).
    etat = 'date' (au mot « mille huit cent trente-cinq ») ou 'iles' (à « d'où viennent les spécimens »)."""
    C = Carte(-90.55, -0.55, 420, yc=860)
    base = cached('gal_zoom420', lambda: C.fond())
    im = base if etat == 'date' else C.aplat(C.aplat(base, [ile('Isabela')], CORAIL), [ile('Floreana')], SAFRAN)
    fr = Image.fromarray(C.reduire(im).astype(np.uint8)).convert('RGBA')
    carte_titre(fr, 5, 0, 'Les Galápagos')
    put(fr, text_layer('océan Pacifique', F(36, 460), GRIS), 640, 1380)
    if etat == 'date':
        date(fr, 5, 0, '1835', None, None, base=1560, sombre=True)
    else:                                    # libellés 48/600, hors des aplats, dans la zone libre de la carte
        x, y = C.P(-91.0, -1.05); put(fr, text_layer('Isabela', F(52, 600), NOIR), x - 90, y + 40)
        x, y = C.P(-90.43, -1.30); put(fr, text_layer('Floreana', F(52, 600), NOIR), x - 100, y + 50)
    return fr

# ------------------------------------------------------------------ compositions
def diptyque(titre=False):
    fr = Image.new('RGBA', (W, H), FOND_DOC + (255,))
    for k, (i, x) in enumerate((('ILL-0055', 36), ('ILL-0056', 550))):
        im = Image.open(chemin(i)).convert('RGB')           # planche sans les marges de page (oiseau et branche entiers)
        im = im.crop((int(im.width * .10), int(im.height * .08), int(im.width * .93), int(im.height * .86)))
        s = 494 / im.width; im = im.resize((494, int(im.height * s)), Image.LANCZOS)
        y = 380 if titre else 330
        sh = Image.new('RGBA', (im.width + 40, im.height + 40), (40, 32, 20, 0))
        fr.alpha_composite(Image.new('RGBA', im.size, (40, 32, 20, 60)), (x + 6, y + 12))
        fr.paste(im, (x, y))
    if titre:
        fr.alpha_composite(degrade_bas()); ouverture(fr, 10.0, 0.0, 'Charles Darwin', 'L’Origine des espèces')
    return fr

PIGEONS = (('ILL-0060', (.10, .085, .95, .43), 110),     # boulant : tête, poitrail gonflé, aile
           ('ILL-0061', (.12, .095, .86, .41), 690))     # paon blanc : queue en éventail entière, corps
def pigeons():
    """Boulant au-dessus, pigeon paon blanc en dessous (planches couleur de J. W. Ludlow, vers 1876), en grand dès le
    début du plan (retouche de l'éditeur du 09/12/2026 : le côte à côte restait trop petit en vertical). Poitrail du
    boulant et queue en éventail entièrement visibles ; tout reste au-dessus de la zone des sous-titres (y < 1300)."""
    fr = Image.new('RGBA', (W, H), FOND_DOC + (255,))
    for i, box, y in PIGEONS:
        im = Image.open(chemin(i)).convert('RGB'); w, h = im.size
        im = im.crop((int(w * box[0]), int(h * box[1]), int(w * box[2]), int(h * box[3])))
        im = im.resize((1000, int(im.height * 1000 / im.width)), Image.LANCZOS)
        fr.alpha_composite(Image.new('RGBA', im.size, (40, 32, 20, 60)), (46, y + 12)); fr.paste(im, (40, y))
    return fr

def tetes():
    """Schéma unique et sobre : trois générations de huit oiseaux, 2, puis 4, puis 6 becs robustes. EXEMPLE ILLUSTRATIF
    (affiché comme tel), et non des observations de Darwin. Têtes de la gravure de 1845 (ILL-0059)."""
    src = Image.open(chemin('ILL-0059')).convert('L'); w, h = src.size
    def tete(box):
        t = src.crop(box); t = t.point(lambda v: 255 if v > 200 else v)
        t.thumbnail((210, 156)); return t.convert('RGB')
    gros, fin = tete((0, int(h * .075), int(w * .455), int(h * .47))), tete((int(w * .02), int(h * .565), int(w * .455), int(h * .86)))
    fr = Image.new('RGBA', (W, H), BLANC + (255,))
    carte_titre(fr, 5, 0, 'Au fil des générations')
    put(fr, text_layer('Exemple illustratif', F(48, 500), GRIS), 72, 400)
    for r, n in enumerate((2, 4, 6)):
        y0 = 560 + r * 340
        for k in range(8):
            im = gros if k < n else fin; x = 70 + (k % 4) * 240; y = y0 + (k // 4) * 160
            fr.paste(im, (x, y))
    dr = ImageDraw.Draw(fr)
    for r, n in enumerate((2, 4, 6)):
        for k in range(n):
            x = 70 + (k % 4) * 240 + 105; y = 560 + r * 340 + (k // 4) * 160 + 150
            dr.ellipse((x - 7, y - 7, x + 7, y + 7), fill=CORAIL)
    return fr

def branches(zoom=False):
    d = Document(chemin('DOC-0013'), box=(160, 1290), marge=40, z0=1.0, z1=1.0, foyer=(0.302, 0.765)); fr = d.frame(1.0)
    # zoom=True : plan suivant, même image tracée ; au montage, zoom très lent vers A, le tracé suit le document
    px, py, pw, ph = d.rect; dr = ImageDraw.Draw(fr)
    # tracé corail le long de deux lignées éloignées du diagramme (a10 et m10), suivies à l'envers jusqu'à A
    # (repères relevés sur le fichier, fractions de la largeur et de la hauteur de la planche)
    pts1 = [(.07, .31), (.105, .355), (.135, .40), (.155, .445), (.16, .495), (.195, .545), (.21, .59), (.233, .63),
            (.248, .68), (.275, .72), (.302, .765)]
    pts2 = [(.46, .31), (.455, .355), (.445, .40), (.445, .445), (.42, .495), (.40, .545), (.385, .585), (.365, .63),
            (.35, .678), (.325, .72), (.302, .765)]
    for pts in (pts1, pts2):
        dr.line([(px + a * pw, py + b * ph) for a, b in pts], fill=CORAIL, width=6, joint='curve')
    pastille(fr, px + 0.302 * pw, py + 0.765 * ph, 12, CORAIL)
    return fr

def photo(i, c, z0, z1, lab=None, dt=None, sous=None, y0=1040):
    fr = Photo(chemin(i), c, z0, c, z1).frame(1.0)
    if lab: etiquette(fr, 5, 0, 99, lab, sous, y0=y0)
    if dt: date(fr, 5, 0, dt)
    return fr

def doc(i, dt=None, lab=None, **kw):
    fr = Document(chemin(i), **kw).frame(1.0)
    if dt: date(fr, 5, 0, dt, None, None, base=1300 if kw.get('box', (0, 1290))[1] < 1150 else 1290, sombre=True)
    if lab: etiquette(fr, 5, 0, 99, lab, y0=1080)
    return fr

def fiche_finale():
    return fiche(30, 0, 'Charles Darwin', '1809 – 1882', 0.5, 0.8,
                 [('Des différences entre individus', 'Dans une même espèce, aucun individu', 'n’est identique aux autres.', 1.0),
                  ('La sélection naturelle', 'Une différence héritée qui aide à laisser plus', 'de descendants devient plus fréquente.', 1.5),
                  ('Un ancêtre commun', 'Des espèces différentes peuvent descendre', 'd’un même ancêtre.', 2.0)],
                 frise=False, y_titre=130, y0=760, pas=300)

PLANS = [
    ('Ces deux oiseaux se ressemblent. Pourtant, ils ne vivent pas sur la même île.',
     lambda: diptyque(True), 'ILL-0055 + ILL-0056 · planches de Gould, 1839, en regard ; écran titre', False),
    ('En mille huit cent trente-cinq, aux Galápagos, Charles Darwin remarque de petites différences entre les moqueurs qu’il observe d’une île à l’autre.',
     lambda: carte_galapagos('date'), 'carte unique (MAP-0001, Natural Earth), état 1 : archipel, date 1835', True),
    ('Il note d’où viennent les spécimens qu’il rapporte.',
     lambda: carte_galapagos('iles'), 'même carte, état 2 : Isabela (M. parvulus) et Floreana (M. trifasciatus), lieux de provenance des spécimens', True),
    ('De retour en Angleterre, il confie ses spécimens à John Gould, un spécialiste des oiseaux. Gould distingue plusieurs espèces.',
     lambda: photo('ILL-0057', (0.5, 0.36), 1.0, 1.06, lab='John Gould'), 'ILL-0057 · Maguire, 1849 ; un seul plan, Gould jusqu’à « plusieurs espèces »', True),
    ('Darwin se pose alors une question : et si ces oiseaux avaient tous un ancêtre commun et avaient changé, chacun sur son île ?',
     lambda: photo('PHO-0101', (0.45, 0.33), 1.0, 1.07, lab='Charles Darwin', sous='photographié en 1868'), 'PHO-0101 · Cameron, 1868 (avancé ici, remplace la 2e carte)', True),
    ('Pour comprendre comment c’est possible, regarde ces deux pigeons. L’un a la poitrine gonflée, l’autre une queue en éventail. Les éleveurs ont obtenu ces formes en choisissant, génération après génération, quels oiseaux se reproduiraient.',
     pigeons, 'ILL-0060 + ILL-0061 · Ludlow, vers 1876, en regard : boulant, paon blanc', True),
    ('Mais sur une île, il n’y a pas d’éleveur. Alors qu’est-ce qui fait la différence ?',
     lambda: photo('PHO-0103', (0.78, 0.5), 1.0, 1.06, lab='Floreana, 2026', y0=330), 'PHO-0103 · A. Katsis, 2026, CC BY 4.0, recadrée (maison hors cadre)', True),
    ('Imagine une île où il reste surtout des graines dures. Parmi les oiseaux qui y vivent, certains ont déjà un bec plus robuste que les autres. Ils peuvent ouvrir davantage de graines.',
     lambda: doc('ILL-0059', box=(260, 1200), foyer=(0.25, 0.3)), 'ILL-0059 · têtes de pinsons, Journal of Researches, 1845', False),
    ('S’ils survivent mieux et ont plus de petits, et si leurs petits héritent de ce bec, les becs robustes peuvent devenir plus fréquents au fil des générations. C’est la sélection naturelle.',
     tetes, 'schéma unique, « Exemple illustratif » : 2, 4, 6 becs robustes sur 8', True),
    ('En mille huit cent cinquante-huit, Darwin et un autre naturaliste, Alfred Russel Wallace, présentent leurs idées sur la sélection naturelle dans une même communication.',
     lambda: photo('PHO-0102', (0.5, 0.34), 1.0, 1.06, lab='Alfred Russel Wallace', sous='photographié en 1889'), 'PHO-0102 · Sims (1826–1910), 1889 ; date 1858 avant l’étiquette', True),
    ('L’année suivante, Darwin publie L’Origine des espèces.',
     lambda: doc('DOC-0012', crop=(0, 0.04, 1, 1), box=(130, 1120), foyer=(0.5, 0.2), dt='1859'), 'DOC-0012 · page de titre, 1859', False),
    ('Dans son livre, il dessine des branches qui se séparent. Suis-les à l’envers. Deux branches éloignées peuvent rejoindre la même branche plus bas.',
     branches, 'DOC-0013 · diagramme original de 1859 ; lignées a et m tracées en corail jusqu’à A', False),
    ('C’est ainsi que Darwin représente une idée qui change notre façon de voir le vivant : des espèces différentes peuvent descendre d’un même ancêtre.',
     lambda: branches(True), 'DOC-0013 · même diagramme, zoom très lent vers A (le portrait de Darwin passe au plan 5)', True),
    ('Ce qu’il faut retenir. Les individus d’une même espèce présentent des différences. Si une différence se transmet et aide à laisser plus de descendants, elle peut devenir plus fréquente. Au fil des générations, des populations issues d’un même ancêtre peuvent donner des espèces différentes.',
     fiche_finale, 'fiche : trois intitulés affichés ; voix : les trois phrases du script, lues directement', True),
]

STAT = {'ILL-0055': 'VÉRIFIÉ', 'ILL-0056': 'VÉRIFIÉ', 'ILL-0057': 'VÉRIFIÉ', 'PHO-0101': 'VÉRIFIÉ', 'ILL-0059': 'VÉRIFIÉ',
        'DOC-0012': 'VÉRIFIÉ', 'DOC-0013': 'VÉRIFIÉ', 'MAP-0001': 'VÉRIFIÉ'}

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'planche_darwin.jpg'
    MODIFS = [i for i, p in enumerate(PLANS) if p[3]] if '--modifs' in sys.argv else None
    FW, FH, CAPH, N = 360, 640, 400, 4
    rows = ((len(MODIFS) if MODIFS else len(PLANS)) + N - 1) // N
    pl = Image.new('RGB', (N * (FW + 30) + 30, 120 + rows * (FH + CAPH)), BLANC); d = ImageDraw.Draw(pl)
    d.text((30, 30), 'Charles Darwin — L’Origine des espèces · planche V2' + (' · plans modifiés' if MODIFS else '') + ' · avant synthèse et montage · 09/12/2026',
           font=F(34, 620), fill=NOIR)
    for k, (voix, fn, src, modif) in enumerate(PLANS):
        if MODIFS and not modif: continue
        num = k + 1; k = MODIFS.index(k) if MODIFS else k
        x, y = 30 + (k % N) * (FW + 30), 100 + (k // N) * (FH + CAPH)
        fr = fn().convert('RGB').resize((FW, FH), Image.LANCZOS)
        pl.paste(fr, (x, y)); d.rectangle((x, y, x + FW - 1, y + FH - 1), outline=(200, 200, 200))
        d.text((x, y + FH + 8), f'{num}', font=F(30, 700), fill=CORAIL)
        ty = y + FH + 8
        for ln in textwrap.wrap('« ' + voix + ' »', 40)[:10]:
            d.text((x + 34, ty), ln, font=F(21, 500), fill=NOIR); ty += 26
        for ln in textwrap.wrap(src, 44)[:3]:
            col = (190, 40, 40) if 'À VÉRIFIER' in ln else (90, 90, 90)
            d.text((x + 34, ty + 4), ln, font=F(18, 420), fill=col); ty += 22
    pl.save(out, quality=88); print(out, pl.size)
