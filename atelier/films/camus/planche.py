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

STUCK, VASE, CAM, CON = 'ART-0156', 'ART-0157', 'PHO-0108', 'PHO-0109'
NOBEL, PRESSE, ORAN, TIPASA, ALGER, PORT = 'PHO-0122', 'PHO-0123', 'PHO-0124', 'PHO-0125', 'PHO-0126', 'PHO-0127'
CLASSE, LECT, CAFE, CIG, DACTY = 'PHO-0128', 'PHO-0129', 'PHO-0130', 'PHO-0131', 'PHO-0132'
BUR, TRAM, GARE, ROT, INF, CHIR = 'PHO-0111', 'PHO-0112', 'PHO-0113', 'PHO-0114', 'PHO-0115', 'PHO-0116'

def doc(i, lab=None, sous=None, y0=1330, box=(230, 1250)):
    """Photo de faible définition (800 px) présentée ENTIÈRE sur le fond clair, jamais agrandie plein cadre."""
    dc = Document(chemin(i), box=box, marge=40, z0=1.0, z1=1.03, foyer=(0.5, 0.35)); fr = dc.frame(0.5).convert('RGBA')
    if lab: etiquette(fr, 5, 0, 99, lab, sous, y0=y0)
    return fr, dc.rect[2] / Image.open(chemin(i)).width * 1.015, REG[i]['statut']

# (phrase de voix off, rendu, ressource et cadrage, point à signaler ?, écran modifié en V2 ?)
PLANS = [
 ('Dans la mythologie grecque, les dieux ont condamné un homme à pousser un énorme rocher jusqu’au sommet d’une montagne.',
  lambda: photo(STUCK, (0.45, 0.28), 1.2, z1=1.28),
  'ART-0156 · Franz von Stuck, Sisyphe, 1920 : détail du dos arc-bouté sous le rocher ; zoom avant lent', False, True),
 ('Chaque fois qu’il approche du sommet, le rocher dévale la pente. Et l’homme doit recommencer.',
  lambda: photo(STUCK, (0.40, 0.62), 1.1, c1=(0.55, 0.62)),
  'ART-0156 · même tableau : les jambes qui poussent, panoramique lent', False, True),
 ('Pour l’éternité. Cet homme s’appelle Sisyphe.',
  lambda: photo(STUCK, (0.50, 0.50), 1.0, lab='Sisyphe', sous='peinture, 1920', y0=1500),
  'ART-0156 · révélation du tableau entier', False, True),
 ('Et pour l’un des plus grands écrivains français du XXe siècle, son histoire ressemble étrangement à la nôtre.',
  lambda: doc(PRESSE),
  'PHO-0123 · Stockholm, 9 décembre 1957 : Camus devant la presse (photo entière sur fond clair : 800 px, aucun agrandissement plein cadre)', True, True),
 ('Albert Camus. Face à l’absurde. [TITRE]',
  lambda: photo(CAM, (0.68, 0.40), 1.12, titre=('Albert Camus', 'Face à l’absurde')),
  'PHO-0108 · Uppsala, déc. 1957, titre sous le visage', False, False),
 ('Albert Camus naît en 1913 en Algérie, alors française.',
  lambda: photo(ALGER, (0.30, 0.55), 1.0, c1=(0.55, 0.55), lab='Alger', sous='vers 1890'),
  'PHO-0126 · Rijksmuseum, Neurdein, Alger vu de la Casbah (albumine) ; panoramique vers le port ; date de l’image, jamais 1913', False, True),
 ('Son père meurt pendant la Première Guerre mondiale. Sa mère fait des ménages.',
  lambda: photo(ALGER, (0.40, 0.78), 1.5),
  'PHO-0126 · même épreuve : les toits serrés de la ville basse', False, True),
 ('Il grandit dans un quartier populaire d’Alger, entre la pauvreté de son foyer et les plaisirs de la Méditerranée.',
  lambda: photo(PORT, (0.30, 0.50), 1.0, c1=(0.55, 0.50)),
  'PHO-0127 · Rijksmuseum, Neurdein, le port d’Alger ; panoramique vers la mer et les barques', False, True),
 ('Grâce à son instituteur, qui convainc sa famille de le laisser poursuivre ses études, il entre au lycée,',
  lambda: photo(CLASSE, (0.36, 0.50), 1.0, z1=1.08),
  'PHO-0128 · Nationaal Archief (van de Poll, CC0), une salle de classe (jamais légendée) ; zoom avant lent', False, True),
 ('puis étudie la philosophie.',
  lambda: photo(LECT, (0.58, 0.50), 1.0),
  'PHO-0129 · Nationaal Archief (van de Poll, CC0), salle de lecture d’une bibliothèque, 1934', False, True),
 ('Une question va traverser toute son œuvre.',
  lambda: photo(CON, (0.66, 0.35), 1.1),
  'PHO-0109 · Camus au pupitre, Uppsala', False, False),
 ('Quel sens donner à notre existence, puisque nous savons qu’un jour, nous allons mourir ?',
  lambda: photo(TIPASA, (0.50, 0.58), 1.0, c1=(0.62, 0.58)),
  'PHO-0125 · Tipasa, ruines romaines (photo de 2015, CC BY 2.0, présentée comme actuelle)', True, True),
 ('En 1942, il publie Le Mythe de Sisyphe.',
  lambda: photo(VASE, (0.60, 0.42), 1.0, lab='Le Mythe de Sisyphe', sous='1942', y0=1480),
  'ART-0157 · amphore grecque, vers 530 av. J.-C. (Munich) : Sisyphe et son rocher', True, True),
 ('Se lever chaque matin, aller travailler,', lambda: photo(TRAM, (0.45, 0.45), 1.05), 'PHO-0112 · tramway, 1932', False, False),
 ('rentrer chez soi, se coucher.', lambda: photo(GARE, (0.45, 0.60), 1.1), 'PHO-0113 · quai de gare, 1934', False, False),
 ('Recommencer le lendemain. Et ainsi de suite, pendant des années.', lambda: photo(BUR, (0.40, 0.50), 1.0, c1=(0.62, 0.50)), 'PHO-0111 · bureau, 1933', False, False),
 ('Jusqu’au jour où une question surgit. À quoi bon ?', lambda: photo(BUR, (0.84, 0.38), 1.8), 'PHO-0111 · l’employé qui lève les yeux', False, False),
 ('L’être humain cherche des raisons à son existence.',
  lambda: photo(LECT, (0.64, 0.62), 1.55),
  'PHO-0129 · même salle de lecture : un lecteur penché sur son livre', False, True),
 ('Le monde, lui, reste silencieux.',
  lambda: photo(ALGER, (0.62, 0.22), 1.35),
  'PHO-0126 · la mer immobile au-delà de la ville (haut de l’épreuve)', False, True),
 ('C’est cette confrontation entre notre besoin de sens et le silence du monde que Camus appelle l’absurde.',
  lambda: photo(TIPASA, (0.86, 0.62), 1.45, lab='L’absurde', y0=1300),
  'PHO-0125 · Tipasa : une colonne isolée ; mot-clé', True, True),
 ('La même année paraît son premier roman, L’Étranger. Sur une plage d’Algérie, un homme, Meursault, tue un Arabe.',
  lambda: photo(PORT, (0.20, 0.72), 1.35, lab='L’Étranger', sous='1942', y0=1480),
  'PHO-0127 · le rivage et les barques échouées du port d’Alger (pas une scène du roman)', False, True),
 ('Au cours de son procès, les débats prennent une tournure inattendue.',
  lambda: photo(CIG, (0.45, 0.55), 1.1),
  'PHO-0131 · Nationaal Archief (van de Poll, CC0) : deux mains, une cigarette (détail, jamais légendé)', False, True),
 ('On lui reproche d’avoir bu du café au lait, fumé une cigarette et de ne pas avoir pleuré à la mort de sa mère.',
  lambda: photo(CAFE, (0.55, 0.55), 1.25, z1=1.35),
  'PHO-0130 · Nationaal Archief (van de Poll, CC0) : une tasse de café posée sur un journal, 1932 ; zoom avant lent', False, True),
 ('Meursault semble jugé autant pour son indifférence aux conventions sociales que pour le crime qu’il a commis.',
  lambda: photo(DACTY, (0.62, 0.40), 1.1),
  'PHO-0132 · Nationaal Archief (Anefo, CC0) : une employée qui fume, le regard ailleurs, 1945', False, True),
 ('Mais si la vie n’a pas de sens évident, comment faut-il vivre ?',
  lambda: photo(CAM, (0.67, 0.40), 1.1),
  'PHO-0108 · Camus, plan rapproché (agrandissement ramené sous ×1,8)', False, True),
 ('Pendant la Seconde Guerre mondiale, Camus s’engage dans la Résistance et participe à la rédaction du journal clandestin Combat.',
  lambda: photo(ROT, (0.55, 0.45), 1.0, z1=1.1), 'PHO-0114 · presse rotative, 1949', False, False),
 ('En 1947, il publie La Peste. Une épidémie frappe la ville d’Oran.',
  lambda: photo(ORAN, (0.62, 0.42), 1.1, lab='La Peste', sous='1947', y0=1480),
  'PHO-0124 · Oran, l’hôtel Continental et le boulevard Séguin (carte ND Phot., début du XXe siècle ; légende imprimée hors champ)', False, True),
 ('Les autorités ferment les portes de la ville.',
  lambda: photo(ORAN, (0.33, 0.52), 1.3, lab='Oran', sous='début du XXe siècle', y0=150),
  'PHO-0124 · même carte : le boulevard et le tramway ; la date de l’image à l’écran (bien antérieure au roman)', False, True),
 ('Un journaliste parisien, Rambert, cherche désespérément à s’en échapper pour retrouver la femme qu’il aime.',
  lambda: photo(GARE, (0.30, 0.55), 1.1, c1=(0.50, 0.55)), 'PHO-0113 · le train et le quai', False, False),
 ('Le jour où il en a enfin la possibilité, il décide de rester pour aider à combattre l’épidémie.',
  lambda: photo(INF, (0.50, 0.55), 1.0), 'PHO-0115 · infirmières, 1945', False, False),
 ('À travers ses personnages, Camus apporte une réponse à l’absurde.',
  lambda: photo(CON, (0.62, 0.45), 1.0), 'PHO-0109 · Camus au pupitre, plan large', False, False),
 ('Même si nous ignorons pourquoi nous sommes sur Terre, nous pouvons choisir ce que nous faisons du temps qui nous est donné. Et notamment, soulager la souffrance des autres.',
  lambda: photo(CHIR, (0.55, 0.50), 1.0, z1=1.1), 'PHO-0116 · salle d’opération, 1946', False, False),
 ('En décembre 1957, Albert Camus reçoit le prix Nobel de littérature.',
  lambda: doc(NOBEL, 'Albert Camus', 'prix Nobel de littérature'),
  'PHO-0122 · Stockholm, banquet du Nobel, 10 décembre 1957 : le groupe entier, photo entière sur fond clair (800 px)', True, True),
 ('Il a 44 ans. Un peu plus de deux ans plus tard, il meurt dans un accident de voiture.',
  lambda: photo(CON, (0.68, 0.30), 1.1, noir=0.45),
  'PHO-0109 · Camus de profil ; fondu lent au noir (agrandissement ramené sous ×1,8)', False, True),
 ('Quant à Sisyphe, Camus nous invite à le regarder au moment où il redescend la montagne. Il connaît son sort, il sait ce qui l’attend.',
  lambda: photo(VASE, (0.32, 0.48), 1.0, c1=(0.58, 0.48)),
  'ART-0157 · l’amphore : de Perséphone, qui regarde, jusqu’à Sisyphe ; panoramique lent', True, True),
 ('Pourtant, il peut encore choisir la manière dont il affronte son destin. Au point que Camus nous invite à imaginer Sisyphe heureux.',
  lambda: photo(CAM, (0.67, 0.42), 1.0, z1=1.12), 'PHO-0108 · fin sur le portrait de Camus', False, False),
 ('Ce qu’il faut retenir. L’être humain cherche un sens à son existence dans un monde qui ne lui apporte aucune réponse. Prendre conscience de l’absurde et choisir malgré tout de vivre pleinement. Donner une valeur à ses actes en s’engageant aux côtés des autres.',
  fiche_finale, 'Fiche finale', False, False),
]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'planche_camus.jpg'
    TOUT = '--tout' in sys.argv
    SEL = [(k, p) for k, p in enumerate(PLANS) if TOUT or p[4]]
    FW, FH, CAPH, N = 360, 640, 420, 6
    rows = (len(SEL) + N - 1) // N
    pl = Image.new('RGB', (N * (FW + 30) + 30, 120 + rows * (FH + CAPH)), BLANC); d = ImageDraw.Draw(pl)
    d.text((30, 30), 'Albert Camus — Face à l’absurde · planche V2 · ' + ('planche complète' if TOUT else f'{len(SEL)} écrans modifiés sur {len(PLANS)}') + ' · avant synthèse · 11/12/2026',
           font=F(34, 620), fill=NOIR)
    for j, (k, (voix, fn, src, arb, mod)) in enumerate(SEL):
        x, y = 30 + (j % N) * (FW + 30), 100 + (j // N) * (FH + CAPH)
        fr, agr, st = fn()
        pl.paste(fr.convert('RGB').resize((FW, FH), Image.LANCZOS), (x, y))
        d.rectangle((x, y, x + FW - 1, y + FH - 1), outline=CORAIL if arb else (200, 200, 200), width=4 if arb else 1)
        d.text((x, y + FH + 8), f'{k + 1}', font=F(30, 700), fill=CORAIL)
        ty = y + FH + 8
        for ln in textwrap.wrap('« ' + voix + ' »', 34)[:8]:
            d.text((x + 40, ty), ln, font=F(21, 500), fill=NOIR); ty += 26
        info = src + (f' · {st} · agrandissement ×{agr:.2f}' if agr else '')
        for ln in textwrap.wrap(info, 40)[:6]:
            d.text((x + 40, ty + 4), ln, font=F(18, 420), fill=(190, 40, 40) if "VÉRIFIER" in ln else (90, 90, 90)); ty += 22
    pl.save(out, quality=86); print(out, pl.size)
