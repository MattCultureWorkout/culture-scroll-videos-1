"""Aligne la voix Piper de référence (minutage mot à mot) sur la bande-son publiée de Napoléon (voix + musique),
par alignement dynamique (DTW en sous-séquence) sur des spectres log-mel. Sortie : minutage des mots dans la vidéo publiée."""
import json, sys, wave
import numpy as np
A = '/tmp/claude-0/s/142335576472/scratchpad/anim'
SR = 16000; HOP = 160
def load(p):
    import subprocess
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768
def mel(x, nm=40):
    n = 400; win = np.hanning(n)
    fr = np.lib.stride_tricks.sliding_window_view(np.pad(x, (0, n)), n)[::HOP] * win
    S = np.abs(np.fft.rfft(fr, 512)) ** 2
    f = np.linspace(0, SR / 2, 257); m = lambda h: 2595 * np.log10(1 + h / 700); mi = lambda v: 700 * (10 ** (v / 2595) - 1)
    pts = mi(np.linspace(m(100), m(7000), nm + 2)); fb = np.zeros((nm, 257))
    for i in range(nm):
        l, c, r = pts[i:i + 3]; fb[i] = np.clip(np.minimum((f - l) / (c - l), (r - f) / (r - c)), 0, None)
    M = np.log(S @ fb.T + 1e-8); M -= M.mean(0); M /= M.std(0) + 1e-6
    d = np.diff(M, axis=0, prepend=M[:1])
    return np.hstack([M, d])
def sdtw(Q, R):
    """DTW en sous-séquence, pas (1,1),(1,2),(2,1) : renvoie le chemin (i_q, j_r)."""
    Qn = Q / np.linalg.norm(Q, axis=1, keepdims=True); Rn = R / np.linalg.norm(R, axis=1, keepdims=True)
    C = 1 - Qn @ Rn.T; N, M = C.shape; INF = 1e18
    D = np.full((N, M), INF); B = np.zeros((N, M), np.int8)
    D[0] = C[0]
    for i in range(1, N):
        c1 = np.full(M, INF); c1[1:] = D[i - 1, :-1]
        c2 = np.full(M, INF); c2[2:] = D[i - 1, :-2]
        c3 = np.full(M, INF)
        if i >= 2: c3[1:] = D[i - 2, :-1]
        st = np.stack([c1 + C[i], c2 + C[i] * 1.0, c3 + C[i] * 1.0]); B[i] = st.argmin(0); D[i] = st.min(0)
    j = int(np.argmin(D[-1] / N)); i = N - 1; path = [(i, j)]
    while i > 0:
        b = B[i, j]
        i, j = (i - 1, j - 1) if b == 0 else (i - 1, j - 2) if b == 1 else (i - 2, j - 1)
        if j < 0: break
        path.append((i, j))
    return path[::-1], D[-1].min() / N
mix = load(f'{A}/napoleon_mix.wav'); RM = mel(mix)
T = json.load(open(f'{A}/napvo/vo/timing.json'))
order = [s for s in T]
gen_start, t = {}, 0.0
for s in order: gen_start[s] = t; t += T[s]['dur'] + 0.45
scale = 182.9 / t
out = {}
for s in sys.argv[1:]:
    q = load(f'{A}/napvo/vo/{s}.wav'); Q = mel(q)
    c = gen_start[s] * scale; lo = max(0, int((c - 18) * 100)); hi = min(len(RM), int((c + 18 + T[s]['dur'] * 1.2) * 100))
    path, cost = sdtw(Q, RM[lo:hi])
    qi = np.array([p[0] for p in path]); rj = np.array([p[1] for p in path]) + lo
    f = lambda tq: float(np.interp(tq * 100, qi, rj) / 100)
    ws = [dict(w=w['w'], s=round(f(w['s']), 3), e=round(f(w['e']), 3), sent=w['sent']) for w in T[s]['words']]
    out[s] = dict(cout=round(float(cost), 3), debut=ws[0]['s'], fin=ws[-1]['e'], words=ws)
    print(s, 'coût', round(float(cost), 3), 'de', ws[0]['s'], 'à', ws[-1]['e'], 'durée publiée', round(ws[-1]['e'] - ws[0]['s'], 2), 'piper', round(T[s]['words'][-1]['e'] - T[s]['words'][0]['s'], 2), flush=True)
OUTF = f'{A}/minutage_publie_complet.json'
import os
prev = json.load(open(OUTF)) if os.path.exists(OUTF) else {}
prev.update(out)
json.dump(prev, open(OUTF, 'w'), ensure_ascii=False, indent=1)
