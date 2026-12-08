"""Découpage de « La guerre froide » (temps de la narration Vivienne, en secondes). Chaque plan : photographie plein
écran (zoom avant, panoramique latéral ou plan fixe), caricature d'époque présentée entière sur fond clair (toujours
légendée « Caricature d'époque »), carte ou schéma animé (cartes.py) ; une surimpression au plus par plan.
Règles de l'éditeur (08/12/2026) : PHO-0068 / PHO-0069 (Aldrin) jamais présentées comme Armstrong (non utilisées ici) ;
« Neil Armstrong » = portrait officiel PHO-0079 ; PHO-0072 (mur) datée de début 1990 à l'écran ; cartes datées."""
import cartes as K

def construire(m):
    wt, plan, film, doc, carte, rampe = m.wt, m.plan, m.film, m.doc, m.carte, m.rampe
    D, ET = m.D, m.ET
    cut = lambda scene, word, occ=1, d=0.15: wt(scene, word, occ) - d

    # ============================================================ 1. ouverture : octobre 1962
    i1, i2, i3 = cut('intro', 'Les'), cut('intro', 'Pendant'), cut('intro', 'Cette')
    plan(0.0, i1, 'expose_cuba', (0.70, 0.42), 1.0, (0.70, 0.42), 1.08,
         sur=D('1962', 'En', 'intro', 'Octobre', 'octobre', t1=i1 + 0.15))
    t_mis, t_150 = wt('intro', 'missiles'), wt('intro', '150')
    carte(i1, i2, lambda t: K.etat_cuba(rampe(t, t_mis - 0.1, 0.7), rampe(t, t_150 - 0.1, 0.6), 0, 0))
    plan(i2, i3, 'expose_cuba', (0.72, 0.33), 1.55, (0.72, 0.33), 1.66)
    b0 = cut('blocs', 'En', d=0.25)
    t_titre = wt('titre', 'La') - 0.08
    plan(i3, b0, 'brandebourg', (0.5, 0.45), 1.0, (0.5, 0.44), 1.07, grad=True,
         sur=lambda fr, t: m.ouverture(fr, t, t_titre, 'La guerre froide', 'Quarante ans au bord de l’affrontement', taille_min=100))

    # ============================================================ 2. deux vainqueurs, deux modèles
    b1, b2, b3, b4 = cut('blocs', 'Alliés'), cut('blocs', 'Ils', 2), wt('blocs', 'capitalisme') - 0.5, cut('blocs', 'Chacune')
    tu, tr = wt('blocs', 'États-Unis'), wt('blocs', "l'Union")
    carte(b0, b1, lambda t: K.etat_puissances(rampe(t, tu - 0.1), rampe(t, tr - 0.1)))
    plan(b1, b2, 'eisenhower_khrouchtchev', (0.42, 0.45), 1.0, (0.42, 0.44), 1.08,
         sur=ET('Washington, 1959', 'Eisenhower reçoit Khrouchtchev', b1, b2 + 0.25))
    plan(b2, b3, 'nixon_khrouchtchev', (0.33, 0.5), 1.0, (0.58, 0.5), 1.0,
         sur=ET('Moscou, 1959', 'Nixon et Khrouchtchev', b2, b3 + 0.25))
    wb = lambda x: wt('blocs', x)
    carte(b3, b4, lambda t: K.etat_modeles((rampe(t, wb('capitalisme') - 0.1, 0.5), rampe(t, wb('démocratie') - 0.1, 0.5)),
                                           (rampe(t, wb('communiste,') - 0.1, 0.5), rampe(t, wb('économie') - 0.1, 0.5),
                                            rampe(t, wb('parti') - 0.1, 0.5))), donnees=(), zoom=0)
    e0 = cut('europe', "L'Europe")
    plan(b4, e0, 'manifestants_1959', (0.30, 0.5), 1.0, (0.55, 0.5), 1.0,
         sur=ET('New York, 1959', 'manifestation contre la visite de Khrouchtchev', b4, e0 + 0.25))

    # ============================================================ 3. l'Europe divisée, l'Allemagne, Berlin
    a0 = cut('allemagne', "L'Allemagne")
    to, te, tc = wt('europe', "l'Ouest,"), wt('europe', "l'Est,"), wt('europe', "C'est")
    carte(e0, a0, lambda t: K.etat_europe(0, rampe(t, tc, 1.8), rampe(t, to - 0.1), rampe(t, te - 0.1)))
    a1, a2 = cut('allemagne', 'Et'), cut('allemagne', 'pour', d=0.3)
    td = wt('allemagne', 'deux')
    carte(a0, a1, lambda t: K.etat_allemagne(rampe(t, td, 0.6)))
    tm = wt('allemagne', 'mur')
    carte(a1, a2, lambda t: K.etat_berlin(rampe(t, tm - 0.15, 1.1)))
    d0 = cut('dissuasion', 'pourquoi', d=0.1)
    plan(a2, d0, 'berlin_signe', (0.5, 0.42), 1.0, (0.5, 0.40), 1.08,
         sur=ET('Berlin-Ouest, 1961', 'signes par-dessus le Mur', a2, d0 + 0.25))

    # ============================================================ 4. pourquoi « froide » : la dissuasion
    d1 = cut('dissuasion', 'Parce')
    plan(d0, d1, 'eisenhower_khrouchtchev', (0.47, 0.36), 1.55, (0.47, 0.36), 1.66)
    c0 = cut('cuba', 'En', d=0.25)
    wd = lambda x: wt('dissuasion', x)
    carte(d1, c0, lambda t: K.etat_dissuasion(rampe(t, wd('nucléaire.') - 0.3, 0.9), rampe(t, wd('attaque') - 0.1, 1.2),
                                              rampe(t, wd("l'équilibre") - 0.1, 0.8)), donnees=(), zoom=0)

    # ============================================================ 5. la crise de Cuba
    c1, c2, c3, c4 = cut('cuba', 'Le'), wt('cuba', 'blocus') - 0.25, cut('cuba', 'Après'), cut('cuba', "L'URSS")
    wc = lambda x: wt('cuba', x)
    carte(c0, c1, lambda t: K.etat_cuba(rampe(t, wc('missiles') - 0.1, 0.7), 0, rampe(t, wc('capables') - 0.1, 1.0), 0))
    plan(c1, c2, 'kennedy_mercury', (0.47, 0.42), 1.45, (0.47, 0.41), 1.55)   # Kennedy : homme de profil à gauche de Glenn
    carte(c2, c3, lambda t: K.etat_cuba(1, 0, 1, rampe(t, wc('blocus') - 0.05, 1.6)))
    doc(c3, c4, 'valtman_cuba', box=(150, 1000), foyer=(0.55, 0.45),
        sur=ET('Caricature d’époque', 'Edmund Valtman, 1962', c3, c4 + 0.25))
    m0 = cut('monde', 'Mais', d=0.25)
    carte(c4, m0, lambda t: K.etat_compromis(rampe(t, wc('retire') - 0.05, 1.0), rampe(t, wc('retirer') - 0.05, 1.0)))

    # ============================================================ 6. des guerres indirectes
    m1 = wt('monde', 'Afghanistan,') + 0.65
    wm = lambda x: wt('monde', x)
    carte(m0, m1, lambda t: K.etat_monde(rampe(t, wm('Corée,') - 0.1, 0.5) + rampe(t, wm('Vietnam') - 0.1, 0.5)
                                         + rampe(t, wm('Afghanistan,') - 0.1, 0.5)))
    s0 = wt('espace', 'rivalité') - 0.1
    plan(m1, s0, 'blesses_vietnam', (0.40, 0.5), 1.0, (0.62, 0.5), 1.0,
         sur=ET('Guerre du Vietnam', '1968', m1, s0 + 0.25))

    # ============================================================ 7. science, culture, sport, espace
    s1, s2, s3 = wt('espace', 'science,') + 0.3, wt('espace', '1961,') + 0.25, cut('espace', 'Huit')
    plan(s0, s1, 'exposition_moscou', (0.32, 0.5), 1.0, (0.55, 0.5), 1.0)
    doc(s1, s2, 'valtman_jeux', box=(150, 1000), foyer=(0.5, 0.45),
        sur=ET('Caricature d’époque', 'Jeux de Moscou, 1980', s1, s2 + 0.25))
    tg = wt('espace', '1961,')
    carte(s2, s3, lambda t: K.etat_orbite(smooth_lin(t, tg, s3 + 0.2)), donnees=(), zoom=0.02)
    s4 = cut('espace', 'Neil')
    plan(s3, s4, 'apollo11_lancement', (0.5, 0.42), 1.0, (0.5, 0.41), 1.07)
    f0 = wt('fin', 'Après') + 0.8
    plan(s4, f0, 'armstrong_portrait', (0.5, 0.40), 1.0, (0.5, 0.38), 1.07,
         sur=ET('Neil Armstrong', 'Apollo 11, 1969', s4, f0 + 0.25))

    # ============================================================ 8. la fin de la guerre froide
    f1, f2, f3 = wt('fin', "s'affaiblit.") - 0.1, cut('fin', 'Arrivé'), cut('fin', 'Mais')
    plan(f0, f1, 'apollo_soyouz', (0.42, 0.5), 1.0, (0.58, 0.5), 1.0,
         sur=ET('Apollo-Soyouz, 1975', 'poignée de main dans l’espace', f0, f1 + 0.25))
    doc(f1, f2, 'valtman_gorbatchev', box=(150, 1000), foyer=(0.35, 0.35),
        sur=ET('Caricature d’époque', 'Edmund Valtman, 1991', f1, f2 + 0.25))
    plan(f2, f3, 'gorbatchev_1990', (0.56, 0.42), 1.0, (0.56, 0.41), 1.08,
         sur=ET('Mikhaïl Gorbatchev', 'à Washington en 1990', f2, f3 + 0.25))
    f4 = wt('fin', 'régimes') + 2.9
    t1 = wt('fin', 'régimes')
    carte(f3, f4, lambda t: K.etat_effondrement(sum(rampe(t, t1 + 0.42 * i, 0.4) for i in range(6))))
    f5 = cut('fin', 'Deux')
    plan(f4, f5, 'mur_1990', (0.45, 0.5), 1.0, (0.45, 0.48), 1.07,
         sur=ET('Le mur de Berlin', 'démoli par les passants, début 1990', f4, f5 + 0.25))
    f6 = wt('fin', 'La') + 0.5
    tdis = wt('fin', 'Deux')
    carte(f5, f6, lambda t: K.etat_fin_urss(smooth_lin(t, tdis + 0.2, tdis + 2.6)))
    es0 = cut('essentiel', 'Ce', d=0.30)
    carte(f6, es0, lambda t: K.etat_puissances(1, 0, seule=True))

    # ============================================================ 9. ce qu'il faut retenir (contenu fixé par l'éditeur)
    we = lambda x, occ=1: wt('essentiel', x, occ)
    items = [('Deux blocs opposés', 'Les États-Unis et leurs alliés face à', 'l’Union soviétique et au bloc communiste.', we('Deux')),
             ('L’équilibre de la terreur', 'La menace nucléaire dissuade les deux', 'puissances de s’affronter directement.', we("L'équilibre")),
             ('Une rivalité mondiale', 'Guerres indirectes, propagande, course', 'aux armements et conquête spatiale.', we('Une')),
             ('La fin du conflit', 'Chute du mur de Berlin en 1989,', 'disparition de l’URSS en 1991.', we('fin'))]
    film.plan(es0, m.DUREE + 1, lambda t, ts, te: m.fiche(t, we('Ce') - 0.1, 'La guerre froide', '1947 – 1991',
                                                          we('guerre'), we('1947'), items, frise=False, y0=676, pas=258, y_titre=130),
              fond_blanc=True)

def smooth_lin(t, a, b):
    from charte import smooth, clamp
    return smooth(clamp((t - a) / (b - a)))
