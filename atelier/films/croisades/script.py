# Les croisades — De Jérusalem à Constantinople (CG-012).
# Texte validé par l'éditeur (10/12/2026), à l'identique ; ne pas le modifier sans son accord.
# Forme affichée (chiffres) ; la forme vocale est dérivée par voice_azure.py (nombres en toutes lettres,
# « Ier » → « premier », « II » → « deux », « IX » → « neuf »).
# Carton d'ouverture : après « dans leur sillage », la voix dit le titre (scène « titre », retours de l'éditeur du 10/12/2026).
SCENES = [
 ("intro", [
   "En 1096, des milliers de chrétiens quittent l'Europe occidentale pour s'emparer de Jérusalem.",
   "Au cours des 175 années qui suivent, pas moins de sept autres expéditions partiront dans leur sillage.",
 ]),
 ("titre", [
   "Les croisades. La lutte pour Jérusalem.",
 ]),
 ("appel", [
   "Tout commence l'année précédente.",
   "L'empereur byzantin, Alexis Ier Comnène, demande l'aide de l'Occident face à l'avancée des Turcs seldjoukides.",
   "À Clermont, le pape Urbain II appelle les chrétiens à lui porter secours.",
   "Il leur fixe aussi un objectif : prendre Jérusalem, la ville où, pour les chrétiens, Jésus est mort et ressuscité.",
   "Elle est alors sous domination musulmane.",
   "Urbain II donne à l'expédition un sens religieux : pour ceux qui partent par foi, le voyage tiendra lieu de pénitence.",
 ]),
 ("prise", [
   "Les croisés mettent trois ans à atteindre Jérusalem.",
   "En juillet 1099, après cinq semaines de siège, ils entrent dans la ville et massacrent une partie de ses habitants.",
 ]),
 ("etats", [
   "Des seigneurs venus d'Occident s'installent dans la région et prennent le contrôle de territoires qu'ils vont gouverner.",
   "Quatre États prennent forme au cours de cette première croisade et dans les années qui suivent.",
   "Le plus connu est le royaume de Jérusalem.",
   "Plus au nord se trouvent Antioche, Édesse et Tripoli.",
   "Ensemble, on les appelle les États latins d'Orient.",
 ]),
 ("saladin", [
   "Près d'un siècle plus tard, le rapport de force a changé.",
   "Saladin, qui règne sur l'Égypte et la Syrie, écrase l'armée des croisés et reprend Jérusalem.",
   "Nous sommes alors en 1187.",
 ]),
 ("richard", [
   "La nouvelle provoque le départ d'une troisième croisade.",
   "Parmi ceux qui prennent la route : le roi d'Angleterre, Richard Cœur de Lion.",
   "Richard remporte plusieurs batailles, mais Jérusalem reste aux mains de Saladin.",
   "Les deux hommes finissent par conclure un accord.",
   "Les croisés gardent une partie de la côte et les pèlerins chrétiens peuvent se rendre à Jérusalem.",
 ]),
 ("constantinople", [
   "Dix ans plus tard, une nouvelle expédition se prépare.",
   "Cette fois, son objectif est l'Égypte.",
   "En chemin, un prétendant au trône de Constantinople promet une forte somme aux croisés s'ils l'aident à prendre le pouvoir.",
   "Ils acceptent.",
   "Une fois sur le trône, il ne parvient pas à les payer comme prévu.",
   "En 1204, les croisés prennent Constantinople et pillent la ville.",
   "La capitale de l'empire dont le premier appel à l'aide avait lancé les croisades est mise à sac par la quatrième d'entre elles.",
 ]),
 ("louis", [
   "À Jérusalem, la lutte continue.",
   "Les croisés récupèrent la ville par un traité, puis la perdent de nouveau en 1244.",
   "Pour la reconquérir, le roi de France Louis IX décide de frapper d'abord en Égypte.",
   "Il espère pouvoir échanger ses conquêtes contre Jérusalem.",
   "Il prend le port de Damiette, mais son armée est battue et il doit le rendre.",
   "Vingt ans plus tard, il repart en croisade, cette fois vers Tunis, où il meurt.",
 ]),
 ("fin", [
   "Pendant ce temps, les territoires des croisés se réduisent.",
   "En 1291, ils perdent Saint-Jean-d'Acre, leur dernier grand port sur cette côte.",
   "Près de deux siècles après la prise de Jérusalem, c'est la fin des États croisés sur le continent.",
 ]),
 ("essentiel", [
   "Ce qu'il faut retenir.",
   "En 1099, les premiers croisés prennent Jérusalem et s'installent en Orient.",
   "En 1187, Saladin reprend la ville.",
   "En 1204, la quatrième croisade aboutit au pillage de Constantinople.",
 ]),
]

START = 0.6              # la voix part sur le plan d'ouverture
SPOKEN = {}
SPOKEN_AZURE = {}
# Retours de l'éditeur du 10/12/2026 : « Urbain II » lu « Urbain-deux » d'un seul tenant, sans liaison en [z] devant
# « appelle » ; raccord de même longueur (minutage mot à mot conservé) et contrôle phonétique de la synthèse.
RACCORDS_AZURE = {'Urbain deux': 'Urbain-deux'}
LEXIQUE_AZURE = {'Urbain-deux': 'yʁ.bɛ̃.dø'}
PHRASES = ['richard cœur de lion', 'alexis ier comnène', 'urbain ii', 'louis ix', 'saint-jean-d\'acre', 'états latins d\'orient']
CYAN_WORDS = []
RED_WORDS = []
SCENE_GAP = {'intro': 0.9, 'titre': 2.4, 'appel': 0.60, 'prise': 0.65, 'etats': 0.70, 'saladin': 0.55, 'richard': 0.70,
             'constantinople': 0.75, 'louis': 2.60, 'fin': 0.95}   # intro : le carton tombe après « sillage » ; titre : temps de voir les cavaliers
BOOMS = []
