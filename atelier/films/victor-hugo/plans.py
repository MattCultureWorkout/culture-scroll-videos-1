"""Découpage de Victor Hugo (temps de la narration Vivienne, en secondes). Chaque plan : image plein écran (caméra :
zoom avant, panoramique latéral ou plan fixe), document entier sur fond clair, ou carte ; une surimpression au plus.
Photographies authentiquement monochromes (Carjat, Charles Hugo, Aguado, Lampué, Collard) admises par décision de
l'éditeur (07/12/2026), toujours entourées d'œuvres en couleurs ; aucune œuvre en couleurs n'est désaturée."""

def construire(m):
    wt, plan, film, doc = m.wt, m.plan, m.film, m.doc
    D, ET = m.D, m.ET
    cut = lambda scene, word, occ=1, d=0.15: wt(scene, word, occ) - d

    # ============================================================ 1. ouverture : les funérailles, puis la question
    i1, i2, i3, i4 = cut('intro', 'pour'), cut('intro', 'Cet'), cut('intro', "C'est", d=0.12), cut('intro', 'Comment')
    plan(0.0, i1, 'funerailles_yamamoto', (0.5, 0.62), 1.0, (0.5, 0.62), 1.10,
         sur=D('1885', '1885', 'intro', t1=i1 + 0.15))
    plan(i1, i2, 'funerailles_lachenal', (0.66, 0.5), 1.06, (0.36, 0.5), 1.06)
    plan(i2, i3, 'pantheon_lampue', (0.40, 0.49), 1.95, (0.40, 0.49), 2.05)
    plan(i3, i4, 'portrait_carjat', (0.5, 0.50), 1.32, (0.5, 0.49), 1.40)
    j0 = cut('jeunesse', 'Né', d=0.25)
    t_titre = wt('titre', 'Victor') - 0.08
    plan(i4, j0, 'portrait_morot', (0.5, 0.48), 1.10, (0.5, 0.47), 1.16, grad=True,
         sur=lambda fr, t: m.ouverture(fr, t, t_titre, 'Victor Hugo', 'L’écrivain qui défia le pouvoir'))

    # ============================================================ 2. jeunesse et romantisme
    j1, j2, j3, j4, j5 = cut('jeunesse', 'France'), cut('jeunesse', 'et'), cut('jeunesse', 'Il'), cut('jeunesse', 'et', 2), cut('jeunesse', 'un')
    plan(j0, j1, 'besancon_clerget', (0.52, 0.52), 1.10, (0.52, 0.50), 1.18,
         sur=D('1802', 'Né', 'jeunesse', 'Besançon', 'Besançon', t1=j1 + 0.15))
    plan(j1, j2, 'bastille', (0.30, 0.5), 1.0, (0.55, 0.5), 1.0)
    plan(j2, j3, 'austerlitz', (0.36, 0.5), 1.0, (0.62, 0.5), 1.0)
    plan(j3, j4, 'portrait_heim', (0.5, 0.42), 1.0, (0.5, 0.40), 1.10)
    plan(j4, j5, 'portrait_chatillon', (0.5, 0.42), 1.0, (0.5, 0.40), 1.05)
    h0 = cut('hernani', 'En')
    plan(j5, h0, 'portrait_chatillon', (0.44, 0.27), 1.75, (0.44, 0.26), 1.88,
         sur=ET('Le romantisme', None, 'jeunesse', 'un', h0 + 0.1))

    # ============================================================ 3. Hernani
    h1 = cut('hernani', 'disputes')
    doc(h0, h1, 'hernani_edition', crop=(0.035, 0.04, 0.67, 0.73), box=(110, 1110), foyer=(0.5, 0.15),
        sur=D('1830', 'En', 'hernani', base=1300, sombre=True, t1=h1 + 0.15))
    n0 = cut('notredame', 'Un')
    plan(h1, n0, 'hernani_besnard', (0.30, 0.5), 1.0, (0.62, 0.5), 1.0)

    # ============================================================ 4. Notre-Dame de Paris
    n1, n2 = cut('notredame', 'À'), cut('notredame', 'fait', d=0.30)
    doc(n0, n1, 'notredame_frontispice', crop=(0.20, 0.15, 0.80, 0.84), box=(110, 1290), foyer=(0.5, 0.40))
    doc(n1, n2, 'quasimodo_gautier', crop=(0.04, 0.03, 0.96, 0.97), box=(150, 1290), foyer=(0.5, 0.45))
    p0 = cut('politique', 'Mais')
    plan(n2, p0, 'notredame_durand', (0.36, 0.45), 1.68, (0.36, 0.44), 1.80)

    # ============================================================ 5. l'homme politique, l'industrialisation, la misère
    p1, p2, p3 = cut('politique', "D'abord"), cut('politique', 'Il'), cut('politique', 'mais', 2)
    plan(p0, p1, 'portrait_heim', (0.5, 0.50), 1.0, (0.5, 0.49), 1.06)      # l'écrivain (vers 1835)…
    # … puis l'homme politique : estampe « Assemblée nationale — Galerie des représentants du peuple » (1849),
    # présentée en document entier (en-tête, portrait, nom et signature) ; remplace l'Épisode de la révolution
    # de 1848 (Johannot), jugé trop indirect par l'éditeur (07/12/2026)
    doc(p1, p2, 'portrait_lafosse_1849', crop=(0, 0, 1, 0.70), box=(150, 1290), fondu_bas=0.12, foyer=(0.5, 0.30))
    plan(p2, p3, 'usine_collard', (0.28, 0.5), 1.0, (0.62, 0.5), 1.0,
         sur=ET('L’industrialisation', None, 'politique', "l'industrialisation", p3 + 0.1))
    d0 = cut('depute', 'Élu')
    plan(p3, d0, 'wagon_daumier', (0.30, 0.52), 1.06, (0.46, 0.52), 1.06)

    # ============================================================ 6. le député
    d1, d2 = cut('depute', 'et'), cut('depute', 'misère', d=0.25)
    plan(d0, d1, 'daumier_hugo', (0.5, 0.33), 1.45, (0.5, 0.32), 1.52,
         sur=D('1848', '1848,', 'depute', 'Député', '1848,', t1=d1 + 0.15))
    plan(d1, d2, 'pendu_hugo', (0.5, 0.40), 1.0, (0.5, 0.38), 1.08,
         sur=ET('Dessin de Victor Hugo', None, 'depute', 'et', d2 + 0.1))
    c0 = cut('coup', 'En')
    plan(d2, c0, 'wagon_daumier', (0.43, 0.45), 1.45, (0.43, 0.44), 1.55)

    # ============================================================ 7. le coup d'État
    c1, c2 = cut('coup', 'organise'), cut('coup', "l'année")
    plan(c0, c1, 'napoleon3_aguado', (0.5, 0.52), 1.22, (0.5, 0.50), 1.30,
         sur=ET('Louis-Napoléon Bonaparte', None, 'coup', 'Louis-Napoléon', c1 + 0.1))
    plan(c1, c2, 'baudin_pichio', (0.38, 0.5), 1.0, (0.62, 0.5), 1.0,
         sur=D('1851', 'organise', 'coup', 'Coup d’État', 'coup', t1=c2 + 0.15))
    x0 = cut('exil', 'Victor', d=0.30)
    plan(c2, x0, 'napoleon3_aguado', (0.5, 0.33), 1.9, (0.5, 0.33), 2.0,
         sur=ET('Napoléon III', None, 'coup', "l'année", x0 + 0.1))

    # ============================================================ 8. l'exil
    x1, x2, x3 = cut('exil', 'Menacé'), cut('exil', 'Loin'), cut('exil', 'fécondes')
    plan(x0, x1, 'rocher_proscrits_1', (0.5, 0.48), 1.14, (0.5, 0.46), 1.22)
    film.plan(x1, x2, m.exil(), fond_blanc=True)
    plan(x2, x3, 'hauteville_duez', (0.32, 0.5), 1.0, (0.58, 0.5), 1.0,
         sur=ET('Hauteville House', 'Guernesey', 'exil', 'Loin', x3 + 0.1))
    k0 = cut('chatiments', 'Hugo')
    plan(x3, k0, 'chateau_hugo', (0.5, 0.45), 1.0, (0.5, 0.43), 1.07)

    # ============================================================ 9. Les Châtiments
    k1 = cut('chatiments', 'Dans')
    plan(k0, k1, 'rocher_proscrits_2', (0.40, 0.42), 2.2, (0.40, 0.42), 2.35)
    q0 = cut('contemplations', 'Mais')
    doc(k1, q0, 'chatiments_affiche', box=(110, 1290), foyer=(0.5, 0.22))

    # ============================================================ 10. Les Contemplations
    q1 = cut('contemplations', 'le')
    plan(q0, q1, 'contemplations_boulanger', (0.5, 0.48), 1.14, (0.5, 0.46), 1.20,
         sur=ET('Les Contemplations', None, 'contemplations', 'Mais', q1 + 0.1))
    r0 = cut('miserables', 'En')
    plan(q1, r0, 'leopoldine_chatillon', (0.45, 0.40), 1.0, (0.45, 0.38), 1.08,
         sur=ET('Léopoldine Hugo', None, 'contemplations', 'Léopoldine,', r0 + 0.1))

    # ============================================================ 11. Les Misérables
    r1, r2, r3 = cut('miserables', 'Il', 2), cut('miserables', 'À'), cut('miserables', 'connaît', d=0.95)
    plan(r0, r1, 'valjean_cosette_brion', (0.5, 0.46), 1.42, (0.5, 0.44), 1.50,
         sur=D('1862', '1862,', 'miserables', 'Les Misérables', 'Misérables.', t1=r1 + 0.15))
    plan(r1, r2, 'valjean_brion', (0.5, 0.46), 1.38, (0.5, 0.44), 1.46,
         sur=ET('Jean Valjean', None, 'miserables', 'Valjean,', r2 + 0.1))
    plan(r2, r3, 'valjean_cosette_brion', (0.36, 0.45), 1.7, (0.60, 0.45), 1.7)
    t0 = cut('retour', 'En')
    plan(r3, t0, 'funerailles_yamamoto', (0.5, 0.40), 1.30, (0.5, 0.39), 1.38)

    # ============================================================ 12. retour et Sénat
    t1 = cut('retour', 'Il', 2)
    plan(t0, t1, 'retour_slom', (0.30, 0.5), 1.10, (0.50, 0.5), 1.10,
         sur=D('1870', '1870,', 'retour', 'Retour d’exil', 'revient', t1=t1 + 0.15))
    a0 = cut('pantheon', 'À')
    doc(t1, a0, 'carte_senateur', box=(330, 1150), foyer=(0.5, 0.40))

    # ============================================================ 13. les funérailles nationales, l'héritage
    a1, a2, a3 = cut('pantheon', 'Victor'), cut('pantheon', 'Il'), cut('pantheon', 'celle')
    plan(a0, a1, 'funerailles_lachenal', (0.40, 0.5), 1.15, (0.62, 0.5), 1.15,
         sur=D('1885', '1885,', 'pantheon', 'Funérailles nationales', 'funérailles', t1=a1 + 0.15))
    plan(a1, a2, 'pantheon_lampue', (0.64, 0.48), 1.9, (0.64, 0.48), 2.0,
         sur=ET('Le Panthéon', 'Paris', 'pantheon', 'Victor', a2 + 0.1))
    plan(a2, a3, 'portrait_morot', (0.5, 0.44), 1.30, (0.5, 0.43), 1.38)
    es0 = cut('essentiel', 'Ce', d=0.30)
    plan(a3, es0, 'portrait_carjat', (0.5, 0.42), 1.62, (0.5, 0.40), 1.74)

    # ============================================================ 14. ce qu'il faut retenir (contenu fixé par l'éditeur)
    w = lambda x, occ=1: wt('essentiel', x, occ)
    items = [('Un écrivain majeur', 'Chef de file du romantisme.', None, w('Un')),
             ('Des œuvres universelles', 'Notre-Dame de Paris, Les Misérables,', 'Les Contemplations.', w('Des')),
             ('Un homme engagé', 'Contre la misère et la peine de mort.', 'Pour les libertés.', w('Un', 2)),
             ('Un opposant politique', '19 ans d’exil après le coup d’État', 'de Louis-Napoléon Bonaparte.', w('Un', 3))]
    film.plan(es0, m.DUREE + 1, lambda t, ts, te: m.fiche(t, w('Ce') - 0.1, 'Victor Hugo', '1802 – 1885',
                                                          w('Victor'), w('1802'), items, frise=False, y0=676, pas=258, y_titre=130),
              fond_blanc=True)
