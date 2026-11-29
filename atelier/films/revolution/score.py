"""Partition du film La Révolution française (sections calées sur la voix off)."""
from music_lib import *

section(0.0, wt('intro', 'Révolution') - 0.1, ['Cm', 'Ab', 'Fm', 'G'], layers=('pad', 'low', 'ost', 'roll'), vel=0.85)
hit(q(wt('intro', 'Révolution') - 0.05), 1.0)
section(wt('intro', 'Révolution') + 2.0, S['ancien'], ['Cm'], layers=('pad',), vel=0.6)
# Ancien Régime : menuet grave
section(S['ancien'], S['crise'], ['Cm', 'Fm', 'G', 'Cm'], layers=('pad', 'harp', 'low', 'pizz'), vel=0.65)
# crise : tension
section(S['crise'], S['lumieres'], ['Cm', 'Ab', 'Fm', 'G'], layers=('trem', 'low', 'ost16', 'timp'), vel=0.8)
# Lumières : espoir
section(S['lumieres'], S['etats'], ['Eb', 'Bb', 'Cm', 'Ab'], layers=('pad', 'harp', 'low'), vel=0.7)
melody(S['lumieres'] + 1, [(75, 1.5), (74, 0.5), (72, 2), (70, 1.5), (72, 0.5), (75, 2), (77, 2), (75, 4)], ch=12, vel=56)
# États généraux : montée
section(S['etats'], S['bastille'], ['Cm', 'Ab', 'Eb', 'Bb', 'Cm', 'Ab', 'F', 'G'], layers=('pad', 'low', 'ost', 'horn'), vel=0.8)
# Bastille : épique
section(S['bastille'], S['aout'], ['Cm', 'Ab', 'Eb', 'G'], layers=('pad', 'low', 'ost16', 'brass', 'drums', 'choir'), vel=0.95)
hit(q(wt('bastille', '14')), 1.0)
# août 1789 : lumière
section(S['aout'], S['chute'], ['Eb', 'Bb', 'Cm', 'Ab'], layers=('pad', 'low', 'choir', 'horn'), vel=0.8)
# chute de la monarchie : marche
section(S['chute'], S['execution'], ['Cm', 'G', 'Ab', 'G'], layers=('pad', 'low', 'ost', 'march', 'brass'), vel=0.88)
hit(q(wt('chute', '1792')), 0.9)
# exécution : sobre
section(S['execution'], S['terreur'], ['Cm', 'Cm', 'Fm', 'G'], bar=3.0, layers=('pad', 'low'), vel=0.5)
melody(S['execution'] + 1.0, [(48, 3), (51, 1.5), (50, 1.5), (48, 3), (47, 3), (48, 4)], ch=11, vel=64)
# Terreur : sombre et pressant
section(S['terreur'], S['directoire'], ['Cm', 'Db', 'Cm', 'G'], layers=('trem', 'low', 'ost16', 'timp', 'roll'), vel=0.8)
# Directoire : incertitude puis Bonaparte
section(S['directoire'], wt('directoire', 'Pendant') - 0.2, ['Fm', 'Cm', 'Db', 'G'], layers=('pad', 'low', 'pizz'), vel=0.65)
section(wt('directoire', 'Pendant') - 0.2, S['heritage'], ['Cm', 'Ab', 'Eb', 'Bb'], layers=('pad', 'low', 'ost', 'march', 'brass'), vel=0.9)
hit(q(wt('directoire', '1799')), 0.95)
# héritage : élan
section(S['heritage'], S['limites'], ['Eb', 'Bb', 'Cm', 'Ab', 'Eb', 'Bb', 'Ab', 'Bb'], layers=('pad', 'low', 'horn', 'choir', 'ost'), vel=0.85)
# limites : retenue
section(S['limites'], S['conclusion'], ['Cm', 'Fm', 'Ab', 'G'], bar=3.0, layers=('pad', 'harp'), vel=0.55)
melody(S['limites'] + 0.5, [(72, 2), (75, 1), (74, 1), (72, 2), (67, 2), (68, 2), (67, 1), (65, 1), (67, 4)], ch=11, vel=72)
# conclusion
section(S['conclusion'], END_CARD, ['Ab', 'Eb', 'Bb', 'Cm', 'Ab', 'Eb', 'F', 'G'], layers=('pad', 'low', 'choir', 'brass', 'timp'), vel=0.85)
hit(q(END_CARD + 0.2), 1.0)
for n in (48, 52, 55, 60, 64):
    note(q(END_CARD) + 2.0, 4.0, 0, n, 70); note(q(END_CARD) + 2.0, 4.0, 7, n + 12, 50)

render_music()
