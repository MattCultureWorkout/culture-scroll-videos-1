#!/usr/bin/env python3
"""Construit le site publié par GitHub Pages en ne retenant que les vidéos validées (exécuté par GitHub Actions).

  python3 atelier/outils/site_valide.py <dossier_de_sortie>

Une vidéo videos/<slug>.mp4 n'est publiée que si rapports/<slug>.json est VALIDÉ et que son empreinte SHA-256
correspond au fichier ; son affiche doit correspondre à « sha256_affiche » du rapport. Seule exception : les
fichiers exacts listés dans rapports/ANTERIEURES.json (vidéos publiées avant le contrôle, en attente de correction).
Si un fichier de videos/ ne remplit aucune de ces conditions, le script échoue : rien n'est déployé.
Sans dépendance (bibliothèque standard Python).
"""
import hashlib, json, os, shutil, sys

DEPOT = os.path.basename(os.environ.get('GITHUB_REPOSITORY', 'x/culture-scroll-videos-1'))


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main(out, root='.'):
    ant = json.load(open(f'{root}/rapports/ANTERIEURES.json')) if os.path.exists(f'{root}/rapports/ANTERIEURES.json') else {'videos': []}
    tolere = {(v['fichier'], v['sha256']) for v in ant['videos'] if v['depot'] == DEPOT}
    ok, refus = [], []
    for f in sorted(os.listdir(f'{root}/videos')) if os.path.isdir(f'{root}/videos') else []:
        rel, slug, ext = f'videos/{f}', os.path.splitext(f)[0], os.path.splitext(f)[1]
        h = sha(f'{root}/{rel}')
        if (rel, h) in tolere:
            ok.append((rel, 'antérieure au contrôle (tolérée, non validée)')); continue
        rp = f'{root}/rapports/{slug}.json'
        r = json.load(open(rp)) if os.path.exists(rp) else {}
        attendu = r.get('sha256_video') if ext == '.mp4' else r.get('sha256_affiche') if ext == '.jpg' else None
        if r.get('statut') == 'VALIDÉ' and attendu == h:
            ok.append((rel, 'VALIDÉ'))
        else:
            refus.append((rel, 'pas de rapport VALIDÉ correspondant à ce fichier'))
    for rel, why in ok:
        print(f'publié   {rel} — {why}')
    for rel, why in refus:
        print(f'::error file={rel}::{rel} refusé : {why}')
    if refus:
        sys.exit('Déploiement annulé : au moins un fichier de videos/ n’est pas validé (le site en ligne reste inchangé).')
    os.makedirs(f'{out}/videos', exist_ok=True)
    open(f'{out}/.nojekyll', 'w').close()
    for rel, _ in ok:
        shutil.copy2(f'{root}/{rel}', f'{out}/{rel}')
    for d in ('credits', 'rapports'):
        if os.path.isdir(f'{root}/{d}'):
            shutil.copytree(f'{root}/{d}', f'{out}/{d}', dirs_exist_ok=True)
    print(f'{len(ok)} fichier(s) publiés')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '_site')
