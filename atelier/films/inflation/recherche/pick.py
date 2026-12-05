"""pick.py motif1 motif2 ... : télécharge les vignettes des fichiers dont le titre contient un motif (res/*.json),
une à la fois ; s'arrête au premier 429. Écrit th/<n>.jpg et th/index.json."""
import json, glob, os, sys, subprocess, re, time
D = os.path.dirname(os.path.abspath(__file__)); idx_p = f'{D}/th/index.json'
idx = json.load(open(idx_p)) if os.path.exists(idx_p) else {}
seen = {v['titre'] for v in idx.values()}
for f in sorted(glob.glob(f'{D}/res/*.json')):
    for it in json.load(open(f)):
        t = it['titre']
        if t in seen or not any(m.lower() in t.lower() for m in sys.argv[1:]): continue
        L = it.get('licence', '')
        if any(x in L for x in ('SA', 'NC', 'ND')) or not L or not it.get('thumb'): continue
        n = f'{len(idx):03d}'
        r = subprocess.run(['curl', '-s', '-m', '60', '-A', 'CultureWorkoutVideoAtelier/1.0 (educational videos)', '-o', f'{D}/th/{n}.jpg',
                            '-w', '%{http_code}', it['thumb']], capture_output=True, text=True)
        if r.stdout != '200':
            print('arrêt', r.stdout, t); json.dump(idx, open(idx_p, 'w'), ensure_ascii=False, indent=0); sys.exit(1)
        idx[n] = it; seen.add(t); print(n, L, it['w'], it['h'], t[5:80], flush=True); time.sleep(1)
json.dump(idx, open(idx_p, 'w'), ensure_ascii=False, indent=0)
