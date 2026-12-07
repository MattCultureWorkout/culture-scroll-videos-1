"""Iconographie de Napoléon (refonte 2026-12) : clé du plan → ressource.

Chaque entrée : identifiant du registre (fichier récupéré et contrôlé), ou fiche d'une ressource IDENTIFIÉE mais pas
encore récupérée (dictionnaire : titre exact Commons, auteur, licence relevée, résolution d'origine). Une ressource
identifiée n'est PAS disponible : film.py la remplace par un carton gris « À FOURNIR » tant que le fichier n'est pas
inscrit au registre (biblio.py) et VÉRIFIÉ. Recherche du 07/12/2026 : Wikimedia Commons a répondu 429 (fichiers puis
API) ; voir SUIVI.md § 22 et ATELIER.md « Approvisionnement iconographique ».
"""

def C(titre, auteur, licence, taille, source='Wikimedia Commons'):
    return dict(titre=titre, auteur=auteur, licence=licence, taille=taille, source=source)

IMG = {
    # --------------------------------------------------------------- disponibles (registre)
    'gros': 'ART-0111', 'gerard': 'ART-0112', 'friedland': 'ART-0113', 'arc': 'PHO-0045',
    'europe1812': 'MAP-0008', 'terres': 'MAP-0001', 'pays': 'MAP-0003',
    'general': 'ART-0114',            # Met, CC0 ; À VÉRIFIER (anonymat à établir), voir SUIVI § 22
    'controverse': 'ART-0115',        # Gillray, The Plumb-Pudding in Danger (1805), Met, VÉRIFIÉ
    # --------------------------------------------------------------- récupérées le 07/12/2026 (script Mac de l'éditeur)
    'callet': 'ART-0116',
    'bastille': 'ART-0117',
    'tuileries': 'ART-0118',
    'pyramides': 'ART-0119',   # CC BY-SA 3.0 : À VÉRIFIER, validation de l'éditeur requise
    'brumaire': 'ART-0120',
    'consul': 'ART-0121',
    'sacre': 'ART-0122',
    'trone': 'ART-0123',
    'stbernard': 'ART-0124',
    'austerlitz': 'ART-0125',
    'cabinet': 'ART-0126',
    'code': 'DOC-0006',
    'banque': 'PHO-0046',
    'eylau': 'ART-0127',
    'esclavage': 'DOC-0007',
    'borodino': 'ART-0128',
    'campagne1814': 'ART-0129',
    'fontainebleau': 'ART-0130',
    'elbe': 'ART-0131',
    'cent_jours': 'ART-0132',
    'mort': 'ART-0133',
    'tombeau': 'PHO-0047',   # CC BY-SA 3.0 : À VÉRIFIER, validation de l'éditeur requise
    'dome': 'PHO-0048',   # CC BY-SA 3.0 : À VÉRIFIER, validation de l'éditeur requise
    'lycee': 'PHO-0049',   # CC BY-SA 3.0 : À VÉRIFIER, validation de l'éditeur requise
    'waterloo': 'ART-0134',
}
# Banque (PHO-0046) : orientation EXIF corrigée. Waterloo (ART-0134) : Raffet, lithographie, version web 1263×883
# (versions haute définition du Cleveland Museum of Art momentanément indisponibles, HTTP 522).
REPLI = {'sacre': 'Louis-Léopold Boilly, Le Public regardant « Le Sacre » de David au Louvre (1810), Met, CC0, 1955 × 1456'}

# Cadrages (clé, centre début, zoom début, centre fin, zoom fin) des plans définis par CADRE dans plans.py
CADRE = {
    'lieutenant': ('general', (0.50, 0.43), 1.25, (0.50, 0.42), 1.35),   # sous la bande grise du haut
    'pyramides': ('pyramides', (0.35, 0.5), 1.0, (0.60, 0.5), 1.0),
    'brumaire': ('brumaire', (0.50, 0.45), 1.0, (0.50, 0.43), 1.08),
    'code': ('code', (0.50, 0.40), 1.0, (0.50, 0.38), 1.08),
    'institutions': ('banque', (0.50, 0.45), 1.0, (0.50, 0.43), 1.08),
    'controverse': ('controverse', (0.30, 0.52), 1.0, (0.70, 0.52), 1.0),   # de Pitt à Bonaparte
    'esclavage': ('esclavage', (0.50, 0.30), 1.0, (0.50, 0.28), 1.10),
    'retraite': ('borodino', (0.35, 0.5), 1.0, (0.60, 0.5), 1.0),
    'campagne1814': ('campagne1814', (0.40, 0.49), 2.2, (0.58, 0.49), 2.2),   # dans la toile, sans le cadre doré
    'abdication': ('fontainebleau', (0.50, 0.45), 1.0, (0.50, 0.42), 1.10),
    'retour_elbe': ('elbe', (0.35, 0.5), 1.0, (0.60, 0.5), 1.0),
    'cent_jours': ('cent_jours', (0.30, 0.5), 1.0, (0.62, 0.5), 1.0),
    'waterloo': ('waterloo', (0.25, 0.47), 1.32, (0.45, 0.47), 1.32),
    'mort': ('mort', (0.40, 0.5), 1.0, (0.58, 0.5), 1.0),
    'tombeau': ('tombeau', (0.50, 0.5), 1.0, (0.50, 0.5), 1.08),
    'institutions_auj': ('lycee', (0.40, 0.5), 1.0, (0.60, 0.5), 1.0),
}
