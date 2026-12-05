"""dlb.py liste.txt : (ligne « Titre du fichier=base ») métadonnées et wikitexte en lot (1 requête API par 10 fichiers),
puis fichier ORIGINAL depuis upload.wikimedia.org (pas de génération de vignette), réduit localement à 3000 px au plus.
Écrit dl/<base>.jpg, .notice.json, .wikitext.txt (justificatifs) ; conserve l'empreinte sha1 de l'original."""
import json, os, re, subprocess, sys, time, urllib.parse, hashlib
from PIL import Image
UA = 'CultureWorkoutVideoAtelier/1.0 (educational videos; github.com/MattCultureWorkout)'
API = 'https://commons.wikimedia.org/w/api.php'
DL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'dl')
H = '/tmp/claude-0/dlb_h.txt'
def curl(url, out=None):
    for a in range(12):
        args = ['curl', '-s', '-L', '-m', '300', '-A', UA, '-D', H, '-w', '%{http_code}', url]
        if out: args[1:1] = ['-o', out]
        r = subprocess.run(args, capture_output=True, text=True); code = r.stdout[-3:]
        if code == '200': return r.stdout[:-3] if not out else True
        h = open(H).read() if os.path.exists(H) else ''
        m = re.search(r'(?i)retry-after:\s*(\d+)', h); w = int(m.group(1)) if m else 20 * (a + 1)
        print(f'  {code} attente {w}s', flush=True); time.sleep(min(w, 600) + 2)
    return None
pairs = [l.strip().rsplit('=', 1) for l in open(sys.argv[1]) if l.strip() and not l.startswith('#')]
pairs = [(t, b) for t, b in pairs if not os.path.exists(f'{DL}/{b}.jpg')]
for i in range(0, len(pairs), 10):
    grp = pairs[i:i + 10]
    d = json.loads(curl(API + '?' + urllib.parse.urlencode({'action': 'query', 'titles': '|'.join('File:' + t for t, _ in grp),
        'prop': 'imageinfo|revisions', 'iiprop': 'url|size|extmetadata|sha1|mime', 'rvprop': 'content|ids|timestamp', 'rvslots': 'main',
        'format': 'json', 'formatversion': 2})))
    norm = {n['from']: n['to'] for n in d['query'].get('normalized', [])}
    pages = {p['title']: p for p in d['query']['pages']}
    for t, base in grp:
        tt = 'File:' + t; p = pages.get(norm.get(tt, tt))
        if not p or 'imageinfo' not in p: print('ABSENT', t); continue
        ii = p['imageinfo'][0]
        raw = f'{DL}/{base}.orig'
        # le serveur des originaux limite fortement le débit : vignette standard 3 840 px (ou l'original s'il est plus petit)
        p_ = urllib.parse.quote(urllib.parse.unquote(ii['url'].split('/commons/')[1]), safe='/'); fnm = p_.split('/')[-1]
        src = f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{p_}/3840px-{fnm}'
        if fnm.lower().endswith(('.tif', '.tiff', '.webp')): src += '.jpg'
        if not curl(src, raw): print('ÉCHEC', t); continue
        sha = hashlib.sha1(open(raw, 'rb').read()).hexdigest()
        im = Image.open(raw); im.load(); im = im.convert('RGB')
        if max(im.size) > 3000:
            s = 3000 / max(im.size); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        im.save(f'{DL}/{base}.jpg', quality=93); os.remove(raw)
        json.dump({'titre': tt, 'page': 'https://commons.wikimedia.org/wiki/' + urllib.parse.quote(tt.replace(' ', '_')), 'url_fichier': src,
                   'url_original': ii['url'], 'resolution_origine': [ii['width'], ii['height']], 'sha1_original': ii.get('sha1'),
                   'sha1_verifie': sha == ii.get('sha1'), 'telechargement': 'rendu standard 3 840 px du même fichier (serveur de vignettes Wikimedia)', 'reduction_locale': f'{im.width}×{im.height}',
                   'extmetadata': ii.get('extmetadata'), 'revision': {k: p['revisions'][0][k] for k in ('revid', 'timestamp')}},
                  open(f'{DL}/{base}.notice.json', 'w'), ensure_ascii=False, indent=1)
        open(f'{DL}/{base}.wikitext.txt', 'w').write(p['revisions'][0]['slots']['main']['content'])
        print('ok', base, ii['width'], ii['height'], '3840', flush=True); time.sleep(1)
