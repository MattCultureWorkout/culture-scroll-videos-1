# Atelier vidéo Culture Workout

Pipeline qui produit une capsule documentaire verticale (1080×1920, 30 fps) à partir d'un texte de voix off :
voix de synthèse française synchronisée mot à mot, œuvres d'époque avec mouvements de caméra, cartes animées,
dates et graphiques, sous-titres dynamiques, musique orchestrale, puis publication dans l'appli Culture Scroll.

Premier film réalisé : **Napoléon Bonaparte** (`film.py` est son découpage complet, à prendre comme modèle).

## Installation (nouvelle session)

```bash
git clone --depth 1 https://github.com/MattCultureWorkout/culture-scroll-videos-1 /home/claude/culture-scroll-videos-1
bash /home/claude/culture-scroll-videos-1/atelier/setup.sh
```

Tout le travail se fait ensuite dans `/home/claude/work` (les chemins sont codés en dur dans les scripts).

## Fichiers

| Fichier | Rôle |
|---|---|
| `script.py` | Texte de la voix off, scène par scène (`SCENES`), et corrections de prononciation (`SPOKEN`). |
| `voice.py` | Synthèse Piper (voix fr_FR-tom-medium) + minutage de chaque mot → `vo/<scène>.wav`, `vo/timing.json`. Argument : vitesse (0.80 = rythme retenu). |
| `lib.py` | Polices, traitements d'image (sépia, froid, couleur), caméra, textes, rendu des cartes. |
| `engine.py` | Minutage global (`wt(scène, mot)`), plans, surimpressions (dates, étiquettes, titres, crédits), sous-titres, compositeur. |
| `maps.py` | Cartes animées (Mercator, littoraux Natural Earth, marqueurs, itinéraires). |
| `film.py` | **Le découpage du film** : plans, cartes, graphiques et surimpressions calés sur les mots. C'est le seul fichier à réécrire pour un nouveau sujet. |
| `render.py` | `python3 render.py frames 12.5 40` (images de contrôle) / `python3 render.py video 300` (rendu complet en segments, 2 processus). Change `OUT` pour repartir de zéro. |
| `music.py` | Partition orchestrale par sections (MIDI → FluidSynth). Réécrire la liste des sections pour chaque film. |
| `mix.py` | Voix + musique (baisse automatique sous la voix) + effets (souffles aux transitions, impacts sur les dates), normalisation −14 LUFS. |
| `europe1812.geojson` | Frontières de 1812 (Empire, États satellites, Russie) extraites de Cliopatria. |
| `caps.py` | Liste les illustrations d'un livre Gutenberg avec leur légende : `python3 caps.py livre/xxx-h/xxx-h.htm`. |

## Chaîne de production d'une capsule

1. **Texte** dans `script.py`. Vérifier la prononciation des mots difficiles avec `voice.phonemize()` ; corriger via `SPOKEN` (texte) ou `FIX` dans `voice.py` (phonèmes, ex. Waterloo).
2. `python3 voice.py 0.80` → durée totale affichée. ~500 mots ≈ 2 min 50.
3. **Images** dans `/home/claude/work/src` (voir « Trouver des images »).
4. **Découpage** : réécrire `film.py`. Chaque plan est calé sur un mot avec `wt('scène', 'mot', occurrence)`.
   Attention : la recherche est exacte d'abord (« à » et « À » donnent la même clé `a`) ; utiliser un mot distinctif.
   `python3 film.py` signale les trous et chevauchements de plans.
5. **Contrôle** : `python3 render.py frames ...` sur les moments chargés, puis regarder les images.
6. `python3 music.py && python3 mix.py`
7. `python3 render.py video 300`, puis assembler :
   ```bash
   ffmpeg -i out/video_silent.mp4 -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 9M -maxrate 12M -bufsize 18M \
     -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart <Titre>.mp4
   ```
8. **Version appli** (720p, ~40 Mo) + affiche :
   ```bash
   ffmpeg -i <Titre>.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -crf 25 -maxrate 1800k -bufsize 3600k \
     -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart <slug>.mp4
   ```
9. **Publication** : déposer `<slug>.mp4` et `<slug>.jpg` dans `videos/` de **ce dépôt** (`culture-scroll-videos-1`),
   puis ajouter l'entrée dans la liste `B` de `index.html` du dépôt `MattCultureWorkout/culture-scroll` avec
   `mp4:'https://mattcultureworkout.github.io/culture-scroll-videos-1/videos/<slug>.mp4'` et `poster:` idem en .jpg,
   plus `r` (à retenir), `key` (date clé) et `q` (question de quiz). Le lecteur vertical gère les entrées `mp4`.
   Fichiers < 100 Mo ; dépôt < 1 Go (≈ 20 vidéos) → ensuite créer `culture-scroll-videos-2` (l'utilisateur doit le créer et donner l'accès à l'appli Claude).

## Trouver des images (contrainte réseau)

Depuis l'espace de travail, **seuls github.com et raw.githubusercontent.com sont joignables** (pas Wikimedia, musées, Gutenberg direct).
Sources qui marchent :
- **GITenberg** (miroirs GitHub des livres Gutenberg, illustrations incluses) :
  `git clone --depth 1 https://github.com/GITenberg/<Titre-avec-tirets>_<numéro>`. Le nom suit le titre Gutenberg complet ;
  tester avec `git ls-remote`. Ex. utilisés : `The-Story-of-Napoleon_50910`, `The-Napoleon-Gallery-or-Illustrations-of-the-life-and-times-of-the-emperor-of-France_57483`,
  `The-Mentor-Napoleon-Bonaparte-Serial-No-38_49810` (gravures haute définition), `Napoleon-s-Russian-Campaign-of-1812_57185`,
  `Twenty-Centuries-of-Paris_63570`, `A-Wanderer-in-Paris_37937`, `Nooks-and-Corners-of-Old-Paris_40306`, `The-Story-of-Wellington_50434`.
  Trouver le numéro avec une recherche web « gutenberg <sujet> illustrated ».
- Dépôts GitHub publics contenant une image précise (recherche web `site:github.com ...`).
- Données : Cliopatria (`Seshat-Global-History-Databank/cliopatria`) pour les frontières historiques d'une année donnée ;
  npm `world-atlas` pour les littoraux et frontières actuelles.

Règles éditoriales :
- Chaque œuvre porte un crédit (artiste · titre · date) ; une œuvre postérieure à l'événement est datée pour qu'on ne la prenne pas pour un document d'époque.
- Cartes et graphiques sont marqués « Carte animée » / « Animation ».
- Recadrer les planches qui portent une légende imprimée (cas des planches du Mentor).
- Pas de photo de personne réelle récente ; uniquement domaine public.
- Vérifier tout chiffre ajouté à l'écran (recherche web) avant de l'afficher.

## Leçons du premier film

- Voix : Piper fr_FR-tom-medium, vitesse 0.80, pauses 0,28 s entre phrases ; on ne peut pas écouter le rendu, faire valider le son par l'utilisateur.
- Cartes : toujours découper les polygones à la zone visible (shapely) sinon les terres s'inversent ; changer le dossier de cache (`maps_vN`) après modification.
- Texte sur gravures claires : les dates et étiquettes ont un halo sombre (`halo()` dans engine.py).
- Rendu complet ≈ 7 à 8 min pour 3 min de film avec 2 processus ; segments déjà rendus réutilisés si `OUT` inchangé.
- Ne pas utiliser `rm` avec un joker sur des chemins relatifs (bloqué) : changer plutôt de dossier de sortie.
