"""Construit italie.geojson (États italiens vers 1850, étapes de l'unification) à partir de Cliopatria,
recalés sur les littoraux Natural Earth. python3 -I build_italie.py /chemin/cliopatria.geojson /chemin/land10.geojson"""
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
k61 = get('Kingdom of Italy', 1861); k68 = get('Kingdom of Italy', 1868); k71 = get('Kingdom of Italy', 1871)
s59 = get('Kingdom of Sardinia', 1859)
P = {
 'sardaigne': get('Kingdom of Sardinia', 1853),
 'autriche': get('Austrian Empire', 1857).intersection(k71.buffer(0.01)).intersection(box(8.4, 44.85, 13.9, 47.3))
               .difference(get('Duchy of Parma and Piacenza', 1849)).difference(get('Duchy of Modena and Reggio', 1849)).difference(get('Papal States', 1849)),
 'parme': get('Duchy of Parma and Piacenza', 1849),
 'modene': get('Duchy of Modena and Reggio', 1849),
 'toscane': get('Grand Duchy of Tuscany', 1848),
 'papal': get('Papal States', 1849),
 '2sic': get('Kingdom of the Two Sicilies', 1849),
 'it1861': k61,
 'venetie': k68.difference(k61).buffer(-0.005).buffer(0.005),
 'rome': k71.difference(k68).buffer(-0.005).buffer(0.005),
 'nicesavoie': s59.intersection(box(5.5, 43.5, 7.75, 46.5)).difference(k61).buffer(-0.005).buffer(0.005),
}
LAB = {'sardaigne': 'Royaume de Sardaigne', 'autriche': 'Lombardie-Vénétie (Autriche)', 'parme': 'Parme', 'modene': 'Modène', 'toscane': 'Toscane',
       'papal': 'États pontificaux', '2sic': 'Royaume des Deux-Siciles', 'it1861': 'Royaume d’Italie (1861)', 'venetie': 'Vénétie (1866)',
       'rome': 'Rome (1870)', 'nicesavoie': 'Nice et Savoie (cédées à la France en 1860)'}
land = json.load(open(sys.argv[2]))
bx = box(5.0, 35.5, 19.0, 47.8)
L = unary_union([shape(f['geometry']).buffer(0).intersection(bx) for f in land['features'] if shape(f['geometry']).intersects(bx)])
L = L.difference(box(8.4, 41.32, 9.7, 43.1))  # Corse
L = L.difference(box(13.75, 44.0, 19.5, 47.8))  # Istrie / Balkans
COAST = bx.difference(L).buffer(0.35)
def snap(order):
    zone = unary_union([P[k] for k in order]).buffer(0.3).intersection(L).intersection(COAST)
    out, taken = {}, None
    for k in order:
        g = P[k].intersection(L)
        if taken is not None:
            g = g.difference(taken)
        out[k] = g; taken = g if taken is None else taken.union(g)
    left = zone.difference(taken)
    for k in order:
        add = left.intersection(P[k].buffer(0.3))
        out[k] = out[k].union(add).buffer(0); left = left.difference(add)
    return out
R = {**snap(['autriche', 'sardaigne', 'parme', 'modene', 'toscane', 'papal', '2sic']), **snap(['nicesavoie', 'it1861', 'venetie', 'rome'])}
feats = [{'type': 'Feature', 'properties': {'cls': k, 'label': LAB[k]}, 'geometry': mapping(g.simplify(0.003))} for k, g in R.items()]
json.dump({'type': 'FeatureCollection', 'features': feats}, open('italie.geojson', 'w'))
print('ok', len(feats))
