"""Partition originale des Croisades (sections calées sur la voix off ; General MIDI, FluidR3, création de l'atelier).
Tonalité : mi mineur, couleur modale (accords de ré et do majeurs, cadences sans sensible). Un thème de marche
(cor puis cordes), exposé au départ, repris pour la troisième croisade, assombri pour Constantinople.
Arc : départ des croisés et titre (impact) → l'appel (choeur, retenue) → siège et prise (timbales) → les États
(harpe) → Saladin (suspension) → Richard (cuivres) → Constantinople (tension, impact sur 1204) → Louis IX (plainte)
→ fin des États (retenue) → fiche apaisée, résolution en mi."""
from music_lib import *

def impact(t, vel=1.0):
    v = lambda x: int(min(127, x * vel))
    for n in (40, 52, 59, 64):
        note(t, 2.6, 4, n, v(96)); note(t, 3.0, 0, n + 12, v(76))
    note(t, 3.0, 2, 28, v(100)); note(t, 0.6, 6, 40, v(127))
    note(t, 2.0, 9, 49, v(100)); note(t, 0.5, 9, 36, v(118))
    for n in (64, 67, 71):
        note(t, 2.8, 7, n, v(76))

THEME = [(64, 1.0), (67, 0.5), (69, 0.5), (71, 1.5), (69, 0.5), (67, 1.0), (66, 1.0), (64, 2.0),
         (62, 1.0), (64, 0.5), (66, 0.5), (67, 1.5), (66, 0.5), (64, 2.0)]
T_TITRE = wt('intro', 'sillage.', end=True) + 0.15

# ---- 1. départ des croisés, montée vers le titre
section(0.0, T_TITRE, ['Em', 'D', 'C', 'D'], layers=('pad', 'low', 'march'), vel=0.66)
melody(1.0, THEME[:8], ch=5, vel=62)
impact(q(T_TITRE), 0.95)
section(T_TITRE + 2.0, S['appel'], ['Em'], layers=('pad',), vel=0.5)
# ---- 2. l'appel : Byzance, Clermont, Jérusalem (choeur, retenue)
section(S['appel'], wt('appel', 'Urbain', 2), ['Em', 'C', 'D', 'Em'], bar=2.5, layers=('pad', 'low', 'harp'), vel=0.6)
section(wt('appel', 'Urbain', 2), S['prise'], ['Am', 'Em', 'C', 'B'], bar=2.5, layers=('pad', 'choir'), vel=0.58)
# ---- 3. siège et prise de Jérusalem
section(S['prise'], S['etats'], ['Em', 'C', 'Am', 'B'], layers=('pad', 'low', 'ost16', 'timp'), vel=0.8)
# ---- 4. les États latins
section(S['etats'], S['saladin'], ['G', 'D', 'Em', 'C'], layers=('pad', 'harp', 'low'), vel=0.64)
# ---- 5. Saladin : le rapport de force change
section(S['saladin'], S['richard'], ['Em', 'Am', 'C', 'B'], bar=2.5, layers=('pad', 'trem', 'low'), vel=0.68)
# ---- 6. Richard, la troisième croisade : le thème revient aux cuivres, puis l'accord
section(S['richard'], wt('richard', 'Les', 1), ['Em', 'D', 'C', 'D'], layers=('pad', 'low', 'brass', 'timp'), vel=0.76)
melody(wt('richard', 'Parmi') , THEME[:8], ch=5, vel=70)
section(wt('richard', 'Les', 1), S['constantinople'], ['G', 'D', 'C', 'G'], layers=('pad', 'harp'), vel=0.6)
# ---- 7. Constantinople : détour, tension, sac de la ville
section(S['constantinople'], wt('constantinople', '1204,') - 0.1, ['Em', 'C', 'Am', 'B'], layers=('pad', 'low', 'pizz', 'ost'), vel=0.7)
impact(q(wt('constantinople', '1204,') - 0.05), 0.9)
section(wt('constantinople', '1204,') + 1.5, S['louis'], ['Em', 'C', 'Am', 'B'], layers=('trem', 'low', 'choir'), vel=0.72)
# ---- 8. Louis IX : plainte
section(S['louis'], S['fin'], ['Am', 'Em', 'C', 'B'], bar=2.5, layers=('pad', 'low', 'harp'), vel=0.62)
melody(wt('louis', 'Vingt'), [(64, 2.0), (62, 1.0), (60, 1.0), (59, 3.0)], ch=11, vel=66)
# ---- 9. fin des États croisés : retenue
section(S['fin'], S['essentiel'], ['Em', 'C', 'Am', 'Em'], bar=2.5, layers=('pad', 'choir', 'low'), vel=0.6)
# ---- 10. ce qu'il faut retenir : pulsation légère, résolution en mi
section(S['essentiel'], END_CARD, ['Em', 'C', 'G', 'D'], layers=('pad', 'pizz', 'low'), vel=0.56)
for n in (52, 59, 64, 67, 71):
    note(q(END_CARD), 5.0, 0, n, 64); note(q(END_CARD), 5.0, 7, n + 12, 42)
note(q(END_CARD), 5.0, 2, 40, 66)

render_music()
