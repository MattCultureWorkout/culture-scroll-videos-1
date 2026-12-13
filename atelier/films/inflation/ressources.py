"""L'inflation : clé du plan → identifiant du registre (refonte DA Poulitos, 13/12/2026). Toutes VÉRIFIÉ (photographies
libres déjà retenues pour la V2 publiée le 06/12/2026 ; bases juridiques dans le registre). Une photographie, une
séquence (Guidelines V1.16 § 8.2) : chaque image n'apparaît qu'une fois, sauf le chariot de l'accroche, rappel narratif
déclaré (« Reprenons notre chariot de courses »). Non retenues : PHO-0025 (doublon des rayons vides), PHO-0030 (port de
nuit, doublon de Long Beach), PHO-0031 (moissonneuse, doublon du blé), PHO-0040 (grues : le chantier de bureaux suffit),
PHO-0023 (caisses : le chariot et ses 112,20 € portent la conclusion « les prix continuent d'augmenter »)."""
IMG = {
    'chariot': 'PHO-0014',     # client poussant son chariot dans un rayon (accroche ; rappel « notre chariot »)
    'sardines': 'PHO-0015',    # rayon de conserves, étiquettes de prix visibles (« les mêmes produits »)
    'port': 'PHO-0013',        # porte-conteneurs à quai, Rotterdam (« l'ensemble de l'économie » ; carton du titre)
    'panier': 'PHO-0016',      # panier de courses (l'ensemble de produits suivi par l'Insee)
    'asperges': 'PHO-0017',    # étal de marché, prix affichés (« l'évolution des prix » ; 5 %)
    'boulangers': 'PHO-0019',  # boulangers au travail (« coûts de production »)
    'four': 'PHO-0020',        # enfournement du pain (« la farine, le beurre et l'électricité »)
    'baguettes': 'PHO-0018',   # baguettes et étiquette de prix (« le prix de ses baguettes »)
    'croissants': 'PHO-0021',  # croissants dans le four (« et de ses croissants »)
    'foule': 'PHO-0024',       # files d'attente aux caisses (« beaucoup de consommateurs souhaitent acheter »)
    'vide': 'PHO-0026',        # rayons de fruits et légumes vides (« disponible en quantité limitée »)
    'restaurant': 'PHO-0027',  # clients attablés (« la consommation a redémarré »)
    'usine': 'PHO-0028',       # halle d'usine (« usines … au ralenti »)
    'conteneurs': 'PHO-0029',  # porte-conteneurs en chargement, Long Beach (« une offre insuffisante »)
    'gaz': 'PHO-0032',         # flamme d'un brûleur (« l'énergie »)
    'ble': 'PHO-0033',         # blé mûr et moissonneuse (« les matières premières »)
    'monnaie': 'PHO-0034',     # pièces, billet et tickets de caisse dans les mains (« acheter moins de choses »)
    'penombre': 'PHO-0035',    # rayon dans la pénombre (« perte de pouvoir d'achat »)
    'tiroir': 'PHO-0036',      # tiroir-caisse, billets en euros (« ton épargne », 1 000 €)
    'euro': 'PHO-0037',        # pièce de 2 € tenue entre les doigts (« la zone euro »)
    'bce': 'PHO-0039',         # siège de la BCE, Francfort (« la Banque centrale européenne »)
    'contrat': 'PHO-0043',     # contrat de prêt et stylo (« la somme que tu empruntes »)
    'logements': 'PHO-0041',   # immeubles de logements (« les ménages »)
    'chantier': 'PHO-0042',    # chantier d'immeuble de bureaux (« les entreprises … investissent »)
    'chariots': 'PHO-0012',    # chariots rangés, magasin vide, la nuit (« la demande ralentit »)
    'bce_soir': 'PHO-0038',    # siège de la BCE au coucher du soleil (« l'objectif de la BCE », 2 %)
    'marche': 'PHO-0022',      # baguettes sur un marché (« les prix baissent ? »)
}
# Partie utile des images plein écran (règle du 12/12/2026) : par défaut charte.zone_utile().
ZONES = {'vide': (0.0, 0.10, 1.0, 1.0)}   # rayons vides : bandeau lumineux du plafond exclu
