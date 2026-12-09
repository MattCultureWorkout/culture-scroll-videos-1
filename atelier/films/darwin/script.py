# Charles Darwin — L'Origine des espèces.
# Texte validé par l'éditeur (09/12/2026) : script_voix_v3.txt (premier paragraphe remplacé par l'éditeur ; fiche :
# les trois phrases du script original, sans intitulés prononcés). Ne pas le modifier sans son accord.
# Forme affichée (chiffres) ; la forme vocale est dérivée par voice_azure.py (nombres en toutes lettres).
# Pas de titre prononcé : l'écran titre (diptyque des moqueurs) précède la voix (START).
SCENES = [
 ("intro", [
   "Ces deux oiseaux se ressemblent.",
   "Pourtant, ils ne vivent pas sur la même île.",
   "En 1835, aux Galápagos, Charles Darwin remarque de petites différences entre les moqueurs qu'il observe d'une île à l'autre.",
   "Il note d'où viennent les spécimens qu'il rapporte.",
 ]),
 ("gould", [
   "De retour en Angleterre, il confie ses spécimens à John Gould, un spécialiste des oiseaux.",
   "Gould distingue plusieurs espèces.",
   "Darwin se pose alors une question : et si ces oiseaux avaient tous un ancêtre commun et avaient changé, chacun sur son île ?",
 ]),
 ("pigeons", [
   "Pour comprendre comment c'est possible, regarde ces deux pigeons.",
   "L'un a la poitrine gonflée, l'autre une queue en éventail.",
   "Les éleveurs ont obtenu ces formes en choisissant, génération après génération, quels oiseaux se reproduiraient.",
 ]),
 ("ile", [
   "Mais sur une île, il n'y a pas d'éleveur.",
   "Alors qu'est-ce qui fait la différence ?",
 ]),
 ("selection", [
   "Imagine une île où il reste surtout des graines dures.",
   "Parmi les oiseaux qui y vivent, certains ont déjà un bec plus robuste que les autres.",
   "Ils peuvent ouvrir davantage de graines.",
   "S'ils survivent mieux et ont plus de petits, et si leurs petits héritent de ce bec, les becs robustes peuvent devenir plus fréquents au fil des générations.",
   "C'est la sélection naturelle.",
 ]),
 ("wallace", [
   "En 1858, Darwin et un autre naturaliste, Alfred Russel Wallace, présentent leurs idées sur la sélection naturelle dans une même communication.",
   "L'année suivante, Darwin publie L'Origine des espèces.",
 ]),
 ("branches", [
   "Dans son livre, il dessine des branches qui se séparent.",
   "Suis-les à l'envers.",
   "Deux branches éloignées peuvent rejoindre la même branche plus bas.",
   "C'est ainsi que Darwin représente une idée qui change notre façon de voir le vivant : des espèces différentes peuvent descendre d'un même ancêtre.",
 ]),
 ("essentiel", [
   "Ce qu'il faut retenir.",
   "Les individus d'une même espèce présentent des différences.",
   "Si une différence se transmet et aide à laisser plus de descendants, elle peut devenir plus fréquente.",
   "Au fil des générations, des populations issues d'un même ancêtre peuvent donner des espèces différentes.",
 ]),
]

START = 2.8              # écran titre seul (diptyque, titre, sous-titre), puis la voix
SPOKEN = {}
SPOKEN_AZURE = {}
LEXIQUE_AZURE = {}
PHRASES = ['charles darwin', 'john gould', 'alfred russel wallace', "l'origine des especes", 'selection naturelle']
CYAN_WORDS = []
RED_WORDS = []
SCENE_GAP = {'intro': 0.55, 'gould': 0.60, 'pigeons': 0.55, 'ile': 0.80, 'selection': 0.85, 'wallace': 0.60,
             'branches': 0.95}   # respirations (aucun mot ajouté)
BOOMS = []
