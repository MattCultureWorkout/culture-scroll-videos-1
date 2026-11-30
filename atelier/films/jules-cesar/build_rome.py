"""Construit rome.geojson (territoire romain vers 100, 58, 50, 44 av. J.-C. ; Empire en 27 av. J.-C. ; royaume ptolémaïque en 48 av. J.-C.)
à partir de Cliopatria (Seshat, CC BY 4.0), recalé sur les littoraux Natural Earth.
python3 -I build_rome.py /chemin/cliopatria.geojson /home/claude/land10.geojson"""
import json, sys
from shapely.geometry import shape, mapping, box
from shapely.ops import unary_union
d = json.load(open(sys.argv[1]))
def get(name, fy):
    for f in d['features']:
        p = f['properties']
        if p['Name'] == name and p['FromYear'] == fy:
            return shape(f['geometry']).buffer(0)
    raise KeyError(name, fy)
P = {'r100': get('Roman Republic', -110), 'r58': get('Roman Republic', -63), 'r50': get('Roman Republic', -50),
     'r44': get('Roman Republic', -44), 'e27': get('Roman Empire', -27), 'egypte': get('Ptolemaic Kingdom', -50)}
# Limites classiques (atlas historiques) : Cliopatria réduit la Narbonnaise à la côte et arrête la Gaule avant le Rhin.
from shapely.geometry import Polygon
PYR = [(-1.8, 43.3), (-1.0, 42.95), (0.0, 42.62), (0.7, 42.66), (1.6, 42.3), (2.6, 42.25), (3.2, 42.3)]
LIM = [(1.0, 42.75), (1.2, 43.7), (2.3, 43.95), (3.3, 44.35), (4.0, 44.65), (4.6, 45.3), (5.0, 45.75), (5.9, 46.1), (6.2, 46.3),
       (6.85, 46.45), (7.6, 46.45), (8.5, 46.6), (9.6, 47.3), (9.55, 47.55)]
RHIN = [(8.6, 47.62), (7.6, 47.58), (7.55, 48.0), (7.8, 48.55), (8.2, 48.95), (8.45, 49.4), (8.27, 50.0), (7.6, 50.35), (7.1, 50.75),
        (6.95, 50.95), (6.6, 51.4), (6.1, 51.85), (5.2, 51.9), (4.0, 52.05)]
ALPES = [(3.2, 42.45), (3.5, 42.3), (7.6, 43.4), (7.2, 44.1), (6.9, 44.6), (7.0, 45.3), (7.0, 45.9), (6.85, 46.45)]
MANCHE = [(3.2, 51.75), (2.0, 51.25), (1.45, 50.95), (-1.5, 49.85), (-5.5, 48.75), (-8, 48.3)]
comata = Polygon([(-5.0, 46.8), (-2.6, 45.0), (-1.95, 43.6)] + PYR[:4] + LIM + RHIN + MANCHE).buffer(0)
narb = Polygon(PYR[3:] + ALPES[1:] + LIM[::-1]).buffer(0)
for k in ('r58', 'r50', 'r44', 'e27'):
    P[k] = P[k].union(narb).buffer(0)
for k in ('r50', 'r44', 'e27'):
    P[k] = P[k].union(comata).buffer(0)
P['gaule'] = comata.difference(narb)
P['narbonnaise'] = narb
# Provinces confiées à César en 59 av. J.-C. : Gaule cisalpine (limite sud : Rubicon et Apennins) et Illyricum (côte dalmate)
P['cisalpine'] = Polygon([(7.0, 45.9), (7.0, 44.1), (8.0, 44.0), (9.95, 44.05), (10.5, 44.2), (11.5, 44.05), (12.42, 44.16), (12.8, 44.6),
                          (12.6, 45.3), (13.6, 45.75), (13.8, 46.2), (12.5, 46.6), (10.5, 46.5), (9.0, 46.4), (8.0, 46.2)]).buffer(0)
P['illyrie'] = Polygon([(13.7, 45.6), (14.4, 45.3), (15.4, 44.6), (16.6, 43.9), (17.8, 43.1), (19.3, 42.1), (19.5, 41.8), (19.0, 41.7),
                        (17.4, 42.7), (15.6, 43.4), (14.3, 44.6), (13.6, 45.0)]).buffer(0)
LAB = {'r100': 'Rome vers 100 av. J.-C.', 'r58': 'Rome en 58 av. J.-C.', 'r50': 'Rome en 50 av. J.-C.', 'r44': 'Rome en 44 av. J.-C.',
       'e27': 'Empire romain en 27 av. J.-C.', 'egypte': 'Royaume ptolémaïque (Égypte)', 'gaule': 'Gaule chevelue, conquise de 58 à 50 av. J.-C.', 'cisalpine': 'Gaule cisalpine', 'illyrie': 'Illyricum', 'narbonnaise': 'Province de Narbonnaise (romaine depuis 121 av. J.-C.)'}
land = json.load(open(sys.argv[2]))
bx = box(-12, 22, 50, 56)
L = unary_union([shape(f['geometry']).buffer(0).intersection(bx) for f in land['features'] if shape(f['geometry']).intersects(bx)])
feats = [{'type': 'Feature', 'properties': {'cls': k, 'label': LAB[k]}, 'geometry': mapping(g.intersection(L).buffer(0).simplify(0.01))}
         for k, g in P.items()]
json.dump({'type': 'FeatureCollection', 'features': feats}, open('rome.geojson', 'w'))
for f in feats: print(f['properties']['cls'], round(shape(f['geometry']).area, 1))
