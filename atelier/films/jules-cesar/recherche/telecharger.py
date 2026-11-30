"""Télécharge des candidats musées (3000 px max) dans dl/ + notice JSON (justificatif). Usage : telecharger.py src:id ..."""
import json, os, sys, time, urllib.request, glob
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
D = os.path.dirname(os.path.abspath(__file__)); DL = os.path.join(os.path.dirname(D), 'dl'); C = os.path.join(D, 'cache')
UA = {'User-Agent': 'culture-scroll-atelier/1.0'}
def get(url):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r: return r.read()
        except Exception as e:
            print('  retry', url[:80], e); time.sleep(5 * (k + 1))
    return None
idx = {}
for f in glob.glob(os.path.join(D, 'r*.json')):
    for x in json.load(open(f)): idx[f"{x["src"]}:{x["id"]}"] = x; idx[f"{x["src"][:3]}:{x["id"]}"] = x
for key in sys.argv[1:]:
    x = idx[key]; base = f"{x['src']}_{str(x['id']).replace('.', '-')}"
    out = os.path.join(DL, base + '.jpg')
    if os.path.exists(out): print('déjà', out); continue
    url = x['img']
    if x['src'] == 'met': notice = json.load(open(os.path.join(C, f"met_{x['id']}.json")))
    elif x['src'] == 'cleveland': notice = json.load(open(os.path.join(C, f"cle_{x['apiid']}.json")))
    else:
        notice = json.loads(get(f"https://api.artic.edu/api/v1/artworks/{x['id']}") or b'{}')
    b = get(url)
    if not b and x['src'] == 'aic': b = get(url.replace('/full/3000,/', '/full/full/'))
    if not b: print('ÉCHEC', key); continue
    open(out + '.orig', 'wb').write(b)
    im = Image.open(out + '.orig'); ow, oh = im.size
    im = im.convert('RGB')
    if max(im.size) > 3000: im.thumbnail((3000, 3000), Image.LANCZOS)
    im.save(out, quality=92); os.remove(out + '.orig')
    json.dump({'cle': key, 'url_fichier': url, 'resolution_origine': [ow, oh], 'resolution_stockee': im.size, 'notice': notice},
              open(os.path.join(DL, base + '.notice.json'), 'w'), ensure_ascii=False, indent=1)
    print('ok', base, (ow, oh), '→', im.size); time.sleep(0.3)
