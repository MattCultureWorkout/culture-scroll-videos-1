"""Découpage envisagé de « Victor Hugo — L'écrivain qui défia le pouvoir » (faisabilité iconographique, 07/12/2026).
Chaque plan : (scène, passage de la narration, visuel, surimpression prévue).
Visuel : ('photo', clé, c0, z0, c1, z1)  — Photo de la charte (zoom avant, panoramique latéral ou plan fixe)
         ('doc', clé, dict(...))         — Document de la charte (page entière / partie haute, fond clair)
         ('carte', nom) ; ('fiche',)
Le minutage exact sera calé sur la voix Vivienne après validation (plans.py)."""
P = 'photo'
PLANS = [
 ('intro', "En 1885, une foule immense envahit les rues de Paris", (P, 'funerailles_yamamoto', (0.5, 0.62), 1.0, (0.5, 0.62), 1.12), "date 1885"),
 ('intro', "pour accompagner le cercueil d'un homme jusqu'au Panthéon. Cet homme n'est ni un général, ni un roi, ni un président.", (P, 'funerailles_lachenal', (0.62, 0.5), 1.0, (0.30, 0.5), 1.0), "—"),
 ('intro', "C'est un écrivain.", (P, 'portrait_carjat', (0.5, 0.50), 1.32, (0.5, 0.49), 1.40), "—"),
 ('intro', "Comment Victor Hugo est-il devenu l'un des personnages les plus célèbres… — Victor Hugo — L'écrivain qui défia le pouvoir.", (P, 'portrait_morot', (0.5, 0.40), 1.0, (0.5, 0.38), 1.06), "OUVERTURE : « Victor Hugo » + « L'écrivain qui défia le pouvoir »"),
 ('jeunesse', "Né à Besançon en 1802,", (P, 'besancon_clerget', (0.52, 0.52), 1.10, (0.52, 0.50), 1.18), "date 1802, légende « Besançon »"),
 ('jeunesse', "Victor Hugo grandit dans une France profondément bouleversée par la Révolution française et les guerres napoléoniennes.", (P, 'austerlitz', (0.30, 0.5), 1.0, (0.62, 0.5), 1.0), "—"),
 ('jeunesse', "Il commence à écrire très jeune", (P, 'portrait_heim', (0.5, 0.42), 1.0, (0.5, 0.40), 1.10), "—"),
 ('jeunesse', "et devient rapidement l'un des chefs de file du romantisme, un mouvement artistique qui privilégie les émotions…", (P, 'portrait_chatillon', (0.5, 0.40), 1.0, (0.5, 0.38), 1.06), "étiquette « Le romantisme »"),
 ('hernani', "En 1830, sa pièce de théâtre Hernani", ('doc', 'hernani_edition', dict(crop=(0.035, 0.04, 0.67, 0.73), box=(110, 1110), foyer=(0.5, 0.15))), "date 1830 (noire), sous la page, sans légende (le titre Hernani est lisible sur la page)"),
 ('hernani', "provoque de violentes disputes entre les défenseurs du théâtre traditionnel et les partisans d'une littérature nouvelle.", (P, 'hernani_besnard', (0.30, 0.5), 1.0, (0.62, 0.5), 1.0), "—"),
 ('notredame', "Un an plus tard, il publie Notre-Dame de Paris.", ('doc', 'notredame_frontispice', dict(crop=(0.20, 0.15, 0.80, 0.84), box=(110, 1290), foyer=(0.5, 0.40))), "—"),
 ('notredame', "À travers le destin tragique de Quasimodo et d'Esmeralda,", ('doc', 'quasimodo_gautier', dict(crop=(0.04, 0.03, 0.96, 0.97), box=(150, 1290), foyer=(0.5, 0.45))), "—"),
 ('notredame', "il fait revivre le Paris du Moyen Âge et contribue à sensibiliser le public à la préservation du patrimoine historique.", (P, 'esmeralda_royer', (0.5, 0.47), 1.28, (0.5, 0.45), 1.36), "NON RÉSOLU : vue de Notre-Dame / Paris médiéval"),
 ('politique', "Mais derrière l'écrivain se dessine progressivement un homme politique. D'abord monarchiste, Victor Hugo évolue vers des convictions républicaines.", (P, 'portrait_lafosse_1849', (0.5, 0.36), 1.9, (0.5, 0.35), 2.0), "—"),
 ('politique', "Il vit à une époque où l'industrialisation transforme la société. Les usines se multiplient, les villes grandissent,", (P, 'usine_collard', (0.28, 0.5), 1.0, (0.62, 0.5), 1.0), "étiquette « L'industrialisation »"),
 ('politique', "mais une grande partie de la population vit dans des conditions misérables.", (P, 'revolution1848_johannot', (0.5, 0.55), 1.0, (0.5, 0.55), 1.06), "NON RÉSOLU : misère urbaine (Johannot en attente)"),
 ('depute', "Élu député en 1848, Hugo défend la liberté de la presse, l'accès à l'éducation", (P, 'daumier_hugo', (0.5, 0.33), 1.45, (0.5, 0.32), 1.52), "date 1848, légende « Député »"),
 ('depute', "et l'abolition de la peine de mort.", (P, 'pendu_hugo', (0.5, 0.40), 1.0, (0.5, 0.38), 1.08), "étiquette « Dessin de Victor Hugo » (à décider)"),
 ('depute', "À l'Assemblée, il dénonce la misère, qu'il considère non comme une fatalité…", (P, 'revolution1848_johannot', (0.5, 0.55), 1.0, (0.5, 0.52), 1.08), "—"),
 ('coup', "En 1851, Louis-Napoléon Bonaparte, neveu de Napoléon Ier et président de la République,", (P, 'napoleon3_aguado', (0.5, 0.52), 1.22, (0.5, 0.50), 1.30), "étiquette « Louis-Napoléon Bonaparte »"),
 ('coup', "organise un coup d'État pour conserver le pouvoir.", (P, 'baudin_pichio', (0.38, 0.5), 1.0, (0.62, 0.5), 1.0), "date 1851, légende « Coup d'État »"),
 ('coup', "Il devient empereur l'année suivante, sous le nom de Napoléon III.", (P, 'napoleon3_aguado', (0.5, 0.31), 2.1, (0.5, 0.31), 2.2), "étiquette « Napoléon III »"),
 ('exil', "Victor Hugo s'oppose ouvertement à lui.", (P, 'rocher_proscrits_1', (0.5, 0.48), 1.14, (0.5, 0.46), 1.22), "—"),
 ('exil', "Menacé d'arrestation, il doit quitter la France. Son exil durera 19 ans, principalement sur les îles de Jersey et de Guernesey.", ('carte', 'exil'), "carte : Paris → Jersey → Guernesey, titre « L'exil », « 19 ans »"),
 ('exil', "Loin de le réduire au silence,", (P, 'hauteville_duez', (0.32, 0.5), 1.0, (0.60, 0.5), 1.0), "étiquette « Hauteville House » / « Guernesey » (à décider)"),
 ('exil', "cet exil devient l'une des périodes les plus fécondes de sa vie.", (P, 'chateau_hugo', (0.5, 0.45), 1.0, (0.5, 0.43), 1.06), "—"),
 ('chatiments', "Hugo fait de l'écriture une arme politique. Dans Les Châtiments, un recueil de poèmes, il dénonce le coup d'État…", (P, 'rocher_proscrits_2', (0.5, 0.50), 1.14, (0.5, 0.48), 1.22), "étiquette « Les Châtiments » — NON RÉSOLU : édition"),
 ('contemplations', "Mais son œuvre prend aussi une dimension plus intime. Dans Les Contemplations,", (P, 'contemplations_boulanger', (0.5, 0.48), 1.14, (0.5, 0.46), 1.20), "étiquette « Les Contemplations »"),
 ('contemplations', "il évoque notamment le souvenir de sa fille Léopoldine, morte noyée à l'âge de 19 ans.", (P, 'leopoldine_chatillon', (0.45, 0.40), 1.0, (0.45, 0.38), 1.08), "étiquette « Léopoldine Hugo »"),
 ('miserables', "En 1862, il publie le roman qui deviendra l'une de ses œuvres les plus célèbres : Les Misérables.", (P, 'valjean_cosette_brion', (0.5, 0.46), 1.42, (0.5, 0.44), 1.50), "date 1862, légende « Les Misérables »"),
 ('miserables', "Il y raconte notamment l'histoire de Jean Valjean, un homme condamné au bagne pour avoir volé du pain…", (P, 'valjean_brion', (0.5, 0.46), 1.38, (0.5, 0.44), 1.46), "étiquette « Jean Valjean »"),
 ('miserables', "À travers ses personnages, Hugo dénonce la pauvreté, l'injustice sociale… Les Misérables connaît un succès international.", (P, 'valjean_cosette_brion', (0.38, 0.45), 1.7, (0.62, 0.45), 1.7), "—"),
 ('retour', "En 1870, à la chute du Second Empire, Victor Hugo revient en France. Il est accueilli en triomphe.", (P, 'portrait_carjat', (0.5, 0.47), 1.45, (0.5, 0.47), 1.55), "date 1870 — À DÉCIDER : gravure de Mouchot (ILL-0046, À VÉRIFIER)"),
 ('retour', "Il poursuit ses combats politiques et devient sénateur.", (P, 'portrait_chatillon', (0.5, 0.30), 1.8, (0.5, 0.29), 1.9), "NON RÉSOLU : Hugo au Sénat (repli provisoire)"),
 ('pantheon', "À sa mort, en 1885, la République lui organise des funérailles nationales.", (P, 'funerailles_lachenal', (0.70, 0.5), 1.15, (0.45, 0.5), 1.15), "date 1885, légende « Funérailles nationales »"),
 ('pantheon', "Victor Hugo entre au Panthéon, où la France honore ses grandes figures.", (P, 'pantheon_lampue', (0.5, 0.45), 1.9, (0.5, 0.44), 2.0), "étiquette « Le Panthéon »"),
 ('pantheon', "Il laisse derrière lui une œuvre littéraire immense, mais aussi une certaine conception du rôle de l'écrivain…", (P, 'portrait_morot', (0.5, 0.33), 1.25, (0.5, 0.31), 1.33), "—"),
 ('essentiel', "Ce qu'il faut retenir. Victor Hugo, 1802, 1885. Un écrivain majeur… Des œuvres universelles… Un homme engagé… Un opposant politique…", ('fiche',), "fiche à 4 idées, puces corail"),
]
