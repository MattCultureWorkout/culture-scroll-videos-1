"""dlr.py liste.txt (« Titre=base ») : sans l'API (saturée) — wikitexte brut de la page du fichier (index.php?action=raw),
métadonnées relevées lors de la recherche (th/index.json), image au rendu standard 3 840 px du serveur de vignettes,
ramenée à la largeur d'origine si besoin puis à 3 000 px au plus. Écrit dl/<base>.jpg, .notice.json, .wikitext.txt."""
import json, os, re, subprocess, sys, time, urllib.parse
from PIL import Image
UA = 'CultureWorkoutVideoAtelier/1.0 (educational videos; github.com/MattCultureWorkout)'
D = os.path.dirname(os.path.abspath(__file__)); DL = os.path.join(os.path.dirname(D), 'dl'); os.makedirs(DL, exist_ok=True)
IDX = {v['titre']: v for v in json.load(open(f'{D}/th/index.json')).values()}
def curl(url, out):
    for a in range(6):
        r = subprocess.run(['curl', '-s', '-L', '-m', '200', '-A', UA, '-o', out, '-w', '%{http_code}', url], capture_output=True, text=True)
        if r.stdout == '200': return True
        print('  ', r.stdout, 'attente', 30 * (a + 1), url[:90], flush=True); time.sleep(30 * (a + 1))
    return False
for line in open(sys.argv[1]):
    if not line.strip() or line.startswith('#'): continue
    t, base = line.strip().rsplit('=', 1)
    if os.path.exists(f'{DL}/{base}.jpg'): continue
    it = IDX.get('File:' + t)
    if not it: print('PAS DANS L’INDEX', t); continue
    tt = 'File:' + t.replace(' ', '_')
    if not curl('https://commons.wikimedia.org/w/index.php?' + urllib.parse.urlencode({'title': tt, 'action': 'raw'}), f'{DL}/{base}.wikitext.txt'):
        print('ÉCHEC wikitexte', t); continue
    src = re.sub(r'([/-])960px-', r'\g<1>3840px-', it['thumb'].split('?')[0])
    if not curl(src, f'{DL}/{base}.tmp'): print('ÉCHEC image', t); continue
    im = Image.open(f'{DL}/{base}.tmp'); im.load(); im = im.convert('RGB'); recu = im.size
    w0 = it['w'] if it['w'] >= it['h'] else it['w']
    if im.width > it['w']:                       # jamais d'agrandissement : ramené à la taille d'origine
        im = im.resize((it['w'], it['h']), Image.LANCZOS)
    if max(im.size) > 3000:
        s = 3000 / max(im.size); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im.save(f'{DL}/{base}.jpg', quality=93); os.remove(f'{DL}/{base}.tmp')
    wt = open(f'{DL}/{base}.wikitext.txt').read()
    json.dump({'titre': 'File:' + t, 'page': 'https://commons.wikimedia.org/wiki/' + urllib.parse.quote(tt), 'url_fichier': src,
               'resolution_origine': [it['w'], it['h']], 'image_recue': list(recu), 'image_conservee': list(im.size),
               'releve_recherche_api': {k: it[k] for k in ('licence', 'auteur', 'date', 'desc')},
               'licence_wikitexte': re.findall(r'\{\{\s*((?:cc-[^}|]+|CC-zero|cc0|Cc-zero|PD-[^}|]+|self\|[^}]+|Flickrreview[^}]*|LicenseReview[^}]*))', wt, re.I),
               'date_releve': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())},
              open(f'{DL}/{base}.notice.json', 'w'), ensure_ascii=False, indent=1)
    print('ok', base, it['licence'], it['w'], it['h'], '→', im.size, flush=True); time.sleep(1)
