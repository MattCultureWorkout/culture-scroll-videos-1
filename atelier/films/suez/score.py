"""Partition originale du « Canal de Suez — Le raccourci qui a changé la carte du monde » (General MIDI, FluidR3,
création de l'atelier). Ré mineur vers fa majeur. Sobriété du sound design (Guidelines V1.17 § 11) : aucun impact
orchestral ; la voix reste au premier plan (baisse automatique dans mix.py).
Arc : le canal bloqué (pulsation retenue) → titre (thème au cor) → la route du Cap (harpe, horizon) → Lesseps et le
chantier (cordes, pulsation de travail) → l'ouverture (éclaircie en fa majeur, flûte) → la compagnie et 1956 (tension,
trémolo, timbale discrète) → la fermeture (gravité) → aujourd'hui (thème large) → fiche, résolution en ré."""
from music_lib import *

THEME = [(62, 1.0), (65, 0.5), (69, 0.5), (74, 1.5), (72, 0.5), (70, 1.0), (69, 1.0), (65, 2.0)]
THEME_MAJ = [(65, 1.0), (69, 0.5), (72, 0.5), (77, 1.5), (76, 0.5), (74, 1.0), (72, 1.0), (69, 2.0)]

# ---- accroche : le canal bloqué
section(0.0, S['titre'], ['Dm', 'Bb', 'Gm', 'A'], bar=2.5, layers=('pad', 'low', 'ost'), vel=0.55)
# ---- titre : thème au cor
section(S['titre'], S['cap'], ['Dm', 'F', 'C', 'A'], bar=1.75, layers=('pad', 'low', 'horn'), vel=0.6)
melody(S['titre'] + 0.3, THEME, ch=5, vel=62)
# ---- la route du Cap : harpe, horizon
section(S['cap'], S['projet'], ['Dm', 'C', 'Bb', 'A'], layers=('pad', 'harp', 'low'), vel=0.56)
# ---- Lesseps, puis le chantier : pulsation de travail
section(S['projet'], S['chantier'], ['F', 'C', 'Dm', 'Bb'], layers=('pad', 'harp', 'low'), vel=0.56)
section(S['chantier'], S['ouverture'], ['Dm', 'Bb', 'C', 'A'], layers=('pad', 'low', 'ost'), vel=0.62)
# ---- l'ouverture, 1869 : éclaircie en fa majeur
section(S['ouverture'], S['crise'], ['F', 'C', 'Dm', 'Bb'], layers=('pad', 'harp', 'low', 'horn'), vel=0.6)
melody(S['ouverture'] + 1.0, THEME_MAJ, ch=12, vel=60)
# ---- la compagnie, 1956 et la crise : tension contenue
section(S['crise'], wt('crise', '1956,') - 0.3, ['Dm', 'Gm', 'Bb', 'A'], layers=('pad', 'low', 'pizz'), vel=0.56)
section(wt('crise', '1956,') - 0.3, S['fermeture'], ['Dm', 'Eb', 'Dm', 'A'], bar=2.5, layers=('pad', 'low', 'trem'), vel=0.64)
# ---- la fermeture, 1967-1975 : gravité
section(S['fermeture'], S['aujourdhui'], ['Gm', 'Dm', 'Bb', 'A'], bar=2.5, layers=('pad', 'low', 'choir'), vel=0.54)
# ---- aujourd'hui : thème large
section(S['aujourdhui'], S['retenir'], ['F', 'C', 'Dm', 'Bb'], layers=('pad', 'harp', 'low', 'ost'), vel=0.6)
melody(S['aujourdhui'] + 4.0, THEME_MAJ, ch=5, vel=58)
# ---- fiche : pulsation légère, résolution en ré
section(S['retenir'], END_CARD, ['Dm', 'Bb', 'F', 'A'], layers=('pad', 'pizz', 'low'), vel=0.52)
for n in (38, 50, 57, 62, 65):
    note(q(END_CARD), 5.0, 0, n, 60); note(q(END_CARD), 5.0, 8, n + 12, 38)
note(q(END_CARD), 5.0, 2, 26, 62)

render_music()
