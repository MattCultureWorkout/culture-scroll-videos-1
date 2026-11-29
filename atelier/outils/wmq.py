"""File d'attente Wikimedia (une requête à la fois, cadence lente) : lit queue.txt, écrit log.txt.
Lignes : S|requête   ou   D|/chemin/dest.jpg|Nom de fichier.jpg|largeur(optionnelle)   ou   C|Category:Nom"""
import os, sys, time, subprocess, json
sys.path.insert(0, '/home/claude/tools')
import commons, cq
Q, LOG, DONE = '/home/claude/tools/queue.txt', '/home/claude/tools/log.txt', '/home/claude/tools/done.txt'
UA = commons.UA
def log(s):
    with open(LOG, 'a') as f: f.write(s + '\n')
def done_set():
    return set(open(DONE).read().splitlines()) if os.path.exists(DONE) else set()
def fetch(url, dest):
    for a in range(4):
        r = subprocess.run(['curl', '-s', '-f', '-L', '-m', '180', '-A', UA, '-o', dest + '.part', '-w', '%{http_code}', url], capture_output=True, text=True)
        if r.returncode == 0:
            os.replace(dest + '.part', dest); return 'ok'
        if r.stdout == '404':
            return '404'
        time.sleep(60)
    return 'fail ' + r.stdout
while True:
    lines = [l.rstrip('\n') for l in open(Q)] if os.path.exists(Q) else []
    todo = [l for l in lines if l.strip() and l not in done_set()]
    if not todo:
        time.sleep(5); continue
    l = todo[0]; p = l.split('|')
    try:
        if p[0] == 'S':
            d = cq.call({'action': 'query', 'list': 'search', 'srsearch': p[1], 'srnamespace': 6, 'srlimit': 15})
            titles = [x['title'] for x in d['query']['search']]
            time.sleep(4)
            log('##### ' + p[1])
            if titles:
                for t in cq.info(titles):
                    log(f'{t[1]}x{t[2]} | {t[0][5:]} | {t[3]} | {t[4]} | {t[5]} | {t[6][:80]}')
        elif p[0] == 'C':
            d = cq.call({'action': 'query', 'list': 'categorymembers', 'cmtitle': p[1], 'cmtype': 'file', 'cmlimit': 200})
            titles = [x['title'] for x in d['query']['categorymembers']]
            log('##### ' + p[1])
            for i in range(0, len(titles), 40):
                time.sleep(4)
                for t in cq.info(titles[i:i + 40]):
                    log(f'{t[1]}x{t[2]} | {t[0][5:]} | {t[3]} | {t[4]} | {t[5]} | {t[6][:80]}')
        elif p[0] == 'D':
            dest, name = p[1], p[2]
            w = p[3].strip() if len(p) > 3 and p[3].strip() else None
            if os.path.exists(dest) and os.path.getsize(dest) > 0:
                res = 'have'
            else:
                res = fetch(commons.url(name, w), dest)
                if res == '404' and w:
                    res = fetch(commons.url(name), dest)
            log(f'DL {res} {os.path.basename(dest)} <- {name}')
            if res.startswith('fail'):
                with open(Q, 'a') as fq: fq.write(l + '|\n' if not l.endswith('|') else l + ' \n')
    except SystemExit as e:
        log(f'ERR {l} {e}')
    except Exception as e:
        log(f'ERR {l} {e!r}')
    with open(DONE, 'a') as f: f.write(l + '\n')
    time.sleep(12)
