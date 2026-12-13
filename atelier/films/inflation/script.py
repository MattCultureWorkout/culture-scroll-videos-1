# L'INFLATION — Pourquoi tout devient plus cher. Texte de la voix off validé par l'éditeur (05/12/2026), mot pour mot.
# Affichage (sous-titres) : chiffres et symboles selon les conventions françaises (100 €, 5 %, 1 000 €, 112,20 €) ;
# voix : nombres et montants en toutes lettres (conversion automatique de voice_azure.py, vérifiée par --texte).
# Refonte DA Poulitos (13/12/2026) : texte inchangé ; scène « titre » ajoutée (Guidelines V1.17 § 5 : titre complet dit
# par la voix sous le carton d'ouverture, sans sous-titre), seule phrase à synthétiser (synthèse partielle).
NB = ' '   # espace fine insécable (avant €, %, et séparateur des milliers)
SCENES = [
 ("accroche", [
   f"Imagine. L'année dernière, avec 100{NB}€, tu pouvais remplir ton chariot de courses.",
   f"Cette année, pour acheter exactement les mêmes produits, il te faut 110{NB}€.",
   "Quand cette hausse des prix touche l'ensemble de l'économie, on parle d'inflation : une augmentation générale et durable des prix des biens et des services.",
 ]),
 ("titre", ["L'inflation. Pourquoi tout devient plus cher."]),
 ("mesure", [
   "Mais comment la mesure-t-on ?",
   "En France, c'est l'Insee, l'Institut national de la statistique, qui suit chaque mois l'évolution des prix d'un ensemble de produits et de services représentatifs de la consommation des Français.",
   f"Si ces prix ont augmenté en moyenne de 5{NB}% en un an, on dit que l'inflation annuelle est de 5{NB}%.",
 ]),
 ("couts", [
   "Mais pourquoi les prix augmentent-ils ?",
   "L'une des causes possibles est l'augmentation des coûts de production.",
   "Si la farine, le beurre et l'électricité coûtent plus cher, un boulanger peut être amené à augmenter le prix de ses baguettes et de ses croissants.",
 ]),
 ("demande", [
   "Une autre cause est le déséquilibre entre l'offre et la demande : lorsque beaucoup de consommateurs souhaitent acheter un produit disponible en quantité limitée, son prix a tendance à augmenter.",
 ]),
 ("covid", [
   "C'est notamment ce qui s'est passé à la sortie de la crise du Covid : la consommation a redémarré rapidement alors que de nombreuses usines fonctionnaient encore au ralenti.",
   "Face à cette forte demande et à une offre insuffisante, les vendeurs ont pu augmenter leurs prix.",
 ]),
 ("ukraine", [
   "En 2022, la guerre en Ukraine a également contribué à la hausse des prix de l'énergie et des matières premières.",
 ]),
 ("pouvoir", [
   "Quelles sont les conséquences de l'inflation ?",
   "Si les prix augmentent plus vite que ton salaire, tu peux acheter moins de choses.",
   "C'est ce qu'on appelle une perte de pouvoir d'achat.",
 ]),
 ("epargne", [
   f"Ton épargne peut aussi perdre de sa valeur : 1{NB}000{NB}€ placés sur un compte restent 1{NB}000{NB}€, mais te permettent d'acheter de moins en moins de choses s'ils ne rapportent rien.",
 ]),
 ("bce", [
   "Alors, comment lutter contre l'inflation ?",
   "Dans la zone euro, c'est notamment le rôle de la Banque centrale européenne, la BCE.",
   "Lorsque l'inflation est trop forte, elle peut augmenter ses taux d'intérêt.",
 ]),
 ("taux", [
   "Un taux d'intérêt, c'est un pourcentage qui permet de calculer les intérêts que tu dois payer en plus de la somme que tu empruntes.",
   "En augmentant ses taux, la BCE rend généralement le crédit plus cher.",
   "Les ménages et les entreprises empruntent moins, consomment moins et investissent moins.",
   "La demande ralentit, ce qui contribue à freiner la hausse des prix.",
   f"L'objectif de la BCE n'est pas de supprimer l'inflation, mais de la maintenir autour de 2{NB}% à moyen terme.",
 ]),
 ("confusion", [
   "Et attention à une confusion très fréquente.",
   "Quand l'inflation baisse, cela ne signifie pas que les prix baissent.",
   f"Reprenons notre chariot de courses, passé de 100 à 110{NB}€.",
   f"Si l'année suivante, l'inflation retombe à 2{NB}% et que le prix de notre chariot suit cette évolution, il coûtera 112,20{NB}€.",
   "Les prix continuent donc d'augmenter, mais moins vite.",
 ]),
 ("retenir", [
   "Ce qu'il faut retenir.",
   "L'inflation est une hausse générale et durable des prix.",
   "Elle peut être provoquée par une augmentation des coûts de production ou une demande supérieure à l'offre.",
   "Elle réduit notre pouvoir d'achat si nos revenus ne suivent pas.",
   "La BCE peut agir sur les taux d'intérêt pour la maîtriser.",
   "Une baisse de l'inflation ne signifie pas forcément une baisse des prix.",
 ]),
]

START = 0.6   # format DA : la voix commence presque aussitôt (V2 publiée : 2,6 s de mini-générique)
SPOKEN_AZURE = {}
LEXIQUE_AZURE = {}

PHRASES = ["pouvoir d'achat", "taux d'interet", 'couts de production', "l'offre et la demande",
           'generale et durable', 'zone euro', 'matieres premieres', "ce qu'il faut retenir", 'en un an',
           '100 €', '110 €', '5 %', '2 %', '1 000 €', '112,20 €', 'de 100 a 110 €']
CYAN_WORDS = ['inflation', "l'inflation", 'insee', "l'insee", 'bce', 'banque', 'centrale', 'europeenne', 'zone euro', 'couts de production',
              "pouvoir d'achat", "taux d'interet", 'generale et durable', 'covid', 'ukraine', 'epargne', "l'offre et la demande"]
RED_WORDS = ['perte', 'hausse', 'guerre']
SCENE_GAP = {'accroche': 0.6, 'titre': 1.2, 'mesure': 0.45, 'couts': 0.45, 'covid': 0.25, 'pouvoir': 0.5, 'bce': 0.5, 'confusion': 0.55, 'retenir': 0.7}
BOOMS = []
