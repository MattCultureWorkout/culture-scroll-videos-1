#!/usr/bin/env python3
"""Bibliothèque centrale des ressources (images, cartes, musiques, polices, voix…).

Le registre est un fichier CSV unique : bibliotheque/registre.csv (lisible dans un tableur,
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
"""
import csv, datetime, hashlib, os, re, shutil, sys, unicodedata, zipfile

CODE = os.path.dirname(os.path.realpath(__file__))
BIB = os.environ.get('CW_BIBLIO', os.path.join(os.path.dirname(CODE), 'bibliotheque'))
REG = os.path.join(BIB, 'registre.csv')
FICHIERS = os.path.join(BIB, 'fichiers')
PREUVES = os.path.join(BIB, 'preuves')

CHAMPS = [
    'id', 'statut', 'categorie', 'titre', 'auteur', 'auteur_dates', 'auteur_deces',
    'date_oeuvre', 'date_publication', 'institution',
    'url_source', 'url_fichier', 'fichier_original', 'fichier', 'sha256', 'derive_de',
    'base_juridique', 'statut_oeuvre', 'licence', 'licence_url',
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
    'anonyme': "œuvre anonyme ou collective publiée depuis plus de 70 ans (UE)",
    'acte_officiel': "acte officiel ancien",
    'donnees_publiques': "données placées dans le domaine public par leur producteur",
    'licence_libre': "licence libre autorisant l'usage commercial et la modification",
    'creation_originale': "création originale de l'atelier (aucun droit de tiers)",
    'contrat_commercial': "contrat ou offre payante autorisant l'exploitation commerciale",
}
LICENCES_OK = {
    'Domaine public', 'CC0-1.0', 'CC-BY-4.0', 'CC-BY-3.0', 'CC-BY-2.5', 'CC-BY-2.0',
    'OFL-1.1', 'MIT', 'ISC', 'Création originale', 'Contrat commercial',
}
SA_VALIDE = 'BY-SA validé par l’utilisateur'
STATUTS = ('VÉRIFIÉ', 'À VÉRIFIER', 'EXCLU')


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
        return []
    with open(REG, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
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
        fp = os.path.join(BIB, r['fichier'])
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
    if lic and lic not in LICENCES_OK and not toks & {'NC', 'ND', 'SA', 'NONCOMMERCIAL', 'NODERIVS'}:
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
        elif base == 'anonyme':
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
    if r['restrictions'].strip() and norm(r['restrictions']) not in ('aucune', 'non'):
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
        shutil.copy2(os.path.join(BIB, r['fichier']), dst)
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
    c = {st: sum(r['statut'] == st for r in rows) for st in STATUTS}
    print(f"{len(rows)} ressources — " + ', '.join(f'{k} {v}' for k, v in c.items()) + f" — {bad} anomalie(s)")
    return bad


def _zip(dossier, nom, avec_fichiers=True, extra=None):
    os.makedirs(dossier, exist_ok=True)
    out = os.path.join(dossier, nom)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for base, _, files in os.walk(BIB):
            for f in files:
                p = os.path.join(base, f)
                rel = os.path.relpath(p, os.path.dirname(BIB))
                if not avec_fichiers and '/fichiers/' in '/' + rel:
                    continue
                z.write(p, rel)
        for arc, txt in (extra or {}).items():
            z.writestr(arc, txt)
    return out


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
2. La reproduction utilisée crée-t-elle des droits propres (photographie d'objet en 3D, restauration, etc.) ?
3. Une restriction institutionnelle ou nationale s'applique-t-elle (ex. code italien des biens culturels) ?
4. L'attribution, le droit moral (nom de l'auteur, respect de l'œuvre) et le droit à l'image sont-ils respectés ?
5. Les preuves fournies soutiennent-elles réellement l'affirmation du registre ?

Signaler toute ligne douteuse avec son identifiant. Ce dossier ne constitue pas une certification juridique.
"""


def cmd_audit(args):
    dossier = args[0] if args else '/tmp'
    extra = {'LISEZMOI_AUDIT.md': AUDIT_LISEZMOI}
    rap = os.path.join(os.path.dirname(BIB), 'rapports')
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
