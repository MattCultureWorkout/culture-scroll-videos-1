"""Partition originale de « Michel-Ange — Du David au dôme de Saint-Pierre » (General MIDI, FluidR3, création de
l'atelier). Ré mineur vers ré majeur, tempo retenu. Sobriété (Guidelines V1.17 § 11) : aucun impact orchestral ; la voix
reste au premier plan (baisse automatique dans mix.py).
Arc : le bloc de marbre (cordes, pizzicati) → titre (thème au cor) → Florence et la Pietà (harpe, puis chœur discret) →
la Sixtine (chœur et harpe, flûte sur le dessin) → Saint-Pierre (élargissement) → Rodin (thème au violoncelle) → fiche."""
from music_lib import *

THEME = [(62, 1.5), (69, 1.0), (67, 0.5), (65, 1.0), (64, 1.0), (65, 0.5), (67, 0.5), (69, 2.0)]
THEME_MAJ = [(62, 1.5), (69, 1.0), (67, 0.5), (66, 1.0), (64, 1.0), (66, 0.5), (67, 0.5), (69, 2.0)]

section(0.0, S['titre'], ['Dm', 'Bb', 'Gm', 'A'], bar=2.5, layers=('pad', 'low', 'pizz'), vel=0.54)
section(S['titre'], S['formation'], ['Dm', 'F', 'C'], bar=1.5, layers=('pad', 'low', 'horn'), vel=0.58)
melody(S['titre'] + 0.2, THEME, ch=5, vel=58)
t_pieta = wt('formation', 'vingt-trois') - 0.3
section(S['formation'], t_pieta, ['F', 'C', 'Dm', 'Bb'], layers=('pad', 'harp', 'low'), vel=0.54)
section(t_pieta, S['sixtine'], ['Dm', 'Gm', 'Bb', 'A'], bar=3.0, layers=('pad', 'low', 'choir'), vel=0.48)
t_dessin = wt('sixtine', 'préparer') - 0.3
section(S['sixtine'], t_dessin, ['D', 'G', 'Bm', 'A'], bar=2.5, layers=('pad', 'harp', 'low', 'choir'), vel=0.5)
section(t_dessin, S['saintpierre'], ['Bm', 'G', 'D', 'A'], layers=('pad', 'pizz', 'low'), vel=0.54)
melody(t_dessin + 0.5, THEME_MAJ, ch=12, vel=50)
section(S['saintpierre'], S['rodin'], ['D', 'A', 'Bm', 'G'], bar=2.5, layers=('pad', 'low', 'horn', 'harp'), vel=0.56)
melody(wt('saintpierre', "C'est") - 0.2, THEME_MAJ, ch=5, vel=56)
section(S['rodin'], S['retenir'], ['Bm', 'G', 'D', 'A'], layers=('pad', 'harp', 'low'), vel=0.54)
section(S['retenir'], END_CARD, ['D', 'G', 'Bm', 'A'], layers=('pad', 'pizz', 'low'), vel=0.5)
for n in (38, 50, 57, 62, 66):
    note(q(END_CARD), 5.0, 0, n, 58); note(q(END_CARD), 5.0, 8, n + 12, 36)
note(q(END_CARD), 5.0, 2, 26, 60)

render_music()
