"""Openverse (API anonyme) : ov.py requetes.txt → recherche/ov/<nom>.json + vignettes (thumbs/ov_<id>.jpg). Licences CC0 et CC BY seulement."""
import json, os, re, subprocess, sys, time, urllib.parse
D = os.path.dirname(os.path.abspath(__file__)); R = f'{D}/ov'; T = f'{D}/../thumbs'; os.makedirs(R, exist_ok=True)
def get(url, out=None):
    args = ['curl', '-s', '-m', '60', '-D', '/tmp/claude-0/ov_h.txt', '-w', '%{http_code}', url] + (['-o', out] if out else [])
    r = subprocess.run(args, capture_output=True, text=True); code = r.stdout[-3:]
    h = open('/tmp/claude-0/ov_h.txt').read()
    m = re.search(r'anon_sustained:\s*(\d+)', h.split('available-anon_sustained')[-1]) if 'available-anon_sustained' in h else None
    return code, (r.stdout[:-3] if not out else None), h
for line in open(sys.argv[1]):
    line = line.strip()
    if not line or line.startswith('#'): continue
    name, q = line.split('|', 1)
    out = f'{R}/{name}.json'
    if os.path.exists(out): continue
    code, body, h = get('https://api.openverse.org/v1/images/?' + urllib.parse.urlencode({'q': q, 'license': 'cc0,by', 'page_size': 30, 'mature': 'false'}))
    av = re.findall(r'x-ratelimit-available-anon_sustained:\s*(\d+)', h)
    if code != '200': print('ERREUR', code, name, av, flush=True); break
    d = json.loads(body); res = []
    for r in d.get('results', []):
        res.append({k: r.get(k) for k in ('id', 'title', 'creator', 'license', 'license_version', 'source', 'foreign_landing_url', 'url', 'width', 'height', 'thumbnail', 'attribution')})
    json.dump(res, open(out, 'w'), ensure_ascii=False, indent=0)
    for r in res:
        tp = f'{T}/ov_{r["id"]}.jpg'
        if not os.path.exists(tp): subprocess.run(['curl', '-s', '-m', '30', '-o', tp, r['thumbnail']])
    print('ok', name, len(res), 'quota restant', av, flush=True); time.sleep(2)
