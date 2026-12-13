# Texte de la voix off, scène par scène : script validé par l'éditeur (Production 04, 30/11/2026), mot pour mot ;
# V3 (retours du 30/11/2026) : phrase de Pharsale reformulée, passage sur Brutus ajouté.
# 13/12/2026 : scène « titre » dite par la voix sous le carton d'ouverture (demande de l'éditeur), sans sous-titre.
# Affichage (sous-titres) : chiffres ; voix : nombres en toutes lettres (conversion automatique de voice_azure.py).
SCENES = [
 ("accroche", [
   "Il est l'un des hommes les plus célèbres de l'Antiquité.",
   "Son nom est devenu synonyme de pouvoir.",
   "Pourtant, contrairement à une idée reçue, Jules César n'a jamais été empereur.",
   "Comment ce général romain a-t-il bouleversé le destin de Rome ?",
 ]),
 ("titre", [
   "Jules César. Le conquérant qui a fait basculer Rome.",
 ]),
 ("republique", [
   "Jules César naît vers l'an 100 avant Jésus-Christ, dans une famille aristocratique romaine.",
   "À cette époque, Rome domine déjà une grande partie du bassin méditerranéen.",
   "Mais ce n'est pas encore un empire au sens politique du terme.",
   "C'est une république.",
   "Le pouvoir est réparti entre plusieurs institutions, notamment le Sénat et deux consuls élus pour un an.",
   "Mais les rivalités entre les grandes familles romaines sont de plus en plus violentes.",
 ]),
 ("triumvirat", [
   "Ambitieux, excellent orateur et habile politicien, César s'allie à deux hommes puissants : Pompée, un général couvert de gloire, et Crassus, l'un des hommes les plus riches de Rome.",
   "Cette alliance, conclue en 60 avant Jésus-Christ, est appelée le premier triumvirat.",
   "César devient consul, puis obtient le commandement de plusieurs provinces.",
   "Il va alors se lancer dans une immense entreprise de conquête.",
 ]),
 ("gaule", [
   "À partir de 58 avant Jésus-Christ, ses légions envahissent la Gaule, un territoire qui couvre notamment une grande partie de la France actuelle.",
   "Les peuples gaulois tentent de résister.",
   "En 52 avant Jésus-Christ, plusieurs d'entre eux s'unissent derrière un chef : Vercingétorix.",
 ]),
 ("alesia", [
   "Mais César remporte une victoire décisive à Alésia.",
   "La conquête de la Gaule lui apporte une immense fortune, un prestige considérable et une armée qui lui est profondément fidèle.",
   "Pour les populations vaincues, elle se traduit aussi par des massacres et des mises en esclavage.",
 ]),
 ("rubicon", [
   "À Rome, cette puissance inquiète.",
   "Crassus est mort et Pompée est devenu le grand rival de César.",
   "Le Sénat exige que César abandonne son commandement.",
   "En 49 avant Jésus-Christ, César prend une décision qui va changer l'histoire.",
   "Il franchit avec ses soldats le Rubicon, une petite rivière qui marque la limite du territoire dans lequel il est autorisé à commander son armée.",
   "Selon la tradition, il prononce alors ces mots : « Le sort en est jeté. »",
   "En défiant ainsi les autorités romaines, César déclenche une guerre civile.",
 ]),
 ("guerre", [
   "Il remporte une victoire décisive sur Pompée à Pharsale, en Grèce, en 48 avant Jésus-Christ, puis le poursuit jusqu'en Égypte.",
   "C'est là qu'il rencontre Cléopâtre, qu'il aide à s'imposer sur le trône.",
 ]),
 ("pouvoir", [
   "Après avoir vaincu ses derniers adversaires, César devient le maître incontesté de Rome.",
   "Il multiplie les réformes, distribue des terres à ses anciens soldats et fait adopter un nouveau calendrier, le calendrier julien, à l'origine de celui que nous utilisons aujourd'hui.",
   "Mais il concentre aussi de plus en plus de pouvoirs entre ses mains.",
   "En 44 avant Jésus-Christ, il est nommé dictateur à vie.",
   "À Rome, la dictature était normalement une fonction exceptionnelle et temporaire.",
   "César en fait désormais un pouvoir permanent.",
   "Pour certains sénateurs, c'est une menace mortelle pour la République.",
 ]),
 ("ides", [
   "Le 15 mars 44 avant Jésus-Christ, un groupe de conspirateurs, parmi lesquels Brutus et Cassius, assassine César en pleine réunion du Sénat.",
   "Brutus avait pourtant bénéficié du pardon et de la protection de César après avoir combattu dans le camp de Pompée.",
   "Les conspirateurs pensent sauver la République.",
   "C'est l'inverse qui se produit.",
 ]),
 ("auguste", [
   "De nouvelles guerres civiles éclatent.",
   "Octave, le petit-neveu et héritier adoptif de César, finit par éliminer ses rivaux.",
   "En 27 avant Jésus-Christ, sous le nom d'Auguste, il devient le premier empereur romain.",
   "La République a vécu.",
 ]),
 ("retenir", [
   "Ce qu'il faut retenir.",
   "Jules César est un général et homme politique romain du Ier siècle avant Jésus-Christ.",
   "Conquérant de la Gaule, vainqueur de Vercingétorix à Alésia, il s'empare du pouvoir à Rome à la suite d'une guerre civile.",
   "Nommé dictateur à vie, il est assassiné en 44 avant Jésus-Christ.",
   "Sans avoir lui-même été empereur, il a ouvert la voie à la naissance de l'Empire romain.",
 ]),
]

START = 2.4   # mini-générique d’ouverture avant la voix (Guidelines § 5)
SPOKEN_AZURE = {}
LEXIQUE_AZURE = {}

PHRASES = ['jules cesar', 'premier triumvirat', 'calendrier julien', 'dictateur a vie', 'guerre civile', 'le sort en est jete',
           'empire romain', 'premier empereur', 'grandes familles', 'bassin mediterraneen']
CYAN_WORDS = ['jules cesar', 'cesar', 'rome', 'republique', 'senat', 'consuls', 'pompee', 'crassus', 'premier triumvirat', 'gaule',
              'vercingetorix', 'alesia', 'rubicon', 'pharsale', 'egypte', 'cleopatre', 'calendrier julien', 'brutus', 'cassius',
              'octave', "d'auguste", 'premier empereur', 'empire romain', 'dictateur a vie', 'le sort en est jete', 'empereur']
RED_WORDS = ['violentes', 'massacres', 'esclavage', 'guerre civile', 'assassine', 'menace', 'mortelle', 'inquiete', 'envahissent', 'conspirateurs']
SCENE_GAP = {'accroche': 0.6, 'titre': 1.2, 'republique': 0.5, 'rubicon': 0.55, 'ides': 0.6, 'auguste': 0.5, 'retenir': 0.7}
BOOMS = [('republique', '100'), ('triumvirat', '60'), ('gaule', '58'), ('gaule', '52'), ('rubicon', '49'), ('guerre', '48'),
         ('pouvoir', '44'), ('ides', '15'), ('auguste', '27')]
