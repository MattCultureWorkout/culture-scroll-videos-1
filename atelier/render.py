"""Rendu des images et de la vidéo.

  python3 render.py frames 12.5 40      images de contrôle
  python3 render.py inventaire          relevé rapide des ressources (sans vidéo) → $OUT/inventaire.json
  python3 render.py video 300           rendu complet en segments → $OUT/video_silent.mp4 + $OUT/usage.json

Chaque segment est accompagné de seg_XXX.usage.json : les fichiers chargés (avec empreinte SHA-256) et les textes
affichés par le processus qui l'a rendu. controle.py s'en sert pour le contrôle des droits avant export.
"""
import json, os, sys, subprocess, time
import numpy as np
from PIL import Image
WORK = os.environ.get('CW_FILM', '/home/claude/work')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, WORK)
import film as F
import lib
from lib import W, H, FPS

OUT = os.environ.get('CW_OUT', f'{WORK}/out')
os.makedirs(OUT, exist_ok=True)


def prebuild():
    for k in getattr(F, 'MAPS', []):
        F.getmap(k)


def write_usage(path):
    with open(path + '.tmp', 'w') as f:
        json.dump(lib.usage_snapshot(), f, ensure_ascii=False)
    os.replace(path + '.tmp', path)


def render_segment(args):
    idx, f0, f1 = args
    tmp = f'{OUT}/seg_{idx:03d}.tmp.mp4'
    fin = f'{OUT}/seg_{idx:03d}.mp4'
    use = f'{OUT}/seg_{idx:03d}.usage.json'
    if os.path.exists(fin) and os.path.exists(use):
        return fin
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for fi in range(f0, f1):
        lib.T_NOW[0] = fi / FPS
        fr = F.film.frame(fi / FPS, fi)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); rc = p.wait()
    if rc == 0:
        write_usage(use)          # relevé du processus (sur-ensemble des ressources du segment)
        os.replace(tmp, fin)
    print(f'seg {idx} frames {f0}-{f1} done in {time.time()-t0:.0f}s', flush=True)
    return fin


def sample_times():
    """Instants couvrant chaque plan, chaque incrustation et toute la durée (pas de 1,5 s)."""
    ts = set(round(x * 1.5, 2) for x in range(int(F.TOTAL / 1.5) + 1))
    for s in F.film.shots:
        ts.update({round(s.t0 + 0.05, 2), round((s.t0 + s.t1) / 2, 2), round(max(s.t0, s.t1 - 0.05), 2)})
    for o in F.film.overlays:
        ts.add(round((o.t0 + o.t1) / 2, 2))
    return sorted(t for t in ts if 0 <= t < F.TOTAL)


def merge_usage(paths):
    res, txt = {}, set()
    for p in paths:
        d = json.load(open(p))
        for r in d['ressources']:
            k = (r['chemin'], r['sha256'])
            if k in res and res[k].get('t') is not None and (r.get('t') is None or r['t'] > res[k]['t']):
                continue
            res[k] = r
        txt.update(d['textes'])
    return {'ressources': sorted(res.values(), key=lambda r: r['chemin']), 'textes': sorted(txt)}


def plans():
    """Plans d'images avec leurs instants (registre par scène, Guidelines § 11.2)."""
    from engine import SCENE_START
    def scene(t):
        return max((k for k, v in SCENE_START.items() if v <= t + 1e-6), key=lambda k: SCENE_START[k], default='intro')
    out = []
    for s in F.film.shots:
        if hasattr(s, 'name'):
            out.append({'image': s.name, 't0': round(s.t0, 2), 't1': round(s.t1, 2), 'scene': scene(s.t0), 'credit': s.credit})
    return out


if __name__ == '__main__':
    mode = sys.argv[1]
    prebuild()
    if mode == 'frames':
        for ts in sys.argv[2:]:
            t = float(ts)
            fr = F.film.frame(t, int(t * FPS))
            Image.fromarray(fr).save(f'{OUT}/f_{t:07.2f}.jpg', quality=90)
            print('saved', t)
    elif mode == 'inventaire':
        ts = sample_times()
        t0 = time.time()
        for t in ts:
            lib.T_NOW[0] = t
            F.film.frame(t, int(t * FPS))
        d = lib.usage_snapshot()
        d['instants'] = len(ts)
        d['plans'] = plans()
        json.dump(d, open(f'{OUT}/inventaire.json', 'w'), ensure_ascii=False)
        print(f'inventaire : {len(ts)} instants, {len(d["ressources"])} ressources, {time.time()-t0:.0f}s')
    elif mode == 'vignette':
        # vignette indépendante (Guidelines § 7) : film.py définit VIGNETTE(fr) qui dessine sur une image 1080×1920
        if not hasattr(F, 'VIGNETTE'):
            raise SystemExit('film.py ne définit pas VIGNETTE')
        lib.T_NOW[0] = None
        fr = np.zeros((H, W, 3), np.float32)
        F.VIGNETTE(fr)
        Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)).save(f'{OUT}/vignette.jpg', quality=92)
        write_usage(f'{OUT}/vignette.usage.json')
        print('vignette', f'{OUT}/vignette.jpg')
    elif mode == 'video':
        nf = int(F.TOTAL * FPS)
        seg = int(sys.argv[2]) if len(sys.argv) > 2 else 300
        jobs = [(i, f0, min(nf, f0 + seg)) for i, f0 in enumerate(range(0, nf, seg))]
        from multiprocessing import Pool
        with Pool(int(os.environ.get('NPROC', 2))) as pool:
            files = pool.map(render_segment, jobs, chunksize=1)
        uses = [f.replace('.mp4', '.usage.json') for f in files]
        missing = [u for u in uses if not os.path.exists(u)]
        if missing:
            raise SystemExit('segments sans relevé de ressources : ' + ', '.join(missing))
        with open(f'{OUT}/list.txt', 'w') as f:
            for fn in files:
                f.write(f"file '{fn}'\n")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-c', 'copy', f'{OUT}/video_silent.mp4'], check=True)
        u = merge_usage(uses)
        u['segments'] = len(files)
        u['plans'] = plans()
        json.dump(u, open(f'{OUT}/usage.json', 'w'), ensure_ascii=False)
        print('frames', nf, '— ressources relevées :', len(u['ressources']))
