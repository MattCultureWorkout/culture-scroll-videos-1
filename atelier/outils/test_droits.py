"""Tests de bout en bout du contrôle des droits, sur un mini-film de quelques secondes et une copie de la bibliothèque.

  python3 outils/test_droits.py          (≈ 1 min 30 ; ne modifie ni la vraie bibliothèque ni les films)
"""
import json, os, shutil, subprocess, sys, wave
import numpy as np

ATELIER = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, ATELIER)
import biblio as _B                      # emplacement réel : dépôt culture-scroll-bibliotheque (ou CW_BIBLIO)
REAL_BIB = _B.BIB
T = '/tmp/cw_test_droits'
BIB, FILM = f'{T}/bibliotheque', f'{T}/essai'
PY = sys.executable
RESULTS = []


def sh(args, env_extra=None, ok=(0,)):
    env = dict(os.environ, CW_BIBLIO=BIB, CW_FILM=FILM, CW_CODE=ATELIER, **(env_extra or {}))
    r = subprocess.run(args, env=env, capture_output=True, text=True)
    if r.returncode not in ok:
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit(f'échec : {" ".join(args)}')
    return r


def check(nom, cond, detail=''):
    RESULTS.append((nom, cond))
    print(('OK    ' if cond else 'ÉCHEC ') + nom + (f' — {detail}' if detail and not cond else ''))


def wav(path, sec, sr, ch=1, f=220.0):
    t = np.arange(int(sec * sr)) / sr
    x = (0.3 * np.sin(2 * np.pi * f * t)).astype(np.float32)
    if ch == 2:
        x = np.stack([x, x], 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def h(p):
    import hashlib
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


FILM_PY = '''import os, sys
sys.path.insert(0, os.environ['CW_CODE'])
from lib import *
from engine import *
from kit import to_f
SHOTS = os.environ.get('TEST_SHOTS', 'reveil_arcole.jpg,david_aigles.jpg').split(',')
EU = load_geo(f'{WORK}/europe1792.geojson')
MENTION = os.environ.get('TEST_MENTION', 'Carte animée · frontières d’après Cliopatria (CC BY 4.0)')
RETENIR = os.environ.get('TEST_RETENIR', 'Ce qu’il faut retenir.')
n = len(SHOTS); d = TOTAL / (n + 1)
shots = [ImgShot(i * d, (i + 1) * d, s, credit=f'Crédit · {s}') for i, s in enumerate(SHOTS)]
shots.append(FuncShot(n * d, TOTAL, lambda t, s: np.zeros((H, W, 3), np.float32), credit=MENTION))
ovs = [Overlay(0.2, TOTAL, credit_fn(RETENIR))]
def VIGNETTE(fr):
    fr[:] = to_f(treat('reveil_arcole.jpg', 'sepia', 1400).resize((W, H)))
    draw_text_rgba('ESSAI', font('cinzel9', 120))
film = Film(shots, ovs, build_chunks())
'''


def preparer():
    shutil.rmtree(T, ignore_errors=True)
    os.makedirs(f'{BIB}', exist_ok=True)
    shutil.copy2(f'{REAL_BIB}/registre.csv', f'{BIB}/registre.csv')
    shutil.copytree(f'{REAL_BIB}/preuves', f'{BIB}/preuves')
    if os.path.isdir(f'{REAL_BIB}/fichiers'):
        os.symlink(f'{REAL_BIB}/fichiers', f'{BIB}/fichiers')
    mg = _B.magasins()                   # les magasins réels, désignés par leur chemin absolu (lecture seule)
    for k, v in mg.items():
        if k != 'courant':
            v['local'] = _B.local_magasin(v)
    if mg:
        json.dump(mg, open(f'{BIB}/magasins.json', 'w'), ensure_ascii=False, indent=1)
    os.makedirs(f'{FILM}/vo')
    open(f'{FILM}/script.py', 'w').write("SCENES = [('intro', ['Essai du contrôle des droits.'])]\nSPOKEN = {}\n")
    open(f'{FILM}/film.py', 'w').write(FILM_PY)
    wav(f'{FILM}/vo/intro.wav', 1.6, 24000)
    json.dump({'intro': {'dur': 1.6, 'words': [{'w': w, 's': 0.2 + 0.3 * i, 'e': 0.45 + 0.3 * i, 'sent': 0}
                                                for i, w in enumerate('Essai du contrôle des droits.'.split())]}},
              open(f'{FILM}/vo/timing.json', 'w'))
    import hashlib
    json.dump({'moteur': 'azure', 'voix': 'fr-FR-VivienneMultilingualNeural', 'offre': 'S0', 'debit': 'naturel',
               'texte_vocal': {'intro': ['Essai du contrôle des droits.', 'Ce qu’il faut retenir.']},
               'sha256_voix': hashlib.sha256(b'azure-tts:fr-FR-VivienneMultilingualNeural:S0').hexdigest(),
               'fichiers': {'intro.wav': h(f'{FILM}/vo/intro.wav')}}, open(f'{FILM}/vo/meta.json', 'w'))
    wav(f'{FILM}/music_raw.wav', 9, 44100, 2, 110)
    sf2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
    json.dump({'banque_de_sons': sf2, 'sha256_banque': h(sf2), 'partition': 'score.py',
               'sha256_musique': h(f'{FILM}/music_raw.wav')}, open(f'{FILM}/music_meta.json', 'w'))
    wav(f'{FILM}/mix.wav', 9, 44100, 2, 330)
    sh([PY, f'{ATELIER}/biblio.py', 'extraire', FILM, 'ILL-0003', 'ART-0012', 'ART-0018'])
    shutil.copy2(fichier('MAP-0006'), f'{FILM}/europe1792.geojson')


def fichier(rid):
    return sh([PY, f'{ATELIER}/biblio.py', 'chemin', rid]).stdout.strip()


def statut(rep_json):
    return json.load(open(rep_json))['statut']


def rendre(out, env=None):
    sh([PY, f'{ATELIER}/render.py', 'video', '120'], dict(env or {}, CW_OUT=out))
    sh([PY, f'{ATELIER}/render.py', 'vignette'], dict(env or {}, CW_OUT=out))
    mp4 = f'{out}/essai.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{out}/video_silent.mp4', '-i', f'{FILM}/mix.wav',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-shortest', mp4], check=True)
    return mp4


def controle(mode, extra=(), env=None):
    r = sh([PY, f'{ATELIER}/controle.py', mode, FILM] + list(extra), env, ok=(0, 1))
    rep = json.load(open(f'{FILM}/controle/rapport.json'))
    return rep, r.stdout


def main():
    preparer()
    rapport = f'{FILM}/controle/rapport.json'
    # 1. rendu complet avec la voix Azure « À VÉRIFIER » → bloqué (statut forcé dans la COPIE de la bibliothèque :
    #    la vraie fiche VOX-0003 est VÉRIFIÉ depuis le 30/11/2026)
    sh([PY, f'{ATELIER}/biblio.py', 'statut', 'VOX-0003', 'À VÉRIFIER', 'test'])
    mp4 = rendre(f'{FILM}/out')
    rep, _ = controle('final', ['--video', mp4])
    check('voix non validée (Azure À VÉRIFIER) → BLOQUÉ', rep['statut'] == 'BLOQUÉ' and any('VOX-0003' in b for b in rep['incertitudes']), rep['incertitudes'])
    # 2. voix validée dans la copie de la bibliothèque → VALIDÉ
    sh([PY, f'{ATELIER}/biblio.py', 'statut', 'VOX-0003', 'VÉRIFIÉ', 'test'])
    rep, _ = controle('final', ['--video', mp4])
    check('toutes les ressources VÉRIFIÉ → VALIDÉ', rep['statut'] == 'VALIDÉ', rep['incertitudes'])
    check('rapport : décompte des ressources', rep['nb_ressources'] >= 6 and rep['nb_reutilisees'] >= 5 and rep['nb_nouvelles'] + rep['nb_reutilisees'] == rep['nb_ressources'])
    cr = json.load(open(f'{FILM}/controle/credits.json'))
    noms = [e['titre'] for s in cr['sections'] for e in s['elements']]
    check('crédits générés depuis le registre (images, carte, musique, voix, polices)',
          {s['titre'] for s in cr['sections']} >= {'Images et documents', 'Cartes', 'Musique', 'Voix', 'Polices'}, noms)
    reg = open(f'{BIB}/registre.csv', encoding='utf-8').read()
    check('registre : la vidéo est ajoutée à la liste des usages', ';essai' in reg or ',essai' in reg)
    # 3. vidéo antérieure au mixage → bloqué
    os.utime(f'{FILM}/mix.wav', None)
    os.utime(mp4, (os.path.getmtime(mp4) - 100, os.path.getmtime(mp4) - 100))
    rep, _ = controle('final', ['--video', mp4])
    check('export antérieur au dernier mixage → BLOQUÉ', rep['statut'] == 'BLOQUÉ' and any('mixage' in b for b in rep['incertitudes']), rep['incertitudes'])
    check('rapport : scènes et instants de chaque image (registre par scène)', bool(rep.get('apparitions', {}).get('ILL-0003')), rep.get('apparitions'))
    check('vignette indépendante contrôlée (pas d’avertissement)', not any('vignette' in a for a in rep['avertissements']), rep['avertissements'])
    # 3b. règles des Guidelines
    rep, _ = controle('avant-rendu', env={'TEST_RETENIR': 'Résumé'})
    check('Guidelines § 5 : « Ce qu’il faut retenir » absent → BLOQUÉ', any('retenir' in b for b in rep['incertitudes']), rep['incertitudes'])
    rep, _ = controle('avant-rendu', env={'TEST_RETENIR': 'CULTURE WORKOUT · Ce qu’il faut retenir.'})
    check('Guidelines § 5 : signature « CULTURE WORKOUT » → BLOQUÉ', any('signature' in b for b in rep['incertitudes']), rep['incertitudes'])
    m2 = json.load(open(f'{FILM}/vo/meta.json')); m2['texte_vocal']['intro'][0] = 'Essai de 1789.'; json.dump(m2, open(f'{FILM}/vo/meta.json', 'w'))
    rep, _ = controle('avant-rendu')
    check('Guidelines § 6 : chiffre dans le script vocal → BLOQUÉ', any('§ 6' in b for b in rep['incertitudes']), rep['incertitudes'])
    m2['texte_vocal']['intro'][0] = 'Essai du contrôle des droits.'; json.dump(m2, open(f'{FILM}/vo/meta.json', 'w'))
    # 4. image EXCLU (Dexter) → bloqué
    rep, _ = controle('avant-rendu', env={'TEST_SHOTS': 'reveil_arcole.jpg,arc_dexter.jpg'})
    check('image EXCLU dans le montage → BLOQUÉ', any('ART-0018' in b for b in rep['incertitudes']), rep['incertitudes'])
    # 5. image absente du registre → bloqué
    from PIL import Image
    Image.new('RGB', (800, 600), (90, 80, 70)).save(f'{FILM}/src/inconnue.jpg')
    rep, _ = controle('avant-rendu', env={'TEST_SHOTS': 'reveil_arcole.jpg,inconnue.jpg'})
    check('image absente du registre → BLOQUÉ', any('absente du registre' in b for b in rep['incertitudes']), rep['incertitudes'])
    # 6. fichier modifié après enregistrement (même nom) → bloqué
    shutil.copy2(f'{FILM}/src/reveil_arcole.jpg', f'{T}/reveil_arcole.bak')
    im = Image.open(f'{FILM}/src/reveil_arcole.jpg'); im.crop((0, 0, im.width // 2, im.height)).save(f'{FILM}/src/reveil_arcole.jpg')
    rep, _ = controle('avant-rendu', env={'TEST_SHOTS': 'reveil_arcole.jpg,david_aigles.jpg'})
    check('fichier remplacé sous le même nom → BLOQUÉ', any('absente du registre' in b and 'reveil_arcole' in b for b in rep['incertitudes']), rep['incertitudes'])
    shutil.copy2(f'{T}/reveil_arcole.bak', f'{FILM}/src/reveil_arcole.jpg')
    # 7. carte CC BY sans mention à l'écran → bloqué
    rep, _ = controle('avant-rendu', env={'TEST_MENTION': 'Carte animée'})
    check('carte CC BY sans attribution à l’écran → BLOQUÉ', any('Cliopatria' in b for b in rep['incertitudes']), rep['incertitudes'])
    # 8. voix Piper → bloqué
    meta = json.load(open(f'{FILM}/vo/meta.json'))
    meta['sha256_voix'] = h('/home/claude/dl/vits-piper-fr_FR-tom-medium/fr_FR-tom-medium.onnx') if os.path.exists(
        '/home/claude/dl/vits-piper-fr_FR-tom-medium/fr_FR-tom-medium.onnx') else 'absent'
    json.dump(meta, open(f'{FILM}/vo/meta.json', 'w'))
    rep, _ = controle('avant-rendu')
    check('voix Piper (EXCLU) → BLOQUÉ', any('VOX-0001' in b or 'absente du registre' in b for b in rep['incertitudes']), rep['incertitudes'])
    # 9. publication : refusée tant que bloqué, acceptée une fois validé ; contrôle de l'appli
    depot = f'{T}/culture-scroll-videos-test'
    r = sh([PY, f'{ATELIER}/publier.py', FILM, '--video', mp4, '--affiche-t', '1', '--depot', depot], ok=(0, 1))
    check('publier.py refuse une vidéo bloquée', r.returncode == 1 and not os.path.exists(f'{depot}/videos/essai.mp4'))
    meta['sha256_voix'] = __import__('hashlib').sha256(b'azure-tts:fr-FR-VivienneMultilingualNeural:S0').hexdigest()
    json.dump(meta, open(f'{FILM}/vo/meta.json', 'w'))
    mp4 = rendre(f'{FILM}/out')          # réassemblage (segments réutilisés)
    r = sh([PY, f'{ATELIER}/publier.py', FILM, '--video', mp4, '--affiche-t', '1', '--depot', depot], ok=(0, 1))
    check('publier.py dépose vidéo, affiche, crédits et rapport', r.returncode == 0 and all(os.path.exists(f'{depot}/{x}') for x in
          ('videos/essai.mp4', 'videos/essai.jpg', 'credits/essai.json', 'rapports/essai.json', 'rapports/essai.md')), r.stdout + r.stderr)
    r = subprocess.run([PY, f'{ATELIER}/outils/site_valide.py', f'{T}/site'], cwd=depot, capture_output=True, text=True,
                       env=dict(os.environ, GITHUB_REPOSITORY='x/culture-scroll-videos-test'))
    check('déploiement contrôlé : vidéo validée publiée', r.returncode == 0 and os.path.exists(f'{T}/site/videos/essai.mp4'), r.stdout + r.stderr)
    shutil.copy2(f'{FILM}/mix.wav', f'{depot}/videos/brouillon.mp4')
    r = subprocess.run([PY, f'{ATELIER}/outils/site_valide.py', f'{T}/site2'], cwd=depot, capture_output=True, text=True,
                       env=dict(os.environ, GITHUB_REPOSITORY='x/culture-scroll-videos-test'))
    check('déploiement contrôlé : vidéo non validée → déploiement annulé', r.returncode != 0 and not os.path.exists(f'{T}/site2'), r.stdout)
    os.remove(f'{depot}/videos/brouillon.mp4')
    app = f'{T}/appli'; os.makedirs(app, exist_ok=True)
    open(f'{app}/index.html', 'w').write("const B=[{t:'Essai',mp4:'https://mattcultureworkout.github.io/culture-scroll-videos-test/videos/essai.mp4'}];")
    r = sh([PY, f'{ATELIER}/controle.py', 'appli', f'{app}/index.html'], ok=(0, 1))
    check('contrôle de l’appli : vidéo validée acceptée', r.returncode == 0, r.stdout)
    shutil.copy2(f'{FILM}/mix.wav', f'{depot}/videos/essai.mp4')
    r = sh([PY, f'{ATELIER}/controle.py', 'appli', f'{app}/index.html'], ok=(0, 1))
    check('contrôle de l’appli : fichier publié différent de la vidéo validée → bloqué', r.returncode == 1, r.stdout)
    # 10. règles du registre
    sys.path.insert(0, ATELIER)
    os.environ['CW_BIBLIO'] = BIB
    import importlib, biblio
    importlib.reload(biblio)
    base = {c: '' for c in biblio.CHAMPS}
    base.update(categorie='oeuvre', titre='x', auteur='y', licence='Domaine public', base_juridique='auteur_decede',
                auteur_deces='1890', usage_commercial='oui', modification='oui', credit='y · x', url_source='u',
                date_verification='2026-11-29', sha256='0', preuves='Cinzel__OFL.txt',
                fichier=biblio.trouver(biblio.charger(), 'ILL-0003')['fichier'])
    base['sha256'] = h(fichier('ILL-0003'))
    def pb(**k):
        return biblio.problemes(dict(base, **k), 2026)
    check('règle : fiche complète → conforme', pb() == [], pb())
    check('règle : auteur mort en 1958 → refusé', any('1958' in p for p in pb(auteur_deces='1958')))
    check('règle : « Public domain in the USA » seul → refusé', any('États-Unis' in p for p in pb(statut_oeuvre='Public domain in the USA')))
    check('règle : CC BY-NC → refusé', any('NC' in p for p in pb(licence='CC-BY-NC-4.0', base_juridique='licence_libre')))
    check('règle : CC BY-ND → refusé', any('ND' in p for p in pb(licence='CC-BY-ND-4.0', base_juridique='licence_libre')))
    check('règle : CC BY-SA sans validation → refusé', any('BY-SA' in p for p in pb(licence='CC-BY-SA-4.0', base_juridique='licence_libre', licence_url='l')))
    check('règle : CC BY 4.0 → conforme', pb(licence='CC-BY-4.0', base_juridique='licence_libre', licence_url='l') == [])
    check('règle : anonyme publié en 1960 → refusé', any('1960' in p for p in pb(base_juridique='anonyme', auteur_deces='', date_publication='1960')))
    check('règle : restriction institutionnelle → refusé', any('restriction' in p for p in pb(restrictions='code italien des biens culturels')))
    check('règle : preuve manquante → refusé', any('preuve' in p for p in pb(preuves='')))
    r = subprocess.run([PY, f'{ATELIER}/biblio.py', 'statut', 'ART-0018', 'VÉRIFIÉ'], env=dict(os.environ, CW_BIBLIO=BIB), capture_output=True, text=True)
    check('biblio.py refuse de passer Dexter en VÉRIFIÉ', r.returncode != 0 and '2028' in (r.stdout + r.stderr))
    n = sum(1 for _, c in RESULTS if c)
    print(f'\n{n}/{len(RESULTS)} tests réussis')
    sys.exit(0 if n == len(RESULTS) else 1)


if __name__ == '__main__':
    main()
