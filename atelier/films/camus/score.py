"""Partition originale d'« Albert Camus — Face à l'absurde » (General MIDI, FluidR3, création de l'atelier).
Ton : ré mineur, couleur méditerranéenne et sobre (harpe, flûte, cordes en retenue, violoncelle solo).
Un thème bref (flûte), exposé avec l'Algérie, repris au violoncelle pour l'absurde puis apaisé pour la fiche.
Arc : Sisyphe (pédale grave) → titre (accent doux) → enfance algérienne (harpe, flûte) → école → la question
(suspension) → routine (pizzicati réguliers, la mécanique des jours) → l'absurde (violoncelle, dépouillement)
→ L'Étranger (trémolo, tension retenue) → Résistance et La Peste (cordes graves, pulsation) → la réponse
(éclaircie) → Nobel (retenue, noir) → « il faut imaginer Sisyphe heureux » (lumière) → fiche, résolution en ré."""
from music_lib import *

def accent(t, vel=1.0):
    v = lambda x: int(min(127, x * vel))
    for n in (38, 50, 57, 62, 65):
        note(t, 3.0, 0, n, v(80))
    note(t, 3.2, 2, 26, v(90)); note(t, 2.4, 8, 74, v(70)); note(t, 0.5, 6, 38, v(96))

THEME = [(69, 1.0), (70, 0.5), (69, 0.5), (67, 1.0), (65, 1.0), (64, 1.5), (65, 0.5), (62, 2.0)]

# ---- 1. Sisyphe : pédale grave, attente
section(0.0, S['titre'], ['Dm', 'Bb', 'Gm', 'A'], bar=2.5, layers=('pad', 'low'), vel=0.55)
accent(q(S['titre']), 0.85)
# ---- 2. enfance en Algérie : harpe, thème à la flûte
section(S['titre'] + 2.0, S['ecole'], ['Dm', 'Gm', 'C', 'F'], layers=('pad', 'harp'), vel=0.56)
melody(S['enfance'] + 1.0, THEME, ch=12, vel=64)
section(S['ecole'], S['question'], ['F', 'C', 'Dm', 'A'], layers=('pad', 'harp', 'low'), vel=0.58)
# ---- 3. la question : suspension
section(S['question'], S['routine'], ['Gm', 'Dm', 'Bb', 'A'], bar=2.5, layers=('pad', 'trem'), vel=0.56)
# ---- 4. la routine : mécanique des jours (pizzicati réguliers)
section(S['routine'], S['absurde'], ['Dm', 'Dm', 'Gm', 'A'], layers=('pad', 'pizz', 'low'), vel=0.6)
# ---- 5. l'absurde : dépouillement, violoncelle
section(S['absurde'], S['etranger'], ['Dm', 'Bb', 'Gm', 'A'], bar=2.5, layers=('pad',), vel=0.5)
melody(S['absurde'] + 1.0, [(62, 1.5), (65, 0.5), (64, 1.0), (62, 1.0), (61, 3.0)], ch=11, vel=64)
# ---- 6. L'Étranger : tension retenue
section(S['etranger'], S['resistance'], ['Dm', 'Gm', 'Bb', 'A'], bar=2.5, layers=('pad', 'trem', 'low'), vel=0.6)
# ---- 7. Résistance, Combat, La Peste : pulsation grave
section(S['resistance'], S['peste'], ['Dm', 'C', 'Bb', 'A'], layers=('pad', 'low', 'ost'), vel=0.66)
section(S['peste'], S['reponse'], ['Dm', 'Gm', 'Bb', 'A'], layers=('pad', 'low', 'ost', 'timp'), vel=0.68)
# ---- 8. la réponse : éclaircie, solidarité
section(S['reponse'], S['nobel'], ['F', 'C', 'Bb', 'F'], layers=('pad', 'harp', 'low'), vel=0.6)
melody(S['reponse'] + 2.0, THEME, ch=12, vel=60)
# ---- 9. Nobel, puis l'accident : retenue
section(S['nobel'], S['heureux'], ['Bb', 'F', 'Gm', 'A'], bar=2.5, layers=('pad', 'choir'), vel=0.54)
# ---- 10. « il faut imaginer Sisyphe heureux » : lumière
section(S['heureux'], S['essentiel'], ['Dm', 'Bb', 'F', 'C'], layers=('pad', 'harp'), vel=0.58)
melody(S['heureux'] + 1.5, [(69, 1.0), (70, 0.5), (72, 0.5), (74, 2.0), (72, 1.0), (69, 2.0)], ch=11, vel=62)
# ---- 11. fiche : pulsation légère, résolution en ré
section(S['essentiel'], END_CARD, ['Dm', 'Bb', 'F', 'A'], layers=('pad', 'pizz', 'low'), vel=0.54)
for n in (50, 57, 62, 65, 69):
    note(q(END_CARD), 5.0, 0, n, 62); note(q(END_CARD), 5.0, 8, n + 12, 40)
note(q(END_CARD), 5.0, 2, 38, 64)

render_music()
