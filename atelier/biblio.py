#!/usr/bin/env python3
"""Bibliothèque centrale des ressources (images, cartes, musiques, polices, voix…).

Le registre est un fichier CSV unique : registre.csv du dépôt privé culture-scroll-bibliotheque (lisible dans un tableur,
par un auditeur ou par ChatGPT). Chaque ressource y a un identifiant, l'empreinte SHA-256
du fichier exact utilisé, ses informations juridiques, ses preuves et la liste des vidéos
qui l'utilisent.

Statuts : VÉRIFIÉ / À VÉRIFIER / EXCLU. Seul VÉRIFIÉ peut entrer dans une vidéo définitive,
et seulement si les règles de `problemes()` sont toutes satisfaites (revérifiées à chaque contrôle).

Commandes :
  biblio.py chercher <mots…>            consulter la bibliothèque AVANT toute recherche externe
  biblio.py voir <ID>
  biblio.py ajouter <fichier> champ=valeur …   (statut initial : À VÉRIFIER)
  biblio.py maj <ID> champ=valeur …
  biblio.py statut <ID> VÉRIFIÉ|À VÉRIFIER|EXCLU [motif]   (VÉRIFIÉ refusé si une règle échoue)
  biblio.py extraire <dossier_film> <ID…>     copie les fichiers dans <film>/src sous leur nom d'origine
  biblio.py verifier                    revérifie tout le registre (empreintes, preuves, règles)
  biblio.py sauvegarde [dossier]        archive ZIP complète (sauvegarde indépendante)
  biblio.py audit [dossier]             dossier ZIP pour un audit indépendant (ChatGPT, juriste…)
  biblio.py chemin <ID>                 chemin local du fichier exact (récupéré dans son magasin si besoin)

Emplacement : $CW_BIBLIO, sinon le dépôt privé culture-scroll-bibliotheque cloné à côté de ce dépôt
(…/culture-scroll-bibliotheque). Les fichiers exacts sont dans les dépôts « magasins » (voir magasins.json).
"""
import csv, datetime, hashlib, os, re, shutil, sys, unicodedata, zipfile

CODE = os.path.dirname(os.path.realpath(__file__))
DEPOT = os.path.dirname(CODE)                                   # dépôt culture-scroll-videos-1
BIB_DEDIE = os.path.join(os.path.dirname(DEPOT), 'culture-scroll-bibliotheque')
BIB = os.environ.get('CW_BIBLIO') or BIB_DEDIE
REG = os.path.join(BIB, 'registre.csv')
FICHIERS = os.path.join(BIB, 'fichiers')
PREUVES = os.path.join(BIB, 'preuves')

CHAMPS = [
    'id', 'statut', 'categorie', 'titre', 'auteur', 'auteur_dates', 'auteur_deces',
    'date_oeuvre', 'date_publication', 'institution',
    'url_source', 'url_fichier', 'fichier_original', 'fichier', 'sha256', 'derive_de',
    'base_juridique', 'justification', 'statut_oeuvre', 'licence', 'licence_url',
    'usage_commercial', 'modification', 'restrictions',
    'credit', 'attribution_video', 'preuves',
    'date_ajout', 'date_verification', 'mots_cles', 'premiere_video', 'videos', 'notes',
]
# categorie -> préfixe d'identifiant
CATEGORIES = {
    'photo': 'PHO', 'oeuvre': 'ART', 'illustration': 'ILL', 'document': 'DOC', 'film': 'FLM',
    'carte': 'MAP', 'musique': 'SON', 'police': 'FNT', 'voix': 'VOX',
}
VISUELLES = {'photo', 'oeuvre', 'illustration', 'document', 'film'}
# catégories dont le fichier peut ne pas être stocké (régénéré à l'identique depuis un paquet versionné)
REGENERABLES = {'carte', 'musique', 'police', 'voix'}

BASES = {
    'auteur_decede': "auteur mort depuis plus de 70 ans (UE)",
    'anonyme': "œuvre publiée anonymement depuis plus de 70 ans (UE), anonymat établi par une source",
    'auteur_inconnu_ancien': "PRÉSOMPTION (pas une preuve) : auteur non identifié malgré recherche, œuvre datée par une source d'une époque "
                             "telle que tout auteur possible est très probablement mort depuis plus de 70 ans",
    'acte_officiel': "acte officiel ancien",
    'donnees_publiques': "données placées dans le domaine public par leur producteur",
    'licence_libre': "licence libre autorisant l'usage commercial et la modification",
    'creation_originale': "création originale de l'atelier (aucun droit de tiers)",
    'contrat_commercial': "contrat ou offre payante autorisant l'exploitation commerciale",
    # Doctrine du 08/12/2026 (décision de l'éditeur ; DROITS.md § 3 bis) : jamais sur la seule mention
    # « No known restrictions » ; la preuve doit citer l'acte du titulaire, ressource par ressource.
    'dedicace_titulaire': "droits dédiés au public, ou réutilisation sans restriction autorisée, explicitement par le "
                          "titulaire (acte de don ou déclaration de l'institution qui le cite), sans limite territoriale",
    'oeuvre_federale_us': "œuvre d'un agent fédéral américain dans ses fonctions (17 U.S.C. § 105) ET conditions publiées "
                          "par l'agence autorisant l'usage, y compris commercial, sans limite territoriale",
}
LICENCES_OK = {
    'Domaine public', 'CC0-1.0', 'CC-BY-4.0', 'CC-BY-3.0', 'CC-BY-2.5', 'CC-BY-2.0',
    'OFL-1.1', 'MIT', 'ISC', 'Création originale', 'Contrat commercial',
}
SA_VALIDE = 'BY-SA validé par l’utilisateur'
# Dérogations nominatives de l'éditeur sur une restriction (DROITS.md § 2 ter) : ressource → seul film autorisé.
DEROGATIONS_RESTRICTION = {'PHO-0151': 'michel-ange'}
# Dérogation écrite de l'éditeur (11/12/2026, DROITS.md § 2 bis) : mention « CC-BY » explicite du musée sans numéro de
# version, admise pour ces deux seules ressources (Jan Ehnemark / Stadsmuseet i Stockholm). Ne jamais étendre.
DEROGATIONS_LICENCE = {'PHO-0122': 'CC BY (version non précisée)', 'PHO-0123': 'CC BY (version non précisée)'}
STATUTS = ('VÉRIFIÉ', 'À VÉRIFIER', 'EXCLU')

# Magasins de fichiers : le registre et les preuves restent dans un dépôt léger ; les fichiers lourds peuvent être
# répartis dans des dépôts « magasins » (≈ 900 Mo chacun, limite recommandée par GitHub : 1 Go). Un fichier
# « f2:fichiers/ART-0123.jpg » est cherché dans le magasin f2 (clone local, sinon téléchargé depuis GitHub).
MAGASINS_JSON = os.path.join(BIB, 'magasins.json')
TAILLE_MAX_MAGASIN = 900e6


def magasins():
    if os.path.exists(MAGASINS_JSON):
        import json
        return json.load(open(MAGASINS_JSON, encoding='utf-8'))
    return {}


def local_magasin(mg):
    """Clone local d'un magasin : chemin relatif au dossier du registre (dépôts clonés côte à côte), ou absolu."""
    return os.path.normpath(os.path.join(BIB, mg['local']))


def taille_magasin(mg):
    racine = local_magasin(mg)
    return sum(os.path.getsize(os.path.join(b, f)) for b, _, fs in os.walk(racine)
               if '.git' not in b.split(os.sep) for f in fs)


def verifier_magasin_courant(mg, cur, ajout=0):
    """Avant tout ajout : le magasin courant doit être un clone git local de son dépôt, et ne pas dépasser
    TAILLE_MAX_MAGASIN. Sinon arrêt, sans rien écrire (continuité du registre : les identifiants restent globaux)."""
    racine = local_magasin(mg[cur])
    if not os.path.isdir(os.path.join(racine, '.git')):
        sys.exit(f"magasin courant {cur} absent : cloner {mg[cur]['depot']} dans {racine} "
                 f"(git clone https://github.com/{mg[cur]['depot']} {racine}) ; aucun ajout fait.")
    if taille_magasin(mg[cur]) + ajout > TAILLE_MAX_MAGASIN:
        sys.exit(f"magasin courant {cur} plein (> {TAILLE_MAX_MAGASIN / 1e6:.0f} Mo) : créer le magasin suivant, "
                 "l'ajouter à magasins.json et en faire le magasin « courant » ; aucun ajout fait.")


def chemin_fichier(r, telecharger=True):
    f = r['fichier']
    if not f:
        return None
    if ':' not in f:
        return os.path.join(BIB, f)
    m, rel = f.split(':', 1)
    mg = magasins().get(m)
    if not mg:
        return os.path.join(BIB, '_magasin_inconnu_', f)
    racine = local_magasin(mg)
    loc = os.path.join(racine, rel)
    if not os.path.exists(loc) and telecharger:
        # dépôts privés : clone partiel (sans contenu), puis récupération du seul fichier demandé, via le proxy GitHub
        import subprocess
        if not os.path.isdir(os.path.join(racine, '.git')):
            subprocess.run(['git', 'clone', '-q', '--filter=blob:none', '--no-checkout',
                            f"https://github.com/{mg['depot']}", racine], check=False)
        subprocess.run(['git', '-C', racine, 'checkout', '-q', 'HEAD', '--', rel], check=False,
                       stderr=subprocess.DEVNULL)
    return loc


def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'\s+', ' ', s).strip()


def statut_norm(s):
    n = norm(s)
    for st in STATUTS:
        if norm(st) == n:
            return st
    raise SystemExit(f'statut inconnu : {s} (attendu : {", ".join(STATUTS)})')


def annee(s):
    m = re.search(r'(1[0-9]{3}|20[0-9]{2})', s or '')
    return int(m.group(1)) if m else None


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def today():
    return datetime.date.today().isoformat()


# ------------------------------------------------------------------ lecture / écriture
def charger():
    if not os.path.exists(REG):
        if os.environ.get('CW_BIBLIO'):          # nouvelle bibliothèque désignée explicitement (essais, migration)
            return []
        raise SystemExit(f'registre introuvable : {REG}\nCloner le dépôt privé MattCultureWorkout/culture-scroll-bibliotheque '
                         f'à côté de culture-scroll-videos-1 (environnement Claude : l’ajouter à ses dépôts) ou définir CW_BIBLIO.')
    with open(REG, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    casses = [r.get('id') or '?' for r in rows if None in r or None in r.values()]
    if casses:      # virgule non protégée : une valeur déborde sur une colonne voisine ou en crée une
        raise SystemExit(f"registre illisible : nombre de colonnes incorrect pour {', '.join(casses)} "
                         f"(virgule non protégée par des guillemets ?)")
    for r in rows:
        for c in CHAMPS:
            r.setdefault(c, '')
    return rows


def enregistrer(rows):
    os.makedirs(BIB, exist_ok=True)
    tmp = REG + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=CHAMPS, extrasaction='ignore')
        w.writeheader()
        for r in sorted(rows, key=lambda r: r['id']):
            w.writerow(r)
    os.replace(tmp, REG)


def index_sha(rows):
    return {r['sha256']: r for r in rows if r['sha256']}


def trouver(rows, rid):
    for r in rows:
        if r['id'] == rid:
            return r
    raise SystemExit(f'identifiant inconnu : {rid}')


def nouvel_id(rows, categorie):
    p = CATEGORIES[categorie]
    nums = [int(r['id'][4:]) for r in rows if r['id'].startswith(p + '-') and r['id'][4:].isdigit()]
    return f'{p}-{(max(nums) + 1 if nums else 1):04d}'


# ------------------------------------------------------------------ règles
def niveau_preuve(r):
    return 'présomption' if r['base_juridique'] == 'auteur_inconnu_ancien' else 'preuve documentaire'


def problemes(r, an=None):
    """Liste des raisons pour lesquelles la ressource ne peut PAS être VÉRIFIÉ. Vide = conforme."""
    an = an or datetime.date.today().year
    lim = an - 71          # dernière année de décès ou de publication admise (vie + 70 ans, au 1er janvier)
    p = []
    cat, lic, base = r['categorie'], r['licence'], r['base_juridique']
    if cat not in CATEGORIES:
        p.append(f'catégorie inconnue « {cat} »')
    for c in ('titre', 'auteur', 'licence', 'base_juridique', 'date_verification'):
        if not r[c].strip():
            p.append(f'champ obligatoire vide : {c}')
    if base and base not in BASES:
        p.append(f'base juridique inconnue « {base} »')
    # fichier et empreinte
    if not r['sha256']:
        p.append('empreinte SHA-256 manquante')
    if r['fichier']:
        fp = chemin_fichier(r)
        if not os.path.exists(fp):
            p.append(f'fichier absent de la bibliothèque : {r["fichier"]}')
        elif sha256(fp) != r['sha256']:
            p.append('le fichier stocké ne correspond plus à son empreinte')
    elif cat not in REGENERABLES:
        p.append('fichier original non conservé dans la bibliothèque')
    # licence
    toks = set(lic.upper().replace('-', ' ').split())
    sa_ok = 'SA' in toks and SA_VALIDE in r['notes'] and not toks & {'NC', 'ND'}
    if toks & {'NC', 'NONCOMMERCIAL'}:
        p.append('licence non commerciale (NC) exclue')
    if toks & {'ND', 'NODERIVS'}:
        p.append('licence sans modification (ND) exclue')
    if 'SA' in toks and not sa_ok:
        p.append('licence BY-SA exclue sauf validation explicite de l’utilisateur')
    if lic and lic not in LICENCES_OK and DEROGATIONS_LICENCE.get(r['id']) != lic and not toks & {'NC', 'ND', 'SA', 'NONCOMMERCIAL', 'NODERIVS'}:
        p.append(f'licence non admise « {lic} »')
    st = norm(r['statut_oeuvre'])
    if re.search(r'\b(usa|etats-unis|united states)\b', st) and not re.search(r'\b(ue|france|europe|eu)\b', st):
        p.append('« domaine public aux États-Unis » ne suffit pas : statut en France / UE non établi')
    if lic == 'Domaine public':
        if base == 'auteur_decede':
            d = annee(r['auteur_deces'])
            if not d:
                p.append('année de décès de l’auteur inconnue')
            elif d > lim:
                p.append(f'auteur mort en {d} : protégé dans l’UE jusqu’au 31/12/{d + 70}')
        elif base == 'auteur_inconnu_ancien':
            # Présomption, jamais une preuve absolue. Marge prudente : un auteur d'au moins 15 ans à la date de l'œuvre
            # et vivant jusqu'à 120 ans serait mort au plus tard 105 ans après → œuvre au plus tard en (année − 176).
            d = annee(r['date_oeuvre']) or annee(r['date_publication'])
            if not d:
                p.append('auteur inconnu : date de l’œuvre ou de première publication non établie')
            elif d > an - 176:
                p.append(f'auteur inconnu et œuvre de {d} : un auteur encore protégé est possible '
                         f'(identifier l’auteur ou prouver une publication anonyme)')
            if not r['justification'].strip():
                p.append('justification de la datation manquante')
        elif base == 'anonyme':
            if not r['justification'].strip():
                p.append('anonymat non justifié : l’absence de nom dans un livre ne prouve pas qu’une œuvre est anonyme')
            d = annee(r['date_publication'])
            if not d:
                p.append('date de publication inconnue (œuvre anonyme)')
            elif d > lim:
                p.append(f'œuvre anonyme publiée en {d} : protégée jusqu’au 31/12/{d + 70}')
            if annee(r['auteur_deces']) and annee(r['auteur_deces']) > lim:
                p.append('auteur identifié mort depuis moins de 70 ans')
        elif base == 'acte_officiel':
            d = annee(r['date_oeuvre'])
            if not d or d > lim:
                p.append('acte officiel : date absente ou trop récente')
        elif base in ('dedicace_titulaire', 'oeuvre_federale_us'):
            if not r['justification'].strip():
                p.append('acte du titulaire ou conditions de l’agence non cités (justification vide)')
            if not any(x.strip().startswith('doctrine__') for x in r['preuves'].split(';')):
                p.append('preuve de l’acte du titulaire ou des conditions de l’agence manquante (preuves/doctrine__*)')
        elif base not in ('donnees_publiques',):
            p.append('domaine public sans base juridique adaptée')
    if lic.startswith('CC-BY'):
        if not r['licence_url']:
            p.append('lien vers le texte de la licence manquant')
        if not r['credit']:
            p.append('attribution obligatoire (CC BY) : crédit manquant')
    # conditions d'exploitation
    if norm(r['usage_commercial']) != 'oui':
        p.append('usage commercial non établi')
    if norm(r['modification']) != 'oui':
        p.append('modification (recadrage, teinte, animation) non autorisée ou non établie')
    derog = DEROGATIONS_RESTRICTION.get(r['id'])
    if r['restrictions'].strip() and norm(r['restrictions']) not in ('aucune', 'non') and not (derog and r['videos'].strip() == derog):
        p.append(f'restriction : {r["restrictions"]}')
    # crédits, sources, preuves
    if cat in VISUELLES and not r['credit'].strip():
        p.append('crédit manquant')
    if base not in ('creation_originale',) and not r['url_source'].strip():
        p.append('URL de la source originale manquante')
    pr = [x.strip() for x in r['preuves'].split(';') if x.strip()]
    if not pr:
        p.append('aucune preuve documentaire')
    for x in pr:
        fp = os.path.join(PREUVES, x)
        if not os.path.exists(fp) or os.path.getsize(fp) == 0:
            p.append(f'preuve introuvable : {x}')
    return p


# ------------------------------------------------------------------ commandes
def cmd_chercher(args):
    rows = charger()
    mots = [norm(a) for a in args]
    n = 0
    for r in rows:
        blob = norm(' '.join(r[c] for c in ('id', 'titre', 'auteur', 'mots_cles', 'fichier_original', 'date_oeuvre', 'institution')))
        if all(m in blob for m in mots):
            n += 1
            print(f"{r['id']:9s} {r['statut']:11s} {r['fichier_original'][:34]:34s} {r['auteur'][:32]:32s} {r['titre'][:60]}")
    print(f'— {n} ressource(s)')


def cmd_voir(args):
    r = trouver(charger(), args[0])
    for c in CHAMPS:
        if r[c]:
            print(f'{c:18s} {r[c]}')
    pb = problemes(r)
    print('règles             ' + ('conformes' if not pb else 'NON CONFORMES : ' + ' | '.join(pb)))


def kv(args):
    d = {}
    for a in args:
        k, _, v = a.partition('=')
        if k not in CHAMPS:
            raise SystemExit(f'champ inconnu : {k}')
        d[k] = v
    return d


def cmd_ajouter(args, quiet=False):
    rows = charger()
    src, d = args[0], kv(args[1:])
    cat = d.get('categorie', '')
    if cat not in CATEGORIES:
        raise SystemExit(f'categorie=… obligatoire parmi {", ".join(CATEGORIES)}')
    h = sha256(src)
    dejà = index_sha(rows).get(h)
    if dejà:
        if not quiet:
            print(f'déjà dans la bibliothèque : {dejà["id"]} ({dejà["statut"]})')
        return dejà['id']
    rid = nouvel_id(rows, cat)
    r = {c: '' for c in CHAMPS}
    r.update(d)
    r.update(id=rid, sha256=h, statut='À VÉRIFIER', date_ajout=d.get('date_ajout') or today())
    r['fichier_original'] = r['fichier_original'] or os.path.basename(src)
    if d.get('fichier', None) != '':
        ext = os.path.splitext(src)[1].lower()
        mg = magasins()
        cur = mg.get('courant')
        if cur:                                   # magasin courant (dépôt de fichiers séparé)
            verifier_magasin_courant(mg, cur, os.path.getsize(src))
            dst = os.path.join(local_magasin(mg[cur]), 'fichiers', rid + ext)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            r['fichier'] = f'{cur}:fichiers/{rid}{ext}'
        else:
            os.makedirs(FICHIERS, exist_ok=True)
            shutil.copy2(src, os.path.join(FICHIERS, rid + ext))
            r['fichier'] = f'fichiers/{rid}{ext}'
    rows.append(r)
    enregistrer(rows)
    if not quiet:
        print(f'ajouté : {rid} (À VÉRIFIER)')
    return rid


def cmd_maj(args):
    rows = charger()
    r = trouver(rows, args[0])
    d = kv(args[1:])
    if 'statut' in d:
        raise SystemExit('utiliser « biblio.py statut » pour changer le statut')
    r.update(d)
    if r['statut'] == 'VÉRIFIÉ' and problemes(r):
        r['statut'] = 'À VÉRIFIER'
        print('statut repassé à À VÉRIFIER : ' + ' | '.join(problemes(r)))
    enregistrer(rows)


def cmd_statut(args):
    rows = charger()
    r = trouver(rows, args[0])
    st = statut_norm(args[1])
    if st == 'VÉRIFIÉ':
        pb = problemes(dict(r, date_verification=today()))
        if pb:
            raise SystemExit('VÉRIFIÉ refusé : ' + ' | '.join(pb))
        r['date_verification'] = today()
    r['statut'] = st
    if len(args) > 2:
        r['notes'] = (r['notes'] + ' | ' if r['notes'] else '') + f'{today()} {st} : ' + ' '.join(args[2:])
    enregistrer(rows)
    print(f'{r["id"]} → {st}')


def cmd_extraire(args):
    film, ids = args[0], args[1:]
    rows = charger()
    os.makedirs(os.path.join(film, 'src'), exist_ok=True)
    for rid in ids:
        r = trouver(rows, rid)
        if r['statut'] != 'VÉRIFIÉ':
            print(f'attention : {rid} est {r["statut"]} — il bloquera le contrôle avant export')
        if not r['fichier']:
            raise SystemExit(f'{rid} : pas de fichier stocké')
        dst = os.path.join(film, 'src', r['fichier_original'])
        shutil.copy2(chemin_fichier(r), dst)
        print(f'{rid} → {dst}')


def cmd_verifier(args):
    rows = charger()
    bad = 0
    for r in rows:
        pb = problemes(r)
        if r['statut'] == 'VÉRIFIÉ' and pb:
            bad += 1
            print(f"{r['id']} VÉRIFIÉ mais non conforme : {' | '.join(pb)}")
    shas = [r['sha256'] for r in rows if r['sha256']]
    dup = {s for s in shas if shas.count(s) > 1}
    for s in dup:
        bad += 1
        print('empreinte en double :', ', '.join(r['id'] for r in rows if r['sha256'] == s))
    mg = magasins()
    for k, v in mg.items():
        if k != 'courant' and os.path.isdir(local_magasin(v)):
            taille = sum(os.path.getsize(os.path.join(b, f)) for b, _, fs in os.walk(local_magasin(v))
                         if '.git' not in b.split(os.sep) for f in fs)
            print(f"magasin {k} ({v['depot']}) : {taille / 1e6:.0f} Mo" + ('  → PLEIN : créer le magasin suivant' if taille > TAILLE_MAX_MAGASIN else ''))
    c = {st: sum(r['statut'] == st for r in rows) for st in STATUTS}
    print(f"{len(rows)} ressources — " + ', '.join(f'{k} {v}' for k, v in c.items()) + f" — {bad} anomalie(s)")
    return bad


def _zip(dossier, nom, avec_fichiers=True, extra=None):
    os.makedirs(dossier, exist_ok=True)
    out = os.path.join(dossier, nom)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for base, dirs, files in os.walk(BIB):
            dirs[:] = [d for d in dirs if d != '.git']
            for f in files:
                p = os.path.join(base, f)
                rel = 'bibliotheque/' + os.path.relpath(p, BIB)
                if not avec_fichiers and rel.startswith('bibliotheque/fichiers/'):
                    continue
                z.write(p, rel)
        if avec_fichiers:                         # fichiers rangés dans les magasins : même place dans l'archive
            for r in charger():
                if r['fichier'] and ':' in r['fichier']:
                    p = chemin_fichier(r)
                    if not os.path.exists(p):
                        raise SystemExit(f"{r['id']} : fichier introuvable ({r['fichier']}) — archive incomplète")
                    z.write(p, 'bibliotheque/' + r['fichier'].split(':', 1)[1])
        for arc, txt in (extra or {}).items():
            z.writestr(arc, txt)
    return out


def cmd_migrer(args):
    """biblio.py migrer <dossier_nouveau_registre> <dossier_magasin> <depot_magasin> [nom=f1]
    Déplace le registre et les preuves vers le dépôt dédié, et les fichiers vers un dépôt magasin."""
    import json
    dest, mag, depot = args[0], args[1], args[2]
    nom = args[3] if len(args) > 3 else 'f1'
    rows = charger()
    os.makedirs(os.path.join(mag, 'fichiers'), exist_ok=True)
    for r in rows:
        if r['fichier'] and ':' not in r['fichier']:
            shutil.copy2(os.path.join(BIB, r['fichier']), os.path.join(mag, r['fichier']))
            r['fichier'] = f"{nom}:{r['fichier']}"
    os.makedirs(dest, exist_ok=True)
    shutil.copytree(PREUVES, os.path.join(dest, 'preuves'), dirs_exist_ok=True)
    json.dump({'courant': nom, nom: {'depot': depot,
                                     'local': os.path.relpath(os.path.abspath(mag), os.path.abspath(dest))}},
              open(os.path.join(dest, 'magasins.json'), 'w'), ensure_ascii=False, indent=1)
    with open(os.path.join(dest, 'registre.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=CHAMPS, extrasaction='ignore'); w.writeheader()
        for r in sorted(rows, key=lambda r: r['id']):
            w.writerow(r)
    print(f'registre et preuves → {dest} ; fichiers → {mag} (magasin {nom} = {depot}). '
          f'Ensuite : CW_BIBLIO={dest} python3 biblio.py verifier')


def cmd_chemin(args):
    r = trouver(charger(), args[0])
    p = chemin_fichier(r)
    if not p or not os.path.exists(p):
        raise SystemExit(f"{r['id']} : fichier introuvable ({r['fichier'] or 'non stocké'})")
    print(p)


def cmd_sauvegarde(args):
    out = _zip(args[0] if args else '/tmp', f'bibliotheque_sauvegarde_{today()}.zip')
    print(out, f'{os.path.getsize(out) / 1e6:.1f} Mo')


AUDIT_LISEZMOI = """# Audit indépendant de la bibliothèque de ressources Culture Scroll

Contenu : `bibliotheque/registre.csv` (une ligne par ressource), `bibliotheque/fichiers/` (fichiers exacts,
nommés par identifiant ; l'empreinte SHA-256 de chacun figure dans le registre), `bibliotheque/preuves/`
(notices, pages de titre, légendes, pages de licence), `rapports/` (rapport de validation de chaque vidéo).

Questions à examiner pour chaque ligne au statut VÉRIFIÉ :
1. L'œuvre est-elle dans le domaine public en France et dans l'UE (auteur mort depuis plus de 70 ans,
   ou œuvre anonyme publiée depuis plus de 70 ans), ou sous CC0 / CC BY ?
2. La reproduction utilisée crée-t-elle des droits propres (photographie d'objet en 3D, gravure d'interprétation, restauration…) ?
   Pour une œuvre sans nom d'auteur : l'anonymat est-il prouvé, ou la datation exclut-elle tout auteur encore protégé ?
3. Une restriction institutionnelle ou nationale s'applique-t-elle (ex. code italien des biens culturels) ?
4. L'attribution, le droit moral (nom de l'auteur, respect de l'œuvre) et le droit à l'image sont-ils respectés ?
5. Les preuves fournies soutiennent-elles réellement l'affirmation du registre ?

Signaler toute ligne douteuse avec son identifiant. Ce dossier ne constitue pas une certification juridique.
"""


def cmd_audit(args):
    dossier = args[0] if args else '/tmp'
    extra = {'LISEZMOI_AUDIT.md': AUDIT_LISEZMOI}
    rap = os.path.join(DEPOT, 'rapports')
    if os.path.isdir(rap):
        for f in os.listdir(rap):
            extra[f'rapports/{f}'] = open(os.path.join(rap, f), encoding='utf-8').read()
    out = _zip(dossier, f'audit_bibliotheque_{today()}.zip', extra=extra)
    print(out, f'{os.path.getsize(out) / 1e6:.1f} Mo')


if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help', 'aide'):
        print(__doc__)
        sys.exit(0)
    cmd = sys.argv[1]
    fn = globals().get('cmd_' + cmd)
    if not fn:
        raise SystemExit(f'commande inconnue : {cmd}\n{__doc__}')
    r = fn(sys.argv[2:])
    sys.exit(1 if cmd == 'verifier' and r else 0)
