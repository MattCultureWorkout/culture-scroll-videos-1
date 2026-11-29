"""Voix off avec Microsoft Azure AI Speech (fr-FR-HenriNeural, offre payante Standard S0) + minutage mot à mot.

Usage : python3 voice_azure.py [vitesse]     (vitesse : 1.0 = normal ; 1.08 ≈ rythme de la collection)
        python3 voice_azure.py --test        (vérifie la clé et la région avec une phrase courte)

Configuration (jamais dans le dépôt) : variables d'environnement, ou fichier ~/.config/culture-workout/azure.env :
  AZURE_SPEECH_KEY=…        clé de la ressource Speech
  AZURE_SPEECH_REGION=…     ex. francecentral, westeurope
  AZURE_SPEECH_TIER=S0      déclaration de l'offre : toute autre valeur est refusée (usage commercial = offre payante)
Le domaine <région>.tts.speech.microsoft.com doit être autorisé dans les réglages réseau de l'espace de travail.

Sorties identiques à voice.py : vo/<scène>.wav, vo/timing.json, plus vo/meta.json (preuve pour le contrôle des droits).
Prononciation : script.SPOKEN_AZURE (remplacements avant synthèse) et script.LEXIQUE_AZURE ({mot: alphabet API IPA}).
"""
import hashlib, html, json, os, sys, wave, datetime
import numpy as np

WORK = os.environ.get('CW_FILM', '/home/claude/work')
sys.path.insert(0, WORK)
VOICE = 'fr-FR-HenriNeural'
DESCRIPTEUR = f'azure-tts:{VOICE}:S0'          # son empreinte identifie la ressource VOX au registre
SR = 24000
GAP_SENT = 0.28


def config():
    env = dict(os.environ)
    p = os.path.expanduser('~/.config/culture-workout/azure.env')
    if os.path.exists(p):
        for line in open(p):
            k, _, v = line.strip().partition('=')
            if k and not k.startswith('#'):
                env.setdefault(k, v.strip())
    key, region, tier = env.get('AZURE_SPEECH_KEY'), env.get('AZURE_SPEECH_REGION'), env.get('AZURE_SPEECH_TIER')
    if not key or not region:
        raise SystemExit('AZURE_SPEECH_KEY et AZURE_SPEECH_REGION manquants (voir l’en-tête de voice_azure.py)')
    if tier != 'S0':
        raise SystemExit('AZURE_SPEECH_TIER doit valoir S0 : seule l’offre payante autorise l’usage commercial de la voix')
    return key, region


def synthesizer(key, region):
    import azure.cognitiveservices.speech as sdk
    cfg = sdk.SpeechConfig(subscription=key, region=region)
    cfg.set_speech_synthesis_output_format(sdk.SpeechSynthesisOutputFormat.Riff24Khz16BitMonoPcm)
    cfg.set_property(sdk.PropertyId.SpeechServiceResponse_RequestSentenceBoundary, 'false')
    proxy = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
    if proxy:   # passe par le proxy de l'espace de travail
        from urllib.parse import urlparse
        u = urlparse(proxy)
        cfg.set_proxy(u.hostname, u.port or 443, u.username or '', u.password or '')
    return sdk, sdk.SpeechSynthesizer(speech_config=cfg, audio_config=None)


def ssml(text, rate, lexique):
    t = html.escape(text, quote=False)
    for w, ipa in lexique.items():
        t = t.replace(w, f'<phoneme alphabet="ipa" ph="{html.escape(ipa)}">{w}</phoneme>')
    pre = (f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="fr-FR">'
           f'<voice name="{VOICE}"><prosody rate="{rate:+.0%}">')
    return pre + t + '</prosody></voice></speak>', len(pre)


def say(sdk, synth, text, rate, lexique):
    """Synthétise une phrase ; renvoie (audio float32, [(offset_car, longueur, début_s, fin_s)])."""
    bounds = []
    def on_word(evt):
        if evt.boundary_type == sdk.SpeechSynthesisBoundaryType.Word:
            s = evt.audio_offset / 1e7
            bounds.append((evt.text_offset, evt.word_length, s, s + evt.duration.total_seconds()))
    synth.synthesis_word_boundary.connect(on_word)
    doc, off = ssml(text, rate, lexique)
    res = synth.speak_ssml_async(doc).get()
    synth.synthesis_word_boundary.disconnect_all()
    if res.reason != sdk.ResultReason.SynthesizingAudioCompleted:
        det = res.cancellation_details
        raise SystemExit(f'Azure : échec de la synthèse ({det.reason}) {det.error_details}')
    raw = res.audio_data
    pcm = np.frombuffer(raw[44:], np.int16).astype(np.float32) / 32768   # en-tête RIFF de 44 octets
    return pcm, [(o - off, n, s, e) for o, n, s, e in bounds]


def word_times(disp, spoken, bounds, dur):
    """Associe les limites de mots renvoyées par Azure aux mots affichés (sous-titres)."""
    dwords = disp.split()
    if spoken == disp:
        spans, pos = [], 0
        for w in dwords:
            i = disp.index(w, pos); spans.append((i, i + len(w))); pos = i + len(w)
        out, last = [], 0.0
        for a, b in spans:
            hit = [(s, e) for o, n, s, e in bounds if o < b and o + max(n, 1) > a]
            if hit:
                last = max(e for _, e in hit); out.append((min(s for s, _ in hit), last))
            else:                       # ponctuation isolée : durée nulle
                out.append((last, last))
        return out
    # texte prononcé différent (remplacements) : répartition proportionnelle sur les limites Azure
    L0 = bounds[0][2] if bounds else 0.0
    L1 = bounds[-1][3] if bounds else dur
    tot = sum(len(w) for w in dwords) or 1
    out, acc = [], 0
    for w in dwords:
        s = L0 + (L1 - L0) * acc / tot; acc += len(w)
        out.append((s, L0 + (L1 - L0) * acc / tot))
    return out


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    key, region = config()
    sdk, synth = synthesizer(key, region)
    if '--test' in sys.argv:
        a, b = say(sdk, synth, 'Bonjour, ceci est un test de la voix Henri.', 0.0, {})
        print(f'OK : {len(a) / SR:.2f} s, {len(b)} mots minutés (région {region})')
        return
    import script
    speed = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    rate = speed - 1.0
    SPOKEN = getattr(script, 'SPOKEN_AZURE', {})
    LEX = getattr(script, 'LEXIQUE_AZURE', {})
    os.makedirs(f'{WORK}/vo', exist_ok=True)
    out = {}
    for name, sents in script.SCENES:
        pieces, words, t = [], [], 0.0
        for si, disp in enumerate(sents):
            spoken = disp
            for a, b in SPOKEN.items():
                spoken = spoken.replace(a, b)
            audio, bounds = say(sdk, synth, spoken, rate, LEX)
            a_abs = np.abs(audio); nz = np.where(a_abs > 0.02 * a_abs.max())[0]
            lead = max(0, nz[0] - int(0.03 * SR)); tail = min(len(audio), nz[-1] + int(0.08 * SR))
            audio = audio[lead:tail]
            # les balises <phoneme> et les caractères échappés décalent les positions : minutage proportionnel dans ce cas
            exact = spoken == disp and not any(w in spoken for w in LEX) and not any(ch in spoken for ch in '&<>')
            for w, (s0, s1) in zip(disp.split(), word_times(disp, spoken if exact else spoken + ' ', bounds, len(audio) / SR)):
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
    meta = {'moteur': 'azure', 'voix': VOICE, 'offre': 'S0', 'region': region,
            'date': datetime.datetime.now().isoformat(timespec='seconds'),
            'sha256_voix': hashlib.sha256(DESCRIPTEUR.encode()).hexdigest(),
            'fichiers': {f'{n}.wav': sha(f'{WORK}/vo/{n}.wav') for n, _ in script.SCENES}}
    json.dump(meta, open(f'{WORK}/vo/meta.json', 'w'), indent=1)
    print('TOTAL', round(sum(v['dur'] for v in out.values()), 2))


if __name__ == '__main__':
    main()
