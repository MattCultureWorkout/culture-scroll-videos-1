"""Minutage mot à mot de Jules César (refonte DA, 12/12/2026) : voix Vivienne existante (vo/timing.json, V3 du
30/11/2026, inchangée, aucune nouvelle synthèse) placée sur la bande-son exactement comme dans la version publiée
(engine.py : départ script.START = 2,4 s, respirations SCENE_GAP de script.py, carte finale 0,9 s après la voix,
5,6 s de fiche). Écrit minutage_vivienne.json et audio_vivienne.json (format de films/victor-hugo).
CW_FILM=<dossier de travail contenant vo/> python3 minutage.py"""
import json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import script
TIM = json.load(open(os.path.join(os.environ.get('CW_FILM', ICI), 'vo', 'timing.json')))
GAP = {k: 0.45 for k in TIM}; GAP['intro'] = 0.75; GAP.update(script.SCENE_GAP)
t, MIN = script.START, {}
for k, v in TIM.items():
    MIN[k] = {'debut': round(t, 3), 'fin': round(t + v['dur'], 3),
              'words': [dict(w=w['w'], s=round(t + w['s'], 3), e=round(t + w['e'], 3), sent=w['sent']) for w in v['words']]}
    t += v['dur'] + GAP[k]
fin_voix = t - GAP[list(TIM)[-1]]
json.dump(MIN, open(os.path.join(ICI, 'minutage_vivienne.json'), 'w'), ensure_ascii=False, indent=0)
json.dump({'duree': round(fin_voix + 0.9 + 5.6, 2), 'fin_voix': round(fin_voix, 2), 'carte_finale': round(fin_voix + 0.9, 2),
           'voix': 'Azure Vivienne (VOX-0003) : voix V3 du 30/11/2026 conservée au bit près ; phrase-titre ajoutée par synthèse partielle le 13/12/2026'},
          open(os.path.join(ICI, 'audio_vivienne.json'), 'w'), ensure_ascii=False, indent=1)
for k, v in MIN.items(): print(f"{k:11s} {v['debut']:7.2f} {v['fin']:7.2f}")
print('durée', round(fin_voix + 6.5, 2))
