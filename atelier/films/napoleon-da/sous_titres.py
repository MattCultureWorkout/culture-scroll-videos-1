"""Sous-titres de Napoléon (texte exact de la narration ; « | » = retour à la ligne).
Options : hl = mots mis en safran (ponctuel, jamais sur fond blanc) ; fin = fin forcée ; voile = forcer / interdire le voile.
Pas de sous-titres pendant le titre d'ouverture (« Napoléon Bonaparte. ») ni pendant la fiche finale."""
CHUNKS = [
 # intro (validé au test animé)
 ('intro', 'À 24 ans, il est général.'),
 ('intro', 'À 35 ans, empereur.'),
 ('intro', 'Quelques années plus tard,'),
 ('intro', 'il domine|une grande partie de l’Europe.', {'hl': ['l’Europe.']}),
 ('intro', 'Et deux siècles après sa mort,'),
 ('intro', 'son héritage fait toujours partie|de notre quotidien.'),
 ('intro', 'Son nom ?', {'fin': ('intro', 'Napoléon', -0.10)}),   # s'efface avant le titre
 # origines
 ('origines', 'Napoléon Bonaparte naît en 1769|à Ajaccio, en Corse.'),
 ('origines', 'À cette époque, la France|est encore une monarchie,'),
 ('origines', 'gouvernée par un roi.'),
 ('origines', 'Le jeune Napoléon quitte son île'),
 ('origines', 'pour suivre une formation|militaire sur le continent.'),
 # révolution
 ('revolution', 'En 1789, alors qu’il a 19 ans,'),
 ('revolution', 'la Révolution française éclate.'),
 ('revolution', 'La monarchie est renversée|en 1792'),
 ('revolution', 'et la France devient|une République.'),
 ('revolution', 'Dans ce pays|en plein bouleversement,'),
 ('revolution', 'Napoléon gravit rapidement|les échelons de l’armée.'),
 ('revolution', 'Ses victoires militaires|le rendent célèbre.'),
 # pouvoir
 ('pouvoir', 'En 1799, profitant|de l’instabilité politique,'),
 ('pouvoir', 'Napoléon prend le pouvoir|par un coup d’État.'),
 ('pouvoir', 'Il devient Premier consul|et dirige désormais la France.'),
 # empereur (début validé au test animé)
 ('empereur', 'Cinq ans plus tard, en 1804,'),
 ('empereur', 'il devient empereur des Français|sous le nom de Napoléon Ier.'),
 ('empereur', 'Il est sacré|à Notre-Dame de Paris.'),
 ('empereur', 'La République laisse place|à l’Empire.'),
 # conquérant (carte validée au test animé)
 ('conquerant', 'Napoléon est un redoutable|stratège militaire.'),
 ('conquerant', 'En 1805, il remporte à Austerlitz'),
 ('conquerant', 'l’une de ses plus célèbres victoires.'),
 ('conquerant', 'À son apogée, l’Empire français|et les États sous son influence'),
 ('conquerant', 'dominent une grande partie|de l’Europe.'),
 # réformes
 ('reformes', 'Mais Napoléon n’est pas|seulement un conquérant.'),
 ('reformes', 'Il modernise aussi|l’organisation du pays.'),
 ('reformes', 'Il fait adopter le Code civil,', {'hl': ['Code', 'civil,']}),
 ('reformes', 'un ensemble de lois qui régissent'),
 ('reformes', 'notamment la famille,|la propriété et les contrats.'),
 ('reformes', 'Il crée les lycées, les préfets|et la Banque de France.'),
 ('reformes', 'Il ordonne également|la construction'),
 ('reformes', 'de l’Arc de Triomphe.'),
 # sombre
 ('sombre', 'Napoléon reste pourtant|un personnage controversé.'),
 ('sombre', 'Son pouvoir est autoritaire,|la presse est censurée'),
 ('sombre', 'et ses guerres font un très grand|nombre de victimes.'),
 ('sombre', 'En 1802, il revient également|sur l’abolition de l’esclavage'),
 ('sombre', 'dans les colonies françaises.'),
 # chute
 ('chute', 'En 1812, Napoléon lance|une immense campagne militaire'),
 ('chute', 'contre la Russie.'),
 ('chute', 'Mais son armée est décimée,'),
 ('chute', 'notamment par les combats,|le manque de nourriture,'),
 ('chute', 'les maladies et le froid.'),
 ('chute', 'Ses ennemis européens|reprennent l’avantage.'),
 ('chute', 'En 1814, il abdique|et est exilé sur l’île d’Elbe.'),
 # cent-jours
 ('centjours', 'Mais Napoléon n’a pas dit|son dernier mot.'),
 ('centjours', 'Il s’échappe de l’île d’Elbe'),
 ('centjours', 'et reprend le pouvoir en France|en 1815.'),
 ('centjours', 'Cette période est appelée|les Cent-Jours.'),
 ('centjours', 'Elle s’achève par sa défaite|définitive à Waterloo,'),
 ('centjours', 'dans l’actuelle Belgique.'),
 # exil
 ('exil', 'Cette fois, ses ennemis l’exilent|beaucoup plus loin,'),
 ('exil', 'sur l’île de Sainte-Hélène,'),
 ('exil', 'au milieu de l’océan Atlantique.'),
 ('exil', 'Il y meurt en 1821,|à l’âge de 51 ans.'),
 ('exil', 'Aujourd’hui, son tombeau|se trouve aux Invalides, à Paris.'),
 # héritage
 ('heritage', 'Plus de deux siècles après sa mort,'),
 ('heritage', 'Napoléon reste|l’un des personnages'),
 ('heritage', 'les plus célèbres|de l’histoire mondiale.'),
 ('heritage', 'Génie militaire pour les uns,'),
 ('heritage', 'dirigeant autoritaire|pour les autres,'),
 ('heritage', 'il a bouleversé l’Europe'),
 ('heritage', 'et profondément transformé|la France.'),
 ('heritage', 'Une partie des institutions|qu’il a créées'),
 ('heritage', 'existe encore aujourd’hui.'),
]
