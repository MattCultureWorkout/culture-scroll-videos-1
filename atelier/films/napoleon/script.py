# Voice-over text, scene by scene (verbatim from the brief).
SCENES = [
 ("intro", [
   "À 24 ans, il est général.",
   "À 35 ans, empereur.",
   "Quelques années plus tard, il domine une grande partie de l'Europe.",
   "Et deux siècles après sa mort, son héritage fait toujours partie de notre quotidien.",
   "Son nom ?",
   "Napoléon Bonaparte.",
 ]),
 ("origines", [
   "Napoléon Bonaparte naît en 1769 à Ajaccio, en Corse.",
   "À cette époque, la France est encore une monarchie, gouvernée par un roi.",
   "Le jeune Napoléon quitte son île pour suivre une formation militaire sur le continent.",
 ]),
 ("revolution", [
   "En 1789, alors qu'il a 19 ans, la Révolution française éclate.",
   "La monarchie est renversée en 1792 et la France devient une République.",
   "Dans ce pays en plein bouleversement, Napoléon gravit rapidement les échelons de l'armée.",
   "Ses victoires militaires le rendent célèbre.",
 ]),
 ("pouvoir", [
   "En 1799, profitant de l'instabilité politique, Napoléon prend le pouvoir par un coup d'État.",
   "Il devient Premier consul et dirige désormais la France.",
 ]),
 ("empereur", [
   "Cinq ans plus tard, en 1804, il devient empereur des Français sous le nom de Napoléon Ier.",
   "Il est sacré à Notre-Dame de Paris.",
   "La République laisse place à l'Empire.",
 ]),
 ("conquerant", [
   "Napoléon est un redoutable stratège militaire.",
   "En 1805, il remporte à Austerlitz l'une de ses plus célèbres victoires.",
   "À son apogée, l'Empire français et les États sous son influence dominent une grande partie de l'Europe.",
 ]),
 ("reformes", [
   "Mais Napoléon n'est pas seulement un conquérant.",
   "Il modernise aussi l'organisation du pays.",
   "Il fait adopter le Code civil, un ensemble de lois qui régissent notamment la famille, la propriété et les contrats.",
   "Il crée les lycées, les préfets et la Banque de France.",
   "Il ordonne également la construction de l'Arc de Triomphe.",
 ]),
 ("sombre", [
   "Napoléon reste pourtant un personnage controversé.",
   "Son pouvoir est autoritaire, la presse est censurée et ses guerres font un très grand nombre de victimes.",
   "En 1802, il revient également sur l'abolition de l'esclavage dans les colonies françaises.",
 ]),
 ("chute", [
   "En 1812, Napoléon lance une immense campagne militaire contre la Russie.",
   "Mais son armée est décimée, notamment par les combats, le manque de nourriture, les maladies et le froid.",
   "Ses ennemis européens reprennent l'avantage.",
   "En 1814, il abdique et est exilé sur l'île d'Elbe.",
 ]),
 ("centjours", [
   "Mais Napoléon n'a pas dit son dernier mot.",
   "Il s'échappe de l'île d'Elbe et reprend le pouvoir en France en 1815.",
   "Cette période est appelée les Cent-Jours.",
   "Elle s'achève par sa défaite définitive à Waterloo, dans l'actuelle Belgique.",
 ]),
 ("exil", [
   "Cette fois, ses ennemis l'exilent beaucoup plus loin, sur l'île de Sainte-Hélène, au milieu de l'océan Atlantique.",
   "Il y meurt en 1821, à l'âge de 51 ans.",
   "Aujourd'hui, son tombeau se trouve aux Invalides, à Paris.",
 ]),
 ("heritage", [
   "Plus de deux siècles après sa mort, Napoléon reste l'un des personnages les plus célèbres de l'histoire mondiale.",
   "Génie militaire pour les uns, dirigeant autoritaire pour les autres, il a bouleversé l'Europe et profondément transformé la France.",
   "Une partie des institutions qu'il a créées existe encore aujourd'hui.",
 ]),
 ("essentiel", [
   "Alors, retiens l'essentiel :",
   "Napoléon Bonaparte, 1769-1821.",
   "Il arrive au pouvoir après la Révolution française, devient empereur en 1804 et est définitivement vaincu à Waterloo en 1815.",
   "Son règne a durablement marqué la France et l'Europe.",
 ]),
]

# Spoken form where the written form would be mispronounced.
SPOKEN = {
  "Napoléon Ier": "Napoléon premier",
  "1769-1821": "1769, 1821",
  "51 ans": "cinquante et un ans",
}

# Sous-titres : groupes de mots insécables, mots en cyan / en rouge.
PHRASES = ['napoleon bonaparte', 'revolution francaise', 'premier consul', "coup d'etat", 'napoleon ier', 'notre-dame de paris',
           'code civil', 'banque de france', 'arc de triomphe', "l'ile d'elbe", 'cent-jours', 'sainte-helene', 'grande partie',
           "l'ocean atlantique", 'deux siecles']
CYAN_WORDS = ['napoleon bonaparte', 'ajaccio', 'corse', 'revolution francaise', 'republique', 'monarchie', 'premier consul', "coup d'etat",
              'empereur', 'napoleon ier', 'notre-dame de paris', "l'empire", 'austerlitz', 'code civil', 'lycees', 'prefets', 'banque de france',
              'arc de triomphe', 'russie', "l'ile d'elbe", 'cent-jours', 'waterloo', 'belgique', 'sainte-helene', 'invalides', 'general', 'roi',
              "l'europe", 'stratege', 'genie']
RED_WORDS = ['controverse', 'autoritaire', 'censuree', 'victimes', "l'esclavage", 'decimee', 'froid', 'defaite', 'abdique', 'maladies', 'nourriture']

# Pauses après certaines scènes (secondes) ; défaut 0,45.
SCENE_GAP = {'sombre': 0.6, 'heritage': 0.6}

# Impacts sonores sur les dates (scène, mot).
BOOMS = [('origines', '1769'), ('revolution', '1789'), ('revolution', '1792'), ('pouvoir', '1799'), ('empereur', '1804'), ('conquerant', '1805'),
               ('sombre', '1802'), ('chute', '1812'), ('chute', '1814'), ('centjours', '1815'), ('exil', '1821')]
