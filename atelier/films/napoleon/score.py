"""Partition du film Napoléon (sections calées sur la voix off)."""
from music_lib import *

# --- intro: build then title hit
section(0.0, wt('intro', 'Napoléon') - 0.1, ['Dm', 'Bb', 'Gm', 'A'], layers=('pad', 'low', 'ost', 'roll'), vel=0.85)
hit(q(wt('intro', 'Napoléon') - 0.05), 1.0)
section(wt('intro', 'Napoléon') + 2.0, S['origines'], ['Dm'], layers=('pad',), vel=0.6)
# origines: calm harp
section(S['origines'], S['revolution'], ['Dm', 'Bb', 'F', 'C'], layers=('pad', 'harp', 'low'), vel=0.7)
melody(S['origines'] + 2, [(74, 1.5), (72, 0.5), (69, 2), (70, 1.5), (69, 0.5), (65, 2), (67, 1.5), (69, 0.5), (72, 2), (69, 4)], ch=12, vel=56)
# revolution: march
section(S['revolution'], S['pouvoir'], ['Dm', 'F', 'C', 'A'], layers=('pad', 'low', 'ost', 'march', 'horn'), vel=0.85)
# pouvoir: tension
section(S['pouvoir'], S['empereur'], ['Dm', 'Bb', 'Eb', 'A'], layers=('trem', 'low', 'ost16', 'timp'), vel=0.85)
# empereur: majestic
hit(q(wt('empereur', '1804')), 0.9)
section(S['empereur'], S['conquerant'], ['F', 'C', 'Dm', 'Bb'], layers=('pad', 'low', 'choir', 'brass', 'timp'), vel=0.9)
# conquerant: epic
section(S['conquerant'], S['reformes'], ['Dm', 'Bb', 'F', 'C'], layers=('pad', 'low', 'ost16', 'brass', 'drums', 'choir'), vel=0.95)
hit(q(wt('conquerant', '1805')), 0.9)
# reformes: noble
section(S['reformes'], S['sombre'], ['F', 'Am', 'Bb', 'C'], layers=('pad', 'low', 'pizz', 'horn'), vel=0.75)
# sombre: dark
section(S['sombre'], S['chute'], ['Dm', 'Dm', 'Gm', 'A'], bar=3.0, layers=('pad', 'low'), vel=0.55)
melody(S['sombre'] + 1.0, [(50, 3), (53, 1.5), (52, 1.5), (50, 3), (49, 3), (50, 4)], ch=11, vel=64)
# chute: cold
section(S['chute'], S['centjours'], ['Dm', 'Bb', 'Gm', 'A'], layers=('trem', 'low', 'roll'), vel=0.7)
# centjours: rising then defeat
section(S['centjours'], wt('centjours', 'Waterloo') - 0.1, ['F', 'C', 'Dm', 'Bb'], layers=('pad', 'low', 'ost', 'march', 'brass'), vel=0.9)
hit(q(wt('centjours', 'Waterloo') - 0.1), 0.95, big=False)
section(wt('centjours', 'Waterloo') + 1.0, S['exil'], ['Dm'], layers=('pad', 'low'), vel=0.5)
# exil: melancholy cello
section(S['exil'], S['heritage'], ['Dm', 'Gm', 'A', 'Dm'], bar=3.0, layers=('pad', 'harp'), vel=0.55)
melody(S['exil'] + 0.5, [(62, 2), (65, 1), (64, 1), (62, 2), (57, 2), (58, 2), (57, 1), (55, 1), (57, 4), (62, 2), (60, 1), (58, 1), (57, 4)], ch=11, vel=74)
# heritage: swelling
section(S['heritage'], S['essentiel'], ['Bb', 'F', 'Gm', 'Dm', 'Bb', 'C', 'F', 'F'], layers=('pad', 'low', 'horn', 'choir', 'ost'), vel=0.85)
# essentiel: light pulse
section(S['essentiel'], END_CARD, ['Dm', 'Bb', 'F', 'C'], layers=('pad', 'pizz', 'low'), vel=0.65)
# end card: final hit and D major resolution
hit(q(END_CARD + 0.2), 1.0)
for n in (50, 54, 57, 62, 66):
    note(q(END_CARD) + 2.0, 4.0, 0, n, 70); note(q(END_CARD) + 2.0, 4.0, 7, n + 12, 50)

render_music()
