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
    'kennedy_1962': 'PHO-0087',              # À VÉRIFIER (repronégatif Anefo) : arbitrage de l'éditeur
    'khrouchtchev_1962': 'PHO-0088',         # À VÉRIFIER (repronégatif Anefo)
    'soekarno_khrouchtchev': 'PHO-0089',     # À VÉRIFIER (repronégatif Anefo)
    'chaine_balte': 'PHO-0090',              # Eesti Rahva Muuseum, CC BY 4.0, 23 août 1989
    'terres': 'MAP-0001', 'pays': 'MAP-0003', 'blocs': 'MAP-0009',
}
# Bordures de film (négatifs, tirages) retirées en mémoire, sans modifier le fichier du registre (fractions de l'image)
RECADRAGE = {
    'berlin_signe': (0.045, 0.03, 0.955, 0.975), 'brandebourg': (0.11, 0.09, 0.86, 0.925),
    'expose_cuba': (0.0, 0.0, 1.0, 1.0), 'gorbatchev_1990': (0.02, 0.025, 0.985, 0.955),
    'manifestants_1959': (0.02, 0.02, 0.985, 0.97), 'nixon_khrouchtchev': (0.01, 0.02, 0.99, 0.97),
    'exposition_moscou': (0.02, 0.03, 0.975, 0.94), 'blesses_vietnam': (0.0, 0.0, 1.0, 0.985),
    'manif_vietnam': (0.0, 0.0, 0.99, 0.985), 'mur_1990': (0.0, 0.0, 1.0, 1.0),
    'kennedy_1962': (0.255, 0.255, 0.765, 0.765), 'khrouchtchev_1962': (0.255, 0.225, 0.765, 0.785),
    'soekarno_khrouchtchev': (0.245, 0.315, 0.755, 0.775), 'place_rouge': (0.0, 0.0, 1.0, 1.0),
}
NOIR_ET_BLANC = {'brandebourg'}   # copie couleur à dominante violette d'un original noir et blanc : restitution
