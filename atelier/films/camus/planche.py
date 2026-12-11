"""Albert Camus — Face à l'absurde : planche de validation (méthode du 09/12/2026) : un écran 9:16 par plan, dans
l'ordre du récit, rendu avec la charte (Photo, ouverture, étiquette, fiche), la phrase de voix off sous l'image, la
ressource, son statut au registre et le facteur d'agrandissement (> 1 = image agrandie). Aucune synthèse vocale.
python3 planche.py <sortie.jpg>"""
import csv, os, sys, textwrap
sys.path.insert(0, '/home/claude/atelier/da'); sys.path.insert(0, '/home/claude/atelier')
from charte import *
from PIL import ImageDraw
import biblio

REG = {r['id']: r for r in csv.DictReader(open(biblio.REG))}
def chemin(i): return biblio.chemin_fichier(REG[i])

def photo(i, c, z, lab=None, sous=None, y0=1040, titre=None, c1=None, z1=None, noir=0.0):
    ph = Photo(chemin(i), c, z, c1, z1); fr = ph.frame(0.5)
    if titre:
        fr.alpha_composite(degrade_bas()); ouverture(fr, 10.0, 0.0, *titre)
    if lab: etiquette(fr, 5, 0, 99, lab, sous, y0=y0)
    if noir:
        fr = Image.blend(fr, Image.new('RGBA', fr.size, (0, 0, 0, 255)), noir)
    return fr, ph.b * max(ph.z0, ph.z1), REG[i]['statut']

def fiche_finale():
    return fiche(30, 0, 'Albert Camus', '1913 – 1960', 0.5, 0.8,
                 [('L’ABSURDE', 'Chercher un sens dans un monde', 'qui ne répond pas.', 1.0),
                  ('LA RÉVOLTE', 'En prendre conscience et vivre', 'pleinement malgré tout.', 1.5),
                  ('LA SOLIDARITÉ', 'Donner une valeur à ses actes', 'aux côtés des autres.', 2.0)],
                 frise=False, y_titre=130, y0=760, pas=300), None, 'composition'

SIS, CAM, CON, POI = 'ART-0155', 'PHO-0108', 'PHO-0109', 'PHO-0110'
BUR, TRAM, GARE, ROT, INF, CHIR, MARS, PROC = ('PHO-0111', 'PHO-0112', 'PHO-0113', 'PHO-0114', 'PHO-0115',
                                                'PHO-0116', 'PHO-0117', 'PHO-0118')
ALG, PORT, BAB = 'PHO-0119', 'PHO-0120', 'PHO-0121'

# (phrase de voix off, rendu, ressource et cadrage, point à arbitrer ?)
PLANS = [
 ('Dans la mythologie grecque, les dieux ont condamné un homme à pousser un énorme rocher jusqu’au sommet d’une montagne.',
  lambda: photo(SIS, (0.80, 0.24), 1.55, z1=1.7),
  'ART-0155 · Met, « Sisyphe et Tantale », plume, XVIe s. : détail de l’effort (épaule, rocher) ; zoom avant lent — ARBITRAGE C (von Stuck 1920 demandé, inaccessible)', True),
 ('Chaque fois qu’il approche du sommet, le rocher dévale la pente. Et l’homme doit recommencer.',
  lambda: photo(SIS, (0.76, 0.38), 1.2),
  'ART-0155 · même dessin, plan élargi sur Sisyphe ployé sous le rocher', False),
 ('Pour l’éternité. Cet homme s’appelle Sisyphe.',
  lambda: photo(SIS, (0.71, 0.50), 1.0, lab='Sisyphe', sous='dessin italien, XVIe siècle', y0=1500),
  'ART-0155 · révélation du dessin entier (Tantale en bas, non nommé)', False),
 ('Et pour l’un des plus grands écrivains français du XXe siècle, son histoire ressemble étrangement à la nôtre.',
  lambda: photo(CAM, (0.70, 0.45), 1.0, c1=(0.66, 0.45)),
  'PHO-0108 · Upplandsmuseet, Camus à Uppsala, déc. 1957 ; recadré sur Camus (le recteur hors champ) ; léger panoramique — ARBITRAGE D (1200 px)', True),
 ('Albert Camus. Face à l’absurde. [TITRE]',
  lambda: photo(CAM, (0.68, 0.40), 1.12, titre=('Albert Camus', 'Face à l’absurde')),
  'PHO-0108 · même photo, titre sous le visage (dégradé bas)', False),
 ('Albert Camus naît en 1913 en Algérie, alors française.',
  lambda: photo(ALG, (0.40, 0.50), 1.25, c1=(0.60, 0.50), lab='Alger', sous='photochrome, vers 1900'),
  'PHO-0119 · LOC, Photoglob, Alger vue de Mustapha, couleurs d’origine ; panoramique vers la mer — ARBITRAGE A (base « anonyme »)', True),
 ('Son père meurt pendant la Première Guerre mondiale. Sa mère fait des ménages.',
  lambda: photo(BAB, (0.30, 0.62), 1.6),
  'PHO-0121 · Alger, toits et maisons basses de Bab-el-Oued (jamais légendé Belcourt) — aucune image pour le père ni la mère', False),
 ('Il grandit dans un quartier populaire d’Alger, entre la pauvreté de son foyer et les plaisirs de la Méditerranée.',
  lambda: photo(BAB, (0.45, 0.50), 1.25, c1=(0.70, 0.50)),
  'PHO-0121 · même vue, panoramique des toits vers la baie', False),
 ('Grâce à son instituteur, qui convainc sa famille de le laisser poursuivre ses études, il entre au lycée, puis étudie la philosophie.',
  lambda: photo(PORT, (0.35, 0.55), 1.3),
  'PHO-0120 · Alger, le boulevard du front de mer et le port — ARBITRAGE E (lycée Bugeaud / Louis Germain introuvables)', True),
 ('Une question va traverser toute son œuvre.',
  lambda: photo(CON, (0.66, 0.35), 1.1),
  'PHO-0109 · Camus au pupitre, Uppsala, 1957 ; plan rapproché', False),
 ('Quel sens donner à notre existence, puisque nous savons qu’un jour, nous allons mourir ?',
  lambda: photo(ALG, (0.72, 0.30), 2.0),
  'PHO-0119 · la mer seule à l’horizon, au-delà de la ville', False),
 ('En 1942, il publie Le Mythe de Sisyphe.',
  lambda: photo(SIS, (0.70, 0.30), 1.3, lab='Le Mythe de Sisyphe', sous='1942', y0=1450),
  'ART-0155 · retour au dessin de Sisyphe ; surimpression titre et année (essai)', False),
 ('Se lever chaque matin, aller travailler,',
  lambda: photo(TRAM, (0.45, 0.45), 1.05),
  'PHO-0112 · Nationaal Archief (van de Poll, CC0), tramway sous la pluie, Amsterdam 1932', False),
 ('rentrer chez soi, se coucher.',
  lambda: photo(GARE, (0.45, 0.60), 1.1),
  'PHO-0113 · voyageurs sur un quai de gare, Édimbourg 1934 (CC0)', False),
 ('Recommencer le lendemain. Et ainsi de suite, pendant des années.',
  lambda: photo(BUR, (0.40, 0.50), 1.0, c1=(0.62, 0.50)),
  'PHO-0111 · employés à leurs machines à écrire, 1933 (CC0) ; panoramique le long des bureaux (montage rythmé)', False),
 ('Jusqu’au jour où une question surgit. À quoi bon ?',
  lambda: photo(BUR, (0.84, 0.38), 1.8),
  'PHO-0111 · même photo : rupture, plan fixe serré sur l’employé qui lève les yeux', False),
 ('L’être humain cherche des raisons à son existence.',
  lambda: photo(GARE, (0.62, 0.62), 1.6),
  'PHO-0113 · voyageurs du quai, plan rapproché', False),
 ('Le monde, lui, reste silencieux.',
  lambda: photo(MARS, (0.55, 0.62), 1.15),
  'PHO-0117 · Nationaal Archief (van de Poll, CC0), port de Marseille 1935, eau immobile (jamais légendé Alger)', False),
 ('C’est cette confrontation entre notre besoin de sens et le silence du monde que Camus appelle l’absurde.',
  lambda: photo(ALG, (0.78, 0.40), 1.6, lab='L’absurde', y0=1300),
  'PHO-0119 · la mer, en couleurs ; surimpression du mot-clé', False),
 ('La même année paraît son premier roman, L’Étranger. Sur une plage d’Algérie, un homme, Meursault, tue un Arabe.',
  lambda: photo(BAB, (0.80, 0.45), 1.6, lab='L’Étranger', sous='1942', y0=1450),
  'PHO-0121 · la côte d’Alger sous le soleil (pas une scène du roman) — aucune plage nette disponible', False),
 ('Au cours de son procès, les débats prennent une tournure inattendue.',
  lambda: photo(PROC, (0.44, 0.52), 1.55),
  'PHO-0118 · Nationaal Archief, salle d’audience, Paris 1949 (procès réel sans lien, jamais légendé) ; recadré dans le tirage — ARBITRAGE B (« Rechtenvrij »)', True),
 ('On lui reproche d’avoir bu du café au lait, fumé une cigarette et de ne pas avoir pleuré à la mort de sa mère.',
  lambda: photo(PROC, (0.55, 0.60), 1.8),
  'PHO-0118 · même photo, plan serré sur la barre et les robes', True),
 ('Meursault semble jugé autant pour son indifférence aux conventions sociales que pour le crime qu’il a commis.',
  lambda: photo(PROC, (0.40, 0.45), 2.0),
  'PHO-0118 · même photo, le public de la salle', True),
 ('Mais si la vie n’a pas de sens évident, comment faut-il vivre ?',
  lambda: photo(CAM, (0.67, 0.36), 1.3),
  'PHO-0108 · Camus, plan rapproché (visage dans le tiers haut, aucune surimpression)', False),
 ('Pendant la Seconde Guerre mondiale, Camus s’engage dans la Résistance et participe à la rédaction du journal clandestin Combat.',
  lambda: photo(ROT, (0.55, 0.45), 1.0, z1=1.1),
  'PHO-0114 · presse rotative, 1949 (CC0) ; zoom avant lent — aucun numéro de Combat ni photo de l’Occupation accessible', False),
 ('En 1947, il publie La Peste. Une épidémie frappe la ville d’Oran.',
  lambda: photo(MARS, (0.50, 0.45), 1.0, lab='La Peste', sous='1947', y0=1450),
  'PHO-0117 · un port méditerranéen des années 1930 (Marseille, jamais légendé Oran) — ARBITRAGE F', True),
 ('Les autorités ferment les portes de la ville.',
  lambda: photo(MARS, (0.70, 0.30), 1.8),
  'PHO-0117 · même photo, la ville au loin derrière les mâts', True),
 ('Un journaliste parisien, Rambert, cherche désespérément à s’en échapper pour retrouver la femme qu’il aime.',
  lambda: photo(GARE, (0.30, 0.55), 1.1, c1=(0.50, 0.55)),
  'PHO-0113 · le train et le quai (le départ, sans prétendre montrer le roman)', False),
 ('Le jour où il en a enfin la possibilité, il décide de rester pour aider à combattre l’épidémie.',
  lambda: photo(INF, (0.50, 0.55), 1.0),
  'PHO-0115 · Nationaal Archief (Anefo, CC0), infirmières, 1945', False),
 ('À travers ses personnages, Camus apporte une réponse à l’absurde.',
  lambda: photo(CON, (0.62, 0.45), 1.0),
  'PHO-0109 · Camus au pupitre, plan large (le public)', False),
 ('Même si nous ignorons pourquoi nous sommes sur Terre, nous pouvons choisir ce que nous faisons du temps qui nous est donné. Et notamment, soulager la souffrance des autres.',
  lambda: photo(CHIR, (0.55, 0.50), 1.0, z1=1.1),
  'PHO-0116 · van de Poll (CC0), opération chirurgicale, Bandung 1946 ; zoom avant lent', False),
 ('En décembre 1957, Albert Camus reçoit le prix Nobel de littérature.',
  lambda: photo(POI, (0.55, 0.45), 1.0, lab='Albert Camus', sous='prix Nobel de littérature', y0=1450),
  'PHO-0110 · Camus salué sur l’estrade, Uppsala, décembre 1957 (pas la cérémonie de Stockholm) — ARBITRAGE D', True),
 ('Il a 44 ans. Un peu plus de deux ans plus tard, il meurt dans un accident de voiture.',
  lambda: photo(CON, (0.68, 0.28), 1.25, noir=0.45),
  'PHO-0109 · Camus de profil au pupitre ; fondu lent au noir (aucune image de l’accident)', False),
 ('Quant à Sisyphe, Camus nous invite à le regarder au moment où il redescend la montagne. Il connaît son sort, il sait ce qui l’attend.',
  lambda: photo(SIS, (0.84, 0.34), 1.4, c1=(0.78, 0.34)),
  'ART-0155 · le dessin, traitement distinct de l’ouverture : la tête de Sisyphe, panoramique lent', False),
 ('Pourtant, il peut encore choisir la manière dont il affronte son destin. Au point que Camus nous invite à imaginer Sisyphe heureux.',
  lambda: photo(CAM, (0.67, 0.42), 1.0, z1=1.12),
  'PHO-0108 · fin sur le portrait de Camus, zoom avant lent', False),
 ('Ce qu’il faut retenir. L’être humain cherche un sens à son existence dans un monde qui ne lui apporte aucune réponse. Prendre conscience de l’absurde et choisir malgré tout de vivre pleinement. Donner une valeur à ses actes en s’engageant aux côtés des autres.',
  fiche_finale, 'Fiche finale : intitulés à l’écran (L’ABSURDE / LA RÉVOLTE / LA SOLIDARITÉ), la voix dit les trois phrases ; sans frise', False),
]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'planche_camus.jpg'
    FW, FH, CAPH, N = 360, 640, 420, 6
    rows = (len(PLANS) + N - 1) // N
    pl = Image.new('RGB', (N * (FW + 30) + 30, 120 + rows * (FH + CAPH)), BLANC); d = ImageDraw.Draw(pl)
    d.text((30, 30), 'Albert Camus — Face à l’absurde · planche V1 · avant synthèse et montage · 11/12/2026',
           font=F(34, 620), fill=NOIR)
    for k, (voix, fn, src, arb) in enumerate(PLANS):
        x, y = 30 + (k % N) * (FW + 30), 100 + (k // N) * (FH + CAPH)
        fr, agr, st = fn()
        pl.paste(fr.convert('RGB').resize((FW, FH), Image.LANCZOS), (x, y))
        d.rectangle((x, y, x + FW - 1, y + FH - 1), outline=CORAIL if arb else (200, 200, 200), width=4 if arb else 1)
        d.text((x, y + FH + 8), f'{k + 1}', font=F(30, 700), fill=CORAIL)
        ty = y + FH + 8
        for ln in textwrap.wrap('« ' + voix + ' »', 34)[:8]:
            d.text((x + 40, ty), ln, font=F(21, 500), fill=NOIR); ty += 26
        info = src + (f' · {st} · agrandissement ×{agr:.2f}' if agr else '')
        for ln in textwrap.wrap(info, 40)[:6]:
            d.text((x + 40, ty + 4), ln, font=F(18, 420), fill=(190, 40, 40) if 'ARBITRAGE' in ln or 'VÉRIFIER' in ln else (90, 90, 90)); ty += 22
    pl.save(out, quality=86); print(out, pl.size)
