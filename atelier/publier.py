#!/usr/bin/env python3
"""Dépose une vidéo validée dans le dépôt d'hébergement — refuse toute vidéo dont le contrôle des droits échoue.

  publier.py <dossier_film> --video <version_appli_720p.mp4> --affiche-t <secondes> [--out <dossier_rendu>] [--depot <dépôt vidéos>]

Étapes : contrôle final (controle.py) → affiche extraite de la vidéo validée elle-même → copie dans <dépôt>/videos,
crédits dans <dépôt>/credits/<slug>.json (lus par la section « Sources et crédits » de l'appli),
rapport dans <dépôt>/rapports/<slug>.json et .md. Aucun envoi sur GitHub : le commit reste une étape séparée,
faite seulement après validation de l'utilisateur.
"""
import json, os, shutil, subprocess, sys
CODE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, CODE)
import controle as C

a = sys.argv[1:]
if not a or a[0] in ('-h', '--help'):
    print(__doc__); sys.exit(0)
def opt(n, d=None):
    return a[a.index(n) + 1] if n in a else d

film = os.path.realpath(a[0]); slug = os.path.basename(film)
video = opt('--video'); t = float(opt('--affiche-t', '2'))
depot = os.path.realpath(opt('--depot', os.path.dirname(CODE)))
rep = C.run('final', film, video=video, out=opt('--out'))
if rep['statut'] != 'VALIDÉ':
    raise SystemExit(f'PUBLICATION REFUSÉE : contrôle des droits {rep["statut"]} (voir {film}/controle/rapport.md)')
if C.sha(video) != rep['sha256_video']:
    raise SystemExit('PUBLICATION REFUSÉE : la vidéo a changé depuis le contrôle')
for d in ('videos', 'credits', 'rapports'):
    os.makedirs(f'{depot}/{d}', exist_ok=True)
shutil.copy2(video, f'{depot}/videos/{slug}.mp4')
out = opt('--out') or f'{film}/out'
if os.path.exists(f'{out}/vignette.jpg') and os.path.exists(f'{out}/vignette.usage.json'):
    # vignette indépendante (Guidelines § 7), contrôlée avec la vidéo ; réduite au format de l'appli
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{out}/vignette.jpg', '-vf', 'scale=720:1280', '-q:v', '3',
                    f'{depot}/videos/{slug}.jpg'], check=True)
else:
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(t), '-i', video, '-frames:v', '1', '-q:v', '3',
                    f'{depot}/videos/{slug}.jpg'], check=True)
shutil.copy2(f'{film}/controle/credits.json', f'{depot}/credits/{slug}.json')
r = json.load(open(f'{film}/controle/rapport.json'))
r['sha256_affiche'] = C.sha(f'{depot}/videos/{slug}.jpg')       # vérifié par le déploiement contrôlé (site_valide.py)
json.dump(r, open(f'{depot}/rapports/{slug}.json', 'w'), ensure_ascii=False, indent=1)
shutil.copy2(f'{film}/controle/rapport.md', f'{depot}/rapports/{slug}.md')
base = f'https://mattcultureworkout.github.io/{os.path.basename(depot)}'
print(f'Déposé dans {depot} (pas encore envoyé sur GitHub).')
print(f"Entrée de l'appli : mp4:'{base}/videos/{slug}.mp4',poster:'{base}/videos/{slug}.jpg',cred:'{base}/credits/{slug}.json'")
