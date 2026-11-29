"""Helpers for the orchestral score (General MIDI, rendered with FluidSynth) following the film's sections."""
import subprocess, sys
import mido
import os
WORK = os.environ.get('CW_FILM', '/home/claude/work')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, WORK)
from engine import SCENE_START, ORDER, TIM, TOTAL, END_CARD, wt, send

BEAT = 0.5  # 120 bpm
TPB = 480
def q(t):  # quantize to beat grid
    return round(t / BEAT) * BEAT

NOTES = {'C': 0, 'Db': 1, 'D': 2, 'Eb': 3, 'E': 4, 'F': 5, 'Gb': 6, 'G': 7, 'Ab': 8, 'A': 9, 'Bb': 10, 'B': 11}
def chord(name):
    minor = name.endswith('m')
    r = NOTES[name[:-1] if minor else name]
    return r, ([0, 3, 7] if minor else [0, 4, 7])

events = []  # (time_s, channel, type, note, vel)
def note(t, dur, ch, n, vel):
    if t < 0 or n < 0 or n > 127:
        return
    events.append((t, ch, 'on', n, vel)); events.append((t + dur, ch, 'off', n, 0))

# channels / programs
CH = {'pad': (0, 48), 'pad2': (1, 49), 'low': (2, 43), 'ost': (3, 48), 'brass': (4, 61), 'horn': (5, 60),
      'timp': (6, 47), 'choir': (7, 52), 'harp': (8, 46), 'perc': (9, None), 'trem': (10, 44), 'solo': (11, 42), 'flute': (12, 73), 'pizz': (13, 45)}

def section(t0, t1, prog, bar=2.0, layers=(), vel=1.0, end_hit=False):
    t0, t1 = q(t0), q(t1)
    t, i = t0, 0
    while t < t1 - 0.01:
        name = prog[i % len(prog)]
        r, iv = chord(name)
        d = min(bar, t1 - t)
        base = 48 + r if r < 7 else 36 + r  # root around C3
        v = lambda x: int(max(1, min(127, x * vel)))
        if 'pad' in layers:
            for k in iv:
                note(t, d, 0, base + 12 + k, v(62))
            note(t, d, 1, base + 24 + iv[1], v(46))
        if 'low' in layers:
            note(t, d, 2, base - 12, v(70)); note(t, d, 2, base, v(55))
        if 'ost' in layers or 'ost16' in layers:
            step = BEAT / 2 if 'ost' in layers else BEAT / 4
            pat = [0, 2, 1, 2] if 'ost' in layers else [0, 1, 2, 1]
            n_ = int(d / step)
            for j in range(n_):
                k = iv[pat[j % 4]]
                acc = 1.15 if j % 4 == 0 else 0.9
                note(t + j * step, step * 0.9, 3, base + 12 + k, v(58 * acc))
        if 'pizz' in layers:
            for j in range(int(d / BEAT)):
                note(t + j * BEAT, 0.3, 13, base + (12 if j % 2 else 0) + iv[j % 3], v(60))
        if 'harp' in layers:
            seq = [0, 1, 2, 3, 4, 5, 4, 3]
            tones = [base + iv[0], base + iv[1], base + iv[2], base + 12 + iv[0], base + 12 + iv[1], base + 12 + iv[2]]
            for j in range(int(d / (BEAT / 2))):
                note(t + j * BEAT / 2, 1.2, 8, tones[seq[j % 8]] + 12, v(52))
        if 'trem' in layers:
            for k in iv:
                note(t, d, 10, base + 24 + k, v(44))
        if 'brass' in layers:
            for k in iv:
                note(t, BEAT * 1.5, 4, base + k, v(78))
            note(t + BEAT * 2, BEAT * 1.8, 4, base + iv[0], v(64))
        if 'horn' in layers:
            note(t, d, 5, base + 12 + iv[1], v(56)); note(t, d, 5, base + iv[0], v(56))
        if 'choir' in layers:
            for k in iv:
                note(t, d, 7, base + 12 + k, v(58))
        if 'timp' in layers:
            note(t, 0.4, 6, 38 + (r % 7), v(90))
            note(t + BEAT * 2, 0.3, 6, 38 + (r % 7), v(62))
        if 'roll' in layers:
            for j in range(int(d / 0.0625)):
                note(t + j * 0.0625, 0.06, 6, 38 + (r % 7), v(30 + 50 * j * 0.0625 / d))
        if 'march' in layers:
            for j in range(int(d / (BEAT / 2))):
                accent = j % 8 in (0, 3, 6)
                note(t + j * BEAT / 2, 0.1, 9, 38, v(70 if accent else 38))
            note(t, 0.2, 9, 36, v(90)); note(t + 2 * BEAT, 0.2, 9, 36, v(70))
        if 'drums' in layers:
            for j in range(int(d / BEAT)):
                note(t + j * BEAT, 0.2, 9, 36 if j % 2 == 0 else 38, v(88 if j % 2 == 0 else 60))
        t += bar; i += 1
    if end_hit:
        hit(t1, vel)

def hit(t, vel=1.0, ch_root=2, big=True):
    """Orchestral impact on D."""
    v = lambda x: int(min(127, x * vel))
    for n in (38, 50, 57, 62):
        note(t, 2.6, 4, n, v(100)); note(t, 3.0, 0, n + 12, v(80))
    note(t, 3.0, 2, 26, v(100)); note(t, 0.6, 6, 38, v(127))
    note(t, 2.0, 9, 49, v(110)); note(t, 0.5, 9, 36, v(120))
    if big:
        for n in (62, 65, 69):
            note(t, 2.8, 7, n, v(80))

def melody(t0, notes, ch=11, vel=72):
    t = q(t0)
    for n, d in notes:
        if n:
            note(t, d * 0.98, ch, n, vel)
        t += d

S = SCENE_START
def E(k): return send(k)

def write_mid(path):
    mid = mido.MidiFile(ticks_per_beat=TPB)
    tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo', tempo=500000, time=0))
    for name, (ch, prog) in CH.items():
        if prog is not None:
            tr.append(mido.Message('program_change', channel=ch, program=prog, time=0))
        tr.append(mido.Message('control_change', channel=ch, control=91, value=70, time=0))
    tr.append(mido.Message('control_change', channel=6, control=7, value=110, time=0))
    evs = sorted(events, key=lambda e: (e[0], 0 if e[2] == 'off' else 1))
    last = 0
    for t, ch, typ, n, vel in evs:
        tick = int(round(t / BEAT * TPB))
        dt = max(0, tick - last); last = max(last, tick)
        if typ == 'on':
            tr.append(mido.Message('note_on', channel=ch, note=n, velocity=vel, time=dt))
        else:
            tr.append(mido.Message('note_off', channel=ch, note=n, velocity=0, time=dt))
    mid.save(path)

def render_music():
    write_mid(f'{WORK}/music.mid')
    SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
    subprocess.run(['fluidsynth', '-ni', '-g', '0.6', '-r', '44100', '-F', f'{WORK}/music_raw.wav', SF2, f'{WORK}/music.mid'], check=True, capture_output=True)
    # relevé pour le contrôle des droits : banque de sons utilisée + partition (création originale)
    import hashlib, json as _json
    def _h(p):
        h = hashlib.sha256()
        with open(p, 'rb') as f:
            for b in iter(lambda: f.read(1 << 20), b''):
                h.update(b)
        return h.hexdigest()
    _json.dump({'banque_de_sons': SF2, 'sha256_banque': _h(SF2), 'partition': f'{WORK}/score.py',
                'sha256_musique': _h(f'{WORK}/music_raw.wav')}, open(f'{WORK}/music_meta.json', 'w'), indent=1)
    print('events', len(events), 'total', TOTAL)
