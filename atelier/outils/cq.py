"""Recherche Commons : cq.py search "requête" [n]  |  cq.py cat "Category:..." [n]  |  cq.py get "File:..." dest.jpg [largeur_max]"""
import json, re, subprocess, sys, time, urllib.parse
UA = 'CultureWorkoutVideoAtelier/1.0 (educational videos; github.com/MattCultureWorkout)'
API = 'https://commons.wikimedia.org/w/api.php'
def call(params):
    params = dict(params, format='json', formatversion=2)
    u = API + '?' + urllib.parse.urlencode(params)
    for a in range(8):
        r = subprocess.run(['curl', '-s', '-m', '30', '-A', UA, u], capture_output=True, text=True)
        try:
            return json.loads(r.stdout)
        except Exception:
            time.sleep(45)
    raise SystemExit('API error: ' + r.stdout[:200])
def strip(s):
    return re.sub(r'<[^>]+>', '', s or '').replace('\n', ' ').strip()
def info(titles):
    d = call({'action': 'query', 'titles': '|'.join(titles), 'prop': 'imageinfo', 'iiprop': 'url|size|extmetadata|mime'})
    out = []
    for p in d['query']['pages']:
        ii = (p.get('imageinfo') or [{}])[0]
        em = ii.get('extmetadata', {})
        g = lambda k: strip(em.get(k, {}).get('value', ''))[:90]
        out.append((p['title'], ii.get('width'), ii.get('height'), g('Artist'), g('DateTimeOriginal'), g('LicenseShortName'), g('ImageDescription')))
    return out
def show(titles):
    for i in range(0, len(titles), 40):
        for t in info(titles[i:i + 40]):
            print(f'{t[1]}x{t[2]} | {t[0][5:]} | {t[3]} | {t[4]} | {t[5]} | {t[6][:80]}')
        time.sleep(1)
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'search':
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 20
        d = call({'action': 'query', 'list': 'search', 'srsearch': sys.argv[2], 'srnamespace': 6, 'srlimit': n})
        show([x['title'] for x in d['query']['search']])
    elif cmd == 'cat':
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 100
        d = call({'action': 'query', 'list': 'categorymembers', 'cmtitle': sys.argv[2], 'cmtype': 'file', 'cmlimit': n})
        show([x['title'] for x in d['query']['categorymembers']])
    elif cmd == 'get':
        t = sys.argv[2] if sys.argv[2].startswith('File:') else 'File:' + sys.argv[2]
        wmax = int(sys.argv[4]) if len(sys.argv) > 4 else 3000
        d = call({'action': 'query', 'titles': t, 'prop': 'imageinfo', 'iiprop': 'url|size', 'iiurlwidth': wmax})
        ii = d['query']['pages'][0]['imageinfo'][0]
        url = ii['url'] if ii['width'] <= wmax else ii.get('thumburl', ii['url'])
        for a in range(4):
            r = subprocess.run(['curl', '-s', '-f', '-L', '-m', '180', '-A', UA, '-o', sys.argv[3], '-w', '%{http_code}', url], capture_output=True, text=True)
            if r.returncode == 0:
                print('ok', sys.argv[3], ii['width'], ii['height']); break
            print('  retry', r.stdout); time.sleep(10 * (a + 1))
        else:
            print('FAIL', t)
        time.sleep(1.5)
