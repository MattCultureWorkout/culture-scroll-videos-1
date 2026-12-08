# OBSOLÈTE (08/12/2026) : aperçu du découpage V2 proposé avant validation ; PHO-0087 à 0089 refusées par l’éditeur (EXCLU).
# Le découpage retenu est plans_v2.py ; ce fichier ne tourne plus et est conservé pour mémoire.
"""Planche contact du découpage V2 (retour de l'éditeur du 08/12/2026, soir), SANS synthèse ni rendu intégral.

Une vignette par plan (plusieurs pour les cartes animées), avec l'extrait de narration qu'elle illustre. Les ressources
À VÉRIFIER (arbitrage de l'éditeur) sont marquées « À ARBITRER » ; les fichiers encore à récupérer (Mac de l'éditeur)
apparaissent en carton gris avec la solution de repli. Le minutage définitif sera calé sur la nouvelle voix.
  python3 planche_v2.py [sortie.jpg]"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, '..', '..', 'da')); sys.path.insert(0, ICI)
import film as m                                   # (construit la V1 : inchangée, sert d'outillage)
from charte import W, H, F, BLANC, NOIR, CORAIL, CANARD, cached, text_layer, put
from PIL import Image, ImageDraw
import cartes_v2 as K2

A_ARBITRER = {'kennedy_1962', 'khrouchtchev_1962', 'soekarno_khrouchtchev'}
for k in A_ARBITRER: m.REG[m.IMG[k]]['statut'] = 'VÉRIFIÉ'          # aperçu seulement (jamais pour le rendu)

def ph(key, c=(0.5, 0.45), z=1.0, et=None):
    fn = m.photo(key, c, z, sur=(m.ET(*et, 0, 99) if et else None))
    fr = fn(1.6, 0, 4)
    if key in A_ARBITRER: marque(fr, 'À ARBITRER (repronégatif)')
    return fr
def doc(key, et=None, foyer=(0.5, 0.45)):
    dc = m.Document(m.img(key), box=(150, 1000), foyer=foyer); fr = dc.frame(0.6)
    if et: m.ET(*et, 0, 99)(fr, 1.6)
    if key in A_ARBITRER: marque(fr, 'À ARBITRER (repronégatif)')
    return fr
def mac(nom, repli):
    fr = Image.new('RGBA', (W, H), (226, 222, 216, 255)); d = ImageDraw.Draw(fr)
    y = 640
    for txt, t, w in (('FICHIER À RÉCUPÉRER', 52, 700), ('(Mac de l’éditeur)', 44, 500), ('', 30, 400)) + tuple((l, 44, 560) for l in nom.split('|')) + \
            (('', 30, 400), ('Repli :', 40, 640)) + tuple((l, 40, 480) for l in repli.split('|')):
        if txt: put(fr, text_layer(txt, F(t, w), NOIR), 80, y)
        y += t + 26
    return fr
def marque(fr, txt):
    f = F(40, 700); d = ImageDraw.Draw(fr); w = d.textlength(txt, font=f)
    fr.alpha_composite(Image.new('RGBA', (int(w + 40), 70), CORAIL + (235,)), (60, 1040))
    put(fr, text_layer(txt, f, BLANC), 80, 1046)

# ---------------------------------------------------------------------------------------------- découpage V2
SEQ = [
 ('1. Ouverture : octobre 1962', [
   ('« En octobre 1962, le monde retient son souffle. »', lambda: ph('expose_cuba', (0.70, 0.42), 1.0, ('Washington, 1962', 'la preuve : photo aérienne d’un site'))),
   ('« … missiles nucléaires à Cuba, à 150 km … »', lambda: K2.etat_cuba(1, 1, 0, 0)),
   ('« Pendant plusieurs jours, une guerre nucléaire semble possible. » (1/2)', lambda: ph('kennedy_1962', (0.5, 0.42), 1.0, ('John F. Kennedy', 'président des États-Unis'))),
   ('(2/2) champ-contrechamp', lambda: ph('khrouchtchev_1962', (0.5, 0.42), 1.0, ('Nikita Khrouchtchev', 'dirigeant de l’URSS'))),
   ('« Cette crise… » + TITRE sur un missile en silo', lambda: mac('Titan_Nuclear_Missile_in_|ICBM_Launch_Silo.jpg (CC0)', 'titre sur la vue aérienne|des rampes (PHO-0073, gros plan)')),
 ]),
 ('2. Deux vainqueurs, deux modèles', [
   ('« En 1945, les États-Unis et l’URSS… vainqueurs »', lambda: K2.etat_polaire(1, 1, mode='1945')),
   ('« Alliés…, ils deviennent rapidement rivaux. »', lambda: ph('eisenhower_khrouchtchev', (0.42, 0.45), 1.0, ('Washington, 1959', 'Eisenhower reçoit Khrouchtchev'))),
   ('« Ils défendent deux modèles de société opposés. »', lambda: ph('nixon_khrouchtchev', (0.40, 0.5), 1.0, ('Moscou, 1959', 'Nixon et Khrouchtchev'))),
   ('« Les États-Unis défendent le capitalisme et la démocratie libérale. »', lambda: ph('exposition_moscou', (0.40, 0.5), 1.0, ('Capitalisme', 'l’abondance américaine exposée à Moscou, 1959'))),
   ('« L’URSS défend un modèle communiste… parti unique. »', lambda: ph('place_rouge', (0.45, 0.5), 1.0, ('Communisme', 'économie d’État, parti unique'))),
   ('« Chacune… cherche à étendre son influence. »', lambda: ph('soekarno_khrouchtchev', (0.52, 0.45), 1.0, ('Indonésie, 1960', 'Khrouchtchev reçu par Soekarno'))),
 ]),
 ('3. Europe, rideau de fer, Allemagne, Berlin (mouvement continu)', [
   ('« L’Europe se retrouve divisée… À l’Ouest… À l’Est… »', lambda: K2.etat_europe(1, 0)),
   ('« Dès 1946, Winston Churchill déclare… » (nouvelle phrase)', lambda: ph('churchill_1946', (0.535, 0.47), 1.8, ('Winston Churchill', 'Amsterdam, mai 1946'))),
   ('« … qu’un rideau de fer est tombé sur l’Europe. »', lambda: K2.etat_europe(1, 1)),
   ('« L’Allemagne elle-même… » : zoom continu', lambda: K2.etat_vers_berlin(0.6)),
   ('« … divisée en deux États. » : RFA / RDA', lambda: K2.etat_vers_berlin(1.0, 1.0)),
   ('Berlin localisée au cœur de la RDA', lambda: K2.etat_vers_berlin(1.0, 1.0, 1.0)),
   ('zoom dans Berlin (repères RDA conservés)', lambda: K2.etat_vers_berlin(1.7, 0, 1.0)),
   ('les quatre secteurs d’occupation', lambda: K2.etat_vers_berlin(2.0, 0, 0, 1.0)),
   ('les trois secteurs occidentaux = Berlin-Ouest', lambda: K2.etat_vers_berlin(2.0, 0, 0, 1.0, 1.0)),
   ('« … un mur est construit… » : le Mur se dessine', lambda: K2.etat_vers_berlin(2.0, 0, 0, 1.0, 1.0, 0.55)),
   ('« … pour empêcher les habitants de l’Est de fuir… »', lambda: ph('berlin_signe', (0.5, 0.42), 1.0, ('Berlin-Ouest, 1961', 'signes par-dessus le Mur'))),
 ]),
 ('4. Pourquoi « froide » : la dissuasion', [
   ('« … évitent de s’affronter dans une guerre ouverte. »', lambda: K2.etat_polaire(1, 1, mode='froide')),
   ('« Toutes deux possèdent l’arme nucléaire. »', lambda: mac('Titan_Missile_Museum_silo_view.jpg|(CC BY 2.0) ou le fichier CC0', 'carte polaire (plan précédent prolongé)')),
   ('« … une attaque… une riposte dévastatrice. »', lambda: K2.etat_polaire(1, 1, mode='dissuasion', attaque=1, riposte=0.7)),
   ('« … l’équilibre de la terreur. »', lambda: K2.etat_polaire(1, 1, mode='dissuasion', attaque=1, riposte=1, equilibre=1)),
 ]),
 ('5. La crise de Cuba', [
   ('« … missiles… capables d’atteindre le territoire américain. »', lambda: K2.etat_cuba(1, 0, 1, 0)),
   ('« Le président John Fitzgerald Kennedy… »', lambda: ph('kennedy_1962', (0.5, 0.36), 1.25)),
   ('« … un blocus naval autour de l’île… »', lambda: K2.etat_cuba(1, 0, 1, 1)),
   ('« Après plusieurs jours de tensions et de négociations… »', lambda: ph('khrouchtchev_1962', (0.5, 0.36), 1.25)),
   ('« … un compromis… retire… Turquie. »', lambda: K2.etat_compromis(1, 1)),
 ]),
 ('6. Guerres indirectes', [
   ('« Mais ailleurs… les affrontements sont bien réels. »', lambda: doc('coree_patrouille', ('Guerre de Corée', '1950 – 1953'), foyer=(0.5, 0.5))),
   ('« En Corée, au Vietnam ou encore en Afghanistan… »', lambda: K2.etat_monde(3)),
   ('« … soutiennent des camps adverses. »', lambda: ph('blesses_vietnam', (0.45, 0.5), 1.0, ('Guerre du Vietnam', 'blessés américains rapatriés, 1968'))),
 ]),
 ('7. Science, culture, sport, espace', [
   ('« … à la science, à la culture… »', lambda: ph('exposition_moscou', (0.62, 0.5), 1.15, ('Moscou, 1959', 'exposition américaine'))),
   ('« … au sport… »', lambda: ph('echecs_1964', (0.5, 0.45), 1.0, ('Échecs, Amsterdam 1964', 'Spassky (URSS) contre Benkő (États-Unis)'))),
   ('« En 1961, le Soviétique Youri Gagarine… »', lambda: mac('Yuri-Gagarin-1961-Helsinki-b.jpg|(CC BY 4.0, Musée national finlandais)', 'aucun : plan indispensable|(le schéma d’orbite est abandonné)')),
   ('« … l’Américain Neil Armstrong… »', lambda: ph('armstrong_portrait', (0.5, 0.40), 1.0, ('Neil Armstrong', 'Apollo 11, 1969'))),
   ('« … marche sur la Lune. » (sans nom : c’est Aldrin)', lambda: ph('aldrin_lune', (0.5, 0.45), 1.0, ('Sur la Lune', '20 juillet 1969'))),
 ]),
 ('8. Affaiblissement et fin de l’URSS', [
   ('« … entrecoupées de périodes d’apaisement… »', lambda: ph('apollo_soyouz', (0.45, 0.5), 1.0, ('Apollo-Soyouz, 1975', 'poignée de main dans l’espace'))),
   ('« Son économie est en difficulté. »', lambda: ph('file_attente_1990', (0.33, 0.5), 1.0, ('Pénurie', 'file d’attente, Estonie soviétique, 1990'))),
   ('« Les populations réclament davantage de libertés. »', lambda: doc('chaine_balte', ('La chaîne balte', 'Tallinn, 23 août 1989'))),
   ('« … Mikhaïl Gorbatchev tente de réformer… »', lambda: ph('gorbatchev_tallinn', (0.55, 0.42), 1.0, ('Mikhaïl Gorbatchev', 'Tallinn, 1987'))),
   ('« … les régimes… s’effondrent… »', lambda: K2.etat_effondrement(6)),
   ('« En 1989, le mur de Berlin tombe. »', lambda: mac('0543_1989_BERLIN_Mauer_(1_december)|(CC BY 2.0, Aad van der Drift)', 'PHO-0072 (février 1990, déjà validée)')),
   ('« Deux ans plus tard, l’URSS disparaît. »', lambda: K2.etat_fin_urss(1.0)),
   ('« … les États-Unis seule superpuissance. »', lambda: K2.etat_polaire(1, 1, mode='1991', fin=1)),
 ]),
]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(m.OUT, 'planche_v2.jpg')
    TW, TH, cap = 270, 480, 92; cols = 6
    rows = []
    for titre, plans in SEQ:
        rows.append(('T', titre))
        for i in range(0, len(plans), cols): rows.append(('P', plans[i:i + cols]))
    hpx = sum(70 if r[0] == 'T' else TH + cap + 14 for r in rows)
    pl = Image.new('RGB', (cols * (TW + 12) + 12, hpx + 20), BLANC); d = ImageDraw.Draw(pl); y = 10
    for kind, val in rows:
        if kind == 'T':
            d.text((14, y + 14), val, font=F(34, 700), fill=CANARD); y += 70; continue
        for j, (leg, fn) in enumerate(val):
            fr = fn().convert('RGB').resize((TW, TH), Image.LANCZOS); x = 12 + j * (TW + 12)
            pl.paste(fr, (x, y)); d.rectangle((x, y, x + TW - 1, y + TH - 1), outline=(200, 200, 200))
            mots, ligne = leg.split(), ''; yy = y + TH + 4
            for w_ in mots:
                if d.textlength(ligne + ' ' + w_, font=F(17, 500)) > TW - 4: d.text((x + 2, yy), ligne.strip(), font=F(17, 500), fill=NOIR); yy += 21; ligne = ''
                ligne += ' ' + w_
            d.text((x + 2, yy), ligne.strip(), font=F(17, 500), fill=NOIR)
        y += TH + cap + 14
    pl.save(out, quality=88); print(out, pl.size)
