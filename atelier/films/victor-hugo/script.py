# Victor Hugo — L'écrivain qui défia le pouvoir.
# Texte validé par l'éditeur (07/12/2026) : ne pas le modifier sans son accord.
# Forme affichée (chiffres) ; la forme vocale est dérivée par voice_azure.py (nombres en toutes lettres, SPOKEN).
SCENES = [
 ("intro", [
   "En 1885, une foule immense envahit les rues de Paris pour accompagner le cercueil d'un homme jusqu'au Panthéon.",
   "Cet homme n'est ni un général, ni un roi, ni un président.",
   "C'est un écrivain.",
   "Comment Victor Hugo est-il devenu l'un des personnages les plus célèbres de l'histoire de France ?",
 ]),
 ("titre", [
   "Victor Hugo — L'écrivain qui défia le pouvoir.",
 ]),
 ("jeunesse", [
   "Né à Besançon en 1802, Victor Hugo grandit dans une France profondément bouleversée par la Révolution française et les guerres napoléoniennes.",
   "Il commence à écrire très jeune et devient rapidement l'un des chefs de file du romantisme, un mouvement artistique qui privilégie les émotions, l'imagination et la liberté de création, en rupture avec les règles classiques.",
 ]),
 ("hernani", [
   "En 1830, sa pièce de théâtre Hernani provoque de violentes disputes entre les défenseurs du théâtre traditionnel et les partisans d'une littérature nouvelle.",
 ]),
 ("notredame", [
   "Un an plus tard, il publie Notre-Dame de Paris.",
   "À travers le destin tragique de Quasimodo et d'Esmeralda, il fait revivre le Paris du Moyen Âge et contribue à sensibiliser le public à la préservation du patrimoine historique.",
 ]),
 ("politique", [
   "Mais derrière l'écrivain se dessine progressivement un homme politique.",
   "D'abord monarchiste, Victor Hugo évolue vers des convictions républicaines.",
   "Il vit à une époque où l'industrialisation transforme la société.",
   "Les usines se multiplient, les villes grandissent, mais une grande partie de la population vit dans des conditions misérables.",
 ]),
 ("depute", [
   "Élu député en 1848, Hugo défend la liberté de la presse, l'accès à l'éducation et l'abolition de la peine de mort.",
   "À l'Assemblée, il dénonce la misère, qu'il considère non comme une fatalité, mais comme un problème auquel la société doit apporter des solutions.",
 ]),
 ("coup", [
   "En 1851, Louis-Napoléon Bonaparte, neveu de Napoléon Ier et président de la République, organise un coup d'État pour conserver le pouvoir.",
   "Il devient empereur l'année suivante, sous le nom de Napoléon III.",
 ]),
 ("exil", [
   "Victor Hugo s'oppose ouvertement à lui.",
   "Menacé d'arrestation, il doit quitter la France.",
   "Son exil durera 19 ans, principalement sur les îles de Jersey et de Guernesey.",
   "Loin de le réduire au silence, cet exil devient l'une des périodes les plus fécondes de sa vie.",
 ]),
 ("chatiments", [
   "Hugo fait de l'écriture une arme politique.",
   "Dans Les Châtiments, un recueil de poèmes, il dénonce le coup d'État et attaque violemment Napoléon III.",
 ]),
 ("contemplations", [
   "Mais son œuvre prend aussi une dimension plus intime.",
   "Dans Les Contemplations, il évoque notamment le souvenir de sa fille Léopoldine, morte noyée à l'âge de 19 ans.",
 ]),
 ("miserables", [
   "En 1862, il publie le roman qui deviendra l'une de ses œuvres les plus célèbres : Les Misérables.",
   "Il y raconte notamment l'histoire de Jean Valjean, un homme condamné au bagne pour avoir volé du pain, qui tente de reconstruire sa vie malgré le rejet de la société.",
   "À travers ses personnages, Hugo dénonce la pauvreté, l'injustice sociale et le sort réservé aux plus faibles.",
   "Les Misérables connaît un succès international.",
 ]),
 ("retour", [
   "En 1870, à la chute du Second Empire, Victor Hugo revient en France.",
   "Il est accueilli en triomphe.",
   "Il poursuit ses combats politiques et devient sénateur.",
 ]),
 ("pantheon", [
   "À sa mort, en 1885, la République lui organise des funérailles nationales.",
   "Victor Hugo entre au Panthéon, où la France honore ses grandes figures.",
   "Il laisse derrière lui une œuvre littéraire immense, mais aussi une certaine conception du rôle de l'écrivain : celle d'un homme qui utilise sa notoriété et ses mots pour intervenir dans les débats de son époque.",
 ]),
 ("essentiel", [
   "Ce qu'il faut retenir.",
   "Victor Hugo, 1802, 1885.",
   "Un écrivain majeur : chef de file du romantisme, il renouvelle le théâtre, la poésie et le roman.",
   "Des œuvres universelles : Notre-Dame de Paris, Les Misérables et Les Contemplations.",
   "Un homme engagé : il combat la misère, la peine de mort et les atteintes aux libertés.",
   "Un opposant politique : son opposition à Napoléon III lui vaut 19 années d'exil, avant son retour en France et son entrée au Panthéon.",
 ]),
]

SPOKEN = {
  "Napoléon Ier": "Napoléon premier",
  "Napoléon III": "Napoléon trois",
}
SPOKEN_AZURE = dict(SPOKEN)
# V3 (retours de l'éditeur du 08/12/2026, texte vocal seulement, affichage inchangé) : remplacements appliqués dans
# l'ordre, après « Napoléon III » → « Napoléon trois » ; même nombre de mots sauf « Napoléon-trois » (fiche finale,
# sans sous-titres : minutage proportionnel dans cette seule phrase).
SPOKEN_AZURE["disputes entre"] = "disputes, entre"                              # légère respiration (Hernani)
SPOKEN_AZURE["opposition à Napoléon trois"] = "opposition à Napoléon-trois"     # d'un seul tenant (fiche finale)
# « Moyen Âge » → « moyenne âge » : dictionnaire permanent (prononciation.json, remplacements).
LEXIQUE_AZURE = {}

PHRASES = ['victor hugo', 'notre-dame de paris', 'les miserables', 'les contemplations', 'les chatiments', 'jean valjean',
           'louis-napoleon bonaparte', 'napoleon iii', "coup d'etat", 'peine de mort', 'second empire', 'moyen age']
CYAN_WORDS = []
RED_WORDS = []
SCENE_GAP = {'intro': 0.55, 'titre': 1.10, 'hernani': 0.40, 'coup': 0.85, 'chatiments': 0.45,
             'contemplations': 0.70, 'miserables': 0.60, 'retour': 0.55, 'pantheon': 1.00}   # respirations (aucun mot ajouté)
BOOMS = [('coup', 'organise')]
