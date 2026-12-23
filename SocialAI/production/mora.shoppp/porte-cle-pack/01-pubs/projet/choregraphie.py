"""Les 5 pubs : qui est à l'écran, quand, dans quelle pose. Aucun calcul 3D ici. Temps calés sur les mots de la voix (donnees/pub-N.json).
Pose = (x, y, z en mm, rotation x, y, z en degrés, échelle). Cadre à z=0 : 100 mm de large, 178 mm de haut, centre (0, 0)."""
import json, os
D = os.path.dirname(os.path.abspath(__file__)); lire = lambda n: json.load(open(f'{D}/donnees/pub-{n}.json', encoding='utf-8'))
# modèle : dossier, prénom, base, dessus (couleurs confirmées seulement : ni violet ni crème)
MOD = dict(emma=('01-bulle', 'EMMA', 'noir', 'blanc'), lucas=('02-eclair', 'LUCAS', 'bleu', 'blanc'), lea=('03-coeur', 'LÉA', 'rouge', 'blanc'), hugo=('04-gaming', 'HUGO', 'jaune', 'noir'), noah=('05-vintage', 'NOAH', 'vert', 'blanc'), ines=('06-vague', 'INÈS', 'orange', 'blanc'), dix=('../01-pubs/projet/modeles', 'CHRISTOPHE', 'bleu', 'blanc'))
SIX = ['emma', 'lucas', 'lea', 'hugo', 'noah', 'ines']; STYLE = dict(emma='Bulle', lucas='Éclair', lea='Cœur', hugo='Gaming', noah='Vintage', ines='Vague')
LOIN_D, LOIN_G, HAUT, BAS = (150, 0, 0, 0, 60, 30, 1), (-150, 0, 0, 0, -60, -30, 1), (0, 170, 30, 50, 0, 40, 1), (0, -170, 30, -50, 0, -40, 1)

class Pub:
    def __init__(s, n):
        s.n = n; s.d = lire(n); s.T = s.d['duree']; s.act = {}; s.cam = [(0, (0, 0, 420, 0), 'pose')]; s.sons = []; s.cartes = []; s.confettis = []
    def m(s, i, j=0): return s.d['phrases'][i]['mots'][j][0]
    def fin(s, i): return s.d['phrases'][i]['fin']
    def acteur(s, k, mod, pose, couleurs=None, eclate=0): s.act[k] = dict(mod=mod, clefs=[(0, pose, 'pose')], couleurs=couleurs, eclate=[(0, eclate)]*1, lettres=[]); return k
    def va(s, k, t, pose, e='vif', son=None):
        s.act[k]['clefs'].append((t, pose, e)); son and s.son(t, son)
    def son(s, t, nom, v=1.): s.sons.append((round(t, 3), nom, v))
    def camera(s, t, x, y, d, roulis=0, e='doux'): s.cam.append((t, (x, y, d, roulis), e))
    def carte(s, nature, t0, t1, texte, x=540, y=430, **k): s.cartes.append(dict(nature=nature, t0=round(t0, 3), t1=round(t1, 3), texte=texte, x=x, y=y, **k))
    def grille(s, t, e='vif', dt=.05, pre='g_', ech=.45):
        for i, q in enumerate(SIX): s.va(pre+q, t+i*dt, (24*(1 if i % 2 else -1)+3, 29-28*(i//2), 0, -14, 16 if i % 2 else -16, 7, ech), e, 'pop')
    def vague(s, t, pre, sens=1, dt=.06, av=False):
        """Chaque porte-clé de la grille saute et pivote à son tour, puis revient."""
        s.son(t, 'pop')
        for i, q in enumerate(SIX):
            c = s.act[pre+q]['clefs']; p = c[0][1] if av else c[-1][1]; j = i if sens > 0 else 5-i; n = [(t+j*dt, (p[0], p[1]+3, 16, -30, -p[4], p[5]+5, p[6]*1.08), 'vif'), (t+j*dt+.5, p, 'vif')]; s.act[pre+q]['clefs'] = [c[0]]+n+c[1:] if av else c+n
    def six(s, depart=BAS, pre='g_'):
        for i, q in enumerate(SIX): s.acteur(pre+q, q, depart[:6]+(.45,))
    def sort(s, ks, t, pose=HAUT, dt=.03):
        for i, k in enumerate(ks): e = s.act[k]['clefs'][-1][1][6]; s.va(k, t+i*dt, pose[:6]+(e,), 'doux')
    def message(s, t, t1, noms, ks=None):
        """Bulle de message : le prénom s'écrit, puis son porte-clé arrive dessous."""
        s.carte('message', t, t1, noms, 540, 640); s.son(t, 'pop'); L = max(map(len, noms)); [s.son(t+.2+.06*j, 'touche', .5) for j in range(L)]; ks = ks or [next(k for k in SIX if MOD[k][1] == noms[0])]
        for i, k in enumerate(ks):
            e = .99 if len(ks) == 1 else .7; p = (4, -14 if len(ks) == 1 else 4-24*i, 0, -20, 18-34*(i % 2), 9, e); s.acteur('r_'+k, k, BAS[:6]+(e,)); s.va('r_'+k, t+.2+.06*L+i*.07, p, son='pop'); s.va('r_'+k, t+1.15+i*.05, p[:3]+(-30, -p[4], 6, e), 'doux'); s.va('r_'+k, t1-.06, LOIN_G[:6]+(e,), 'doux')
    def couleurs(s, t0, pas, mod, C, pose, fin, pre='c'):
        """Même porte-clé, la couleur change d'un coup à chaque petit saut."""
        for i, c in enumerate(C):
            k = s.acteur(f'{pre}{i}', mod, LOIN_D[:6]+(pose[6],), c); s.act[k]['fenetre'] = (t0+i*pas if i else -9, t0+(i+1)*pas if i < len(C)-1 else 999); s.va(k, t0-.12, pose)
            for j in range(1, len(C)): s.va(k, t0+j*pas-.04, pose[:4]+(pose[4]*(-1)**j, pose[5]+(4 if j % 2 else 0), pose[6]*(1.05 if j % 2 else 1)), son='pop' if i == 0 else None)
            s.va(k, fin, LOIN_G[:6]+(pose[6],), 'doux')
    def prix(s, t, t1, txt, sous, y=430): s.carte('prix', t, t1, txt, 540, y, sous=sous); s.son(t, 'clac')

def pub1():
    s = Pub('1'); m = s.m; H = (6, 4, 0, -24, 24, 12, .99); s.acteur('emma', 'emma', H); s.va('emma', .1, (2, 2, 6, -34, -12, 8, 1.02), son='souffle'); s.va('emma', 1.05, H); a = s.act['emma']; a['lettres'] = [m(1, j)-.06 for j in range(4)]; a['eclat_debut'] = True
    [s.son(m(1, j)+.02, 'clac') for j in range(4)]; s.camera(0, 0, 0, 420); s.camera(m(1, 0), 0, 0, 380)
    s.va('emma', m(2, 3)-.1, (4, 2, 10, -52, 8, 20, 1.02), son='souffle'); s.va('emma', m(2, 5)-.1, (34, -8, 0, -20, 34, 16, 1.7), son='souffle')
    s.acteur('dix', 'dix', LOIN_D[:6]+(.92,)); s.acteur('lea', 'lea', LOIN_D[:6]+(.99,)); t = m(3)
    s.sort(['emma'], t-.12, LOIN_G); s.va('dix', t, (2, 4, 0, -20, 14, 22, .82), son='souffle'); s.va('dix', m(3, 5), (2, 4, 0, -20, -14, 26, .84)); t = m(3, 6); s.sort(['dix'], t-.12, LOIN_G); s.va('lea', t, (6, 2, 0, -22, 18, 10, 1.), son='souffle')
    s.six(); t = m(4)-.1; s.sort(['lea'], t, HAUT); s.grille(t+.1); s.sort(['g_'+q for q in SIX], m(4, 4)-.15, HAUT); s.message(m(4, 4), s.fin(4)+.2, ['EMMA'])
    t = m(5)-.12; s.va('emma', t-.02, (4, 0, 0, -20, -22, 12, .99), son='souffle'); s.prix(t+.15, s.T-.12, '6,99 €', 'anneau métal inclus'); s.va('emma', s.T-1.1, H, 'doux'); s.camera(s.T-1.15, 0, 0, 420); a['eclate_fin'] = s.T-.75; s.son(s.T-.75, 'souffle'); return s

def pub2():
    s = Pub('2'); m = s.m; s.six(BAS)
    for q in SIX: s.act['g_'+q]['clefs'] = []
    for i, q in enumerate(SIX): s.act['g_'+q]['clefs'] = [(0, (24*(1 if i % 2 else -1)+3, 29-28*(i//2), 0, -14, 16 if i % 2 else -16, 7, .45), 'pose')]; s.va('g_'+q, m(0, 2)+i*.05, (24*(1 if i % 2 else -1)+3, 29-28*(i//2), 0, -14, 16 if i % 2 else -16, -7 if i % 2 else 12, .48)); s.acteur('p_'+q, q, LOIN_D[:6]+(.99,))
    s.vague(.05, 'g_', dt=.04, av=True); s.sort(['g_'+q for q in SIX], m(1)-.3, HAUT); s.son(m(1)-.3, 'souffle')
    for i, q in enumerate(SIX):
        t = m(1, i)-.08; f = m(1, i+1)-.1 if i < 5 else m(2)-.1; s.va('p_'+q, t, (3, 2, 0, -22, 22 if i % 2 else -20, 12 if i % 2 else 9, .99), son='souffle'); s.va('p_'+q, t+.45, (3, 2, 8, -14, -14 if i % 2 else 18, 10, 1.02), 'doux'); s.sort(['p_'+q], f, LOIN_G); s.carte('style', t+.04, f+.02, STYLE[q], 540, 480)
    C = [('noir', 'blanc'), ('bleu', 'blanc'), ('rouge', 'blanc'), ('jaune', 'noir'), ('vert', 'blanc'), ('orange', 'blanc')]; t0 = m(2); pas = (s.fin(2)-t0+.1)/6
    s.couleurs(t0, pas, 'emma', C, (4, 2, 0, -22, 18, 11, .99), m(3)-.12)
    s.message(m(3), s.fin(3)+.2, ['LUCAS']); t = m(4)-.1
    for i, q in enumerate(SIX): s.va('g_'+q, t+i*.05, (24*(1 if i % 2 else -1)+3, 29-28*(i//2), 0, -14, 16 if i % 2 else -16, 7, .45), 'vif', 'pop')
    s.vague(m(4, 1), 'g_'); s.vague(s.T-1.35, 'g_', -1); s.prix(t+.3, s.T-.12, '6,99 €', 'anneau métal inclus', 335); return s

def pub3():
    s = Pub('3'); m = s.m; H = (6, 3, 0, -22, 22, 12, .99); s.acteur('emma', 'emma', H); s.confettis = [0., m(5)]; s.son(.02, 'pop'); s.va('emma', m(0, 5), (4, 3, 6, -18, -20, 9, 1.02), son='souffle'); s.sort(['emma'], m(1)-.25, HAUT)
    for i, (q, x, y, r) in enumerate((('lea', 0, 33, 8), ('hugo', 4, 2, -4), ('lucas', 2, -26, 9))): s.acteur(q, q, (LOIN_D if i % 2 else LOIN_G)[:6]+(.86,)); s.va(q, m(1, i)-.08, (x, y, 0, -20, 16 if i % 2 else -16, r, .86), son='clac'); s.va(q, m(1, 6)+i*.08, (x, y, 6, -46, 6, r, .88), 'vif')
    t = m(2)-.1; s.sort(['lea', 'hugo', 'lucas'], t, HAUT); s.six(BAS); s.grille(t+.08); j = [k for k in ('ses',)]; tc = m(2, 4)-.05; s.sort(['g_'+q for q in SIX], tc-.2, BAS, .01)
    s.couleurs(tc+.1, .3, 'lea', [('bleu', 'blanc'), ('vert', 'blanc'), ('rouge', 'blanc')], (6, 2, 0, -22, 18, 10, .99), m(3)-.12)
    s.message(m(3), s.fin(3)+.2, ['LÉA']); t = m(4)-.1; s.carte('badge', t+.1, m(5)-.15, '2 jours ouvrés', 540, 470, sous='après réception du prénom'); s.son(t+.1, 'pop')
    s.va('lea', t, (6, -2, 0, -24, 26, 10, 1.02), son='souffle'); s.va('lea', m(4, 5), (6, -2, 4, -18, -18, 8, 1.02)); s.sort(['lea'], m(5)-.2, LOIN_G); s.va('emma', m(5)-.12, H, son='souffle'); s.prix(m(5)+.05, s.T-.12, '6,99 €', 'le porte-clé'); s.va('emma', m(5)+.9, H[:4]+(12, 14, 1.02), 'doux'); s.va('emma', s.T-.7, H, 'doux'); return s

def pub4():
    s = Pub('4'); m = s.m; H = (5, 3, 0, -26, 20, 10, 1.); s.acteur('emma', 'emma', H); s.camera(m(0)+.05, 6, 2, 210); s.son(m(0)+.05, 'souffle'); s.camera(m(0, 1), 12, 3, 120, 6); s.son(m(0, 1), 'souffle'); s.va('emma', m(0, 4), (4, 3, 0, -52, 12, 16, 1.1), son='souffle'); s.camera(m(0, 4), 8, 1, 105, -4)
    t = m(1); s.va('emma', t, (0, 0, 0, -76, 0, 4, 1.1), son='souffle'); s.camera(t, 20, 0, 120, 0); s.camera(t+1.4, -2, 0, 120, 0); s.carte('badge', m(1, 3)-.05, s.fin(1)+.15, '1 mm de relief', 540, 480); s.son(m(1, 3)-.05, 'pop')
    t = m(2); a = s.act['emma']; s.va('emma', t-.1, (4, 0, 0, -48, 26, 14, 1.1), son='souffle'); s.camera(t-.1, 0, 4, 330); a['ecarte'] = [(t-.02, 1), (m(2, 3)-.1, 0)]; s.son(m(2, 3), 'clac'); s.va('emma', m(2, 4), (4, 0, 0, -60, -20, 12, 1.1)); s.camera(m(2, 4), 16, 2, 135, 5); s.camera(m(2, 6), -14, 0, 135, -3)
    s.six(); t = m(3)-.1; s.camera(t-.1, 0, 0, 420); s.sort(['emma'], t-.12, HAUT); s.grille(t+.05); s.sort(['g_'+q for q in SIX], m(3, 4)-.15, HAUT); s.message(m(3, 5), s.fin(3)+.2, ['NOAH']); t = m(4)-.12; s.va('emma', t, H, son='souffle'); s.prix(t+.15, s.T-.12, '6,99 €', 'anneau métal inclus'); s.va('emma', t+.9, (5, 3, 0, -20, -16, 12, 1.02), 'doux'); s.va('emma', s.T-1.05, H, 'doux'); return s

def pub5():
    s = Pub('5'); m = s.m; E, L, A = (2, 27, 0, -20, 18, 8, .84), (2, 0, 0, -20, -16, 5, .84), (2, -27, 0, -20, 16, 8, .84); K = ['emma', 'lucas', 'lea']
    for k, p in zip(K, (E, L, A)): s.acteur(k, k, p)
    for i, (k, p) in enumerate(zip(K, (E, L, A))): s.va(k, .1+i*.12, p[:2]+(14, -34, -p[4], p[5], .88), son='pop'); s.va(k, m(0, 7)+i*.1, p, son='pop' if i == 0 else None)
    t = m(1)-.1; s.sort(['lea'], t, BAS); s.va('emma', t, (2, 18, 0, -20, 20, 9, .98), son='souffle'); s.va('lucas', t+.05, (2, -20, 0, -20, -18, 6, .98)); s.prix(m(1, 5)-.05, m(2)-.15, '11,99 €', 'le lot de 2', 345)
    s.va('emma', m(1, 5), (2, 18, 8, -34, -20, 12, 1.)); s.va('lucas', m(1, 5)+.06, (2, -20, 8, -34, 20, 3, 1.)); s.va('emma', m(1, 5)+1., (2, 18, 0, -18, 20, 9, .98)); s.va('lucas', m(1, 5)+1.06, (2, -20, 0, -18, -18, 6, .98))
    t = m(2)-.1; s.va('emma', t, E, son='souffle'); s.va('lucas', t+.04, L); s.va('lea', t+.08, A); s.son(t+.2, 'clac'); s.prix(m(2, 5)-.05, m(3)-.15, '15,99 €', 'le lot de 3', 345)
    for i, (k, p) in enumerate(zip(K, (E, L, A))): s.va(k, m(2, 5)+.1+i*.09, p[:2]+(12, -34, -p[4], p[5]+4, .9)); s.va(k, m(2, 5)+1.15+i*.09, p)
    for i, (k, p) in enumerate(zip(K, (E, L, A))): s.va(k, m(3, 1)+i*.09, p[:3]+(-50, 0, p[5]+6, .86), son='souffle' if i == 0 else None); s.va(k, m(3, 4)+i*.09, p[:3]+(-16, 30, p[5], .86))
    t = m(4)+.55; s.sort(K, t, HAUT); s.message(m(4, 4)-.3, s.fin(4)+.05, ['EMMA', 'LUCAS', 'LÉA'], K); t = s.fin(4)-.02
    for i, (k, p) in enumerate(zip(K, (E, L, A))): s.va(k, t+i*.05, p, 'vif', 'pop')
    return s
PUBS = {'1': pub1, '2': pub2, '3': pub3, '4': pub4, '5': pub5}
