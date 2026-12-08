"""Données des cartes de « La guerre froide » (création originale à partir de Natural Earth, domaine public).

Produit `donnees/blocs.geojson` : un polygone par État de la période (classes `ouest`, `est`, `neutre`, `urss`,
`rep` = républiques de l'URSS en 1991), RFA et RDA reconstituées à partir des Länder (Natural Earth admin-1),
ligne du rideau de fer calculée (limite occidentale du bloc soviétique en Europe).
Période représentée : vers 1955-1961 (OTAN après l'entrée de la RFA en 1955 ; pacte de Varsovie ; Albanie encore
dans le bloc). Aucun pays n'est rangé d'office dans un bloc : neutres et non-alignés restent sans couleur.
Usage : python3 cartes_donnees.py <countries10.geojson> <admin1.geojson>"""
import json, os, sys
from shapely.geometry import shape, mapping
from shapely.ops import unary_union, linemerge

ICI = os.path.dirname(os.path.abspath(__file__))
OUEST = ['United Kingdom', 'France', 'Belgium', 'Netherlands', 'Luxembourg', 'Norway', 'Denmark', 'Iceland',
         'Italy', 'Portugal', 'Greece', 'Turkey',                           # OTAN (1949-1952) ; + RFA (mai 1955)
         'Cyprus', 'N. Cyprus', 'Akrotiri', 'Dhekelia', 'Cyprus U.N. Buffer Zone', 'Malta']   # colonies britanniques en 1955
EST = ['Poland', 'Czechia', 'Slovakia', 'Hungary', 'Romania', 'Bulgaria', 'Albania']   # + RDA ; URSS à part
ESPAGNE = ['Spain']    # alliée des États-Unis hors OTAN (pacte de Madrid, 1953) : hachures bleu canard
NEUTRE = ['Austria', 'Switzerland', 'Sweden', 'Finland', 'Ireland', 'Liechtenstein',
          'Slovenia', 'Croatia', 'Bosnia and Herz.', 'Serbia', 'Montenegro', 'Kosovo', 'Macedonia']   # dont Yougoslavie
URSS = ['Russia', 'Ukraine', 'Belarus', 'Moldova', 'Lithuania', 'Latvia', 'Estonia', 'Georgia', 'Armenia',
        'Azerbaijan', 'Kazakhstan', 'Uzbekistan', 'Turkmenistan', 'Kyrgyzstan', 'Tajikistan']
RDA_LAND = ['Mecklenburg-Vorpommern', 'Brandenburg', 'Berlin', 'Sachsen', 'Sachsen-Anhalt', 'Thüringen']
FUSION = {'Tchécoslovaquie': ['Czechia', 'Slovakia'],
          'Yougoslavie': ['Slovenia', 'Croatia', 'Bosnia and Herz.', 'Serbia', 'Montenegro', 'Kosovo', 'Macedonia']}

# Limite Berlin-Est / Berlin-Ouest, du nord (Lübars / Blankenfelde) au sud (Rudow / Altglienicke), tracé simplifié.
MUR_BERLIN = [(13.352, 52.660), (13.356, 52.628), (13.362, 52.600), (13.371, 52.581), (13.384, 52.567),
              (13.398, 52.555), (13.404, 52.548), (13.394, 52.540), (13.381, 52.533), (13.371, 52.527),
              (13.377, 52.519), (13.377, 52.513), (13.377, 52.507), (13.391, 52.507), (13.408, 52.508),
              (13.425, 52.507), (13.445, 52.501), (13.456, 52.493), (13.467, 52.481), (13.478, 52.467),
              (13.492, 52.450), (13.506, 52.430), (13.518, 52.410), (13.525, 52.380)]

def main(countries, admin1):
    C = {f['properties']['name']: shape(f['geometry']).buffer(0) for f in json.load(open(countries))['features']}
    A = [f for f in json.load(open(admin1))['features'] if f['properties'].get('adm0_a3') == 'DEU']
    rda = unary_union([shape(f['geometry']).buffer(0) for f in A if f['properties']['name'] in RDA_LAND]).buffer(0)
    rfa = unary_union([shape(f['geometry']).buffer(0) for f in A if f['properties']['name'] not in RDA_LAND]).buffer(0)
    berlin = [shape(f['geometry']) for f in A if f['properties']['name'] == 'Berlin'][0]
    feats = []
    def add(nom, g, cls, **p): feats.append({'type': 'Feature', 'properties': dict(nom=nom, cls=cls, **p), 'geometry': mapping(g)})
    pris = set()
    for nom, l in FUSION.items():
        cls = 'est' if nom == 'Tchécoslovaquie' else 'neutre'
        add(nom, unary_union([C[n] for n in l]).buffer(0), cls); pris |= set(l)
    for n in OUEST: add(n, C[n], 'ouest')
    for n in EST:
        if n not in pris: add(n, C[n], 'est')
    for n in NEUTRE:
        if n not in pris: add(n, C[n], 'neutre')
    for n in ESPAGNE: add(n, C[n], 'espagne')
    add('RFA', rfa, 'ouest'); add('RDA', rda, 'est')
    for n in URSS: add(n, C[n], 'rep')                       # républiques (dissolution de 1991)
    urss = unary_union([C[n] for n in URSS]).buffer(0)
    add('URSS', urss, 'urss')
    # rideau de fer : limite entre le bloc soviétique (URSS comprise) et le reste de l'Europe, de la Baltique à la mer Noire
    est = unary_union([urss, rda] + [C[n] for n in EST]).buffer(0)
    autres = unary_union([rfa] + [C[n] for n in OUEST + NEUTRE if n not in ('Finland', 'Norway')]).buffer(0.02)
    ligne = est.boundary.intersection(autres)
    ligne = ligne.intersection(shape({'type': 'Polygon', 'coordinates': [[(5, 35), (30, 35), (30, 55.5), (5, 55.5), (5, 35)]]}))
    ligne = linemerge([g for g in getattr(ligne, 'geoms', [ligne]) if g.geom_type in ('LineString', 'MultiLineString')])
    add('Rideau de fer', ligne, 'rideau')
    add('Berlin', berlin, 'berlin')
    # Berlin-Ouest : Land de Berlin (Natural Earth) découpé par un TRACÉ SIMPLIFIÉ de la limite des secteurs
    # (≈ 25 points, précision de quelques centaines de mètres ; à mentionner dans les sources).
    from shapely.geometry import LineString
    from shapely.ops import split
    mur = LineString(MUR_BERLIN)
    parts = sorted(split(berlin, mur).geoms, key=lambda g: g.centroid.x)
    ouest_b = parts[0]
    add('Berlin-Ouest', ouest_b, 'berlin_ouest')
    add('Mur intra-urbain', mur.intersection(berlin.buffer(0.001)), 'mur')
    os.makedirs(os.path.join(ICI, 'donnees'), exist_ok=True)
    out = os.path.join(ICI, 'donnees', 'blocs.geojson')
    for f in feats: f["geometry"] = mapping(shape(f["geometry"]).simplify(0.004, preserve_topology=True))   # ≈ 400 m : invisible aux échelles du film
    json.dump({"type": "FeatureCollection", "features": feats}, open(out, "w"), separators=(",", ":"))
    print(out, len(feats), 'objets ; rideau :', ligne.geom_type, round(ligne.length, 1), '°')

if __name__ == '__main__':
    main(*sys.argv[1:3])
