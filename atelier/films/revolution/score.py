"""Partition originale de « La Révolution française — Dix ans qui ont changé le monde » (General MIDI, FluidR3, création
de l'atelier). Ton : ré mineur vers ré majeur. Un thème bref, ascendant puis retombant (cor), exposé au titre, repris
pour 1789 (cordes), en marche pour la guerre et Bonaparte, en pleine lumière pour l'héritage, apaisé pour la fiche.
Arc : la monarchie (cordes graves, solennité) → titre (accent) → ordres et crise (pulsation sourde) → Lumières (harpe,
flûte) → 1789 (montée, timbales à la Bastille) → août 1789 (éclaircie) → Varennes (trémolo) → guerre et République
(marche) → exécution, Terreur (gravité, pulsation grave) → Thermidor (retombée) → Directoire (attente) → Brumaire
(cuivres) → héritage (thème large) → limites (retenue) → diffusion (thème) → fiche, résolution en ré."""
from music_lib import *

def accent(t, vel=1.0):
    v = lambda x: int(min(127, x * vel))
    for n in (38, 50, 57, 62, 65):
        note(t, 3.0, 0, n, v(80))
    note(t, 3.2, 2, 26, v(90)); note(t, 2.4, 8, 74, v(70)); note(t, 0.5, 6, 38, v(96))

THEME = [(62, 1.0), (65, 0.5), (69, 0.5), (74, 1.5), (72, 0.5), (70, 1.0), (69, 1.0), (65, 2.0)]
THEME_MAJ = [(62, 1.0), (66, 0.5), (69, 0.5), (74, 1.5), (73, 0.5), (71, 1.0), (69, 1.0), (66, 2.0)]

# ---- 1. ouverture et monarchie : solennité, cordes graves
section(0.0, S['titre'], ['Dm', 'Bb', 'Gm', 'A'], bar=2.5, layers=('pad', 'low'), vel=0.55)
accent(q(S['titre']), 0.9)
melody(S['titre'] + 0.6, THEME, ch=5, vel=66)
section(S['titre'] + 2.5, S['ordres'], ['Dm', 'Gm', 'C', 'F'], bar=2.5, layers=('pad', 'low', 'horn'), vel=0.56)
# ---- 2. ordres et crise : pulsation sourde
section(S['ordres'], S['lumieres'], ['Dm', 'Bb', 'Gm', 'A'], layers=('pad', 'low', 'ost'), vel=0.6)
# ---- 3. les Lumières : harpe, flûte
section(S['lumieres'], S['etats'], ['F', 'C', 'Dm', 'Bb'], layers=('pad', 'harp', 'low'), vel=0.56)
melody(S['lumieres'] + 4.0, THEME, ch=12, vel=60)
# ---- 4. 1789 : États généraux, Jeu de paume (montée), Bastille (timbales)
section(S['etats'], S['bastille'], ['Dm', 'F', 'C', 'A'], layers=('pad', 'low', 'ost'), vel=0.62)
melody(S['assemblee'] + 2.0, THEME, ch=5, vel=62)
section(S['bastille'], S['aout'], ['Dm', 'Bb', 'C', 'A'], layers=('pad', 'low', 'ost', 'timp'), vel=0.68)
# ---- 5. août et octobre 1789 : éclaircie
section(S['aout'], S['varennes'], ['F', 'C', 'Bb', 'C'], layers=('pad', 'harp', 'low', 'horn'), vel=0.6)
melody(S['aout'] + 3.5, THEME_MAJ, ch=5, vel=60)
# ---- 6. Varennes, la monarchie constitutionnelle : trémolo, incertitude
section(S['varennes'], S['guerre'], ['Dm', 'Gm', 'Bb', 'A'], bar=2.5, layers=('pad', 'trem', 'low'), vel=0.58)
# ---- 7. la guerre, le 10 août, la République : marche
section(S['guerre'], S['execution'], ['Dm', 'C', 'Bb', 'A'], layers=('pad', 'low', 'ost', 'timp', 'march'), vel=0.66)
melody(S['republique'] + 0.5, THEME, ch=4, vel=60)
# ---- 8. l'exécution, la République menacée, la Terreur : gravité
section(S['execution'], S['menaces'], ['Dm', 'Gm', 'Dm', 'A'], bar=2.5, layers=('pad', 'trem', 'low'), vel=0.6)
section(S['menaces'], S['thermidor'], ['Dm', 'Bb', 'Gm', 'A'], layers=('pad', 'low', 'ost', 'timp'), vel=0.62)
# ---- 9. Thermidor : retombée ; le Directoire : attente
section(S['thermidor'], S['directoire'] - 1.5, ['Gm', 'Dm', 'Bb', 'A'], bar=2.5, layers=('pad', 'trem', 'low'), vel=0.56)
section(S['directoire'] - 1.5, S['brumaire'], ['Dm', 'F', 'Gm', 'A'], layers=('pad', 'harp', 'low'), vel=0.54)
# ---- 10. Brumaire : cuivres
section(S['brumaire'], S['heritage'], ['Dm', 'Bb', 'C', 'A'], layers=('pad', 'low', 'ost', 'march', 'horn'), vel=0.64)
# ---- 11. héritage : thème large en ré majeur ; limites : retenue ; diffusion : thème
section(S['heritage'], S['limites'], ['D', 'G', 'A', 'D'], layers=('pad', 'harp', 'low', 'horn'), vel=0.6)
melody(S['heritage'] + 1.0, THEME_MAJ, ch=5, vel=62)
section(S['limites'], S['diffusion'], ['Bm', 'G', 'Em', 'A'], bar=2.5, layers=('pad', 'choir'), vel=0.52)
section(S['diffusion'], S['essentiel'], ['D', 'A', 'Bm', 'G'], layers=('pad', 'harp', 'low'), vel=0.58)
melody(S['diffusion'] + 1.0, THEME_MAJ, ch=12, vel=60)
# ---- 12. fiche : pulsation légère, résolution en ré
section(S['essentiel'], END_CARD, ['D', 'Bm', 'G', 'A'], layers=('pad', 'pizz', 'low'), vel=0.54)
for n in (38, 50, 57, 62, 66):
    note(q(END_CARD), 5.0, 0, n, 62); note(q(END_CARD), 5.0, 8, n + 12, 40)
note(q(END_CARD), 5.0, 2, 26, 64)

render_music()
