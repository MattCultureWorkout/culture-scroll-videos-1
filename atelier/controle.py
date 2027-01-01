#!/usr/bin/env python3
"""Contrôle bloquant des droits — à lancer avant tout export définitif et toute publication.

  controle.py avant-rendu <dossier_film>                       relevé rapide (render.py inventaire) + contrôle
  controle.py final <dossier_film> --video <fichier.mp4> [--out <dossier_rendu>]
  controle.py appli <index.html>                              vidéos référencées par l'appli : rapport VALIDÉ exigé

Résultat : <dossier_film>/controle/rapport.json + rapport.md + credits.json (section « Sources et crédits » de l'appli).
Code de sortie 0 = VALIDÉ, 1 = BLOQUÉ. Ce contrôle informatique ne constitue pas une certification juridique :
il vérifie que chaque ressource utilisée figure au registre au statut VÉRIFIÉ, que ses règles sont satisfaites
et que les obligations d'attribution, de voix et de musique sont remplies.
"""
import datetime, json, os, re, subprocess, sys
CODE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, CODE)
import biblio as B

DEPOT = 'MattCultureWorkout/culture-scroll-videos-1'
URL_REGISTRE = os.environ.get('CW_URL_REGISTRE', 'dépôt privé MattCultureWorkout/culture-scroll-bibliotheque, registre.csv')
URL_RAPPORT = 'https://github.com/' + DEPOT + '/blob/main/rapports/{slug}.md'     # rapport public de chaque vidéo
AVERT_JURIDIQUE = 'Ce contrôle informatique ne constitue pas une certification juridique.'
MODIF = {
    'visuel': 'Image recadrée, teintée et animée (zoom, panoramique) pour la vidéo.',
    'carte': 'Données simplifiées et redessinées sous forme de carte animée.',
    'police': 'Police utilisée sans modification pour les textes à l’écran.',
    'musique': 'Musique originale composée pour la vidéo, jouée avec cette banque de sons.',
    'voix': 'Voix de synthèse générée à partir de notre texte.',
}
SECTIONS = [('Images et documents', B.VISUELLES), ('Cartes', {'carte'}), ('Musique', {'musique'}),
            ('Voix', {'voix'}), ('Polices', {'police'})]


def sha(p):
    return B.sha256(p)


class Controle:
    def __init__(self, film):
        self.film = os.path.realpath(film)
        self.slug = os.path.basename(self.film)
        self.rows = B.charger()
        self.by_sha = B.index_sha(self.rows)
        self.bloquants, self.avert, self.utilisees = [], [], {}

    def bloque(self, msg, alternatives=None):
        self.bloquants.append({'probleme': msg, 'alternatives': alternatives or []})

    # ----------------------------------------------------------- ressources
    VIDES = {'jpg', 'png', 'gravure', 'photo', 'photographie', 'capture', 'video', 'publiee', 'reproduction', 'dans',
             'avec', 'pour', 'sous', 'tableau', 'couleur', 'estampe', 'bois', 'napoleon', 'garibaldi', 'revolution',
             'xixe', 'xviiie', 'siecle', 'vers', 'apres', 'graveur', 'anonyme', 'portrait'}

    def mots(self, *txt):
        return {w for w in re.findall(r'[a-z]{4,}', B.norm(' '.join(txt))) if w not in self.VIDES}

    def alternatives(self, r=None, chemin=''):
        cat = (r or {}).get('categorie', '')
        if cat and cat not in B.VISUELLES:
            return ['aucune alternative VÉRIFIÉ de ce type dans la bibliothèque']
        m = self.mots((r or {}).get('mots_cles', ''), (r or {}).get('titre', ''), os.path.basename(chemin),
                      (r or {}).get('fichier_original', ''))
        cands = []
        for x in self.rows:
            if x['statut'] != 'VÉRIFIÉ' or (r and x['id'] == r['id']) or x['categorie'] not in B.VISUELLES:
                continue
            k = len(m & self.mots(x['mots_cles'], x['titre'], x['fichier_original']))
            if k >= 1:
                cands.append((k, x['id'], f"{x['id']} {x['fichier_original']} — {x['titre']}"))
        return [c[2] for c in sorted(cands, reverse=True)[:3]] or \
            ['aucune alternative dans la bibliothèque : chercher une ressource documentée (domaine public UE, CC0, CC BY), '
             'l’ajouter au registre, puis relancer le contrôle']

    def verifier_ressource(self, chemin, h, kind):
        r = self.by_sha.get(h)
        if not r:
            self.bloque(f'ressource absente du registre : {chemin} ({kind}, sha256 {h[:12]}…)', self.alternatives(None, chemin))
            return
        self.utilisees[r['id']] = r
        if r['statut'] != 'VÉRIFIÉ':
            self.bloque(f"{r['id']} {r['fichier_original']} est {r['statut']} : {r['notes'] or r['restrictions']}",
                        self.alternatives(r))
            return
        pb = B.problemes(r)
        if pb:
            self.bloque(f"{r['id']} {r['fichier_original']} ne satisfait plus les règles : {' | '.join(pb)}", self.alternatives(r))

    def verifier_usage(self, usage):
        for x in usage['ressources']:
            p = x['chemin']
            if not os.path.exists(p):
                self.bloque(f'fichier utilisé introuvable : {p}')
                continue
            self.verifier_ressource(p, x['sha256'], x['type'])
        textes = [B.norm(t) for t in usage['textes']]
        for r in self.utilisees.values():
            m = r['attribution_video'].strip()
            if m and not any(B.norm(m) in t for t in textes):
                self.bloque(f"{r['id']} ({r['licence']}) exige la mention « {m} » à l’écran : absente de la vidéo")
            if r['categorie'] in B.VISUELLES and r['base_juridique'] == 'auteur_decede':
                nom = B.norm(r['auteur'].replace(', graveur', '').replace(', sculpteur', '')).split()
                nom = [w for w in nom if len(w) > 3 and w not in ('attribue', 'apres', 'd’apres')]
                if nom and not any(nom[-1] in t for t in textes):
                    self.avert.append(f"{r['id']} {r['fichier_original']} : le nom « {r['auteur']} » n’apparaît dans aucun crédit à l’écran")
        return textes

    # ----------------------------------------------------------- voix et musique
    def verifier_voix(self):
        p = f'{self.film}/vo/meta.json'
        if not os.path.exists(p):
            self.bloque('voix off : vo/meta.json absent (voix générée sans relevé de provenance)')
            return
        m = json.load(open(p))
        self.verifier_ressource(f"voix {m.get('moteur')} {m.get('voix')}", m.get('sha256_voix', ''), 'voix')
        r = self.by_sha.get(m.get('sha256_voix', ''))
        if r and r['statut'] == 'VÉRIFIÉ' and r['base_juridique'] != 'contrat_commercial' and r['licence'] not in ('CC0-1.0', 'Création originale'):
            self.bloque(f"voix {r['id']} : pas de droit d’exploitation commerciale établi")
        if m.get('moteur') == 'azure':
            import voice_azure as VA
            vt = m.get('texte_vocal')
            if not vt:
                self.bloque('voix off : script vocal absent du relevé (vo/meta.json)')
            else:
                reste = [x for ph in sum(vt.values(), []) for x in VA.chiffres_restants(ph)]
                if reste:
                    self.bloque(f'script vocal : chiffres restants {reste[:6]} (Guidelines § 6)')
            if m.get('debit', 'naturel') != 'naturel':
                self.bloque('voix off accélérée artificiellement (Guidelines § 4)')
        for f, h in m.get('fichiers', {}).items():
            fp = f'{self.film}/vo/{f}'
            if not os.path.exists(fp) or sha(fp) != h:
                self.bloque(f'voix off : {f} ne correspond pas au relevé (fichier régénéré par un autre moteur ?)')
        return m

    def verifier_musique(self):
        p = f'{self.film}/music_meta.json'
        if not os.path.exists(p):
            self.bloque('musique : music_meta.json absent (relancer music.py)')
            return
        m = json.load(open(p))
        self.verifier_ressource(m['banque_de_sons'], m['sha256_banque'], 'musique')
        mr = f'{self.film}/music_raw.wav'
        if not os.path.exists(mr) or sha(mr) != m['sha256_musique']:
            self.bloque('musique : music_raw.wav ne correspond pas au relevé')

    def verifier_fraicheur(self, out, video):
        def mt(p):
            return os.path.getmtime(p) if os.path.exists(p) else None
        mix = f'{self.film}/mix.wav'
        srcs = [f'{self.film}/music_raw.wav'] + [f'{self.film}/vo/{f}' for f in os.listdir(f'{self.film}/vo') if f.endswith('.wav')]
        if not mt(mix) or any(mt(s) and mt(s) > mt(mix) for s in srcs):
            self.bloque('mix.wav absent ou antérieur à la voix / la musique : relancer mix.py')
        u = f'{out}/usage.json'
        if mt(video) and mt(u) and mt(video) < mt(u):
            self.bloque('la vidéo est antérieure au dernier rendu contrôlé : réassembler la vidéo')
        if mt(video) and mt(mix) and mt(video) < mt(mix):
            self.bloque('la vidéo est antérieure au dernier mixage : réassembler la vidéo')

    # ----------------------------------------------------------- règles vérifiables des Guidelines V1.2
    def verifier_guidelines(self, textes, voix):
        def n(t):
            return B.norm(t.replace('’', "'"))
        aff = [n(t) for t in textes]
        if not any("ce qu'il faut retenir" in t for t in aff):
            self.bloque('« Ce qu’il faut retenir. » n’est pas affiché avant le résumé (Guidelines § 5)')
        if voix and voix.get('moteur') == 'azure':
            dit = [n(x) for x in sum(voix.get('texte_vocal', {}).values(), [])]
            if not any("ce qu'il faut retenir" in t for t in dit):
                self.bloque('« Ce qu’il faut retenir. » n’est pas prononcé avant le résumé (Guidelines § 5)')
        for interdit, regle in (('culture workout', 'nom de collection ou signature'), ('abonne', 'appel à s’abonner')):
            if any(interdit in t for t in aff):
                self.bloque(f'{regle} affiché à l’écran (Guidelines § 5 : aucun logo, nom de collection, signature ni appel à s’abonner)')

    def apparitions(self, usage):
        plans = usage.get('plans', [])
        app = {}
        for x in usage['ressources']:
            r = self.by_sha.get(x['sha256'])
            if not r:
                continue
            base = os.path.basename(x['chemin'])
            pl = [f"{p['scene']} {p['t0']:.1f}–{p['t1']:.1f} s" for p in plans if p['image'] == base]
            if pl:
                app.setdefault(r['id'], []).extend(pl)
            elif x.get('t') is not None:
                app.setdefault(r['id'], []).append(f"dès {x['t']:.1f} s")
            elif x['type'] in ('police', 'carte'):
                app.setdefault(r['id'], []).append('toute la vidéo' if x['type'] == 'police' else 'cartes animées')
        self.app = app

    # ----------------------------------------------------------- sorties
    def credits(self):
        _cp = f'{self.film}/credits_complements.json'
        # clé facultative 'modifications' : {ID: texte} remplace la mention générique de modification (08/12/2026)
        MODS = json.load(open(_cp)).get('modifications', {}) if os.path.exists(_cp) else {}
        secs = []
        for titre, cats in SECTIONS:
            items = []
            for r in sorted(self.utilisees.values(), key=lambda r: (r['categorie'], r['titre'])):
                if r['categorie'] not in cats:
                    continue
                kind = 'visuel' if r['categorie'] in B.VISUELLES else r['categorie']
                items.append({
                    'id': r['id'], 'titre': r['titre'], 'auteur': r['auteur'], 'dates_auteur': r['auteur_dates'],
                    'date': r['date_oeuvre'], 'institution': r['institution'], 'source': r['url_source'],
                    'licence': r['licence'], 'licence_url': r['licence_url'], 'credit': r['credit'],
                    'modification': MODS.get(r['id'], MODIF.get(kind, '')),
                    'apparitions': getattr(self, 'app', {}).get(r['id'], []),
                })
            if titre == 'Musique':
                items.insert(0, {'id': '', 'titre': 'Musique originale', 'auteur': 'Culture Workout (composée par programme pour la vidéo)',
                                 'licence': 'Création originale', 'credit': 'Musique originale Culture Workout', 'modification': ''})
            if items:
                secs.append({'titre': titre, 'elements': items})
        # Compléments propres au film (V1.7) : précisions sur les illustrations, sources historiques. Fichier facultatif
        # <film>/credits_complements.json : {"precisions": [{titre, auteur}], "sources_historiques": [{titre, auteur, date, source}]}
        # Clés facultatives : 'titre_sources' (intitulé de la section, défaut « Sources historiques »), 'titre_video'.
        comp = f'{self.film}/credits_complements.json'
        c = {}
        if os.path.exists(comp):
            c = json.load(open(comp))
            if c.get('precisions'):
                secs.insert(1 if secs else 0, {'titre': 'Précisions sur les illustrations', 'elements': c['precisions']})
            if c.get('sources_historiques'):
                secs.append({'titre': c.get('titre_sources', 'Sources historiques'), 'elements': c['sources_historiques']})
        return {'video': self.slug, 'titre_video': c.get('titre_video', ''), 'genere_le': datetime.date.today().isoformat(), 'registre': URL_RAPPORT.format(slug=self.slug),
                'note': 'Liste générée automatiquement à partir du registre des sources. Les œuvres du domaine public '
                        'restent librement réutilisables ; les ressources sous licence CC BY restent soumises à leur licence.',
                'sections': secs}

    def rapport(self, mode, video=None, extra=None):
        reut = [r['id'] for r in self.utilisees.values() if r['premiere_video'] not in ('', self.slug)]
        nouv = [i for i in self.utilisees if i not in reut]
        statut = 'VALIDÉ' if not self.bloquants else 'BLOQUÉ'
        rep = {
            'video': self.slug, 'mode': mode, 'date': datetime.datetime.now().isoformat(timespec='seconds'), 'statut': statut,
            'fichier_video': os.path.basename(video) if video else None,
            'sha256_video': sha(video) if video and os.path.exists(video) else None,
            'nb_ressources': len(self.utilisees), 'nb_reutilisees': len(reut), 'nb_nouvelles': len(nouv),
            'ressources': sorted(self.utilisees), 'reutilisees': sorted(reut), 'nouvelles': sorted(nouv),
            'incertitudes': [b['probleme'] for b in self.bloquants], 'bloquants': self.bloquants,
            'avertissements': self.avert, 'registre': URL_REGISTRE, 'avertissement_juridique': AVERT_JURIDIQUE,
            'apparitions': getattr(self, 'app', {}),
            'presomptions': sorted(i for i, r in self.utilisees.items() if B.niveau_preuve(r) == 'présomption'),
        }
        rep.update(extra or {})
        d = f'{self.film}/controle'
        os.makedirs(d, exist_ok=True)
        json.dump(rep, open(f'{d}/rapport.json', 'w'), ensure_ascii=False, indent=1)
        json.dump(self.credits(), open(f'{d}/credits.json', 'w'), ensure_ascii=False, indent=1)
        open(f'{d}/rapport.md', 'w').write(rapport_md(rep, self.utilisees))
        return rep


def rapport_md(rep, used):
    L = [f"# Rapport de validation des droits — {rep['video']}", '',
         f"- Date : {rep['date']} ({'contrôle avant rendu' if rep['mode'] == 'avant-rendu' else 'contrôle avant export définitif'})",
         f"- **Statut : {rep['statut']}**",
         f"- Vidéo contrôlée : {rep['fichier_video'] or '—'}" + (f" (sha256 `{rep['sha256_video'][:16]}…`)" if rep['sha256_video'] else ''),
         f"- Ressources utilisées : {rep['nb_ressources']} — réutilisées depuis la bibliothèque : {rep['nb_reutilisees']} — "
         f"nouvelles ressources documentées : {rep['nb_nouvelles']}",
         f"- Incertitudes ou blocages restants : {len(rep['bloquants'])}",
         f"- Registre : {rep['registre']}", '']
    if rep['bloquants']:
        L += ['## Blocages', '']
        for b in rep['bloquants']:
            L.append(f"- {b['probleme']}")
            for a in b['alternatives']:
                L.append(f"  - piste : {a}")
        L.append('')
    if rep['avertissements']:
        L += ['## Avertissements (non bloquants)', ''] + [f'- {a}' for a in rep['avertissements']] + ['']
    if rep.get('presomptions'):
        L += ['## Présomptions (auteur non identifié, datation ancienne) — pas des preuves absolues', '']
        L += [f"- {i} {used[i]['fichier_original']} : {used[i]['justification']}" for i in rep['presomptions']] + ['']
    L += ['## Ressources (registre de la vidéo)', '', '| ID | Statut | Fichier | Auteur | Licence | Scènes | Crédit |', '|---|---|---|---|---|---|---|']
    for i in sorted(used):
        r = used[i]
        sc = ' ; '.join(rep.get('apparitions', {}).get(i, [])[:4])
        L.append(f"| {i} | {r['statut']} | {r['fichier_original']} | {r['auteur']} | {r['licence']} | {sc} | {r['credit']} |")
    L += ['', f"*{rep['avertissement_juridique']}*", '']
    return '\n'.join(L)


def run(mode, film, video=None, out=None):
    film = os.path.realpath(film)
    env = dict(os.environ, CW_FILM=film, CW_CODE=CODE)
    c = Controle(film)
    if mode == 'avant-rendu':
        out = out or f'{film}/out_inventaire'
        env['CW_OUT'] = out
        r = subprocess.run([sys.executable, f'{CODE}/render.py', 'inventaire'], env=env, capture_output=True, text=True)
        if r.returncode != 0:
            c.bloque('relevé impossible : le film ne se rend pas (' + (r.stderr.strip().splitlines() or ['erreur'])[-1] + ')')
            usage = {'ressources': [], 'textes': []}
        else:
            print(r.stdout.strip().splitlines()[-1])
            usage = json.load(open(f'{out}/inventaire.json'))
    else:
        out = out or f'{film}/out'
        up = f'{out}/usage.json'
        if not os.path.exists(up):
            c.bloque(f'relevé de rendu absent ({up}) : la vidéo doit être rendue par render.py video')
            usage = {'ressources': [], 'textes': []}
        else:
            usage = json.load(open(up))
        if not video or not os.path.exists(video):
            c.bloque(f'vidéo à contrôler introuvable : {video}')
        else:
            c.verifier_fraicheur(out, video)
    vig = f'{out}/vignette.usage.json'
    if mode == 'final':
        if os.path.exists(vig):
            v = json.load(open(vig))
            usage = {**usage, 'ressources': usage['ressources'] + v['ressources'], 'textes': usage['textes'] + v['textes']}
        else:
            c.avert.append('vignette indépendante absente (Guidelines § 7) : affiche tirée de la vidéo en attendant la validation du format')
    textes = c.verifier_usage(usage)
    voix = c.verifier_voix()
    c.verifier_musique()
    c.verifier_guidelines(usage['textes'], voix)
    if mode == 'final' and usage.get('plans'):
        # Guidelines V1.16 § 8.2 : une image, une séquence (rappel narratif déclaré dans rappels_narratifs.json)
        r = subprocess.run([sys.executable, f'{CODE}/outils/reprises_images.py', film], capture_output=True, text=True)
        for ligne in r.stdout.splitlines():
            if 'REPRISE NON DÉCLARÉE' in ligne:
                c.bloque('image reprise hors de sa séquence (Guidelines V1.16 § 8.2) : ' + ligne.split(':', 1)[1].strip())
            elif 'même source' in ligne or 'rappel narratif' in ligne:
                c.avert.append(ligne.strip())
    fp = os.path.join(film, 'film.py')
    if mode == 'final' and os.path.exists(fp) and 'from charte import' in open(fp).read():
        # Guidelines V1.16 § 10 (règle du 12/12/2026) : limites des documents hors champ ; panoramiques déclarés
        r = subprocess.run([sys.executable, f'{CODE}/outils/cadrages.py', film], capture_output=True, text=True)
        c.avert += [l.strip() for l in r.stdout.splitlines() if l.startswith("EXCEPTION DE L'ÉDITEUR")]
        if r.returncode == 1:
            lignes = r.stdout.split('défaut(s) de cadrage :', 1)[-1].splitlines()
            for ligne in lignes:
                if ' : ' in ligne and 'NON CONFORME' not in ligne:
                    c.bloque('cadrage (Guidelines V1.16 § 10, charte § 10) : ' + ligne.strip())
        elif r.returncode != 0:
            c.avert.append('contrôle des cadrages non exécuté (outils/cadrages.py) : ' + (r.stderr.strip().splitlines() or ['?'])[-1])
        # Guidelines V1.17 § 5, § 5.1 (règle du 13/12/2026) : aucun sous-titre pendant le carton d'ouverture ; fiche finale
        # apparue de haut en bas, dans l'ordre chronologique (outils/lecture_surimpressions.py)
        r = subprocess.run([sys.executable, f'{CODE}/outils/lecture_surimpressions.py', film], capture_output=True, text=True)
        titre_vu = False
        for ligne in r.stdout.splitlines():
            if 'CHEVAUCHEMENT TITRE / SOUS-TITRE' in ligne and not titre_vu:
                titre_vu = True
                c.bloque('écran titre (Guidelines V1.17 § 5) : sous-titre affiché pendant le carton d’ouverture — ' + ligne.strip())
            elif ligne.startswith('fiche «') and (' AVANT la ligne ' in ligne or 'hors de l\'ordre chronologique' in ligne
                                                  or 'avant l\'ouverture de la fiche' in ligne):
                c.bloque('fiche finale (Guidelines V1.17 § 5.1) : ' + ligne.strip())
        if r.returncode not in (0, 1):
            c.avert.append('contrôle de l’écran titre et de la fiche non exécuté (outils/lecture_surimpressions.py) : '
                           + (r.stderr.strip().splitlines() or ['?'])[-1])
        # Guidelines V1.17 § 11 (règle du 13/12/2026) : sobriété du sound design, au plus un impact orchestral justifié
        r = subprocess.run([sys.executable, f'{CODE}/outils/sobriete_sonore.py', film], capture_output=True, text=True)
        if r.returncode == 1:
            for ligne in r.stdout.splitlines():
                if ligne.startswith(('TROP D’IMPACTS', 'IMPACT NON DÉCLARÉ')):
                    c.bloque('sound design (Guidelines V1.17 § 11) : ' + ligne.strip())
        elif r.returncode != 0:
            c.avert.append('contrôle de sobriété sonore non exécuté (outils/sobriete_sonore.py) : '
                           + ((r.stdout + r.stderr).strip().splitlines() or ['?'])[-1])
    c.apparitions(usage)
    rep = c.rapport(mode, video)
    if rep['statut'] == 'VALIDÉ' and mode == 'final':
        rows = B.charger()
        for r in rows:
            if r['id'] in c.utilisees:
                v = set(filter(None, r['videos'].split(';'))) | {c.slug}
                r['videos'] = ';'.join(sorted(v))
                r['premiere_video'] = r['premiere_video'] or c.slug
        B.enregistrer(rows)
    print(f"{rep['video']} : {rep['statut']} — {rep['nb_ressources']} ressources "
          f"({rep['nb_reutilisees']} réutilisées, {rep['nb_nouvelles']} nouvelles), {len(rep['bloquants'])} blocage(s), "
          f"{len(rep['avertissements'])} avertissement(s) → {film}/controle/rapport.md")
    for b in rep['bloquants']:
        print('  BLOQUANT :', b['probleme'])
    return rep


def appli(index_html):
    """Chaque vidéo Culture Workout de l'appli doit avoir un rapport VALIDÉ correspondant au fichier publié."""
    s = open(index_html, encoding='utf-8').read()
    app_root = os.path.dirname(os.path.realpath(index_html))
    ok = True
    for url in re.findall(r"mp4:'([^']+)'", s):
        m = re.match(r'https://mattcultureworkout\.github\.io/([^/]+)/videos/([^/]+)\.mp4', url)
        root, slug = (os.path.join(os.path.dirname(app_root), m.group(1)), m.group(2)) if m else \
            (app_root, os.path.splitext(os.path.basename(url))[0])
        vid, rap = f'{root}/videos/{slug}.mp4', f'{root}/rapports/{slug}.json'
        if not os.path.exists(rap):
            print(f'BLOQUÉ  {slug} : aucun rapport de validation ({rap})'); ok = False; continue
        r = json.load(open(rap))
        if r['statut'] != 'VALIDÉ':
            print(f'BLOQUÉ  {slug} : rapport {r["statut"]}'); ok = False
        elif not os.path.exists(vid) or sha(vid) != r['sha256_video']:
            print(f'BLOQUÉ  {slug} : le fichier publié ne correspond pas à la vidéo validée'); ok = False
        else:
            print(f'VALIDÉ  {slug}')
    return ok


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] in ('-h', '--help'):
        print(__doc__); sys.exit(0)
    def opt(name):
        return a[a.index(name) + 1] if name in a else None
    if a[0] == 'appli':
        sys.exit(0 if appli(a[1]) else 1)
    rep = run(a[0], a[1], video=opt('--video'), out=opt('--out'))
    sys.exit(0 if rep['statut'] == 'VALIDÉ' else 1)
