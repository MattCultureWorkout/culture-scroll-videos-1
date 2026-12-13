"""Sobriété du sound design (Guidelines V1.17 § 11, décision de l'éditeur du 13/12/2026).

Usage : python3 outils/sobriete_sonore.py <dossier_du_film>

Lit la partition générée `<film>/music.mid` et repère les **impacts orchestraux** : instants où un accord de cuivres
(canal 4, au moins trois notes attaquées ensemble) coïncide avec une cymbale crash (canal 10 GM, note 49 ou 57).
C'est l'« effet dramatique qui ressemble à une trompette » (fonctions `hit()`, `impact()` des partitions).

Règle (décision de l'éditeur du 13/12/2026) : impacts **facultatifs**, **au plus deux par capsule**, chacun justifié
éditorialement et déclaré dans `<film>/effets_sonores.json` :
    {"impacts": [{"mot": "assassine", "justification": "sommet dramatique du récit : l'assassinat de César"}]}

Code de retour : 0 conforme ; 1 plus de deux impacts, ou impact non déclaré / non justifié ; 2 partition absente.
"""
import json
import os
import sys

import mido

MAX_IMPACTS = 2

CANAL_CUIVRES = 4
CANAL_PERCU = 9
CRASH = {49, 57}


def impacts(chemin_mid):
    mid = mido.MidiFile(chemin_mid)
    tempo, tpb = 500000, mid.ticks_per_beat
    instants = {}
    for piste in mid.tracks:
        tick = 0
        for m in piste:
            tick += m.time
            if m.type == 'set_tempo':
                tempo = m.tempo
            if m.type == 'note_on' and m.velocity > 0:
                t = round(mido.tick2second(tick, tpb, tempo), 2)
                d = instants.setdefault(t, {'cuivres': 0, 'crash': False})
                if m.channel == CANAL_CUIVRES:
                    d['cuivres'] += 1
                if m.channel == CANAL_PERCU and m.note in CRASH:
                    d['crash'] = True
    return sorted(t for t, d in instants.items() if d['cuivres'] >= 3 and d['crash'])


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    film = sys.argv[1].rstrip('/')
    mid = os.path.join(film, 'music.mid')
    if not os.path.exists(mid):
        print(f'partition absente ({mid}) : contrôle de sobriété sonore non exécuté')
        sys.exit(2)
    ts = impacts(mid)
    decl_p = os.path.join(film, 'effets_sonores.json')
    decl = json.load(open(decl_p, encoding='utf-8')).get('impacts', []) if os.path.exists(decl_p) else []
    ko = False
    print(f'impacts orchestraux (cuivres + cymbale) : {len(ts)}' + (' — ' + ', '.join(f'{t:.2f} s' for t in ts) if ts else ''))
    if len(ts) > MAX_IMPACTS:
        print(f'TROP D’IMPACTS : {len(ts)} (au plus {MAX_IMPACTS} par capsule, chacun justifié, Guidelines V1.17 § 11)')
        ko = True
    if ts and not (len(decl) >= len(ts) and all(str(d.get('justification', '')).strip() for d in decl[:len(ts)])):
        print('IMPACT NON DÉCLARÉ : justifier chaque impact retenu dans effets_sonores.json (mot de la voix, justification)')
        ko = True
    for d in decl:
        print(f'  déclaré : « {d.get("mot", "?")} » — {d.get("justification", "")}')
    print('sobriété sonore : ' + ('NON CONFORME' if ko else 'conforme'))
    sys.exit(1 if ko else 0)


if __name__ == '__main__':
    main()
