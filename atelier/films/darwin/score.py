"""Partition originale de Darwin (sections calées sur la voix off ; General MIDI, FluidR3, création de l'atelier).
Tonalité : ré majeur / si mineur (Victor Hugo était en do mineur). Un thème de la découverte (ré majeur, flûte puis
cordes), exposé sur les moqueurs, repris pour la sélection naturelle et pleinement orchestré sur les branches.
Arc : écran titre, curiosité du naturaliste → voyage et carte (harpe) → Londres, Gould, la question → élevage
(pizzicati) → l'île sans éleveur (suspension) → la sélection naturelle (pulsation qui grandit avec les générations)
→ 1858–1859 (cuivres retenus) → les branches (grand thème) → fiche apaisée, résolution en ré majeur."""
from music_lib import *

THEME = [(74, 1.0), (76, 0.5), (78, 0.5), (81, 1.5), (78, 0.5), (76, 1.0), (74, 1.0), (73, 1.5), (71, 0.5),
         (74, 2.0), (76, 1.0), (78, 1.0), (79, 1.0), (76, 1.0), (74, 2.0)]

# ---- 1. écran titre et moqueurs : curiosité
section(0.0, wt('intro', 'En'), ['D', 'Bm', 'G', 'A'], bar=2.0, layers=('pad', 'harp'), vel=0.62)
melody(0.6, THEME[:6], ch=12, vel=60)
# ---- carte : le voyage
section(wt('intro', 'En'), S['gould'], ['Bm', 'G', 'D', 'A'], layers=('pad', 'harp', 'low'), vel=0.66)
# ---- 2. Gould, puis la question de Darwin (suspension)
section(S['gould'], wt('gould', 'Darwin'), ['G', 'D', 'Em', 'A'], layers=('pad', 'low', 'pizz'), vel=0.64)
section(wt('gould', 'Darwin'), S['pigeons'], ['Bm', 'G', 'Em', 'Gb'], bar=2.5, layers=('pad', 'trem'), vel=0.58)
# ---- 3. les pigeons des éleveurs : légèreté
section(S['pigeons'], S['ile'], ['D', 'G', 'A', 'D'], layers=('pad', 'pizz', 'harp'), vel=0.66)
# ---- 4. sur une île, pas d'éleveur : question en suspens
section(S['ile'], S['selection'], ['Bm', 'Em'], bar=2.0, layers=('pad',), vel=0.52)
# ---- 5. la sélection naturelle : pulsation qui s'affirme au fil des générations
section(S['selection'], wt('selection', 'Si'), ['Bm', 'G', 'D', 'A'], layers=('pad', 'low', 'harp'), vel=0.64)
section(wt('selection', 'Si'), S['lactose'], ['D', 'A', 'Bm', 'G'], layers=('pad', 'low', 'ost', 'horn'), vel=0.76)
melody(wt('selection', 'Si') + 1.0, THEME[:9], ch=11, vel=66)
# ---- 5 bis. chez l'être humain : la traite (pastoral), puis la haute altitude (souffle, harpe)
section(S['lactose'], S['altitude'], ['G', 'D', 'Em', 'A'], layers=('pad', 'pizz', 'harp'), vel=0.6)
section(S['altitude'], wt('altitude', 'Au', 2), ['Bm', 'G', 'Em', 'Gb'], bar=2.5, layers=('pad', 'trem', 'low'), vel=0.58)
section(wt('altitude', 'Au', 2), S['wallace'], ['D', 'A', 'Bm', 'G'], layers=('pad', 'low', 'harp'), vel=0.66)
# ---- 6. 1858–1859 : la communication, le livre
section(S['wallace'], S['branches'], ['G', 'D', 'Em', 'A'], layers=('pad', 'low', 'horn', 'timp'), vel=0.72)
# ---- 7. les branches : le grand thème
section(S['branches'], S['creation'], ['D', 'A', 'Bm', 'G'], layers=('pad', 'low', 'horn', 'harp', 'choir'), vel=0.8)
melody(wt('branches', 'Suis-les'), THEME, ch=11, vel=72)
# ---- 7 bis. l'idée admise (retenue, choeur), puis l'être humain : le thème revient, apaisé
section(S['creation'], S['humain'], ['Em', 'Bm', 'G', 'A'], bar=2.5, layers=('pad', 'choir'), vel=0.56)
section(S['humain'], S['essentiel'], ['D', 'Bm', 'G', 'A'], layers=('pad', 'low', 'harp', 'horn'), vel=0.7)
melody(wt('humain', 'Dans'), THEME[:6], ch=11, vel=64)
# ---- 8. ce qu'il faut retenir : pulsation légère, résolution en ré majeur
section(S['essentiel'], END_CARD, ['D', 'Bm', 'G', 'A'], layers=('pad', 'pizz', 'low'), vel=0.58)
for n in (50, 54, 57, 62, 66):
    note(q(END_CARD), 5.0, 0, n, 66); note(q(END_CARD), 5.0, 7, n + 12, 44)
note(q(END_CARD), 5.0, 2, 38, 68)

render_music()
