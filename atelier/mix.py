import sys, wave, subprocess
import numpy as np
sys.path.insert(0, '/home/claude/work')
from engine import SCENE_START, ORDER, TOTAL, wt

SR = 44100
N = int((TOTAL + 0.5) * SR)

def readwav(p):
    w = wave.open(p); sr = w.getframerate(); ch = w.getnchannels()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    x = x.reshape(-1, ch).mean(axis=1) if ch > 1 else x
    if sr != SR:
        idx = np.arange(0, len(x), sr / SR); x = np.interp(idx, np.arange(len(x)), x).astype(np.float32)
    return x

vo = np.zeros(N, np.float32)
for k in ORDER:
    x = readwav(f'/home/claude/work/vo/{k}.wav')
    s = int(SCENE_START[k] * SR)
    vo[s:s + len(x)] += x[:N - s]
# light voice EQ: gentle presence via pre-emphasis blend
vo = vo + 0.18 * np.concatenate([[0], np.diff(vo)])
vo /= np.abs(vo).max() / 0.85

w = wave.open('/home/claude/work/music_raw.wav')
m = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, 2) / 32768
mus = np.zeros((N, 2), np.float32); mus[:min(N, len(m))] = m[:N]
mus /= np.sqrt((mus ** 2).mean()) / 0.09

# voice envelope -> ducking
env = np.abs(vo)
win = int(0.03 * SR)
env = np.convolve(env, np.ones(win) / win, mode='same')
act = (env > 0.02).astype(np.float32)
# smooth: fast attack, slow release
g = np.zeros(N, np.float32); cur = 0.0
a_up, a_dn = 1 / (0.06 * SR), 1 / (0.45 * SR)
for i in range(0, N, 64):
    tgt = act[i]
    cur = min(1, cur + a_up * 64) if tgt > cur else max(0, cur - a_dn * 64)
    g[i:i + 64] = cur
duck = 1 - 0.62 * g  # about -8.5 dB under voice
mus *= duck[:, None]

# sfx
rng = np.random.default_rng(5)
sfx = np.zeros(N, np.float32)
def whoosh(t, dur=0.7, amp=0.16):
    n = int(dur * SR); s = int((t - dur * 0.6) * SR)
    if s < 0: return
    noise = rng.normal(0, 1, n).astype(np.float32)
    # moving lowpass via cumulative smoothing with varying alpha
    out = np.zeros(n, np.float32); y = 0
    for i in range(n):
        p = i / n; alpha = 0.02 + 0.25 * np.sin(np.pi * p) ** 2
        y += alpha * (noise[i] - y); out[i] = y
    envl = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    sfx[s:s + n] += out * envl * amp / max(1e-6, np.abs(out).max())
def boom(t, amp=0.5):
    n = int(1.6 * SR); s = int(t * SR)
    tt = np.arange(n) / SR
    f = 55 * np.exp(-tt * 1.5) + 30
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) * np.exp(-tt * 2.6) + 0.3 * rng.normal(0, 1, n) * np.exp(-tt * 18)
    sfx[s:s + n] += (y * amp)[:N - s]
for k in ORDER[1:]:
    whoosh(SCENE_START[k])
for sc, w_ in [('origines', '1769'), ('revolution', '1789'), ('revolution', '1792'), ('pouvoir', '1799'), ('empereur', '1804'), ('conquerant', '1805'),
               ('sombre', '1802'), ('chute', '1812'), ('chute', '1814'), ('centjours', '1815'), ('exil', '1821')]:
    boom(wt(sc, w_) - 0.05, 0.32)

mix = np.stack([vo, vo], 1) * 1.0 + mus * 0.55 + np.stack([sfx, sfx], 1) * 0.6
# end fade
fo = int(0.9 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix /= max(1.0, np.abs(mix).max() / 0.95)
with wave.open('/home/claude/work/mix_pre.wav', 'wb') as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((mix * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '/home/claude/work/mix_pre.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', '/home/claude/work/mix.wav'], check=True)
print('mixed', N / SR)
