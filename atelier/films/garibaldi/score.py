"""Partition originale de « Giuseppe Garibaldi — Le héros des deux mondes » (General MIDI, FluidR3, création de l'atelier).
Ton : mi mineur vers sol majeur (l'Italie divisée, puis unifiée). Un thème bref et ascendant (cor), exposé au titre,
repris à la flûte en Amérique du Sud, en marche pour les Mille, en pleine lumière pour l'unité, apaisé pour la fiche.
Arc : l'Italie divisée (cordes graves, attente) → titre (accent) → Nice et Mazzini (harpe) → condamnation et exil
(trémolo) → Amériques (flûte, harpe) → Risorgimento (cordes, pulsation) → les quatre hommes (cor) → les Mille (marche,
timbales) → Teano et l'unité (éclaircie, cuivres doux) → la France, 1870 (gravité) → Caprera (retenue) → héritage
(thème large) → fiche, résolution en sol."""
from music_lib import *

def accent(t, vel=1.0):
    v = lambda x: int(min(127, x * vel))
    for n in (40, 52, 59, 64, 67):
        note(t, 3.0, 0, n, v(80))
    note(t, 3.2, 2, 28, v(90)); note(t, 2.4, 8, 76, v(70)); note(t, 0.5, 6, 40, v(96))

THEME = [(64, 1.0), (67, 0.5), (71, 0.5), (76, 1.5), (74, 0.5), (72, 1.0), (71, 1.0), (67, 2.0)]
THEME_MAJ = [(67, 1.0), (71, 0.5), (74, 0.5), (79, 1.5), (78, 0.5), (76, 1.0), (74, 1.0), (71, 2.0)]

# ---- 1. l'Italie divisée : attente, cordes graves
section(0.0, S['titre'], ['Em', 'C', 'Am', 'B'], bar=2.5, layers=('pad', 'low'), vel=0.55)
accent(q(S['titre']), 0.9)
melody(S['titre'] + 0.6, THEME, ch=5, vel=66)
# ---- 2. Nice, Mazzini : harpe ; condamnation et exil : trémolo
section(S['titre'] + 2.5, S['origines'] + 12.0, ['Em', 'Am', 'D', 'G'], layers=('pad', 'harp'), vel=0.56)
section(S['origines'] + 12.0, S['ameriques'], ['Am', 'Em', 'C', 'B'], bar=2.5, layers=('pad', 'trem', 'low'), vel=0.6)
# ---- 3. les Amériques : flûte, harpe, horizon
section(S['ameriques'], S['risorgimento'], ['G', 'D', 'Em', 'C'], layers=('pad', 'harp', 'low'), vel=0.58)
melody(S['ameriques'] + 2.0, THEME, ch=12, vel=62)
# ---- 4. 1848, le Risorgimento : pulsation ; les quatre hommes : cor
section(S['risorgimento'], S['mille'], ['Em', 'C', 'G', 'B'], layers=('pad', 'low', 'ost'), vel=0.64)
melody(S['risorgimento'] + 13.0, [(64, 1.0), (67, 1.0), (71, 1.0), (72, 1.0), (71, 2.0)], ch=5, vel=62)
# ---- 5. l'expédition des Mille : marche, timbales
section(S['mille'], S['italie'], ['Em', 'G', 'D', 'B'], layers=('pad', 'low', 'ost', 'timp', 'march'), vel=0.68)
melody(S['mille'] + 5.0, THEME, ch=4, vel=60)
# ---- 6. Teano, l'unité : éclaircie en sol majeur
section(S['italie'], S['france'], ['G', 'C', 'D', 'G'], layers=('pad', 'harp', 'low', 'horn'), vel=0.62)
melody(S['italie'] + 11.0, THEME_MAJ, ch=5, vel=64)
# ---- 7. la France, 1870 : gravité
section(S['france'], S['heritage'], ['Em', 'Am', 'C', 'B'], bar=2.5, layers=('pad', 'trem', 'low'), vel=0.6)
# ---- 8. Caprera, puis l'héritage : retenue, thème large
section(S['heritage'], S['heritage'] + 7.5, ['Em', 'C', 'Am', 'B'], bar=2.5, layers=('pad', 'choir'), vel=0.52)
section(S['heritage'] + 7.5, S['essentiel'], ['G', 'D', 'Em', 'C'], layers=('pad', 'harp', 'low'), vel=0.58)
melody(S['heritage'] + 8.5, THEME_MAJ, ch=12, vel=60)
# ---- 9. fiche : pulsation légère, résolution en sol
section(S['essentiel'], END_CARD, ['G', 'Em', 'C', 'D'], layers=('pad', 'pizz', 'low'), vel=0.54)
for n in (43, 55, 62, 67, 71):
    note(q(END_CARD), 5.0, 0, n, 62); note(q(END_CARD), 5.0, 8, n + 12, 40)
note(q(END_CARD), 5.0, 2, 31, 64)

render_music()
