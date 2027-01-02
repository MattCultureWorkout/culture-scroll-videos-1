"""Garde-budget Azure (synthèse vocale) : empêche toute facture imprévue due à un bug ou à une erreur d'automatisation.

Principe : AVANT chaque requête facturable, le coût est estimé prudemment, contrôlé contre les plafonds, puis RÉSERVÉ dans
un compteur persistant (dépôt privé culture-scroll-bibliotheque, branche dédiée « compteur-azure ») qui est commité et
poussé sur GitHub. Si quoi que ce soit est incertain (compteur absent, illisible, incohérent, non synchronisé, GitHub
injoignable, appel simultané, réponse incertaine d'Azure…), la requête est REFUSÉE. Aucun service supplémentaire.

  python3 garde_budget.py bilan [capsule]     état du budget (à donner à l'éditeur après chaque production)
  python3 garde_budget.py verifier            contrôle du compteur sans rien réserver

Configuration et compteur : branche « compteur-azure » (config.json, compteur.csv). Le plafond, le tarif, la période et
les autorisations exceptionnelles ne se modifient qu'avec l'accord écrit de l'éditeur (historique Git).
Variables (essais uniquement) : CW_BUDGET_REMOTE (dépôt distant du compteur), CW_BUDGET_DIR (copie locale).
"""
import csv, datetime, fcntl, hashlib, io, json, math, os, re, subprocess, sys

BRANCHE = 'compteur-azure'
COLS = ['n', 'horodatage_utc', 'capsule', 'nature', 'id_requete', 'caracteres_estimes', 'cout_estime_eur',
        'caracteres_factures', 'cout_retenu_eur', 'cumul_eur', 'note', 'hash_prec', 'hash']
NATURES = ('INIT', 'PROVISION', 'RESERVATION', 'CONFIRMATION', 'INCERTAIN')
ICI = os.path.dirname(os.path.abspath(__file__))
PORTAIL = ('https://portal.azure.com/ → Gestion des coûts + facturation → AzureSignup → Analyse des coûts → '
           'filtrer sur la ressource culture-scroll-speech')


class Refus(SystemExit):
    """Requête refusée par le garde-budget (aucun appel à Azure n'a eu lieu)."""
    def __init__(self, msg):
        super().__init__('GARDE-BUDGET — REQUÊTE REFUSÉE (aucun appel à Azure) : ' + msg)


def _git(d, *args, ok=True):
    r = subprocess.run(['git', '-C', d, *args], capture_output=True, text=True, timeout=120)
    if ok and r.returncode != 0:
        raise Refus(f'compteur indisponible (git {" ".join(args[:2])} : {(r.stderr or r.stdout).strip()[:200]})')
    return r


def _distant():
    if os.environ.get('CW_BUDGET_REMOTE'):
        return os.environ['CW_BUDGET_REMOTE']
    bib = os.environ.get('CW_BIBLIO') or os.path.join(os.path.dirname(os.path.dirname(ICI)), 'culture-scroll-bibliotheque')
    r = subprocess.run(['git', '-C', bib, 'remote', 'get-url', 'origin'], capture_output=True, text=True)
    if r.returncode != 0:
        raise Refus('dépôt privé culture-scroll-bibliotheque introuvable : compteur indisponible')
    return r.stdout.strip()


def _dossier():
    return os.environ.get('CW_BUDGET_DIR', '/home/claude/compteur-azure')


def synchroniser():
    """Copie locale du compteur identique à la branche distante, sinon Refus."""
    d = _dossier()
    if not os.path.isdir(os.path.join(d, '.git')):
        r = subprocess.run(['git', 'clone', '-q', '--single-branch', '--branch', BRANCHE, _distant(), d],
                           capture_output=True, text=True, timeout=180)
        if r.returncode != 0:
            raise Refus(f'compteur indisponible : branche « {BRANCHE} » non récupérable ({r.stderr.strip()[:160]})')
    _git(d, 'fetch', '-q', 'origin', BRANCHE)
    if _git(d, 'status', '--porcelain').stdout.strip():
        raise Refus('compteur non synchronisé : modifications locales non enregistrées')
    loc = _git(d, 'rev-parse', 'HEAD').stdout.strip()
    dist = _git(d, 'rev-parse', f'origin/{BRANCHE}').stdout.strip()
    if loc != dist:
        if _git(d, 'merge-base', '--is-ancestor', loc, dist, ok=False).returncode == 0:
            _git(d, 'merge', '-q', '--ff-only', f'origin/{BRANCHE}')
        else:
            raise Refus('compteur non synchronisé : la copie locale diverge de la branche distante')
    return d


def _hash(prec, row):
    return hashlib.sha256((prec + '|' + '|'.join(str(row[c]) for c in COLS[:-2])).encode()).hexdigest()


def charger(d):
    """Lit et vérifie configuration et compteur ; toute incohérence → Refus."""
    try:
        cfg = json.load(open(os.path.join(d, 'config.json')))
        rows = list(csv.DictReader(open(os.path.join(d, 'compteur.csv'), newline='')))
    except Exception as e:
        raise Refus(f'compteur illisible ({e})')
    for k in ('plafond_eur_ttc', 'blocage_eur_ttc', 'plafond_capsule_eur_ttc', 'tarif_usd_par_million', 'eur_par_usd_max',
              'marge_change', 'tva', 'marge_securite', 'debut', 'fin', 'max_requetes_capsule',
              'max_caracteres_requete', 'max_caracteres_capsule'):
        if k not in cfg:
            raise Refus(f'configuration incomplète : {k}')
    if not cfg['blocage_eur_ttc'] < cfg['plafond_eur_ttc']:
        raise Refus('configuration incohérente : le blocage doit être inférieur au plafond')
    prec, cumul = '0' * 64, 0.0
    if not rows or rows[0]['nature'] != 'INIT':
        raise Refus('compteur incohérent : première ligne INIT absente')
    for i, r in enumerate(rows):
        if list(r.keys()) != COLS or r['nature'] not in NATURES or r['n'] != str(i + 1):
            raise Refus(f'compteur incohérent : ligne {i + 1} mal formée')
        if r['hash_prec'] != prec or _hash(prec, r) != r['hash']:
            raise Refus(f'compteur incohérent : ligne {i + 1} modifiée ou chaînage rompu')
        try:
            cumul = round(cumul + float(r['cout_retenu_eur']), 6)
            ok = abs(cumul - float(r['cumul_eur'])) < 1e-6 and float(r['cout_retenu_eur']) >= 0
        except ValueError:
            ok = False
        if not ok:
            raise Refus(f'compteur incohérent : cumul faux ou coût négatif ligne {i + 1}')
        prec = r['hash']
    return cfg, rows


def cout(cfg, caracteres):
    """Estimation prudente TTC en euros (tarif officiel × change × marge de change × TVA × marge de sécurité)."""
    k = (cfg['tarif_usd_par_million'] / 1e6 * cfg['eur_par_usd_max'] * (1 + cfg['marge_change'])
         * (1 + cfg['tva']) * cfg['marge_securite'])
    return round(caracteres * k, 6)


MARGE_OCTETS = 1.03        # marge relative pour les écarts résiduels (décision de l'éditeur, 30/11/2026)
MARGE_PAR_TEXTE = 8        # caractères ajoutés par texte envoyé


def caracteres_factures(ssml_list):
    """Estimation prudente des caractères facturés : tout le texte et le balisage SSML sauf <speak> et <voice> (règle
    officielle), compté en octets UTF-8 (constat du 30/11/2026 : Azure facture 5 394 caractères pour 5 392 octets et
    5 264 caractères ; une lettre accentuée compte double), majoré de 3 % et de 8 caractères par texte."""
    n = 0
    for s in ssml_list:
        n += len(re.sub(r'</?speak\b[^>]*>|</?voice\b[^>]*>', '', s).encode('utf-8'))
    return math.ceil(n * MARGE_OCTETS + MARGE_PAR_TEXTE * len(ssml_list)) if ssml_list else 0


def _maintenant():
    return os.environ.get('CW_BUDGET_MAINTENANT') or datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def _ajouter(d, rows, capsule, nature, rid, car_est, cout_est, car_fact, retenu, note):
    prec = rows[-1]['hash'] if rows else '0' * 64
    cumul = round(float(rows[-1]['cumul_eur']) + retenu, 6) if rows else retenu
    r = {'n': str(len(rows) + 1), 'horodatage_utc': _maintenant(), 'capsule': capsule, 'nature': nature, 'id_requete': rid,
         'caracteres_estimes': str(car_est), 'cout_estime_eur': f'{cout_est:.6f}', 'caracteres_factures': str(car_fact),
         'cout_retenu_eur': f'{retenu:.6f}', 'cumul_eur': f'{cumul:.6f}', 'note': note.replace('\n', ' ')[:300],
         'hash_prec': prec}
    r['hash'] = _hash(prec, r)
    with open(os.path.join(d, 'compteur.csv'), 'a', newline='') as f:
        csv.DictWriter(f, COLS).writerow(r)
    rows.append(r)
    return r


def _publier(d, message):
    """Commit + push ; en cas d'échec (dont appel simultané), la ligne locale est annulée et la requête refusée."""
    _git(d, 'add', 'compteur.csv')
    _git(d, '-c', 'user.name=garde-budget', '-c', 'user.email=garde-budget@culture-scroll.invalid', 'commit', '-q', '-m', message)
    r = _git(d, 'push', '-q', 'origin', f'HEAD:{BRANCHE}', ok=False)
    if r.returncode != 0:
        _git(d, 'reset', '-q', '--hard', f'origin/{BRANCHE}')
        raise Refus('réservation non enregistrée sur GitHub (appel simultané ou réseau) : réessayer après vérification')


def _verrou(d):
    f = open(os.path.join(d, '.git', 'garde-budget.verrou'), 'w')
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        raise Refus('appel simultané en cours sur cette machine')
    return f


def cumul_periode(cfg, rows):
    """Coût retenu depuis le début de la période autorisée (01/01/2027 : une nouvelle autorisation ouvre un nouveau cumul ;
    le compteur n'est jamais remis à zéro et garde toutes les périodes). Une ligne sans horodatage valide est comptée."""
    return round(sum(float(r['cout_retenu_eur']) for r in rows
                     if not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ', r['horodatage_utc']) or r['horodatage_utc'] >= cfg['debut']), 6)


def etat(cfg, rows, capsule):
    caps = [r for r in rows if r['capsule'] == capsule]       # toutes périodes : le plafond d'une capsule couvre ses reprises
    return {'cumul': cumul_periode(cfg, rows),
            'capsule_eur': round(sum(float(r['cout_retenu_eur']) for r in caps), 6),
            'requetes': sum(1 for r in caps if r['nature'] == 'RESERVATION'),
            'caracteres': sum(int(r['caracteres_estimes']) for r in caps if r['nature'] == 'RESERVATION'),
            'factures': sum(int(r['caracteres_factures'] or 0) for r in caps if r['nature'] == 'CONFIRMATION'),
            'incertains': [r['id_requete'] for r in rows if r['nature'] == 'INCERTAIN'
                           and r['id_requete'] not in cfg.get('incertains_acquittes', [])]}


def max_caracteres_capsule(cfg, capsule):
    """Limite de caractères d'une capsule : la règle générale, sauf autorisation écrite de l'éditeur pour cette capsule."""
    return cfg.get('autorisations_caracteres_capsule', {}).get(capsule, cfg['max_caracteres_capsule'])


def reserver(capsule, ssml_list, rid):
    """Contrôle et réserve le coût d'une requête PUT ; renvoie le jeton à passer à confirmer() / incertain()."""
    d = synchroniser()
    verrou = _verrou(d)
    d = synchroniser()                       # re-synchronisation sous verrou
    cfg, rows = charger(d)
    now = _maintenant()
    if not (cfg['debut'] <= now <= cfg['fin']):
        raise Refus(f'hors de la période autorisée ({cfg["debut"]} → {cfg["fin"]}) : aucun renouvellement automatique')
    e = etat(cfg, rows, capsule)
    if e['incertains']:
        raise Refus(f'requête(s) au résultat incertain non examinée(s) par l\'éditeur : {", ".join(e["incertains"])}')
    car = caracteres_factures(ssml_list)
    est = cout(cfg, car)
    plafond_cap = cfg.get('autorisations_capsule', {}).get(capsule, cfg['plafond_capsule_eur_ttc'])
    if car <= 0:
        raise Refus('requête vide')
    if car > cfg['max_caracteres_requete']:
        raise Refus(f'{car} caractères dans une requête (maximum {cfg["max_caracteres_requete"]})')
    max_car_cap = max_caracteres_capsule(cfg, capsule)
    if e['caracteres'] + car > max_car_cap:
        raise Refus(f'capsule « {capsule} » : {e["caracteres"] + car} caractères (maximum {max_car_cap})')
    if e['requetes'] + 1 > cfg['max_requetes_capsule']:
        raise Refus(f'capsule « {capsule} » : {e["requetes"] + 1}e requête (maximum {cfg["max_requetes_capsule"]}) — '
                    'aucune régénération supplémentaire sans l\'accord de l\'éditeur')
    if e['capsule_eur'] + est > plafond_cap + 1e-9:
        raise Refus(f'capsule « {capsule} » : {e["capsule_eur"] + est:.4f} € estimés > plafond {plafond_cap:.2f} € TTC — '
                    'demander l\'autorisation de l\'éditeur')
    if e['cumul'] + est > cfg['blocage_eur_ttc'] + 1e-9:
        raise Refus(f'cumul estimé {e["cumul"] + est:.4f} € > blocage préventif {cfg["blocage_eur_ttc"]:.2f} € TTC')
    _ajouter(d, rows, capsule, 'RESERVATION', rid, car, est, '', est, f'{len(ssml_list)} texte(s)')
    _publier(d, f'Réservation {rid} ({capsule}) : {car} caractères, {est:.4f} €')
    return {'rid': rid, 'capsule': capsule, 'car': car, 'est': est, 'verrou': verrou}


def confirmer(jeton, factures):
    """Après une synthèse réussie : enregistre les caractères facturés annoncés par Azure (jamais de remboursement)."""
    d = synchroniser()
    cfg, rows = charger(d)
    reel = cout(cfg, factures)
    sup = round(max(0.0, reel - jeton['est']), 6)
    note = 'conforme' if factures <= jeton['car'] else 'ATTENTION : facturé > estimé'
    nature = 'CONFIRMATION' if factures <= jeton['car'] else 'INCERTAIN'
    _ajouter(d, rows, jeton['capsule'], nature, jeton['rid'], jeton['car'], jeton['est'], factures, sup, note)
    _publier(d, f'Confirmation {jeton["rid"]} : {factures} caractères facturés')


def incertain(jeton, raison):
    """Erreur ou réponse incertaine : la réservation reste due ; toute nouvelle requête est bloquée jusqu'à examen."""
    try:
        d = synchroniser()
        cfg, rows = charger(d)
        _ajouter(d, rows, jeton['capsule'], 'INCERTAIN', jeton['rid'], jeton['car'], jeton['est'], '', 0.0, raison)
        _publier(d, f'Incertain {jeton["rid"]} : {raison[:80]}')
    except SystemExit as e:
        print(f'ATTENTION : résultat incertain non enregistré ({e}) ; la réservation reste comptée.', file=sys.stderr)


def bilan(capsule=None, d=None):
    d = d or synchroniser()
    cfg, rows = charger(d)
    lignes = []
    if capsule:
        e = etat(cfg, rows, capsule)
        plafond_cap = cfg.get('autorisations_capsule', {}).get(capsule, cfg['plafond_capsule_eur_ttc'])
        lignes += [f'Capsule « {capsule} » : {e["requetes"]} requête(s) facturable(s), {e["caracteres"]} caractères envoyés '
                   f'(estimés), {e["factures"]} caractères facturés annoncés par Azure',
                   f'Coût estimé de la capsule : {e["capsule_eur"]:.4f} € TTC (plafond {plafond_cap:.2f} €)']
    cumul = cumul_periode(cfg, rows)
    lignes += [f'Coût cumulé estimé de la période : {cumul:.4f} € TTC — blocage préventif à {cfg["blocage_eur_ttc"]:.2f} €, '
               f'plafond {cfg["plafond_eur_ttc"]:.2f} € (période {cfg.get("periode") or cfg["debut"][:10] + " → " + cfg["fin"][:10]})',
               f'Budget restant avant blocage : {max(0, cfg["blocage_eur_ttc"] - cumul):.4f} € TTC '
               f'(avant plafond : {max(0, cfg["plafond_eur_ttc"] - cumul):.4f} €)',
               f'Historique conservé, toutes périodes : {float(rows[-1]["cumul_eur"]):.4f} € TTC ({len(rows)} lignes)',
               f'Vérifier la facturation réelle : {PORTAIL}.',
               'Les coûts Azure peuvent apparaître avec plusieurs heures (jusqu\'à 24 à 48 h) de décalage.']
    return '\n'.join(lignes)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'bilan'
    if cmd == 'bilan':
        print(bilan(sys.argv[2] if len(sys.argv) > 2 else None))
    elif cmd == 'verifier':
        d = synchroniser(); cfg, rows = charger(d); print(f'compteur cohérent : {len(rows)} ligne(s), cumul {rows[-1]["cumul_eur"]} €')
    else:
        raise SystemExit(__doc__)
