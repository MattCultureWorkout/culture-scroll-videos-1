"""Découpage V4 (BROUILLON, en attente de validation de l'éditeur) : crise de Cuba en archives, une seule carte de Cuba
(ouverture, situation de l'île par rapport à la Floride). Nouvelles archives : PHO-0096 à PHO-0100 (droits commerciaux
vérifiés le 08/12/2026) ; ILL-0052 (caricature d'époque) proposé en repli pour le retrait soviétique.
Le reste est identique au découpage V3 ci-dessous.

Découpage V2 de « La guerre froide » (retour de l'éditeur du 08/12/2026, soir ; validation des orientations le même
soir). Le découpage V1 reste dans plans.py (inchangé).

Règles appliquées : photographies d'archives d'abord ; aucune photographie utilisée deux fois (même recadrée) ; aucune
caricature ; cartes seulement quand elles expliquent (carte polaire commune : 1945, alliances, dissuasion de principe,
1991 ; zoom continu Europe → Allemagne → Berlin, quatre secteurs puis Mur) ; Gagarine à l'écran quand son nom est
prononcé ; photographies du Mur de décembre 1989 datées à l'écran (jamais présentées comme la nuit du 9 novembre) ;
missile Titan présenté comme objet conservé dans un musée. Aldrin (PHO-0068, PHO-0069) n'est pas utilisé.
PHO-0087 à 0089 (repronégatifs) : refusés par l'éditeur, non utilisés."""
import cartes_v2 as K


def construire(m):
    wt, plan, film, doc, carte, rampe = m.wt, m.plan, m.film, m.doc, m.carte, m.rampe
    D, ET = m.D, m.ET
    cut = lambda scene, word, occ=1, d=0.15: wt(scene, word, occ) - d
    sl = smooth_lin

    # ============================================================ 1. ouverture : octobre 1962
    i1, i2 = cut('intro', 'Les'), cut('intro', 'Pendant')
    # V4 : « le monde retient son souffle » : manifestation pour la paix à New York pendant la crise (Stanziola, NYWT&S)
    plan(0.0, i1, 'manif_paix_1962', (0.5, 0.40), 1.0, (0.5, 0.36), 1.08, grad=(860, 1060, 0.78),
         sur=D('1962', 'En', 'intro', 'Octobre', 'octobre', t1=i1 + 0.15))
    wi = lambda x: wt('intro', x)
    carte(i1, i2, lambda t: K.etat_cuba(rampe(t, wi('missiles') - 0.1, 0.7), 0, 0, 0))   # V3 : échelle « 150 km » retirée (distance dite et sous-titrée)
    b0 = cut('blocs', 'En', d=0.25)
    t_titre = wt('titre', 'La') - 0.08
    def titan(fr, t):
        m.etiquette(fr, t, i2, t_titre - 0.35, 'Missile Titan II', 'conservé au Titan Missile Museum (Arizona)')
        m.ouverture(fr, t, t_titre, 'La guerre froide', 'Quarante ans au bord de l’affrontement', taille_min=100)
    plan(i2, b0, 'titan_silo', (0.47, 0.50), 1.0, (0.44, 0.36), 1.18, grad=True, sur=titan)

    # ============================================================ 2. deux vainqueurs, deux modèles, deux blocs
    wb = lambda x, occ=1: wt('blocs', x, occ)
    b1, b2, b3, b4, b5 = cut('blocs', 'Alliés'), cut('blocs', 'Ils', 2), cut('blocs', 'Les', 2), cut('blocs', "L'Union", 2), cut('blocs', 'Chacune')
    carte(b0, b1, lambda t: K.etat_polaire(rampe(t, wb('États-Unis') - 0.1), rampe(t, wb("l'Union") - 0.1), mode='1945'),
          donnees=('terres', 'pays'))
    plan(b1, b2, 'eisenhower_khrouchtchev', (0.42, 0.45), 1.0, (0.42, 0.44), 1.08,
         sur=ET('Washington, 1959', 'Eisenhower reçoit Khrouchtchev', b1, b2 + 0.25))
    plan(b2, b3, 'nixon_khrouchtchev', (0.36, 0.5), 1.0, (0.50, 0.5), 1.0)   # sans étiquette : plan trop court pour la lire
    plan(b3, b4, 'exposition_moscou', (0.38, 0.5), 1.0, (0.56, 0.5), 1.0,
         sur=ET('Capitalisme', 'biens de consommation américains, Moscou 1959', b3, b4 + 0.25))
    plan(b4, b5, 'place_rouge', (0.36, 0.5), 1.0, (0.52, 0.5), 1.0,
         sur=ET('Communisme', 'Moscou, la place Rouge et le Kremlin', b4, b5 + 0.25))
    e0 = cut('europe', "L'Europe")
    carte(b5, e0, lambda t: K.etat_polaire(1, 1, mode='influence', p_allies=rampe(t, wb('influence.') - 0.9, 1.0)),
          donnees=('terres', 'pays', 'blocs'))

    # ============================================================ 3. Europe, rideau de fer, Allemagne, Berlin
    we = lambda x: wt('europe', x)
    e1, e2 = wt('europe', 'soviétique.') + 0.45, wt('europe', 'rideau') - 0.1
    carte(e0, e1, lambda t: K.etat_vers_berlin(0, p_ouest=rampe(t, we("l'Ouest,") - 0.1), p_est=rampe(t, we("l'Est,") - 0.1)),
          zoom=0)
    plan(e1, e2, 'churchill_1946', (0.535, 0.47), 1.8, (0.535, 0.46), 1.9,
         sur=ET('Winston Churchill', 'à Amsterdam, en mai 1946', e1, e2 + 0.25))
    wa = lambda x: wt('allemagne', x)
    d0 = wt('allemagne', "l'Ouest.") + 1.0                         # le Mur achevé reste lisible dans la respiration
    za, zb_ = wa("L'Allemagne") - 0.2, wa('Et') - 0.25                # Europe → Allemagne, puis Allemagne → Berlin
    def berlin(t):
        z = sl(t, za, za + 1.5) + sl(t, zb_, zb_ + 1.3)
        return K.etat_vers_berlin(z, p_all=rampe(t, wa('deux') - 0.1, 0.5), p_point=rampe(t, wa('États.') + 0.1, 0.4),
                                  p_sect=rampe(t, zb_ + 1.0, 0.6), p_fusion=rampe(t, wa('empêcher') - 0.05, 0.7),
                                  p_mur=sl(t, wa('habitants') + 0.2, wa("l'Ouest.") + 0.2), p_rideau=sl(t, we('rideau') - 0.1, wt('europe', "l'Europe.", 2) + 0.3))
    carte(e2, d0, berlin, zoom=0)
    d1 = cut('dissuasion', 'Parce')
    plan(d0, d1, 'berlin_signe', (0.5, 0.42), 1.0, (0.5, 0.40), 1.08,
         sur=ET('Berlin-Ouest, 1961', 'signes par-dessus le Mur', d0, d1 + 0.25))

    # ============================================================ 4. pourquoi « froide » : la dissuasion (principe)
    wd = lambda x: wt('dissuasion', x)
    c0 = cut('cuba', 'En', d=0.25)
    td = wd('Chacune') - 0.2
    def dissuasion(t):
        if t < td:
            return K.etat_polaire(1, 1, mode='froide', p_armes=rampe(t, wd('nucléaire.') - 0.6, 0.7))
        return K.etat_polaire(1, 1, mode='dissuasion', p_armes=1, attaque=sl(t, wd('attaque') - 0.1, wd('attaque') + 1.3),
                              riposte=sl(t, wd('riposte') - 0.1, wd('riposte') + 1.3), equilibre=rampe(t, wd("l'équilibre") - 0.1, 0.8))
    carte(d1, c0, dissuasion, donnees=('terres', 'pays'), zoom=0.015)

    # ============================================================ 5. la crise de Cuba
    wc = lambda x: wt('cuba', x)
    # V4 : archives à l'écran pendant toute la crise (aucune carte) ; une image par idée, calée sur les mots
    c1, c2, c3 = cut('cuba', 'Le', 2), cut('cuba', 'autour'), cut('cuba', 'tensions', d=0.25)
    c4, c5 = cut('cuba', 'pour', 2), cut('cuba', 'les', 3, d=0.0)   # durées de lecture des légendes (≥ 2,5 s)
    m0 = cut('monde', 'Mais', d=0.25)
    # « les Soviétiques installent des missiles » : le site de San Cristóbal (vue aérienne du 14/10/1962, exposé de 1963)
    plan(c0, c1, 'expose_cuba', (0.62, 0.45), 1.0, (0.70, 0.40), 1.22,
         sur=ET('Site de missiles soviétiques', 'San Cristóbal (Cuba), 14 octobre 1962', c0 + 0.3, c1 + 0.25))
    # « Le président John Fitzgerald Kennedy organise alors un blocus naval » : Kennedy à la Maison-Blanche le 24/10/1962
    plan(c1, c2, 'kennedy_1962', (0.57, 0.45), 1.0, (0.57, 0.42), 1.06,
         sur=ET('John F. Kennedy', 'Maison-Blanche, 24 octobre 1962', c1, c2 + 0.25))
    # « autour de l'île pour empêcher l'arrivée de nouveaux missiles. Après plusieurs jours de » : LACUNE (aucun navire aux droits commerciaux établis) ; substitut :
    # McNamara annonce et commente la quarantaine (23/10/1962)
    plan(c2, c3, 'mcnamara_1962', (0.33, 0.45), 1.0, (0.34, 0.42), 1.07,
         sur=ET('Robert McNamara', 'secrétaire à la Défense, 23 octobre 1962', c2, c3 + 0.25))
    # « tensions et de négociations… trouvent un compromis » : la Maison-Blanche face à la presse (25/10/1962)
    plan(c3, c4, 'salinger_1962', (0.60, 0.48), 1.0, (0.58, 0.46), 1.07,
         sur=ET('Pierre Salinger', 'porte-parole de Kennedy, 25 octobre 1962', c3, c4 + 0.25))
    # « pour éviter la guerre. L'URSS retire ses missiles de Cuba » : LACUNE photographique ; repli : caricature d'époque (Valtman, 30/10/1962)
    doc(c4, c5, 'valtman_cuba', box=(150, 1000), foyer=(0.55, 0.45),
        sur=ET('Caricature d’époque', 'Edmund Valtman, 30 octobre 1962', c4, c5 + 0.25))
    # « et les États-Unis s'engagent… à retirer leurs propres missiles de Turquie » : le missile Jupiter, type installé en Turquie (essai, 1957)
    plan(c5, m0, 'jupiter_1957', (0.58, 0.42), 1.0, (0.58, 0.38), 1.08,
         sur=ET('Missile Jupiter', 'le type installé en Turquie (essai, 1957)', c5, m0 + 0.25))

    # ============================================================ 6. des guerres indirectes
    wm = lambda x: wt('monde', x)
    m1, m2 = cut('monde', 'En'), wm('Afghanistan,') + 0.65
    doc(m0, m1, 'coree_position', box=(150, 1000), foyer=(0.5, 0.5),
        sur=ET('Guerre de Corée', '1950–1953', m0, m1 + 0.25))
    carte(m1, m2, lambda t: K.etat_monde(rampe(t, wm('Corée,') - 0.1, 0.5) + rampe(t, wm('Vietnam') - 0.1, 0.5)
                                         + rampe(t, wm('Afghanistan,') - 0.1, 0.5)))
    s0 = cut('espace', 'Leur')
    plan(m2, s0, 'blesses_vietnam', (0.40, 0.5), 1.0, (0.60, 0.5), 1.0,
         sur=ET('Guerre du Vietnam', '1968', m2, s0 + 0.25))

    # ============================================================ 7. science, culture, sport, espace
    s1, s2 = cut('espace', 'En'), cut('espace', 'Huit')
    plan(s0, s1, 'echecs_1964', (0.45, 0.48), 1.0, (0.55, 0.48), 1.06,
         sur=ET('Échecs, Amsterdam, 1964', 'Spassky (URSS) contre Benkő (États-Unis)', s0, s1 + 0.25))
    plan(s1, s2, 'gagarine_helsinki', (0.58, 0.40), 1.0, (0.58, 0.36), 1.10,
         sur=ET('Youri Gagarine', 'à Helsinki, en juin 1961', s1, s2 + 0.25))
    f0 = cut('fin', 'Après')
    plan(s2, f0, 'armstrong_portrait', (0.5, 0.40), 1.0, (0.5, 0.38), 1.07,
         sur=ET('Neil Armstrong', 'Apollo 11, 1969', s2, f0 + 0.25))

    # ============================================================ 8. affaiblissement et fin de l'URSS
    wf = lambda x, occ=1: wt('fin', x, occ)
    f1, f2, f3, f4 = cut('fin', "l'Union"), cut('fin', 'Les', d=0.37), cut('fin', 'Arrivé'), cut('fin', 'Mais')
    plan(f0, f1, 'apollo_soyouz', (0.42, 0.5), 1.0, (0.58, 0.5), 1.0,
         sur=ET('Apollo-Soyouz, 1975', 'poignée de main dans l’espace', f0, f1 + 0.25))
    plan(f1, f2, 'file_attente_1990', (0.30, 0.5), 1.0, (0.50, 0.5), 1.0,
         sur=ET('Pénurie', 'file d’attente, Estonie soviétique, 1990', f1, f2 + 0.25))
    doc(f2, f3, 'chaine_balte', box=(150, 1000), foyer=(0.5, 0.5),
        sur=ET('Chaîne balte', 'Tallinn, 1989', f2, f3 + 0.25))
    # V3 : retour à la photographie de la V1 (PHO-0071, cadrage d'origine) ; sur celle de Tallinn, Gorbatchev est au bord droit
    plan(f3, f4, 'gorbatchev_1990', (0.56, 0.42), 1.0, (0.56, 0.41), 1.08,
         sur=ET('Mikhaïl Gorbatchev', 'à Washington, en 1990', f3, f4 + 0.25))
    t1 = wf('régimes')
    f5 = cut('fin', 'En', 3, d=0.55)
    carte(f4, f5, lambda t: K.etat_effondrement(sum(rampe(t, t1 + 0.42 * i, 0.4) for i in range(6))))
    f6 = cut('fin', 'Deux')
    plan(f5, f6, 'mur_28dec89', (0.42, 0.45), 1.0, (0.40, 0.42), 1.08,
         sur=ET('Le mur de Berlin', 'percé par les passants, 28 décembre 1989', f5, f6 + 0.25))
    f7 = cut('fin', 'La')
    tdis = wf('Deux')
    carte(f6, f7, lambda t: K.etat_fin_urss(sl(t, tdis + 0.2, tdis + 2.4)))
    es0 = cut('essentiel', 'Ce', d=0.30)
    # V3 : « seule superpuissance mondiale » : drapeau américain qui flotte, en plein cadre (carte polaire retirée)
    plan(f7, es0, 'drapeau_us', (0.5, 0.5), 1.0, (0.5, 0.47), 1.07, grad=(860, 1060, 0.78))   # dégradé renforcé : sous-titres lisibles sur les rayures blanches

    # ============================================================ 9. ce qu'il faut retenir (contenu fixé par l'éditeur)
    we_ = lambda x, occ=1: wt('essentiel', x, occ)
    items = [('Deux blocs opposés', 'Les États-Unis et leurs alliés face à', 'l’Union soviétique et au bloc communiste.', we_('Deux')),
             ('L’équilibre de la terreur', 'La menace nucléaire dissuade les deux', 'puissances de s’affronter directement.', we_("L'équilibre")),
             ('Une rivalité mondiale', 'Guerres indirectes, propagande, course', 'aux armements et conquête spatiale.', we_('Une')),
             ('La fin du conflit', 'Chute du mur de Berlin en 1989,', 'disparition de l’URSS en 1991.', we_('fin'))]
    film.plan(es0, m.DUREE + 1, lambda t, ts, te: m.fiche(t, we_('Ce') - 0.1, 'La guerre froide', '1947 – 1991',
                                                          we_('guerre'), we_('1947'), items, frise=False, y0=676, pas=258, y_titre=130),
              fond_blanc=True)


def smooth_lin(t, a, b):
    from charte import smooth, clamp
    return smooth(clamp((t - a) / (b - a)))
