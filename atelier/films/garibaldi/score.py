"""Partition du film Garibaldi (sections calées sur la voix off)."""
from music_lib import *

# intro : montée puis impact sur le nom
section(0.0, wt('intro', 'Giuseppe') - 0.1, ['Gm', 'Eb', 'Cm', 'D'], layers=('pad', 'low', 'ost', 'roll'), vel=0.85)
hit(q(wt('intro', 'Giuseppe') - 0.05), 1.0)
section(wt('intro', 'Giuseppe') + 2.0, S['origines'], ['Gm'], layers=('pad',), vel=0.6)
# origines : harpe, puis assombrissement à la condamnation
section(S['origines'], wt('origines', '1834') - 0.2, ['Gm', 'Eb', 'Bb', 'F'], layers=('pad', 'harp', 'low'), vel=0.7)
melody(S['origines'] + 2, [(67, 1.5), (70, 0.5), (74, 2), (72, 1.5), (70, 0.5), (67, 2), (65, 1.5), (67, 0.5), (70, 2), (67, 4)], ch=12, vel=56)
section(wt('origines', '1834') - 0.2, S['ameriques'], ['Gm', 'Gm', 'Cm', 'D'], layers=('trem', 'low', 'timp'), vel=0.75)
# Amériques : aventure
section(S['ameriques'], S['risorgimento'], ['Bb', 'F', 'Gm', 'Eb'], layers=('pad', 'low', 'ost', 'pizz', 'horn'), vel=0.8)
# Risorgimento : marche d'espoir
section(S['risorgimento'], S['mille'], ['G', 'D', 'Em', 'C'], layers=('pad', 'low', 'ost', 'march', 'horn', 'choir'), vel=0.85)
# les Mille : épique
section(S['mille'], S['italie'], ['Gm', 'Eb', 'Bb', 'F'], layers=('pad', 'low', 'ost16', 'brass', 'drums', 'choir'), vel=0.95)
hit(q(wt('mille', '1860')), 0.9)
# naissance de l'Italie : majesté
section(S['italie'], S['france'], ['Bb', 'F', 'Gm', 'Eb'], layers=('pad', 'low', 'choir', 'brass', 'timp'), vel=0.9)
hit(q(wt('italie', '1861')), 0.95)
# la France : tension
section(S['france'], S['heritage'], ['Dm', 'Bb', 'Gm', 'A'], layers=('trem', 'low', 'ost16', 'timp'), vel=0.8)
# héritage : violoncelle puis élan
section(S['heritage'], wt('heritage', "Aujourd'hui") - 0.2, ['Gm', 'Cm', 'D', 'Gm'], bar=3.0, layers=('pad', 'harp'), vel=0.55)
melody(S['heritage'] + 0.5, [(67, 2), (70, 1), (69, 1), (67, 2), (62, 2), (63, 2), (62, 1), (60, 1), (62, 4)], ch=11, vel=74)
section(wt('heritage', "Aujourd'hui") - 0.2, S['essentiel'], ['Eb', 'Bb', 'Cm', 'Gm', 'Eb', 'F', 'Bb', 'Bb'], layers=('pad', 'low', 'horn', 'choir', 'ost'), vel=0.85)
# l'essentiel : pulsation légère
section(S['essentiel'], END_CARD, ['Gm', 'Eb', 'Bb', 'F'], layers=('pad', 'pizz', 'low'), vel=0.65)
# écran final : impact et résolution en sol majeur
hit(q(END_CARD + 0.2), 1.0)
for n in (55, 59, 62, 67, 71):
    note(q(END_CARD) + 2.0, 4.0, 0, n, 70); note(q(END_CARD) + 2.0, 4.0, 7, n + 12, 50)

render_music()
