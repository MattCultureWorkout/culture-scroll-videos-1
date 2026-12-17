# Le canal de Suez — Le raccourci qui a changé la carte du monde.
# Texte de la voix off : script V7 validé par l'éditeur (productions/suez/Suez_Script_V7.md, dépôt privé), mot pour mot,
# dans l'ordre ; scène « titre » dite sous le carton d'ouverture (sans sous-titre, Guidelines V1.17 § 5) ; annonce
# « Ce qu'il faut retenir. » puis les trois entrées de la fiche.
# Affichage (sous-titres) : texte du script ; voix : nombres en toutes lettres (conversion automatique de voice_azure.py).
SCENES = [
 ("accroche", [
   "En mars 2021, l'Ever Given, un porte-conteneurs de quatre cents mètres de long, s'échoue en travers du canal de Suez.",
   "Pendant six jours, des centaines de navires sont bloqués de part et d'autre du canal.",
   "Comment un passage d'à peine trois cents mètres de large peut-il autant perturber le commerce mondial ?",
 ]),
 ("titre", [
   "Le canal de Suez. Le raccourci qui a changé la carte du monde.",
 ]),
 ("cap", [
   "Autrefois, pour aller de Marseille à Bombay, les navires devaient contourner l'Afrique par le cap de Bonne-Espérance.",
   "Près de vingt mille kilomètres.",
   "Jusqu'à trois mois de voyage.",
 ]),
 ("projet", [
   "Au XIXe siècle, le Français Ferdinand de Lesseps convainc le vice-roi d'Égypte, Saïd Pacha, de relier la Méditerranée à la mer Rouge.",
   "Il faut ouvrir un passage de cent soixante-quatre kilomètres en plein désert.",
 ]),
 ("chantier", [
   "Le chantier commence en 1859.",
   "Des paysans égyptiens sont réquisitionnés pour creuser à la pelle et à la pioche.",
   "Sous la pression du sultan ottoman, l'Égypte met fin aux réquisitions en 1864.",
   "La compagnie embauche des ouvriers et intensifie le recours aux dragues à vapeur.",
 ]),
 ("ouverture", [
   "Le canal ouvre en 1869.",
   "De Marseille à Bombay, le voyage prend désormais environ un mois.",
   "Le raccourci profite surtout aux navires à vapeur.",
   "Les voiliers doivent se faire remorquer dans le canal, puis composer avec les vents de la mer Rouge.",
   "Sur cette route, Suez accélère le passage de la voile à la vapeur.",
 ]),
 ("crise", [
   "Les navires paient un péage à la compagnie du canal.",
   "En 1875, l'Égypte, endettée, vend ses parts au Royaume-Uni.",
   "Français et Britanniques dominent désormais la compagnie.",
   "En 1956, le président Nasser la nationalise.",
   "Il veut reprendre les péages pour financer le barrage d'Assouan.",
   "Après un accord secret avec Paris et Londres, Israël envahit le Sinaï.",
   "La France et le Royaume-Uni interviennent à leur tour.",
   "Sous la pression internationale, les trois pays se retirent.",
   "L'Égypte garde le canal.",
 ]),
 ("fermeture", [
   "La guerre des Six Jours le ferme en 1967.",
   "Pendant huit ans, les pétroliers reprennent la route du cap.",
   "Pour rentabiliser le détour, les armateurs misent sur des navires plus gros.",
   "Quand Suez rouvre en 1975, beaucoup sont trop grands pour y passer à pleine charge.",
   "L'Égypte doit élargir et approfondir le canal.",
 ]),
 ("aujourdhui", [
   "Le pétrole du Golfe et les conteneurs venus d'Asie empruntent aujourd'hui le canal pour gagner l'Europe.",
   "Plus de cent cinquante ans après son ouverture, cette route creusée dans le désert égyptien reste l'un des principaux points de passage du commerce mondial.",
   "En 2025, près de treize mille navires y sont passés.",
   "Ça fait, en moyenne, un navire toutes les quarante et une minutes.",
 ]),
 ("retenir", [
   "Ce qu'il faut retenir.",
   "1869. Suez raccourcit la route maritime entre l'Europe et l'Asie.",
   "1956. L'Égypte nationalise la compagnie du canal et garde la maîtrise du passage après la guerre.",
   "Aujourd'hui. Le pétrole du Golfe et les marchandises d'Asie transitent encore par Suez vers l'Europe.",
 ]),
]

START = 2.4   # premier plan avant la voix (Guidelines § 5)
SPOKEN_AZURE = {}
# Noms étrangers ou à risque (texte vocal seulement ; affichage inchangé ; journal dans prononciation.json)
LEXIQUE_AZURE = {'Ever': 'ɛ.vœʁ', 'Given': 'ɡi.vœn', 'Lesseps': 'le.sɛps'}
SCENE_GAP = {'accroche': 0.6, 'titre': 1.2, 'cap': 0.5, 'chantier': 0.5, 'crise': 0.55, 'fermeture': 0.55, 'aujourdhui': 0.5, 'retenir': 0.7}
