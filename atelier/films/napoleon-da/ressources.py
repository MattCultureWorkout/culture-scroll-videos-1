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
    'general': 'ART-0028',            # David, Bonaparte (inachevé, 1797-1798) ; remplace ART-0114 (EXCLU)
    'controverse': 'ART-0115',        # Gillray, The Plumb-Pudding in Danger (1805), Met, VÉRIFIÉ
    # --------------------------------------------------------------- récupérées le 07/12/2026 (script Mac de l'éditeur)
    'callet': 'ART-0116',
    'bastille': 'ART-0117',
    'tuileries': 'ART-0118',
    'pyramides': 'ART-0119',   # reproduction fidèle d'une œuvre du domaine public (VÉRIFIÉ le 07/12)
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
    'invalides': 'PHO-0050',  # Baldus, années 1850-1860 ; remplace PHO-0047/0048 (CC BY-SA, EXCLU)
    'waterloo': 'ART-0134',
}
# Banque (PHO-0046) : orientation EXIF corrigée. Waterloo (ART-0134) : Raffet, lithographie, version web 1263×883
# (versions haute définition du Cleveland Museum of Art momentanément indisponibles, HTTP 522).
REPLI = {'sacre': 'Louis-Léopold Boilly, Le Public regardant « Le Sacre » de David au Louvre (1810), Met, CC0, 1955 × 1456'}

# Cadrages (clé, centre début, zoom début, centre fin, zoom fin) des plans définis par CADRE dans plans.py
CADRE = {
    'lieutenant': ('general', (0.56, 0.40), 1.0, (0.56, 0.36), 1.10),
    'pyramides': ('pyramides', (0.35, 0.5), 1.0, (0.60, 0.5), 1.0),
    'brumaire': ('brumaire', (0.50, 0.45), 1.0, (0.50, 0.43), 1.08),
    # documents historiques (charte : Document) : page entière ou partie haute pleine largeur, jamais recadrés en peinture
    'code': dict(key='code', box=(96, 1010), foyer=(0.5, 0.12), z1=1.04),          # page entière ; étiquette dessous
    'institutions': ('banque', (0.50, 0.45), 1.0, (0.50, 0.43), 1.08),
    'controverse': ('controverse', (0.30, 0.52), 1.0, (0.70, 0.52), 1.0),   # de Pitt à Bonaparte
    'esclavage': dict(key='esclavage', crop=(0, 0, 1, 0.78), box=(96, 1080), fondu_bas=0.12,
                      foyer=(0.5, 0.40), z1=1.04),   # en-tête, proclamation, « Décret », art. 1 ; date dessous
    'retraite': ('borodino', (0.35, 0.5), 1.0, (0.60, 0.5), 1.0),
    'campagne1814': ('campagne1814', (0.40, 0.49), 2.2, (0.58, 0.49), 2.2),   # dans la toile, sans le cadre doré
    'abdication': ('fontainebleau', (0.50, 0.45), 1.0, (0.50, 0.42), 1.10),
    'retour_elbe': ('elbe', (0.35, 0.5), 1.0, (0.60, 0.5), 1.0),
    'cent_jours': ('cent_jours', (0.30, 0.5), 1.0, (0.62, 0.5), 1.0),
    'waterloo': ('waterloo', (0.25, 0.47), 1.32, (0.45, 0.47), 1.32),
    'mort': ('mort', (0.40, 0.5), 1.0, (0.58, 0.5), 1.0),
    'tombeau': ('invalides', (0.515, 0.44), 1.55, (0.515, 0.42), 1.65),   # dans le tirage, sans la page d'album
    'institutions_auj': dict(key='code', box=(110, 1290), foyer=(0.5, 0.15), z1=1.05),   # 2e emploi du Code civil (page entière)
}
