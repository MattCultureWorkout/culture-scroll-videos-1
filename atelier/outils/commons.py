"""Télécharge un fichier de Wikimedia Commons par son nom exact : python3 commons.py "Nom du fichier.jpg" dest.jpg [largeur]"""
import hashlib, sys, subprocess, time, urllib.parse
UA = 'CultureWorkoutVideoAtelier/1.0 (educational videos; github.com/MattCultureWorkout)'
def url(name, width=None):
    n = name.replace(' ', '_')
    h = hashlib.md5(n.encode()).hexdigest()
    q = urllib.parse.quote(n)
    if width:
        return f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{width}px-{q}'
    return f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}'
def get(name, dest, width=None):
    for attempt in range(3):
        r = subprocess.run(['curl', '-s', '-f', '-L', '-m', '120', '-A', UA, '-o', dest, '-w', '%{http_code}', url(name, width)], capture_output=True, text=True)
        if r.returncode == 0:
            return True
        print('  http', r.stdout, name, flush=True)
        if r.stdout in ('429', '503'):
            time.sleep(8 * (attempt + 1)); continue
        return False
    return False
if __name__ == '__main__':
    ok = get(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    print('ok' if ok else 'FAIL', sys.argv[1])
