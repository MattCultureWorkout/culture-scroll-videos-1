"""Déclinaisons de la fiche « Sources et crédits » (Guidelines V1.7 § 11.4), à partir de controle/credits.json :

  python3 credits_formats.py <dossier_film> [<dossier_sortie>]
    → <slug>_sources_et_credits.txt : fiche complète, à joindre à toute diffusion autonome du fichier vidéo ;
    → <slug>_credits_youtube.txt    : version compacte pour la description d'une vidéo YouTube (< 5 000 caractères).
La version de l'appli est credits.json lui-même (bouton « Sources et crédits », publié par publier.py dans credits/).
"""
import json, os, sys

def ligne(x, court=False):
    t = x.get('titre', '')
    a = x.get('auteur', '')
    if court:
        lic = x.get('licence', '')
        lic = '' if lic in ('CC0-1.0', 'Domaine public', 'Création originale', '') else f" — {lic} ({x.get('licence_url', '')})"
        return f"• {t} — {a}{lic}"
    parts = [f"• {t}", f"  {a}{(' · ' + x['date']) if x.get('date') else ''}"]
    if x.get('institution'): parts.append(f"  {x['institution']}")
    if x.get('source'): parts.append(f"  Source : {x['source']}")
    if x.get('licence'): parts.append(f"  Licence : {x['licence']}{(' — ' + x['licence_url']) if x.get('licence_url') else ''}")
    if x.get('modification'): parts.append(f"  {x['modification']}")
    return '\n'.join(parts)

def main(film, out=None):
    c = json.load(open(f'{film}/controle/credits.json'))
    out = out or f'{film}/controle'
    os.makedirs(out, exist_ok=True)
    slug = c['video']
    tete = f"SOURCES ET CRÉDITS — {c.get('titre_video') or slug}\nDocumentaire Culture Workout · Culture Scroll\n"
    complet = [tete]
    for s in c['sections']:
        complet.append(f"\n{s['titre'].upper()}\n" + '\n'.join(ligne(x) for x in s['elements']))
    complet.append(f"\n{c['note']}\nRegistre complet : {c['registre']}\n")
    open(f'{out}/{slug}_sources_et_credits.txt', 'w').write('\n'.join(complet))
    yt = ['Sources et crédits']
    for s in c['sections']:
        if s['titre'] in ('Polices', 'Précisions sur les illustrations'):
            continue
        yt.append(f"\n{s['titre']}\n" + '\n'.join(ligne(x, court=True) for x in s['elements']))
    yt.append(f"\nFiche complète : {c['registre']}")
    txt = '\n'.join(yt)
    open(f'{out}/{slug}_credits_youtube.txt', 'w').write(txt)
    print(f'{out}/{slug}_sources_et_credits.txt ; {out}/{slug}_credits_youtube.txt ({len(txt)} caractères)')

if __name__ == '__main__':
    main(*sys.argv[1:3])
