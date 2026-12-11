# Giuseppe Garibaldi — Le héros des deux mondes (mise au format DA, 11/12/2026).
# Texte du brief validé (version de 2026-11), inchangé, sauf deux adaptations de format (Guidelines V1.15 § 5 et § 6) :
# « Giuseppe Garibaldi. » devient la phrase-titre « Giuseppe Garibaldi. Le héros des deux mondes. » (scène « titre »),
# et la fiche est annoncée par « Ce qu'il faut retenir. ». Forme vocale dérivée par voice_azure.py.
SCENES = [
 ("intro", [
   "Au milieu du XIXe siècle, l'Italie n'existe pas encore en tant que pays unifié.",
   'La péninsule est divisée en plusieurs États, dont certains sont sous domination étrangère.',
   "Un homme va jouer un rôle décisif dans la naissance de l'Italie moderne.",
   'Son nom ?',
 ]),
 ("titre", [
   'Giuseppe Garibaldi. Le héros des deux mondes.',
 ]),
 ("origines", [
   'Garibaldi naît en 1807 à Nice, alors française, sous le règne de Napoléon Ier.',
   "Il devient marin et adhère en 1833 au mouvement révolutionnaire de Giuseppe Mazzini, qui rêve d'une Italie libre, indépendante et unifiée.",
   "En 1834, après une tentative d'insurrection qui échoue, Garibaldi est condamné à mort.",
   'Il se réfugie en France.',
 ]),
 ("ameriques", [
   "En 1835, Garibaldi embarque pour l'Amérique du Sud.",
   "À partir de 1836, il s'engage aux côtés de révolutionnaires au Brésil, puis participe aux conflits en Uruguay au début des années 1840.",
   'En 1839, il rencontre Anita, sa future épouse et compagne de lutte.',
   "Ces années d'exil font de lui un combattant expérimenté et lui valent le surnom de héros des deux mondes.",
 ]),
 ("risorgimento", [
   "En 1848, Garibaldi revient en Italie pour participer aux luttes pour l'indépendance et l'unité nationale.",
   'Ce mouvement politique et patriotique du XIXe siècle porte un nom : le Risorgimento, qui signifie renaissance en italien.',
   'Quatre hommes vont y jouer un rôle majeur : Mazzini, le révolutionnaire ; Cavour, le stratège politique ; Victor-Emmanuel II, le roi ; et Garibaldi, le combattant.',
 ]),
 ("mille", [
   'En mai 1860, Garibaldi se lance dans une entreprise audacieuse.',
   'Avec environ mille volontaires, célèbres pour leurs chemises rouges, il débarque en Sicile.',
   "Son armée remporte plusieurs victoires, conquiert l'île, traverse le détroit de Messine et entre à Naples en septembre 1860.",
   "Le royaume des Deux-Siciles s'effondre.",
   "C'est la célèbre expédition des Mille.",
 ]),
 ("italie", [
   'En octobre 1860, Garibaldi rencontre le roi Victor-Emmanuel II à Teano.',
   "Bien que républicain, il accepte de lui remettre les territoires conquis pour favoriser l'unité nationale.",
   "Le 17 mars 1861, le royaume d'Italie est officiellement proclamé.",
   'La Vénétie le rejoint en 1866, puis Rome en 1870.',
   "L'essentiel de l'unité italienne est désormais réalisé.",
   'Rome devient la capitale du pays en 1871.',
 ]),
 ("france", [
   'Garibaldi entretient une relation particulière avec la France.',
   "En 1860, il s'oppose au rattachement de sa ville natale, Nice, à la France.",
   'Pourtant, en 1870, après la chute de Napoléon III et la proclamation de la Troisième République, il vient défendre la France républicaine pendant la guerre contre la Prusse.',
 ]),
 ("heritage", [
   "Garibaldi passe ses dernières années sur l'île de Caprera, au large de la Sardaigne, où il meurt le 2 juin 1882, à 74 ans.",
   "Aujourd'hui encore, des places, des rues et des monuments portent son nom, en Italie comme à l'étranger.",
   "Il reste l'un des pères fondateurs de l'Italie moderne et un symbole international de liberté et d'engagement.",
 ]),
 ("essentiel", [
   "Ce qu'il faut retenir.",
   'Giuseppe Garibaldi, 1807-1882.',
   'Un révolutionnaire et un général italien du XIXe siècle.',
   "Son expédition des Mille, en 1860, joue un rôle décisif dans l'unification de l'Italie, dont le royaume est proclamé en 1861.",
 ]),
]

START = 0.6
SPOKEN = {}
SPOKEN_AZURE = {'1807-1882': '1807, 1882'}
RACCORDS_AZURE = {}
LEXIQUE_AZURE = {}
PHRASES = ['giuseppe garibaldi', 'giuseppe mazzini', 'expedition des mille', 'chemises rouges', 'victor-emmanuel ii', 'royaume d\'italie', 'deux mondes', 'troisieme republique', 'detroit de messine', 'amerique du sud', 'napoleon ier', 'napoleon iii']
CYAN_WORDS = []
RED_WORDS = []
SCENE_GAP = {'intro': 0.6, 'titre': 1.4, 'origines': 0.6, 'ameriques': 0.6, 'risorgimento': 0.7, 'mille': 0.6, 'italie': 0.6, 'france': 0.6, 'heritage': 0.9}
BOOMS = []
