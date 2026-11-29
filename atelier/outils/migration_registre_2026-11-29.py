"""Création initiale de la bibliothèque à partir du dossier d'audit du 29/11/2026 (script exécuté une fois, conservé pour traçabilité).

Entrée : le dossier audit_droits_capsules/ (SOURCES.csv par film, images, preuves, commun/).
"""
import csv, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import biblio as B

AUD = sys.argv[1] if len(sys.argv) > 1 else '/tmp/zipwork/audit_droits_capsules'
DATE = '2026-11-29'

LIVRES = {  # dépôt GITenberg -> (titre court, année de l'édition utilisée)
    'The-Mentor-Napoleon-Bonaparte-Serial-No-38_49810': ('The Mentor, n° 38 « Napoleon Bonaparte »', 1915),
    'The-Story-of-Napoleon_50910': ('H. F. B. Wheeler, The Story of Napoleon', 1910),
    'Napoleon-s-Russian-Campaign-of-1812_57185': ('Napoleon’s Russian Campaign of 1812', 1914),
    'The-Story-of-Wellington_50434': ('H. F. B. Wheeler, The Story of Wellington', 1912),
    'Nooks-and-Corners-of-Old-Paris_40306': ('G. Cain, Nooks and Corners of Old Paris', 1907),
    'The-Napoleon-Gallery-or-Illustrations-of-the-life-and-times-of-the-emperor-of-France_57483': ('The Napoleon Gallery', 1888),
    'Twenty-Centuries-of-Paris_63570': ('M. Bonsor, Twenty Centuries of Paris', 1913),
    'A-Wanderer-in-Paris_37937': ('E. V. Lucas, A Wanderer in Paris', 1909),
    'Builders-of-United-Italy_43607': ('R. S. Holland, Builders of United Italy', 1908),
    'The-Life-of-General-Garibaldi-Translated-from-his-private-papers-with-the-history-of-his-sple__50544': ('The Life of General Garibaldi', 1861),
    'The-Makers-of-Modern-RomeIn-Four-Books_40135': ('M. Oliphant, The Makers of Modern Rome', 1895),
    'The-Comedy-and-Tragedy-of-the-Second-Empire-Paris-Society-in-the-Sixties-Including-Letters-of__57554': ('E. Legge, The Comedy and Tragedy of the Second Empire', 1911),
    'Marie-Antoinette_69542': ('H. Belloc, Marie Antoinette', 1909),
    'The-French-Revolution-of-1789-As-Viewed-in-the-Light-of-Republican-Institutions_59162': ('J. S. C. Abbott, The French Revolution of 1789', 1859),
    'Jacques-Louis-David-and-the-French-Revolution_75887': ('W. R. Valentiner, Jacques Louis David and the French Revolution', 1929),
    'The-life-of-Voltaire_56476': ('S. G. Tallentyre, The Life of Voltaire', 1903),
    'The-Confessions-of-Jean-Jacques-Rousseau---Complete_3913': ('Rousseau, Confessions (éd. Aldus Society)', 1903),
    'Esprit-des-loislivres-I---V-pr-c-d-s-d-une-introduction-de-l--diteur_27573': ('Montesquieu, Esprit des lois (éd. 1892)', 1892),
    'The-French-Revolution-1789-1795_71688': ('B. M. Gardiner, The French Revolution 1789-1795', 1883),
}

ITALIE = ('œuvre conservée dans une collection publique italienne : reproduction commerciale soumise à autorisation et redevance '
          '(Codice dei beni culturali, art. 107-108)')
DECISIONS = {  # fichier -> (statut, champs à forcer)
    # Napoléon
    'arc_dexter.jpg': ('EXCLU', {'notes': 'Walter Dexter mort en 1958 : protégé dans l’UE jusqu’au 31/12/2028. À remplacer.'}),
    'david_cabinet.jpg (capture)': ('EXCLU', {'notes': 'Provenance du fichier de production non tracée ; seule une capture de la vidéo existe. Re-sourcer depuis une institution documentée.', 'preuves': ''}),
    'steuben_elbe.jpg (capture)': ('EXCLU', {'notes': 'Provenance du fichier de production non tracée ; seule une capture de la vidéo existe. Re-sourcer ou remplacer.', 'preuves': ''}),
    'waterloo_color.jpg (capture)': ('EXCLU', {'notes': 'Auteur, date et provenance inconnus. À remplacer.', 'preuves': '', 'base_juridique': '', 'licence': ''}),
    'berezina.jpg': ('À VÉRIFIER', {'notes': 'Attribution à Arthur Nikutowski (1830-1888) à vérifier avant usage.'}),
    'ajaccio_maison.jpg': ('À VÉRIFIER', {'notes': 'Fichier retrouvé dans le livre ; vérifier qu’il s’agit bien de l’image de la vidéo.'}),
    'jeune_lieutenant.jpg': (None, {'credit': 'Attribué à Jean-Baptiste Greuze · Bonaparte jeune lieutenant · vers 1792', 'notes': 'Attribution traditionnelle discutée ; tout auteur plausible est mort au XIXe siècle.'}),
    # Garibaldi
    'loforte_portrait.jpg': ('EXCLU', {'restrictions': ITALIE + ' (Palerme)'}),
    'induno_marsala.jpg': ('EXCLU', {'restrictions': ITALIE}),
    'aldi_teano.jpg': ('EXCLU', {'restrictions': ITALIE + ' (Palazzo Pubblico, Sienne)'}),
    'gallino_anita.jpg': ('EXCLU', {'notes': 'Reproduction issue d’un site web brésilien (archive), lieu de conservation de l’original non documenté. À remplacer.'}),
    'sbarco_marsala_1860.jpg': (None, {'credit': 'D’après le dessin d’un officier de marine anglais · Débarquement de Garibaldi à Marsala · gravure, 1860',
                                       'institution': 'magazine illustré français, 1860 (numérisation Wikimedia Commons)',
                                       'notes': 'Ne pas utiliser pour illustrer la jeunesse de Garibaldi (anachronisme).'}),
    'garibaldi_1861_photo.jpg': (None, {'institution': 'Library of Congress (ppmsca.08351)', 'credit': 'Photographe non identifié · Garibaldi à Naples · carte de visite, 1861'}),
    'rome_vue.jpg': (None, {'credit': 'Rome, vue du Tibre · illustration de M. Oliphant, The Makers of Modern Rome, 1895'}),
    # Révolution
    'rousseau.jpg': (None, {'credit': 'Graveur non identifié · Portrait de Jean-Jacques Rousseau · frontispice des Confessions, éd. 1903'}),
    'carte_departements_1790.jpg': (None, {'credit': 'Edward Weller · Carte des départements de la France en 1790 · vers 1883',
                                           'categorie': 'document'}),
}


def cat_of(r):
    f, a = r['fichier'], r['auteur'].lower()
    if f.startswith(('rapport_', 'lettre_', 'ordre_', 'esprit_')) or f.startswith('carte_'):
        return 'document'
    if 'photo' in f or 'photographe' in a:
        return 'photo'
    if 'graveur' in a or f.startswith(('abbott_', 'reveil_', 'combat_', 'triomphe_', 'bal_')) or 'gravure' in f:
        return 'illustration'
    return 'oeuvre'


def deces(a):
    m = re.findall(r'(1[0-9]{3})\)', a) or re.findall(r'-(1[0-9]{3})', a)
    return m[-1] if m else ''


def repo_of(r):
    m = re.search(r'GITenberg/([^/]+)/blob', r['url_fichier_exact'])
    return m.group(1) if m else None


def main():
    rows = B.charger()
    assert not rows, 'la bibliothèque existe déjà'
    os.makedirs(B.PREUVES, exist_ok=True)
    seen = {}
    for film in ('napoleon', 'garibaldi', 'revolution'):
        for r in csv.DictReader(open(f'{AUD}/{film}/SOURCES.csv', encoding='utf-8')):
            fname = r['fichier']
            base = fname.replace(' (capture)', '')
            src = f'{AUD}/{film}/images/{base}'
            if not os.path.exists(src):
                print('ABSENT', film, fname); continue
            h = B.sha256(src)
            if h in seen:                       # même fichier dans deux films
                e = seen[h]
                e['videos'] = ';'.join(sorted(set(e['videos'].split(';')) | {film}))
                continue
            repo = repo_of(r)
            livre, an_livre = LIVRES.get(repo, ('', None))
            preuves = []
            for p in [x.strip() for x in r['preuve_dans_le_zip'].split(';') if x.strip()]:
                p = p.replace('preuves/', '')
                sp = f'{AUD}/{film}/preuves/{p}'
                if os.path.exists(sp):
                    shutil.copy2(sp, f'{B.PREUVES}/{p}')
                    preuves.append(p)
            d = deces(r['auteur'])
            anonyme = not d
            st_j = r['statut_juridique']
            official = 'acte officiel' in st_j.lower()
            base_j = 'acte_officiel' if official else ('anonyme' if anonyme else 'auteur_decede')
            m = re.search(r'1[0-9]{3}', r['date_oeuvre'])
            date_pub = str(an_livre) if an_livre else (m.group(0) if m else '')
            auteur_court = re.sub(r'\s*\([^)]*\)', '', r['auteur']).strip()
            credit = ' · '.join(x for x in (auteur_court if not anonyme else '', r['oeuvre'], r['date_oeuvre']) if x)
            if anonyme and livre:
                credit += f' · publié dans {livre}, {an_livre}'
            e = {c: '' for c in B.CHAMPS}
            e.update(
                categorie=cat_of(r), titre=r['oeuvre'], auteur=auteur_court or r['auteur'],
                auteur_dates=(re.search(r'\(([^)]*)\)', r['auteur']) or [None, ''])[1] if '(' in r['auteur'] else '',
                auteur_deces=d, date_oeuvre=r['date_oeuvre'], date_publication=date_pub,
                institution=f'reproduction publiée dans {livre} ({an_livre})' if livre else '',
                url_source=r['url_source_originale'], url_fichier=r['url_fichier_exact'],
                fichier_original=base, base_juridique=base_j,
                statut_oeuvre={'auteur_decede': f'Domaine public en France et dans l’UE : auteur mort en {d}',
                               'anonyme': f'Domaine public en France et dans l’UE : œuvre anonyme publiée en {date_pub}',
                               'acte_officiel': 'Domaine public en France et dans l’UE : acte officiel de 1793'}[base_j],
                licence='Domaine public', licence_url='https://creativecommons.org/publicdomain/mark/1.0/deed.fr',
                usage_commercial='oui', modification='oui', restrictions='',
                credit=credit, preuves=';'.join(preuves), date_ajout=DATE, date_verification=DATE,
                mots_cles=' '.join(sorted(set(re.findall(r'[a-zà-ÿ]{4,}', (r['oeuvre'] + ' ' + auteur_court + ' ' + film).lower())))),
                premiere_video=film, videos=film,
                notes=('Fichier reconstitué depuis la source (fichier de production non conservé). ' if film == 'napoleon' and 'capture' not in fname else '') + r['remarque'],
            )
            statut, force = DECISIONS.get(fname, (None, {}))
            e.update(force)
            e['categorie'] = force.get('categorie', e['categorie'])
            # ajout (copie du fichier + empreinte)
            tmp = {k: v for k, v in e.items() if k in B.CHAMPS and v != '' and k not in ('id', 'sha256', 'statut', 'fichier')}
            rid = B.cmd_ajouter([src] + [f'{k}={v}' for k, v in tmp.items()], quiet=True)
            rows = B.charger()
            row = B.trouver(rows, rid)
            if statut is None:
                pb = B.problemes(row)
                statut = 'VÉRIFIÉ' if not pb else 'À VÉRIFIER'
                if pb:
                    row['notes'] = (row['notes'] + ' | ' if row['notes'] else '') + 'Règles non satisfaites : ' + ' ; '.join(pb)
            row['statut'] = statut
            B.enregistrer(rows)
            seen[h] = {'id': rid, 'videos': film}
    rows = B.charger()
    byid = {r['id']: r for r in rows}
    for h, e in seen.items():
        byid[e['id']]['videos'] = e['videos']
    B.enregistrer(rows)
    print(len(rows), 'ressources visuelles importées')


if __name__ == '__main__':
    main()
