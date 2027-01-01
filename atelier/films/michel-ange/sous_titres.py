"""Sous-titres de Michel-Ange (texte exact du scénario validé ; « | » = retour à la ligne ; ≤ 958 px, ≥ 0,97 s).
Pas de sous-titre pendant le titre dit par la voix ni pendant la fiche finale (Guidelines V1.17 § 5)."""
_T = {
 'accroche': ['En 1501, à Florence,', 'un sculpteur|de vingt-six ans', 'accepte de travailler|sur un bloc de marbre',
  'que deux autres artistes|ont laissé de côté.', 'On lui commande une statue|pour la cathédrale.', 'Trois ans plus tard,',
  'quand les Florentins|découvrent le David,', 'ils changent leurs plans.', 'La statue se dressera|devant le palais',
  'du gouvernement,', 'où elle deviendra|le symbole de leur ville.', 'Ce sculpteur|va bientôt travailler', 'pour les papes à Rome.', 'Son nom ?'],
 'formation': ['Michel-Ange grandit|à Florence,', 'l’un des grands foyers|de la Renaissance.', 'Les artistes y redécouvrent|la sculpture antique',
  'et observent le corps humain|pour comprendre', 'comment il tient debout,', 'se plie ou prend appui.', 'Michel-Ange applique très tôt|ce qu’il apprend.',
  'À vingt-trois ans, à Rome,', 'il taille dans un seul bloc|de marbre la Pietà.', 'Marie reçoit|le corps du Christ', 'après sa mort.',
  'Le bras du Christ|pend dans le vide.', 'De l’autre côté,', 'la main de Marie s’ouvre.', 'Ces deux gestes suffisent',
  'à faire sentir|le poids du corps', 'et le chagrin|de celle qui le tient.'],
 'sixtine': ['En 1508, le pape Jules II|lui confie', 'la voûte|de la chapelle Sixtine.', 'La commande prévoit|douze apôtres', 'et des ornements.',
  'Michel-Ange obtient|de revoir le projet.', 'Quatre ans plus tard,', 'neuf scènes de la Genèse,', 'le premier livre de la Bible,', 'occupent le plafond.',
  'Pour préparer ses figures,', 'il fait poser des modèles.', 'Sur un dessin|de la Sibylle libyque,', 'on voit comment il étudie|la torsion du dos',
  'et l’appui du pied.', 'Une fois peinte,', 'la figure paraît|prête à se lever.', 'Il a fait passer|dans la fresque', 'ce qu’il avait appris|en sculptant.'],
 'saintpierre': ['Il revient ensuite|à la Sixtine', 'pour peindre|Le Jugement dernier', 'sur le mur|derrière l’autel.', 'Puis, en 1546,',
  'il prend en charge le chantier', 'de la basilique Saint-Pierre.', 'Il en dessine la coupole.', 'À sa mort, en 1564,', 'les travaux ont atteint|la base du dôme.',
  'D’autres architectes|l’achèvent.', 'C’est aujourd’hui|l’une des silhouettes', 'les plus reconnaissables|de Rome.'],
 'rodin': ['Trois siècles plus tard,', 'Rodin voyage en Italie', 'pour étudier ses sculptures.', 'Il y trouve une leçon|qui lui servira', 'dans son propre travail :',
  'la position d’une épaule,', 'le poids d’un bras|ou la tension d’une main', 'peuvent exprimer autant', 'qu’un visage.'],
}
# Fond gris clair uni du bronze d'« Adam » : voile constant pendant toute la séquence (pas de clignotement du voile automatique)
VOILE = {'la position d’une épaule,', 'le poids d’un bras|ou la tension d’une main', 'peuvent exprimer autant', 'qu’un visage.'}
CHUNKS = [(s, t, {'voile': True}) if t in VOILE else (s, t) for s, L in _T.items() for t in L]
