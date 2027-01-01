# Michel-Ange — Du David au dôme de Saint-Pierre.
# Texte de la voix off : scénario validé par l'éditeur (productions/michel-ange/Michel-Ange_Scenario_valide.md, dépôt privé),
# mot pour mot ; scène « titre » dite sous le carton d'ouverture (sans sous-titre, Guidelines V1.17 § 5).
SCENES = [
 ("accroche", [
   "En 1501, à Florence, un sculpteur de vingt-six ans accepte de travailler sur un bloc de marbre que deux autres artistes ont laissé de côté.",
   "On lui commande une statue pour la cathédrale.",
   "Trois ans plus tard, quand les Florentins découvrent le David, ils changent leurs plans.",
   "La statue se dressera devant le palais du gouvernement, où elle deviendra le symbole de leur ville.",
   "Ce sculpteur va bientôt travailler pour les papes à Rome.",
   "Son nom ?",
 ]),
 ("titre", [
   "Michel-Ange. Du David au dôme de Saint-Pierre.",
 ]),
 ("formation", [
   "Michel-Ange grandit à Florence, l'un des grands foyers de la Renaissance.",
   "Les artistes y redécouvrent la sculpture antique et observent le corps humain pour comprendre comment il tient debout, se plie ou prend appui.",
   "Michel-Ange applique très tôt ce qu'il apprend.",
   "À vingt-trois ans, à Rome, il taille dans un seul bloc de marbre la Pietà.",
   "Marie reçoit le corps du Christ après sa mort.",
   "Le bras du Christ pend dans le vide.",
   "De l'autre côté, la main de Marie s'ouvre.",
   "Ces deux gestes suffisent à faire sentir le poids du corps et le chagrin de celle qui le tient.",
 ]),
 ("sixtine", [
   "En 1508, le pape Jules II lui confie la voûte de la chapelle Sixtine.",
   "La commande prévoit douze apôtres et des ornements.",
   "Michel-Ange obtient de revoir le projet.",
   "Quatre ans plus tard, neuf scènes de la Genèse, le premier livre de la Bible, occupent le plafond.",
   "Pour préparer ses figures, il fait poser des modèles.",
   "Sur un dessin de la Sibylle libyque, on voit comment il étudie la torsion du dos et l'appui du pied.",
   "Une fois peinte, la figure paraît prête à se lever.",
   "Il a fait passer dans la fresque ce qu'il avait appris en sculptant.",
 ]),
 ("saintpierre", [
   "Il revient ensuite à la Sixtine pour peindre Le Jugement dernier sur le mur derrière l'autel.",
   "Puis, en 1546, il prend en charge le chantier de la basilique Saint-Pierre.",
   "Il en dessine la coupole.",
   "À sa mort, en 1564, les travaux ont atteint la base du dôme.",
   "D'autres architectes l'achèvent.",
   "C'est aujourd'hui l'une des silhouettes les plus reconnaissables de Rome.",
 ]),
 ("rodin", [
   "Trois siècles plus tard, Rodin voyage en Italie pour étudier ses sculptures.",
   "Il y trouve une leçon qui lui servira dans son propre travail : la position d'une épaule, le poids d'un bras ou la tension d'une main peuvent exprimer autant qu'un visage.",
 ]),
 ("retenir", [
   "Ce qu'il faut retenir.",
   "Un sculpteur de la Renaissance. Avec la Pietà à Rome et le David à Florence, Michel-Ange donne au marbre le poids et la mobilité d'un corps vivant.",
   "Un peintre à la Sixtine. Il peint la Genèse sur la voûte, puis Le Jugement dernier sur le mur de l'autel.",
   "Un architecte à Saint-Pierre. Il dessine la coupole de la basilique, achevée après sa mort.",
 ]),
]

START = 1.2   # premier plan avant la voix
SPOKEN_AZURE = {}
# Texte vocal seulement ; affichage inchangé. « Michel-Ange » se dit [mi.kɛ.lɑ̃ʒ], « Pietà » [pje.ta].
LEXIQUE_AZURE = {'Michel-Ange': 'mi.kɛ.lɑ̃ʒ', 'Pietà': 'pje.ta'}
SCENE_GAP = {'accroche': 0.6, 'titre': 1.2, 'formation': 0.6, 'sixtine': 0.6, 'saintpierre': 0.6, 'rodin': 0.7}
