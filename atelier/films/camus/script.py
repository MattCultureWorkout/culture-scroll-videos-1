# Albert Camus — Face à l'absurde.
# Texte validé par l'éditeur (11/12/2026), avec ses trois arbitrages : « En décembre 1957 » (Nobel), « bu du café au
# lait », ordre Le Mythe de Sisyphe puis L'Étranger conservé (choix éditorial). Ne pas le modifier sans son accord.
# Forme affichée (chiffres) ; la forme vocale est dérivée par voice_azure.py (nombres en toutes lettres).
# Titre et sous-titre dits par la voix sur leur apparition (Guidelines V1.14 § 6) : scène « titre », sans sous-titre.
# Fiche : intitulés à l'écran seulement ; la voix dit les phrases explicatives (comme Darwin).
SCENES = [
 ("sisyphe", [
   "Dans la mythologie grecque, les dieux ont condamné un homme à pousser un énorme rocher jusqu'au sommet d'une montagne.",
   "Chaque fois qu'il approche du sommet, le rocher dévale la pente.",
   "Et l'homme doit recommencer.",
   "Pour l'éternité.",
 ]),
 ("camus", [
   "Cet homme s'appelle Sisyphe.",
   "Et pour l'un des plus grands écrivains français du XXe siècle, son histoire ressemble étrangement à la nôtre.",
 ]),
 ("titre", [
   "Albert Camus. Face à l'absurde.",
 ]),
 ("enfance", [
   "Albert Camus naît en 1913 en Algérie, alors française.",
   "Son père meurt pendant la Première Guerre mondiale.",
   "Sa mère fait des ménages.",
   "Il grandit dans un quartier populaire d'Alger, entre la pauvreté de son foyer et les plaisirs de la Méditerranée.",
 ]),
 ("ecole", [
   "Grâce à son instituteur, qui convainc sa famille de le laisser poursuivre ses études, il entre au lycée, puis étudie la philosophie.",
 ]),
 ("question", [
   "Une question va traverser toute son œuvre.",
   "Quel sens donner à notre existence, puisque nous savons qu'un jour, nous allons mourir ?",
 ]),
 ("mythe", [
   "En 1942, il publie Le Mythe de Sisyphe.",
 ]),
 ("routine", [
   "Se lever chaque matin, aller travailler, rentrer chez soi, se coucher.",
   "Recommencer le lendemain.",
   "Et ainsi de suite, pendant des années.",
 ]),
 ("aquoibon", [
   "Jusqu'au jour où une question surgit.",
   "À quoi bon ?",
 ]),
 ("absurde", [
   "L'être humain cherche des raisons à son existence.",
   "Le monde, lui, reste silencieux.",
   "C'est cette confrontation entre notre besoin de sens et le silence du monde que Camus appelle l'absurde.",
 ]),
 ("etranger", [
   "La même année paraît son premier roman, L'Étranger.",
   "Sur une plage d'Algérie, un homme, Meursault, tue un Arabe.",
   "Au cours de son procès, les débats prennent une tournure inattendue.",
   "On lui reproche d'avoir bu du café au lait, fumé une cigarette et de ne pas avoir pleuré à la mort de sa mère.",
   "Meursault semble jugé autant pour son indifférence aux conventions sociales que pour le crime qu'il a commis.",
 ]),
 ("comment", [
   "Mais si la vie n'a pas de sens évident, comment faut-il vivre ?",
 ]),
 ("resistance", [
   "Pendant la Seconde Guerre mondiale, Camus s'engage dans la Résistance et participe à la rédaction du journal clandestin Combat.",
 ]),
 ("peste", [
   "En 1947, il publie La Peste.",
   "Une épidémie frappe la ville d'Oran.",
   "Les autorités ferment les portes de la ville.",
   "Un journaliste parisien, Rambert, cherche désespérément à s'en échapper pour retrouver la femme qu'il aime.",
   "Le jour où il en a enfin la possibilité, il décide de rester pour aider à combattre l'épidémie.",
 ]),
 ("reponse", [
   "À travers ses personnages, Camus apporte une réponse à l'absurde.",
   "Même si nous ignorons pourquoi nous sommes sur Terre, nous pouvons choisir ce que nous faisons du temps qui nous est donné.",
   "Et notamment, soulager la souffrance des autres.",
 ]),
 ("nobel", [
   "En décembre 1957, Albert Camus reçoit le prix Nobel de littérature.",
   "Il a 44 ans.",
   "Un peu plus de deux ans plus tard, il meurt dans un accident de voiture.",
 ]),
 ("heureux", [
   "Quant à Sisyphe, Camus nous invite à le regarder au moment où il redescend la montagne.",
   "Il connaît son sort, il sait ce qui l'attend.",
   "Pourtant, il peut encore choisir la manière dont il affronte son destin.",
   "Au point que Camus nous invite à imaginer Sisyphe heureux.",
 ]),
 ("essentiel", [
   "Ce qu'il faut retenir.",
   "L'être humain cherche un sens à son existence dans un monde qui ne lui apporte aucune réponse.",
   "Prendre conscience de l'absurde et choisir malgré tout de vivre pleinement.",
   "Donner une valeur à ses actes en s'engageant aux côtés des autres.",
 ]),
]

START = 0.6
SPOKEN = {}
SPOKEN_AZURE = {}
RACCORDS_AZURE = {}
LEXIQUE_AZURE = {}
PHRASES = ['albert camus', 'le mythe de sisyphe', "l'etranger", 'la peste', 'prix nobel']
CYAN_WORDS = []
RED_WORDS = []
SCENE_GAP = {'sisyphe': 0.7, 'camus': 0.6, 'titre': 1.6, 'enfance': 0.6, 'ecole': 0.7, 'question': 0.6, 'mythe': 0.7,
             'routine': 0.5, 'aquoibon': 1.0, 'absurde': 0.9, 'etranger': 0.7, 'comment': 0.9, 'resistance': 0.7,
             'peste': 0.7, 'reponse': 0.9, 'nobel': 0.9, 'heureux': 1.1}
BOOMS = []
