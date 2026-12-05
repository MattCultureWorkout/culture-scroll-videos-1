"""Recherche Commons en file (une requête à la fois, Retry-After respecté).
cs.py requetes.txt  → recherche/res/<n>.json (titre, taille, licence, auteur, description, vignette 640 px)
Chaque ligne : nom|requête CirrusSearch."""
import json, os, re, subprocess, sys, time, urllib.parse
UA = 'CultureWorkoutVideoAtelier/1.0 (educational videos; github.com/MattCultureWorkout)'
API = 'https://commons.wikimedia.org/w/api.php'
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'res'); os.makedirs(R, exist_ok=True)
H = '/tmp/claude-0/cs_h.txt'
def curl(url, out=None):
    for a in range(12):
        args = ['curl', '-s', '-L', '-m', '120', '-A', UA, '-D', H, '-w', '%{http_code}', url]
        if out: args[1:1] = ['-o', out]
        r = subprocess.run(args, capture_output=True, text=True)
        code = r.stdout[-3:]
        if code == '200':
            return r.stdout[:-3] if not out else True
        h = open(H).read() if os.path.exists(H) else ''
        m = re.search(r'(?i)retry-after:\s*(\d+)', h); w = int(m.group(1)) if m else 20 * (a + 1)
        print(f'  {code} attente {w}s', flush=True); time.sleep(min(w, 600) + 2)
    return None
def api(p):
    t = curl(API + '?' + urllib.parse.urlencode(dict(p, format='json', formatversion=2)))
    return json.loads(t) if t else None
strip = lambda s: re.sub(r'<[^>]+>', '', s or '').replace('\n', ' ').strip()
for line in open(sys.argv[1]):
    line = line.strip()
    if not line or line.startswith('#'): continue
    name, q = line.split('|', 1)
    out = f'{R}/{name}.json'
    if os.path.exists(out): continue
    d = api({'action': 'query', 'generator': 'search', 'gsrsearch': q + ' filetype:bitmap', 'gsrnamespace': 6, 'gsrlimit': 40,
             'prop': 'imageinfo', 'iiprop': 'url|size|extmetadata', 'iiurlwidth': 640})
    res = []
    for p in (d or {}).get('query', {}).get('pages', []):
        ii = (p.get('imageinfo') or [{}])[0]; em = ii.get('extmetadata', {})
        g = lambda k: strip(em.get(k, {}).get('value', ''))
        res.append(dict(titre=p['title'], idx=p.get('index', 0), w=ii.get('width'), h=ii.get('height'), licence=g('LicenseShortName'),
                        auteur=g('Artist')[:120], date=g('DateTimeOriginal')[:40], desc=g('ImageDescription')[:300], thumb=ii.get('thumburl')))
    res.sort(key=lambda x: x['idx'])
    json.dump(res, open(out, 'w'), ensure_ascii=False, indent=0)
    print('ok', name, len(res), flush=True); time.sleep(4)
