"""Iconographie de Napoléon (refonte 2026-12) : clé du plan → ressource.

Chaque entrée : identifiant du registre (fichier récupéré et contrôlé) ou fiche d'une ressource IDENTIFIÉE mais pas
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
    # --------------------------------------------------------------- identifiées, fichier non récupéré
    'callet': C('Antoine-François Callet - Louis XVI, roi de France et de Navarre (1754-1793), revêtu du grand costume royal en 1779 - Google Art Project.jpg', 'Antoine-François Callet', 'domaine public', (3592, 5062)),
    'bastille': C('Prise de la Bastille le 14 juillet 1789. Vue du côté de la porte au double pont-levis, entre la tour de la Bazinières et, D.1544.jpg', 'Jean-Pierre Houël (musée Carnavalet, Paris Musées)', 'CC0', (5730, 4420)),
    'tuileries': C('Jacques Bertaux - La Journée du 10 août (1792).jpg', 'Jacques Bertaux', 'domaine public', (2056, 1416)),
    'pyramides': C('La Bataille des Pyramides Watteau François Louis Joseph.JPG', 'François-Louis-Joseph Watteau (photo Chatsam)', 'CC BY-SA 3.0 (photo) — à examiner', (3608, 2728)),
    'brumaire': C('Bouchot - Le general Bonaparte au Conseil des Cinq-Cents.jpg', 'François Bouchot', 'domaine public', (1833, 1953)),
    'consul': C('Napoléon Bonaparte premier consul - Ingres.jpg', 'Jean-Auguste-Dominique Ingres', 'domaine public', (3271, 4833)),
    'sacre': C('Jacques-Louis David - The Coronation of Napoleon (1805-1807).jpg', 'Jacques-Louis David', 'domaine public', (6000, 3773)),
    'trone': C('Ingres, Napoleon on his Imperial throne.jpg', 'Jean-Auguste-Dominique Ingres', 'domaine public', (2047, 3364)),
    'stbernard': C('Napoleon at the Great St. Bernard - Jacques-Louis David - Google Cultural Institute.jpg', 'Jacques-Louis David', 'domaine public', (4897, 5850)),
    'austerlitz': C("La bataille d'Austerlitz. 2 decembre 1805 (François Gérard).jpg", 'François Gérard', 'domaine public', (4000, 1983)),
    'cabinet': C('Jacques-Louis David - The Emperor Napoleon in His Study at the Tuileries - Google Art Project.jpg', 'Jacques-Louis David', 'domaine public', (3079, 5135)),
    'code': C('Code civil des Français.jpg', 'Imprimerie de la République (1804)', 'domaine public', (1061, 1400)),
    'banque': C('Hôtel de Toulouse, Banque de France, Paris 18 September 2016.jpg', 'Guilhem Vellut', 'CC BY 2.0', (3648, 5472)),
    'eylau': C('Antoine-Jean Gros - Napoleon on the Battlefield of Eylau - Google Art Project.jpg', 'Antoine-Jean Gros', 'domaine public', (7621, 5455)),
    'esclavage': C("Décret-loi autorisant la traite et l'esclavage dans les colonies restituées par le traité d’Amiens- Archives nationales- A-1055 page 1.jpg", 'Archives nationales (acte de 1802)', 'acte officiel ancien — licence de la photo à relever', (2362, 3557)),
    'borodino': C('Painting by Albrecht Adam depicting the Battle of Borodino on September 7, 1812.jpg', 'Albrecht Adam', 'CC0', (6918, 4321)),
    'campagne1814': C("La Campagne de France (Meissonier) (Musée d'Orsay)-WUS-07537.jpg", 'Ernest Meissonier', 'CC0', (4408, 3464)),
    'fontainebleau': C('Napoleon at Fontainebleau, 31 March 1814 (by Hippolyte Paul Delaroche).jpg', 'Paul Delaroche', 'domaine public', (1690, 2250)),
    'elbe': C('Napoleon-Elbe.jpg', 'Ambroise-Louis Garneray', 'domaine public', (1956, 1366)),
    'cent_jours': C("Retour de Napoleon d' Isle d'Elbe, by Charles de Steuben.jpg", 'Charles de Steuben', 'domaine public', (1574, 1177)),
    'waterloo': C('Clément-Auguste Andrieux - La bataille de Waterloo. 18 juin 1815.jpg', 'Clément-Auguste Andrieux', 'domaine public (titre exact à confirmer)', (0, 0)),
    'mort': C('Carl von Steuben - Mort de Napoléon - Arenenberg.jpg', 'Charles de Steuben', 'domaine public', (3529, 2534)),
    'tombeau': C('Paris - Dôme des Invalides - Tombeau de Napoléon - 001.jpg', 'Thesupermat', 'CC BY-SA 3.0 — à examiner', (4752, 3168)),
    'dome': C('Dome des Invalides 20200301.jpg', 'Daniel Kraft', 'CC BY-SA 3.0 — à examiner', (3456, 3456)),
    'lycee': C('Lycée Henri IV.JPG', 'Martin Greslou', 'CC BY-SA 3.0 — à examiner', (4592, 3056)),
}
# Cent-Jours : qualité à juger après cadrage vertical une fois le fichier récupéré (décision de l'éditeur du 07/12).
# Waterloo : candidats Andrieux puis Steuben (« Steuben - Bataille de Waterloo.jpg », clé waterloo_b du script Mac) ;
# au Met, seulement un lavis de Bellangé (334433, 599 px en ligne), trop faible.
REPLI = {'sacre': 'Louis-Léopold Boilly, Le Public regardant « Le Sacre » de David au Louvre (1810), Met, CC0, 1955 × 1456'}

# Cadrages (clé, centre début, zoom début, centre fin, zoom fin) des plans définis par CADRE dans plans.py
CADRE = {
    'lieutenant': ('general', (0.50, 0.36), 1.25, (0.50, 0.34), 1.35),
    'pyramides': ('pyramides', (0.35, 0.5), 1.0, (0.60, 0.5), 1.0),
    'brumaire': ('brumaire', (0.50, 0.45), 1.0, (0.50, 0.43), 1.08),
    'code': ('code', (0.50, 0.40), 1.0, (0.50, 0.38), 1.08),
    'institutions': ('banque', (0.50, 0.45), 1.0, (0.50, 0.43), 1.08),
    'controverse': ('controverse', (0.30, 0.52), 1.0, (0.70, 0.52), 1.0),   # de Pitt à Bonaparte
    'esclavage': ('esclavage', (0.50, 0.30), 1.0, (0.50, 0.28), 1.10),
    'retraite': ('borodino', (0.35, 0.5), 1.0, (0.60, 0.5), 1.0),
    'campagne1814': ('campagne1814', (0.40, 0.5), 1.0, (0.58, 0.5), 1.0),
    'abdication': ('fontainebleau', (0.50, 0.45), 1.0, (0.50, 0.42), 1.10),
    'retour_elbe': ('elbe', (0.35, 0.5), 1.0, (0.60, 0.5), 1.0),
    'cent_jours': ('cent_jours', (0.5, 0.5), 1.0),
    'waterloo': ('waterloo', (0.5, 0.5), 1.0),
    'mort': ('mort', (0.40, 0.5), 1.0, (0.58, 0.5), 1.0),
    'tombeau': ('tombeau', (0.50, 0.5), 1.0, (0.50, 0.5), 1.08),
    'institutions_auj': ('lycee', (0.40, 0.5), 1.0, (0.60, 0.5), 1.0),
}
