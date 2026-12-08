"""Partition originale de « La guerre froide » (sections calées sur la voix off ; General MIDI, FluidR3, création de
l'atelier). Tonalité : mi mineur (Napoléon en ré mineur, Victor Hugo en do mineur). Un motif de quatre notes, sombre
et répété (mi, sol, fa dièse, si), « l'horloge » de la guerre froide : exposé dans la crise de Cuba d'ouverture, repris
sous la dissuasion, tendu au maximum pendant le blocus, apaisé dans l'espace, résolu en sol majeur à la fin du conflit.
Arc : suspense (octobre 1962) → impact du titre → deux puissances → Europe coupée → mur → dissuasion (pulsation
menaçante) → crise de Cuba (pic de tension) → détente du compromis → guerres indirectes → émerveillement de l'espace →
usure de l'URSS → chute du mur (lumière) → fiche apaisée, résolution en sol majeur."""
from music_lib import *

def impact(t, vel=1.0, big=True):
    """Impact orchestral sur mi (les impacts de music_lib sont en ré)."""
    v = lambda x: int(min(127, x * vel))
    for n in (40, 52, 59, 64):
        note(t, 2.6, 4, n, v(96)); note(t, 3.0, 0, n + 12, v(76))
    note(t, 3.0, 2, 28, v(100)); note(t, 0.6, 6, 40, v(127))
    note(t, 2.0, 9, 49, v(100)); note(t, 0.5, 9, 36, v(118))
    if big:
        for n in (64, 67, 71):
            note(t, 2.8, 7, n, v(76))

MOTIF = [(64, 1.0), (67, 1.0), (66, 1.0), (71, 1.0)]               # mi, sol, fa#, si
def motif(t0, n=2, ch=11, vel=66, oct=0):
    melody(t0, [(p + 12 * oct, d) for p, d in MOTIF] * n, ch=ch, vel=vel)

# ---- 1. ouverture : octobre 1962, le monde retient son souffle
section(0.0, wt('intro', 'Pendant') - 0.2, ['Em', 'C', 'Am', 'B'], bar=2.5, layers=('pad', 'low', 'trem'), vel=0.6)
motif(1.0, n=2, ch=11, vel=58)
section(wt('intro', 'Pendant') - 0.2, wt('titre', 'guerre') - 0.6, ['C', 'Am', 'B', 'B'], layers=('pad', 'low', 'ost', 'roll'), vel=0.8)
impact(q(wt('titre', 'guerre') - 0.12), 1.0)
section(wt('titre', 'guerre') + 2.0, S['blocs'], ['Em'], layers=('pad',), vel=0.5)

# ---- 2. deux vainqueurs, deux modèles : pulsation mesurée
section(S['blocs'], S['europe'], ['Em', 'C', 'G', 'D', 'Em', 'Am', 'B', 'B'], layers=('pad', 'low', 'pizz'), vel=0.66)

# ---- 3. l'Europe coupée en deux, puis le mur
section(S['europe'], S['allemagne'], ['Am', 'Em', 'F', 'B'], layers=('pad', 'low', 'ost'), vel=0.72)
section(S['allemagne'], S['dissuasion'], ['Em', 'C', 'Am', 'B'], layers=('trem', 'low', 'timp'), vel=0.74)

# ---- 4. dissuasion : pulsation menaçante, motif grave
section(S['dissuasion'], S['cuba'], ['Em', 'Em', 'C', 'B'], layers=('pad', 'low', 'timp', 'ost16'), vel=0.7)
motif(S['dissuasion'] + 1.0, n=3, ch=2, vel=70, oct=-2)

# ---- 5. crise de Cuba : la tension monte jusqu'au blocus, puis le compromis
section(S['cuba'], wt('cuba', 'Après') - 0.2, ['Em', 'C', 'Am', 'B'], layers=('trem', 'low', 'ost16', 'timp', 'brass'), vel=0.86)
motif(S['cuba'] + 0.5, n=3, ch=4, vel=74, oct=-1)
section(wt('cuba', 'Après') - 0.2, S['monde'], ['C', 'G', 'Am', 'Em'], bar=2.5, layers=('pad', 'low', 'harp'), vel=0.62)

# ---- 6. guerres indirectes
section(S['monde'], S['espace'], ['Em', 'Am', 'C', 'B'], layers=('pad', 'low', 'ost', 'brass'), vel=0.78)

# ---- 7. science, culture, sport, espace : émerveillement
section(S['espace'], S['fin'], ['G', 'D', 'Em', 'C'], layers=('pad', 'harp', 'choir'), vel=0.7)
melody(wt('espace', 'En') - 0.2, [(71, 1.5), (74, 0.5), (76, 2.0), (74, 1.0), (71, 1.0), (79, 2.0), (78, 2.0)], ch=12, vel=60)

# ---- 8. l'URSS s'use, Gorbatchev, la chute du mur, la fin
section(S['fin'], wt('fin', 'Mais') - 0.2, ['Em', 'C', 'Am', 'B'], bar=2.5, layers=('pad', 'low', 'horn'), vel=0.64)
section(wt('fin', 'Mais') - 0.2, wt('fin', 'La') - 0.2, ['C', 'G', 'D', 'Em', 'C', 'G', 'D', 'D'], layers=('pad', 'low', 'ost', 'timp', 'choir'), vel=0.82)
section(wt('fin', 'La') - 0.2, S['essentiel'], ['G', 'D', 'C', 'D'], layers=('pad', 'low', 'horn', 'brass'), vel=0.84)
melody(wt('fin', 'La') - 0.2, [(67, 1.0), (71, 1.0), (69, 1.0), (74, 1.0)], ch=11, vel=70)   # le motif, devenu majeur

# ---- 9. ce qu'il faut retenir : pulsation légère, résolution en sol majeur
section(S['essentiel'], END_CARD, ['G', 'D', 'Em', 'C'], layers=('pad', 'pizz', 'low'), vel=0.58)
for n in (43, 47, 50, 55, 59):
    note(q(END_CARD), 5.0, 0, n, 68); note(q(END_CARD), 5.0, 7, n + 12, 46)
note(q(END_CARD), 5.0, 2, 31, 70)

render_music()
