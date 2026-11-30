import json, shutil, subprocess, sys
DL = '/home/claude/films/jules-cesar/dl'; PREUVES = '/home/user/culture-scroll-bibliotheque/preuves'; B = ['python3', '/home/claude/atelier/biblio.py']
ART14 = ('Reproduction photographique fidèle d’une œuvre en deux dimensions du domaine public : aucun droit propre '
         '(directive (UE) 2019/790, art. 14 ; Commons {{PD-Art}}).')
L = {
 'c_crassus': dict(categorie='oeuvre', titre='Portrait présumé de Marcus Licinius Crassus (tête en marbre, musée du Louvre)', auteur='Gary Todd (photographie) ; sculpteur romain anonyme',
    date_oeuvre='milieu du Ier siècle av. J.-C.', licence='CC0-1.0', licence_url='https://creativecommons.org/publicdomain/zero/1.0/deed.fr', base_juridique='licence_libre',
    statut_oeuvre='Sculpture antique du domaine public en France et dans l’UE ; photographie placée sous CC0 par son auteur (Flickr, revue FlickreviewR)',
    credit='Portrait présumé de Crassus · Ier s. av. J.-C. · musée du Louvre · photo Gary Todd (CC0)', mots_cles='crassus triumvirat portrait louvre',
    notes='Identification conventionnelle (Louvre) ; le titre Flickr d’origine indique « Pompey the Great » à tort : la tête de Pompée est celle de Copenhague. Afficher « portrait présumé ».'),
 'c_pompee': dict(categorie='oeuvre', titre='Pompée le Grand (portrait en marbre, Ny Carlsberg Glyptotek)', auteur='Richard Mortel (photographie) ; sculpteur romain anonyme',
    date_oeuvre='milieu du Ier siècle av. J.-C. (copie)', licence='CC-BY-2.0', licence_url='https://creativecommons.org/licenses/by/2.0/deed.fr', base_juridique='licence_libre',
    statut_oeuvre='Sculpture antique du domaine public en France et dans l’UE ; photographie sous licence CC BY 2.0 (Flickr, revue FlickreviewR)',
    credit='Pompée le Grand · Ny Carlsberg Glyptotek · photo Richard Mortel (CC BY 2.0)', mots_cles='pompee triumvirat portrait marbre',
    notes='CC BY 2.0 : crédit de l’auteur et lien de licence dans les sources et crédits ; mention affichée à l’écran avec l’image.'),
 'c_royer_g41040': dict(categorie='oeuvre', titre='Vercingétorix devant César (reproduction publiée par Figaro-Salon)', auteur='Lionel Royer', auteur_deces='1926',
    date_oeuvre='1899', institution='Paris Musées, musée Carnavalet (CC0)', licence='CC0-1.0', licence_url='https://creativecommons.org/publicdomain/zero/1.0/deed.fr', base_juridique='licence_libre',
    statut_oeuvre='Œuvre du domaine public en France et dans l’UE (Lionel Royer, mort en 1926) ; reproduction diffusée par Paris Musées sous CC0',
    credit='Lionel Royer · Vercingétorix jette ses armes aux pieds de César · 1899 · Paris Musées', mots_cles='vercingetorix alesia reddition royer cesar'),
 'c_gerome_mort': dict(categorie='oeuvre', titre='La Mort de César', auteur='Jean-Léon Gérôme', auteur_deces='1904', date_oeuvre='1859-1867',
    institution='Walters Art Museum, Baltimore (37.884)', licence='Domaine public', licence_url='https://creativecommons.org/publicdomain/mark/1.0/deed.fr', base_juridique='auteur_decede',
    statut_oeuvre='Domaine public en France et dans l’UE : auteur mort en 1904 ; image du Walters Art Museum (licence libre du musée pour les œuvres 2D)',
    credit='Jean-Léon Gérôme · La Mort de César · 1859-1867 · Walters Art Museum', mots_cles='cesar assassinat ides mort senat gerome'),
 'c_boulanger_rubicon': dict(categorie='oeuvre', titre='Jules César arrivé au Rubicon', auteur='Gustave Boulanger', auteur_deces='1888', date_oeuvre='1854',
    institution='musée de Picardie, Amiens', licence='Domaine public', licence_url='https://creativecommons.org/publicdomain/mark/1.0/deed.fr', base_juridique='auteur_decede',
    statut_oeuvre='Domaine public en France et dans l’UE : auteur mort en 1888. ' + ART14,
    credit='Gustave Boulanger · Jules César arrivé au Rubicon · 1854 · musée de Picardie', mots_cles='cesar rubicon boulanger',
    notes='Fichier Commons dont la source déclarée est un site non institutionnel (Pinterest) : reproduction fidèle vérifiée visuellement ; à remplacer par une image du musée si elle devient disponible.'),
 'c_yvon_rubicon': dict(categorie='oeuvre', titre='César', auteur='Adolphe Yvon', auteur_deces='1893', date_oeuvre='1875', institution='collection non précisée',
    licence='Domaine public', licence_url='https://creativecommons.org/publicdomain/mark/1.0/deed.fr', base_juridique='auteur_decede',
    statut_oeuvre='Domaine public en France et dans l’UE : auteur mort en 1893. ' + ART14,
    credit='Adolphe Yvon · César · 1875', mots_cles='cesar guerre civile yvon allegorie',
    notes='Scène allégorique (César à cheval) ; source Commons non institutionnelle (blog) ; reproduction fidèle d’une œuvre 2D du domaine public.'),
}
ids = {}
for base, d in L.items():
    j = json.load(open(f'{DL}/{base}.notice.json'))
    p1, p2 = f'jules-cesar__{base}__commons_metadata.json', f'jules-cesar__{base}__commons_wikitext.txt'
    shutil.copy(f'{DL}/{base}.notice.json', f'{PREUVES}/{p1}'); shutil.copy(f'{DL}/{base}.wikitext.txt', f'{PREUVES}/{p2}')
    d.update(url_source=j['page'], url_fichier=j['url_fichier'], usage_commercial='oui', modification='oui', restrictions='aucune',
             preuves=f'{p1};{p2}', date_verification='2026-11-30', premiere_video='jules-cesar', videos='jules-cesar')
    d.setdefault('institution', 'Wikimedia Commons')
    d['notes'] = (d.get('notes', '') + f' Résolution d’origine {j["resolution_origine"][0]}×{j["resolution_origine"][1]}.').strip()
    r = subprocess.run(B + ['ajouter', f'{DL}/{base}.jpg'] + [f'{k}={v}' for k, v in d.items()], capture_output=True, text=True)
    rid = r.stdout.split(':')[1].split()[0]
    r2 = subprocess.run(B + ['statut', rid, 'VÉRIFIÉ'], capture_output=True, text=True)
    print(base, rid, r2.stdout.strip(), r2.stderr.strip()[-200:]); ids[base] = rid
json.dump(ids, open('/home/claude/films/jules-cesar/recherche/ids_commons.json', 'w'), indent=1)
