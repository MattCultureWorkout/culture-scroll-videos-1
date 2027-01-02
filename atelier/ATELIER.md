# Atelier vidéo Culture Workout

Pipeline qui produit une capsule documentaire verticale (1080×1920, 30 fps) à partir d'un texte de voix off :
voix de synthèse française synchronisée mot à mot, œuvres d'époque avec mouvements de caméra, cartes animées,
dates et graphiques, sous-titres dynamiques, musique orchestrale, puis publication dans l'appli Culture Scroll.

**Identité audiovisuelle (depuis le 07/12/2026)** : toute nouvelle production suit la charte `DIRECTION_ARTISTIQUE.md`
(dépôt privé `culture-scroll-bibliotheque`) et utilise le module **`da/charte.py`** de cet atelier, qui en code tous les
paramètres (Outfit, palette corail / safran / bleu canard, quart d'anneau, ouverture, dates, étiquettes, sous-titres,
cartes, fiche « Ce qu'il faut retenir » en frise ou en puces, caméra, rendu). Ne pas réinterpréter : reproduire.
Aucun logo ni nom de collection dans les vidéos. Iconographie en couleurs uniquement.

Films réalisés (un dossier par film dans `films/`, à prendre comme modèles) :
- **victor-hugo** (07-08/12/2026) : **deuxième documentaire de référence** (validé définitivement et publié le
  08/12/2026, `videos/victor-hugo.mp4`) : même statut que Napoléon (référence de qualité, pas un découpage à recopier) ;
  **squelette de départ de toute nouvelle production** (règles du 07/12/2026 intégrées : titre adaptatif, fiche
  `y_titre=130`, surimpressions ≥ 2 s, documents `doc()`, carte de l'exil, partition originale `score.py` à thème
  récurrent, crédits complémentaires `credits_complements.json`). Voix : une requête puis deux synthèses partielles
  (0,2885 €). Bilan : `productions/victor-hugo/BILAN_PRODUCTION.md` (dépôt privé).
- **napoleon-da** (07/12/2026) : **documentaire de référence de la collection** (validé définitivement et publié le
  07/12/2026, `videos/napoleon-da.mp4`) : niveau d'exigence à atteindre, **pas un découpage à recopier**. Structure
  de code à réutiliser : `film.py` (outils de plan, documents `doc()`, cartes), `plans.py` (découpage calé sur les mots),
  `sous_titres.py` (sous-titres découpés à la main), `ressources.py` (clé → identifiant du registre, cadrages).
  Voix Vivienne (une requête, puis synthèse partielle de la fiche), minutage `minutage_vivienne.json`.
- **napoleon** : le premier film (ancienne identité, images monochromes), remplacé dans l'appli par `napoleon-da`.
- **garibaldi** : mise au format DA Poulitos le 11/12/2026 (squelette camus) : voix Vivienne, archives Rijksmuseum et Met,
  trois cartes MAP-0005 (`build_italie.py`) avec mention Cliopatria, noms de règne liés par un trait d'union dans la voix.
- **revolution** : film long (5 min 20), graphiques explicatifs (population en 100 points, « un ordre = une voix »,
  les trois régimes), documents d'archives, frontières de 1792.
- **jules-cesar** : pilote (30/11/2026), V7 conforme aux Guidelines V1.9 (V1 à V6 conservées : `film_v1.py` à `film_v6.py`) : modèle de production pour la méthode (recherche, contrôle des cadrages, des temps de lecture et des droits) ; son habillage graphique (polices, fiche `fiche_retenir.py`) relève de l'**ancienne identité** et n'est plus à reproduire (voir
  « Modèle de production » ci-dessous) : mini-générique « affiche », couleurs fidèles, plans `K` (zoom avant, panoramique
  latéral ou plan fixe, sans dérive verticale, vérifiés par `verifier_camera()`), portraits cadrés au-dessus des
  sous-titres (`bust`), objets de musée entiers sur leur fond (`coin`/`obj_shot`), triptyque de portraits, précisions
  courtes et lisibles (`CAP`, `caption`), cartes antiques (`build_rome.py`), fiche finale « Ce qu’il faut retenir. »
  (`m_fiche`, validée par l'éditeur ; modèle commun : `fiche_retenir.py`), diptyque Crassus–Pompée, contrôle des temps
  de lecture (`LECTURES`), vignette indépendante (`VIGNETTE`).

## Identité audiovisuelle : `da/charte.py`

- `da/charte.py` : constantes normatives (format, couleurs, `F(taille, graisse)` pour Outfit, ombres), courbes (`ease`,
  `smooth`, `fade`), quart d'anneau (`ring_layer`, `put_ring`, `ring_svg`), textes (`text_layer`, exposant de « Ier »),
  caméra `Photo` (zoom avant, panoramique latéral, plan fixe), `veil_layer`, `degrade_bas`, surimpressions
  (`ouverture`, `date`, `etiquette`), `SousTitres` (voile automatique sur zone claire, jamais deux sous-titres superposés),
  cartes (`Carte`, `carte_titre`, `carte_legende`, `carte_point`, `pastille`), `fiche` (frise ou puces), `Film` (plans,
  fondus de 0,30 s, surimpressions, sous-titres, rendu 1080p + 720p).
- `da/polices/` : Outfit (SIL OFL 1.1, fichier variable) et sa licence ; `da/references.py` : éléments vectoriels de la
  charte (quarts d'anneau SVG, géométrie, palette).
- Contrôle de non-régression : le module reproduit au pixel près les écrans validés (ouverture, date, étiquette, fiche ;
  écart nul vérifié le 07/12/2026). Toute modification d'une valeur exige l'accord écrit de l'éditeur et la mise à jour
  de `DIRECTION_ARTISTIQUE.md`.
- **Démarrage d'une nouvelle production** (ordre impératif) : lire `SUIVI.md`, `PROJET.md`, `DROITS.md`, Guidelines
  V1.16, `DIRECTION_ARTISTIQUE.md`, puis ce fichier ; **regarder les deux documentaires de référence** (Napoléon :
  `productions/napoleon-da/livrables/napoleon_da_720p.mp4` et `direction_artistique/napoleon_reference/` ; Victor Hugo :
  `productions/victor-hugo/livrables/victor_hugo_720p.mp4` et `direction_artistique/victor_hugo_reference/`, dépôt privé)
  pour fixer le niveau d'exigence ; écrire ensuite le récit, le découpage et l'iconographie propres au sujet, sans
  recopier les plans, l'ordre, les cartes ou les surimpressions des références. Avant livraison, comparer la capsule
  aux deux références critère par critère (Guidelines § 14).
- Démarrer un film : copier **`films/victor-hugo/`** (squelette le plus récent, conforme aux règles du 07/12/2026 :
  titre adaptatif, fiche dans ses zones de sécurité `y_titre=130`, surimpressions ≥ 2 s ; même structure que
  `films/napoleon-da/`, qui reste le documentaire étalon) (structure `film.py` / `plans.py` / `sous_titres.py` / `ressources.py`),
  minutage mot à mot de la voix (`timing.json` de `voice_azure.py`, ou alignement d'une bande existante : `aligner.py`),
  `python3 film.py planche` (planche contact début / milieu / fin de chaque plan) et
  **`python3 outils/lecture_surimpressions.py films/<slug>` (code 0 exigé)** et, après `film.py usage`,
  **`python3 outils/reprises_images.py films/<slug>` (code 0 exigé, V1.15)** et
  **`python3 outils/cadrages.py films/<slug>` (code 0 exigé, règle du 12/12/2026)** avant tout rendu, puis `film.py video`.
  Faux positif (ciel, fond de studio) : exception dans `films/<slug>/exceptions_cadrage.json`, **seulement avec l'accord écrit de l'éditeur** ;
  elle vaut pour ce film, cette image, ce cadrage exact et ces bords (modèle : `films/michel-ange/`), et figure dans le rapport final.

## Documents de référence (mémoire du projet)

| Document | Dépôt (visibilité) | Contenu |
|---|---|---|
| `SUIVI.md` | `culture-scroll-bibliotheque` (privé) | état d'avancement, décisions, tests, difficultés, prochaines étapes — **à lire en premier, à mettre à jour après chaque étape importante** |
| `PROJET.md` | `culture-scroll-bibliotheque` (privé) | vision, public, objectifs, contraintes, modèle économique |
| `DROITS.md` | `culture-scroll-bibliotheque` (privé) | politique juridique, licences admises, à valider, exclusions, décisions ouvertes |
| Guidelines V1.18 (version active) | `culture-scroll-bibliotheque` (privé), `guidelines/Guidelines_V1.18.md` et `.docx` ; versions précédentes dans `guidelines/archives/` | référence créative et éditoriale |
| `DIRECTION_ARTISTIQUE.md` | `culture-scroll-bibliotheque` (privé), références visuelles dans `direction_artistique/` | charte audiovisuelle : paramètres exacts, usages, interdits, enseignements des itérations — **à lire avant toute production** |
| `ATELIER.md` | ce dépôt (public) | architecture, outils, procédures, sources iconographiques |

Principes de fonctionnement : production **intégralement dans le cloud** (sessions Claude Code, environnement
« Culture Scroll »), intervention humaine minimale (écoute de la voix, validation avant publication) ; le Mac de
l'éditeur n'intervient qu'en **ultime recours** ; ce dépôt étant public, aucune information confidentielle ici.

## Référence : Guidelines V1.18 et charte DIRECTION_ARTISTIQUE.md

Les **Guidelines V1.18** (02/01/2027, dépôt privé `culture-scroll-bibliotheque`, `guidelines/Guidelines_V1.18.md`, export
`.docx` ; V1.2 à V1.17 archivées, avec les versions précédentes de la charte et de ce fichier) sont la bible commune à ChatGPT et Claude : ambition (199 capsules), écriture, mini-générique
d'ouverture, fiche finale « Ce qu’il faut retenir » (§ 5.1), voix officielle Vivienne et prononciations permanentes
(§ 6), vignette, direction artistique et rigueur historique des illustrations (§ 8, § 8.1), cadrage et grammaire de
caméra (§ 9, § 9.1), surimpressions (§ 10), droits et crédits à l'écran (§ 11.2, § 11.3), méthode à planche unique et procédure de clôture (§ 13.1, § 13.2), production cloud, contrôle
qualité (§ 14). Les lire avant toute production, avec la charte **`DIRECTION_ARTISTIQUE.md`** (même dépôt).

**Nouveautés V1.16** (décisions de l'éditeur sur le cadrage et le mouvement, 12/12/2026, capsule « La Révolution française ») :
- **Plein écran sans marge parasite** (§ 10) : aucune marge du document original (bande blanche, marge de papier ou de
  numérisation, cadre, filet, légende gravée) au début, au milieu ni à la fin du plan ; `Photo(…, zone=…)` ; sinon
  l'image entière en document.
- **Chaque mouvement justifié éditorialement** (§ 9.1, § 10) : zooms lents (3 à 6 % sur le plan ; ≤ 3,5 %/s et ≤ 15 %
  par plan) et cadrages maîtrisés, centrés sur un sujet identifiable ; panoramique latéral seulement s'il sert la
  compréhension ou la découverte, justifié dans `films/<slug>/travellings.json`.
- **Contrôle visuel** (§ 9.1, § 14) : cadrage de chaque plan animé vérifié à son début, à son milieu et à sa fin
  (`python3 outils/cadrages.py films/<slug>`, code 0 exigé, bloquant dans `controle.py final` ; planche
  `controle/cadrages.jpg` regardée), puis à la lecture du MP4 sur téléphone.
- **Pertinence iconographique** (§ 8.2) : le sujet qui justifie le choix d'une archive est immédiatement identifiable
  dans son cadrage final, jusqu'à la dernière image du plan ; sinon recadrer, montrer l'image entière ou en changer.

**Nouveautés V1.15** (décisions de l'éditeur sur le montage, 11/12/2026, capsule « Albert Camus ») :
- **Une image, une séquence** (§ 8.2) : plusieurs cadrages successifs d'une image dans une séquence continue ; aucune
  reprise après la séquence, même recadrée, sauf **rappel narratif explicite** déclaré dans
  `films/<slug>/rappels_narratifs.json` (`{"PHO-0108": "retour au portrait de l'ouverture"}`) et dans le découpage.
- **Le bon plan au bon moment** (§ 8.2) : pour chaque plan, les mots de la voix qui justifient son apparition ; lien
  compris dès la première seconde, sinon déplacer la coupe ; une phrase à plusieurs sujets est suivie dans l'ordre.
- **Archive juste dans son cadrage final** (§ 8.2) : notice, personnes, lieu, époque ; aucun inconnu pris pour le
  protagoniste ; détail motivant visible sur téléphone ; visages dégagés.
- **Œuvres** (§ 10) : à la mention d'un livre, couverture vérifiée ou carton éditorial original (auteur, titre, genre,
  année ; sans logo, nom d'application ni quart d'anneau), sous-titres dessous, pas de bandeau de titre ; lieux et
  scènes du récit au passage où la voix les introduit ; aucun effet typographique sans décision éditoriale.
- **Contrôle** (§ 14) : `python3 outils/reprises_images.py films/<slug>` (code 0 exigé ; bloquant dans `controle.py final`)
  compare identifiants, fichiers sources (`fichier_original`, `url_fichier`, `derive_de`) et empreintes d'image (dHash)
  pour repérer aussi les recadrages enregistrés sous des noms distincts, et écrit `controle/coupes.txt` (mots déjà
  entendus ‖ mots de la première seconde de chaque plan) : relire chaque coupe avec la voix en s'arrêtant à l'apparition
  du plan. Doublons et décalages se corrigent en interne avant livraison.

**Nouveautés V1.14** (enseignements de « La guerre froide », « Charles Darwin » et « Les croisades », 09-10/12/2026) :
- **Méthode à planche unique** (§ 13.1) : une seule planche utile avant production (images réelles, cadrage vertical 9:16,
  phrase de voix sous chaque image, notice et crédit) ; une fois validée, avancer jusqu'au MP4 ; revenir vers l'éditeur
  seulement pour un blocage qui change le film.
- **Procédure permanente de clôture** (§ 13.2, ci-dessous étape 12) : publication, sauvegarde, suivi, règles, mémoire,
  bilan Azure.
- **Iconographie** (§ 8.2) : ressources à usage commercial vérifiable dès le choix ; images précises et variées ; cartes
  pour les seuls repères géographiques utiles, animations quand l'iconographie manque ; sujet exact de chaque image et,
  pour une enluminure, partie exacte du folio (registre, scène) ; personnage nommé identifiable, visage dégagé
  (contrôle automatique des visages).
- **Surimpressions** (§ 10) : elles expliquent ce qu'on voit ; auteurs et dates des œuvres dans « Sources et crédits ».
- **Voix** (§ 6) : titre dit sur son apparition (scène vocale « titre ») ; noms propres, liaisons et jonctions écoutés dans
  le MP4 final ; corrections phonétiques dans le seul texte de synthèse (`RACCORDS_AZURE`, `LEXIQUE_AZURE`,
  `prononciation.json`), orthographe normale à l'écran.

**Nouveautés V1.12** (retours de l'éditeur sur la vidéo complète de Napoléon, 07/12/2026), mises en œuvre dans
`da/charte.py` :
- **Étiquettes** : `etiquette()` calcule la largeur du bandeau d'après le texte (plus de paramètre `largeur`) et pose le
  quart d'anneau (R = 42) juste après le titre, à l'intérieur du bandeau, sur la ligne de base.
- **Documents historiques** : jamais `Photo` (recadrage de peinture) mais `Document(chemin, crop, box, foyer, z1,
  fondu_bas)` : page entière ou partie haute pleine largeur sur fond clair `FOND_DOC`, ombre douce, zoom ≤ 1,05. Le plan
  est déclaré `fond_blanc=True` : sous-titres noirs sans ombre ; dates `sombre=True`, placées hors de la page (ex. sous
  elle, ligne de base ≤ 1290). Dans un film : `doc(t0, t1, clé, **réglages)` (Napoléon, `film.py`).
- **Cartes** : cadrer d'après l'objectif pédagogique (départ, tracé entier, destination, repères) et vérifier avec
  `film.py planche` ou des images aux instants du tracé que rien ne sort de l'écran pendant l'animation. Les fonds à
  petite échelle passent par `Carte.derouler` (polygones franchissant l'antiméridien : sans cela, bandes parasites).
- **Fiche finale** : trois à cinq idées essentielles (Guidelines § 5.1) ; `fiche(..., frise=False, y0=820, pas=262)` à
  quatre idées (y0 = 800, pas = 222 à cinq) ; intitulé 60/640 + deux lignes ≤ 858 px ; chaque idée apparaît au premier
  mot de son intitulé dans la voix. Pour refaire la seule fiche d'un film déjà sonorisé : modifier les phrases de la scène
  `essentiel` de `script.py`, `voice_azure.py --partiel-estimer` (coût, sans appel), accord de l'éditeur, puis `--partiel`
  (seules les phrases modifiées sont synthétisées ; les autres reprises au bit près) ; la scène étant la dernière, seuls
  la fin du minutage, la musique (régénérée hors ligne à la nouvelle durée) et le mixage changent.

**Nouveautés V1.11** (nouvelle identité validée le 07/12/2026) : charte graphique de référence ; aucun logo ni nom de
collection ; fiche finale sur fond blanc en **frise** (sujet chronologique) ou en **puces corail** (sinon ; depuis la V1.12 : idées essentielles en puces par défaut), sans
numérotation ni message affiché ; iconographie en couleurs (ni noir et blanc, ni sépia, ni colorisation) ; sous-titres
Outfit sans contour ni bandeau ; cartes à fond blanc et aplats. Mise en œuvre : `da/charte.py` (voir « Identité
audiovisuelle » ci-dessous) ; `fiche_retenir.py` et les polices Cinzel / Cormorant ne servent plus qu'aux anciens films.

**Nouveautés V1.10** (retours de l'éditeur sur « L'inflation » V1) : relire les liaisons obligatoires du script vocal
et les inscrire au dictionnaire (`prononciation.json`, section `liaisons`, symboles IPA `n‿`, `z‿`, `t‿`) ; correction
par synthèse partielle (`voice_azure.py --partiel-estimer` puis `--partiel`) ; compositions chiffrées affichées ≈ 3 s, dont
2 s au moins après l'apparition du dernier élément ; pour une notion abstraite, l'image de la définition n'est pas celle d'une
conséquence (taux d'intérêt : contrat de prêt, pas un chantier).

**Nouveauté V1.9** (retour de l'éditeur sur Jules César V6) : dans un triptyque ou un diptyque (`TRI`, `m_diptyque`),
régler `(cx, cy, z)` **portrait par portrait** d'après la position du visage dans l'image source (le cadre 344×700 du
triptyque ne montre qu'environ un tiers de la largeur d'une photo 3:2) ; prévisualiser début et fin de l'animation
(`render.py frames`) avant le rendu ; z < 1 laisse des bandes noires : ne pas descendre sous 1 sans fond adapté.

**Nouveauté V1.8** (retour de l'éditeur sur Jules César V5) : un personnage dont le portrait est d'identification
incertaine garde sa représentation historique conventionnelle (ex. Crassus, tête du Louvre), avec son seul nom à l'écran ;
l'incertitude est précisée dans `credits_complements.json` (fiche « Sources et crédits ») ; jamais d'illustration symbolique
à la place (objet, décor, vaisselle).

**Nouveautés V1.7 appliquées par l'atelier** (retours de l'éditeur sur Jules César V4) :
- **Image + sous-titres par défaut** : `CAP = {}` et `MAPCAP = None` dans `film.py` (plus de légende en haut de l'écran) ;
  surimpressions limitées à ce que la voix explique (`lab(..., sub=None)` le plus souvent) ; vérifier les débordements
  (légendes de cartes : 40 px Cinzel, environ 28 caractères au plus depuis x = 90).
- **Fiche « Sources et crédits »** : générée par `controle.py` (`controle/credits.json`, affichée par le bouton « Sources et
  crédits » de l'appli après `publier.py`), complétée par `<film>/credits_complements.json` (précisions sur les
  illustrations, sources historiques validées par l'éditeur). Déclinaisons : `python3 credits_formats.py <film>` →
  `<slug>_sources_et_credits.txt` (à joindre au fichier vidéo diffusé seul) et `<slug>_credits_youtube.txt`.
- **Attribution Cliopatria (CC BY 4.0)** : déplacée de l'écran vers la fiche (registre : `attribution_video` vide pour
  MAP-0007 ; CC BY 4.0 § 3(a)(2)).

**Nouveautés V1.6 appliquées par l'atelier** (retours de l'éditeur sur Jules César V3) :
- **Direction artistique** (§ 8.2) : comparer plusieurs candidats (planche de contact, bibliothèque d'abord) et retenir
  le plus convaincant ; pas de portrait anonyme pour une personne identifiée, pas de buste abîmé ni de fragment illisible.
- **Objet ou médaillon entier** : `coin(..., bgcol=(22, 17, 13))` (paramètre `bgcol` de `obj_shot`) place un camée ou
  un médaillon entier sur un fond sombre uni ; préférable à un gros plan incompréhensible (§ 9).
- **Mentions sobres** (§ 11.3) : le dictionnaire `CAP` de `film.py` ne garde que l'indispensable ; une précision sur
  l'œuvre peut passer dans le sous-titre d'une étiquette (`lab(..., 'CLÉOPÂTRE VII', 'reine d’Égypte · statue de …')`).
  Identification incertaine : petite mention « portrait présumé » sous le nom, jamais « (?) ».

**Nouveautés V1.5 appliquées par l'atelier** (retours de l'éditeur sur Jules César V2) :
- **Dictionnaire permanent de prononciation** : `atelier/prononciation.json` (`remplacements` : graphie vocale de même
  nombre de mots, gratuite ; `phonemes` : transcription API envoyée en SSML `<phoneme>`, ≈ 45 caractères facturés de plus
  par occurrence ; `journal` : date, capsule, constat, règle, solution). Appliqué automatiquement par `voice_azure.py` au
  seul texte vocal. Y ajouter chaque difficulté signalée par l'éditeur ; si rien ne suffit, proposer une reformulation.
- **Synthèse partielle** : `CW_VOIX_PRECEDENTE=<film>/vo_v2 python3 voice_azure.py --partiel-estimer` (aucun appel à
  Azure : phrases à régénérer, caractères, coût, plafonds de la capsule), puis `--partiel` (une requête, garde-budget) :
  seules les phrases dont le SSML a changé sont synthétisées ; les autres sont reprises au bit près (chaque phrase est
  synthétisée isolément depuis l'origine, les silences entre phrases sont des zéros exacts : la continuité est celle d'une
  synthèse complète) ; niveau des phrases nouvelles aligné sur celui des phrases conservées. Testé hors ligne (synthèse
  simulée : scènes inchangées identiques au bit près, audio et minutage).
- **Comptage Azure** : Azure facture en pratique des octets UTF-8 (une lettre accentuée compte double) : 5 392 octets
  pour 5 394 caractères annoncés sur Jules César ; le garde-budget compte des caractères, d'où l'écart de 2,5 % et la
  ligne INCERTAIN (correction de la règle d'estimation soumise à l'accord de l'éditeur).
- **Images** : force narrative avant la quantité ; pas de série de monnaies ou d'objets isolés ; une monnaie seulement si
  elle apporte une information précise ; identité vérifiée (notice, face) ; identification incertaine : « NOM (?) ».
- **Rythme** : rester sur une image forte tant que le propos ne change pas ; `python3 film.py` signale les plans courts.
- **Temps de lecture** : `lab`, `caption` et `stamp` sont relevés (`LECTURES`) et `python3 film.py` signale tout texte
  affiché moins de max(2 s ; 0,5 s + 0,3 s par mot) ; faire démarrer une légende après le fondu (+ 0,3 s).
- **Fiche finale** : `atelier/fiche_retenir.py` (`fiche(nom, dates, role, etapes, message, fond, …)`), copie conforme de
  la fiche validée de Jules César V2 (test : `CW_FILM=<jules-cesar> python3 fiche_retenir.py --test`) ; à utiliser pour
  toutes les capsules, en adaptant fond, textes et éventuellement couleurs.

**Nouveautés V1.4 appliquées par l'atelier** (retours de l'éditeur sur le pilote Jules César) :
- Prononciation : voir le dictionnaire ci-dessus (première règle : « Jésus-Christ » → « Jésus-Cri »).
- **Cadrages et mouvements (règle du 12/12/2026, Guidelines § 10, charte § 10)** : en plein écran, les limites du
  document (bande blanche, marge, cadre, filet, légende gravée) restent hors champ pendant tout le plan :
  `Photo(…, zone=…)` (modèle : `zone()` et `photo()` de `films/revolution/film.py`, à reprendre dans tout nouveau film ;
  zones à la main dans `ressources.py` : `ZONES`, `OVALES`) ;
  médaillon ou petite estampe qui ne remplit pas l'écran sans réduire le sujet à un détail → `doc(…)` (image entière).
  Zooms lents centrés sur un sujet identifiable ; panoramique latéral seulement s'il sert la compréhension ou la
  découverte, justifié dans `films/<slug>/travellings.json`. Contrôle : `python3 outils/cadrages.py films/<slug>`
  (bords de l'image rendue sans surimpression au début, au milieu et à la fin de chaque mouvement ; panoramiques non
  déclarés ; planche `controle/cadrages.jpg` à regarder : visages, sujet principal, marges) — bloquant dans
  `controle.py final`.
- Caméra : seulement zoom avant, panoramique latéral, plan fixe ; jamais de mouvement vertical ni d'inversion. Écrire les
  plans avec `K(t0, t1, image, a=(fx, fy), at=(sx, sy), z=(z0, z1), dx=…)` (point visé a placé en at ; la position
  réellement atteignable au début est conservée, d'où aucune dérive) et lancer `python3 film.py`, qui signale toute
  dérive (`verifier_camera`). Les cartes : cadre fixe et léger zoom avant.
- Composition : visages au-dessus des sous-titres (y ≈ 1340) ; pour un buste photographié sur fond uni, `bust()` place le
  regard et le menton aux hauteurs voulues ; contrôler le début, le milieu et la fin de chaque plan (`render.py frames`).
- Surimpressions : nom + précision utile, homogènes, sans redite de la voix.
- Crédits : plus de ligne de crédit systématique en haut de l'écran ; seulement de courtes précisions lisibles (`CAP` :
  date d'une œuvre postérieure, « scène imaginée », identification incertaine) et les attributions obligatoires (ex.
  « Cliopatria » sur les cartes) ; le reste dans « Sources et crédits » (`credits/<slug>.json`, généré par `controle.py`).
- Rigueur historique : pas d'œuvre postérieure trompeuse (armures médiévales, costumes Renaissance pour une réalité
  romaine) ; préférer objets et vestiges d'époque (monnaies, armes, casques) ; un schéma programmé n'est gardé que s'il
  explique vraiment (le plan animé d'Alésia de la V1 a été retiré).
- Fiche finale (ancienne identité) : `m_fiche` (Jules César). **Depuis le 07/12/2026 : `charte.fiche()`** (fond blanc,
  frise ou puces corail, ni numérotation ni message affiché ; `DIRECTION_ARTISTIQUE.md` § 11).

Règles vérifiées automatiquement par `controle.py` (son code cite encore « V1.2 » : ces règles n'ont pas changé depuis) :
« Ce qu’il faut retenir. » affiché et prononcé (§ 5) ; ni nom de collection, ni signature, ni appel à s’abonner à
l’écran (§ 5) ; aucun chiffre arabe ou romain dans le script vocal (§ 6) ; voix VÉRIFIÉ au registre avec droit
d'exploitation commerciale (§ 11.2 ; l'offre S0 est imposée par `voice_azure.py` sur la foi de la variable
`AZURE_SPEECH_TIER`, déclarative) ; débit
naturel (§ 4) ; vignette indépendante (§ 7, avertissement tant que le format n’est pas validé) ; droits de chaque
ressource, y compris cartes, musique, voix et vignette (§ 11.2). Aucune dépense nouvelle sans validation (§ 13).

**Non vérifié automatiquement, à contrôler à l'œil avant export** (points introduits en V1.3 en gras ; voir aussi les nouveautés V1.4 ci-dessus) : **mini-générique
d'ouverture dès la première image, conçu comme une affiche de documentaire** (§ 5) ; **montrer ce dont on parle au
moment où le récit l'évoque et diversifier l'iconographie** (§ 8.1) ; **fonds neutres réservés aux exceptions** (§ 8.1) ;
**zones de flou et d'assombrissement réduites en haut et en bas, texte adapté à l'image** (§ 9) ; **couverture
iconographique vérifiée avant fabrication** (§ 11.1) ; et tous les autres points du § 14.

**Adaptations ponctuelles de l'atelier faites pendant le pilote Jules César (30/11/2026, V1.3 puis V1.4)**,
toutes optionnelles (valeurs par défaut inchangées : les films antérieurs se rendent à l'identique) :
- `lib.make_vignette(strength, bottom, top)` et `Film(..., vignette={...})` : assombrissement haut/bas réglable
  (Jules César : `{'strength': 0.4, 'bottom': 0.07, 'top': 0.05}` au lieu de 0,28 / 0,22).
- `engine.START` lu dans `script.py` (`START = 2.4`) : le mini-générique vit avant la voix.
- `ImgShot(..., bgblur=)` : flou du fond réglable pour les images non plein cadre (à éviter : préférer `obj_shot` du film
  Jules César, qui pose l'objet entier sur le fond prolongé de sa propre photographie de musée, ou un cadrage `cover`).
- Ne plus utiliser `kit.flag_shot` ni `kit.blur_bg` dans les nouvelles capsules (§ 8.1) ; mode `color` par défaut pour
  les œuvres (le sépia autocontrasté assombrit les gravures).
- Textes sur image (ancienne identité) : halo localisé + contour sombre (`label` dans `films/jules-cesar/film.py`) ;
  précisions courtes à y ≈ 205 (`caption`). **Nouvelles capsules : `charte.date()`, `charte.etiquette()` (bandeau noir
  86 % réservé aux étiquettes) et `SousTitres` (ni contour ni bandeau), `DIRECTION_ARTISTIQUE.md` § 7–8.**

## Installation (nouvelle session)

**Environnement cloud Claude « Culture Scroll » (cas normal).** Ouvrir la session avec les **quatre dépôts**
sélectionnés : ils sont clonés côte à côte dans `/home/user`, puis le script de l'environnement vérifie leur présence,
lance `setup.sh` et contrôle le registre. Tout est consigné dans **`/home/claude/atelier_demarrage.log`** (consultable
pendant toute la session) : la dernière ligne utile doit être `ATELIER OPÉRATIONNEL`, sinon `ÉCHEC ATELIER : …` dit
pourquoi. La voix Azure n'y est pas testée (le secret réseau n'est pas disponible pendant ce script) : voir l'étape 0
de la chaîne de production.

**Ailleurs (installation manuelle)** : cloner les dépôts côte à côte puis lancer `setup.sh` :

```bash
git clone --depth 1 https://github.com/MattCultureWorkout/culture-scroll-videos-1 /home/claude/culture-scroll-videos-1
git clone --depth 1 https://github.com/MattCultureWorkout/culture-scroll-bibliotheque /home/claude/culture-scroll-bibliotheque
bash /home/claude/culture-scroll-videos-1/atelier/setup.sh
```

**Bibliothèque (dépôts privés, depuis le 29/11/2026).** Le registre et les preuves sont dans
`culture-scroll-bibliotheque`, les fichiers exacts dans les magasins `culture-scroll-bibliotheque-fichiers-1` (magasin `f1`,
plein, lecture seule) et **`culture-scroll-bibliotheque-fichiers-2` (magasin `f2`, courant depuis le 12/12/2026 : tous les
nouveaux ajouts)** ; `magasins.json` désigne le magasin courant, `biblio.py ajouter` y range automatiquement le fichier
et refuse l'ajout si ce magasin n'est pas cloné ou est plein.
Les dépôts sont clonés **côte à côte** : `biblio.py` trouve seul le registre dans `../culture-scroll-bibliotheque`
(ou `$CW_BIBLIO`), et récupère chaque fichier dans son magasin à la demande (clone partiel). Dans l'environnement cloud
Claude « Culture Scroll », les quatre dépôts sont clonés d'office et `setup.sh` est lancé au démarrage.
Toute modification du registre, des preuves ou des fichiers se **commite dans ces dépôts** (jamais ici).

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
| `prononciation.json` | **Dictionnaire permanent de prononciation** (voir « Nouveautés V1.5 »). |
| `fiche_retenir.py` | **Modèle de la fiche finale « Ce qu’il faut retenir. »** (référence : Jules César V2). |
| `voice_azure.py` | **Voix de la collection** (modes `--partiel-estimer` et `--partiel` : synthèse des seules phrases modifiées) : Microsoft Azure **fr-FR-VivienneMultilingualNeural** (choix de l'éditeur, débit, ton et volume par défaut ; offre payante S0, ressource culture-scroll-speech, francecentral), synthèse par lots (API REST) avec minutage de chaque mot → `vo/<scène>.wav`, `vo/timing.json`, `vo/meta.json`. Script vocal dérivé du texte affiché, nombres en toutes lettres (`--texte` pour le relire). Prononciation : `SPOKEN_AZURE`, `LEXIQUE_AZURE` dans `script.py`. |
| `garde_budget.py` | **Garde-budget Azure** : estimation prudente, plafonds (période, cumul, capsule, requêtes, caractères), réservation avant appel sur la branche `compteur-azure` du dépôt privé, blocage au moindre doute ; `bilan <capsule>` après chaque vidéo. |
| `voice.py` | Ancienne voix Piper « tom » (**EXCLUE** au registre : toute vidéo qui l'utilise est bloquée au contrôle). Conservée pour les essais de minutage. |
| `biblio.py` | **Bibliothèque centrale des ressources** (dépôt privé `culture-scroll-bibliotheque`, `registre.csv`) : chercher, ajouter, changer un statut, extraire vers `src/`, vérifier, sauvegarder, préparer un audit. |
| `controle.py` | **Contrôle bloquant des droits** : `avant-rendu` (relevé rapide), `final` (avant export), `appli` (avant publication de l'appli). Produit `controle/rapport.md`, `rapport.json`, `credits.json`. |
| `publier.py` | Dépose une vidéo **seulement si** le contrôle final est VALIDÉ : vidéo, affiche tirée de la vidéo validée, crédits (`credits/<slug>.json`) et rapport (`rapports/<slug>.*`). |
| `lib.py` | Polices, traitements d'image (sépia, froid, couleur), caméra, textes, rendu des cartes. |
| `engine.py` | Minutage global (`wt(scène, mot, occurrence)`), plans, surimpressions (dates, étiquettes, titres, crédits), sous-titres, compositeur. |
| `kit.py` | Briques réutilisables : `card`, `legend`, `text_lines`, `flag_shot` (drapeau tricolore vectoriel : à ne plus utiliser, Guidelines V1.3 § 8.1), `quad_portraits`, `timeline_shot` (frise), `end_card` (écran final **sans signature**), `blur_bg`, `cam_path`… |
| `maps.py` | Cartes animées (Mercator, littoraux Natural Earth, marqueurs, itinéraires). |
| `render.py` | `frames 12.5 40` (images de contrôle) / `inventaire` (relevé des ressources sans vidéo) / `video 300` (rendu complet en segments, 2 processus ; chaque segment garde le relevé `seg_XXX.usage.json` des fichiers chargés et textes affichés). `CW_OUT` change le dossier de sortie. |
| `music.py` + `music_lib.py` | `python3 music.py` exécute `films/<slug>/score.py` (MIDI → FluidSynth). |
| `mix.py` | Voix + musique (baisse automatique sous la voix) + souffles aux transitions et impacts sur les dates, normalisation −14 LUFS. |
| `europe1812.geojson` | Frontières de 1812 (film Napoléon). Les autres films ont leurs propres fichiers de frontières. |
| `caps.py` | Liste les illustrations d'un livre Gutenberg avec leur légende : `python3 caps.py livre/xxx-h/xxx-h.htm`. |
| `outils/` | `lecture_surimpressions.py` (durée de lecture effective des surimpressions, ≥ 2 s ; visages jamais masqués), `cadrages.py` (limites des documents hors champ du début à la fin de chaque mouvement, panoramiques justifiés ; règle du 12/12/2026), `test_budget.py` (24 tests du garde-budget Azure, réseau simulé, aucune requête payante), `test_droits.py` (33 tests du contrôle des droits sur un mini-film et une copie de la bibliothèque, ≈ 1 min 30), `migration_registre_2026-11-29.py` (création initiale du registre), `cq.py` (recherche et téléchargement Wikimedia Commons), `commons.py`, `wmq.py` (file d'attente lente pour Commons), `sheet.py` (planche contact). |

## Chaîne de production d'une capsule

**Méthode (Guidelines V1.16 § 13.1)** : avant toute synthèse, une **seule planche** de validation
(`planche.py` du film : images réelles dans leur cadrage vertical, phrase de voix, notice, crédit, place des cartes) ;
après sa validation, enchaîner les étapes 0 à 10 jusqu'au MP4 livré, sans validation intermédiaire, sauf blocage qui
change le film (sujet d'une image, droits, dépense).

**Étape préalable — visuels indispensables (Guidelines V1.18 § 11.5, `DROITS.md` § 11)**, avant le scénario définitif :
   1. à partir du projet de scénario, nommer les **trois ou quatre visuels indispensables** ;
   2. `python3 biblio.py chercher <mots>` : reprendre d'abord une fiche VÉRIFIÉ dont la **portée** convient (`restrictions`, `notes`) ;
   3. sinon, contrôler le fichier exact et l'essayer en 1080×1920 ; l'inscrire au registre avec notice, preuve et crédit ;
   4. remplir `productions/<slug>/VISUELS_INDISPENSABLES.md` (dépôt privé), une ligne par visuel : *ce qu'il doit faire
      comprendre · fichier exact ou lien pérenne · provenance · définition et agrandissement en 9:16 · usage commercial ·
      modification · attribution · restrictions connues · identifiant au registre · décision (retenu / remplacé / bloquant)* ;
   5. autorisation individuelle ou doute : remplacer. Sujet dépendant d'un visuel bloqué : prévenir l'éditeur et s'arrêter.
   **Pas de scénario verrouillé ni de synthèse tant qu'une ligne est « bloquant ».** Contrôle humain : aucun outil ne le
   vérifie. Il compte dans le budget de recherche de 20 minutes ; la planche complète (§ 13.1) reste faite ensuite.

0. **Budget Azure (30/11/2026)** : toute requête facturable passe par le **garde-budget** (`garde_budget.py`, intégré à
   `voice_azure.py`), qui réserve le coût sur la branche `compteur-azure` du dépôt privé avant l'appel et refuse au moindre
   doute ; **jamais d'appel direct à Azure** hors de `voice_azure.py`. Plafonds (10 € TTC du 01/01 au 31/01/2027 inclus,
   blocage à 7 €, 0,30 € par capsule) et procédure : `SUIVI.md` § 8 (dépôt privé). **À l'échéance, toute synthèse est
   refusée jusqu'à une nouvelle autorisation explicite de l'éditeur.**
   **Avant chaque production, vérifications non facturables uniquement** (aucun test vocal payant systématique) :
   `python3 garde_budget.py verifier` (compteur cohérent et synchronisé), `python3 garde_budget.py bilan <slug>` (budget
   disponible), variables `AZURE_SPEECH_ENDPOINT` et `AZURE_SPEECH_TIER=S0` présentes, `python3 voice_azure.py --texte`
   (script vocal relu, sans appel à Azure). La première synthèse réelle, protégée par le garde-budget, valide la voix.
   `python3 voice_azure.py --test` reste disponible mais est **payant** : seulement en cas de doute, compté au budget.
   La voix est **VÉRIFIÉ au registre** (VOX-0003, depuis le 30/11/2026) ; crédit obligatoire dans les sources et crédits :
   « Voix de synthèse : Microsoft Azure AI Speech — Vivienne ».
1. **Texte** dans `script.py`. Prononciation Azure : `SPOKEN_AZURE` (remplacements) et `LEXIQUE_AZURE` (API IPA) ;
   les anciens `SPOKEN` / `FIX` (graphies pour Piper, ex. « Djouzèppé ») ne servent plus.
2. `python3 voice_azure.py 1.0` → durée affichée. Faire écouter la voix à l'utilisateur (on ne peut pas l'écouter soi-même).
3. **Images** : d'abord `python3 biblio.py chercher <mots>` (la bibliothèque passe **avant** toute recherche externe) ;
   `python3 biblio.py extraire $CW_FILM <ID…>` copie les fichiers VÉRIFIÉ dans `src/`. Une ressource nouvelle est
   ajoutée au registre **au moment du téléchargement** (voir « Droits »), avec ses preuves, puis passée VÉRIFIÉ si les règles le permettent.
4. **Découpage** : écrire `film.py` en partant d'un film existant. Chaque plan est calé sur un mot avec `wt('scène', 'mot', occurrence)`.
   Attention : la recherche ignore majuscules et accents (« En » = « en », « Le » = « le ») : compter les occurrences ou viser un mot rare.
   `python3 film.py` signale trous, chevauchements et images manquantes. Charger les fichiers de données avec `load_geo()`
   (jamais `json.load(open(…))`), sinon ils échappent au relevé des ressources.
5. **Contrôle visuel** : `python3 render.py frames ...` sur les moments chargés, assembler une planche et regarder.
   **Contrôles systématiques avant tout rendu (règles du 07/12/2026, retours de l'éditeur sur Victor Hugo)** :
   - **lecture des surimpressions** : `python3 outils/lecture_surimpressions.py films/<slug>` → 0 surimpression sous
     2 s de lecture effective (entrée, sortie et fondus exclus ; ≥ 2,5 s au-delà de 25 caractères) ; sinon avancer
     l'apparition (début de phrase ou de plan) ou déplacer la coupe ; à défaut, supprimer la surimpression ;
   - **visages (contrôle permanent du 10/12/2026, charte § 8.3)** : chaque plan d'image déclare le visage du personnage
     identifié (`visage=(u0, v0, u1, v1)`, ou `visage=None`) ; le même outil vérifie toutes les 0,04 s, du début à la
     fin du mouvement, qu'aucune étiquette, date ni sous-titre ne le recouvre (code 1 sinon) ;
   - **écran titre et vignette** sur image fixe : anneau entier ou presque (`echelle_titre()` le garantit) ;
   - **écran titre sans sous-titre (V1.17, 13/12/2026)** : titre complet dit par la voix (scène « titre » de `script.py`,
     sans sous-titre) ; carton affiché après la disparition du dernier sous-titre qui le précède et effacé avant le
     suivant (`t_tit = S('titre') - 0,10`, voir `films/jules-cesar/film.py`) ; vérifié par `lecture_surimpressions.py` ;
   - **ordre de la fiche finale (V1.17, 13/12/2026)** : entrées déclenchées de haut en bas sur les mots de la voix qui les
     annoncent, dates chronologiques ; vérifier l'occurrence du mot visé (`wt(scène, mot, occurrence)`) : à Jules César,
     `e('il', 2)` déclenchait « 49 av. J.-C. » après « 44 av. J.-C. » ; vérifié par `lecture_surimpressions.py` ;
   - **synthèse partielle d'une phrase ajoutée** : si `prononciation.json` a évolué depuis la voix validée,
     `--partiel-estimer` liste aussi des phrases déjà validées à resynthétiser ; pour ne synthétiser que la phrase
     nouvelle, lancer `voice_azure.py` depuis une copie temporaire de l'atelier dont `prononciation.json` reprend le
     lexique de `vo_precedente/meta.json` (Jules César, 13/12/2026 : 1 phrase, 0,0038 € ; autres scènes identiques au bit près) ;
   - **sobriété du sound design (V1.17 § 11, 13/12/2026)** : impacts orchestraux (`hit()` / `impact()` : cuivres,
     timbale, cymbale) facultatifs, **deux au plus** par capsule, chacun sur un vrai sommet dramatique ou point de
     bascule (Jules César : un seul, l'assassinat) ; jamais sur chaque date ni par habitude ; la voix, la musique et le
     montage portent la dramaturgie ; chaque impact est déclaré avec sa justification
     dans `films/<slug>/effets_sonores.json` ; `python3 outils/sobriete_sonore.py <film>` (lit `music.mid`) doit renvoyer
     0 (bloquant dans `controle.py final`) ; écouter le mixage en entier : aucun effet répétitif ni oppressant.
     Un changement de musique seule n'exige pas de nouveau rendu d'image : `music.py`, `mix.py`, puis remultiplexer
     `out/muet.mp4` avec le nouveau `mix.wav` (mêmes réglages que `Film.rendre`) ;
   - **retouche de l'écran titre d'un film publié** (Garibaldi, Révolution, 13/12/2026) : fondu d'entrée du carton
     `fade(t, t_tit, 0.4)` avec `t_tit = S('titre') - 0.15`, voix et mixage inchangés ;
   - **fiche finale dans son état final** (toutes les idées affichées) : contenu entre y ≈ 150 et y ≤ 1650 ;
   - **pertinence narrative** : pour chaque plan, se demander si l'image montre ce que dit la phrase (personnage,
     lieu, institution, événement) ; une image d'ambiance n'illustre pas une évolution politique ou une idée
     abstraite quand une image directement liée existe (V1 de Victor Hugo : Johannot remplacé par Hugo représentant
     du peuple, Lafosse 1849, présenté en document) ;
   - **contrôle plan par plan (règle permanente du 08/12/2026, La guerre froide V1)** : « Cette image aide-t-elle
     réellement le spectateur à comprendre ce qui est dit à cet instant ? » ; sinon, revoir le choix. Photographies
     d'archives d'abord ; cartes, schémas et caricatures jamais en remplissage ; aucune photographie réutilisée ;
     ressource pertinente inaccessible → liste de fichiers à récupérer pour l'éditeur (DIRECTION_ARTISTIQUE.md § 12) ;
   - **cartes animées** : planche de **tous les états d'animation** (intermédiaires compris), transitions continues
     entre échelles, rien derrière les sous-titres, contraste des sous-titres sur chaque aplat ;
   - **bords** : aucun montage, passe-partout, cadre doré ni bord de toile visible au début ou à la fin d'un mouvement.
   - **Prononciation** : relire le texte vocal pour les noms propres et les liaisons ; toute correction va dans
     `prononciation.json` (phonèmes IPA en SSML, texte affiché inchangé) ; corriger une voix livrée par synthèse
     partielle (`voice_azure.py --partiel-estimer`, puis `--partiel` après accord de l'éditeur sur le coût, voix
     précédente conservée dans `vo_v1/` et désignée par `CW_VOIX_PRECEDENTE`).
     Règles de préparation du texte vocal (`prononciation.json`, clé `regles_preparation`, 08/12/2026) : préférer
     une graphie vocale à un phonème IPA pour une liaison (échec de l'IPA sur « Moyen Âge » → « moyenne âge ») ; une
     virgule du seul texte vocal pour une respiration ; un trait d'union pour souder un nom et son numéro de règne
     (« Napoléon-trois »), de préférence dans une phrase sans sous-titres (minutage proportionnel).
     **Texte de synthèse seulement (V1.14)** : une graphie de substitution de **même longueur** se déclare dans
     `RACCORDS_AZURE` de `script.py` (ex. « Urbain II » → « Urbain-deux » devant voyelle ; minutage mot à mot conservé),
     un phonème dans `LEXIQUE_AZURE` ; jamais dans les sous-titres ni à l'écran.
   - **Sujet de l'image (V1.14)** : notice relue pour chaque image ; pour une enluminure, la partie exacte du folio
     (registre haut / bas, scène) est notée dans `ressources.py` et vérifiée face à la phrase ; personnage nommé :
     représentation identifiable (inscription, notice, attributs).
   - **Surimpressions explicatives (V1.14)** : ce qu'on voit (qui, quoi) ; auteurs et dates des œuvres dans
     `credits_complements.json` (« Sources et crédits »), pas à l'écran.
   - **Titre entendu (V1.14)** : scène vocale « titre » dite pendant le carton d'ouverture, sans sous-titre ; carton
     effacé peu après la fin de la phrase (`wt('titre', <dernier mot>, end=True)`).
   - **Écoute du MP4 final (V1.14)** : noms propres, liaisons, jonctions entre phrases et raccords de synthèse partielle
     écoutés dans le MP4 assemblé ; à défaut d'écoute possible ici, analyse du signal aux jonctions et demande d'écoute
     explicite à l'éditeur dans la livraison.
   - **Noms de règne (règle permanente du 11/12/2026, Garibaldi)** : `voice_azure.py` lie automatiquement le numéro au
     nom par un trait d'union dans le texte vocal (« Napoléon-trois », « Victor-Emmanuel-deux », « Louis-seize ») ;
     l'affichage garde « Napoléon III ». Vérifier avec `voice_azure.py --texte` ; pour un film déjà synthétisé, synthèse
     partielle des seules phrases concernées (`--partiel-estimer`, puis `--partiel`). Contrôle final : écouter chaque nom
     de règne dans le MP4 monté (pause ou liaison parasite entre le nom et le numéro) ; à défaut d'écoute ici,
     spectrogramme du passage et demande d'écoute à l'éditeur.
   - **Une image, une séquence ; le bon plan au bon moment (V1.15)** : après `film.py usage`,
     `python3 outils/reprises_images.py $CW_FILM` (code 0 exigé ; rappels narratifs dans `rappels_narratifs.json`) ;
     `python3 outils/cadrages.py $CW_FILM` (code 0 exigé : limites des documents hors champ, panoramiques justifiés) ;
     relire `controle/coupes.txt` coupe par coupe avec la voix (s'arrêter à l'apparition du plan : les mots déjà
     entendus justifient-ils l'image ?) ; vérifier sur téléphone le détail motivant de chaque archive ; livres présentés
     par couverture vérifiée ou carton original sans signature de la série. Corriger doublons et décalages en interne.
   Zones : sous-titres à y≈1340 ; étiquettes vers y≈1150 ; légendes de carte sous 1450 ; crédit en haut à gauche (y≈236).
6. **Contrôle des droits avant rendu** : `python3 controle.py avant-rendu $CW_FILM` (≈ 1 min). Tant qu'il est BLOQUÉ,
   remplacer les ressources signalées (pistes proposées dans `controle/rapport.md`, sinon recherche externe documentée).
7. `python3 music.py && python3 mix.py`
8. `CW_OUT=$CW_FILM/out_v1 python3 render.py video 300`, puis assembler :
   ```bash
   ffmpeg -i out_v1/video_silent.mp4 -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 9M -maxrate 12M -bufsize 18M \
     -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart <Titre>.mp4
   ffmpeg -i <Titre>.mp4 -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -crf 25 -maxrate 1800k -bufsize 3600k \
     -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart <slug>.mp4
   ```
9. **Bilan budgétaire (obligatoire après chaque vidéo)** : `python3 garde_budget.py bilan <slug>` ; le transmettre à
   l'éditeur avec le rappel de vérifier la facturation réelle (https://portal.azure.com/ → Gestion des coûts + facturation
   → AzureSignup → Analyse des coûts → filtrer sur la ressource culture-scroll-speech ; décalage de remontée possible).
10. **Contrôle final + dépôt** : `python3 publier.py $CW_FILM --video <slug>.mp4 --affiche-t <t> --out $CW_FILM/out_v1`.
   Refus automatique si une image revient hors de sa séquence sans rappel narratif déclaré (V1.15), si une ressource n'est pas VÉRIFIÉ, si une attribution obligatoire manque à l'écran, si la voix
   n'est pas Azure S0, ou si la vidéo est antérieure au dernier rendu ou mixage. Ne jamais copier une vidéo à la main dans `videos/`.
11. **Appli** : ajouter l'entrée dans la liste `B` de `index.html` (dépôt `MattCultureWorkout/culture-scroll`) avec
   `mp4:`, `poster:` et `cred:'https://mattcultureworkout.github.io/culture-scroll-videos-1/credits/<slug>.json'` (bouton « Sources et crédits »),
   plus `r` (à retenir), `key` (date clé) et `q` (question de quiz). Avant tout envoi de l'appli : `python3 controle.py appli <chemin>/index.html`.
   Envoyer sur GitHub seulement après validation de l'utilisateur.
   Fichiers < 100 Mo ; dépôt < 1 Go (≈ 20 vidéos) → ensuite créer `culture-scroll-videos-2` (l'utilisateur doit le créer et donner l'accès à l'appli Claude).

12. **Clôture (procédure permanente, Guidelines V1.16 § 13.2)** — la publication d'un film validé comprend toujours :
   1. publication (`publier.py`, étapes 10-11), fiche avec « À retenir » et quiz, **vérification en ligne** (Chromium,
      iPhone simulé : la fiche lance le bon MP4, « Sources et crédits » s'ouvre, aucune erreur console) ; si une
      préversion de l'appli existe sur une branche, y ajouter la capsule **sans** publier la préversion ;
   2. **sauvegarde** : `atelier/films/<slug>/` (code, script vocal, sous-titres, minutage, partition, métadonnées) ici ;
      dans le dépôt privé `productions/<slug>/` : planche, scripts éditorial et vocal, voix finale `vo/`, mixage final,
      sous-titres, crédits, rapports de droits et de contrôle, vignette, master validé (fichiers < 100 Mo ; au-delà,
      noter la commande de reconstruction) ; ressources et preuves dans le registre et le magasin ; branches distantes
      vérifiées, rien d'utile laissé en local ;
   3. `SUIVI.md` : version publiée, liens, commits, bilan Azure ;
   4. **règles** : enseignements du film intégrés aux documents de référence (nouvelle version des Guidelines,
      `DIRECTION_ARTISTIQUE.md`, ce fichier, outils de contrôle) ; version précédente archivée, documents
      synchronisés ; versions à jour vérifiées sur GitHub et dans le dossier de reprise (V1.15) ;
   5. **mémoire** : dossier de reprise actualisé dans un nouveau dossier daté `memoire_chatgpt/<date>/` du dépôt privé
      (synthèse générale, prompt de reprise, ZIP), fourni à l'éditeur ; jamais dans un dépôt public ;
   6. bilan Azure (étape 9) et rappel du chemin de la facture réelle.

## Règles de la collection (depuis le film Révolution)

> Règles de l'ancien moteur, conservées pour les films existants. Pour toute nouvelle capsule, la charte
> `DIRECTION_ARTISTIQUE.md` prévaut (aucun écran final de signature : le film se termine sur la fiche « Ce qu'il faut
> retenir »).

- **Aucune signature ni logo** : l'écran final montre titre, dates et phrase d'accroche, rien d'autre (`kit.end_card`).
- Chaque événement est daté ; dates structurantes en grand (`date_stamp`), les autres en étiquette.
- Le récapitulatif final (frise) n'est fait que si le brief le demande (Révolution : non).

## Droits : bibliothèque, contrôle bloquant, crédits (obligatoire depuis le 29 novembre 2026)

**Politique.** Seules entrent dans une vidéo définitive les ressources au statut **VÉRIFIÉ** du registre
`registre.csv` (dépôt `culture-scroll-bibliotheque`). Admis : domaine public en France et dans l'UE (auteur mort depuis plus de 70 ans, ou œuvre
anonyme publiée depuis plus de 70 ans), CC0, CC BY (attribution). Exclus : NC, ND, BY-SA (sauf validation explicite de
l'utilisateur), provenance inconnue, ressource soumise à autorisation ou redevance (ex. œuvres de collections publiques
italiennes, Codice dei beni culturali art. 107-108). « Public domain in the USA » ne suffit **jamais**.
En cas d'incertitude sérieuse : remplacer, ne pas demander d'autorisation. Ne jamais remplacer une belle image par un
visuel rudimentaire : chercher une œuvre de qualité équivalente.

**Bibliothèque** (dépôt `culture-scroll-bibliotheque`) : `registre.csv` (une ligne par ressource : identifiant, statut, auteur et dates,
dates de l'œuvre et de publication, institution, URL exactes, empreinte SHA-256, base juridique, licence, conditions
commerciales et de modification, restrictions, crédit, mention obligatoire à l'écran, preuves, date de vérification,
mots-clés, vidéos qui l'utilisent), `f1:` ou `f2:fichiers/<ID>.<ext>` (fichier exact, dans le magasin indiqué), `preuves/` (notices, pages de titre,
légendes, pages de licence). Les fichiers de cartes, de polices, la banque de sons et la voix peuvent ne pas être
stockés (régénérés à l'identique par `setup.sh`) : leur empreinte suffit.

- Ajouter : `python3 biblio.py ajouter <fichier> categorie=oeuvre titre=… auteur=… auteur_deces=1835 date_oeuvre=…
  url_source=… url_fichier=… base_juridique=auteur_decede licence="Domaine public" statut_oeuvre="Domaine public en France
  et dans l’UE : auteur mort en 1835" usage_commercial=oui modification=oui credit="…" preuves=<fichier dans preuves/>
  date_verification=AAAA-MM-JJ mots_cles="…" premiere_video=<slug>` puis `python3 biblio.py statut <ID> VÉRIFIÉ`
  (refusé tant qu'une règle échoue : l'outil dit laquelle).
- Bases juridiques : `auteur_decede` (année de décès obligatoire), `auteur_inconnu_ancien` (**présomption, jamais une
  preuve absolue** : auteur non identifié malgré recherche, œuvre datée par une source d’au plus tard *année courante − 176*,
  soit 1850 en 2026 ; justification obligatoire ; listée à part dans chaque rapport ; à remplacer en cas de doute), `anonyme` (publication anonyme **prouvée** : colonne
  `justification` + preuve), `acte_officiel`, `donnees_publiques`, `licence_libre`, `creation_originale`, `contrat_commercial`.
- **L’absence de nom d’auteur dans un livre ne prouve pas qu’une œuvre est anonyme** : une photographie ou une gravure
  non créditée publiée après 1860 reste À VÉRIFIER tant que son auteur n’est pas identifié (année de décès) ou que sa
  publication anonyme n’est pas établie par une source (catalogue d’institution, première édition sans nom…).
- Une reproduction « d’après » un tableau n’est libre que si c’est une reproduction photographique fidèle (pas de droit
  propre) ; une gravure d’interprétation a son propre auteur, à dater.
- Photo d'une sculpture ou d'un objet : la photographie elle-même doit aussi être libre (le noter dans `statut_oeuvre`).
- Le registre est la seule source des crédits : corriger le registre, jamais seulement l'écran.

**Relevé automatique.** `lib.use()` note chaque image, police et fichier de données réellement chargés (avec empreinte),
`lib.shown()` chaque texte affiché. Le contrôle compare ce relevé au registre par empreinte : un fichier remplacé sous le
même nom est détecté. Une licence qui exige une mention à l'écran (colonne `attribution_video`, ex. « Cliopatria ») bloque
la vidéo si ce texte n'apparaît dans aucun crédit.

**Rapport de validation** (`controle/rapport.md`, copié dans `rapports/<slug>.md` à la publication) : nombre de ressources,
réutilisées depuis la bibliothèque, nouvelles, incertitudes restantes, statut VALIDÉ / BLOQUÉ, lien vers le registre.
Ce contrôle informatique ne constitue pas une certification juridique.

**Publication sécurisée.** Les deux dépôts se déploient par GitHub Actions (`.github/workflows/pages.yml`) :
le dépôt des vidéos ne publie une vidéo que si `rapports/<slug>.json` est VALIDÉ avec la même empreinte (vidéo et
affiche) ; l'appli ne se déploie que si chaque vidéo Culture Workout est validée (avec `cred:`) et chaque vidéo YouTube
inscrite au registre des sources tierces. Sinon le déploiement est annulé et le site en ligne reste inchangé.
Exception transitoire : les fichiers exacts de `rapports/ANTERIEURES.json` (vidéos publiées avant le contrôle).

**Dépôt dédié et magasins (migration faite le 29/11/2026).** Voir le `LISEZMOI.md` de `culture-scroll-bibliotheque` :
registre et preuves dans ce dépôt léger, fichiers dans des dépôts « magasins » de ≈ 900 Mo, jamais réécrits.
`biblio.py verifier` signale un magasin plein : demander alors à l'utilisateur de créer le dépôt suivant
(`culture-scroll-bibliotheque-fichiers-3`, privé, accès à l'appli Claude et à l'environnement cloud), l'ajouter à
`magasins.json` et en faire le magasin `courant` (fait pour `f2` le 12/12/2026). `biblio.py chemin <ID>` donne le fichier exact d'une ressource.

**Sauvegarde et audit.** Le registre est versionné sur GitHub. `python3 biblio.py sauvegarde` produit une archive ZIP
complète (à envoyer à l'utilisateur après chaque lot) ; `python3 biblio.py audit` prépare le dossier pour un audit
indépendant (ChatGPT, juriste) avec ses consignes. `python3 biblio.py verifier` revérifie tout le registre.
Tests du dispositif : `python3 outils/test_droits.py` (33 tests, ≈ 1 min 30, tous doivent réussir).

## Configuration Azure (une seule fois, conservée entre les sessions)

La clé n'est **jamais** écrite dans le dépôt ni donnée dans la conversation : elle est enregistrée comme **secret
réseau** de l'environnement cloud Claude ; le proxy l'ajoute aux requêtes vers Azure, la session ne la voit pas.
Dans claude.ai/code → nom de l'environnement au-dessus de la zone de saisie → réglages de l'environnement :
1. **Network secrets → Add secret** : hôte exact `francecentral.api.cognitive.microsoft.com` (sans `*.`), en-tête
   personnalisé `Ocp-Apim-Subscription-Key`, sans préfixe, valeur = clé 1 de la ressource culture-scroll-speech.
2. **Environment variables** (non secrètes) : `AZURE_SPEECH_ENDPOINT=https://francecentral.api.cognitive.microsoft.com`
   et `AZURE_SPEECH_TIER=S0`.
3. **Network access** : ajouter `*.blob.core.windows.net` (résultats de synthèse, liens signés sans clé).
Vérification (payante, comptée par le garde-budget, seulement en cas de doute) : `python3 voice_azure.py --test`.
VOX-0003 est VÉRIFIÉ depuis le 30/11/2026 (`DROITS.md` § 9).

## Vidéos de tiers dans l'appli (YouTube)

Registre `sources_tierces.json` du dépôt de l'appli : une vidéo YouTube n'est intégrée que si elle est publiée par le
titulaire des droits ou sa chaîne officielle, avec l'intégration autorisée, via le lecteur officiel non modifié.
En usage commercial, intégrer une vidéo mise en ligne sans autorisation expose à une présomption de connaissance
(CJUE, GS Media, 2016) : vérifier la chaîne avant tout ajout. Les conditions de YouTube interdisent de vendre de la
publicité autour de pages dont le contenu YouTube est l'essentiel. Le déploiement de l'appli refuse toute vidéo
absente du registre ou non VÉRIFIÉ (les vidéos présentes au 29/11/2026 sont tolérées jusqu'à leur vérification).

**Décision de l'éditeur (29/11/2026) :** les 13 vidéos YouTube présentes dans l'appli sont **provisoires** et seront
remplacées par des capsules Culture Workout. Leur audit juridique est **abandonné** : ne pas les vérifier, ne pas les
enrichir. Elles restent tolérées en l'état jusqu'à leur remplacement ; toute **nouvelle** vidéo YouTube suit la règle ci-dessus.

## Trouver des images (contrainte réseau)

### Méthode d'approvisionnement (règle opérationnelle du 07/12/2026, à éprouver)

Leçon de l'incident du 07/12/2026 : un téléchargement Commons qui attendait 10 min à chaque refus 429 (`retry-after: 600`),
avec 4 tentatives par image et 27 images, aurait pu tourner des heures sans rien produire. Pour ~200 capsules,
l'approvisionnement doit rester court, borné et traçable.

1. **Bibliothèque d'abord** (`biblio.py chercher <mots>`) : toute ressource VÉRIFIÉ pertinente est réutilisée ; toute
   nouvelle ressource récupérée y est inscrite (fichier exact, notice, preuves), même si elle n'est finalement pas montée.
2. **Budget de temps** : **20 minutes au total par capsule** pour la recherche et les téléchargements (hors rendu).
   Noter l'heure de début (`date -u +%s > t0`) et vérifier le temps écoulé à chaque étape ; à l'échéance, **arrêter**,
   même s'il manque des images, et ne pas prolonger de sa propre initiative.
3. **Trois sources au plus par image manquante**, dans l'ordre : bibliothèque → Paris Musées (Carnavalet…) → Met /
   Art Institute of Chicago / Cleveland → autres institutions libres et accessibles → Wikimedia Commons. **Première
   image pertinente, de bonne qualité et juridiquement exploitable trouvée = retenue** (pas de quête du mieux).
   La facilité de téléchargement n'est jamais un critère de choix ; une carte doit avoir une fonction pédagogique réelle,
   jamais compenser l'absence d'un tableau ; pas d'image de remplissage ; limiter les réemplois d'une même œuvre.
4. **Délais d'expiration partout** : chaque requête `curl -m 15` à `-m 20` (notice, recherche) et `-m 80` (fichier), le
   tout sous `timeout <s>` ; chaque commande de lot sous `timeout` (≤ 300 s) ; **aucune boucle d'attente prolongée,
   aucun téléchargement en arrière-plan non surveillé**, aucun `sleep` de plusieurs minutes.
5. **Erreurs 429 et 403 : abandon de la source pour la session**, sans nouvelle tentative (respect des restrictions du
   fournisseur ; ne jamais les contourner). Un 403 « agent proxy: no rule … allows this host » vient de l'environnement
   (hôte non autorisé) : le noter, ne pas insister. Un `000` (connexion refusée) = hôte bloqué par le réseau.
6. **Intégrité** de chaque fichier reçu : code HTTP 200, taille plausible, ouverture et `Image.verify()` par Pillow
   (une page d'erreur HTML enregistrée en `.jpg` est le cas typique), résolution relevée (côté court ≥ 1 080 px pour un
   plan plein cadre sans agrandissement excessif), empreinte SHA-256 ; réduction à 3 000 px au plus ; puis inscription.
7. **Identifier ≠ récupérer.** Une ressource excellente mais non téléchargeable est consignée comme **IDENTIFIÉE** (titre
   exact, auteur, notice, URL de la page, lien direct du fichier, licence relevée et justificatifs, passage du film) —
   dans `ressources.py` du film et une liste `A_RECUPERER.md` livrée à l'éditeur — mais n'est **ni disponible ni
   vérifiée** tant que le fichier n'a pas été récupéré, contrôlé et inscrit. Ne pas confondre indisponibilité technique
   et absence de ressource. Le film remplace ces plans par un carton « À FOURNIR » (`NAP_ESSAI=1`) et refuse le rendu
   définitif tant qu'il en reste.
8. **Quand le réseau de la session bloque** : (a) l'éditeur télécharge lui-même les fichiers de la liste et les dépose
   (dossier de la conversation ou dépôt privé), puis Claude contrôle et inscrit ; (b) relancer plus tard dans une autre
   session (l'adresse de sortie change parfois) ; (c) demander l'autorisation d'un hôte dans les réglages de
   l'environnement s'il s'agit d'un refus du proxy. Jamais de contournement d'une limite du fournisseur.
9. **Livraison groupée** : à la fin de la phase, une planche contact (une vignette par plan, dans l'ordre, avec le
   passage illustré, la source et l'état : disponible / à vérifier / à fournir / sans solution) et la liste des
   problèmes ; pas de validation image par image pendant la recherche ; rendu seulement après validation de la planche
   (`films/napoleon-da/planche_icono.py`).

**État des sources constaté (07/12/2026, depuis l'environnement cloud)** :

| Source | État | Remarque |
| --- | --- | --- |
| Bibliothèque (`biblio.py`) | fiable | réutiliser avant toute recherche |
| Metropolitan Museum (API v1.1, `images.metmuseum.org`) | fiable, rapide | `isPublicDomain` par objet ; peu de grands tableaux napoléoniens |
| Art Institute of Chicago (API, IIIF) | fiable, rapide | `is_public_domain` par objet |
| Europeana (`api2demo`) | répond | surtout des gravures, vignettes 400 px ; original chez le fournisseur |
| Paris Musées | difficile | recherche du site en JavaScript, page « Service indisponible » ; API à jeton |
| Wikimedia Commons | **instable** | 429 sur `upload.wikimedia.org` (`retry-after: 600`) puis sur l'API ; vignettes : largeurs standard seulement (… 1280, 1920, 3840) sinon 400 |
| National Gallery of Art, Rijksmuseum | bloqués | connexion refusée par le réseau de la session (`000`) |
| Gallica | bloqué | 403 Cloudflare |

### Sources et accès (détail)

- **GitHub** est toujours joignable. **GITenberg** (miroirs des livres Gutenberg, illustrations incluses) :
  `git clone --depth 1 https://github.com/GITenberg/<Titre-avec-tirets>_<numéro>` ; chercher les dépôts avec
  `curl "https://api.github.com/search/repositories?q=<mots>+user:GITenberg"` (10 recherches/minute sans jeton).
  Sources utilisées : voir chaque film. Utiles pour plusieurs sujets :
  `The-Mentor-Napoleon-Bonaparte-Serial-No-38_49810` (planches HD), `Builders-of-United-Italy_43607` (portraits du Risorgimento),
  `Marie-Antoinette_69542` (Belloc, 1909 : nombreux **documents d'archives** de la Révolution),
  `The-French-Revolution-of-1789-As-Viewed-in-the-Light-of-Republican-Institutions_59162` (Abbott : ~90 gravures),
  `Jacques-Louis-David-and-the-French-Revolution_75887` (œuvres de David en HD), `The-French-Revolution-1789-1795_71688` (cartes),
  `The-life-of-Voltaire_56476`, `The-Makers-of-Modern-RomeIn-Four-Books_40135`.
- **Ordre de recherche** : bibliothèque d'abord (`biblio.py chercher`, puis les essais conservés dans
  `essais/2026-11-30_approvisionnement/` des dépôts privés : manifeste, images, justificatifs) ; puis les musées en
  accès ouvert (Met, Cleveland, Art Institute of Chicago), Paris Musées, la NASA pour l'espace ; Commons pour les grandes
  œuvres absentes des musées ; enfin les fonds de repli (Library of Congress, Internet Archive, GITenberg).
  Stocker les images en **3000 px sur le côté le plus long** (sauf recadrage exigeant), garder la notice de la source
  comme justificatif. Résultats des essais du 30/11/2026 par sujet : `SUIVI.md` (dépôt privé).
- **Hôtes autorisés dans l'environnement « Culture Scroll »** (34, état au 30/11/2026) — Azure :
  `francecentral.api.cognitive.microsoft.com`, `*.blob.core.windows.net` ; conditions Microsoft (justificatifs de la
  voix) : `www.microsoft.com`, `learn.microsoft.com` ; Wikimedia : `commons.wikimedia.org`,
  `upload.wikimedia.org`, `thumb.wikimedia.org` (vignettes), `www.wikidata.org` ; musées : `collectionapi.metmuseum.org`,
  `images.metmuseum.org`, `openaccess-api.clevelandart.org`, `openaccess-cdn.clevelandart.org`, `api.artic.edu`,
  `www.artic.edu`, `apicollections.parismusees.paris.fr`, `www.parismuseescollections.paris.fr` ; NASA :
  `images-api.nasa.gov`, `images-assets.nasa.gov` ; bibliothèques et archives : `www.loc.gov`, `tile.loc.gov`,
  `archive.org`, `www.siv.archives-nationales.culture.gouv.fr`, `www.archives-nationales.culture.gouv.fr`,
  `francearchives.gouv.fr`, `archives.paris.fr`, `www.archives-lyon.fr`, `recherches.archives-lyon.fr`,
  `catalog.archives.gov`, `www.dvidshub.net`, `gallica.bnf.fr` ; agrégateurs : `api.europeana.eu`, `www.europeana.eu`,
  `api.openverse.org`, `www.gutenberg.org`.
  Un refus « 403 … agent proxy: no rule or network setting allows this host » vient de l'environnement (hôte à
  autoriser dans ses réglages) ; tout autre 403/429/503 vient du fournisseur : le respecter, ne jamais le contourner.
- **Metropolitan Museum** : recherche `collectionapi.metmuseum.org/public/collection/v1.1/search?q=…&hasImages=true&limit=…`
  (l'ancienne `v1/search` est retirée depuis le 01/10/2026), notice `…/v1/objects/<id>` (`isPublicDomain`,
  `primaryImage`). CC0 pour les objets du domaine public ; beaucoup de Monet du Met ne sont pas libres.
- **Cleveland Museum of Art** : `openaccess-api.clevelandart.org/api/artworks/?q=…&has_image=1` ; champ
  `share_license_status` (CC0) ; image `images.print` (≈ 3400 px), TIFF `images.full` très lourd.
- **Art Institute of Chicago** : `api.artic.edu/api/v1/artworks/search?q=…&fields=…` (`is_public_domain`, `image_id`) ;
  image IIIF `www.artic.edu/iiif/2/<image_id>/full/3000,/0/default.jpg` (certaines plafonnées à 843 ou 2250 px).
  Le site web impose une vérification aux navigateurs ; l'API non.
- **NASA** : `images-api.nasa.gov/search?nasa_id=…` ou `?q=…&media_type=image`, puis la liste des fichiers (`href`) et
  le fichier `~orig`. Droits : voir `DROITS.md` (vérification individuelle, inscription au registre à décider).
- **Paris Musées** : sans jeton, rechercher par le navigateur intégré (Playwright) sur
  `www.parismuseescollections.paris.fr/fr/recherche?keywords=…` (page en JavaScript), puis télécharger
  `…/fr/zip/oeuvre/<id>` : ZIP contenant l'image HD, le cartel (mention « CC0 Paris Musées ») et le guide des bons
  usages, à garder comme justificatifs. Respecter 10 s entre deux requêtes (`Crawl-delay`).
- **Archives** : Archives nationales (réutilisation libre avec crédit, salle de lecture virtuelle sans API, iconographie
  en ligne limitée aux cartes et plans) ; Archives municipales de Lyon (Licence ouverte, recherche
  `recherches.archives-lyon.fr/search/results?q=…&facet_media=image` ; conditions au-delà de 100 fichiers : voir
  `DROITS.md`) ; FranceArchives et DVIDS : mur anti-robot ; NARA : clé d'API requise.
- **Wikimedia Commons** : l'adresse de sortie partagée reçoit des **HTTP 429** fréquents (`retry-after` jusqu'à
  600 s ; Wikidata est sur la même infrastructure). **Au premier 429, abandonner Commons pour la session** (règle du
  07/12/2026, ci-dessus) et consigner les ressources identifiées. `outils/cq.py search "requête"` pour les noms exacts.
- **Gallica** (SRU, IIIF, site) : bloqué par Cloudflare (403 « Attention Required ») depuis l'espace de travail.
  Nombre de fichiers Gallica sont copiés sur Commons, mais leur notice BnF porte la mention
  `NoC-OKLR` (réutilisation commerciale payante) : **exclus** par décision de l'éditeur (30/11/2026), y compris leurs
  copies sur Commons (vérifier la source réelle de chaque photo des années 1900–1940).
- **Europeana** : l'API exige une clé gratuite (`wskey`, inscription sur europeana.eu ; la clé de démonstration publique
  `api2demo` ne sert qu'aux essais). Recherche et métadonnées complètes (droits normalisés) ; seules des vignettes de
  400 px sont servies par Europeana, l'original reste chez le fournisseur (souvent Gallica). Le site europeana.eu
  impose une vérification Cloudflare.
- **Paris Musées** : l'API exige un jeton gratuit (inscription sur apicollections.parismusees.paris.fr) ; la recherche
  du site ne fonctionne qu'en JavaScript. Œuvres du domaine public en CC0.
- **Openverse** : moteur de recherche (pas un fonds) ; sans compte, quota anonyme épuisé en deux requêtes (blocage de
  plusieurs heures). Les fichiers restent chez Wikimedia ou Flickr (`live.staticflickr.com`, non autorisé).
- **Project Gutenberg** (`www.gutenberg.org`) : interdit l'accès automatisé au site ; préférer GITenberg (GitHub, ci-dessus).
- **Library of Congress** (`www.loc.gov/pictures/…?fo=json`) et **Internet Archive** (`archive.org/advancedsearch.php`) :
  API ouvertes et rapides, utiles en repli ; vérifier les droits de chaque notice (souvent « rights not evaluated »).
- Données : Cliopatria (`Seshat-Global-History-Databank/cliopatria`, fichier zippé de 47 Mo) pour les frontières d'une année ;
  recaler sur les côtes Natural Earth (voir `films/garibaldi/build_italie.py`).

- **Photographies contemporaines** (première capsule d'économie, « L'inflation », 05/12/2026) : Commons reste la source
  principale, mais l'API est bridée (429). Méthode qui marche : chercher, puis lire le wikitexte **sans API**
  (`commons.wikimedia.org/w/index.php?title=File:<nom>&action=raw`) et télécharger la vignette **3 840 px** du serveur
  `thumb.wikimedia.org` (rapide ; jamais d'agrandissement ; TIFF : préfixe `lossy-page1-<n>px-`) :
  `films/inflation/recherche/dlr.py` (notice + wikitexte conservés comme justificatifs), inscription
  `films/inflation/recherche/inscrire.py`. Openverse : 429 dès la première requête ; StockSnap : Cloudflare 403 ;
  Library of Congress : résultats hors sujet pour l'actualité économique.
  Licences : photos **Unsplash** reprises sur Commons = CC0 seulement si publiées avant juin 2017 (date lisible dans
  l'identifiant `photo-<horodatage unix en ms>` de l'URL Unsplash) ; **Pixabay** = CC0 seulement si mises en ligne avant
  janvier 2019 et confirmées (`{{Pixabay|status=confirmed}}`) ; **service audiovisuel de la Commission européenne**
  (`{{EC-Audiovisual Center}}`) = CC BY 4.0, mention « © Union européenne, <année> » ; billets en euros : reproduction
  admise si elle ne peut être confondue avec un vrai billet (décision BCE/2013/10) ; bâtiments récents : liberté de
  panorama du pays de prise de vue. Exclure : photos d'origine douteuse (comptes Flickr qui reprennent des images
  d'agences), marques en gros plan, panneaux portant des noms ou téléphones de particuliers, personnes identifiables
  en situation dévalorisante. Une photo générique moderne n'est jamais présentée comme une archive : pour la crise du
  Covid, photos authentiques datées (Londres, printemps 2020), sans date affichée.

Règles éditoriales :
- Chaque œuvre porte un crédit (artiste · titre · date) ; une œuvre postérieure à l'événement est datée pour qu'on ne la prenne pas pour un document d'époque.
- Un plan de repli (image manquante) doit avoir **son propre crédit exact** : utiliser `pick()` et un crédit conditionnel.
- Cartes et graphiques sont marqués « Carte animée » / « Animation ».
- Recadrer les planches qui portent une légende imprimée (paramètre `crop`).
- Toute ressource (y compris une photo de personne réelle) doit être conforme à `DROITS.md` et VÉRIFIÉ au registre :
  domaine public, CC0 ou CC BY ; CC BY-SA et NASA seulement après validation spécifique (Guidelines V1.4 § 11.2).
  Respecter le droit à l'image des personnes photographiées récemment.
- Vérifier tout chiffre ajouté à l'écran (recherche web) avant de l'afficher.

## Leçons

- Voix : Azure fr-FR-VivienneMultilingualNeural (S0, débit, ton et volume par défaut) depuis le 29/11/2026 ; pauses 0,28 s entre phrases ; on ne peut pas écouter le rendu, faire valider le son par l'utilisateur.
- Cartes : toujours découper les polygones à la zone visible (shapely) ; la caméra est bornée par le cadre de la carte (`view_bbox`) :
  pour décaler le cadrage, changer le cadre **et** la clé de cache (`AnimMap('monde2', …)`).
- Texte sur gravures claires : les dates et étiquettes ont un halo sombre (`halo()` dans engine.py).
- Rendu complet ≈ 7 à 8 min pour 3 min de film avec 2 processus (≈ 15 min pour 5 min) ; segments déjà rendus réutilisés si `CW_OUT` inchangé.
- L'encodage final (preset medium, 1080p) prend plusieurs minutes : le lancer en arrière-plan.
- Ne pas utiliser `rm` avec un joker sur des chemins relatifs (bloqué) : changer plutôt de dossier de sortie.
- Pilote Jules César (30/11/2026) : `wt()` ignore casse et accents, et « en », « le », « à » reviennent souvent : viser un
  mot rare ou compter les occurrences ; pré-construire les cartes (`F.getmap`) avant tout rendu parallèle d'images de
  contrôle (sinon cache corrompu) ; un titre « Ce qu’il faut retenir. » sur deux lignes n'est pas reconnu par le
  contrôle : l'afficher en une seule chaîne ; Azure annonce un peu plus de caractères facturés que l'estimation
  (+2,5 % sur Jules César : 5 394 contre 5 264), ce qui inscrit une ligne INCERTAIN et bloque le garde-budget jusqu'à
  examen par l'éditeur ; Commons : 429 avec attente de 600 s fréquente, prévoir les téléchargements en arrière-plan.
- **Napoléon, documentaire de référence (06-07/12/2026)** :
  - Ordre de fin de production : `film.py usage` et `film.py vignette` **avant** `film.py video` (le contrôle exige une
    vidéo postérieure au relevé d'usage et au mixage) ; sinon ré-assembler la vidéo depuis `muet.mp4` + `mix.wav` avec
    les mêmes commandes ffmpeg que `Film.rendre`.
  - Le titre de la fiche est dessiné sur deux lignes : `film.py usage` le relève aussi d'un seul tenant (sinon
    `controle.py` bloque « Ce qu'il faut retenir non affiché »).
  - Sous-titres : relire la largeur des lignes (≤ 960 px environ) et la durée (≥ 1 s) après chaque nouvelle voix ;
    regrouper les fragments trop brefs, recouper les lignes trop larges ; `fin` force l'effacement (« Son nom ? » avant
    le titre d'ouverture).
  - Planche iconographique avant toute synthèse : début / fin de chaque plan **et facteur d'agrandissement** (> 1 = image
    agrandie) ; l'éditeur arbitre une fois, sur la planche complète ; aucune requête Azure avant sa validation.
  - Synthèse partielle : les scènes reprises gardent un audio identique au bit près, mais leur minutage relu peut
    différer d'1 ms (arrondi) : reprendre le `timing.json` précédent pour ces scènes, afin que les images restent
    identiques.
  - **Non-régression après correction** : ne pas comparer les vidéos encodées (les morceaux de rendu se déplacent avec la
    durée) ; comparer les images brutes de l'ancien code (`git worktree` du commit validé) et du nouveau, toutes les
    0,5 s (empreinte SHA-256 de `film.frame(t)`), puis examiner chaque intervalle différent.
  - Documents historiques : `Document` (jamais `Photo`) ; cartes à petite échelle : `Carte.derouler` (antiméridien).
  - Rendu complet ≈ 10 min pour 3 min (4 processus) ; synthèse complète ≈ 1 min ; contrôle final ≈ 2 min.
  - Déploiement GitHub Pages : échec passager possible à l'étape `deploy-pages` (« No artifacts named github-pages »)
    alors que le contrôle est passé : relancer le travail échoué ou le flux une fois ; le site en ligne reste l'ancien,
    cohérent, en attendant.
    Si la relance du seul travail échoué répond « Multiple artifacts » (Les croisades, 10/12/2026), relancer le flux
    entier par `workflow_dispatch` (`gh api -X POST repos/<dépôt>/actions/workflows/pages.yml/dispatches -f ref=main`).
- Capsule « L'inflation » (05/12/2026, sujet contemporain et abstrait) : montants à l'écran avec espace fine insécable
  avant € et % (`NB` dans script.py) ; `voice_azure.py` lit ces montants en toutes lettres (`montants()`, vérifier avec
  `--texte`) ; les groupes de chiffres sont fusionnés en un seul mot de sous-titre (`_joint` dans engine.py, séparateur
  des milliers en espace insécable U+00A0 : U+202F est presque invisible en Montserrat) ; `fiche_retenir.py` accepte
  une fiche sans identité (`nom=''`, `message=None`), des intitulés sur deux lignes (`\n`), `polices`, `interligne` et
  `frise` ; clé de la dernière idée de la fiche : viser un mot rare (« Une » se trouvait déjà plus haut dans la scène :
  ligne ATTENTION affichée trop tôt, corrigée par `('retenir', 'baisse')`) ; seuls les segments concernés ont été
  rendus à nouveau (supprimer `out_v1/seg_0NN.*` puis relancer `render.py video 300`). `credits_complements.json`
  accepte `titre_video` et `titre_sources` (« Sources historiques et documentaires »).
