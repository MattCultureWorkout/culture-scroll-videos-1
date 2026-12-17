"""Suez — reprise du 17/12/2026 : inscription des archives retenues (NASA, Rijksmuseum, Wellcome Collection, album
« Voyage pittoresque à travers l'isthme de Suez » de 1870 numérisé par le Getty Research Institute, Nationaal Archief).
Fichiers ramenés à 3000 px au plus ; preuves archivées dans culture-scroll-bibliotheque/preuves (suez__…)."""
import json, os, re, shutil, subprocess
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
SC = '/tmp/claude-0/s/045717998253/scratchpad/suez'
PRE = '/home/user/culture-scroll-bibliotheque/preuves'
OUT = '/home/claude/films/suez/recherche/fichiers'; os.makedirs(OUT, exist_ok=True)
J = '2026-12-17'
DOC_NASA = 'doctrine__nasa_images_media_usage_guidelines__2026-12-08.html'
PDM = 'https://creativecommons.org/publicdomain/mark/1.0/deed.fr'

def prep(src, dst, crop=None):
    im = Image.open(src)
    im = im.convert('RGB') if im.mode not in ('L', 'RGB') else im
    if crop: im = im.crop(tuple(int(c * s) for c, s in zip(crop, (im.width, im.height, im.width, im.height))))
    im.thumbnail((3000, 3000), Image.LANCZOS); im.save(dst, quality=93); return im.size
def preuve(src, nom):
    d = os.path.join(PRE, nom)
    if not os.path.exists(d): shutil.copy(src, d)
    return nom
def ajouter(f, **kw):
    a = ['python3', '/home/claude/atelier/biblio.py', 'ajouter', f] + [f'{k}={v}' for k, v in kw.items()]
    r = subprocess.run(a, capture_output=True, text=True); print(r.stdout.strip()[-300:], r.stderr.strip()[-300:])
    m = re.search(r'([A-Z]{3}-\d{4})', r.stdout); return m.group(1) if m else None
def statut(i, s, msg):
    r = subprocess.run(['python3', '/home/claude/atelier/biblio.py', 'statut', i, s, msg], capture_output=True, text=True)
    print(r.stdout.strip()[-300:], r.stderr.strip()[-300:])
res = {}
COM = dict(usage_commercial='oui', modification='oui', restrictions='aucune', premiere_video='suez', videos='suez')

# ------------------------------------------------------------------ NASA (œuvres fédérales, conditions publiées archivées)
NASA_JUST = ('Œuvre d’agents fédéraux américains dans leurs fonctions (17 U.S.C. § 105). Conditions de la NASA (Images and Media '
             'Usage Guidelines, archivées le 08/12/2026) : contenu utilisable de façon factuelle sans autorisation, NASA citée comme '
             'source, aucune caution suggérée ; usage commercial admis dans ces limites.')
NASA_ST = ('Œuvre du gouvernement fédéral américain ; usage factuel autorisé par les conditions publiées de la NASA, sans limite '
           'territoriale (France et UE comprises), y compris commercial sans caution suggérée')
pr = preuve(f'{SC}/eo/148114.html', 'suez__nasa_earthobservatory_148114__page.html')
dst = f'{OUT}/nasa_eo_suezcanal_oli_2021086.jpg'; sz = prep(f'{SC}/eo/suezcanal_oli_202186_lrg.jpg', dst)
i = ajouter(dst, categorie='photo', titre='Navires en attente dans le golfe de Suez pendant le blocage du canal, 27 mars 2021 (Landsat 8, OLI)',
    auteur='NASA Earth Observatory (Lauren Dauphin, Joshua Stevens), données Landsat de l’USGS', date_oeuvre='2021-03-27',
    institution='NASA Earth Observatory', url_source='https://earthobservatory.nasa.gov/images/148114',
    url_fichier='https://assets.science.nasa.gov/content/dam/science/esd/eo/images/imagerecords/148000/148114/suezcanal_oli_202186_lrg.jpg',
    base_juridique='oeuvre_federale_us', justification=NASA_JUST + ' Page de l’image archivée (crédit relevé).', statut_oeuvre=NASA_ST,
    licence='Domaine public', licence_url='https://www.nasa.gov/nasa-brand-center/images-and-media/',
    credit='NASA Earth Observatory (Lauren Dauphin, Joshua Stevens), données Landsat de l’USGS · 27 mars 2021',
    preuves=pr + ';' + DOC_NASA, mots_cles='suez golfe navires attente blocage ever given 2021 satellite landsat', **COM,
    notes=f'Résolution {sz[0]}×{sz[1]}. Image du 27/03/2021 (quatrième jour du blocage) : navires en attente au sud du canal ; l’Ever Given n’y est pas visible.')
if i: statut(i, 'VÉRIFIÉ', 'conditions NASA archivées, page de l’image archivée'); res['eo2021'] = i

for k, titre, dt, mc, note in [
    ('iss070e034694', 'Le canal de Suez au sud, vu de la Station spatiale internationale (expédition 70)', '2023-11', 'suez canal desert iss station spatiale', 'Vue oblique ; le canal y apparaît comme un trait étroit dans le désert.'),
    ('iss013e44847', 'Convoi de navires sortant du canal de Suez vers la Méditerranée à Port-Saïd, vu de la Station spatiale internationale (expédition 13)', '2006', 'suez canal convoi navires port said mediterranee iss station spatiale', 'Convoi vers le nord au débouché méditerranéen du canal (notice NASA).'),
    ('iss020e045018', 'Navires sur le Grand Lac Amer, canal de Suez, vus de la Station spatiale internationale (expédition 20)', '2009', 'suez canal grand lac amer navires iss', 'Numéro de l’image incrusté en bas à gauche : hors cadre au montage.')]:
    meta = f'{SC}/nasa/{k}.search.json'
    d = json.load(open(meta)); it = d['collection']['items'][0]['data'][0]
    pr = preuve(meta, f'suez__nasa_{k}__notice_api.json')
    dst = f'{OUT}/nasa_{k}.jpg'; sz = prep(f'{SC}/nasa/orig/{k}.jpg', dst)
    i = ajouter(dst, categorie='photo', titre=titre, auteur='NASA (équipage de la Station spatiale internationale)', date_oeuvre=it.get('date_created', dt)[:10],
        institution='NASA Image and Video Library', url_source=f'https://images.nasa.gov/details/{k}', url_fichier=f'https://images-assets.nasa.gov/image/{k}/{k}~orig.jpg',
        base_juridique='oeuvre_federale_us', justification=NASA_JUST + ' Photographie prise par un astronaute en mission (notice de l’API archivée).', statut_oeuvre=NASA_ST,
        licence='Domaine public', licence_url='https://www.nasa.gov/nasa-brand-center/images-and-media/', credit=f'NASA · {k.upper()}',
        preuves=pr + ';' + DOC_NASA, mots_cles=mc, **COM, notes=f'Résolution {sz[0]}×{sz[1]} (original réduit). {note}')
    if i: statut(i, 'VÉRIFIÉ', 'conditions NASA archivées, notice de l’API archivée'); res[k] = i

# ------------------------------------------------------------------ Rijksmuseum : Nadar, Ferdinand de Lesseps
pr = preuve(f'{SC}/rk/200352856.dc.nt', 'suez__rijksmuseum_RP-F-F25216-M__notice.nt')
inf = preuve(f'{SC}/rk/EZjjt_info.json', 'suez__rijksmuseum_RP-F-F25216-M__iiif_info.json')
dst = f'{OUT}/rijks_RP-F-F25216-M_lesseps_nadar.jpg'; sz = prep(f'{SC}/rk/nadar_crop.jpg', dst)
i = ajouter(dst, categorie='photo', titre='Portrait de Ferdinand de Lesseps (Galerie contemporaine, photoglypties Goupil), vers 1871-1876',
    auteur='Félix Nadar', auteur_dates='1820-1910', auteur_deces='1910', date_oeuvre='vers 1871-1876',
    institution='Rijksmuseum, Amsterdam (RP-F-F25216-M)', url_source='https://www.rijksmuseum.nl/nl/collectie/object/RP-F-F25216-M',
    url_fichier='https://iiif.micr.io/EZjjt/full/max/0/default.jpg', base_juridique='auteur_decede',
    justification='Rijksmuseum, notice RP-F-F25216-M archivée : « Portret van Ferdinand de Lesseps », vervaardiger Félix Nadar, droits : marque CC PDM 1.0 ; Nadar mort en 1910 ; tirage photomécanique Goupil (reproduction, sans droit nouveau).',
    statut_oeuvre='Domaine public', licence='Domaine public', licence_url=PDM,
    credit='Félix Nadar · Ferdinand de Lesseps · vers 1871-1876 · Rijksmuseum, Amsterdam (domaine public)', preuves=pr + ';' + inf,
    mots_cles='lesseps portrait diplomate suez canal nadar', **COM,
    notes=f'Épreuve extraite de la page d’album (cadre et légende imprimée hors cadre), {sz[0]}×{sz[1]}. Portrait postérieur à 1854 : jamais daté à l’écran.')
if i: statut(i, 'VÉRIFIÉ', 'notice du Rijksmuseum archivée (domaine public), Nadar mort en 1910'); res['lesseps'] = i

# ------------------------------------------------------------------ Wellcome : Mason Jackson, Chalouf, vers 1864
pr = preuve(f'{SC}/wc/zkgw8fsx.json', 'suez__wellcome_V0024392__notice__2026-12-17.json')
dst = f'{OUT}/wellcome_V0024392_chalouf.jpg'; sz = prep(f'{SC}/wc/V0024392.jpg', dst)
i = ajouter(dst, categorie='illustration', titre='Travaux du canal de Suez : la tranchée de Chalouf (gravure sur bois), vers 1864',
    auteur='Mason Jackson', auteur_dates='1819-1903', auteur_deces='1903', date_oeuvre='vers 1864',
    institution='Wellcome Collection (44542i)', url_source='https://wellcomecollection.org/works/zkgw8fsx',
    url_fichier='https://iiif.wellcomecollection.org/image/V0024392/full/full/0/default.jpg', base_juridique='auteur_decede',
    justification='Wellcome Collection, notice archivée : « Civil engineering: work on the Suez canal. Wood engraving by M. Jackson, c.1864 », Public Domain Mark ; monogramme « MJ » sur la gravure ; Mason Jackson mort en 1903 ; reproduction fidèle d’une estampe 2D.',
    statut_oeuvre='Domaine public', licence='Domaine public', licence_url=PDM,
    credit='Mason Jackson · Travaux du canal de Suez · vers 1864 · Wellcome Collection (domaine public)', preuves=pr,
    mots_cles='suez canal chantier ouvriers tranchee chalouf gravure 1864', **COM,
    notes=f'Résolution {sz[0]}×{sz[1]}. Titre gravé sous l’image : hors cadre au montage. L’image montre le chantier ; elle ne prouve pas à elle seule le statut des ouvriers.')
if i: statut(i, 'VÉRIFIÉ', 'notice Wellcome archivée (PDM), auteur mort en 1903'); res['chalouf'] = i

# ------------------------------------------------------------------ Riou, Voyage pittoresque à travers l'isthme de Suez, 1870
pr = preuve(f'{SC}/ia/riou_meta.json', 'suez__internetarchive_gri_33125011117740__metadata.json')
RIOU = {
    'p005': ('Port-Saïd, la jetée et les navires en rade au soleil couchant', 'port said jetee navires rade', 'Eugène Cicéri'),
    'p017': ('Un vapeur et des barques dans le canal, au milieu du désert', 'canal vapeur desert barques chameaux', 'Eugène Cicéri'),
    'p033': ('Navires arrivant dans le canal devant une foule pavoisée', 'canal inauguration navires foule drapeaux 1869', 'Eugène Cicéri'),
    'p043': ('Rive du canal : baraques, ouvriers et convoi de chalands tiré par un remorqueur à vapeur', 'canal chantier ouvriers chalands remorqueur vapeur', 'Eugène Cicéri'),
    'p099': ('Vapeurs dans la tranchée du canal', 'canal vapeurs navires tranchee desert', 'Eugène Cicéri'),
    'p117': ('Trois-mâts et vapeur dans le canal, ouvriers sur la berge', 'canal voilier trois-mats vapeur ouvriers', 'Eugène Cicéri'),
}
for k, (titre, mc, lith) in RIOU.items():
    dst = f'{OUT}/riou_isthme_1870_{k}.jpg'; sz = prep(f'{SC}/plates/riou_{k}.jpg', dst)
    n = int(k[1:])
    i = ajouter(dst, categorie='illustration', titre=f'{titre} (lithographie en couleurs, « Voyage pittoresque à travers l’isthme de Suez »), 1870',
        auteur=f'Édouard Riou (peintre) ; {lith} (lithographe) ; imprimerie Lemercier', auteur_dates='1833-1900', auteur_deces='1900',
        date_oeuvre='1869-1870', date_publication='1870', institution='Getty Research Institute (numérisation), Internet Archive',
        url_source=f'https://archive.org/details/gri_33125011117740/page/n{n}', url_fichier=f"https://archive.org/download/gri_33125011117740/page/n{n}.jpg",
        base_juridique='auteur_decede',
        justification=f'Album de Marius Fontane (1838-1914) et Édouard Riou (1833-1900), Paris, Dupont et Lachaud, 1870 ; mentions gravées sous la planche : « Riou pinxit · Imp. Lemercier & Cie Paris · {lith} lith. » ; Eugène Cicéri mort en 1890 ; notice Internet Archive archivée (« possible-copyright-status : NOT_IN_COPYRIGHT », numérisation du Getty Research Institute) ; reproduction fidèle d’une estampe 2D.',
        statut_oeuvre='Domaine public', licence='Domaine public', licence_url=PDM,
        credit=f'Édouard Riou et {lith} · Voyage pittoresque à travers l’isthme de Suez · 1870 · Getty Research Institute (domaine public)',
        preuves=pr, mots_cles='suez isthme riou lithographie 1869 ' + mc, **COM,
        notes=f'Planche de la page n{n} du volume numérisé, redressée (imprimée en travers) et extraite de la page ; {sz[0]}×{sz[1]}. Vues de 1869, contemporaines de l’ouverture.')
    if i: statut(i, 'VÉRIFIÉ', 'notice Internet Archive archivée, auteurs morts en 1890 et 1900'); res['riou_' + k] = i

# ------------------------------------------------------------------ Nationaal Archief (CC0)
R = json.load(open(f'{SC}/na/recs.json'))
NA = {'a8b423d6': ('Port-Saïd, siège de la Compagnie du canal de Suez', 'port said compagnie canal suez siege batiment 1948'),
      'a8b427a0': ('Le paquebot britannique Orontes dans le canal de Suez, devant un bac chargé de militaires', 'canal suez paquebot vapeur orontes 1948'),
      'aa2db556': ('Mahmoud Younès, président de l’Autorité du canal de Suez, de passage à Schiphol', 'younes autorite canal suez egypte 1963 portrait'),
      'ab574636': ('Le pétrolier géant Melania en essais, près de Hembrug (Pays-Bas)', 'petrolier geant tanker 1968 navire'),
      'ab574942': ('Le pétrolier géant Melania en essais, près de Hembrug (Pays-Bas)', 'petrolier geant tanker 1968 navire')}
for k, (titre, mc) in NA.items():
    r = R[k]; assert 'CC0' in r['rh'], k
    pr = preuve(f'{SC}/na/notice/{k}.json', f'suez__nationaalarchief_{k}__notice_api.json')
    fot = r['cr'].replace('[…]', '').replace(' ,', ',').strip()
    dst = f'{OUT}/na_{k}.jpg'; sz = prep(f'{SC}/na/orig/{k}.jpg', dst)
    i = ajouter(dst, categorie='photo', titre=f'{titre}, {r["date"]}', auteur=fot, date_oeuvre=r['date'],
        institution='Nationaal Archief (La Haye)', url_source=f'http://hdl.handle.net/10648/{r["h"]}',
        url_fichier=f'https://service.archief.nl/gaf/api/file/v1/original/{r["file"]}', base_juridique='licence_libre',
        justification=f'Nationaal Archief, notice archivée (API de la collection) : « {r["desc"]} » ; détenteur des droits : « {r["rh"]} » ; type : {r["typ"]} (négatif original, pas une reproduction d’un tirage de tiers).',
        statut_oeuvre='CC0', licence='CC0-1.0', licence_url='https://creativecommons.org/publicdomain/zero/1.0/',
        credit=f'Nationaal Archief / {fot} · CC0', preuves=pr, mots_cles=mc, **COM,
        notes=f'Résolution {sz[0]}×{sz[1]}. Toujours datée à l’écran ({r["date"][:4]}).')
    if i: statut(i, 'VÉRIFIÉ', 'notice du détenteur archivée (CC0), négatif original'); res['na_' + k] = i

json.dump(res, open('/home/claude/films/suez/recherche/ids.json', 'w'), indent=1); print(res)
