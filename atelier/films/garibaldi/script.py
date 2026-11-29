# Texte de la voix off, scène par scène (brief validé, mot pour mot).
SCENES = [
 ("intro", [
   "Au milieu du XIXe siècle, l'Italie n'existe pas encore en tant que pays unifié.",
   "La péninsule est divisée en plusieurs États, dont certains sont sous domination étrangère.",
   "Un homme va jouer un rôle décisif dans la naissance de l'Italie moderne.",
   "Son nom ?",
   "Giuseppe Garibaldi.",
 ]),
 ("origines", [
   "Garibaldi naît en 1807 à Nice, alors française, sous le règne de Napoléon Ier.",
   "Il devient marin et adhère en 1833 au mouvement révolutionnaire de Giuseppe Mazzini, qui rêve d'une Italie libre, indépendante et unifiée.",
   "En 1834, après une tentative d'insurrection qui échoue, Garibaldi est condamné à mort.",
   "Il se réfugie en France.",
 ]),
 ("ameriques", [
   "En 1835, Garibaldi embarque pour l'Amérique du Sud.",
   "À partir de 1836, il s'engage aux côtés de révolutionnaires au Brésil, puis participe aux conflits en Uruguay au début des années 1840.",
   "En 1839, il rencontre Anita, sa future épouse et compagne de lutte.",
   "Ces années d'exil font de lui un combattant expérimenté et lui valent le surnom de héros des deux mondes.",
 ]),
 ("risorgimento", [
   "En 1848, Garibaldi revient en Italie pour participer aux luttes pour l'indépendance et l'unité nationale.",
   "Ce mouvement politique et patriotique du XIXe siècle porte un nom : le Risorgimento, qui signifie renaissance en italien.",
   "Quatre hommes vont y jouer un rôle majeur : Mazzini, le révolutionnaire ; Cavour, le stratège politique ; Victor-Emmanuel II, le roi ; et Garibaldi, le combattant.",
 ]),
 ("mille", [
   "En mai 1860, Garibaldi se lance dans une entreprise audacieuse.",
   "Avec environ mille volontaires, célèbres pour leurs chemises rouges, il débarque en Sicile.",
   "Son armée remporte plusieurs victoires, conquiert l'île, traverse le détroit de Messine et entre à Naples en septembre 1860.",
   "Le royaume des Deux-Siciles s'effondre.",
   "C'est la célèbre expédition des Mille.",
 ]),
 ("italie", [
   "En octobre 1860, Garibaldi rencontre le roi Victor-Emmanuel II à Teano.",
   "Bien que républicain, il accepte de lui remettre les territoires conquis pour favoriser l'unité nationale.",
   "Le 17 mars 1861, le royaume d'Italie est officiellement proclamé.",
   "La Vénétie le rejoint en 1866, puis Rome en 1870.",
   "L'essentiel de l'unité italienne est désormais réalisé.",
   "Rome devient la capitale du pays en 1871.",
 ]),
 ("france", [
   "Garibaldi entretient une relation particulière avec la France.",
   "En 1860, il s'oppose au rattachement de sa ville natale, Nice, à la France.",
   "Pourtant, en 1870, après la chute de Napoléon III et la proclamation de la Troisième République, il vient défendre la France républicaine pendant la guerre contre la Prusse.",
 ]),
 ("heritage", [
   "Garibaldi passe ses dernières années sur l'île de Caprera, au large de la Sardaigne, où il meurt le 2 juin 1882, à 74 ans.",
   "Aujourd'hui encore, des places, des rues et des monuments portent son nom, en Italie comme à l'étranger.",
   "Il reste l'un des pères fondateurs de l'Italie moderne et un symbole international de liberté et d'engagement.",
 ]),
 ("essentiel", [
   "Giuseppe Garibaldi, 1807-1882.",
   "Un révolutionnaire et un général italien du XIXe siècle.",
   "Son expédition des Mille, en 1860, joue un rôle décisif dans l'unification de l'Italie, dont le royaume est proclamé en 1861.",
 ]),
]

# Forme prononcée quand l'écrit serait mal lu.
SPOKEN = {
  "XIXe": "dizneuvième",
  "Giuseppe": "Djouzèppé",
  "Mazzini": "Madzini",
  "Risorgimento": "Rissordjiménto",
  "Teano": "Téano",
  "Caprera": "Capréra",
  "Napoléon Ier": "Napoléon premier",
  "Napoléon III": "Napoléon trois",
  "Victor-Emmanuel II": "Victor-Emmanuel deux",
  "1807-1882": "1807, 1882",
  "74 ans": "soixante-quatorze ans",
  "2 juin": "deux juin",
}

# Sous-titres
PHRASES = ['giuseppe garibaldi', 'giuseppe mazzini', 'napoleon ier', 'napoleon iii', 'amerique du sud', 'victor-emmanuel ii', 'chemises rouges',
           'deux mondes', 'royaume d\'italie', 'expedition des mille', 'detroit de messine', 'troisieme republique', 'italie moderne']
CYAN_WORDS = ['giuseppe garibaldi', 'garibaldi', "l'italie", 'italie', 'nice', 'napoleon ier', 'mazzini', 'giuseppe mazzini', 'france', 'amerique du sud',
              "l'amerique", 'bresil', 'uruguay', 'anita', 'risorgimento', 'cavour', 'victor-emmanuel ii', 'sicile', 'naples', 'teano', 'venetie', 'rome',
              'prusse', 'caprera', 'sardaigne', 'royaume', "d'italie", 'expedition des mille', 'chemises rouges', 'italie moderne', 'napoleon iii']
RED_WORDS = ['mort', 'echoue', "s'effondre", 'domination']
SCENE_GAP = {'risorgimento': 0.55, 'heritage': 0.6}
BOOMS = [('origines', '1807'), ('origines', '1834'), ('ameriques', '1835'), ('risorgimento', '1848'), ('mille', '1860'), ('italie', '1861'),
         ('italie', '1870'), ('france', '1870'), ('heritage', '1882')]
