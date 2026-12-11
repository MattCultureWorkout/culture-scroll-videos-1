"""Camus — V2 (11/12/2026) : inscription des ressources du dossier de l'éditeur (Camus_Archives.zip), des deux vues
Neurdein du Rijksmuseum et de cinq photos CC0 du Nationaal Archief ; exclusions décidées. Fichiers réduits à 3000 px."""
import hashlib, json, os, re, shutil, subprocess
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
SC = '/tmp/claude-0/s/275371015788/scratchpad/camus'; Z = f'{SC}/zip'
PRE = '/home/user/culture-scroll-bibliotheque/preuves'
OUT = '/home/claude/films/camus/recherche/fichiers'; os.makedirs(OUT, exist_ok=True)
DOS = 'camus__dossier_editeur__LIRE_ET_CREDITER__2026-12-11.txt'
shutil.copy(f'{Z}/LIRE_ET_CREDITER.txt', os.path.join(PRE, DOS))
def sha(f): return hashlib.sha256(open(f, 'rb').read()).hexdigest()
ATTENDU = {'Stuck': 'e4af0ab053e1642d', 'Vase': '7ef6331d60d8293e', 'Nobel': '71539984062ff068', 'Presse': '03c20928f69ee0a9',
           'Boulevard': 'bdcd6566528041e3', 'Tipasa': 'dc3dec581c26b468'}
for k, v in ATTENDU.items(): assert sha(f'{Z}/Candidats/{k}.jpg').startswith(v), k
def prep(src, dst, crop=None):
    im = Image.open(src)
    if im.mode.startswith('I;16') or im.mode == 'I':
        a = np.array(im).astype(np.float32); lo, hi = np.percentile(a, 0.2), np.percentile(a, 99.8)
        im = Image.fromarray(np.clip((a - lo) / (hi - lo) * 255, 0, 255).astype(np.uint8))
    im = im.convert('RGB') if im.mode not in ('L', 'RGB') else im
    if crop: im = im.crop(tuple(int(c * s) for c, s in zip(crop, (im.width, im.height, im.width, im.height))))
    im.thumbnail((3000, 3000), Image.LANCZOS); im.save(dst, quality=93); return im.size
def ajouter(f, **kw):
    a = ['python3', '/home/claude/atelier/biblio.py', 'ajouter', f] + [f'{k}={v}' for k, v in kw.items()]
    r = subprocess.run(a, capture_output=True, text=True); print(r.stdout.strip()[-400:], r.stderr.strip()[-300:])
    m = re.search(r'([A-Z]{3}-\d{4})', r.stdout); return m.group(1) if m else None
def statut(i, s, msg):
    r = subprocess.run(['python3', '/home/claude/atelier/biblio.py', 'statut', i, s, msg], capture_output=True, text=True)
    print(r.stdout.strip()[-300:], r.stderr.strip()[-300:])
res = {}
COM = 'Wikimedia Commons (fichier fourni par l’éditeur)'
RES_COM = ('notice Commons non archivée : Commons a répondu 429 le 11/12/2026, source abandonnée pour la session '
           '(ATELIER.md) ; mention relevée par l’éditeur dans son dossier, SHA-256 du fichier fourni identique à celui qu’il indique')

# --- Franz von Stuck, Sisyphus, 1920 : auteur mort en 1928 ; reproduction fidèle d'une peinture (aucun droit nouveau)
dst = f'{OUT}/stuck_sisyphus.jpg'; sz = prep(f'{Z}/Candidats/Stuck.jpg', dst)
i = ajouter(dst, categorie='oeuvre', titre='Sisyphe (peinture), 1920', auteur='Franz von Stuck', auteur_dates='1863-1928', auteur_deces='1928',
    date_oeuvre='1920', institution=COM, url_source='https://commons.wikimedia.org/wiki/File:Franz_Von_Stuck_-_Sisyphus.jpg',
    url_fichier='https://upload.wikimedia.org/wikipedia/commons/e/e0/Franz_Von_Stuck_-_Sisyphus.jpg', base_juridique='auteur_decede',
    justification='Franz von Stuck (1863-1928) : mort depuis plus de 70 ans, œuvre dans le domaine public dans l’UE ; la photographie est une reproduction fidèle d’une œuvre en 2D, sans droit nouveau (DROITS.md § 3, arbitrage du 07/12/2026).',
    statut_oeuvre='Domaine public', licence='Domaine public', licence_url='https://creativecommons.org/publicdomain/mark/1.0/deed.fr',
    usage_commercial='oui', modification='oui', restrictions='aucune', credit='Franz von Stuck · Sisyphe · 1920 · Wikimedia Commons (domaine public)',
    preuves=DOS, mots_cles='sisyphe rocher mythe peinture stuck', premiere_video='camus', videos='camus',
    notes=f'Résolution {sz[0]}×{sz[1]} (fichier fourni ; agrandissement ×1,37 plein cadre). Lieu de conservation non indiqué. {RES_COM}.')
if i: statut(i, 'VÉRIFIÉ', 'auteur mort en 1928, reproduction fidèle 2D'); res['stuck'] = i

# --- Amphore de la Nekyia (Munich 1494) : objet antique ; photo de Bibi Saint-Pol dédiée au domaine public (Commons)
dst = f'{OUT}/nekyia_1494.jpg'; sz = prep(f'{Z}/Candidats/Vase.jpg', dst)
i = ajouter(dst, categorie='oeuvre', titre='Sisyphe poussant son rocher, Perséphone (amphore à figures noires, vers 530 av. J.-C., Munich, Staatliche Antikensammlungen 1494)',
    auteur='Bibi Saint-Pol (photographie) ; peintre attique anonyme', date_oeuvre='vers 530 av. J.-C. (photographie : 2007 ?)', institution=COM,
    url_source='https://commons.wikimedia.org/wiki/File:Nekyia_Staatliche_Antikensammlungen_1494_n2.jpg',
    url_fichier='https://upload.wikimedia.org/wikipedia/commons/5/58/Nekyia_Staatliche_Antikensammlungen_1494_n2.jpg', base_juridique='dedicace_titulaire',
    justification='Objet antique (domaine public) ; photographie d’un objet en 3D : droits du photographe, Bibi Saint-Pol, qui la déclare dans le domaine public ({{PD-self}} selon le dossier de l’éditeur). À ARCHIVER : notice Commons citant l’acte (preuve doctrine__).',
    statut_oeuvre='Domaine public (dédicace du photographe, à archiver)', licence='Domaine public', licence_url='https://creativecommons.org/publicdomain/mark/1.0/deed.fr',
    usage_commercial='oui', modification='oui', restrictions='aucune', credit='Bibi Saint-Pol · amphore de la Nekyia, Staatliche Antikensammlungen, Munich · Wikimedia Commons (domaine public)',
    preuves=DOS, mots_cles='sisyphe rocher amphore grece antique mythe', premiere_video='camus', videos='camus',
    notes=f'Résolution {sz[0]}×{sz[1]}. {RES_COM}. Passe VÉRIFIÉ dès l’archivage de la notice Commons (doctrine__).')
res['vase'] = i

# --- Stockholm, Jan Ehnemark / Stadsmuseet (Stockholmskällan) : « CC-BY » sans version
for k, post, svd, dt, titre in [('Nobel', '16295', 'SvD 31308', '1957-12-10', 'Albert Camus au banquet du prix Nobel, hôtel de ville de Stockholm, en conversation avec deux jeunes femmes'),
                                ('Presse', '27408', 'SvD 31287', '1957-12-09', 'Réception de presse pour Albert Camus à l’ambassade de France, Stockholm')]:
    pr = f'camus__stockholmskallan_{post}__notice.html'; shutil.copy(f'{Z}/Notices/{post}.html', os.path.join(PRE, pr))
    dst = f'{OUT}/stockholm_{post}.jpg'; sz = prep(f'{Z}/Candidats/{k}.jpg', dst)
    i = ajouter(dst, categorie='photo', titre=f'{titre}, {dt[8:]}/12/1957', auteur='Jan Ehnemark (1930-2015)', auteur_dates='1930-2015', auteur_deces='2015',
        date_oeuvre=dt, institution=f'Stadsmuseet i Stockholm ({svd}), via Stockholmskällan', url_source=f'https://stockholmskallan.stockholm.se/post/{post}/',
        url_fichier='https://stockholmskallan.stockholm.se/skblobs/', base_juridique='licence_libre',
        justification=f'Stockholmskällan, notice {post} archivée : « Rättigheter CC-BY — Du får använda materialet fritt om du anger upphov » ; version de la licence non précisée (lien vers la page générale de Creative Commons Suède). À ARBITRER : DROITS.md admet CC BY 2.0 à 4.0 ; toutes les versions CC BY permettent usage commercial et modification avec attribution.',
        statut_oeuvre='CC BY (version non précisée)', licence='CC BY (version non précisée)', licence_url='https://se.creativecommons.net/om-cc/licenserna/',
        usage_commercial='oui', modification='oui', restrictions='aucune', credit=f'Jan Ehnemark / Stadsmuseet i Stockholm ({svd}) · CC BY',
        preuves=pr + ';' + DOS, mots_cles='camus nobel stockholm 1957 portrait', premiere_video='camus', videos='camus',
        notes=f'Résolution {sz[0]}×{sz[1]} seulement : présentée entière sur fond clair, jamais plein cadre. Personnes privées identifiables (Nobel) : contexte public et documentaire, jamais isolées ni nommées.')
    res[k.lower()] = i

# --- Oran, boulevard Séguin (ND Phot.) : Neurdein frères, Étienne (1832-1918) et Louis-Antonin (1846-1914)
dst = f'{OUT}/oran_boulevard_seguin_nd.jpg'; sz = prep(f'{Z}/Candidats/Boulevard.jpg', dst)
i = ajouter(dst, categorie='photo', titre='Oran, l’hôtel Continental et le boulevard Séguin (carte postale ND Phot.), début du XXe siècle',
    auteur='Neurdein frères (marque ND Phot.), attribuée à Étienne Neurdein', auteur_dates='1832-1918', auteur_deces='1918',
    date_oeuvre='début du XXe siècle (tramway électrique d’Oran, à partir de 1899)', institution=COM,
    url_source='https://commons.wikimedia.org/wiki/File:Oran_-_L%27H%C3%B4tel_Continental_and_le_Boulevard_S%C3%A9guin_-_ND_Photo_-_Alger_118.jpg',
    url_fichier='https://upload.wikimedia.org/wikipedia/commons/2/2d/Oran_-_L%27H%C3%B4tel_Continental_and_le_Boulevard_S%C3%A9guin_-_ND_Photo_-_Alger_118.jpg', base_juridique='auteur_decede',
    justification='Carte signée « ND Phot. » (Neurdein frères, Paris) : les deux photographes-éditeurs sont morts en 1914 et 1918 ; légende typographiée en italique sur l’image et tramway électrique : carte du début du XXe siècle, antérieure à la reprise de la maison (1919-1920).',
    statut_oeuvre='Domaine public', licence='Domaine public', licence_url='https://creativecommons.org/publicdomain/mark/1.0/deed.fr',
    usage_commercial='oui', modification='oui', restrictions='aucune', credit='Neurdein frères (ND Phot.) · Oran, boulevard Séguin · Wikimedia Commons (domaine public)',
    preuves=DOS, mots_cles='oran algerie ville boulevard tramway carte postale', premiere_video='camus', videos='camus',
    notes=f'Résolution {sz[0]}×{sz[1]}. Vue antérieure d’une quarantaine d’années au roman : jamais présentée comme l’Oran de La Peste. {RES_COM}.')
if i: statut(i, 'VÉRIFIÉ', 'Neurdein frères morts en 1914 et 1918, carte antérieure à 1919'); res['boulevard'] = i

# --- Tipasa (YACINE K, 2015, CC BY 2.0, Flickr via Commons)
dst = f'{OUT}/tipasa_yacinek_2015.jpg'; sz = prep(f'{Z}/Candidats/Tipasa.jpg', dst)
i = ajouter(dst, categorie='photo', titre='Site archéologique de Tipasa (Algérie), 2015', auteur='YACINE K (Flickr)', date_oeuvre='2015', institution='Wikimedia Commons (Flickr), fichier fourni par l’éditeur',
    url_source='https://commons.wikimedia.org/wiki/File:Archaeological_sites_in_Tipaza_-_15852252844.jpg',
    url_fichier='https://upload.wikimedia.org/wikipedia/commons/d/d7/Archaeological_sites_in_Tipaza_-_15852252844.jpg', base_juridique='licence_libre',
    justification='CC BY 2.0 selon le dossier de l’éditeur (photo Flickr 15852252844 reprise sur Commons). À ARCHIVER : notice Commons (contrôle FlickreviewR).',
    statut_oeuvre='CC BY 2.0 (à archiver)', licence='CC-BY-2.0', licence_url='https://creativecommons.org/licenses/by/2.0/', usage_commercial='oui', modification='oui',
    restrictions='aucune', credit='YACINE K · Site archéologique de Tipasa · 2015 · CC BY 2.0 · recadré', preuves=DOS,
    mots_cles='tipasa algerie ruines romaines mediterranee', premiere_video='camus', videos='camus',
    notes=f'Résolution {sz[0]}×{sz[1]} (original 5760 px réduit). Vue contemporaine, présentée comme telle. {RES_COM}. Passe VÉRIFIÉ dès l’archivage de la notice.')
res['tipasa'] = i

# --- Rijksmuseum, Étienne Neurdein, panoramas d'Alger (albumine, vers 1880-1900) : Publiek domein
for k, obj, mid, crop, titre in [('Alger', 'RP-F-F01088-L', 'zOChG', 'pct:25.2,17.6,59,62.8', 'Panorama d’Alger, vue prise de la Casbah'),
                                 ('Port', 'RP-F-F01088-A', 'cRQBH', 'pct:16,13.8,60,65.4', 'Panorama du port d’Alger, vue prise du phare de l’Amirauté')]:
    pr = f'camus__rijksmuseum_{obj}__notice.html'; shutil.copy(f'{Z}/Notices/{k}.html', os.path.join(PRE, pr))
    inf = f'camus__rijksmuseum_{obj}__iiif_info.json'; shutil.copy(f'{SC}/rijks/{mid}.json', os.path.join(PRE, inf))
    src = f'{SC}/rijks/{"alger" if k == "Alger" else "port"}_print.jpg'
    dst = f'{OUT}/rijks_{obj}.jpg'; sz = prep(src, dst, crop=(0.005, 0.005, 0.97 if k == 'Port' else 0.995, 0.985))
    i = ajouter(dst, categorie='photo', titre=f'{titre} (tirage albuminé), vers 1880-1900', auteur='Étienne Neurdein (mention sur l’objet)', auteur_dates='1832-1918', auteur_deces='1918',
        date_oeuvre='vers 1880-1900', institution=f'Rijksmuseum, Amsterdam ({obj})', url_source=f'https://www.rijksmuseum.nl/nl/collectie/object/{obj}',
        url_fichier=f'https://iiif.micr.io/{mid}/{crop}/max/0/default.jpg', base_juridique='auteur_decede',
        justification=f'Rijksmuseum, notice {obj} archivée : photographe Étienne Neurdein (vermeld op object ; « ND Phot. » sur l’épreuve), « Copyright : Publiek domein » (marque CC PDM 1.0) ; auteur mort en 1918.',
        statut_oeuvre='Domaine public', licence='Domaine public', licence_url='https://creativecommons.org/publicdomain/mark/1.0/deed.fr',
        usage_commercial='oui', modification='oui', restrictions='aucune', credit=f'Étienne Neurdein · {titre} · vers 1880-1900 · Rijksmuseum, Amsterdam (domaine public)',
        preuves=pr + ';' + inf, mots_cles='alger algerie panorama port casbah mediterranee', premiere_video='camus', videos='camus',
        notes=f'Région de l’épreuve extraite de la page d’album par l’API IIIF du musée ({crop}), {sz[0]}×{sz[1]} ; teinte d’origine de l’albumine conservée. Vue antérieure à l’enfance de Camus : jamais datée 1913.')
    if i: statut(i, 'VÉRIFIÉ', 'notice du Rijksmuseum archivée (domaine public), auteur mort en 1918'); res[k.lower()] = i

# --- Nationaal Archief (CC0)
NA = {'aef2bf1e': ('Salle de classe', 'années 1940-1950', 'ecole classe eleves instituteur'),
      'ae9dbea6': ('Salle de lecture de la Bibliothèque nationale, Reykjavik', '1934', 'bibliotheque lecture etude livres 1934'),
      'aea6d950': ('Une tasse de café et des tartines sur un journal', '1932', 'cafe tasse journal detail 1932'),
      'aeebe32e': ('Deux mains avec une cigarette', 'années 1930', 'cigarette mains detail'),
      'ac1a7e08': ('Dactylographe fumant une cigarette', '1945', 'bureau dactylo cigarette 1945')}
for k, (titre, dt, mc) in NA.items():
    nf = f'{SC}/na/{k}_notice.html'; h = open(nf, encoding='utf-8', errors='ignore').read().replace('\\u0022', '"').replace('\\/', '/')
    g = lambda c: (re.search(c + r'","text":\["([^"]*)"', h) or [None, ''])[1]
    droit, fot, uid = g('Auteursrechthebbende'), g('Fotograaf').replace('\\\\/', '/').replace('\\/', '/'), g('nao_du-uuid') or k
    assert 'CC0' in droit, (k, droit)
    pr = f'camus__nationaalarchief_{k}__notice.html'; shutil.copy(nf, os.path.join(PRE, pr))
    dst = f'{OUT}/na_{k}.jpg'; sz = prep(f'{SC}/na/img/{k}.jpg', dst)
    i = ajouter(dst, categorie='photo', titre=f'{titre}, {dt}', auteur=fot or 'Photographe inconnu', date_oeuvre=dt,
        institution='Nationaal Archief (La Haye)', url_source=f'http://hdl.handle.net/10648/{uid}', url_fichier='https://service.archief.nl/gaf/api/file/v1/original/',
        base_juridique='licence_libre', justification=f'Nationaal Archief : la notice indique « Auteursrechthebbende : {droit} » ; droits détenus par le Nationaal Archief, placés sous CC0.',
        statut_oeuvre='CC0', licence='CC0-1.0', licence_url='https://creativecommons.org/publicdomain/zero/1.0/', usage_commercial='oui', modification='oui',
        restrictions='aucune', credit=f'Nationaal Archief / {fot} · CC0', preuves=pr, mots_cles=mc, premiere_video='camus', videos='camus',
        notes=f'Résolution {sz[0]}×{sz[1]} ; original ramené à 8 bits si nécessaire. Jamais légendé (illustration d’une idée du récit).')
    if i: statut(i, 'VÉRIFIÉ', 'notice du détenteur archivée (CC0), image contrôlée'); res[k] = i

# --- exclusions
for i, msg in [('PHO-0118', 'retiré par l’éditeur le 11/12/2026 (procès sans lien) ; « Rechtenvrij » sans acte du titulaire'),
               ('PHO-0119', 'base « anonyme » non établie (DROITS.md : anonymat à prouver) ; doctrine maintenue par l’éditeur le 11/12/2026'),
               ('PHO-0120', 'base « anonyme » non établie (DROITS.md : anonymat à prouver) ; doctrine maintenue par l’éditeur le 11/12/2026'),
               ('PHO-0121', 'base « anonyme » non établie (DROITS.md : anonymat à prouver) ; doctrine maintenue par l’éditeur le 11/12/2026')]:
    statut(i, 'EXCLU', msg)
old = json.load(open('/home/claude/films/camus/recherche/ids.json')); old.update({f'v2_{k}': v for k, v in res.items()})
json.dump(old, open('/home/claude/films/camus/recherche/ids.json', 'w'), indent=1); print(res)
