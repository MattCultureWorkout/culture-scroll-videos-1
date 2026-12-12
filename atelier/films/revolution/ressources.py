"""La Révolution française : clé du plan → identifiant du registre (refonte DA, 12/12/2026). Toutes VÉRIFIÉ ;
bases juridiques dans le registre (Rijksmuseum : auteurs décédés depuis plus de 70 ans ou présomption ≤ 1850 ;
Met et Paris Musées : CC0 ; reproductions fidèles d'œuvres en 2D du domaine public : Letourneur, Olympe de Gouges).
Non retenues : ressources de l’ancienne version trop peu définies (ART-0029, ART-0030, ART-0011, ILL-0034)."""
IMG = {
    # ouverture
    'versailles': 'ILL-0094',    # Couché, château de Versailles (Rijksmuseum)
    'inhumation': 'DOC-0001',    # rapport sur l'inhumation de « Louis Capet », 1793
    'bonaparte': 'ART-0028',     # David, Bonaparte (inachevé)
    'juin92': 'ILL-0095',        # Couché d'après Berthault, Journée du 20 juin 1792 (Rijksmuseum)
    'thevenin': 'ART-0164',      # Thévenin, Prise de la Bastille, 1790 (Met, CC0) : écran titre
    # l'Ancien Régime et la crise
    'louis16_sacre': 'ART-0116', # Callet, Louis XVI en grand costume royal
    'ordres': 'ILL-0128',        # caricature des trois ordres, 1789 (Carnavalet, CC0)
    'washington': 'ILL-0096',    # Le Mire d'après Le Paon, George Washington (Rijksmuseum)
    'boulanger': 'ILL-0123',     # Halbou d'après Coquelet, Le galant Boulanger (Rijksmuseum)
    'montesquieu': 'ILL-0097',   # Alix d'après Garnerey (Rijksmuseum)
    'voltaire': 'ILL-0098',      # Folkema (Rijksmuseum)
    'rousseau': 'ILL-0099',      # Alix d'après Garnerey (Rijksmuseum)
    'independance': 'ILL-0124',  # Durand d'après Trumbull, Déclaration d'indépendance (Met, CC0)
    # 1789
    'etats': 'ILL-0100',         # Helman d'après Monnet, ouverture des États généraux
    'paume': 'ILL-0101',         # Helman d'après Monnet, serment du Jeu de paume
    'alerte': 'ILL-0107',        # Berthault d'après Prieur, alerte de la nuit (juillet 1789)
    'bastille': 'ART-0117',      # Prise de la Bastille
    'campagnes': 'ILL-0129',     # Maillart, insurrection paysanne, août 1789 (Carnavalet, CC0)
    'aout4': 'ILL-0102',         # Helman d'après Monnet, nuit du 4 août
    'declaration': 'ART-0166',   # Le Barbier (attribué à), Déclaration des droits de l'homme (Carnavalet, CC0)
    'femmes': 'ILL-0125',        # Caresme, la bravoure des femmes parisiennes, 5 octobre 1789 (Met, CC0)
    'roiparis': 'ILL-0108',      # Berthault d'après Prieur, le roi arrivant à Paris, 6 octobre 1789
    'louis16': 'ART-0163',       # atelier de Duplessis, Louis XVI (Rijksmuseum)
    # 1791-1793
    'varennes': 'ILL-0109',      # Berthault d'après Prieur, arrestation à Varennes
    'retour': 'ILL-0110',        # Berthault d'après Prieur, retour de Varennes
    'constitution': 'ILL-0111',  # Couché d'après Moreau le Jeune, le roi acceptant la Constitution
    'europe': 'MAP-0006',        # frontières de 1792 d'après Cliopatria (CC BY 4.0, mention à l'écran)
    'terres': 'MAP-0001',        # Natural Earth
    'dixaout': 'ART-0118',       # la journée du 10 août 1792
    'liberte': 'ILL-0126',       # Citoyenne de Monchy, La Liberté (Met, CC0)
    'mortroi': 'ILL-0103',       # Helman d'après Monnet, mort de Louis XVI
    'marie': 'ART-0026',         # Marie-Antoinette au Temple
    'vendee': 'ILL-0112',        # Portman, le maréchal-ferrant de la Vendée
    'assignat': 'DOC-0018',      # assignat de 5 livres, 1791 (Rijksmuseum)
    # la Terreur, Thermidor, le Directoire
    'arrete': 'DOC-0003',        # arrêté du Comité de salut public
    'prison': 'ART-0165',        # Hubert Robert, visiteurs quittant une prison (Met, CC0)
    'robespierre': 'ILL-0113',   # Portman, Robespierre (Rijksmuseum)
    'danton': 'ILL-0114',        # Claessens, Danton (Rijksmuseum)
    'arrestrob': 'ILL-0117',     # Couché d'après Berthault, arrestation de Robespierre
    'thermidor': 'ILL-0104',     # Helman, le IX thermidor an II
    'barras': 'ILL-0118', 'carnot': 'ILL-0119', 'reubell': 'ILL-0115', 'revelliere': 'ILL-0120', 'letourneur': 'ILL-0130',
    'deuxconseils': 'ILL-0131',  # Lesueur, costumes des membres des deux Conseils, an IV (Carnavalet, CC0) ; remplace ILL-0121
    'eventail': 'DOC-0019',      # éventail aux assignats (Met, CC0)
    # Bonaparte, héritage, limites
    'arcole': 'ART-0001',        # Gros, Bonaparte au pont d'Arcole
    'brumaire': 'ILL-0105',      # Helman, journée de Saint-Cloud, 18 brumaire
    'departements': 'DOC-0005',  # la France en départements, 1790
    'federation': 'ILL-0106',    # Helman, Fédération générale au Champ-de-Mars, 1790
    'olympe': 'ART-0167',        # Kucharski (attribué à), Olympe de Gouges
    'toussaint': 'ILL-0127',     # Desrais, Toussaint Louverture (Met, CC0)
    'consul': 'ILL-0122',        # Belliard, Bonaparte Premier consul
    'batave': 'ILL-0116',        # Claessens, les droits de l'homme proclamés à La Haye, 1795
}

# Partie utile des images plein écran (règle du 12/12/2026 : les limites du document restent hors champ du début à
# la fin de chaque mouvement). Par défaut : charte.zone_utile() (marges de papier claires). Réglées à la main, sur
# grille, quand l'image a un cadre gravé, un filet de cuvette, une légende ou une marge que la détection ne voit pas.
ZONES = {
    'juin92': (0.21, 0.18, 0.84, 0.92), 'arrestrob': (0.17, 0.30, 0.89, 0.94), 'ordres': (0.09, 0.08, 0.92, 0.90),
    'boulanger': (0.11, 0.04, 0.94, 0.73), 'independance': (0.06, 0.08, 0.94, 0.83), 'vendee': (0.02, 0.01, 0.98, 0.74),
    'toussaint': (0.05, 0.05, 0.97, 0.93), 'thevenin': (0.05, 0.06, 0.95, 0.87), 'arcole': (0.02, 0.02, 0.98, 0.955),
    'prison': (0.155, 0.12, 0.855, 0.86),
}
# Médaillons ovales ou ronds : (centre u, centre v, demi-axe horizontal, demi-axe vertical), en fractions de l'image.
# La zone utile devient le plus grand rectangle 9:16 inscrit dans l'ovale, centré sur le sujet du plan (le visage).
OVALES = {
    'robespierre': (0.50, 0.415, 0.40, 0.265), 'danton': (0.505, 0.41, 0.405, 0.30), 'voltaire': (0.50, 0.42, 0.42, 0.375),
    'rousseau': (0.50, 0.53, 0.50, 0.48), 'montesquieu': (0.53, 0.56, 0.455, 0.53), 'louis16': (0.50, 0.53, 0.49, 0.52),
    'campagnes': (0.50, 0.47, 0.455, 0.42), 'femmes': (0.50, 0.47, 0.45, 0.37),
}
