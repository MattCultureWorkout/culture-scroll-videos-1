# La guerre froide — Quarante ans au bord de l'affrontement.
# Texte validé par l'éditeur (08/12/2026, copie exacte : script_valide_editeur.txt) : ne pas le modifier sans son accord.
# V2 (08/12/2026, soir, demande de l'éditeur) : « C'est ce qu'on appelle le rideau de fer. » remplacé par la phrase sur Churchill.
# Forme affichée (chiffres) ; la forme vocale est dérivée par voice_azure.py (nombres en toutes lettres, SPOKEN_AZURE).
# V3 (08/12/2026, demande de l'éditeur) : « aussi appelée URSS, » retiré (coupe de l'enregistrement, sans synthèse).
# Découpage en phrases : une phrase par unité de sens du texte validé (aucun mot ajouté, retiré ni déplacé).
SCENES = [
 ("intro", [
   "En octobre 1962, le monde retient son souffle.",
   "Les États-Unis découvrent que l'Union soviétique installe des missiles nucléaires à Cuba, à seulement 150 kilomètres des côtes de la Floride.",
   "Pendant plusieurs jours, une guerre nucléaire semble possible.",
   "Cette crise est l'un des épisodes les plus dangereux de la guerre froide.",
 ]),
 ("titre", [
   "La guerre froide — Quarante ans au bord de l'affrontement.",
 ]),
 ("blocs", [
   "En 1945, les États-Unis et l'Union soviétique sortent vainqueurs de la Seconde Guerre mondiale.",
   "Alliés contre l'Allemagne nazie, ils deviennent rapidement rivaux.",
   "Ils défendent deux modèles de société opposés.",
   "Les États-Unis défendent le capitalisme et la démocratie libérale.",
   "L'Union soviétique défend un modèle communiste, fondé sur une économie contrôlée par l'État et un parti unique.",
   "Chacune de ces puissances cherche à étendre son influence.",
 ]),
 ("europe", [
   "L'Europe se retrouve divisée en deux.",
   "À l'Ouest, les pays alliés des États-Unis.",
   "À l'Est, ceux placés sous domination soviétique.",
   "Dès 1946, Winston Churchill déclare qu'un rideau de fer est tombé sur l'Europe.",
 ]),
 ("allemagne", [
   "L'Allemagne elle-même est divisée en deux États.",
   "Et en 1961, un mur est construit au cœur de Berlin pour empêcher les habitants de l'Est de fuir vers l'Ouest.",
 ]),
 ("dissuasion", [
   "Mais pourquoi parle-t-on de guerre froide ?",
   "Parce que les deux superpuissances évitent de s'affronter dans une guerre ouverte.",
   "Toutes deux possèdent l'arme nucléaire.",
   "Chacune sait qu'une attaque pourrait entraîner une riposte dévastatrice.",
   "C'est le principe de la dissuasion nucléaire, aussi appelé l'équilibre de la terreur.",
 ]),
 ("cuba", [
   "En 1962, les Soviétiques installent des missiles nucléaires à Cuba, capables d'atteindre le territoire américain.",
   "Le président John Fitzgerald Kennedy organise alors un blocus naval autour de l'île pour empêcher l'arrivée de nouveaux missiles.",
   "Après plusieurs jours de tensions et de négociations, les deux puissances trouvent un compromis pour éviter la guerre.",
   "L'URSS retire ses missiles de Cuba et les États-Unis s'engagent à ne pas envahir l'île et à retirer leurs propres missiles de Turquie.",
 ]),
 ("monde", [
   "Mais ailleurs dans le monde, les affrontements sont bien réels.",
   "En Corée, au Vietnam ou encore en Afghanistan, les deux puissances interviennent ou soutiennent des camps adverses.",
 ]),
 ("espace", [
   "Leur rivalité s'étend aussi à la science, à la culture, au sport et à la conquête spatiale.",
   "En 1961, le Soviétique Youri Gagarine devient le premier homme dans l'espace.",
   "Huit ans plus tard, l'Américain Neil Armstrong marche sur la Lune.",
 ]),
 ("fin", [
   "Après plusieurs décennies de tensions, entrecoupées de périodes d'apaisement, l'Union soviétique s'affaiblit.",
   "Son économie est en difficulté.",
   "Les populations réclament davantage de libertés.",
   "Arrivé au pouvoir en 1985, Mikhaïl Gorbatchev tente de réformer le système soviétique.",
   "Mais les régimes communistes d'Europe de l'Est s'effondrent les uns après les autres.",
   "En 1989, le mur de Berlin tombe.",
   "Deux ans plus tard, l'Union soviétique disparaît.",
   "La guerre froide prend fin, laissant les États-Unis comme seule superpuissance mondiale.",
 ]),
 ("essentiel", [
   "Ce qu'il faut retenir.",
   "La guerre froide, de 1947 à 1991.",
   "Deux blocs opposés : les États-Unis et leurs alliés face à l'Union soviétique et au bloc communiste.",
   "L'équilibre de la terreur : la menace nucléaire dissuade les deux puissances de s'affronter directement.",
   "Une rivalité mondiale : guerres indirectes, propagande, course aux armements et conquête spatiale.",
   "La fin du conflit : chute du mur de Berlin en 1989, disparition de l'URSS en 1991.",
 ]),
]

SPOKEN = {}
SPOKEN_AZURE = dict(SPOKEN)
# Prononciations ANTICIPÉES (non encore validées à l'écoute : propres à ce film, rien n'est ajouté au dictionnaire
# permanent avant l'écoute de l'éditeur). Texte affiché et sous-titres inchangés.
LEXIQUE_AZURE = {
    'URSS': 'y.ɛʁ.ɛs.ɛs',          # sigle épelé « U-R-S-S » (2 occurrences depuis la V3)
    'Neil': 'nil',                 # prénom anglais : « Nil », jamais « Neille »
    'Gorbatchev': 'ɡɔʁ.ba.tʃɛf',   # usage français : finale « -tchef »
}

PHRASES = ['guerre froide', 'union sovietique', 'etats-unis', 'rideau de fer', 'mur de berlin', 'seconde guerre mondiale',
           'allemagne nazie', 'democratie liberale', 'parti unique', 'dissuasion nucleaire', 'equilibre de la terreur',
           'john fitzgerald kennedy', 'blocus naval', 'youri gagarine', 'neil armstrong', 'mikhail gorbatchev',
           'conquete spatiale', 'europe de l\'est', 'seule superpuissance']
CYAN_WORDS = []
RED_WORDS = []
SCENE_GAP = {'intro': 0.60, 'titre': 1.10, 'blocs': 0.40, 'europe': 0.60, 'allemagne': 1.70, 'dissuasion': 0.70,
             'cuba': 0.60, 'monde': 0.40, 'espace': 0.70, 'fin': 1.00}   # respirations (aucun mot ajouté)
BOOMS = []
