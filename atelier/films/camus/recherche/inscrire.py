"""Camus — inscription des ressources récupérées le 11/12/2026 (fichiers réduits à 3000 px, 8 bits ; notices en preuves)."""
import json, os, re, subprocess, sys, shutil
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
SC = '/tmp/claude-0/s/275371015788/scratchpad/camus'
PRE = '/home/user/culture-scroll-bibliotheque/preuves'
OUT = '/home/claude/films/camus/recherche/fichiers'; os.makedirs(OUT, exist_ok=True)
J = '2026-12-11'
def prep(src, dst):
    im = Image.open(src)
    if im.mode.startswith('I;16') or im.mode == 'I':
        a = np.array(im).astype(np.float32); lo, hi = np.percentile(a, 0.2), np.percentile(a, 99.8)
        im = Image.fromarray(np.clip((a - lo) / (hi - lo) * 255, 0, 255).astype(np.uint8))
    im = im.convert('RGB') if im.mode not in ('L', 'RGB') else im
    im.thumbnail((3000, 3000), Image.LANCZOS); im.save(dst, quality=93); return im.size
def ajouter(f, **kw):
    a = ['python3', '/home/claude/atelier/biblio.py', 'ajouter', f] + [f'{k}={v}' for k, v in kw.items()]
    r = subprocess.run(a, capture_output=True, text=True); print(r.stdout.strip(), r.stderr.strip()[-300:])
    m = re.search(r'([A-Z]{3}-\d{4})', r.stdout); return m.group(1) if m else None
def statut(i, s, msg):
    r = subprocess.run(['python3', '/home/claude/atelier/biblio.py', 'statut', i, s, msg], capture_output=True, text=True)
    print(r.stdout.strip(), r.stderr.strip()[-300:])
res = {}
# --- Upplands Museum (CC0), via Europeana / DigitaltMuseum
UP = {'012s9Y5SVR3p': ('UB013589', 'Albert Camus et le recteur de l’université d’Uppsala, Torgny Segerstedt'),
      '032s9Y5SVR8D': ('UB013598', 'Albert Camus, prix Nobel de littérature, donne une conférence dans la grande salle de l’université d’Uppsala'),
      '032s9Y5SVR8C': ('UB013597', 'Albert Camus salué par le recteur Torgny Segerstedt sur l’estrade de l’université d’Uppsala')}
for k, (ub, titre) in UP.items():
    pr = f'camus__europeana_upplandsmuseum_{ub}__notice_api.json'
    subprocess.run(['curl', '-s', '-m', '25', '-o', os.path.join(PRE, pr), f'https://api.europeana.eu/record/v2/91617/upmu_photo_{ub}.json?wskey=api2demo'])
    o = json.load(open(os.path.join(PRE, pr)))['object']
    rights = [a.get('edmRights') for a in o['aggregations']]; shown = [a.get('edmIsShownAt') for a in o['aggregations']]
    assert 'publicdomain/zero' in json.dumps(rights), rights
    dst = f'{OUT}/upplands_{ub}.jpg'; sz = prep(f'{SC}/dl/up_{k}.jpg', dst)
    i = ajouter(dst, categorie='photo', titre=titre + ', décembre 1957 (notice : janvier 1958)', auteur='Photographe non identifié (archives Upsala Nya Tidning)',
        date_oeuvre='1957-1958', institution='Upplands Museum (Uppsala), via DigitaltMuseum et Europeana', url_source=json.dumps(shown, ensure_ascii=False)[:300].replace('"', ''),
        url_fichier=f'https://mm.dimu.org/image/{k}?dimension=4000x4000', base_juridique='licence_libre',
        justification=f'Upplands Museum, notice {ub} (DigitaltMuseum), droits déclarés par le musée détenteur : CC0 1.0 (edmRights Europeana, notice archivée). Usage commercial et modification permis par la CC0.',
        statut_oeuvre='CC0', licence='CC0-1.0', licence_url='https://creativecommons.org/publicdomain/zero/1.0/', usage_commercial='oui', modification='oui',
        restrictions='aucune', credit=f'Upplands Museum ({ub}) · CC0', preuves=pr, mots_cles='camus nobel uppsala portrait 1957', premiere_video='camus', videos='camus',
        notes=f'Résolution {sz[0]}×{sz[1]} (maximum servi). Conférence de Camus à Uppsala le 14/12/1957 ; la notice indique janvier 1958 : ne pas dater à l’écran.')
    if i: statut(i, 'VÉRIFIÉ', 'notice du détenteur archivée (CC0), image contrôlée'); res[ub] = i
# --- Nationaal Archief (CC0 ou Rechtenvrij)
NA = {'ae9861e0': ('Employés de bureau devant leurs machines à écrire', '1933', 'photo bureau routine travail 1933'),
      'ae9c8144': ('Tramway sous la pluie, place Roelof Hart à Amsterdam', '1932', 'tram pluie transport routine 1932'),
      'aecd71be': ('Voyageurs sur le quai de la gare de Waverley, Édimbourg', '1934', 'gare train voyageurs quai 1934'),
      'aea6a46c': ('Presse rotative d’imprimerie', '1949', 'imprimerie presse journal rotative'),
      'ac1b5166': ('Infirmières du navire-hôpital Oranje', '1945', 'infirmieres soignants hopital 1945'),
      'aeeb1638': ('Opération chirurgicale à l’hôpital Borromeus de Bandung', '1946', 'chirurgie hopital soignants 1946'),
      'aec95ffc': ('Le port de Marseille', '1935', 'marseille port mediterranee bateaux 1935'),
      'a8c2f906': ('Procès Kravtchenko au palais de justice de Paris : vue de la salle d’audience', '1949', 'proces tribunal salle audience paris 1949')}
for k, (titre, dt, mc) in NA.items():
    nf = f'{SC}/na/{k}_notice.html'; h = open(nf, encoding='utf-8', errors='ignore').read().replace('\\u0022', '"').replace('\\/', '/')
    g = lambda c: (re.search(c + r'","text":\["([^"]*)"', h) or [None, ''])[1]
    droit, fot, uid = g('Auteursrechthebbende'), g('Fotograaf').replace('\\\\/', '/').replace('\\/', '/'), g('nao_du-uuid') or k
    pr = f'camus__nationaalarchief_{k}__notice.html'; shutil.copy(nf, os.path.join(PRE, pr))
    dst = f'{OUT}/na_{k}.jpg'; sz = prep(f'{SC}/na/img/{k}.jpg', dst)
    cc0 = 'CC0' in droit
    i = ajouter(dst, categorie='photo', titre=f'{titre}, {dt}', auteur=fot or 'Photographe inconnu', date_oeuvre=dt,
        institution='Nationaal Archief (La Haye)', url_source=f'http://hdl.handle.net/10648/{uid}', url_fichier='https://service.archief.nl/gaf/api/file/v1/original/',
        base_juridique='licence_libre' if cc0 else 'dedicace_titulaire',
        justification=(f'Nationaal Archief : la notice indique « Auteursrechthebbende : {droit} » ; droits détenus par le Nationaal Archief, placés sous CC0.' if cc0 else
                       f'Nationaal Archief : la notice indique « Auteursrechthebbende : {droit} » (sans CC0 explicite) ; photographe d’agence {fot}. À ARBITRER : « Rechtenvrij » n’est pas une licence au sens de DROITS.md.'),
        statut_oeuvre='CC0' if cc0 else 'Rechtenvrij (déclaration du détenteur)', licence='CC0-1.0' if cc0 else 'Domaine public',
        licence_url='https://creativecommons.org/publicdomain/zero/1.0/' if cc0 else 'https://creativecommons.org/publicdomain/mark/1.0/deed.fr',
        usage_commercial='oui', modification='oui', restrictions='aucune', credit=f'Nationaal Archief / {fot} · ' + ('CC0' if cc0 else 'libre de droits'),
        preuves=pr, mots_cles=mc, premiere_video='camus', videos='camus', notes=f'Résolution {sz[0]}×{sz[1]} ; original 16 bits ramené à 8 bits (niveaux 0,2–99,8 %).')
    if i and cc0: statut(i, 'VÉRIFIÉ', 'notice du détenteur archivée (CC0), image contrôlée')
    res[k] = i
# --- Met (CC0)
pr = 'camus__met_342147__notice_api.json'
subprocess.run(['curl', '-s', '-m', '20', '-o', os.path.join(PRE, pr), 'https://collectionapi.metmuseum.org/public/collection/v1/objects/342147'])
o = json.load(open(os.path.join(PRE, pr))); assert o['isPublicDomain']
dst = f'{OUT}/met_342147.jpg'; sz = prep(f'{SC}/dl/met_342147.jpg', dst)
i = ajouter(dst, categorie='oeuvre', titre='Sisyphe et Tantale (dessin à la plume)', auteur='Anonyme, Italie', date_oeuvre='XVIe siècle',
    institution='The Metropolitan Museum of Art, New York', url_source='https://www.metmuseum.org/art/collection/search/342147', url_fichier=o['primaryImage'],
    base_juridique='licence_libre', justification='Met Open Access : objet isPublicDomain = true, image CC0 (réponse de l’API archivée) ; dessin du XVIe siècle.',
    statut_oeuvre='CC0', licence='CC0-1.0', licence_url='https://creativecommons.org/publicdomain/zero/1.0/', usage_commercial='oui', modification='oui', restrictions='aucune',
    credit='Anonyme italien · Sisyphe et Tantale · XVIe siècle · The Metropolitan Museum of Art (CC0)', preuves=pr, mots_cles='sisyphe rocher mythe dessin', premiere_video='camus', videos='camus',
    notes=f'Résolution {sz[0]}×{sz[1]}.')
if i: statut(i, 'VÉRIFIÉ', 'réponse API du Met archivée (CC0), image contrôlée'); res['met'] = i
# --- Library of Congress, photochromes Photoglob (à arbitrer)
LOC = {'05510': ('2001696370', 'Alger, vue générale depuis Mustapha'), '05509': ('2001696369', 'Alger, le port et l’Amirauté'), '05512': ('2001697800', 'Alger, Bab-el-Oued vu de la Casbah')}
for n, (pk, titre) in LOC.items():
    pr = f'camus__loc_ppmsc_{n}__notice.json'
    subprocess.run(['curl', '-s', '-m', '25', '-o', os.path.join(PRE, pr), f'https://www.loc.gov/pictures/item/{pk}/?fo=json'])
    dst = f'{OUT}/loc_{n}.jpg'; sz = prep(f'{SC}/loc/{n}.tif', dst)
    i = ajouter(dst, categorie='photo', titre=f'{titre}, photochrome, vers 1899', auteur='Photoglob Zürich (éditeur, photographe non nommé) ; Detroit Publishing Co.',
        date_oeuvre='vers 1899', date_publication='vers 1899', institution='Library of Congress, Photochrom Print Collection', url_source=f'https://www.loc.gov/pictures/item/{pk}/',
        url_fichier=f'https://tile.loc.gov/storage-services/master/pnp/ppmsc/05500/{n}u.tif', base_juridique='anonyme',
        justification='Photochrome publié vers 1899 par Photoglob Zürich sous la seule marque « P.Z. », sans nom de photographe ; Library of Congress : « No known restrictions on reproduction ». Publication anonyme de plus de 70 ans : base « anonyme » à confirmer par l’éditeur (preuve de l’anonymat = l’épreuve publiée elle-même).',
        statut_oeuvre='Domaine public présumé (œuvre anonyme publiée vers 1899)', licence='Domaine public', licence_url='https://creativecommons.org/publicdomain/mark/1.0/deed.fr',
        usage_commercial='oui', modification='oui', restrictions='aucune', credit=f'Photoglob Zürich · {titre} · vers 1899 · Library of Congress', preuves=pr,
        mots_cles='alger algerie photochrome couleur port mer', premiere_video='camus', videos='camus', notes=f'Résolution {sz[0]}×{sz[1]} (TIFF original réduit).')
    res[n] = i
json.dump(res, open('/home/claude/films/camus/recherche/ids.json', 'w'), indent=1); print(res)
