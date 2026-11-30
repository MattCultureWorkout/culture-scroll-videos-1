"""Télécharge des fichiers Commons (≤3000 px) + métadonnées et wikitexte (justificatifs). Une requête à la fois, Retry-After respecté."""
import json, os, re, subprocess, sys, time, urllib.parse
UA = 'CultureWorkoutVideoAtelier/1.0 (educational videos; github.com/MattCultureWorkout)'
API = 'https://commons.wikimedia.org/w/api.php'
DL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'dl')
def curl(url, out=None):
    for a in range(10):
        args = ['curl', '-s', '-L', '-m', '200', '-A', UA, '-D', '/tmp/claude-0/h.txt', '-w', '%{http_code}', url]
        if out: args[1:1] = ['-o', out]
        r = subprocess.run(args, capture_output=True, text=True)
        code = r.stdout[-3:]
        if code == '200':
            if not out: return r.stdout[:-3]
            try:
                from PIL import Image; Image.open(out).verify(); return True
            except Exception: print('  fichier invalide', flush=True)
        h = open('/tmp/claude-0/h.txt').read() if os.path.exists('/tmp/claude-0/h.txt') else ''
        m = re.search(r'(?i)retry-after:\s*(\d+)', h); w = int(m.group(1)) if m else 30 * (a + 1)
        print(f'  {code} attente {w}s', flush=True); time.sleep(min(w, 600) + 2)
    return None
def api(p):
    return json.loads(curl(API + '?' + urllib.parse.urlencode(dict(p, format='json', formatversion=2))))
for title, base in [a.rsplit('=', 1) for a in sys.argv[1:]]:
    out = os.path.join(DL, base + '.jpg')
    if os.path.exists(out): print('déjà', base); continue
    t = 'File:' + title
    d = api({'action': 'query', 'titles': t, 'prop': 'imageinfo|revisions', 'iiprop': 'url|size|extmetadata|sha1|mime', 'iiurlwidth': 3000,
             'rvprop': 'content|ids|timestamp', 'rvslots': 'main', 'redirects': 1})
    p = d['query']['pages'][0]
    if 'imageinfo' not in p: print('ABSENT', title, json.dumps(p)[:200]); continue
    ii = p['imageinfo'][0]
    url = ii['url'] if ii['width'] <= 3000 else ii['thumburl']
    time.sleep(3)
    if not curl(url, out + '.part'): print('ÉCHEC', title); continue
    os.replace(out + '.part', out)
    json.dump({'titre': t, 'page': 'https://commons.wikimedia.org/wiki/' + urllib.parse.quote(t.replace(' ', '_')), 'url_fichier': url,
               'url_original': ii['url'], 'resolution_origine': [ii['width'], ii['height']], 'sha1_original': ii.get('sha1'),
               'extmetadata': ii.get('extmetadata'), 'revision': {k: p['revisions'][0][k] for k in ('revid', 'timestamp')}},
              open(os.path.join(DL, base + '.notice.json'), 'w'), ensure_ascii=False, indent=1)
    open(os.path.join(DL, base + '.wikitext.txt'), 'w').write(p['revisions'][0]['slots']['main']['content'])
    print('ok', base, ii['width'], ii['height'], flush=True); time.sleep(5)
