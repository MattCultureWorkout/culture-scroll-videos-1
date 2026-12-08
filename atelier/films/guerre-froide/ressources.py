"""La guerre froide : clé du plan → identifiant du registre (toutes VÉRIFIÉ, 08/12/2026)."""
IMG = {
    'eisenhower_khrouchtchev': 'PHO-0061',   # Trikosko (U.S. News & World Report), Washington 1959
    'berlin_signe': 'PHO-0062',              # Frissell, Berlin-Ouest, octobre 1961
    'brandebourg': 'PHO-0063',               # Frissell, porte de Brandebourg, 1961 (restitution noir et blanc)
    'kennedy_mercury': 'PHO-0065',           # NASA, février 1962
    'apollo11_lancement': 'PHO-0066',        # NASA, 16 juillet 1969
    'armstrong_module': 'PHO-0067',          # NASA (photographie d'Aldrin)
    'aldrin_lune': 'PHO-0068',               # NASA : Edwin Aldrin (jamais présenté comme Armstrong)
    'aldrin_drapeau': 'PHO-0069',            # NASA
    'apollo_soyouz': 'PHO-0070',             # NASA, 17 juillet 1975
    'gorbatchev_1990': 'PHO-0071',           # Jenkins (CQ Roll Call), Washington 31 mai 1990
    'mur_1990': 'PHO-0072',                  # Zukowsky, février 1990
    'expose_cuba': 'PHO-0073',               # Leffler (U.S. News), exposé de 1963, vue aérienne du 14/10/1962
    'manifestants_1959': 'PHO-0074',         # O'Halloran (U.S. News), New York 1959
    'nixon_khrouchtchev': 'PHO-0075',        # O'Halloran (U.S. News), Moscou 1959
    'exposition_moscou': 'PHO-0076',         # O'Halloran (U.S. News), Moscou 1959
    'blesses_vietnam': 'PHO-0077',           # Leffler (U.S. News), 1968
    'manif_vietnam': 'PHO-0078',             # Leffler (U.S. News), 1967
    'armstrong_portrait': 'PHO-0079',        # NASA, portrait officiel 1969
    'valtman_cuba': 'ILL-0052',              # caricature d'époque (1962)
    'valtman_gorbatchev': 'ILL-0053',        # caricature d'époque (1991)
    'valtman_jeux': 'ILL-0054',              # caricature d'époque (1980)
    # V2 (retour de l'éditeur du 08/12/2026, soir)
    'place_rouge': 'PHO-0080',               # Anefo (Nationaal Archief), CC0, vers 1960, non daté
    'echecs_1964': 'PHO-0081',               # Broers / Anefo, CC0, Spassky (URSS) – Benkő (États-Unis), 1964
    'churchill_1946': 'PHO-0082',            # Raucamp / Anefo, CC0, Amsterdam 10 mai 1946
    'coree_position': 'PHO-0083',            # NIMH, CC0, guerre de Corée
    'coree_patrouille': 'PHO-0084',          # NIMH, CC0, guerre de Corée
    'gorbatchev_tallinn': 'PHO-0085',        # Järvamaa Muuseum, CC0, 1987
    'file_attente_1990': 'PHO-0086',         # Enno Kapstas, Virumaa Muuseumid, CC BY 4.0, 1990
    # PHO-0087 à 0089 (repronégatifs Anefo) : EXCLU, refus de l'éditeur du 08/12/2026
    'chaine_balte': 'PHO-0090',              # Eesti Rahva Muuseum, CC BY 4.0, 23 août 1989
    'gagarine_helsinki': 'PHO-0091',         # Hufvudstadsbladet / Museovirasto, CC BY 4.0, Helsinki 30 juin 1961
    'titan_silo': 'PHO-0092',                # Stephen Cobb, CC0, 2018 : objet de musée (Titan Missile Museum)
    'mur_1dec89': 'PHO-0093',                # Aad van der Drift, CC BY 2.0, 1er décembre 1989
    'mur_28dec89': 'PHO-0094',               # Aad van der Drift, CC BY 2.0, 28 décembre 1989
    # V3 (retouches de l'éditeur du 08/12/2026, nuit)
    'drapeau_us': 'PHO-0095',                # NASA (KSC-02pd0205), 2002, recadré sur le seul drapeau
    # V4 (crise de Cuba en archives ; droits commerciaux vérifiés le 08/12/2026) — brouillon en attente de validation
    'kennedy_1962': 'PHO-0096',              # Leffler (U.S. News), Maison-Blanche, 24 octobre 1962
    'mcnamara_1962': 'PHO-0097',             # Trikosko (U.S. News), conférence de presse sur Cuba, 23 octobre 1962
    'salinger_1962': 'PHO-0098',             # Leffler (U.S. News), conférence de presse sur Cuba, 25 octobre 1962
    'manif_paix_1962': 'PHO-0099',           # Stanziola (NYWT&S, photo de la rédaction), New York, 1962
    'jupiter_1957': 'PHO-0100',              # NASA / ABMA, 16 janvier 1957 : type de missile, jamais présenté comme en Turquie
    'terres': 'MAP-0001', 'pays': 'MAP-0003', 'blocs': 'MAP-0009',
}
# Bordures de film (négatifs, tirages) retirées en mémoire, sans modifier le fichier du registre (fractions de l'image)
RECADRAGE = {
    'berlin_signe': (0.045, 0.03, 0.955, 0.975), 'brandebourg': (0.11, 0.09, 0.86, 0.925),
    'expose_cuba': (0.0, 0.0, 1.0, 1.0), 'gorbatchev_1990': (0.02, 0.025, 0.985, 0.955),
    'manifestants_1959': (0.02, 0.02, 0.985, 0.97), 'nixon_khrouchtchev': (0.01, 0.02, 0.99, 0.97),
    'exposition_moscou': (0.02, 0.03, 0.975, 0.94), 'blesses_vietnam': (0.0, 0.0, 1.0, 0.985),
    'manif_vietnam': (0.0, 0.0, 0.99, 0.985), 'mur_1990': (0.0, 0.0, 1.0, 1.0),
    'place_rouge': (0.0, 0.0, 1.0, 1.0),
    'drapeau_us': (0.075, 0.0, 0.541, 0.52),   # 9:16 sur le drapeau ; la personne de la photo d'origine reste hors cadre
    # V4 (brouillon) : bords de négatif et de tirage retirés
    'kennedy_1962': (0.035, 0.015, 0.97, 0.985), 'mcnamara_1962': (0.02, 0.05, 0.975, 0.95),
    'salinger_1962': (0.01, 0.04, 0.99, 0.93), 'manif_paix_1962': (0.055, 0.05, 0.935, 0.94),
}
NOIR_ET_BLANC = {'brandebourg'}   # copie couleur à dominante violette d'un original noir et blanc : restitution
