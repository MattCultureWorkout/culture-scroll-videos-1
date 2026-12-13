"""Jules César : clé du plan → identifiant du registre (refonte DA Poulitos, 12/12/2026). Toutes VÉRIFIÉ et déjà
employées ou réunies pour la version de 2026-11 (Met, Rijksmuseum, Art Institute of Chicago, Cleveland, NGA : CC0 ou
domaine public ; photographies de Pompée et de Crassus : CC BY-SA, arbitrage de DROITS.md ; carte MAP-0007 :
Cliopatria, CC BY 4.0, mention à l'écran). Aucune ressource nouvelle n'est nécessaire au découpage.
Non retenues : ART-0045 (Neuf Preux, trop pâle), ART-0047 (même composition que ART-0098), ART-0082 (même composition
que ART-0083), ART-0102 (fragment illisible sur mobile), ART-0052 et ART-0062 (panneaux de cassone trop bas pour
le 9:16)."""
IMG = {
    # ouverture et titre
    'triomphe': 'ART-0083',      # Andreani d'après Mantegna, Triomphe de César, feuille 9 : César sur son char (couleurs)
    'buste': 'ART-0035',         # Ferrucci, buste de Jules César (Met) : écran titre
    # la République
    'fresque': 'ART-0074',       # fresque de Boscoreale, vers 50-40 av. J.-C. (Met) : une famille aristocratique
    'rome': 'MAP-0007',          # carte : Rome vers 100 av. J.-C. ; provinces de César ; Gaule
    'terres': 'MAP-0001',        # Natural Earth (fond des cartes)
    'senateurs': 'ART-0098',     # atelier de Mantegna, les sénateurs (Triomphe de César)
    'marius': 'ART-0091',        # Fabre, Marius à Minturnes : la violence des luttes entre factions
    # le triumvirat
    'relief': 'ART-0036',        # Mino da Fiesole, Jules César (relief en marbre, Met)
    'pompee': 'ART-0093',        # Pompée le Grand (Ny Carlsberg Glyptotek)
    'crassus': 'ART-0092',       # portrait présumé de Crassus (Louvre)
    # la Gaule et Alésia
    'gaulois': 'ART-0055',       # Chassériau, scène de la guerre des Gaules
    'royer': 'ART-0094',         # Royer, Vercingétorix devant César (1899)
    'trophees': 'ART-0084',      # atelier de Mantegna, soldats portant des trophées
    'captifs': 'ART-0081',       # Andreani d'après Mantegna, cortège d'hommes, de femmes et d'enfants (captifs)
    # le Rubicon et la guerre civile
    'forum': 'ART-0072',         # d'après Claude Lorrain, le Forum romain (Campo Vaccino)
    'denier_pompee': 'ART-0051', # denier à l'effigie de Pompée le Grand
    'senat': 'ART-0046',         # atelier de Taddeo Zuccaro, César s'adressant aux sénateurs
    'rubicon': 'ART-0096',       # Boulanger, Jules César arrivé au Rubicon
    'guerre': 'ART-0053',        # tapisserie, César défait les troupes de Pompée
    'pharsale': 'ART-0052',      # cassone, la bataille de Pharsale et la mort de Pompée
    'cleopatre': 'ART-0169',     # Cléopâtre VII, portrait en marbre, vers 40-30 av. J.-C. (Altes Museum, Berlin) — 13/12/2026, remplace la tapisserie ART-0059
    # le pouvoir
    'yvon': 'ART-0097',          # Yvon, César (triomphe) : le maître de Rome
    'legion': 'ART-0108',        # Dente, une légion romaine : les anciens soldats
    'calendrier': 'ART-0168',    # gravure (fin XVIe s.) d'un calendrier romain antique postérieur à la réforme julienne (Met) — 13/12/2026
    'bolswert': 'ART-0043',      # Bolswert, Jules César dictateur perpétuel
    'denier': 'ART-0040',        # denier CAESAR DICT PERPETVO, 44 av. J.-C.
    # les ides de mars et Auguste
    'camuccini': 'ART-0060',     # Camuccini, l'assassinat de Jules César (dessin)
    'brutus': 'ART-0050',        # denier de Marcus Junius Brutus
    'gerome': 'ART-0095',        # Gérôme, La Mort de César
    'actium': 'ART-0068',        # tapisserie, la bataille d'Actium
    'octave': 'ART-0042',        # monnaie d'Octavien et du divin Jules
    'auguste': 'ART-0064',       # portrait de l'empereur Auguste (Met)
}
# Partie utile des images (u0, v0, u1, v1) : marges de papier, cadres, bordures de tapisserie hors champ (charte § 10)
ZONES = {
    'legion': (0.01, 0.05, 0.99, 0.94),
    'triomphe': (0.02, 0.02, 0.985, 0.94),
    'fresque': (0.04, 0.10, 0.96, 0.97),
    'senateurs': (0.01, 0.01, 0.99, 0.985),
    'trophees': (0.0, 0.20, 0.895, 0.975),
    'captifs': (0.02, 0.08, 0.98, 0.935),
    'forum': (0.01, 0.01, 0.99, 0.92),
    'royer': (0.07, 0.105, 0.93, 0.76),
    'guerre': (0.06, 0.10, 0.94, 0.90),
    'rubicon': (0.0, 0.0, 1.0, 0.97),
}
OVALES = {}
