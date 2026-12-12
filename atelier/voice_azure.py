"""Voix off : Microsoft Azure AI Speech, voix fr-FR-VivienneMultilingualNeural (voix de référence de la collection),
offre payante Standard S0, débit, ton et volume par défaut — avec minutage mot à mot.

Usage : python3 voice_azure.py            synthèse de toutes les scènes du film ($CW_FILM)
        python3 voice_azure.py --test     vérifie la configuration avec une phrase courte (sans film)
        python3 voice_azure.py --echantillon <fichier.wav> "<texte>"   court échantillon à faire écouter (sans film)
        python3 voice_azure.py --texte    affiche seulement le script vocal (aucun appel à Azure)

Configuration conservée entre les sessions, sans clé dans le dépôt ni dans la conversation (voir ATELIER.md) :
  - secret réseau de l'environnement Claude : hôte exact francecentral.api.cognitive.microsoft.com (point de terminaison
    régional de la ressource culture-scroll-speech), en-tête « Ocp-Apim-Subscription-Key » sans préfixe → le proxy
    ajoute la clé à ce seul hôte ; la session ne la voit jamais ;
  - variables d'environnement (non secrètes) : AZURE_SPEECH_ENDPOINT=https://francecentral.api.cognitive.microsoft.com
    et AZURE_SPEECH_TIER=S0 ;
  - accès réseau : autoriser *.blob.core.windows.net (téléchargement des résultats, lien signé sans clé).
(Repli pour un essai local : AZURE_SPEECH_KEY dans l'environnement ; jamais dans un fichier du dépôt.)

Guidelines V1.2 § 6 : le texte envoyé à la synthèse ne contient aucun chiffre arabe ou romain. Le script vocal est
dérivé du texte affiché (SPOKEN_AZURE puis conversion automatique des nombres) ; toute phrase où il reste un chiffre
est refusée. Le débit est naturel (pas d'accélération). Sorties : vo/<scène>.wav, vo/timing.json, vo/meta.json.
"""
import datetime, hashlib, html, io, json, os, re, sys, time, urllib.request, urllib.error, uuid, wave, zipfile
import numpy as np

WORK = os.environ.get('CW_FILM', '/home/claude/work')
sys.path.insert(0, WORK)
VOICE = 'fr-FR-VivienneMultilingualNeural'    # choisie par l'éditeur le 29/11/2026 ; débit, ton, volume par défaut
DESCRIPTEUR = f'azure-tts:{VOICE}:S0'          # son empreinte identifie la ressource VOX au registre
SR = 24000
GAP_SENT = 0.28
API = '2024-04-01'

# ------------------------------------------------------------------ script vocal (nombres en toutes lettres)
ROMAIN = re.compile(r'^(M{0,3})(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$')


def romain(s):
    if not s or not ROMAIN.match(s):
        return None
    v, tot = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}, 0
    for i, ch in enumerate(s):
        tot += -v[ch] if i + 1 < len(s) and v[s[i + 1]] > v[ch] else v[ch]
    return tot


def lettres(n, ordinal=False):
    from num2words import num2words
    return num2words(n, lang='fr', to='ordinal' if ordinal else 'cardinal')


def mot_vocal(w, prev=''):
    """Un mot affiché → sa forme prononcée (nombres et chiffres romains en toutes lettres)."""
    pre, core, post = re.match(r'^([«“(]*)(.*?)([»”),.;:!?…]*)$', w).groups()
    if re.fullmatch(r'\d+(er|re|ère|e|ème)', core):                     # 1er, 2e, 19e
        n = int(re.match(r'\d+', core).group())
        core = 'premier' if n == 1 and core.endswith('er') else 'première' if n == 1 else lettres(n, True)
    elif re.fullmatch(r'\d+', core):
        core = lettres(int(core))
    elif re.fullmatch(r'\d+[-–]\d+', core):                             # 1769-1821
        a, b = re.split(r'[-–]', core)
        core = f'{lettres(int(a))} – {lettres(int(b))}'
    elif re.fullmatch(r'\d+[,.]\d+', core):
        a, b = re.split(r'[,.]', core)
        core = f'{lettres(int(a))} virgule {lettres(int(b))}'
    elif core == '%':
        core = 'pour cent'
    else:
        r = re.fullmatch(r'([IVXLCDM]+)(er|re|e|ème)?', core)
        # un seul caractère romain suivi d'un suffixe : seulement I, V, X (« Le », « Ce », « De » sont des mots)
        if r and romain(r.group(1)) and (len(r.group(1)) > 1 or not r.group(2) or r.group(1) in 'IVX'):
            n = romain(r.group(1))
            if r.group(2) in ('er', 're') and n == 1:
                core = 'premier' if r.group(2) == 'er' else 'première'     # Napoléon Ier
            elif r.group(2):
                core = lettres(n, True)                                    # XIXe → dix-neuvième
            elif prev[:1].isupper() and n > 1:
                core = lettres(n)                                          # Louis XVI → Louis seize
    return pre + core + post


# Dictionnaire permanent de prononciation de la collection (Guidelines § 6) : atelier/prononciation.json.
# Appliqué au seul texte vocal, jamais à l'affichage ; les remplacements gardent le même nombre de mots (minutage).
_DICO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prononciation.json'), encoding='utf-8'))
PRONONCIATION_COMMUNE = _DICO['remplacements']
LEXIQUE_COMMUN = {**_DICO['phonemes'], **_DICO.get('liaisons', {})}   # liaisons : expressions de plusieurs mots (V2 inflation)


def montants(words):
    """Montants et grands nombres affichés selon l'usage français (Inflation, 05/12/2026) : « 1 000 € », « 112,20 € ».
    Les mots sont séparés par des espaces (fines insécables comprises) : l'affichage garde un mot par élément, la voix
    reçoit la forme prononcée (« mille euros », « cent douze euros et vingt centimes »). Renvoie {indice: texte vocal}."""
    sp = lambda w: re.match(r'^([«“(]*)(.*?)([»”),.;:!?…]*)$', w).groups()
    force, i = {}, 0
    while i < len(words):
        pre, core, post = sp(words[i])
        j = i + 1
        if re.fullmatch(r'\d{1,3}', core) and not post:                # 1 000 ; 12 500 000
            while j < len(words) and re.fullmatch(r'\d{3}', sp(words[j])[1]) and not sp(words[j - 1])[2]:
                j += 1
        if j > i + 1:
            n = int(''.join(sp(w)[1] for w in words[i:j]))
            force[i] = pre + lettres(n) + sp(words[j - 1])[2]
            for k in range(i + 1, j):
                force[k] = ''
        else:
            n = None
        num = n if n is not None else (int(core) if re.fullmatch(r'\d+', core) else None)
        dec = re.fullmatch(r'(\d+),(\d{2})', core) if n is None else None
        if j < len(words) and sp(words[j])[1] == '€' and (num is not None or dec):
            p2, _, q2 = sp(words[j])
            if dec:
                e, c = int(dec.group(1)), int(dec.group(2))
                force[i] = pre + lettres(e)
                force[j] = p2 + ('euro' if e == 1 else 'euros') + (f' et {lettres(c)} centime' + ('s' if c > 1 else '') if c else '') + q2
            else:
                force[j] = p2 + ('euro' if num in (0, 1) else 'euros') + q2
            j += 1
        i = j
    return force


def texte_vocal(disp, spoken_map):
    """Renvoie (texte vocal, [(début, fin) de chaque mot affiché dans le texte vocal] ou None)."""
    s = disp
    for a, b in {**PRONONCIATION_COMMUNE, **spoken_map}.items():
        s = s.replace(a, b)
    words = s.split()
    force = montants(words)
    parts, seps, spans, pos, prev = [], [], [], 0, ''
    for i, w in enumerate(words):
        v = force[i] if i in force else mot_vocal(w, prev)
        regne = i not in force and v != w and _numero_de_regne(w, prev)
        prev = w
        if not v:                      # groupe de milliers déjà prononcé avec le mot précédent
            spans.append((max(pos - 1, 0), max(pos - 1, 0)))
            continue
        if parts:
            seps.append('-' if regne else ' ')
        parts.append(v)
        spans.append((pos, pos + len(v)))
        pos += len(v) + 1
    # Noms de règne (règle permanente du 11/12/2026, Garibaldi) : le numéro est rattaché au nom par un trait d'union
    # (« Napoléon-trois », « Victor-Emmanuel-deux », « Louis-seize ») ; l'affichage garde « Napoléon III ». Le trait
    # d'union remplace l'espace : les positions, donc le minutage mot à mot, sont inchangées.
    vocal = parts[0] if parts else ''
    for sep, x in zip(seps, parts[1:]):
        vocal += sep + x
    # avec des remplacements manuels, le nombre de mots peut changer : correspondance mot à mot impossible
    return vocal, (spans if len(words) == len(disp.split()) else None)


def _numero_de_regne(w, prev):
    """Numéro de règne cardinal (II, III, XVI…) placé juste après un nom propre sans ponctuation : « Napoléon III »."""
    core = re.match(r'^[«“(]*(.*?)[»”),.;:!?…]*$', w).group(1)
    if not re.fullmatch(r'[IVXLCDM]+', core) or not romain(core) or romain(core) < 2:
        return False
    return prev[:1].isupper() and not re.search(r'[»”),.;:!?…]$', prev)


def chiffres_restants(t):
    return re.findall(r'\d+|\b[IVXLCDM]{2,}\b|\b[IVX]+(?:er|e|ème)\b', t)


# ------------------------------------------------------------------ Azure (synthèse par lots, REST)
def config():
    ep = os.environ.get('AZURE_SPEECH_ENDPOINT', '').rstrip('/')
    if not ep:
        raise SystemExit('AZURE_SPEECH_ENDPOINT manquant (variable de l’environnement Claude, voir ATELIER.md)')
    from urllib.parse import urlparse
    host = urlparse(ep).hostname or ''
    if urlparse(ep).scheme != 'https' or not (host.endswith('.api.cognitive.microsoft.com') or host.endswith('.cognitiveservices.azure.com')):
        raise SystemExit(f'AZURE_SPEECH_ENDPOINT inattendu : {ep} (attendu : https://francecentral.api.cognitive.microsoft.com)')
    if os.environ.get('AZURE_SPEECH_KEY'):
        print('ATTENTION : AZURE_SPEECH_KEY est défini dans l’environnement ; la clé doit rester dans le secret réseau.')
    if os.environ.get('AZURE_SPEECH_TIER') != 'S0':
        raise SystemExit('AZURE_SPEECH_TIER doit valoir S0 : seule l’offre payante autorise l’usage commercial de la voix')
    return ep


_JETON = None   # réservation du garde-budget en cours : seule une requête PUT réservée peut partir


def appel(method, url, body=None, with_key=True):
    if method == 'PUT':                      # seule requête facturable : réservée, jamais répétée
        if _JETON is None:
            raise SystemExit('Requête facturable refusée : aucune réservation du garde-budget')
        return _appel_unique(method, url, body, with_key)
    h = {'Content-Type': 'application/json'}
    k = os.environ.get('AZURE_SPEECH_KEY')
    if with_key and k:                       # repli local ; normalement la clé est ajoutée par le proxy (secret réseau)
        h['Ocp-Apim-Subscription-Key'] = k
    data = json.dumps(body).encode() if body is not None else None
    for essai in range(6):
        req = urllib.request.Request(url, data=data, headers=h, method=method)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and essai < 5:            # respecter les quotas : attente croissante
                time.sleep(int(e.headers.get('Retry-After') or 2 ** (essai + 1)))
                continue
            msg = e.read().decode(errors='replace')[:500]
            if e.code in (401, 403):
                raise SystemExit(f'Azure refuse l’accès ({e.code}) : vérifier le secret réseau (hôte, en-tête) — {msg}')
            raise SystemExit(f'Azure : erreur {e.code} — {msg}')


def _appel_unique(method, url, body, with_key):
    """Requête facturable : un seul essai ; toute erreur est une réponse incertaine (aucune nouvelle tentative)."""
    h = {'Content-Type': 'application/json'}
    k = os.environ.get('AZURE_SPEECH_KEY')
    if with_key and k:
        h['Ocp-Apim-Subscription-Key'] = k
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=h, method=method)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def ssml(text, lexique):
    t = html.escape(text, quote=False)
    # casse indifférente (« En augmentant » en début de phrase), texte d'origine conservé ; expressions longues d'abord
    for w, ipa in sorted(lexique.items(), key=lambda kv: -len(kv[0])):
        t = re.sub(rf'(?<![\w>])\b{re.escape(w)}\b(?![^<]*</phoneme>)', lambda m, ipa=ipa: f'<phoneme alphabet="ipa" ph="{html.escape(ipa)}">{m.group(0)}</phoneme>', t, flags=re.I)
    return (f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="fr-FR">'
            f'<voice name="{VOICE}"><lang xml:lang="fr-FR">{t}</lang></voice></speak>')   # voix multilingue : français imposé


def synthese_lot(ep, phrases, lexique):
    """Une requête pour toutes les phrases ; renvoie [(audio float32, [(texte, début_s, fin_s)])]."""
    global _JETON
    import garde_budget as GB
    capsule = os.path.basename(os.environ['CW_FILM'].rstrip('/')) if os.environ.get('CW_FILM') else 'essais-hors-capsule'
    sid = f'cw-{os.path.basename(WORK)}-{uuid.uuid4().hex[:10]}'
    url = f'{ep}/texttospeech/batchsyntheses/{sid}?api-version={API}'
    textes = [ssml(p, lexique) for p in phrases]
    _JETON = GB.reserver(capsule, textes, sid)          # refus = aucun appel ; sinon coût réservé et poussé sur GitHub
    try:
        appel('PUT', url, {'description': f'Culture Scroll — {os.path.basename(WORK)}', 'inputKind': 'SSML',
                           'inputs': [{'content': t} for t in textes],
                           'properties': {'outputFormat': 'riff-24khz-16bit-mono-pcm', 'wordBoundaryEnabled': True,
                                          'sentenceBoundaryEnabled': False, 'concatenateResult': False,
                                          'decompressOutputFiles': False, 'timeToLiveInHours': 24}})
        st = {}
        for _ in range(240):
            st = json.loads(appel('GET', url))
            if st['status'] in ('Succeeded', 'Failed'):
                break
            time.sleep(5)
    except BaseException as e:                          # erreur, délai, coupure : réponse incertaine → arrêt
        GB.incertain(_JETON, f'{type(e).__name__} : {e}')
        _JETON = None
        raise SystemExit(f'Azure : réponse incertaine ({type(e).__name__}) — arrêt ; la réservation reste comptée')
    if st.get('status') != 'Succeeded':
        GB.incertain(_JETON, f'statut {st.get("status")}')
        _JETON = None
        raise SystemExit(f'Azure : synthèse {st.get("status")} — arrêt ; la réservation reste comptée — {json.dumps(st)[:300]}')
    fact = (st.get('properties') or {}).get('billingDetails') or {}
    GB.confirmer(_JETON, int(fact.get('neuralCharacters', _JETON['car'])) if fact else _JETON['car'])
    _JETON = None
    print(GB.bilan(capsule))
    z = zipfile.ZipFile(io.BytesIO(appel('GET', st['outputs']['result'], with_key=False)))
    out = []
    for i in range(1, len(phrases) + 1):
        with wave.open(io.BytesIO(z.read(f'{i:04d}.wav'))) as w:
            assert w.getframerate() == SR
            pcm = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        wb = json.loads(z.read(f'{i:04d}.word.json'))
        out.append((pcm, [(b['Text'], b['AudioOffset'] / 1000, (b['AudioOffset'] + b['Duration']) / 1000) for b in wb]))
    appel('DELETE', url)
    return out


def word_times(disp, vocal, spans, bounds, dur):
    """Associe les limites de mots d'Azure (texte + temps) aux mots affichés (sous-titres)."""
    dwords = disp.split()
    if spans is None:            # remplacements manuels : répartition proportionnelle entre première et dernière limite
        L0 = bounds[0][1] if bounds else 0.0
        L1 = bounds[-1][2] if bounds else dur
        tot = sum(len(w) for w in dwords) or 1
        out, acc = [], 0
        for w in dwords:
            s = L0 + (L1 - L0) * acc / tot; acc += len(w)
            out.append((s, L0 + (L1 - L0) * acc / tot))
        return out
    placed, pos, low = [], 0, vocal.lower()
    for txt, s, e in bounds:                  # retrouve chaque mot prononcé, dans l'ordre, dans le texte vocal
        i = low.find(txt.lower(), pos)
        if i < 0:
            continue
        placed.append((i, i + len(txt), s, e)); pos = i + len(txt)
    out, last = [], 0.0
    for a, b in spans:
        hit = [(s, e) for i, j, s, e in placed if i < b and j > a]
        if hit:
            last = max(e for _, e in hit); out.append((min(s for s, _ in hit), last))
        else:
            out.append((last, last))
    return out


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def preparer(script):
    SPOKEN = getattr(script, 'SPOKEN_AZURE', {})
    lots, erreurs = [], []
    for name, sents in script.SCENES:
        for si, disp in enumerate(sents):
            v, spans = texte_vocal(disp, SPOKEN)
            for x, y in getattr(script, 'RACCORDS_AZURE', {}).items():   # même longueur : minutage mot à mot conservé
                if len(x) == len(y):
                    v = v.replace(x, y)
            reste = chiffres_restants(v)
            if reste:
                erreurs.append(f'{name} §{si} : {reste} dans « {v} » → compléter SPOKEN_AZURE')
            lots.append((name, si, disp, v, spans))
    return lots, erreurs


def echantillon(chemin, texte):
    """Court échantillon de vérification : un wav + son relevé (aucun film concerné)."""
    v, spans = texte_vocal(texte, {})
    if chiffres_restants(v):
        raise SystemExit(f'chiffres restants : {chiffres_restants(v)}')
    (a, b), = synthese_lot(config(), [v], {})
    with wave.open(chemin, 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    json.dump({'moteur': 'azure', 'voix': VOICE, 'offre': 'S0', 'texte_vocal': v, 'mots': b,
               'date': datetime.datetime.now().isoformat(timespec='seconds'),
               'sha256_voix': hashlib.sha256(DESCRIPTEUR.encode()).hexdigest(), 'sha256_fichier': sha(chemin)},
              open(chemin + '.json', 'w'), ensure_ascii=False, indent=1)
    print(f'{chemin} : {len(a) / SR:.2f} s, {len(b)} mots minutés')


def synthese_repartie(ep, lots, lexique):
    """Une seule requête si possible ; sinon répartition par scènes entières en requêtes ≤ max_caracteres_requete.
    Tout le lot est contrôlé avant la première requête (caractères, nombre de requêtes, plafond de la capsule,
    blocage) : aucune synthèse partielle ne part si l'ensemble ne peut pas aboutir dans le cadre du garde-budget."""
    import garde_budget as GB
    capsule = os.path.basename(os.environ['CW_FILM'].rstrip('/')) if os.environ.get('CW_FILM') else 'essais-hors-capsule'
    d = GB.synchroniser(); cfg, rows = GB.charger(d)
    lim = cfg['max_caracteres_requete']
    car = lambda g: GB.caracteres_factures([ssml(l[3], lexique) for l in g])
    blocs = []
    for l in lots:                                   # scènes entières, dans l'ordre
        if blocs and blocs[-1][0][0] == l[0]:
            blocs[-1].append(l)
        else:
            blocs.append([l])
    groupes, cur = [], []
    for b in blocs:
        if cur and car(cur + b) > lim:
            groupes.append(cur); cur = []
        cur = cur + b
    groupes.append(cur)
    e = GB.etat(cfg, rows, capsule)
    total = sum(car(g) for g in groupes); est = sum(GB.cout(cfg, car(g)) for g in groupes)
    plafond_cap = cfg.get('autorisations_capsule', {}).get(capsule, cfg['plafond_capsule_eur_ttc'])
    pb = [f'requête de {car(g)} caractères > {lim}' for g in groupes if car(g) > lim]
    if e['caracteres'] + total > GB.max_caracteres_capsule(cfg, capsule):
        pb.append(f'{e["caracteres"] + total} caractères pour la capsule > {GB.max_caracteres_capsule(cfg, capsule)}')
    if e['requetes'] + len(groupes) > cfg['max_requetes_capsule']:
        pb.append(f'{e["requetes"] + len(groupes)} requêtes pour la capsule > {cfg["max_requetes_capsule"]}')
    if e['capsule_eur'] + est > plafond_cap + 1e-9:
        pb.append(f'{e["capsule_eur"] + est:.4f} € estimés > plafond {plafond_cap:.2f} € TTC')
    if e['cumul'] + est > cfg['blocage_eur_ttc'] + 1e-9:
        pb.append(f'cumul estimé {e["cumul"] + est:.4f} € > blocage {cfg["blocage_eur_ttc"]:.2f} €')
    if pb:
        raise SystemExit('Synthèse refusée avant tout appel : ' + ' ; '.join(pb))
    print(f'Synthèse en {len(groupes)} requête(s) : ' + ', '.join(f'{car(g)} car.' for g in groupes) + f' — {est:.4f} € estimés')
    res = []
    for g in groupes:
        res += synthese_lot(ep, [l[3] for l in g], lexique)
    return res


def main():
    if '--echantillon' in sys.argv:
        i = sys.argv.index('--echantillon')
        return echantillon(sys.argv[i + 1], sys.argv[i + 2])
    if '--test' in sys.argv:                 # indépendant de tout film : aucun script.py n'est lu
        ep = config()
        (a, b), = synthese_lot(ep, ['Bonjour, ceci est un essai de la voix Vivienne.'], {})
        if not len(a) or not b:
            raise SystemExit(f'Azure : réponse incomplète ({len(a) / SR:.2f} s, {len(b)} mots minutés)')
        print(f'OK : {VOICE}, offre S0, {len(a) / SR:.2f} s, {len(b)} mots minutés ({ep})')
        return
    import script
    lots, erreurs = preparer(script)
    if '--texte' in sys.argv:
        for name, si, disp, v, _ in lots:
            print(f'{name:12s} {v}')
    if erreurs:
        raise SystemExit('Script vocal refusé (Guidelines § 6 : aucun chiffre dans le texte de synthèse) :\n  ' + '\n  '.join(erreurs))
    if '--texte' in sys.argv:
        return
    if '--partiel' in sys.argv or '--partiel-estimer' in sys.argv:
        return partiel(script, lots, estimer='--partiel-estimer' in sys.argv)
    ep = config()
    LEX = {**LEXIQUE_COMMUN, **getattr(script, 'LEXIQUE_AZURE', {})}
    res = synthese_repartie(ep, lots, LEX)
    os.makedirs(f'{WORK}/vo', exist_ok=True)
    out, vocal_txt = {}, {}
    for name, sents in script.SCENES:
        pieces, words, t = [], [], 0.0
        for (n, si, disp, v, spans), (audio, bounds) in zip(lots, res):
            if n != name:
                continue
            vocal_txt.setdefault(name, []).append(v)
            a_abs = np.abs(audio); nz = np.where(a_abs > 0.02 * a_abs.max())[0]
            lead = max(0, nz[0] - int(0.03 * SR)); tail = min(len(audio), nz[-1] + int(0.08 * SR))
            audio = audio[lead:tail]
            for w, (s0, s1) in zip(disp.split(), word_times(disp, v, spans, bounds, len(audio) / SR)):
                words.append({'w': w, 's': round(t + s0 - lead / SR, 3), 'e': round(t + s1 - lead / SR, 3), 'sent': si})
            pieces.append(audio); t += len(audio) / SR
            if si < len(sents) - 1:
                gap = GAP_SENT + (0.45 if disp.endswith('?') else 0.15 if disp.endswith(':') else 0)
                pieces.append(np.zeros(int(gap * SR), np.float32)); t += gap
        full = np.concatenate(pieces)
        full = full / max(1e-6, np.abs(full).max()) * 0.89
        with wave.open(f'{WORK}/vo/{name}.wav', 'wb') as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
            wf.writeframes((full * 32767).astype(np.int16).tobytes())
        out[name] = {'dur': round(len(full) / SR, 3), 'words': words}
        print(f'{name:12s} {len(full) / SR:6.2f}s')
    json.dump(out, open(f'{WORK}/vo/timing.json', 'w'), ensure_ascii=False, indent=1)
    meta = {'moteur': 'azure', 'voix': VOICE, 'offre': 'S0', 'point_d_acces': ep, 'debit': 'naturel', 'lexique': LEX,
            'date': datetime.datetime.now().isoformat(timespec='seconds'),
            'sha256_voix': hashlib.sha256(DESCRIPTEUR.encode()).hexdigest(),
            'texte_vocal': vocal_txt,
            'fichiers': {f'{n}.wav': sha(f'{WORK}/vo/{n}.wav') for n, _ in script.SCENES}}
    json.dump(meta, open(f'{WORK}/vo/meta.json', 'w'), ensure_ascii=False, indent=1)
    print('TOTAL', round(sum(v['dur'] for v in out.values()), 2))


GAP_EXTRA = lambda disp: GAP_SENT + (0.45 if disp.endswith('?') else 0.15 if disp.endswith(':') else 0)


def _lire_wav(p):
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16)


def _decouper(audio16, n, gaps=None):
    """Découpe une scène en n phrases : les silences insérés entre les phrases sont des suites de zéros exacts (≥ 0,25 s).
    gaps : longueur exacte (échantillons) de chaque silence inséré ; les zéros en excès appartiennent à la phrase.
    Une scène d'une seule phrase n'est pas découpée (un silence exact peut exister à l'intérieur, Garibaldi 11/12/2026)."""
    if n == 1:
        return [(0, len(audio16))]
    z = audio16 == 0
    runs, i = [], 0
    while i < len(z):
        if z[i]:
            j = i
            while j < len(z) and z[j]:
                j += 1
            if j - i >= int(0.25 * SR):
                runs.append((i, j))
            i = j
        else:
            i += 1
    if len(runs) != n - 1:
        raise SystemExit(f'découpage impossible : {len(runs) + 1} morceaux pour {n} phrases')
    if gaps:
        runs = [(j - g, j) for (i, j), g in zip(runs, gaps)]
    bornes = [0] + [x for r in runs for x in r] + [len(audio16)]
    pieces = [(bornes[k], bornes[k + 1]) for k in range(0, len(bornes), 2)]
    if len(pieces) != n:
        raise SystemExit(f'découpage impossible : {len(pieces)} morceaux pour {n} phrases')
    return pieces


def partiel(script, lots, estimer=False):
    """Synthèse partielle : seules les phrases dont le SSML a changé sont envoyées à Azure (une requête, garde-budget) ;
    les autres sont reprises à l'identique dans la voix précédente (vo_precedente/, défaut : vo/). Chaque phrase étant
    synthétisée isolément depuis l'origine, la continuité est celle d'une synthèse complète (mêmes silences entre phrases).
    Les phrases nouvelles sont alignées en niveau (RMS) sur les phrases conservées de la même scène."""
    import garde_budget as GB
    src = os.environ.get('CW_VOIX_PRECEDENTE', f'{WORK}/vo')
    old_meta = json.load(open(f'{src}/meta.json')); old_tim = json.load(open(f'{src}/timing.json'))
    LEX = {**LEXIQUE_COMMUN, **getattr(script, 'LEXIQUE_AZURE', {})}
    LEX_OLD = old_meta.get('lexique', {})
    banque = {}                                   # (scène, ssml) -> (audio float32, mots relatifs)
    for name, vtexts in old_meta['texte_vocal'].items():
        a16 = _lire_wav(f'{src}/{name}.wav')
        pieces = _decouper(a16, len(vtexts), [int(GAP_EXTRA(v) * SR) for v in vtexts[:-1]])
        for si, ((p0, p1), v) in enumerate(zip(pieces, vtexts)):
            ws = [dict(w) for w in old_tim[name]['words'] if w['sent'] == si]
            for w in ws:
                w['s'] = round(w['s'] - p0 / SR, 3); w['e'] = round(w['e'] - p0 / SR, 3)
            banque[(name, ssml(v, LEX_OLD))] = (a16[p0:p1].astype(np.float32) / 32768, ws)
    a_faire = [l for l in lots if (l[0], ssml(l[3], LEX)) not in banque]
    textes = [ssml(l[3], LEX) for l in a_faire]
    car = GB.caracteres_factures(textes)
    d = GB.synchroniser(); cfg, rows = GB.charger(d)
    capsule = os.path.basename(WORK.rstrip('/'))
    e = GB.etat(cfg, rows, capsule)
    print(f'{len(lots) - len(a_faire)} phrases reprises à l’identique, {len(a_faire)} à synthétiser :')
    for l, t in zip(a_faire, textes):
        print(f'  [{l[0]} §{l[1]}] {t[t.index("<lang"):][:150]}')
    est = GB.cout(cfg, car)
    print(f'Requête : {car} caractères facturables estimés, coût estimé {est:.4f} € TTC')
    print(f'Capsule « {capsule} » après la requête : {e["requetes"] + 1} requête(s) / {cfg["max_requetes_capsule"]}, '
          f'{e["caracteres"] + car} caractères / {cfg["max_caracteres_capsule"]}, {e["capsule_eur"] + est:.4f} € / '
          f'{cfg.get("autorisations_capsule", {}).get(capsule, cfg["plafond_capsule_eur_ttc"]):.2f} € ; '
          f'cumul {e["cumul"] + est:.4f} € (blocage à {cfg["blocage_eur_ttc"]:.2f} €)')
    if e['incertains']:
        print(f'GARDE-BUDGET BLOQUÉ : requête(s) incertaine(s) à examiner par l’éditeur : {", ".join(e["incertains"])}')
    if estimer:
        return
    res = synthese_lot(config(), [l[3] for l in a_faire], LEX) if a_faire else []
    nouveaux = {(l[0], l[1]): r for l, r in zip(a_faire, res)}
    out, vocal_txt, regen = {}, {}, []
    for name, sents in script.SCENES:
        lots_sc = [l for l in lots if l[0] == name]
        ref = [banque[(name, ssml(l[3], LEX))][0] for l in lots_sc if (name, ssml(l[3], LEX)) in banque]
        ref_rms = float(np.median([np.sqrt((x[np.abs(x) > 0.02] ** 2).mean()) for x in ref])) if ref else None
        pieces, words, t = [], [], 0.0
        for (n, si, disp, v, spans) in lots_sc:
            vocal_txt.setdefault(name, []).append(v)
            cle = (name, ssml(v, LEX))
            if cle in banque:
                audio, ws = banque[cle]
                for w, dw in zip(ws, disp.split()):
                    words.append({'w': dw, 's': round(t + w['s'], 3), 'e': round(t + w['e'], 3), 'sent': si})
            else:
                audio, bounds = nouveaux[(name, si)]
                a_abs = np.abs(audio); nz = np.where(a_abs > 0.02 * a_abs.max())[0]
                lead = max(0, nz[0] - int(0.03 * SR)); tail = min(len(audio), nz[-1] + int(0.08 * SR))
                audio = audio[lead:tail]
                if ref_rms:
                    audio = audio * (ref_rms / np.sqrt((audio[np.abs(audio) > 0.02 * a_abs.max()] ** 2).mean()))
                    audio = audio * min(1.0, 0.97 / max(1e-6, np.abs(audio).max()))     # jamais d'écrêtage (crête ≤ 0,97)
                else:
                    audio = audio / max(1e-6, np.abs(audio).max()) * 0.89
                for w, (s0, s1) in zip(disp.split(), word_times(disp, v, spans, bounds, len(audio) / SR)):
                    words.append({'w': w, 's': round(t + s0 - lead / SR, 3), 'e': round(t + s1 - lead / SR, 3), 'sent': si})
                regen.append(f'{name} §{si}')
            pieces.append(audio); t += len(audio) / SR
            if si < len(sents) - 1:
                gap = GAP_EXTRA(disp)                       # mêmes conventions que main() : silences identiques
                pieces.append(np.zeros(int(gap * SR), np.float32)); t += gap
        full = np.clip(np.concatenate(pieces), -1.0, 32767 / 32768)
        os.makedirs(f'{WORK}/vo', exist_ok=True)
        with wave.open(f'{WORK}/vo/{name}.wav', 'wb') as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
            wf.writeframes(np.round(full * 32768).astype(np.int16).tobytes())   # phrases conservées : échantillons identiques
        out[name] = {'dur': round(len(full) / SR, 3), 'words': words}
        print(f'{name:12s} {len(full) / SR:6.2f}s')
    json.dump(out, open(f'{WORK}/vo/timing.json', 'w'), ensure_ascii=False, indent=1)
    meta = dict(old_meta, date=datetime.datetime.now().isoformat(timespec='seconds'), texte_vocal=vocal_txt, lexique=LEX,
                synthese_partielle={'phrases_regenerees': regen, 'source': src},
                fichiers={f'{n}.wav': sha(f'{WORK}/vo/{n}.wav') for n, _ in script.SCENES})
    json.dump(meta, open(f'{WORK}/vo/meta.json', 'w'), ensure_ascii=False, indent=1)
    print('TOTAL', round(sum(v['dur'] for v in out.values()), 2))


if __name__ == '__main__':
    main()
