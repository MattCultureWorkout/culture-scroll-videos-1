"""Giuseppe Garibaldi : clé du plan → identifiant du registre (mise au format DA, 11/12/2026). Toutes VÉRIFIÉ ;
bases juridiques dans le registre (Rijksmuseum : auteurs décédés depuis plus de 70 ans ou présomption ≤ 1850 ;
Met : CC0). Non retenues au montage : PHO-0138 (Naples, Sommer : la carte animée suit l'expédition jusqu'à Naples)."""
IMG = {
    'koelman': 'ART-0160',     # Johan Philip Koelman, portrait de Garibaldi (dessin), Rijksmuseum
    'nice': 'PHO-0136',        # Neurdein, Nice, promenade du Midi et embouchure du Paillon (Rijksmuseum)
    'mazzini_j': 'ILL-0082',   # Giuseppe Mazzini jeune, estampe anonyme 1825-1850 (Rijksmuseum)
    'marseille': 'PHO-0137',   # Neurdein Frères, le port et la Major à Marseille (Rijksmuseum)
    'rio': 'ILL-0083',         # Vue du port de Rio de Janeiro, Vinkeles (Rijksmuseum)
    'montevideo': 'ART-0162',  # Conrad Martens, approche de Montevideo, 1832 (Met, CC0)
    'farcy': 'ILL-0084',       # Farcy, Garibaldi, lithographie, 1849 (Rijksmuseum)
    'bayot': 'ILL-0085',       # Bayot, le général Garibaldi, lithographie, 1859 (Rijksmuseum)
    'mazzini': 'ILL-0086',     # « MAZZINI. », estampe anonyme (Rijksmuseum)
    'cavour': 'ILL-0087',      # Weger, Cavour, gravure d'après une photographie anonyme (Rijksmuseum)
    'vem': 'ILL-0088',         # Lafosse, Victor-Emmanuel II, 1859 (Rijksmuseum)
    'combattant': 'ILL-0089',  # Weger, Garibaldi, gravure (Rijksmuseum)
    'chemise': 'ILL-0091',     # Allen & Ginter, Garibaldi en chemise rouge, 1888 (Met, CC0) ; marque hors cadre
    'teano': 'ILL-0090',       # Lafosse, Victor-Emmanuel II en pied (Rijksmuseum)
    'nice1860': 'PHO-0139',    # Gilletta, la promenade des Anglais à Nice (Rijksmuseum)
    'n3': 'PHO-0140',          # Aguado, Napoléon III, 1860 (Met, CC0)
    'prusse': 'ILL-0092',      # « Les dernières cartouches », Salon de 1873, d'après de Neuville (Met, CC0)
    'caprera': 'ART-0161',     # Storm van 's-Gravesande, Caprera au clair de lune, eau-forte (Rijksmuseum)
    'monument': 'ILL-0093',    # carte Duke : le monument de Washington Square, New York (Met, CC0) ; marque hors cadre
    'llorens': 'DOC-0017',     # Historia del general José Garibaldi, Barcelone, 1862 (Met, CC0)
    'italie': 'MAP-0005',      # États italiens 1849-1871 (contrôlés polygone par polygone)
    'terres': 'MAP-0001',      # Natural Earth
}

# Partie utile des images plein écran (règle du 12/12/2026, appliquée à Garibaldi le 13/12/2026 : les limites du
# document restent hors champ du début à la fin de chaque mouvement). Par défaut : charte.zone_utile() (marges de
# papier claires). Réglées à la main quand l'image a une légende gravée ou un cadre que la détection ne voit pas.
ZONES = {
    'prusse': (0.03, 0.02, 0.975, 0.905),   # légende gravée « Salon de 1873 — Les dernières cartouches » exclue
    'teano': (0.218, 0.065, 0.709, 0.811),  # papier sous la figure en pied (lithographie en vignette) exclu
    'n3': (0.044, 0.051, 0.962, 0.972),     # arrondi du carton photographique (haut) exclu
    'farcy': (0.198, 0.241, 0.837, 0.885),  # portrait en vignette : papier hors champ, sommet du crâne à peine rogné
    'vem': (0.197, 0.075, 0.821, 0.919),  # portrait en vignette : papier hors champ, sommet du crâne à peine rogné
    'combattant': (0.127, 0.161, 0.886, 0.842),  # portrait en vignette : papier hors champ, sommet du crâne à peine rogné
    'cavour': (0.184, 0.193, 0.803, 0.864),  # portrait en vignette : papier hors champ, sommet du crâne à peine rogné
}
