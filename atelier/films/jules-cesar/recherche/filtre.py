import json, re, sys
pat = re.compile(sys.argv[2], re.I); seen = set()
for f in sys.argv[1].split(','):
  for x in json.load(open(f)):
    k = (x['src'], x['id'])
    if k in seen: continue
    seen.add(k)
    t = x['titre'] or ''
    if pat.search(t):
        print(f"{x['src'][:3]} {str(x['id']):12s} {t[:80]:80s} | {(x['auteur'] or '')[:26]} | {(x['date'] or '')[:16]} | {x.get('type') or ''}"[:175].replace('\n',' '))
