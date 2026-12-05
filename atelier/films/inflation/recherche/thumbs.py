"""Vignettes 640 px des résultats Commons (licences admises seulement), une à la fois, Retry-After respecté. Boucle jusqu'à fin des recherches."""
import glob, hashlib, json, os, re, subprocess, time
D = os.path.dirname(os.path.abspath(__file__)); T = f'{D}/../thumbs'
UA = 'CultureWorkoutVideoAtelier/1.0 (educational videos; github.com/MattCultureWorkout)'
OK = lambda l: l and not re.search(r'SA|NC|ND', l) and re.search(r'CC0|CC BY|Public domain|PD', l)
def key(t): return hashlib.md5(t.encode()).hexdigest()[:12]
while True:
    todo = []
    for f in sorted(glob.glob(f'{D}/res/*.json'), key=os.path.getmtime):
        for x in json.load(open(f)):
            p = f'{T}/c_{key(x["titre"])}.jpg'
            if OK(x['licence']) and x.get('thumb') and not os.path.exists(p): todo.append((x['thumb'], p))
    if not todo:
        if not subprocess.run(['pgrep', '-f', 'cs.py'], capture_output=True).stdout: break
        time.sleep(30); continue
    for u, p in todo:
        for a in range(8):
            r = subprocess.run(['curl', '-s', '-m', '60', '-A', UA, '-D', '/tmp/claude-0/th_h.txt', '-o', p + '.part', '-w', '%{http_code}', u], capture_output=True, text=True)
            if r.stdout == '200': os.replace(p + '.part', p); break
            h = open('/tmp/claude-0/th_h.txt').read(); m = re.search(r'(?i)retry-after:\s*(\d+)', h)
            w = int(m.group(1)) if m else 15 * (a + 1); print(r.stdout, 'attente', w, flush=True); time.sleep(min(w, 600) + 1)
        time.sleep(1)
