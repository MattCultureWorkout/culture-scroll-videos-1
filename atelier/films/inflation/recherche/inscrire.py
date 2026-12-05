"""Inscription au registre des photographies de « L'inflation » (05/12/2026) : biblio ajouter, preuves, statut VÉRIFIÉ."""
import json, re, shutil, subprocess, sys
DL = '/home/claude/films/inflation/dl'; PREUVES = '/home/user/culture-scroll-bibliotheque/preuves'
B = ['python3', '/home/claude/atelier/biblio.py']
LIC = {'CC0': ('CC0-1.0', 'https://creativecommons.org/publicdomain/zero/1.0/deed.fr'),
       'CC BY 2.0': ('CC-BY-2.0', 'https://creativecommons.org/licenses/by/2.0/deed.fr'),
       'CC BY 4.0': ('CC-BY-4.0', 'https://creativecommons.org/licenses/by/4.0/deed.fr')}
UNSPLASH = ('Photographie publiée sur Unsplash le {d} (date lisible dans l’identifiant du fichier Unsplash), donc sous CC0 : '
            'Unsplash n’a remplacé la CC0 par sa licence propre qu’en juin 2017 ; reprise sur Commons (modèle {{{{Unsplash}}}}, '
            'archive Wayback citée dans le wikitexte).')
PERS = 'Personnes non identifiables ou au second plan, dans un lieu public, situation non dévalorisante.'
# base: (titre, mots_cles, notes propres)
D = {
 'c_chariots_nuit': ('Chariots de supermarché, la nuit', 'chariot caddie supermarche courses nuit', UNSPLASH.format(d='30/09/2016') + ' Aucune marque lisible ; silhouette lointaine non identifiable.'),
 'c_port_rotterdam': ('Porte-conteneurs à quai, port de Rotterdam', 'port conteneurs logistique rotterdam economie', 'Nom du navire visible (élément factuel, non publicitaire).'),
 'c_rayon_client': ('Client dans un rayon de supermarché (Rouses Market, La Nouvelle-Orléans)', 'supermarche rayon client courses consommation', 'Client vu de dos, non identifiable. Emballages de marques non mis en avant.'),
 'c_rayon_conserves': ('Rayon de conserves de sardines (São Paulo)', 'rayon supermarche prix produits conserves', 'Marques peu lisibles à l’écran ; prix en réals non lisibles comme tels (symbole hors champ).'),
 'c_panier': ('Panier de courses (légumes frais)', 'panier courses legumes consommation', UNSPLASH.format(d='15/12/2014')),
 'c_marche': ('Étal d’asperges sur un marché, France', 'marche prix legumes france etal', 'Ardoise de prix réelle partiellement visible (prix au kilo, aucun chiffre d’inflation).'),
 'c_baguettes_prix': ('Baguettes dans une boulangerie de Saint-Maurice-de-Beynost (Ain)', 'boulangerie baguette prix pain france', 'Étiquette de prix réelle (1,10 €) : exemple concret de prix, aucun chiffre d’inflation.'),
 'c_boulangers': ('Boulangers au travail, façonnage de la pâte', 'boulanger boulangerie travail farine artisan', 'Artisans photographiés au travail par un photographe (Flickr) : situation professionnelle non dévalorisante.'),
 'c_four': ('Enfournement du pain', 'boulanger four pain energie', 'Visage de profil, situation professionnelle non dévalorisante.'),
 'c_croissants_four': ('Croissants en fin de cuisson dans un four (Suède, 2026)', 'croissants four cuisson boulangerie energie', ''),
 'c_baguettes_marche': ('Baguettes au marché Edgar-Quinet (Paris)', 'baguette marche paris pain prix', ''),
 'c_caisses': ('Caisses d’un supermarché Publix (Orlando)', 'caisses supermarche consommateurs clients', PERS),
 'c_caisses_foule': ('Files d’attente aux caisses d’un magasin IKEA (Singapour)', 'file attente caisses foule consommateurs demande', 'Foule de clients, aucun personnage mis en avant. ' + 'Logo du magasin non lisible dans le cadrage.'),
 'c_rayons_vides2': ('Rayons vides dans un supermarché de Londres, printemps 2020 (pandémie de Covid-19)', 'rayons vides penurie covid 2020 supermarche', 'Photographie authentique datée (17/04/2020, Londres) ; utilisée pour « quantité limitée ».'),
 'c_rayons_vides': ('Rayons de fruits et légumes vides à Londres, printemps 2020 (pandémie de Covid-19)', 'rayons vides penurie covid 2020 supermarche', 'Photographie authentique datée (17/04/2020, Londres).'),
 'c_terrasse': ('Clients attablés vus du dessus (salle de restaurant)', 'consommation restaurant clients reprise', UNSPLASH.format(d='19/05/2017') + ' Vue plongeante : personnes non identifiables.'),
 'c_usine': ('Halle d’usine sidérurgique', 'usine industrie production', UNSPLASH.format(d='31/05/2017')),
 'c_port_lb': ('Porte-conteneurs en chargement, port de Long Beach', 'port conteneurs logistique offre', 'Nom de l’armateur partiellement visible (élément factuel).'),
 'c_port_nuit': ('Porte-conteneurs sous les portiques, port de Los Angeles, la nuit', 'port conteneurs nuit logistique', ''),
 'c_moisson': ('Moissonneuse-batteuse dans un champ de blé', 'ble moisson cereales matieres premieres', 'Publiée sur Pixabay en 2016, avant le remplacement de la CC0 par la licence Pixabay (janvier 2019) ; licence CC0 confirmée par la revue Commons ({{Pixabay|status=confirmed}}, 18/01/2024).'),
 'c_flamme': ('Flamme d’un brûleur de gazinière', 'gaz energie flamme prix energie', ''),
 'c_ble': ('Blé mûr et moissonneuse (Turquie)', 'ble champ cereales matieres premieres', UNSPLASH.format(d='08/01/2017')),
 'c_pieces_ticket': ('Pièces en euros et tickets de caisse (introduction de l’euro en Croatie, 2023)', 'euro pieces ticket caisse pouvoir achat', 'Service audiovisuel de la Commission européenne ({{EC-Audiovisual Center}} : réutilisation sous CC BY 4.0, mention « © Union européenne »). Billet de 10 € hors champ ou partiel : reproduction ne pouvant être confondue avec un billet authentique (décision BCE/2013/10).'),
 'c_rayon_sombre': ('Rayon de magasin dans la pénombre, silhouette', 'magasin rayon pouvoir achat silhouette', UNSPLASH.format(d='01/02/2016') + ' Silhouette non identifiable.'),
 'c_tiroir_euros': ('Tiroir-caisse avec billets et pièces en euros (Croatie, 2023)', 'euro caisse billets pieces pouvoir achat', 'Service audiovisuel de la Commission européenne (CC BY 4.0, « © Union européenne »). Billets partiels, en perspective : reproduction ne pouvant être confondue avec des billets authentiques (décision BCE/2013/10).'),
 'c_piece_euro': ('Pièce de 2 € croate tenue entre les doigts', 'euro piece epargne', 'Service audiovisuel de la Commission européenne (CC BY 4.0, « © Union européenne »). Face commune et face nationale de la pièce : reproduction photographique admise (communication de la Commission sur la reproduction des pièces).'),
 'c_bce_soir': ('Siège de la Banque centrale européenne à Francfort, au coucher du soleil', 'bce banque centrale europeenne francfort siege', 'Bâtiment vu de loin dans le paysage urbain (architecture Coop Himmelb(l)au) : vue générale, liberté de panorama en Allemagne (§ 59 UrhG), le bâtiment n’est pas l’objet d’une exploitation isolée.'),
 'c_bce': ('Siège de la Banque centrale européenne à Francfort', 'bce banque centrale europeenne francfort siege', 'Photographie prise depuis l’espace public : liberté de panorama en Allemagne (§ 59 UrhG) pour les bâtiments visibles depuis la voie publique.'),
 'c_grues': ('Grues de chantier de logements, Amsterdam (Houthavens)', 'chantier grues logement construction credit', ''),
 'c_logements': ('Immeubles de logements récents (Vantaa, Finlande)', 'logement immeubles credit immobilier', 'Architecture contemporaine vue depuis la voie publique : liberté de panorama en Finlande (bâtiments).'),
 'c_chantier': ('Chantier d’un immeuble de bureaux, Nuremberg', 'chantier construction investissement entreprises', 'Vue depuis la voie publique (liberté de panorama, Allemagne).'),
}
ids = {}
for base, (titre, mots, notes) in D.items():
    j = json.load(open(f'{DL}/{base}.notice.json')); wt = open(f'{DL}/{base}.wikitext.txt').read()
    lic_court = j['releve_recherche_api']['licence']
    lic, lic_url = LIC[lic_court]
    au = re.search(r'\|\s*[Aa]uthor\s*=\s*(.*)', wt).group(1)
    au = re.sub(r'\[\[User:[^|\]]+\|([^\]]+)\]\]', r'\1', au); au = re.sub(r'\[https?://\S+ ([^\]]+)\]', r'\1', au)
    au = re.sub(r'\{\{Creator:([^}]+)\}\}', r'\1', au); au = re.sub(r'\s*from .*$', '', au).strip()
    if 'EC-Audiovisual' in wt: au = 'Commission européenne (service audiovisuel)'
    if base == 'c_logements': au = 'Simo Räsänen (Ximonic)'
    if base == 'c_four': au = 'Jeremy Keith'
    if base == 'c_port_nuit': au = 'Evan Blaser'
    if base == 'c_port_rotterdam': au = 'Guilhem Vellut'
    date = j['releve_recherche_api']['date'][:10]
    p1, p2 = f'inflation__{base}__commons_notice.json', f'inflation__{base}__commons_wikitext.txt'
    shutil.copy(f'{DL}/{base}.notice.json', f'{PREUVES}/{p1}'); shutil.copy(f'{DL}/{base}.wikitext.txt', f'{PREUVES}/{p2}')
    by = lic != 'CC0-1.0'
    credit = f'{titre} · photo {au}' + (f' ({lic_court})' if by else ' (CC0)')
    if 'Commission européenne' in au: credit = f'{titre} · © Union européenne, 2023 (CC BY 4.0)'
    d = dict(categorie='photo', titre=titre, auteur=au, date_oeuvre=date, institution='Wikimedia Commons',
             licence=lic, licence_url=lic_url, base_juridique='licence_libre',
             statut_oeuvre=('Photographie placée par son auteur sous CC0 (renonciation au droit d’auteur)' if not by else
                            f'Photographie sous licence {lic_court} : réutilisation commerciale et modification permises, crédit obligatoire'),
             url_source=j['page'], url_fichier=j['url_fichier'], usage_commercial='oui', modification='oui (recadrage, étalonnage)',
             restrictions='aucune' if not by else 'attribution (auteur, licence, lien)', credit=credit,
             preuves=f'{p1};{p2}', date_verification='2026-12-05', premiere_video='inflation', videos='inflation', mots_cles=mots,
             notes=(notes + f' Résolution d’origine {j["resolution_origine"][0]}×{j["resolution_origine"][1]} ; fichier conservé '
                    f'{j["image_conservee"][0]}×{j["image_conservee"][1]} (rendu 3 840 px du serveur de vignettes Wikimedia, réduit).').strip())
    r = subprocess.run(B + ['ajouter', f'{DL}/{base}.jpg'] + [f'{k}={v}' for k, v in d.items()], capture_output=True, text=True)
    if r.returncode:
        print('ÉCHEC ajouter', base, r.stdout[-300:], r.stderr[-300:]); continue
    rid = r.stdout.split(':')[1].split()[0]
    r2 = subprocess.run(B + ['statut', rid, 'VÉRIFIÉ'], capture_output=True, text=True)
    print(base, rid, r2.stdout.strip()[-120:], r2.stderr.strip()[-300:]); ids[base] = rid
json.dump(ids, open('/home/claude/films/inflation/recherche/ids.json', 'w'), indent=1)
