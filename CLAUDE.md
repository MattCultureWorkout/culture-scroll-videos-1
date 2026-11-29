# culture-scroll-videos-1

Hébergement des capsules vidéo de l'appli **Culture Scroll** (dépôt `MattCultureWorkout/culture-scroll`), servies par GitHub Pages :
`https://mattcultureworkout.github.io/culture-scroll-videos-1/videos/<slug>.mp4`.

- `videos/` : vidéos en 720p (< 100 Mo chacune) et leur affiche `.jpg`.
- `atelier/` : l'atelier qui fabrique les capsules. **Lire `atelier/guidelines/Guidelines_V1.2.md` (règles éditoriales et de droits, communes à ChatGPT et Claude) puis `atelier/ATELIER.md` avant toute production**, puis lancer `bash atelier/setup.sh`.
- Bibliothèque centrale des ressources : dépôts privés `MattCultureWorkout/culture-scroll-bibliotheque` (registre, preuves) et
  `culture-scroll-bibliotheque-fichiers-1` (fichiers exacts), clonés à côté de ce dépôt. Seules les ressources VÉRIFIÉ entrent
  dans une vidéo. L'ancien dossier `bibliotheque/` d'ici est une copie figée d'avant la migration : ne plus le modifier.
- `rapports/`, `credits/` : rapport de validation et crédits de chaque vidéo publiée.

**Publication** : jamais de copie manuelle dans `videos/` ; uniquement `atelier/publier.py` (contrôle des droits VALIDÉ).
Le déploiement GitHub Pages (`.github/workflows/pages.yml`) refuse toute vidéo sans rapport VALIDÉ correspondant
(sauf les fichiers exacts de `rapports/ANTERIEURES.json`). Ne rien publier ni pousser sur `main` sans validation de l'utilisateur.

Limite du dépôt : ~1 Go (≈ 20 vidéos). Au-delà, demander à l'utilisateur de créer `culture-scroll-videos-2` et de donner l'accès à l'appli Claude.
Tout en français avec l'utilisateur.

Exception : la première vidéo (Napoléon) est hébergée dans le dépôt de l'appli, `culture-scroll/videos/napoleon.mp4`.
