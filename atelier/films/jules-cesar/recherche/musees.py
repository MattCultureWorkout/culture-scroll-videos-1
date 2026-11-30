"""Recherche groupée Met / Cleveland / Art Institute of Chicago (API officielles, domaine public/CC0 uniquement).
Usage : python3 musees.py <fichier_sortie.json> "requête 1" "requête 2" ...  (cache des notices dans recherche/cache/)"""
import json, os, sys, time, urllib.request, urllib.parse
D = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(D, 'cache'); os.makedirs(C, exist_ok=True)
UA = {'User-Agent': 'culture-scroll-atelier/1.0'}
def get(url, cache=None):
    if cache and os.path.exists(os.path.join(C, cache)):
        return json.load(open(os.path.join(C, cache)))
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                j = json.loads(r.read())
            if cache: json.dump(j, open(os.path.join(C, cache), 'w'))
            return j
        except urllib.error.HTTPError as e:
            if e.code in (429, 503): time.sleep(int(e.headers.get('Retry-After') or 10)); continue
            if e.code == 404: return None
            raise
        except Exception: time.sleep(3)
    return None
def met(q, n=25):
    s = get('https://collectionapi.metmuseum.org/public/collection/v1.1/search?' + urllib.parse.urlencode({'q': q, 'hasImages': 'true', 'limit': 80}))
    ids = (s or {}).get('objectIDs') or []
    out = []
    for i in ids[:60]:
        o = get(f'https://collectionapi.metmuseum.org/public/collection/v1/objects/{i}', f'met_{i}.json')
        time.sleep(0.05)
        if o and o.get('isPublicDomain') and o.get('primaryImage'):
            out.append({'src': 'met', 'id': i, 'titre': o['title'], 'auteur': o.get('artistDisplayName') or o.get('culture'),
                        'date': o.get('objectDate'), 'deces': o.get('artistEndDate'), 'img': o['primaryImage'],
                        'notice': o.get('objectURL'), 'type': o.get('objectName'), 'q': q})
        if len(out) >= n: break
    return out
def cle(q, n=25):
    s = get('https://openaccess-api.clevelandart.org/api/artworks/?' + urllib.parse.urlencode({'q': q, 'has_image': 1, 'cc0': 1, 'limit': n}))
    out = []
    for o in (s or {}).get('data', []):
        im = (o.get('images') or {}).get('print') or (o.get('images') or {}).get('web') or {}
        cr = o.get('creators') or [{}]
        out.append({'src': 'cleveland', 'id': o['accession_number'], 'titre': o['title'], 'auteur': (cr[0] or {}).get('description') if cr else o.get('culture'),
                    'date': o.get('creation_date'), 'img': im.get('url'), 'notice': o.get('url'), 'type': o.get('type'),
                    'lic': o.get('share_license_status'), 'w': im.get('width'), 'h': im.get('height'), 'q': q, 'apiid': o['id']})
        json.dump(o, open(os.path.join(C, f'cle_{o["id"]}.json'), 'w'))
    return out
def aic(q, n=25):
    f = 'id,title,artist_display,date_display,image_id,is_public_domain,artwork_type_title,thumbnail'
    s = get('https://api.artic.edu/api/v1/artworks/search?' + urllib.parse.urlencode({'q': q, 'limit': n, 'fields': f,
            'query[term][is_public_domain]': 'true'}))
    out = []
    for o in (s or {}).get('data', []):
        if o.get('is_public_domain') and o.get('image_id'):
            t = o.get('thumbnail') or {}
            out.append({'src': 'aic', 'id': o['id'], 'titre': o['title'], 'auteur': o.get('artist_display'), 'date': o.get('date_display'),
                        'img': f"https://www.artic.edu/iiif/2/{o['image_id']}/full/3000,/0/default.jpg", 'notice': f"https://www.artic.edu/artworks/{o['id']}",
                        'type': o.get('artwork_type_title'), 'w': t.get('width'), 'h': t.get('height'), 'q': q})
    return out
if __name__ == '__main__':
    res = []
    for q in sys.argv[2:]:
        for fn in (met, cle, aic):
            try: r = fn(q)
            except Exception as e: print('ERR', fn.__name__, q, e); r = []
            res += r; print(f'{fn.__name__:9s} {q!r}: {len(r)}', flush=True)
    json.dump(res, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
