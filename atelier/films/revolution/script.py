# La Révolution française — Dix ans qui ont changé le monde (refonte au format DA Poulitos, 12/12/2026).
# Script validé par l'éditeur le 12/12/2026, mot pour mot (durée exceptionnellement supérieure à 4 min admise).
# Forme vocale dérivée par voice_azure.py (nombres en toutes lettres, « Louis XVI » → « Louis-seize »).
SCENES = [
 ("intro", [
   "En 1789, la France est gouvernée par un roi.",
   "Dix ans plus tard, la monarchie a disparu, le roi a été guillotiné et un jeune général nommé Napoléon Bonaparte prend le pouvoir.",
   "Entre-temps, la France a connu l'un des plus grands bouleversements politiques et sociaux de son histoire.",
 ]),
 ("titre", [
   "La Révolution française. Dix ans qui ont changé le monde.",
 ]),
 ("monarchie", [
   "À la fin du XVIIIe siècle, Louis XVI concentre l'essentiel du pouvoir.",
   "C'est la monarchie absolue.",
 ]),
 ("ordres", [
   "La société est divisée en trois ordres.",
   "Le clergé et la noblesse bénéficient de privilèges.",
   "Le tiers état, qui rassemble 98 % de la population, des paysans aux riches bourgeois, supporte l'essentiel des impôts.",
 ]),
 ("crise", [
   "Or, l'État est lourdement endetté, notamment à cause de son soutien aux Américains dans leur guerre d'indépendance.",
   "En 1788, de mauvaises récoltes font flamber le prix du pain.",
   "La colère monte.",
 ]),
 ("lumieres", [
   "Depuis plusieurs décennies, les philosophes des Lumières contestent l'ordre établi.",
   "Montesquieu défend la séparation des pouvoirs, Voltaire la liberté de pensée et Rousseau la souveraineté du peuple.",
   "L'indépendance américaine, proclamée en 1776, montre qu'un autre modèle politique est possible.",
 ]),
 ("etats", [
   "Pour résoudre la crise financière, Louis XVI convoque les États généraux le 5 mai 1789.",
   "Chaque ordre dispose traditionnellement d'une voix.",
   "Le clergé et la noblesse peuvent donc mettre en minorité le tiers état, pourtant largement majoritaire dans le pays.",
 ]),
 ("assemblee", [
   "Le 17 juin, ses députés se proclament Assemblée nationale.",
   "Trois jours plus tard, lors du serment du Jeu de paume, ils s'engagent à donner une Constitution à la France.",
 ]),
 ("bastille", [
   "À Paris, la population craint une répression royale.",
   "Le 14 juillet 1789, les révolutionnaires s'emparent de la Bastille.",
   "Cette forteresse, devenue prison royale, où l'on peut être enfermé sur simple ordre du roi, symbolise l'arbitraire de la monarchie absolue.",
   "Dans les campagnes aussi, les paysans se soulèvent.",
 ]),
 ("aout", [
   "Dans la nuit du 4 août, l'Assemblée abolit les privilèges.",
   "Le 26 août, elle adopte la Déclaration des droits de l'homme et du citoyen, qui affirme la liberté, l'égalité en droits et la souveraineté de la nation.",
 ]),
 ("octobre", [
   "En octobre, une marche populaire, menée notamment par des femmes, contraint le roi à quitter Versailles pour Paris.",
   "Mais Louis XVI est toujours roi.",
 ]),
 ("varennes", [
   "En juin 1791, Louis XVI tente de fuir avec sa famille pour rejoindre des troupes qui lui sont restées fidèles et reprendre le contrôle de la situation.",
   "Arrêté à Varennes, il perd la confiance d'une grande partie de la population.",
 ]),
 ("constitution", [
   "En septembre, la France devient une monarchie constitutionnelle.",
   "Le roi conserve son titre, mais ses pouvoirs sont désormais limités.",
 ]),
 ("guerre", [
   "En 1792, la France entre en guerre contre l'Autriche, puis la Prusse.",
   "Soupçonné de soutenir les ennemis de la Révolution, le roi est renversé le 10 août.",
 ]),
 ("republique", [
   "Le 21 septembre 1792, la monarchie est abolie.",
   "C'est la naissance de la Première République.",
 ]),
 ("execution", [
   "Jugé et condamné par la Convention nationale, Louis XVI est guillotiné le 21 janvier 1793.",
   "Marie-Antoinette est exécutée neuf mois plus tard.",
 ]),
 ("menaces", [
   "La jeune République est alors menacée de toutes parts.",
   "Aux guerres contre les monarchies européennes s'ajoutent les révoltes intérieures, notamment en Vendée, et la crise économique.",
 ]),
 ("terreur", [
   "Pour défendre la République, le gouvernement révolutionnaire instaure des mesures d'exception.",
   "Les arrestations et les exécutions se multiplient.",
   "C'est la Terreur, dont Robespierre devient l'une des principales figures.",
   "Au nom de la défense de la Révolution, les libertés qu'elle avait elle-même proclamées sont restreintes.",
 ]),
 ("thermidor", [
   "Danton, l'un des principaux acteurs de la Révolution, réclame la fin de la Terreur.",
   "Devenu un adversaire politique de Robespierre, il est condamné à mort et guillotiné en avril 1794.",
   "Robespierre est à son tour guillotiné en juillet.",
   "Sa chute marque la fin de la Terreur.",
 ]),
 ("directoire", [
   "En 1795, un nouveau régime républicain s'installe, le Directoire.",
   "Le pouvoir exécutif est confié à cinq directeurs, tandis que deux assemblées votent les lois.",
   "Mais les difficultés économiques et l'instabilité politique persistent.",
 ]),
 ("brumaire", [
   "Pendant ce temps, Napoléon Bonaparte accumule les victoires militaires.",
   "Le 9 novembre 1799, lors du coup d'État du 18 Brumaire, il prend le pouvoir et instaure le Consulat.",
   "C'est la fin de la Révolution française.",
 ]),
 ("heritage", [
   "En dix ans, la France a mis fin à l'Ancien Régime, créé les départements et affirmé des libertés fondamentales.",
   "Le drapeau tricolore et la Marseillaise sont devenus des symboles nationaux.",
 ]),
 ("limites", [
   "Mais l'égalité reste incomplète.",
   "Malgré les revendications de la femme de lettres Olympe de Gouges, auteure de la Déclaration des droits de la femme et de la citoyenne, les femmes restent exclues des droits politiques.",
   "L'esclavage, aboli en 1794 dans les colonies françaises où cette décision est appliquée, est rétabli par Bonaparte en 1802.",
 ]),
 ("diffusion", [
   "Les idées révolutionnaires se diffusent au-delà des frontières françaises et inspireront, pendant les siècles suivants, de nombreux combats pour les droits et les libertés.",
 ]),
 ("essentiel", [
   "Ce qu'il faut retenir.",
   "1789 : la prise de la Bastille et la Déclaration des droits de l'homme et du citoyen.",
   "1792 : la chute de la monarchie et la naissance de la Première République.",
   "1799 : le coup d'État de Napoléon Bonaparte marque la fin de la Révolution.",
 ]),
]

START = 0.6
SPOKEN = {}
SPOKEN_AZURE = {}
RACCORDS_AZURE = {}
LEXIQUE_AZURE = {}
PHRASES = ['revolution francaise', 'louis xvi', 'tiers etat', 'monarchie absolue', 'monarchie constitutionnelle', 'etats generaux',
           'assemblee nationale', 'jeu de paume', 'premiere republique', 'convention nationale', 'marie-antoinette', 'napoleon bonaparte',
           "coup d'etat", 'ancien regime', "droits de l'homme", 'olympe de gouges', 'drapeau tricolore', 'la marseillaise', '18 brumaire',
           'des lumieres', 'la terreur']
CYAN_WORDS = []
RED_WORDS = []
SCENE_GAP = {'intro': 0.6, 'titre': 1.4, 'monarchie': 0.6, 'ordres': 0.6, 'crise': 0.6, 'lumieres': 0.7, 'etats': 0.6,
             'assemblee': 0.6, 'bastille': 0.7, 'aout': 0.6, 'octobre': 0.6, 'varennes': 0.6, 'constitution': 0.6, 'guerre': 0.6,
             'republique': 0.7, 'execution': 0.7, 'menaces': 1.1, 'terreur': 0.6, 'thermidor': 2.2, 'directoire': 0.6,
             'brumaire': 0.8, 'heritage': 0.6, 'limites': 0.6, 'diffusion': 0.9}
BOOMS = []
