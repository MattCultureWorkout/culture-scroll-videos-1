"""Construit croisades.geojson (Méditerranée orientale, 1095 – 1291) à partir de Cliopatria (Seshat, CC BY 4.0,
commit 04b4e06), recalé sur les littoraux Natural Earth. python3 -I build_carte.py /chemin/cliopatria.geojson /home/claude/land10.geojson"""
import json, sys
from shapely.geometry import shape, mapping, box
from shapely.ops import unary_union
d = json.load(open(sys.argv[1])); land = json.load(open(sys.argv[2]))
ZONE = box(-12, 22, 50, 55)
terre = unary_union([shape(f['geometry']).buffer(0).intersection(ZONE) for f in land['features']
                     if shape(f['geometry']).intersects(ZONE)])
def get(name, fy):
    gs = [shape(f['geometry']).buffer(0) for f in d['features']
          if f['properties']['Name'] == name and f['properties']['FromYear'] == fy]
    if not gs: raise KeyError(name, fy)
    return unary_union(gs).intersection(terre).buffer(0)
P = {
 'byzance_1095': unary_union([p for p in getattr(get('Byzantine Empire', 1094), 'geoms', [get('Byzantine Empire', 1094)])
                              if p.centroid.x < 31]),   # îlot d'Anatolie orientale de Cliopatria écarté (contesté en 1095)
 'seldjoukides_1095': unary_union([get('Great Seljuk Empire', 1094), get('Sultanate of Rum', 1094)]),
 'jerusalem_1120': get('Kingdom of Jerusalem', 1111), 'tripoli_1120': get('County of Tripoli', 1111),
 'antioche_1120': get('Principality of Antioch', 1111), 'edesse_1120': get('County of Edessa', 1111),
 'jerusalem_1192': get('Kingdom of Jerusalem', 1192), 'tripoli_1192': get('County of Tripoli', 1188),
 'antioche_1192': get('Principality of Antioch', 1188),
 'jerusalem_1280': get('Kingdom of Jerusalem', 1272), 'tripoli_1280': get('County of Tripoli', 1272),
}
feats = [{'type': 'Feature', 'properties': {'cle': k}, 'geometry': mapping(g)} for k, g in P.items()]
json.dump({'type': 'FeatureCollection', 'features': feats}, open('croisades.geojson', 'w'))
for k, g in P.items(): print(k, [round(v, 2) for v in g.bounds], round(g.area, 3))
