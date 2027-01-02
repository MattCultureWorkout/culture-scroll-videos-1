"""Tests du garde-budget Azure SANS AUCUNE REQUÊTE PAYANTE : Azure est simulé (urllib remplacé, tout accès réseau réel
interdit) et le compteur GitHub est simulé par un dépôt Git local.   python3 outils/test_budget.py   (≈ 20 s)"""
import io, json, os, shutil, subprocess, sys, tempfile, wave, zipfile, urllib.request
ATELIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ATELIER)
T = tempfile.mkdtemp(prefix='cw_test_budget_')
os.environ.update(CW_FILM=f'{T}/film/essai', CW_BUDGET_REMOTE=f'{T}/distant.git', CW_BUDGET_DIR=f'{T}/local',
                  AZURE_SPEECH_ENDPOINT='https://francecentral.api.cognitive.microsoft.com', AZURE_SPEECH_TIER='S0',
                  CW_BUDGET_MAINTENANT='2026-12-05T12:00:00Z')
os.makedirs(os.environ['CW_FILM'], exist_ok=True)
import garde_budget as GB
import voice_azure as VA

RES = []
def check(nom, cond, detail=''):
    RES.append(cond); print(('OK    ' if cond else 'ÉCHEC ') + nom + (f' — {detail}' if detail and not cond else ''), flush=True)

CFG = {'plafond_eur_ttc': 10.0, 'blocage_eur_ttc': 7.0, 'plafond_capsule_eur_ttc': 0.30, 'tarif_usd_par_million': 15.0,
       'eur_par_usd_max': 1.0, 'marge_change': 0.10, 'tva': 0.20, 'marge_securite': 2.0,
       'debut': '2026-11-30T00:00:00Z', 'fin': '2026-12-29T23:59:59Z', 'max_requetes_capsule': 4,
       'max_caracteres_requete': 8000, 'max_caracteres_capsule': 16000, 'autorisations_capsule': {}, 'incertains_acquittes': []}

def git(d, *a):
    return subprocess.run(['git', '-C', d, *a], capture_output=True, text=True, check=True)

def nouveau_compteur(cfg=CFG, depart=0.02):
    """Dépôt distant simulé (branche compteur-azure) avec config + ligne INIT ; copie locale effacée."""
    for p in (f'{T}/distant.git', f'{T}/local', f'{T}/init', f'{T}/local2'):
        shutil.rmtree(p, ignore_errors=True)
    subprocess.run(['git', 'init', '-q', '--bare', f'{T}/distant.git'], check=True)
    d = f'{T}/init'; os.makedirs(d); git(d, 'init', '-q', '-b', GB.BRANCHE)
    json.dump(cfg, open(f'{d}/config.json', 'w'), indent=1)
    open(f'{d}/compteur.csv', 'w').write(','.join(GB.COLS) + '\n')
    GB._ajouter(d, [], 'avant-garde-budget', 'INIT', '-', 0, 0.0, '', depart, 'consommation constatée')
    git(d, 'add', '.'); git(d, '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '-m', 'init')
    git(d, 'push', '-q', f'{T}/distant.git', f'HEAD:{GB.BRANCHE}')

# ---------------------------------------------------------------- Azure simulé (aucun accès réseau réel possible)
APPELS = []
MODE = {'put': 'ok', 'statut': 'Succeeded', 'factures': None}
def wav_bytes():
    b = io.BytesIO()
    with wave.open(b, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(VA.SR); w.writeframes(b'\x00\x01' * 2400)
    return b.getvalue()
class Rep:
    def __init__(self, data): self.data = data
    def read(self): return self.data
    def __enter__(self): return self
    def __exit__(self, *a): return False
def faux_urlopen(req, timeout=None):
    url = req.full_url if hasattr(req, 'full_url') else req
    meth = req.get_method() if hasattr(req, 'get_method') else 'GET'
    if not url.startswith('https://francecentral.api.cognitive.microsoft.com') and 'resultat-simule' not in url:
        raise AssertionError(f'accès réseau inattendu : {url}')
    APPELS.append(meth)
    if meth == 'PUT':
        if MODE['put'] == 'erreur':
            raise urllib.error.URLError('délai dépassé (simulé)')
        if MODE['put'] == '429':
            raise urllib.error.HTTPError(url, 429, 'Too Many Requests', {}, io.BytesIO(b''))
        MODE['n'] = len(json.loads(req.data)['inputs'])
        return Rep(b'{}')
    if meth == 'DELETE':
        return Rep(b'')
    if 'resultat-simule' in url:
        z = io.BytesIO()
        with zipfile.ZipFile(z, 'w') as zf:
            for i in range(1, MODE['n'] + 1):
                zf.writestr(f'{i:04d}.wav', wav_bytes()); zf.writestr(f'{i:04d}.word.json', '[]')
        return Rep(z.getvalue())
    st = {'status': MODE['statut'], 'outputs': {'result': 'https://francecentral.api.cognitive.microsoft.com/resultat-simule'}}
    if MODE['factures'] is not None:
        st['properties'] = {'billingDetails': {'neuralCharacters': MODE['factures']}}
    return Rep(json.dumps(st).encode())
urllib.request.urlopen = faux_urlopen
VA.time.sleep = lambda s: None

def synth(phrases, **mode):
    MODE.update({'put': 'ok', 'statut': 'Succeeded', 'factures': None}); MODE.update(mode)
    APPELS.clear()
    try:
        VA.synthese_lot(VA.config(), phrases, {})
        return 'ok'
    except GB.Refus as e:
        return 'refus: ' + str(e)
    except SystemExit as e:
        return 'arret: ' + str(e)

def compteur():
    d = f'{T}/verif'; shutil.rmtree(d, ignore_errors=True)
    subprocess.run(['git', 'clone', '-q', '--branch', GB.BRANCHE, f'{T}/distant.git', d], check=True)
    return GB.charger(d)

PH = ['Jules César franchit le Rubicon en quarante-neuf avant notre ère.'] * 3

# 1. requête normale
nouveau_compteur()
r = synth(PH)
cfg, rows = compteur()
check('requête normale : réservée sur GitHub AVANT l’appel, puis confirmée', r == 'ok' and [x['nature'] for x in rows] == ['INIT', 'RESERVATION', 'CONFIRMATION'], r)
car = GB.caracteres_factures([VA.ssml(p, {}) for p in PH])
check('décompte officiel : SSML sans <speak> ni <voice>, estimation prudente ×2, change, TVA',
      int(rows[1]['caracteres_estimes']) == car and abs(float(rows[1]['cout_estime_eur']) - car * 15e-6 * 1.1 * 1.2 * 2) < 1e-6)
check('un seul PUT (requête facturable)', APPELS.count('PUT') == 1, str(APPELS))
check('bilan : requêtes, caractères, coût capsule, cumul, restant, chemin du portail, décalage',
      all(k in GB.bilan('essai', d=f'{T}/verif') for k in ('requête', 'caractères', 'Coût estimé de la capsule', 'cumulé', 'restant', 'AzureSignup', 'culture-scroll-speech', 'décalage')))

# 2. facturation annoncée supérieure à l'estimation → incertain, blocage
nouveau_compteur()
r = synth(PH, factures=99999)
r2 = synth(PH)
check('facturation Azure > estimation : signalée INCERTAIN, requêtes suivantes bloquées', r == 'ok' and r2.startswith('refus') and 'incertain' in r2, r2)

# 3. dépassement par capsule (0,30 €)
nouveau_compteur(dict(CFG, max_caracteres_requete=20000, max_caracteres_capsule=40000))
grosse = ['x' * 3000] * 3                                      # ≈ 9 000 caractères ≈ 0,36 € estimés
r = synth(grosse)
check('dépassement du plafond par capsule (0,30 €) : refus avant tout appel', r.startswith('refus') and 'plafond 0.30' in r and not APPELS, r)
nouveau_compteur(dict(CFG, max_caracteres_requete=20000, max_caracteres_capsule=40000, autorisations_capsule={'essai': 0.60}))
check('autorisation écrite de l’éditeur pour une capsule : acceptée', synth(grosse) == 'ok')

# 4. dépassement global (blocage à 7 €)
nouveau_compteur(depart=6.99)
r = synth(PH)
check('dépassement global : blocage préventif à 7 € avant tout appel', r.startswith('refus') and 'blocage préventif' in r and not APPELS, r)

# 5. limites par production
nouveau_compteur(dict(CFG, plafond_capsule_eur_ttc=5.0))
res = [synth(['Phrase courte.']) for _ in range(5)]
check('nombre de requêtes par capsule limité (4) : la 5e est refusée, aucune régénération en boucle', res[:4] == ['ok'] * 4 and res[4].startswith('refus') and 'requête' in res[4], res[4])
nouveau_compteur(dict(CFG, plafond_capsule_eur_ttc=5.0))
check('caractères par requête limités (8 000)', synth(['y' * 9000]).startswith('refus'))
nouveau_compteur(dict(CFG, plafond_capsule_eur_ttc=5.0))
synth(['y' * 7600]); r = synth(['y' * 7600]); r3 = synth(['y' * 900])   # marge d'estimation (octets × 1,03 + 8)
check('caractères par capsule limités (16 000)', r == 'ok' and r3.startswith('refus') and 'caractères' in r3, r3)

# 6. erreurs et réponses incertaines
nouveau_compteur()
r = synth(PH, put='erreur'); n_put = APPELS.count('PUT')
cfg, rows = compteur()
check('erreur réseau sur la requête facturable : arrêt, aucune nouvelle tentative, réservation conservée',
      r.startswith('arret') and n_put == 1 and rows[-1]['nature'] == 'INCERTAIN' and float(rows[-1]['cumul_eur']) > 0.02, r)
check('après une réponse incertaine : toute requête bloquée jusqu’à examen par l’éditeur', synth(PH).startswith('refus'))
nouveau_compteur()
r = synth(PH, put='429')
check('réponse 429 sur la requête facturable : pas de nouvelle tentative, arrêt', r.startswith('arret') and APPELS.count('PUT') == 1, r)
nouveau_compteur()
r = synth(PH, statut='Failed')
check('synthèse « Failed » : arrêt, réservation conservée, blocage', r.startswith('arret') and synth(PH).startswith('refus'), r)

# 7. compteur indisponible, incohérent, non synchronisé
nouveau_compteur(); shutil.rmtree(f'{T}/distant.git')
r = synth(PH)
check('compteur indisponible (GitHub injoignable) : refus, aucun appel', r.startswith('refus') and 'indisponible' in r and not APPELS, r)
nouveau_compteur(); shutil.rmtree(f'{T}/local', ignore_errors=True)
d = f'{T}/edit'; shutil.rmtree(d, ignore_errors=True)
subprocess.run(['git', 'clone', '-q', '--branch', GB.BRANCHE, f'{T}/distant.git', d], check=True)
s = open(f'{d}/compteur.csv').read().replace(',0.020000,', ',0.000000,'); open(f'{d}/compteur.csv', 'w').write(s)
git(d, '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '-am', 'remise à zéro'); git(d, 'push', '-q', 'origin', f'HEAD:{GB.BRANCHE}')
r = synth(PH)
check('compteur incohérent (remise à zéro manuelle) : refus', r.startswith('refus') and 'incohérent' in r and not APPELS, r)
nouveau_compteur(); synth(PH)
open(f'{T}/local/compteur.csv', 'a').write('ligne parasite\n')
r = synth(PH)
check('compteur non synchronisé (modification locale non enregistrée) : refus', r.startswith('refus') and 'non synchronisé' in r and not APPELS, r)
nouveau_compteur(); synth(PH)
git(f'{T}/local', '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '--allow-empty', '-m', 'divergence')
r = synth(PH)
check('compteur non synchronisé (copie locale divergente) : refus', r.startswith('refus') and 'diverge' in r and not APPELS, r)
nouveau_compteur(dict(CFG, blocage_eur_ttc=12.0))
check('configuration incohérente (blocage ≥ plafond) : refus', synth(PH).startswith('refus'))

# 8. période (aucun renouvellement automatique)
nouveau_compteur(); os.environ['CW_BUDGET_MAINTENANT'] = '2026-12-30T00:00:01Z'
r = synth(PH); os.environ['CW_BUDGET_MAINTENANT'] = '2026-12-05T12:00:00Z'
check('après la période de 30 jours : refus (aucun renouvellement automatique)', r.startswith('refus') and 'période' in r, r)

# 8 bis. nouvelle période autorisée (01/01/2027) : cumul propre à la période, historique intact
JANV = dict(CFG, debut='2026-12-31T23:00:00Z', fin='2027-01-31T22:59:59Z')
def en(t, f=lambda: synth(PH)):
    os.environ['CW_BUDGET_MAINTENANT'] = t
    try: return f()
    finally: os.environ['CW_BUDGET_MAINTENANT'] = '2026-12-05T12:00:00Z'
nouveau_compteur(JANV, depart=6.99)                       # dépense de décembre : ne compte pas dans janvier
r = en('2027-01-01T10:00:00Z'); cfg, rows = compteur(); c = GB.cumul_periode(cfg, rows)
check('nouvelle période : décembre ne compte pas, historique conservé dans le compteur',
      r == 'ok' and 0 < c < 0.05 and abs(float(rows[-1]['cumul_eur']) - 6.99 - c) < 1e-6 and len(rows) == 3, r)
nouveau_compteur(JANV)
check('bornes à l’heure de Paris : refus avant le 1er janvier 0 h et après le 31 janvier 23 h 59',
      en('2026-12-31T22:59:59Z').startswith('refus') and en('2027-01-31T23:00:00Z').startswith('refus') and en('2026-12-31T23:00:01Z') == 'ok')
os.environ['CW_BUDGET_MAINTENANT'] = '2027-01-02T10:00:00Z'; nouveau_compteur(JANV, depart=6.99); r = synth(PH)
os.environ['CW_BUDGET_MAINTENANT'] = '2026-12-05T12:00:00Z'
check('dépense de la nouvelle période : blocage à 7 € toujours actif', r.startswith('refus') and 'blocage préventif' in r and not APPELS, r)

# 9. appels simultanés
nouveau_compteur()
f = open(f'{T}/verrou-test', 'w'); GB.synchroniser()
import fcntl; vf = open(f'{T}/local/.git/garde-budget.verrou', 'w'); fcntl.flock(vf, fcntl.LOCK_EX)
r = synth(PH); fcntl.flock(vf, fcntl.LOCK_UN)
check('appel simultané sur la même machine : refus', r.startswith('refus') and 'simultané' in r and not APPELS, r)
nouveau_compteur()
d2 = f'{T}/local2'
subprocess.run(['git', 'clone', '-q', '--branch', GB.BRANCHE, f'{T}/distant.git', d2], check=True)
synth(PH)                                               # session A réserve et pousse
os.environ['CW_BUDGET_DIR'] = d2                         # session B avec une copie restée en arrière
cfg2, rows2 = GB.charger(d2)
GB._ajouter(d2, rows2, 'essai', 'RESERVATION', 'B', 10, 0.001, '', 0.001, 'simulé')
try:
    GB._publier(d2, 'réservation concurrente'); conc = 'acceptée'
except GB.Refus as e:
    conc = str(e)
os.environ['CW_BUDGET_DIR'] = f'{T}/local'
cfg, rows = compteur()
check('appels simultanés depuis deux sessions : la seconde réservation est refusée et annulée', 'simultané' in conc and len(rows) == 3, conc)

# 10. aucune requête facturable sans réservation
VA._JETON = None
try:
    VA.appel('PUT', 'https://francecentral.api.cognitive.microsoft.com/texttospeech/batchsyntheses/x', {}); hors = 'parti'
except SystemExit as e:
    hors = str(e)
check('requête facturable sans réservation du garde-budget : refusée', 'aucune réservation' in hors, hors)

shutil.rmtree(T, ignore_errors=True)
print(f'\n{sum(RES)}/{len(RES)} tests réussis — aucune requête n’a été envoyée à Azure (accès réseau simulé)')
sys.exit(0 if all(RES) else 1)
