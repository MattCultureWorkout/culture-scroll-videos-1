"""Inscrit au registre les ressources muséales sélectionnées (vérification individuelle du statut Open Access/CC0 dans la notice API)."""
import json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__)); from selection_musees import SEL3 as SEL
DL = '/home/claude/films/jules-cesar/dl'; PREUVES = '/home/user/culture-scroll-bibliotheque/preuves'
B = ['python3', '/home/claude/atelier/biblio.py']
INST = {'met': 'The Metropolitan Museum of Art, New York (Open Access)', 'aic': 'Art Institute of Chicago (Open Access)',
        'cleveland': 'Cleveland Museum of Art (Open Access)'}
done = {}
for base, (cat, titre, auteur, deces, date, credit, mots) in SEL.items():
    src = base.split('_')[0]
    j = json.load(open(f'{DL}/{base}.notice.json')); n = j['notice']; n = n.get('data', n)
    if src == 'met':
        ok = n.get('isPublicDomain') is True; url_source = n['objectURL']
    elif src == 'aic':
        ok = n.get('is_public_domain') is True; url_source = f"https://www.artic.edu/artworks/{n['id']}"
    else:
        ok = n.get('share_license_status') == 'CC0'; url_source = n['url']
    if not ok:
        print('REFUSÉ (licence non confirmée)', base); continue
    preuve = f'jules-cesar__{base}__notice_api.json'
    json.dump(j, open(f'{PREUVES}/{preuve}', 'w'), ensure_ascii=False, indent=1)
    who = f'auteur mort en {deces}' if deces else 'œuvre antique ou ancienne d’auteur anonyme'
    st = (f'Œuvre du domaine public en France et dans l’UE ({who}) ; reproduction diffusée par le musée sous CC0 '
          f'(Open Access, statut vérifié dans la notice de l’API le 30/11/2026)')
    args = [f'{DL}/{base}.jpg', f'categorie={cat}', f'titre={titre}', f'auteur={auteur}', f'auteur_deces={deces}', f'date_oeuvre={date}',
            f'institution={INST[src]}', f'url_source={url_source}', f'url_fichier={j["url_fichier"]}', 'base_juridique=licence_libre',
            f'statut_oeuvre={st}', 'licence=CC0-1.0', 'licence_url=https://creativecommons.org/publicdomain/zero/1.0/deed.fr',
            'usage_commercial=oui', 'modification=oui', 'restrictions=aucune', f'credit={credit} · {INST[src].split(" (")[0]}',
            f'preuves={preuve}', 'date_verification=2026-11-30', f'mots_cles={mots}', 'premiere_video=jules-cesar', 'videos=jules-cesar',
            f'notes=Résolution d’origine {j["resolution_origine"][0]}×{j["resolution_origine"][1]} ; stockée {j["resolution_stockee"][0]}×{j["resolution_stockee"][1]} (3000 px max).']
    r = subprocess.run(B + ['ajouter'] + args, capture_output=True, text=True); print(base, r.stdout.strip(), r.stderr.strip()[-200:])
    rid = r.stdout.strip().split()[-2] if 'ajouté' in r.stdout else r.stdout.split(':')[1].split()[0]
    r2 = subprocess.run(B + ['statut', rid, 'VÉRIFIÉ'], capture_output=True, text=True); print('   ', r2.stdout.strip(), r2.stderr.strip()[-300:])
    done[base] = rid
json.dump(done, open('/home/claude/films/jules-cesar/recherche/ids_musees3.json', 'w'), indent=1)
