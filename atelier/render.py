import os, sys, subprocess, time
import numpy as np
from PIL import Image
WORK = os.environ.get('CW_FILM', '/home/claude/work')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, WORK)
import film as F
from lib import W, H, FPS

OUT = os.environ.get('CW_OUT', f'{WORK}/out')
os.makedirs(OUT, exist_ok=True)

def prebuild():
    for k in getattr(F, 'MAPS', []):
        F.getmap(k)

def render_segment(args):
    idx, f0, f1 = args
    tmp = f'{OUT}/seg_{idx:03d}.tmp.mp4'
    fin = f'{OUT}/seg_{idx:03d}.mp4'
    if os.path.exists(fin):
        return fin
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for fi in range(f0, f1):
        fr = F.film.frame(fi / FPS, fi)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); rc = p.wait()
    if rc == 0:
        os.replace(tmp, fin)
    print(f'seg {idx} frames {f0}-{f1} done in {time.time()-t0:.0f}s', flush=True)
    return fin

if __name__ == '__main__':
    mode = sys.argv[1]
    prebuild()
    if mode == 'frames':
        for ts in sys.argv[2:]:
            t = float(ts)
            fr = F.film.frame(t, int(t * FPS))
            Image.fromarray(fr).save(f'{OUT}/f_{t:07.2f}.jpg', quality=90)
            print('saved', t)
    elif mode == 'video':
        nf = int(F.TOTAL * FPS)
        seg = int(sys.argv[2]) if len(sys.argv) > 2 else 300
        jobs = [(i, f0, min(nf, f0 + seg)) for i, f0 in enumerate(range(0, nf, seg))]
        from multiprocessing import Pool
        with Pool(int(os.environ.get('NPROC', 2))) as pool:
            files = pool.map(render_segment, jobs, chunksize=1)
        with open(f'{OUT}/list.txt', 'w') as f:
            for fn in files:
                f.write(f"file '{fn}'\n")
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-c', 'copy', f'{OUT}/video_silent.mp4'], check=True)
        print('frames', nf)
