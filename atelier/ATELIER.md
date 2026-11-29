# Atelier vidéo Culture Workout

Pipeline qui produit une capsule documentaire verticale (1080×1920, 30 fps) à partir d'un texte de voix off :
voix de synthèse française synchronisée mot à mot, œuvres d'époque avec mouvements de caméra, cartes animées,
dates et graphiques, sous-titres dynamiques, musique orchestrale, puis publication dans l'appli Culture Scroll.

Films réalisés (un dossier par film dans `films/`, à prendre comme modèles) :
- **napoleon** : le premier film, référence de style.
- **garibaldi** : cartes historiques recalées sur les côtes (`build_italie.py`), grille de quatre portraits, carte du monde.
- **revolution** : film long (5 min 20), graphiques explicatifs (population en 100 points, « un ordre = une voix »,
  les trois régimes), documents d'archives, frontières de 1792.

## Installation (nouvelle session)

```bash
git clone --depth 1 https://github.com/MattCultureWorkout/culture-scroll-videos-1 /home/claude/culture-scroll-videos-1
bash /home/claude/culture-scroll-videos-1/atelier/setup.sh
```

Le code reste dans le dépôt (lien `/home/claude/atelier`). Chaque film a son dossier `/home/claude/films/<slug>`
(texte, découpage, partition, images dans `src/`, voix dans `vo/`, rendu dans `out/`).
Toutes les commandes prennent le dossier du film dans la variable `CW_FILM` :

```bash
export CW_FILM=/home/claude/films/<slug>
```

## Fichiers

| Fichier | Rôle |
|---|---|
| `films/<slug>/script.py` | Texte de la voix off scène par scène (`SCENES`), prononciation (`SPOKEN` texte, `FIX` phonèmes), mots en couleur dans les sous-titres (`PHRASES`, `CYAN_WORDS`, `RED_WORDS`), pauses (`SCENE_GAP`), impacts sonores sur les dates (`BOOMS`). |
| `films/<slug>/film.py` | **Le découpage** : plans, cartes, graphiques et surimpressions calés sur les mots. Seul gros fichier à écrire pour un nouveau sujet. |
| `films/<slug>/score.py` | La partition : liste des sections musicales (accords, couches, impacts). |
| `voice.py` | Synthèse Piper (voix fr_FR-tom-medium) + minutage de chaque mot → `vo/<scène>.wav`, `vo/timing.json`. Argument : vitesse (0.80 = rythme de la collection). |
| `lib.py` | Polices, traitements d'image (sépia, froid, couleur), caméra, textes, rendu des cartes. |
| `engine.py` | Minutage global (`wt(scène, mot, occurrence)`), plans, surimpressions (dates, étiquettes, titres, crédits), sous-titres, compositeur. |
| `kit.py` | Briques réutilisables : `card`, `legend`, `text_lines`, `flag_shot` (drapeau tricolore), `quad_portraits`, `timeline_shot` (frise), `end_card` (écran final **sans signature**), `blur_bg`, `cam_path`… |
| `maps.py` | Cartes animées (Mercator, littoraux Natural Earth, marqueurs, itinéraires). |
| `render.py` | `python3 render.py frames 12.5 40` (images de contrôle) / `python3 render.py video 300` (rendu complet en segments, 2 processus). `CW_OUT` change le dossier de sortie. |
| `music.py` + `music_lib.py` | `python3 music.py` exécute `films/<slug>/score.py` (MIDI → FluidSynth). |
| `mix.py` | Voix + musique (baisse automatique sous la voix) + souffles aux transitions et impacts sur les dates, normalisation −14 LUFS. |
| `europe1812.geojson` | Frontières de 1812 (film Napoléon). Les autres films ont leurs propres fichiers de frontières. |
| `caps.py` | Liste les illustrations d'un livre Gutenberg avec leur légende : `python3 caps.py livre/xxx-h/xxx-h.htm`. |
| `outils/` | `cq.py` (recherche et téléchargement Wikimedia Commons), `commons.py`, `wmq.py` (file d'attente lente pour Commons), `sheet.py` (planche contact). |

## Chaîne de production d'une capsule

1. **Texte** dans `script.py`. Vérifier la prononciation des noms propres (`voice.phonemize()`), corriger via `SPOKEN` ou `FIX`.
   Pièges connus : « XIXe/XVIIIe » (écrire « dizneuvième » ; `FIX` pour « dix-huitième »), noms italiens (« Djouzèppé »),
   « Hitler » → « Hitleur », numéros de jours (« 2 juin » → « deux juin »).
2. `python3 voice.py 0.80` → durée affichée. ~500 mots ≈ 2 min 50 ; ~880 mots ≈ 5 min 10.
3. **Images** dans `$CW_FILM/src` (voir « Trouver des images »).
4. **Découpage** : écrire `film.py` en partant d'un film existant. Chaque plan est calé sur un mot avec `wt('scène', 'mot', occurrence)`.
   Attention : la recherche ignore majuscules et accents (« En » = « en », « Le » = « le ») : compter les occurrences ou viser un mot rare.
   `python3 film.py` signale trous, chevauchements et images manquantes.
5. **Contrôle** : `python3 render.py frames ...` sur les moments chargés, assembler une planche et regarder.
   Zones : sous-titres à y≈1340 ; étiquettes vers y≈1150 ; légendes de carte sous 1450 ; crédit en haut à gauche (y≈236).
6. `python3 music.py && python3 mix.py`
7. `CW_OUT=$CW_FILM/out_v1 python3 render.py video 300`, puis assembler :
   ```bash
   ffmpeg -i out_v1/video_silent.mp4 -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 9M -maxrate 12M -bufsize 18M \
     -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart <Titre>.mp4
   ```
8. **Version appli** (720p, ~40 Mo pour 3 min) + affiche :
   ```bash
   ffmpeg -i <Titre>.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -crf 25 -maxrate 1800k -bufsize 3600k \
     -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart <slug>.mp4
   ffmpeg -ss <t> -i <Titre>.mp4 -frames:v 1 -vf scale=720:1280 -q:v 3 <slug>.jpg
   ```
9. **Publication** : déposer `<slug>.mp4` et `<slug>.jpg` dans `videos/` de **ce dépôt** (`culture-scroll-videos-1`),
   puis ajouter l'entrée dans la liste `B` de `index.html` du dépôt `MattCultureWorkout/culture-scroll` avec
   `mp4:'https://mattcultureworkout.github.io/culture-scroll-videos-1/videos/<slug>.mp4'` et `poster:` idem en .jpg,
   plus `r` (à retenir), `key` (date clé) et `q` (question de quiz). Le lecteur vertical gère les entrées `mp4`.
   Fichiers < 100 Mo ; dépôt < 1 Go (≈ 20 vidéos) → ensuite créer `culture-scroll-videos-2` (l'utilisateur doit le créer et donner l'accès à l'appli Claude).

## Règles de la collection (depuis le film Révolution)

- **Aucune signature ni logo** : l'écran final montre titre, dates et phrase d'accroche, rien d'autre (`kit.end_card`).
- Chaque événement est daté ; dates structurantes en grand (`date_stamp`), les autres en étiquette.
- Le récapitulatif final (frise) n'est fait que si le brief le demande (Révolution : non).

## Trouver des images (contrainte réseau)

- **GitHub** est toujours joignable. **GITenberg** (miroirs des livres Gutenberg, illustrations incluses) :
  `git clone --depth 1 https://github.com/GITenberg/<Titre-avec-tirets>_<numéro>` ; chercher les dépôts avec
  `curl "https://api.github.com/search/repositories?q=<mots>+user:GITenberg"` (10 recherches/minute sans jeton).
  Sources utilisées : voir chaque film. Utiles pour plusieurs sujets :
  `The-Mentor-Napoleon-Bonaparte-Serial-No-38_49810` (planches HD), `Builders-of-United-Italy_43607` (portraits du Risorgimento),
  `Marie-Antoinette_69542` (Belloc, 1909 : nombreux **documents d'archives** de la Révolution),
  `The-French-Revolution-of-1789-As-Viewed-in-the-Light-of-Republican-Institutions_59162` (Abbott : ~90 gravures),
  `Jacques-Louis-David-and-the-French-Revolution_75887` (œuvres de David en HD), `The-French-Revolution-1789-1795_71688` (cartes),
  `The-life-of-Voltaire_56476`, `The-Makers-of-Modern-RomeIn-Four-Books_40135`.
- **Wikimedia Commons** (`upload.wikimedia.org`, `commons.wikimedia.org`) est autorisé dans les réglages, mais l'adresse
  de sortie partagée est souvent **bloquée par Wikimedia (HTTP 429)** pendant de longues périodes. Ne pas insister :
  `outils/wmq.py` fait une requête toutes les ~12 s et remet en file les échecs ; l'arrêter si tout répond 429,
  réessayer plus tard. `outils/cq.py search "requête"` pour trouver les noms exacts des fichiers.
- **Gallica** est derrière Cloudflare (403) : inutilisable depuis l'espace de travail.
- Données : Cliopatria (`Seshat-Global-History-Databank/cliopatria`, fichier zippé de 47 Mo) pour les frontières d'une année ;
  recaler sur les côtes Natural Earth (voir `films/garibaldi/build_italie.py`).

Règles éditoriales :
- Chaque œuvre porte un crédit (artiste · titre · date) ; une œuvre postérieure à l'événement est datée pour qu'on ne la prenne pas pour un document d'époque.
- Un plan de repli (image manquante) doit avoir **son propre crédit exact** : utiliser `pick()` et un crédit conditionnel.
- Cartes et graphiques sont marqués « Carte animée » / « Animation ».
- Recadrer les planches qui portent une légende imprimée (paramètre `crop`).
- Pas de photo de personne réelle récente ; uniquement domaine public.
- Vérifier tout chiffre ajouté à l'écran (recherche web) avant de l'afficher.

## Leçons

- Voix : Piper fr_FR-tom-medium, vitesse 0.80, pauses 0,28 s entre phrases ; on ne peut pas écouter le rendu, faire valider le son par l'utilisateur.
- Cartes : toujours découper les polygones à la zone visible (shapely) ; la caméra est bornée par le cadre de la carte (`view_bbox`) :
  pour décaler le cadrage, changer le cadre **et** la clé de cache (`AnimMap('monde2', …)`).
- Texte sur gravures claires : les dates et étiquettes ont un halo sombre (`halo()` dans engine.py).
- Rendu complet ≈ 7 à 8 min pour 3 min de film avec 2 processus (≈ 15 min pour 5 min) ; segments déjà rendus réutilisés si `CW_OUT` inchangé.
- L'encodage final (preset medium, 1080p) prend plusieurs minutes : le lancer en arrière-plan.
- Ne pas utiliser `rm` avec un joker sur des chemins relatifs (bloqué) : changer plutôt de dossier de sortie.
