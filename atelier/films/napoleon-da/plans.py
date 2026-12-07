"""Découpage de Napoléon (temps de la narration Vivienne, en secondes). Chaque plan : image en couleurs plein écran,
caméra limitée au zoom avant, au panoramique latéral ou au plan fixe ; une surimpression au plus (date, étiquette)."""

def construire(m):
    wt, S, E, plan, film = m.wt, m.S, m.E, m.plan, m.film
    D, ET = m.D, m.ET
    cut = lambda scene, word, occ=1, d=0.15: wt(scene, word, occ) - d

    # ============================================================ 1. intro (validée au test animé)
    b1, b2, b3, b4 = cut('intro', 'À', 2), cut('intro', 'Quelques'), cut('intro', 'Et', d=0.12), cut('intro', 'Son', 2, d=0.12)
    plan(0.0, b1, 'gros', (0.53, 0.34), 1.32, (0.53, 0.33), 1.42)
    plan(b1, b2, 'gerard', (0.53, 0.25), 1.70, (0.53, 0.24), 1.82)
    plan(b2, b3, 'friedland', (0.36, 0.5), 1.12, (0.54, 0.5), 1.12)
    plan(b3, b4, 'arc', (0.47, 0.5), 1.0, (0.47, 0.5), 1.015)
    t_titre = wt('intro', 'Napoléon') - 0.08
    o1 = cut('origines', 'Napoléon', d=0.2)
    plan(b4, o1, 'gros', (0.50, 0.44), 1.04, (0.50, 0.43), 1.09, grad=True,
         sur=lambda fr, t: m.ouverture(fr, t, t_titre, 'Napoléon', 'Du général à l’empereur'))

    # ============================================================ 2. origines
    o2 = cut('origines', 'À', 2)
    film.plan(o1, o2, m.corse(), fond_blanc=True)
    o3 = cut('origines', 'Le')
    plan(o2, o3, 'callet', (0.50, 0.30), 1.30, (0.50, 0.29), 1.40,
         sur=ET('Louis XVI', 'Roi de France', 'origines', 'monarchie,', o3 + 0.1, y0=1040))
    r0 = cut('revolution', 'En')
    film.plan(o3, r0, m.continent(), fond_blanc=True)

    # ============================================================ 3. révolution
    r1 = cut('revolution', 'La', 2)
    plan(r0, r1, 'bastille', (0.30, 0.5), 1.0, (0.55, 0.5), 1.0, sur=D('1789', '1789,', 'revolution', t1=r1 + 0.15))
    r2 = cut('revolution', 'Dans')
    plan(r1, r2, 'tuileries', (0.35, 0.5), 1.0, (0.62, 0.5), 1.0, sur=D('1792', '1792', 'revolution', t1=r2 + 0.15))
    r3 = cut('revolution', 'Ses')
    plan(r2, r3, *m.CADRE['lieutenant'])
    p0 = cut('pouvoir', 'En')
    plan(r3, p0, *m.CADRE['pyramides'])

    # ============================================================ 4. pouvoir
    p1 = cut('pouvoir', 'Il')
    plan(p0, p1, *m.CADRE['brumaire'], sur=D('1799', '1799,', 'pouvoir', t1=wt('pouvoir', 'profitant') + 1.6))
    e0 = cut('empereur', 'Cinq')
    plan(p1, e0, 'consul', (0.50, 0.26), 1.45, (0.50, 0.25), 1.58,
         sur=ET('Premier consul', None, 'pouvoir', 'Premier', e0 + 0.1))

    # ============================================================ 5. empereur (1804 validé au test animé)
    e1 = cut('empereur', 'Il', 2)
    plan(e0, e1, 'gerard', (0.53, 0.47), 1.06, (0.53, 0.46), 1.13,
         sur=D('1804', '1804,', 'empereur', 'Empereur des Français', 'empereur'))
    e2 = cut('empereur', 'La')
    plan(e1, e2, 'sacre', (0.40, 0.5), 1.0, (0.56, 0.5), 1.0)
    c0 = cut('conquerant', 'Napoléon')
    plan(e2, c0, 'trone', (0.50, 0.30), 1.10, (0.50, 0.29), 1.20)

    # ============================================================ 6. conquérant
    c1 = cut('conquerant', 'En')
    plan(c0, c1, 'stbernard', (0.50, 0.40), 1.05, (0.50, 0.38), 1.14)
    c2 = cut('conquerant', 'À', 2)
    plan(c1, c2, 'austerlitz', (0.40, 0.5), 1.0, (0.60, 0.5), 1.0,
         sur=D('1805', '1805,', 'conquerant', 'Austerlitz', 'Austerlitz', t1=c2 + 0.15))
    f0 = cut('reformes', 'Mais')
    film.plan(c2, f0, m.europe1812(), fond_blanc=True)

    # ============================================================ 7. réformes
    f1 = cut('reformes', 'Il', 2)
    plan(f0, f1, 'cabinet', (0.50, 0.30), 1.10, (0.50, 0.29), 1.20)
    f2 = cut('reformes', 'Il', 3)
    m.doc(f1, f2, **m.CADRE['code'], sur=ET('Le Code civil', None, 'reformes', 'Code', cut('reformes', 'Il', 3) + 0.1, y0=1040))
    f3 = cut('reformes', 'Il', 4)
    plan(f2, f3, *m.CADRE['institutions'])
    s0 = cut('sombre', 'Napoléon')
    plan(f3, s0, 'arc', (0.47, 0.5), 1.0, (0.47, 0.5), 1.015,
         sur=ET('L’Arc de Triomphe', 'Paris', 'reformes', 'également', s0 + 0.2, y0=330))

    # ============================================================ 8. sombre
    s1 = cut('sombre', 'Son')
    plan(s0, s1, *m.CADRE['controverse'])
    s2 = cut('sombre', 'En')
    plan(s1, s2, 'eylau', (0.36, 0.5), 1.0, (0.58, 0.5), 1.0)
    ch0 = cut('chute', 'En')
    m.doc(s2, ch0, **m.CADRE['esclavage'], sur=D('1802', '1802,', 'sombre', t1=ch0 + 0.15, base=1290, sombre=True))

    # ============================================================ 9. chute
    ch1 = cut('chute', 'Mais')
    film.plan(ch0, ch1, m.russie(), fond_blanc=True)
    ch2 = cut('chute', 'Ses')
    plan(ch1, ch2, *m.CADRE['retraite'])
    ch3 = cut('chute', 'En', 2)
    plan(ch2, ch3, *m.CADRE['campagne1814'])
    cj0 = cut('centjours', 'Mais')
    plan(ch3, cj0, *m.CADRE['abdication'], sur=D('1814', '1814,', 'chute', t1=cj0 + 0.15))

    # ============================================================ 10. cent-jours
    cj1 = cut('centjours', 'Cette')
    plan(cj0, cj1, *m.CADRE['retour_elbe'], sur=D('1815', '1815.', 'centjours', t1=cj1 + 0.15))
    cj2 = cut('centjours', 'Elle')
    plan(cj1, cj2, *m.CADRE['cent_jours'], sur=ET('Les Cent-Jours', None, 'centjours', 'Cent-Jours.', cj2 + 0.1))
    x0 = cut('exil', 'Cette')
    plan(cj2, x0, *m.CADRE['waterloo'], sur=ET('Waterloo', 'Belgique actuelle', 'centjours', 'Waterloo,', x0 + 0.1))

    # ============================================================ 11. exil
    x1 = cut('exil', 'Il')
    film.plan(x0, x1, m.sainte_helene(), fond_blanc=True)
    x2 = cut('exil', 'Aujourd\'hui,')
    plan(x1, x2, *m.CADRE['mort'], sur=D('1821', '1821,', 'exil', t1=x2 + 0.15))
    h0 = cut('heritage', 'Plus')
    plan(x2, h0, *m.CADRE['tombeau'], sur=ET('Les Invalides', 'Paris', 'exil', 'Invalides,', h0 + 0.1))

    # ============================================================ 12. héritage
    h1 = cut('heritage', 'Génie')
    plan(h0, h1, 'trone', (0.50, 0.30), 1.45, (0.50, 0.28), 1.55)   # 2e emploi d'Ingres, gros plan (dôme exclu)
    h2 = cut('heritage', 'il')
    plan(h1, h2, 'stbernard', (0.50, 0.30), 1.30, (0.50, 0.29), 1.40)
    h3 = cut('heritage', 'Une')
    plan(h2, h3, 'friedland', (0.62, 0.5), 1.0, (0.80, 0.5), 1.0)
    es0 = cut('essentiel', 'Ce', d=0.25)
    m.doc(h3, es0, **m.CADRE['institutions_auj'])

    # ============================================================ 13. ce qu'il faut retenir
    w = lambda x, occ=1: wt('essentiel', x, occ)
    if 'réformateur' in [m.norm(x['w']) for x in m.MIN['essentiel']['words']]:
        # Fiche thématique (doctrine pédagogique du 07/12/2026) : quatre idées essentielles, puces corail indépendantes,
        # chaque idée apparaît quand la voix en prononce l'intitulé.
        items = [('Du général à l’empereur', 'Prise du pouvoir en 1799,', 'empereur en 1804.', w('Du')),
                 ('Un grand réformateur', 'Code civil, préfets, lycées :', 'des institutions toujours vivantes.', w('Un')),
                 ('Un dirigeant autoritaire', 'Libertés restreintes,', 'rétablissement de l’esclavage.', w('Un', 2)),
                 ('La conquête puis la chute', 'Une grande partie de l’Europe dominée,', 'défaite à Waterloo en 1815.', w('La'))]
        kw = dict(frise=False, y0=820, pas=262)
    else:                                   # première version (frise chronologique, narration du 07/12/2026 matin)
        items = [('1799', 'Arrive au pouvoir après', 'la Révolution française.', w('arrive')),
                 ('1804', 'Devient empereur', 'des Français.', w('devient')),
                 ('1815', 'Définitivement vaincu', 'à Waterloo.', w('définitivement'))]
        kw = {}
    film.plan(es0, m.DUREE + 1, lambda t, ts, te: m.fiche(t, w('Ce') - 0.1, 'Napoléon Bonaparte', '1769 – 1821',
                                                          w('Napoléon'), w('1769-1821.'), items, **kw), fond_blanc=True)
