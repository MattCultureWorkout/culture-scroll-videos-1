"""Synthesize the voice-over per scene with word timings."""
import json, sys, wave
import numpy as np
from piper import PiperVoice
from piper.config import SynthesisConfig
import os
WORK = os.environ.get('CW_FILM', '/home/claude/work')
sys.path.insert(0, WORK)
os.makedirs(f'{WORK}/vo', exist_ok=True)
import script
SCENES, SPOKEN = script.SCENES, script.SPOKEN

MODEL = '/home/claude/dl/vits-piper-fr_FR-tom-medium/fr_FR-tom-medium.onnx'
LS = float(sys.argv[1]) if len(sys.argv) > 1 else 0.95
voice = PiperVoice.load(MODEL, include_alignments=True)
SR = voice.config.sample_rate
cfg = SynthesisConfig(length_scale=LS, noise_scale=0.6, noise_w_scale=0.75, normalize_audio=False)

FIX = {'wˈɔːtəlˌuː': 'watɛʁlˈo'}
FIX.update(getattr(script, 'FIX', {}))
_orig = voice.phonemize
def phonemize_fixed(text):
    out = []
    for sent in _orig(text):
        s = ''.join(sent)
        for a, b in FIX.items():
            s = s.replace(a, b)
        out.append(list(s))
    return out
voice.phonemize = phonemize_fixed

def n_pwords(word):
    ph = phonemize_fixed(word)
    s = ' '.join(''.join(p) for p in ph).strip()
    return max(1, len([w for w in s.split(' ') if w.strip(' ,.?!:;')]))

GAP_SENT = 0.28
out = {}
for name, sents in SCENES:
    pieces, words, t = [], [], 0.0
    for si, disp in enumerate(sents):
        spoken = disp
        for a, b in SPOKEN.items():
            spoken = spoken.replace(a, b)
        chunks = list(voice.synthesize(spoken, syn_config=cfg, include_alignments=True))
        audio = np.concatenate([c.audio_float_array for c in chunks])
        # phoneme-word end times (seconds, relative to sentence start)
        pw_bounds, cur, start, in_word = [], 0, None, False
        for c in chunks:
            for al in (c.phoneme_alignments or []):
                is_sep = al.phoneme in (' ', '^', '$')
                if not is_sep and al.phoneme not in ',.?!:;' and not in_word:
                    start, in_word = cur, True
                if al.phoneme == ' ' and in_word:
                    pw_bounds.append((start, cur)); in_word = False
                cur += al.num_samples
            if in_word:
                pw_bounds.append((start, cur)); in_word = False
        # trim leading/trailing silence of sentence
        a_abs = np.abs(audio)
        thr = 0.02 * a_abs.max()
        nz = np.where(a_abs > thr)[0]
        lead = max(0, nz[0] - int(0.03 * SR)); tail = min(len(audio), nz[-1] + int(0.08 * SR))
        audio = audio[lead:tail]
        dwords = disp.split()
        sp_words = spoken.split()
        counts = [n_pwords(w) for w in sp_words]
        # map display words -> spoken words (only differ for SPOKEN replacements)
        if len(sp_words) != len(dwords):
            # distribute: map each display word to a slice of spoken words proportionally
            mapping = np.array_split(np.arange(len(sp_words)), len(dwords))
        else:
            mapping = [[i] for i in range(len(dwords))]
        timings = []
        if sum(counts) == len(pw_bounds):
            idx, sp_t = 0, []
            for c in counts:
                s0 = pw_bounds[idx][0]; s1 = pw_bounds[idx + c - 1][1]; idx += c
                sp_t.append((s0, s1))
            for m in mapping:
                timings.append((sp_t[m[0]][0], sp_t[m[-1]][1]))
            ok = True
        else:
            ok = False
            total = sum(len(w) for w in dwords); acc = 0
            L = pw_bounds[-1][1] if pw_bounds else len(audio) + lead
            L0 = pw_bounds[0][0] if pw_bounds else lead
            for w in dwords:
                s0 = L0 + (L - L0) * acc / total; acc += len(w)
                timings.append((s0, L0 + (L - L0) * acc / total))
        for w, (s0, s1) in zip(dwords, timings):
            words.append({'w': w, 's': round(t + (s0 - lead) / SR, 3), 'e': round(t + (s1 - lead) / SR, 3), 'sent': si})
        if not ok:
            print('  [proportional timing]', name, si, sum(counts), len(pw_bounds))
        pieces.append(audio)
        t += len(audio) / SR
        if si < len(sents) - 1:
            gap = GAP_SENT + (0.45 if disp.endswith('?') else 0.15 if disp.endswith(':') else 0)
            pieces.append(np.zeros(int(gap * SR), np.float32)); t += gap
    full = np.concatenate(pieces)
    full = full / max(1e-6, np.abs(full).max()) * 0.89
    with wave.open(f'{WORK}/vo/{name}.wav', 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((full * 32767).astype(np.int16).tobytes())
    out[name] = {'dur': round(len(full) / SR, 3), 'words': words}
    print(f'{name:12s} {len(full)/SR:6.2f}s')
json.dump(out, open(f'{WORK}/vo/timing.json', 'w'), ensure_ascii=False, indent=1)
# relevé pour le contrôle des droits : moteur et modèle de voix (Piper tom = EXCLU au registre → vidéo bloquée)
import hashlib
def _h(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()
json.dump({'moteur': 'piper', 'voix': 'fr_FR-tom-medium', 'sha256_voix': _h(MODEL),
           'fichiers': {f'{n}.wav': _h(f'{WORK}/vo/{n}.wav') for n, _ in SCENES}},
          open(f'{WORK}/vo/meta.json', 'w'), indent=1)
print('TOTAL', round(sum(v['dur'] for v in out.values()), 2))
