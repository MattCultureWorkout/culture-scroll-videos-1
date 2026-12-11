"""Albert Camus : clé du plan → identifiant du registre (planche V2 validée le 11/12/2026, avec corrections).
Amphore (ART-0157) et Tipasa (PHO-0125) : employées seulement si VÉRIFIÉ (notice Commons archivée) ; sinon film.py
prend automatiquement les remplacements VÉRIFIÉ (REMPLACE)."""
IMG = {
    'stuck': 'ART-0156',      # Franz von Stuck, Sisyphe, 1920
    'vase': 'ART-0157',       # amphore de la Nekyia, Munich 1494 (Bibi Saint-Pol, domaine public)
    'met': 'ART-0155',        # Sisyphe et Tantale, plume, Italie, XVIe s. (Met, CC0) — remplacement de l'amphore
    'tipasa': 'PHO-0125',     # Tipasa, YACINE K, 2015 (CC BY 2.0)
    'presse': 'PHO-0123',     # Camus, réception de presse, Stockholm, 9/12/1957 (Ehnemark, CC BY, dérogation)
    'nobel': 'PHO-0122',      # Camus au banquet du Nobel, Stockholm, 10/12/1957 (Ehnemark, CC BY, dérogation)
    'camus': 'PHO-0108',      # Camus à Uppsala, déc. 1957 (CC0)
    'pupitre': 'PHO-0109',    # Camus au pupitre, Uppsala (CC0)
    'alger': 'PHO-0126',      # Neurdein, Alger vu de la Casbah, vers 1880-1900 (Rijksmuseum)
    'port': 'PHO-0127',       # Neurdein, le port d'Alger, vers 1880-1900 (Rijksmuseum)
    'classe': 'PHO-0128', 'lecture': 'PHO-0129', 'cafe': 'PHO-0130', 'cigarette': 'PHO-0131',
    'tram': 'PHO-0112', 'gare': 'PHO-0113', 'bureau': 'PHO-0111', 'rotative': 'PHO-0114',
    'infirmieres': 'PHO-0115', 'chirurgie': 'PHO-0116',
    'oran': 'PHO-0124',       # Oran, boulevard Séguin, carte ND Phot., début du XXe s.
    # V3 (reprises de l'éditeur du 11/12/2026, Guidelines V1.15)
    'recteur': 'PHO-0110',    # Camus salué par le recteur, Uppsala (CC0) — visage de Camus inédit dans le film
    'vanite': 'ART-0158',     # Pieter Claesz, Vanité, 1639 (domaine public), entière sur fond sombre
    'c_sisyphe': 'ILL-0079', 'c_etranger': 'ILL-0080', 'c_peste': 'ILL-0081',   # cartons éditoriaux originaux
    'algerie': 'ART-0159',    # Albert Lebourg, Paysage algérien, 1873 (AIC, domaine public)
    'mer': 'PHO-0133',        # Gustave Le Gray, La Méditerranée à Sète, 1857 (Met, CC0)
    'audience': 'PHO-0134', 'public': 'PHO-0135',   # tribunal de Bois-le-Duc, 1945 (Nationaal Archief, CC0) : évocation
    'brassard': 'DOC-0016',   # brassard FFI, 1944-1945 (Musée de la Libération de Paris, Paris Musées, CC0)
}
# V3 : une image, une séquence (Guidelines V1.15 § 8.2) ; non retenues : PHO-0117 (Marseille, supprimé), PHO-0132 (dactylographe,
# retirée par l'éditeur le 11/12/2026) ; EXCLU : PHO-0118 à PHO-0121.
