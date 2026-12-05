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
 'c_contrat': ('Contrat prêt à signer, stylo-plume posé sur la ligne de signature', 'contrat signature pret credit emprunt stylo',
               'Aucune personne, aucune marque. Attribution demandée par l’auteur : lien howtostartablogonline.net/legal (porté dans le crédit). '
               'Licence vérifiée par la revue Flickr de Commons (31/01/2017). Texte anglais du contrat peu lisible à l’écran (recadrage sur le stylo). '
               'Remplace en V2 la photo de grues pour la définition du taux d’intérêt (retour de l’éditeur).'),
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
    if base == 'c_contrat': au = 'Blogtrepreneur'
    if base == 'c_logements': au = 'Simo Räsänen (Ximonic)'
    if base == 'c_four': au = 'Jeremy Keith'
    if base == 'c_port_nuit': au = 'Evan Blaser'
    if base == 'c_port_rotterdam': au = 'Guilhem Vellut'
    date = j['releve_recherche_api']['date'][:10]
    p1, p2 = f'inflation__{base}__commons_notice.json', f'inflation__{base}__commons_wikitext.txt'
    shutil.copy(f'{DL}/{base}.notice.json', f'{PREUVES}/{p1}'); shutil.copy(f'{DL}/{base}.wikitext.txt', f'{PREUVES}/{p2}')
    by = lic != 'CC0-1.0'
    credit = f'{titre} · photo {au}' + (f' ({lic_court})' if by else ' (CC0)')
    if base == 'c_contrat': credit = f'{titre} · photo Blogtrepreneur (CC BY 2.0), howtostartablogonline.net/legal'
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
json.dump(ids, open('/home/claude/films/inflation/recherche/ids_v2.json', 'w'), indent=1)
