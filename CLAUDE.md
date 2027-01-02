# culture-scroll-videos-1

## Reprise de session (mémoire du projet)

Avant toute action, lire `SUIVI.md`, `PROJET.md` et `DROITS.md` (dépôt privé `culture-scroll-bibliotheque`, cloné à
côté de ce dépôt), puis les Guidelines V1.18 (`culture-scroll-bibliotheque/guidelines/Guidelines_V1.18.md`), la charte graphique `DIRECTION_ARTISTIQUE.md` (même dépôt privé, références visuelles dans `direction_artistique/`) et `atelier/ATELIER.md` (dépôt `culture-scroll-videos-1`).
**Documentaires de référence** : les versions finales de Napoléon (publiée le 07/12/2026) et de Victor Hugo (publiée le 08/12/2026) (vidéos dans le dépôt privé, `culture-scroll-bibliotheque/productions/napoleon-da/livrables/` et `productions/victor-hugo/livrables/`) fixent le niveau d'exigence de toute nouvelle production ; les regarder avant de commencer. Ce sont des références de qualité, **jamais un découpage ni une composition à reproduire**.
**Contrôles avant tout rendu (règles du 07/12/2026)** : partir du squelette `atelier/films/victor-hugo/` ; `python3 atelier/outils/lecture_surimpressions.py atelier/films/<slug>` doit renvoyer le code 0 (surimpressions lisibles ≥ 2 s, fiche finale dans ses zones de sécurité) ; titre adaptatif automatique (`echelle_titre()` de `da/charte.py`) ; prononciations dans `atelier/prononciation.json` ; détail : `DIRECTION_ARTISTIQUE.md` § 6, 8.2, 11, 12 et `atelier/ATELIER.md` (chaîne de production, étape 5).
**Pertinence narrative (règle permanente du 08/12/2026)** : conformité juridique, qualité technique et charte ne suffisent pas ; pour chaque plan, se demander « Cette image aide-t-elle réellement le spectateur à comprendre ce qui est dit à cet instant ? » ; sinon, revoir le choix (photographies d'archives d'abord ; cartes, schémas et caricatures jamais en remplissage ; détail : `DIRECTION_ARTISTIQUE.md` § 12).
**Montage (règle permanente du 11/12/2026, Guidelines V1.16 § 8.2, § 10, § 14)** : une image, une séquence (plusieurs cadrages successifs admis ; aucune reprise après la séquence, sauf rappel narratif déclaré dans `atelier/films/<slug>/rappels_narratifs.json`) ; pour chaque coupe, relever les mots de la voix qui justifient l'image (lien compris dès la première seconde) ; à la mention d'un livre, couverture vérifiée ou carton éditorial original sans logo ni quart d'anneau ; aucun effet typographique ajouté sans décision éditoriale ; `python3 atelier/outils/reprises_images.py atelier/films/<slug>` doit renvoyer le code 0 (bloquant dans `controle.py final`).
**Cadrage et mouvement (règle permanente du 12/12/2026, Guidelines V1.16 § 8.2, § 9.1, § 10, § 14)** : en plein écran, aucune marge parasite du document original (bande blanche, marge, cadre, légende gravée) pendant tout le plan ; chaque mouvement de caméra a une justification éditoriale (zooms lents et cadrages maîtrisés ; panoramique latéral seulement s'il sert la compréhension ou la découverte, justifié dans `atelier/films/<slug>/travellings.json`) ; cadrage de chaque plan animé vérifié à son début, à son milieu et à sa fin ; le sujet qui justifie une archive est immédiatement identifiable dans son cadrage final ; `python3 atelier/outils/cadrages.py atelier/films/<slug>` doit renvoyer le code 0 (bloquant dans `controle.py final`) et sa planche `controle/cadrages.jpg` être regardée.
**Écran titre et fiche finale (règle permanente du 13/12/2026, Guidelines V1.17 § 5, § 5.1, § 14)** : aucun sous-titre pendant que le carton d'ouverture est visible (titre dit par la voix, fondus compris) ; entrées de la fiche « Ce qu'il faut retenir » apparues de haut en bas, en synchronisation avec la voix, dates chronologiques ; contrôlé par `python3 atelier/outils/lecture_surimpressions.py atelier/films/<slug>` (code 0 exigé).
**Sobriété du sound design (règle permanente du 13/12/2026, Guidelines V1.17 § 11, § 14)** : impacts orchestraux (cuivres, timbale, cymbale) facultatifs, deux au plus par capsule, chacun justifié éditorialement et déclaré dans `atelier/films/<slug>/effets_sonores.json` ; aucun effet dramatique répétitif ; `python3 atelier/outils/sobriete_sonore.py atelier/films/<slug>` doit renvoyer le code 0 (bloquant dans `controle.py final`).
**Visuels indispensables (règle permanente du 02/01/2027, Guidelines V1.18 § 11.5, § 13.1, § 14)** : avant de verrouiller le scénario et avant toute synthèse, vérifier les trois ou quatre visuels indispensables (fichier exact, provenance, résolution, cadrage vertical, conditions publiées d'usage commercial, de modification et d'attribution, restrictions connues de `DROITS.md`) ; autorisation individuelle ou droits incertains : remplacer, ne pas demander ; sujet dépendant d'un visuel bloqué : le signaler à l'éditeur avant l'écriture finale ; réutiliser les fiches du registre selon leur portée ; tableau `productions/<slug>/VISUELS_INDISPENSABLES.md` (dépôt privé), méthode dans `atelier/ATELIER.md` (étape préalable).
Mettre à jour `SUIVI.md` à l’issue de chaque étape importante. Ce dépôt est **public** : n’y écrire aucune information
confidentielle ni aucun secret.

**Budget Azure (impératif)** : 10 € TTC au plus du 01/01 au 31/01/2027 inclus (heure de Paris), blocage à 7 €, 0,30 € par capsule, reprises comprises. Toute synthèse
(`voice_azure.py --test` compris) passe par le garde-budget ; jamais d'appel direct à Azure hors `atelier/voice_azure.py` ;
ne jamais modifier le plafond, le tarif, la période ni le compteur sans l'accord écrit de l'éditeur ; après chaque vidéo,
donner le bilan (`garde_budget.py bilan <capsule>`) et le rappel du portail Azure. Aucun autre service payant. `SUIVI.md` § 8.

Hébergement des capsules vidéo de l'appli **Culture Scroll** (dépôt `MattCultureWorkout/culture-scroll`), servies par GitHub Pages :
`https://mattcultureworkout.github.io/culture-scroll-videos-1/videos/<slug>.mp4`.

- `videos/` : vidéos en 720p (< 100 Mo chacune) et leur affiche `.jpg`.
- `atelier/` : l'atelier qui fabrique les capsules. **Lire les Guidelines V1.18 (`culture-scroll-bibliotheque/guidelines/Guidelines_V1.18.md`, dépôt privé : règles éditoriales et de droits, communes à ChatGPT et Claude) puis `atelier/ATELIER.md` avant toute production**, puis lancer `bash atelier/setup.sh`.
- Bibliothèque centrale des ressources : dépôts privés `MattCultureWorkout/culture-scroll-bibliotheque` (registre, preuves) et
  `culture-scroll-bibliotheque-fichiers-1` puis `-2` (fichiers exacts ; magasin courant `f2` depuis le 12/12/2026, voir
  `magasins.json`), clonés à côté de ce dépôt. Seules les ressources VÉRIFIÉ entrent
  dans une vidéo. Ce dépôt public ne contient aucun fichier de la bibliothèque : ne jamais en ajouter ici.
- `rapports/`, `credits/` : rapport de validation et crédits de chaque vidéo publiée.

**Publication** : jamais de copie manuelle dans `videos/` ; uniquement `atelier/publier.py` (contrôle des droits VALIDÉ).
Le déploiement GitHub Pages (`.github/workflows/pages.yml`) refuse toute vidéo sans rapport VALIDÉ correspondant
(sauf les fichiers exacts de `rapports/ANTERIEURES.json`). Ne rien publier ni pousser sur `main` sans validation de l'utilisateur.

Limite du dépôt : ~1 Go (≈ 20 vidéos). Au-delà, demander à l'utilisateur de créer `culture-scroll-videos-2` et de donner l'accès à l'appli Claude.
Tout en français avec l'utilisateur.

Napoléon : la version de 2026-11 était hébergée dans le dépôt de l'appli (`culture-scroll/videos/napoleon.mp4`) ; depuis le
07/12/2026, la nouvelle version validée (documentaire de référence) est ici, `videos/napoleon-da.mp4`.
