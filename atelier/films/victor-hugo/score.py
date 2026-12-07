"""Partition originale de Victor Hugo (sections calées sur la voix off ; General MIDI, FluidR3, création de l'atelier).
Tonalité : do mineur / mi bémol majeur (Napoléon était en ré mineur). Un thème de Hugo (mi bémol majeur) exposé dans
la jeunesse, repris en mineur pendant l'exil et pleinement orchestré pour Les Misérables et le Panthéon.
Arc : cortège funèbre → élan romantique → bataille d'Hernani → mystère gothique → tension sociale → engagement →
menace du coup d'État → exil (mer, violoncelle) → colère des Châtiments → deuil intime → grand thème → triomphe du
retour → hommage national → fiche apaisée, résolution en mi bémol majeur."""
from music_lib import *

def impact(t, vel=1.0, big=True):
    """Impact orchestral sur do (les impacts de music_lib sont en ré)."""
    v = lambda x: int(min(127, x * vel))
    for n in (36, 48, 55, 60):
        note(t, 2.6, 4, n, v(96)); note(t, 3.0, 0, n + 12, v(76))
    note(t, 3.0, 2, 24, v(100)); note(t, 0.6, 6, 36, v(127))
    note(t, 2.0, 9, 49, v(100)); note(t, 0.5, 9, 36, v(118))
    if big:
        for n in (60, 63, 67):
            note(t, 2.8, 7, n, v(76))

# Thème de Hugo (durées en secondes, mesures de 2 s : Eb, Bb, Cm, Ab, Eb, Bb, Cm/Ab, Eb)
THEME = [(67, 1.0), (70, 0.5), (67, 0.5), (65, 1.5), (62, 0.5), (63, 1.0), (67, 1.0), (72, 1.5), (70, 0.5),
         (67, 2.0), (65, 1.0), (62, 1.0), (60, 1.0), (63, 1.0), (63, 2.0)]
# Variante mineure (exil) : Cm, Ab, Fm, G
THEME_MIN = [(63, 1.0), (62, 0.5), (60, 0.5), (60, 1.5), (63, 0.5), (65, 1.0), (63, 1.0), (62, 2.0),
             (63, 1.0), (62, 0.5), (60, 0.5), (60, 1.5), (56, 0.5), (65, 2.0)]

# ---- 1. ouverture : cortège funèbre, montée vers le titre
section(0.0, wt('intro', 'Comment') - 0.2, ['Cm', 'Ab', 'Eb', 'Bb'], bar=2.5, layers=('pad', 'low', 'trem'), vel=0.62)
section(wt('intro', 'Comment') - 0.2, wt('titre', 'Victor') - 0.1, ['Ab', 'Bb', 'Cm', 'G'], layers=('pad', 'low', 'ost', 'roll'), vel=0.8)
impact(q(wt('titre', 'Victor') - 0.05), 1.0)
section(wt('titre', 'Victor') + 2.0, S['jeunesse'], ['Cm'], layers=('pad',), vel=0.55)

# ---- 2. jeunesse : élan romantique, exposition du thème
section(S['jeunesse'], S['hernani'], ['Eb', 'Bb', 'Cm', 'Ab'], layers=('pad', 'harp', 'low'), vel=0.7)
melody(S['jeunesse'], THEME, ch=12, vel=58)

# ---- 3. Hernani : la bataille
section(S['hernani'], S['notredame'], ['Cm', 'Ab', 'Eb', 'G'], layers=('pad', 'low', 'ost16', 'timp', 'brass'), vel=0.85)

# ---- 4. Notre-Dame : mystère gothique
section(S['notredame'], S['politique'], ['Fm', 'Cm', 'Db', 'Ab'], bar=2.5, layers=('pad', 'choir', 'low', 'harp'), vel=0.66)

# ---- 5. politique : la société qui change, tension sociale
section(S['politique'], wt('politique', 'mais', 2), ['Cm', 'Ab', 'Fm', 'G'], layers=('pad', 'low', 'pizz', 'ost'), vel=0.72)
section(wt('politique', 'mais', 2), S['depute'], ['Fm', 'Cm'], bar=2.0, layers=('pad', 'low'), vel=0.55)
melody(wt('politique', 'mais', 2), [(53, 2.0), (55, 1.0), (51, 1.0), (53, 2.0), (48, 2.0)], ch=11, vel=66)

# ---- 6. député : engagement, noblesse
section(S['depute'], S['coup'], ['Ab', 'Eb', 'Fm', 'Bb'], layers=('pad', 'low', 'horn', 'harp'), vel=0.74)

# ---- 7. coup d'État : menace
section(S['coup'], wt('coup', 'organise') - 0.1, ['Cm', 'Ab', 'Fm', 'G'], layers=('trem', 'low', 'roll'), vel=0.72)
impact(q(wt('coup', 'organise') - 0.05), 0.92, big=False)
section(wt('coup', 'organise') + 0.9, S['exil'], ['Cm', 'Cm', 'Ab', 'G'], layers=('trem', 'low', 'timp', 'ost16'), vel=0.8)

# ---- 8. exil : la mer, le thème en mineur au violoncelle
section(S['exil'], S['chatiments'], ['Cm', 'Ab', 'Fm', 'G'], bar=2.0, layers=('pad', 'harp'), vel=0.58)
melody(S['exil'], THEME_MIN, ch=11, vel=74)

# ---- 9. Les Châtiments : la colère
section(S['chatiments'], S['contemplations'], ['Cm', 'Ab', 'Bb', 'G'], layers=('pad', 'low', 'ost16', 'brass', 'timp'), vel=0.86)

# ---- 10. Les Contemplations : le deuil intime
section(S['contemplations'], S['miserables'], ['Ab', 'Fm', 'Db', 'Eb'], bar=2.5, layers=('pad',), vel=0.5)
melody(S['contemplations'], [(72, 1.5), (68, 1.0), (65, 1.5), (68, 1.0), (65, 2.5), (67, 1.5), (70, 1.0)], ch=12, vel=54)

# ---- 11. Les Misérables : le grand thème
section(S['miserables'], S['retour'], ['Eb', 'Bb', 'Cm', 'Ab'], layers=('pad', 'low', 'horn', 'harp', 'choir'), vel=0.8)
melody(S['miserables'] + 2.0, THEME, ch=11, vel=72)

# ---- 12. retour : le triomphe
section(S['retour'], S['pantheon'], ['Eb', 'Bb', 'Ab', 'Bb'], layers=('pad', 'low', 'brass', 'timp', 'choir', 'ost'), vel=0.9)

# ---- 13. Panthéon : hommage national, puis héritage (thème)
section(S['pantheon'], wt('pantheon', 'laisse') - 0.4, ['Cm', 'Ab', 'Eb', 'Bb'], layers=('pad', 'low', 'choir', 'timp'), vel=0.8)
section(wt('pantheon', 'laisse') - 0.4, S['essentiel'], ['Eb', 'Bb', 'Cm', 'Ab'], layers=('pad', 'low', 'horn', 'harp'), vel=0.78)
melody(wt('pantheon', 'laisse') - 0.4, THEME[:10], ch=11, vel=70)

# ---- 14. ce qu'il faut retenir : pulsation légère, résolution en mi bémol majeur
section(S['essentiel'], END_CARD, ['Eb', 'Bb', 'Cm', 'Ab'], layers=('pad', 'pizz', 'low'), vel=0.6)
for n in (51, 55, 58, 63, 67):
    note(q(END_CARD), 5.0, 0, n, 68); note(q(END_CARD), 5.0, 7, n + 12, 46)
note(q(END_CARD), 5.0, 2, 39, 70)

render_music()
