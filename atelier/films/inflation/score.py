"""Partition originale de « L'inflation » : instrumental documentaire contemporain, discret (piano, nappe chaude, basse,
pulsation légère de piano électrique et percussions feutrées) ; pas d'orchestre épique. La voix reste au premier plan
(baisse automatique dans mix.py)."""
from music_lib import *

CH['piano'] = (14, 0)       # piano acoustique
CH['ep'] = (15, 4)          # piano électrique (pulsation)
CH['pad2'] = (1, 89)        # nappe chaude (au lieu des cordes)
CH['low'] = (2, 33)         # basse électrique doigts
CH['pad'] = (0, 48)         # cordes très douces en fond

def bloc(t0, t1, prog, vel=1.0, piano=True, pulse=False, drums=False, pad=True, bass=True, bar=2.0):
    t0, t1 = q(t0), q(t1)
    t, i = t0, 0
    v = lambda x: int(max(1, min(127, x * vel)))
    while t < t1 - 0.01:
        r, iv = chord(prog[i % len(prog)])
        d = min(bar, t1 - t)
        base = 48 + r if r < 5 else 36 + r
        if pad:
            for k in iv:
                note(t, d, 1, base + 12 + k, v(40))
            note(t, d, 0, base + 24 + iv[1], v(30))
        if bass:
            note(t, d * 0.9, 2, base - 12, v(62))
        if piano:                                     # arpège simple, une note par demi-temps, motif ascendant
            seq = [0, 1, 2, 4, 2, 1, 0, 1]
            tones = [base + 12 + iv[0], base + 12 + iv[1], base + 12 + iv[2], base + 24 + iv[0], base + 24 + iv[1]]
            for j in range(int(d / (BEAT / 2))):
                note(t + j * BEAT / 2, 0.9, 14, tones[seq[j % 8]], v(50 if j % 4 == 0 else 38))
        if pulse:
            for j in range(int(d / (BEAT / 2))):
                note(t + j * BEAT / 2, 0.18, 15, base + 12 + iv[0] + (12 if j % 2 else 0), v(34))
        if drums:
            for j in range(int(d / BEAT)):
                if j % 2 == 0:
                    note(t + j * BEAT, 0.2, 9, 36, v(52))
                note(t + j * BEAT + BEAT / 2, 0.1, 9, 42, v(26))
        t += bar; i += 1

A0 = S['accroche']
# générique : nappe et piano seuls
bloc(0.0, A0, ['Am', 'F'], vel=0.85, pad=True, piano=True, bass=False)
note(q(0.3), 3.0, 14, 69, 58); note(q(0.3), 3.0, 14, 76, 48)
# accroche, mesure : curiosité, pulsation légère
bloc(A0, S['mesure'], ['Am', 'F', 'C', 'G'], vel=0.8, pulse=True)
bloc(S['mesure'], S['couts'], ['Am', 'F', 'C', 'G'], vel=0.82, pulse=True, drums=True)
# coûts de production, offre et demande : l'activité, plus d'élan
bloc(S['couts'], S['covid'], ['F', 'C', 'G', 'Am'], vel=0.86, pulse=True, drums=True)
# Covid, Ukraine : plus grave, moins de piano
bloc(S['covid'], S['pouvoir'], ['Dm', 'Am', 'F', 'E'], vel=0.8, piano=False, pulse=True, drums=False)
# pouvoir d'achat, épargne : retenu
bloc(S['pouvoir'], S['bce'], ['Am', 'F', 'Dm', 'E'], vel=0.72, pulse=False)
# BCE, taux : mécanique, pulsation régulière
bloc(S['bce'], S['confusion'], ['C', 'G', 'Am', 'F'], vel=0.84, pulse=True, drums=True)
# confusion, boucle finale : piano clair
bloc(S['confusion'], S['retenir'], ['F', 'G', 'Am', 'C'], vel=0.8, pulse=False, drums=False)
# fiche finale : calme, résolution
bloc(S['retenir'], TOTAL - 1.0, ['F', 'C', 'G', 'C'], vel=0.7, pulse=False, bass=True)
note(q(TOTAL - 1.0), 3.0, 14, 60, 50); note(q(TOTAL - 1.0), 3.0, 14, 67, 42); note(q(TOTAL - 1.0), 3.0, 1, 48, 36)

if __name__ == '__main__':
    render_music()
