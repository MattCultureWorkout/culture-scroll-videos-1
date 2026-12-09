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

def carte_situation():
    C = Carte(-84.6, -0.9, 60, yc=820)
    fr = Image.fromarray(cached('gal_large', lambda: C.reduire(C.fond())).astype(np.uint8)).convert('RGBA')
    im = C.aplat(C.fond(), [ile(n) for n in ILES], CORAIL)
    fr = Image.fromarray(C.reduire(im).astype(np.uint8)).convert('RGBA')
    x, y = C.P(-90.6, -0.7); carte_point(fr, x, y + 90, 'Îles Galápagos', 'dessous', a=0)
    put(fr, text_layer('Îles Galápagos', F(36, 560), NOIR), x - 120, y + 70)
    put(fr, text_layer('Équateur', F(36, 560), NOIR), C.P(-79.4, -1.6)[0] - 60, C.P(-79.4, -1.6)[1])
    carte_titre(fr, 5, 0, 'Les Galápagos')
    date(fr, 5, 0, '1835', None, None, base=1290, sombre=True)
    return fr

def carte_iles(mode):
    C = Carte(-90.55, -0.75, 300, yc=760)
    base = cached('gal_zoom', lambda: C.fond())
    if mode == 'moqueurs':
        im = C.aplat(base, [ile('Isabela')], CORAIL); im = C.aplat(im, [ile('Floreana')], SAFRAN)
    else:                                    # « chacun sur son île » : une couleur par île, cycle de la palette
        im = base; cols = [CORAIL, SAFRAN, CANARD]
        for i, n in enumerate(ILES): im = C.aplat(im, [ile(n)], cols[i % 3])
    fr = Image.fromarray(C.reduire(im).astype(np.uint8)).convert('RGBA')
    if mode == 'moqueurs':
        for n, cote in (('Isabela', 'gauche'), ('Floreana', 'dessous')):
            x, y = C.P(*ILES[n]); put(fr, text_layer(n, F(40, 560), NOIR), x - (230 if cote == 'gauche' else 70), y + (0 if cote == 'gauche' else 60))
        carte_titre(fr, 5, 0, 'Les Galápagos')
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

def tetes():
    """Infographie : trois générations de dix oiseaux ; la part des becs robustes augmente (3, 5, 8 sur 10).
    Têtes tirées de la gravure de 1845 (ILL-0059) : 1 = Geospiza magnirostris, 3 = G. parvula."""
    src = Image.open(chemin('ILL-0059')).convert('L'); w, h = src.size
    def tete(box):
        t = src.crop(box); t = t.point(lambda v: 255 if v > 200 else v)      # papier ramené au blanc
        t.thumbnail((236, 176)); return t.convert('RGB')
    gros, fin = tete((0, int(h * .075), int(w * .455), int(h * .47))), tete((int(w * .02), int(h * .565), int(w * .455), int(h * .86)))
    fr = Image.new('RGBA', (W, H), BLANC + (255,))
    carte_titre(fr, 5, 0, 'Au fil des générations')
    dd = ImageDraw.Draw(fr)
    for r, n in enumerate((2, 4, 6)):                   # 2, puis 4, puis 6 becs robustes sur 8
        y0 = 360 + r * 390
        if r: dd.line([(70, y0 - 24), (1010, y0 - 24)], fill=(226, 226, 226), width=2)
        for k in range(8):
            im = gros if k < n else fin; x = 50 + (k % 4) * 248; y = y0 + (k // 4) * 180
            fr.paste(im, (x, y))
    etiquette(fr, 5, 0, 99, 'La sélection naturelle', y0=1500)
    return fr

def branches():
    d = Document(chemin('DOC-0013'), box=(160, 1290), marge=40, z0=1.0, z1=1.0, foyer=(0.3, 0.8)); fr = d.frame(1.0)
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

def photo(i, c, z0, z1, lab=None, dt=None):
    fr = Photo(chemin(i), c, z0, c, z1).frame(1.0)
    if lab: etiquette(fr, 5, 0, 99, lab)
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
     lambda: diptyque(True), 'ILL-0055 + ILL-0056 · planches de Gould, 1839, en regard ; écran titre'),
    ('En mille huit cent trente-cinq, aux Galápagos, Charles Darwin remarque de petites différences entre les moqueurs qu’il observe d’une île à l’autre.',
     carte_situation, 'carte (MAP-0001, Natural Earth) : situer l’archipel ; date 1835'),
    ('Il note d’où viennent les spécimens qu’il rapporte.',
     lambda: carte_iles('moqueurs'), 'carte : Isabela (M. parvulus), Floreana (M. trifasciatus)'),
    ('De retour en Angleterre, il confie ses spécimens à John Gould, un spécialiste des oiseaux.',
     lambda: photo('ILL-0057', (0.5, 0.36), 1.0, 1.06, lab='John Gould'), 'ILL-0057 · Maguire, lithographie, 1849'),
    ('Gould distingue plusieurs espèces.',
     lambda: doc('ILL-0056', box=(140, 1290), foyer=(0.5, 0.95)), 'ILL-0056 · planche entière : le nom d’espèce gravé (Mimus trifasciatus)'),
    ('Darwin se pose alors une question : et si ces oiseaux avaient tous un ancêtre commun et avaient changé, chacun sur son île ?',
     lambda: carte_iles('toutes'), 'carte : une couleur par île (« chacun sur son île »)'),
    ('Pour comprendre comment c’est possible, regarde ces deux pigeons. L’un a la poitrine gonflée,',
     lambda: doc('DOC-0011', crop=(0, 0.17, 1, 0.80), box=(140, 1290), foyer=(0.5, 0.4)), 'DOC-0011 · boulant, Variation, 1868 (À VÉRIFIER)'),
    ('l’autre une queue en éventail. Les éleveurs ont obtenu ces formes en choisissant, génération après génération, quels oiseaux se reproduiraient.',
     lambda: doc('ILL-0058', crop=(0.12, 0.05, 0.86, 0.95), box=(300, 1200), foyer=(0.5, 0.5)), 'ILL-0058 · paon, Variation, 1868 (À VÉRIFIER)'),
    ('Mais sur une île, il n’y a pas d’éleveur. Alors qu’est-ce qui fait la différence ?',
     lambda: photo('ILL-0055', (0.42, 0.42), 1.15, 1.25), 'ILL-0055 · moqueur d’Isabela, autre cadrage (oiseau d’une île, sans éleveur)'),
    ('Imagine une île où il reste surtout des graines dures. Parmi les oiseaux qui y vivent, certains ont déjà un bec plus robuste que les autres. Ils peuvent ouvrir davantage de graines.',
     lambda: doc('ILL-0059', box=(260, 1200), foyer=(0.25, 0.3)), 'ILL-0059 · têtes de pinsons, Journal of Researches, 1845'),
    ('S’ils survivent mieux et ont plus de petits, et si leurs petits héritent de ce bec, les becs robustes peuvent devenir plus fréquents au fil des générations. C’est la sélection naturelle.',
     tetes, 'infographie originale (têtes de ILL-0059) : 2, puis 4, puis 6 becs robustes sur 8'),
    ('En mille huit cent cinquante-huit, Darwin et un autre naturaliste, Alfred Russel Wallace, présentent leurs idées sur la sélection naturelle dans une même communication.',
     lambda: photo('PHO-0102', (0.5, 0.34), 1.0, 1.06, lab='Alfred Russel Wallace', dt=None), 'PHO-0102 · Wallace, Sims, 1889 (À VÉRIFIER) ; étiquette au nom, puis date 1858'),
    ('L’année suivante, Darwin publie L’Origine des espèces.',
     lambda: doc('DOC-0012', crop=(0, 0.04, 1, 1), box=(130, 1120), foyer=(0.5, 0.2), dt='1859'), 'DOC-0012 · page de titre, 1859'),
    ('Dans son livre, il dessine des branches qui se séparent. Suis-les à l’envers. Deux branches éloignées peuvent rejoindre la même branche plus bas.',
     branches, 'DOC-0013 · diagramme de 1859 entier ; lignées a et m suivies en corail jusqu’à A'),
    ('C’est ainsi que Darwin représente une idée qui change notre façon de voir le vivant : des espèces différentes peuvent descendre d’un même ancêtre.',
     lambda: photo('PHO-0101', (0.45, 0.33), 1.0, 1.07, lab='Charles Darwin'), 'PHO-0101 · Darwin, J. M. Cameron, 1868'),
    ('Ce qu’il faut retenir. Des différences entre individus : … La sélection naturelle : … Un ancêtre commun : …',
     fiche_finale, 'fiche (puces corail, 3 idées, zones de sécurité)'),
]

STAT = {'ILL-0055': 'VÉRIFIÉ', 'ILL-0056': 'VÉRIFIÉ', 'ILL-0057': 'VÉRIFIÉ', 'PHO-0101': 'VÉRIFIÉ', 'ILL-0059': 'VÉRIFIÉ',
        'DOC-0012': 'VÉRIFIÉ', 'DOC-0013': 'VÉRIFIÉ', 'MAP-0001': 'VÉRIFIÉ'}

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'planche_darwin.jpg'
    FW, FH, CAPH, N = 360, 640, 300, 4
    rows = (len(PLANS) + N - 1) // N
    pl = Image.new('RGB', (N * (FW + 30) + 30, 120 + rows * (FH + CAPH)), BLANC); d = ImageDraw.Draw(pl)
    d.text((30, 30), 'Charles Darwin — L’Origine des espèces · planche de validation (avant synthèse et montage) · 09/12/2026',
           font=F(34, 620), fill=NOIR)
    for k, (voix, fn, src) in enumerate(PLANS):
        x, y = 30 + (k % N) * (FW + 30), 100 + (k // N) * (FH + CAPH)
        fr = fn().convert('RGB').resize((FW, FH), Image.LANCZOS)
        pl.paste(fr, (x, y)); d.rectangle((x, y, x + FW - 1, y + FH - 1), outline=(200, 200, 200))
        d.text((x, y + FH + 8), f'{k + 1}', font=F(30, 700), fill=CORAIL)
        ty = y + FH + 8
        for ln in textwrap.wrap('« ' + voix + ' »', 40)[:7]:
            d.text((x + 34, ty), ln, font=F(21, 500), fill=NOIR); ty += 26
        for ln in textwrap.wrap(src, 44)[:3]:
            col = (190, 40, 40) if 'À VÉRIFIER' in ln else (90, 90, 90)
            d.text((x + 34, ty + 4), ln, font=F(18, 420), fill=col); ty += 22
    pl.save(out, quality=88); print(out, pl.size)
