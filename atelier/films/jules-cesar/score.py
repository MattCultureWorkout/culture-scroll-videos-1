"""Partition originale du film Jules César (sections calées sur la voix off) : ascension, conquête, rivalité, tension,
assassinat, héritage. Ré mineur, couleur antique ; la voix reste toujours au premier plan (baisse automatique dans mix.py)."""
from music_lib import *

A0 = S['accroche']
# mini-générique : impact et chœur
hit(0.25, 0.85)
section(0.0, A0, ['Dm', 'Dm'], layers=('pad', 'low', 'choir'), vel=0.75)
# accroche : mystère, tension qui monte
section(A0, wt('accroche', 'Comment') - 0.2, ['Dm', 'Bb', 'Gm', 'A'], layers=('pad', 'low', 'trem'), vel=0.62)
section(wt('accroche', 'Comment') - 0.2, S['republique'], ['Bb', 'A'], layers=('pad', 'low', 'trem', 'roll'), vel=0.72)
# la République : exposition, solennelle
section(S['republique'], wt('republique', 'Mais', 2) - 0.2, ['Dm', 'F', 'C', 'Gm', 'Dm', 'Bb', 'C', 'A'], layers=('pad', 'harp', 'low'), vel=0.6)
section(wt('republique', 'Mais', 2) - 0.2, S['triumvirat'], ['Dm', 'Eb', 'Dm', 'A'], layers=('pad', 'low', 'ost16', 'timp'), vel=0.72)
# le triumvirat : ascension
section(S['triumvirat'], wt('triumvirat', 'Il') - 0.2, ['F', 'C', 'Dm', 'Bb', 'F', 'C', 'Bb', 'A'], layers=('pad', 'low', 'horn', 'ost'), vel=0.72)
melody(S['triumvirat'] + 2.0, [(62, 1), (65, 1), (69, 2), (67, 1), (65, 1), (64, 2), (65, 1.5), (67, 0.5), (69, 3)], ch=5, vel=60)
section(wt('triumvirat', 'Il') - 0.2, S['gaule'], ['Dm', 'Bb', 'C', 'A'], layers=('pad', 'low', 'ost16', 'roll'), vel=0.8)
# la Gaule : conquête, marche
section(S['gaule'], S['alesia'], ['Dm', 'Bb', 'C', 'A', 'Dm', 'Bb', 'Gm', 'A'], layers=('pad', 'low', 'ost16', 'brass', 'march', 'timp'), vel=0.88)
hit(q(wt('gaule', '58')), 0.85)
# Alésia : victoire, puis le prix humain de la conquête
section(S['alesia'], wt('alesia', 'Pour') - 0.2, ['Dm', 'Bb', 'F', 'A'], layers=('pad', 'low', 'brass', 'choir', 'timp'), vel=0.9)
hit(q(wt('alesia', 'Alésia')), 0.9)
section(wt('alesia', 'Pour') - 0.2, S['rubicon'], ['Dm', 'Gm', 'Dm', 'A'], bar=3.0, layers=('pad', 'low'), vel=0.5)
melody(wt('alesia', 'Pour'), [(62, 2), (60, 1), (58, 2), (57, 3)], ch=11, vel=66)
# le Rubicon : rivalité, tension, bascule
section(S['rubicon'], wt('rubicon', 'En') - 0.2, ['Dm', 'Eb', 'Dm', 'A'], layers=('pad', 'low', 'trem', 'timp'), vel=0.7)
section(wt('rubicon', 'En') - 0.2, wt('rubicon', 'Selon') - 0.2, ['Dm', 'Bb', 'Gm', 'A', 'Dm', 'Bb', 'Eb', 'A'], layers=('pad', 'low', 'ost16', 'roll', 'trem'), vel=0.82)
hit(q(wt('rubicon', '49')), 0.95)
section(wt('rubicon', 'Selon') - 0.2, wt('rubicon', 'défiant') - 0.3, ['Bb', 'A'], bar=2.0, layers=('pad', 'low', 'choir', 'roll'), vel=0.85)
hit(q(wt('rubicon', 'sort') - 0.1), 1.0)
section(wt('rubicon', 'défiant') - 0.3, S['guerre'], ['Dm', 'C', 'Bb', 'A'], layers=('pad', 'low', 'ost16', 'drums', 'brass'), vel=0.9)
# Pharsale puis l'Égypte
section(S['guerre'], wt('guerre', 'puis') - 0.2, ['Dm', 'C', 'Bb', 'A'], layers=('pad', 'low', 'ost', 'march', 'brass'), vel=0.88)
hit(q(wt('guerre', '48')), 0.85)
section(wt('guerre', 'puis') - 0.2, S['pouvoir'], ['Dm', 'Eb', 'Dm', 'Eb'], layers=('pad', 'harp', 'low'), vel=0.65)
melody(wt('guerre', 'Égypte'), [(74, 1), (75, 0.5), (74, 0.5), (72, 1), (70, 1), (69, 2)], ch=12, vel=60)
# César au pouvoir : triomphe, puis concentration inquiétante
section(S['pouvoir'], wt('pouvoir', 'Mais') - 0.2, ['F', 'Bb', 'C', 'F', 'Dm', 'Bb', 'C', 'A'], layers=('pad', 'low', 'horn', 'brass', 'choir'), vel=0.8)
section(wt('pouvoir', 'Mais') - 0.2, S['ides'], ['Dm', 'Bb', 'Gm', 'A'], layers=('pad', 'low', 'trem', 'timp'), vel=0.72)
hit(q(wt('pouvoir', '44')), 0.9)
# les ides de mars : tension, coup, silence
section(S['ides'], wt('ides', 'assassine') - 0.2, ['Dm', 'Eb', 'Dm', 'Eb'], bar=1.0, layers=('pad', 'low', 'trem', 'roll'), vel=0.85)
hit(q(wt('ides', 'assassine')), 1.0)
section(wt('ides', 'assassine') + 1.8, S['auguste'], ['Dm', 'Gm', 'A'], bar=2.0, layers=('pad', 'low'), vel=0.45)
melody(wt('ides', 'conspirateurs', 2), [(57, 2), (58, 1), (57, 1), (55, 2)], ch=11, vel=62)
# d'Octave à Auguste : nouvelle guerre, puis l'Empire
section(S['auguste'], wt('auguste', 'En') - 0.2, ['Dm', 'Bb', 'C', 'A'], layers=('pad', 'low', 'ost16', 'drums'), vel=0.8)
section(wt('auguste', 'En') - 0.2, wt('auguste', 'La') - 0.2, ['F', 'C', 'Bb', 'F'], layers=('pad', 'low', 'horn', 'brass', 'choir', 'timp'), vel=0.9)
hit(q(wt('auguste', '27')), 0.9)
section(wt('auguste', 'La') - 0.2, S['retenir'], ['Dm', 'A'], bar=2.0, layers=('pad', 'low'), vel=0.5)
melody(wt('auguste', 'République'), [(62, 2), (61, 2)], ch=11, vel=60)
# ce qu'il faut retenir : héritage
section(S['retenir'], END_CARD, ['Dm', 'F', 'Bb', 'C', 'Dm', 'Bb', 'Gm', 'A'], layers=('pad', 'low', 'harp', 'horn'), vel=0.68)
melody(S['retenir'] + 2.0, [(69, 2), (67, 1), (65, 1), (64, 2), (62, 2), (65, 2), (64, 1), (62, 1), (61, 4)], ch=5, vel=56)
section(END_CARD, TOTAL - 0.5, ['Dm', 'Bb', 'C', 'D'], layers=('pad', 'low', 'choir', 'brass', 'timp'), vel=0.85)
hit(q(END_CARD + 0.2), 0.95)
for n in (50, 54, 57, 62, 66):
    note(q(TOTAL - 4.5), 4.0, 0, n, 70); note(q(TOTAL - 4.5), 4.0, 7, n + 12, 50)

render_music()
