"""Moteur des porte-clés Mora : formes relevées sur les vues de face, polices « Mora », pièces 2D de chaque prénom.
Une lettre visible sur les photos vient de la photo ; les autres viennent de polices libres (SIL OFL) ajustées au même dessin."""
import json, math, os, functools, unicodedata, zipfile
import shapely
from shapely.geometry import shape
from shapely.ops import transform
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from moteur import np, m3, af, Polygon, Point, LineString, box, unary_union, orient, ICI, lettre as _lettre, polys, bouche, trait, coupe, tri, stl, apercu, COULEURS, tranches, nettoie
lire = lambda f: json.load(open(os.path.join(ICI, f)))
F3 = {n: ({k: shape(g) for k, g in d['formes'].items()}, d['trou']) for n, d in lire('formes3.json').items()}; F1 = {n: [shape(g) for g in d['mot']] for n, d in lire('formes.json').items() if n[0] == 'b' and n != 'badge'}
CAP = 700; FOND, RELIEF = 3.0, 1.0; TROU, PAROI = 5.0, 2.6            # mm ; 1000 unités de police = « Taille » dans Bambu Studio
NOIR0 = 2.6                                                           # HUGO : la surface noire occupe 2,6 -> 3,0 mm
BASE = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789&-\''; ACC = 'ÀÂÄÇÉÈÊËÎÏÔÖÙÛÜŸÑ'; CARS = list(BASE+ACC)
STYLES = dict(bulle=('noir', 'blanc'), eclair=('bleu', 'blanc'), coeur=('rouge', 'blanc'), badge=('jaune', 'noir'), classique=('vert', 'creme'), vague=('violet', 'creme')); TEXTE2 = ('bulle', 'eclair', 'coeur'); PLAQUE = ('badge', 'classique', 'vague')
TITRE = dict(bulle='Bubble 3D', eclair='Eclair sport', coeur='Coeur signature', badge='Gaming', classique='Vintage', vague='Vague pastel'); FAMILLE = dict(bulle='Bulle', eclair='Eclair', coeur='Coeur', badge='Gaming', classique='Vintage', vague='Vague')
EXEMPLE = dict(bulle='EMMA', eclair='LUCAS', coeur='LÉA', badge='HUGO', classique='NOAH', vague='INÈS')
PRENOMS = {3: 'LÉA MIA ZOÉ EVA LOU TOM LÉO MAX NOÉ IDA ANA GUY', 4: 'EMMA NOAH HUGO INÈS JADE LINA ADAM LILA PAUL ENZO ELSA NINA ROSE LOLA', 5: 'LUCAS JULES ALICE MANON CHLOÉ CLARA LÉANA LOUIS MARIE AMINE SARAH SOFIA', 6: 'ARTHUR LOUISE NATHAN MAXIME ROMANE JULIEN SAMUEL THOMAS',
           7: 'CAMILLE YASMINE MOHAMED VALÉRIE ANTOINE CHARLES MARGAUX AURÉLIE', 8: 'JEAN-LUC NATHALIE ÉLÉONORE VALENTIN BENJAMIN CLÉMENCE FRÉDÉRIC', 9: 'FRANÇOISE ALEXANDRE ANGÉLIQUE CHRISTINE STÉPHANIE GUILLAUME', 10: 'CHRISTELLE CHRISTOPHE BERNADETTE CONSTANTIN MAXIMILIEN'}
def noms_palier(lo, hi): return [p for k in range(lo, hi+1) for p in PRENOMS[k].split()]

# ---------- lettres ----------
def norme(d, angle, ref):
    """Redresse un mot relevé et le met à 700 unités de haut, ligne de base à 0."""
    G = {k: af.rotate(g, -angle, origin=(0, 0)) for k, g in d.items()}; h = np.median([G[k].bounds[3]-G[k].bounds[1] for k in ref]); y = np.median([G[k].bounds[1] for k in ref]); s = CAP/h
    return {k: af.scale(af.translate(g, 0, -y), s, s, origin=(0, 0)) for k, g in G.items()}, s
def droit(g):
    """Remet debout une lettre posée sur l'arc (largeur minimale)."""
    a = min(np.arange(-24, 24.1, .5), key=lambda a: (lambda b: (b[2]-b[0]))(af.rotate(g, a, origin='centroid').bounds)); g = af.rotate(g, a, origin='centroid'); b = g.bounds; s = CAP/(b[3]-b[1]); return af.scale(af.translate(g, -b[0], -b[1]), s, s, origin=(0, 0))
def releves():
    R = {}; mis = lambda g: af.scale(af.translate(g, 0, -g.bounds[1]), CAP/(g.bounds[3]-g.bounds[1]), CAP/(g.bounds[3]-g.bounds[1]), origin=(0, 0))
    old = {}
    for w, ang in (('LUCAS', -7.5), ('HUGO', 0)):
        for c, g in zip(w, F1['b'+w]): old.setdefault(c, mis(af.rotate(g, -ang, origin='centroid')))
    a = F1['bLÉA']; old['L'] = mis(af.rotate(a[0], 5.5, origin='centroid')); E, _ = norme(F3['bulle'][0], 0, 'EMmA'); R['bulle'] = {**old, 'E': E['E'], 'M': E['m'], 'A': E['A']}
    d, _ = norme(F3['eclair'][0], 3.2, 'LUCAS'); R['eclair'] = {c: d[c] for c in 'LUCAS'}; R['eclair+'] = (d, 3.2)
    d, _ = norme(F3['coeur'][0], 6.5, 'LEA'); R['coeur'] = {**{c: d[c] for c in 'LEA'}, 'É': unary_union([d['E'], d['´']])}; R['coeur+'] = (d, 6.5)
    d, _ = norme(F3['badge'][0], 0, 'HUGO'); R['badge'] = {c: d[c] for c in 'HUGO'}; R['badge+'] = (d, 0)
    d, _ = norme(F3['vague'][0], 0, 'INES'); R['vague'] = {**{c: d[c] for c in 'INES'}, 'È': unary_union([d['E'], d['`']])}; R['vague+'] = (d, 0)
    d = F3['classique'][0]; R['classique'] = {c: droit(d[c]) for c in 'NOAH'}; s = CAP/np.median([d[c].bounds[3]-d[c].bounds[1] for c in 'OA']); R['classique+'] = ({k: af.scale(g, s, s, origin=(0, 0)) for k, g in d.items()}, 0)
    mince = lambda g, k: g.buffer(-k)
    for a in ('coeur', 'vague'):              # mêmes lettres rondes : on complète avec celles des autres photos
        b = 'vague' if a == 'coeur' else 'coeur'
        for c, g in {**{c: mis(mince(g, 16)) for c, g in old.items()}, 'M': mis(mince(R['bulle']['M'], 22)), **{c: g for c, g in R[b].items() if len(c) == 1 and c in 'LEAINS'}}.items(): R[a].setdefault(c, g)
    for c in 'IN': R['bulle'].setdefault(c, mis(R['vague'][c].buffer(12)))
    for c in 'HGO': R['eclair'].setdefault(c, af.skew(R['badge'][c], 4, 0, origin=(0, 0)))
    return R
RELEVE = releves()
#          police de complément, largeur, graisse, rondeur, penché, écart, contour du fond
STYLE = {'bulle': ('Sniglet-ExtraBold.ttf', .84, .016, .02, 0, .035, .150), 'eclair': ('Quantico-Bold.ttf', .82, .040, .014, 17, .05, .185), 'coeur': ('Sniglet-ExtraBold.ttf', .80, -.012, .02, 0, .04, .185),
         'badge': ('Quantico-Bold.ttf', .92, .032, 0, 14, .07, 0), 'classique': ('Caprasimo-Regular.ttf', .72, .008, .035, 0, .06, 0), 'vague': ('Sniglet-ExtraBold.ttf', .80, -.006, .02, 0, .04, 0)}
MINCE = dict(bulle=110, eclair=108, coeur=112, badge=104, classique=108, vague=108); SERRE = 34; HAUT = dict(bulle=1.32, coeur=1.32, eclair=1.27, badge=1.15, classique=1.20, vague=1.24); BAS = dict(bulle=-.24, coeur=-.05, eclair=-.16, badge=-.12, classique=-.18, vague=-.20)
def epais_egal(q, w, angle):
    lo, hi = 0, 400
    while hi-lo > 2: m = (lo+hi)/2; lo, hi = (m, hi) if not q.buffer(-m/2).is_empty else (lo, m)
    return q.buffer(max(0, (w-lo)/2), join_style='mitre' if angle else 'round', mitre_limit=1.6) if lo < w else q
def epaissir(g, w):
    """Aucun trait sous w."""
    for _ in range(8):
        fin = unary_union([p for p in polys(g.difference(g.buffer(-w/2).buffer(w/2+2))) if p.area > 900])
        if fin.is_empty: break
        g = g.union(fin.buffer(w*.13))
    return g.buffer(14).buffer(-28).buffer(14)
def net_accent(q, w):
    """Accent ou cédille : trait d'épaisseur w, bouts arrondis (jamais de pointe fine)."""
    q = epais_egal(q, w, False).simplify(2); k = .46*w; o = q.buffer(-k).buffer(k); return q if o.is_empty else gros(o)
gros = lambda g: max(polys(g), key=lambda p: p.area)
def net(n, g):
    if n == 'badge': return g
    e = 9 if n in ('eclair', 'classique') else 20; return unary_union([q.buffer(-e).buffer(2*e).buffer(-e) if q.area > 2e4 else q for q in polys(g)]).simplify(1)
@functools.lru_cache(None)
def glyphe(n, C):
    R = RELEVE[n]; w = MINCE[n]; angle = n == 'badge'
    if C in R and C not in ACC: return net(n, R[C])
    if C in R: g = net(n, R[C])
    else:
        pol, sx, gras, rond, penche, _, _ = STYLE[n]; p = _lettre(pol, C); corps = unicodedata.normalize('NFD', C)[0]; p = af.skew(af.scale(p, CAP*sx, CAP, origin=(0, 0)), penche, 0, origin=(0, 0)); Q = []
        for i, q in enumerate(sorted(polys(p), key=lambda q: -q.area)):
            petit = i and q.area < .12*CAP*CAP
            if petit and n in ('badge', 'eclair') and C in 'ÀÉÈÙ': q = q.convex_hull
            q = q.buffer(gras*CAP, join_style='mitre' if angle else 'round', mitre_limit=2.5) if gras > 0 else (q.buffer(gras*CAP) if not petit else q)
            if rond and not petit: r = rond*CAP; q = q.buffer(-r).buffer(2*r).buffer(-r)
            if petit or angle: Q.append(epais_egal(q, w, angle)); continue
            q = epaissir(q, w)
            if q.geom_type != 'Polygon': q = max(polys(q), key=lambda v: v.area)
            if q.interiors and n in ('bulle', 'coeur', 'vague'): q = Polygon(q.exterior).difference(unary_union([Polygon(h).buffer(18) for h in q.interiors]))
            Q.append(q)
        if C in ACC and len(Q) > 1:
            G = glyphe(n, corps); dx = (G.bounds[0]+G.bounds[2]-Q[0].bounds[0]-Q[0].bounds[2])/2; Q = [G]+[af.translate(q, dx) for q in Q[1:]]
            for k in range(1, len(Q)):
                haut = Q[k].centroid.y > CAP/2
                if haut: Q[k] = af.translate(Q[k], 0, G.bounds[3]+34-Q[k].bounds[1])
                while Q[k].distance(G) < 40: Q[k] = af.translate(Q[k], 0, 6 if haut else -6)
        g = unary_union(Q)
    if g.bounds[3] > HAUT[n]*CAP or g.bounds[1] < BAS[n]*CAP:          # accent logé dans la place prévue au-dessus (ou au-dessous) des lettres
        lo, hi = min(g.bounds[1], 0), max(g.bounds[3], CAP); a, b = max(lo, BAS[n]*CAP), min(hi, HAUT[n]*CAP); k = (b-a)/(hi-lo); g = af.translate(af.scale(g, max(k, .93), k, origin=(0, lo)), 0, a-lo); g = unary_union([q if q.area >= .12*CAP*CAP else net_accent(q, max(w, 116) if n in ('badge', 'eclair') else w-6) for q in polys(g)])
    if n == 'classique' and C not in R:                                      # lettres larges resserrées : elles tiennent toutes sur l'arc
        b = g.bounds; k = min(1, 575/(b[2]-b[0])); g = af.scale(g, max(k, .74), 1, origin=(b[0], 0)); g = unary_union([epaissir(q, w) if q.area > .12*CAP*CAP else q for q in polys(g)]) if k < 1 else g
    return bouche(g, 700)
def bords(n, g):
    p = STYLE[n][4]; h = af.skew(g, -p, 0, origin=(0, CAP/2)); y0, y1 = max(h.bounds[1], 0), min(h.bounds[3], CAP); G = []; D = []; lim = .16*CAP; a, b = h.bounds[0], h.bounds[2]
    for y in np.linspace(y0+30, y1-30, 24):
        q = h.intersection(LineString([(-9999, y), (9999, y)]))
        if not q.is_empty: G.append(q.bounds[0]); D.append(q.bounds[2])
    return a+.25*np.mean([min(v-a, lim) for v in G]), b-.25*np.mean([min(b-v, lim) for v in D])
@functools.lru_cache(None)
def avances(n):
    """{caractère: [contour, avance]} ; deux lettres quelconques ne sont jamais à moins de SERRE unités."""
    e = STYLE[n][5]*CAP; T = {}
    for c in CARS: g = glyphe(n, c); a, b = bords(n, g); T[c] = [af.translate(g, -a+e/2), b-a+e]
    Z = {c: T[c][0].simplify(3) for c in T}; dec = {c: 0. for c in T}
    for _ in range(3):
        G = {c: 0. for c in T}; D = {c: 0. for c in T}
        for a in T:
            q = SERRE-shapely.distance(af.translate(Z[a], dec[a]-T[a][1]), np.array([af.translate(Z[b], dec[b]) for b in T], object)); D[a] = max(0, .5*q.max())
            for b, v in zip(T, q): G[b] = max(G[b], .5*v)
        if max(max(G.values()), max(D.values())) < .5: break
        for c in T: dec[c] += G[c]; T[c] = [af.translate(T[c][0], G[c]), T[c][1]+G[c]+D[c]]
    return T
def anneau(cx, cy, u, vers):
    """Patte ronde de l'anneau (trou de 5 mm), raccord arrondi vers le corps. Renvoie (matière, trou)."""
    R = (TROU/2+PAROI)*u; t = Point(cx, cy).buffer(R, quad_segs=24).union(Polygon([(cx, cy-R*.92), (cx, cy+R*.92), (vers, cy+R*1.02), (vers, cy-R*1.02)])); return t, Point(cx, cy).buffer(TROU/2*u, quad_segs=24)
@functools.lru_cache(None)
def table(n):
    """Glyphes d'un style : {caractère: (lettre, fond ou None, avance)}."""
    B = avances(n); d = STYLE[n][6]*CAP
    if n in PLAQUE: return {c: (g, None, w) for c, (g, w) in B.items()}
    def fond(g, w):
        k = 0; acc = g.bounds[3] > 1.1*CAP; h = af.skew(box(k-6, 0, w-k+6, (1.12 if acc else dict(bulle=.70, eclair=1.0, coeur=.86)[n])*CAP), STYLE[n][4], 0, origin=(0, CAP/2)); f = bouche(g.buffer(d, quad_segs=16).union(h.intersection(g.buffer(d*2.4)))); return f if n == 'eclair' else bouche(unary_union([f.buffer(-58).buffer(58), g.buffer(d, quad_segs=16)]))
    return {c: (g, fond(g, w), w) for c, (g, w) in B.items()}
def long_txt(T, nom): return sum(T[c][2] for c in nom)

# ---------- styles dont le fond suit les lettres : pièces fixes (anneau, éclair, cœur) à gauche du texte ----------
def etire(g, zones, ext):
    tot = sum(b-a for a, b in zones); return transform(lambda x, y, z=None: (np.asarray(x)+sum(np.clip(np.asarray(x)-a, 0, b-a) for a, b in zones)/tot*ext, np.asarray(y)), g.segmentize(12)) if ext else g
JEU = 30                                                                  # écart mini (unités) entre une lettre et le motif ou le cadre
def rang(T, nom, x=0):
    O = []
    for c in nom: O.append(af.translate(T[c][0], x, 0)); x += T[c][2]
    return O
def fixes(n, T, S, W, noms=(), tous=False):
    """Pièces fixes en mm, l'origine étant le bord gauche du texte. W = longueur du prénom (unités)."""
    u = 1000/S; d = STYLE[n][6]*CAP; mm = lambda g: af.scale(af.translate(g, 0, -.5*CAP), S/1000, S/1000, origin=(0, 0))
    if n == 'bulle': cy = .5*CAP; cx = .05*CAP-(TROU/2+1.6)*u; t, o = anneau(cx, cy, u, .18*CAP); return dict(S=S, fond=mm(t), relief=None, trou=mm(o))
    D, ang = RELEVE[n+'+']; mot = D['motif' if n == 'coeur' else 'éclair']; xL = D['L'].bounds[0]-T['L'][0].bounds[0]; dec = lambda g: af.translate(g, -xL, 0); mot, P = dec(mot), dec(bouche(D['plaque'])); tete = mot if n == 'eclair' else mot.intersection(box(-9999, -9999, .1*CAP, 9999).union(box(0, .12*CAP, .8*CAP, 9999))); prem = [T[c][0] for c in (T if tous else {x[0] for x in noms}) if tous is False or c.isalpha()]; g0 = 0
    while prem and min(q.distance(af.translate(tete, -g0, 0)) for q in prem) < min(JEU, 30 if S < 15 else 22): g0 += 3
    mot, P = (af.translate(q, -g0, 0) for q in (mot, P)); xL += g0
    if n == 'eclair' and S < 15: mot = mot.buffer(9)
    tx, ty, _ = F3[n][1]; r2 = af.rotate(F3[n][0]['L'], -ang, origin=(0, 0)); s = (D['L'].bounds[2]-D['L'].bounds[0])/(r2.bounds[2]-r2.bounds[0]); px = af.rotate(Point(tx, -ty), -ang, origin=(0, 0)); hx = D['L'].bounds[0]+(px.x-r2.bounds[0])*s-xL; cy = D['L'].bounds[1]+(px.y-r2.bounds[1])*s
    gauche = P.intersection(mot.buffer(d*1.5)); f = gauche.union(mot.buffer(d*.75)); f = f.buffer(12).buffer(-24).buffer(12)
    if n == 'coeur':
        x0 = .30*CAP; x1 = mot.bounds[2]-.12*CAP; ext = W-long_txt(T, 'LÉA'); ext = max(ext, -.55*(x1-x0)); gauche = P.intersection(box(-9999, -9999, x0-.3*CAP, 9999)).intersection(mot.buffer(d*1.5)); mot = etire(mot, [(x0, x1)], ext); L = [q for x in noms for q in rang(T, x)[1:] or rang(T, x)]; L = unary_union([q.simplify(3) for x in noms for q in rang(T, x)]) if noms else None; b0 = -.15*CAP; k = 0; sous = lambda k: transform(lambda x, y, z=None: (np.asarray(x), np.asarray(y)-k*np.clip((np.asarray(x)-b0)/(.7*CAP), 0, 1)), mot.segmentize(12))
        while L is not None and k < 200 and sous(k).intersection(box(.12*CAP, -9999, 99999, .2*CAP)).distance(L) < JEU: k += 5
        mot = sous(k) if k else mot; f = gauche.union(mot.buffer(d, quad_segs=16))
        bas = mot.intersection(box(x0-.2*CAP, -9999, mot.bounds[2]-.10*CAP, .1*CAP)); f = f.union(unary_union([af.translate(bas, 0, k) for k in np.arange(0, .62*CAP, .05*CAP)])).union(box(-.45*CAP, -.05*CAP, 20, .5*CAP))
    else: f = f.union(af.skew(box(-.5*CAP, 0, .45*CAP, .72*CAP), STYLE[n][4], 0, origin=(0, CAP/2)).intersection(mot.buffer(2.2*d))).union(af.skew(box(-20, .05*CAP, .48*CAP, 1.10*CAP), STYLE[n][4], 0, origin=(0, CAP/2)))
    cx = hx
    while Point(cx, cy).distance(mot) < (TROU/2+1.4)*u: cx -= 4
    t, o = anneau(cx, cy, u, cx+(TROU/2+PAROI)*u+.12*CAP); f = f.buffer(-.09*CAP).buffer(.09*CAP).union(mot.buffer(d*.75)); f = bouche(f.union(t).buffer(.05*CAP).buffer(-.05*CAP)); return dict(S=S, fond=mm(f), relief=mm(mot), trou=mm(o))
def mesure_L(n, T, S, nom, W):
    p = fixes(n, T, S, W); b = unary_union([p['fond']]+[af.scale(af.translate(T[c][1], x, 0), S/1000, S/1000, origin=(0, 0)) for c, x in zip(nom, np.cumsum([0]+[T[c][2] for c in nom]))]).bounds; return b[2]-b[0]
@functools.lru_cache(None)
def taille_photo(n):
    """Taille du texte qui donne 65 mm au prénom de la photo."""
    T = table(n); ex = EXEMPLE[n]; S = 20.
    for _ in range(5): S *= 65/mesure_L(n, T, S, ex, long_txt(T, ex))
    return S

# ---------- styles à plaque ----------
def plus_haut(g, h, y0=.2*CAP, y1=.8*CAP): return transform(lambda x, y, z=None: (np.asarray(x), np.asarray(y)+np.clip((np.asarray(y)-y0)/(y1-y0), 0, 1)*h-h/2), g.segmentize(12)) if h > 0 else g
def repete(g, c, v, ext):
    """Allonge une vague en répétant ses ondulations entre c et v."""
    k = max(1, round(ext/(2*(v-c)))); f = ext/(2*k*(v-c)); S = af.affine_transform(g.intersection(box(c-1, -9999, v+1, 9999)), [f, 0, 0, 1, c-c*f, 0]); w = f*(v-c); O = [g.intersection(box(-9999, -9999, c+1, 9999)), af.translate(g.intersection(box(c-1, -9999, 9999, 9999)), ext)]
    for i in range(k): O += [af.translate(S, 2*i*w), af.translate(af.scale(S, -1, 1, origin=(c+w, 0)), 2*i*w)]
    return unary_union([o.buffer(2) for o in O]).buffer(-2)
def arc(T, nom, R, pas=None):
    """VINTAGE : lettres debout sur un arc de rayon R, centre (0, 0). [(x, y, angle)] par lettre."""
    if pas: return [(R*math.sin(t), R*math.cos(t), -math.degrees(t)) for t in ((i-(len(nom)-1)/2)*pas/R for i in range(len(nom)))]
    w = [T[c][2] for c in nom]; e = [0.]*(len(w)-1)
    for _ in range(6):
        s = -(sum(w)+sum(e))/2; O = []
        for i, a in enumerate(w): t = (s+a/2)/R; O.append((R*math.sin(t), R*math.cos(t), -math.degrees(t))); s += a+(e[i] if i < len(e) else 0)
        L = [af.translate(af.rotate(af.translate(T[c][0], -T[c][2]/2, -.5*CAP), t, origin=(0, 0)), x, y) for c, (x, y, t) in zip(nom, O)]; q = [L[i].distance(L[i+1]) for i in range(len(e))]; k = max([26-v for v in q], default=0)
        if k < 1: break
        e = [a+max(0, 28-v) for a, v in zip(e, q)]
    return O
def cercle(P): A = np.array([(x, y, 1) for x, y in P]); D, E, F = np.linalg.lstsq(A, -(A[:, 0]**2+A[:, 1]**2), rcond=None)[0]; return -D/2, -E/2, math.sqrt(D*D/4+E*E/4-F)
gros = lambda g: max(polys(g), key=lambda p: p.area); dedans = lambda K: Polygon(max(K.interiors, key=lambda r: Polygon(r).area))
def vintage(T, W, haut=45, bas=25):
    D, _ = RELEVE['classique+']; mx, my, R0 = cercle([(D[c].centroid.x, D[c].centroid.y) for c in 'NOAH']); rec = lambda g: af.translate(g, -mx, -my); P, K = gros(rec(D['plaque'])), gros(rec(D['cadre'])); L0 = long_txt(T, 'NOAH')
    if W is None: return Polygon(P.exterior), K, R0
    L1 = max(W, .86*L0); R1 = L1*L1/L0/L0*R0/1.15; m = L0/2
    def f(x, y, z=None):
        x, y = np.asarray(x), np.asarray(y); r = np.hypot(x, y); s = R0*np.arctan2(x, y); s1 = np.sign(s)*(np.minimum(abs(s), m)*(L1/L0)+np.maximum(abs(s)-m, 0)); t = s1/R1; dr = r-R0; rr = R1+dr+np.where(dr > 0, haut, -bas)*np.clip(abs(dr)/330, 0, 1); return rr*np.sin(t), rr*np.cos(t)
    I = transform(f, dedans(K).segmentize(10)).buffer(0); e = 2*dedans(K).exterior.distance(Point(K.exterior.interpolate(.3, normalized=True)))/2; E = I.buffer(max(e, 70), join_style='round'); K = E.difference(I)
    b = E.buffer(.12*CAP).exterior; k = round(b.length/(.50*CAP)); P = unary_union([E.buffer(.20*CAP)]+[b.interpolate(i/k, normalized=True).buffer(.245*CAP) for i in range(k)]).buffer(18).buffer(-36).buffer(18); return P, K, R1
def plaque(n, T, W, S=None, noms=(), cible=None, pas=None):
    """Fond, cadre et trou en mm autour du texte (centré sur l'origine). W = longueur du prénom (unités)."""
    touche = lambda I, L: min(I.exterior.distance(q) if I.contains(q) else -1 for q in L) < JEU
    if n == 'classique':
        P, K, R = vintage(T, W); h = b = 0; ext = 0
        while W and h+b < 520:
            I = dedans(K); Q = [af.translate(af.rotate(af.translate(T[c][0], -T[c][2]/2, -.5*CAP), t, origin=(0, 0)), x, y).simplify(3) for m in noms for c, (x, y, t) in zip(m, arc(T, m, R, pas))]; A = [q for q in Q if q.exterior.distance(I.exterior) < JEU or not I.contains(q)] if all(hasattr(q, 'exterior') for q in Q) else [q for q in Q if q.distance(I.exterior) < JEU or not I.contains(q)]
            if not A: break
            U = [q.difference(I.buffer(-JEU)) for q in A]; dh = any(Point(0, 0).distance(Point(p.centroid)) > R for q in U for p in polys(q)); db = any(Point(0, 0).distance(Point(p.centroid)) < R for q in U for p in polys(q)); h += 12*dh; b += 12*db
            if h > 230 or b > 200: W *= 1.04; h = min(h, 200); b = min(b, 170)
            P, K, R = vintage(T, W, 45+h, 25+b)
        decx, decy = 0, R
    else:
        R = None; D, _ = RELEVE[n+'+']; mb = unary_union([D[c] for c in D if c not in ('plaque', 'cadre', '`')]).bounds; P, K = gros(D['plaque']), gros(D['cadre']); w0 = mb[2]-mb[0]; ext = 0 if W is None else max(W-long_txt(T, EXEMPLE[n]), 0); ext = 0 if ext < .02*w0 else ext; cb = Polygon(K.exterior).bounds
        P = Polygon(P.exterior); I, E = dedans(K), Polygon(K.exterior)
        if n == 'badge':                                                  # côté gauche refait sans l'oreille : même dessin que le côté droit
            e = I.exterior.distance(E.exterior); xb = I.bounds[0]+.30*CAP; xm = (I.bounds[0]+I.bounds[2])/2; Mi = af.scale(E, -1, 1, origin=(xm, 0)); E = gros(E.intersection(box(xb, -9999, 9999, 9999)).union(Mi.intersection(box(-9999, -9999, xb+2, 9999)))); E = Polygon(E.exterior).buffer(20, join_style='mitre').buffer(-20, join_style='mitre'); E = Polygon(E.exterior); cb = (I.bounds[0]-e, 0, E.bounds[2], 0)
        if ext:
            if n == 'badge': X = lambda q: I.bounds[0]+(q-78)/(549-78)*(I.bounds[2]-I.bounds[0]); f = lambda g: etire(g, [(X(140), X(205)), (X(295), X(355)), (X(440), X(505))], ext)
            else: X = lambda q: cb[0]+(q-1289)/(1762-1289)*(cb[2]-cb[0]); hb = (box(-9999, .5*CAP-1, 9999, 9999), box(-9999, -9999, 9999, .5*CAP+1)); V = [(X(1475), X(1576)), (X(1503), X(1636))]; f = (lambda g: bouche(unary_union([repete(g.intersection(hb[j]), *V[j], ext) for j in (0, 1)]))) if ext > 1.1*(V[1][1]-V[1][0]) else (lambda g: etire(g, [(X(1360), X(1700))], ext))
            I, E, P = f(I), f(E), f(P)
        decx, decy = (mb[0]+mb[2]+ext)/2, .5*CAP; h = 0
        L = [q.simplify(3) for m in noms for q in rang(T, m, decx-long_txt(T, m)/2)]
        if W and L:
            while h < 260 and touche(plus_haut(I, h), L): h += 10
        I, E, P = (plus_haut(g, h) for g in (I, E, P)); K = E.difference(I)
    kb = Polygon(K.exterior)
    if n == 'badge': corps = kb
    elif n == 'vague': corps = P.intersection(kb.buffer(.215*CAP, quad_segs=24)).union(kb.buffer(.14*CAP))
    else: corps = P.intersection(kb.buffer(.36*CAP)).buffer(-.25*CAP).buffer(.25*CAP).union(P.intersection(box(kb.bounds[0]+.35*CAP, -9999, 9999, 9999))).union(kb.buffer(.19*CAP)) if W is None else P
    corps = bouche(gros(corps)); interdit = K if n != 'badge' else dedans(K)
    def en_mm(S):
        k = S/1000; f = lambda g: af.scale(af.translate(g, -decx, -decy), k, k, origin=(0, 0)); p, c2, no = f(corps), f(K), f(interdit); q0 = f(kb).bounds; yc = (p.bounds[1]+p.bounds[3])/2 if n != 'classique' else (q0[1]+q0[3])/2-.03*(q0[3]-q0[1]); bord = p.intersection(LineString([(-999, yc), (999, yc)])).bounds[0]; cx = bord+.4
        while Point(cx, yc).distance(no) < TROU/2+1.4: cx -= .05
        t, o = anneau(cx, yc, 1, bord+1.6); q = bouche(p.union(t).buffer(1.1).buffer(-1.1)); return dict(S=S, fond=q, relief=c2, trou=o, R=R*k if R else None)
    long = lambda p: p['fond'].bounds[2]-p['fond'].bounds[0]
    def regle(c, S=20.):
        for _ in range(6): S *= c/long(en_mm(S))
        return S
    if cible: S0 = regle(cible)
    elif W is None: S0 = regle(65)
    else: S0 = min(S, regle(89.6))
    return en_mm(math.floor(S0*10)/10)
@functools.lru_cache(None)
def prepare(n, nom=None, longueur=None, photo=False, cible=None):
    """Pièces fixes : photo = dessin exact du visuel ; nom = au plus juste pour ce prénom ; longueur = fichier réutilisable pour tous les prénoms de n lettres."""
    T = table(n); nom = EXEMPLE[n] if photo else nom; K = [nom] if nom else noms_palier(longueur, longueur); W4 = long_txt(T, EXEMPLE[n]); Ws = sorted(long_txt(T, x) for x in K)
    if n in PLAQUE:
        base = plaque(n, T, None)
        pas = (1.13 if longueur and longueur < 6 else 1.03)*Ws[-1]/longueur if longueur and n == 'classique' else None; p = base if photo else plaque(n, T, max(pas*longueur if pas else Ws[-1], .9*W4), base['S'], K, cible, pas); return {**p, 'pas': pas}
    if photo: return fixes(n, T, round(taille_photo(n), 1), W4)
    med = Ws[len(Ws)//2]; x = max(K, key=lambda x: long_txt(T, x)); m = min(K, key=lambda x: abs(long_txt(T, x)-med)); S0 = S = taille_photo(n)
    for _ in range(3): S *= min(max(1, 60/mesure_L(n, T, S, m, med)), 1.32*S0/S)
    for _ in range(3): S *= min(1, (85.8 if n == 'coeur' else 88.6)/mesure_L(n, T, S, x, med))
    if cible:
        for _ in range(5): S *= cible/mesure_L(n, T, S, x, med)
    return fixes(n, T, math.floor(S*10)/10, med, tuple(K), not nom)

# ---------- pièces d'un prénom ----------
class Glyphes:
    """Formes prises dans la table (le même texte peut être relu dans la police .ttf, voir Lecture)."""
    def __init__(s, T): s.T = T
    def forme(s, c, fond): return s.T[c][1 if fond else 0]
    def avance(s, c): return round(s.T[c][2])
    def texte(s, t, S, fond=False, gauche=True):
        w = [s.avance(c) for c in t]; x = 0 if gauche else -sum(w)/2; O = []
        for c, a in zip(t, w): O.append(af.scale(af.translate(s.forme(c, fond), x, -.5*CAP), S/1000, S/1000, origin=(0, 0))); x += a
        return O
def pieces(n, T, p, nom, G=None):
    """Liste de pièces : nom, forme 2D locale, bas, haut, filament (1 ou 2), texte ou None, pose (x, y, angle), genre."""
    G = G or Glyphes(T); S = p['S']; O = []; U = unary_union; Z = (0, 0, 0); a = lambda *x: O.append(dict(zip(('nom', 'forme', 'z0', 'z1', 'fil', 'texte', 'pose', 'genre'), x)))
    fam = 'Mora '+FAMILLE[n]; fond = p['fond'].difference(p['trou'])
    if n in TEXTE2:
        a('PRENOM FOND', U(G.texte(nom, S, True)), 0, FOND, 1, (nom, fam+' Fond', S, 'left'), Z, 'normal'); a('Fond fixe', p['fond'], 0, FOND, 1, None, Z, 'normal')
        if p['relief'] is not None: a('Motif', p['relief'], FOND, FOND+RELIEF, 2, None, Z, 'motif')
        a('PRENOM LETTRES', U(G.texte(nom, S)), FOND, FOND+RELIEF, 2, (nom, fam, S, 'left'), Z, 'lettres'); a('Trou anneau 5 mm', p['trou'], -1, FOND+RELIEF+1, 1, None, Z, 'trou'); return O
    if n == 'badge': noir = dedans(p['relief']); a('Fond', fond, 0, NOIR0, 1, None, Z, 'normal'); a('Bord', fond.difference(noir), NOIR0, FOND, 1, None, Z, 'normal'); a('Surface interieure', noir, NOIR0, FOND, 2, None, Z, 'normal'); f2 = 1
    else: a('Fond', fond, 0, FOND, 1, None, Z, 'normal'); f2 = 2
    a('Cadre', p['relief'] if n != 'badge' else fond.difference(noir), FOND, FOND+RELIEF, f2, None, Z, 'motif')
    if n != 'classique': a('PRENOM', U(G.texte(nom, S, gauche=False)), FOND, FOND+RELIEF, f2, (nom, fam, S, 'center'), Z, 'lettres'); return O
    for i, (c, (x, y, t)) in enumerate(zip(nom, arc(T, nom, p['R']*1000/S, p.get('pas'))), 1): a(f'LETTRE {i}', G.texte(c, S, gauche=False)[0], FOND, FOND+RELIEF, 2, (c, fam, S, 'center'), (x*S/1000, y*S/1000-p['R'], t), 'lettres')
    return O
def place(q): x, y, t = q['pose']; return af.translate(af.rotate(q['forme'], t, origin=(0, 0)), x, y)
def vue(n, T, p, nom, G=None):
    """(fond, relief, surface noire ou None, lettres une à une, pièces)."""
    O = pieces(n, T, p, nom, G); U = unary_union; f = U([place(q) for q in O if q['genre'] == 'normal' and q['z0'] == 0]).difference(p['trou']); r = U([place(q) for q in O if q['z0'] == FOND]); no = next((q['forme'] for q in O if q['nom'].startswith('Surface')), None); L = [place(q) for q in O if q['genre'] == 'lettres']
    if n != 'classique': L = (G or Glyphes(T)).texte(nom, p['S'], gauche=n in TEXTE2)
    return f, r, no, L, O
ANGLE = dict(eclair=3.2, coeur=6.5)                                       # penché du mot sur la photo
def image(ch, n, v):
    f, r, no, L, _ = v; a = ANGLE.get(n, 0); t = lambda g: af.rotate(g, a, origin=(0, 0)); c1, c2 = STYLES[n]
    apercu(ch, [(0, 2.7, 0), (2.7, 3, .25)], t(f), [(0, .85, 0), (.85, 1, .15)], t(r), c1, c2, None, **({'noir': no} if no is not None else {}))
def police(n, T, fond, dossier):
    nom = f"Mora {FAMILLE[n]}"+(' Fond' if fond else ''); fb = FontBuilder(1000, isTTF=True); noms = ['.notdef', 'space']; cmap = {32: 'space', 160: 'space'}; G = {}; Mx = {}; G['.notdef'] = G['space'] = TTGlyphPen(None).glyph(); Mx['.notdef'] = Mx['space'] = (300, 0)
    for c, (g, f, w) in T.items():
        k = f"u{ord(c):04X}"; p = TTGlyphPen(None)
        for q in polys((f if fond else g).simplify(.8)):
            q = orient(q, -1)
            for r in [q.exterior, *q.interiors]:
                P = [(round(x), round(y)) for x, y in r.coords[:-1]]; P = [a for i, a in enumerate(P) if a != P[i-1]]
                if len(P) > 2: p.moveTo(P[0]); [p.lineTo(a) for a in P[1:]]; p.closePath()
        G[k] = p.glyph(); noms.append(k); cmap[ord(c)] = k; Mx[k] = (round(w), 0)
        if c.lower() != c and len(c.lower()) == 1: cmap[ord(c.lower())] = k
    cmap[8217] = cmap[39]; fb.setupGlyphOrder(noms); fb.setupCharacterMap(cmap); fb.setupGlyf(G); gl = fb.font['glyf']; fb.setupHorizontalMetrics({k: (a, getattr(gl[k], 'xMin', 0) or 0) for k, (a, _) in Mx.items()}); fb.setupHorizontalHeader(ascent=875, descent=-250); src = STYLE[n][0].split('-')[0]
    fb.setupNameTable(dict(familyName=nom, styleName='Regular', uniqueFontIdentifier=nom+' 2.0', fullName=nom, psName=nom.replace(' ', '')+'-Regular', version='Version 2.000', copyright=f"Dérivée de {src} (SIL OFL 1.1, voir licences) et des visuels Mora Shoppp", licenseDescription='SIL Open Font License, Version 1.1', licenseInfoURL='https://openfontlicense.org'))
    fb.setupOS2(sTypoAscender=875, sTypoDescender=-250, usWinAscent=1400, usWinDescent=500, sCapHeight=700, sxHeight=700, fsType=0, achVendID='MORA', fsSelection=64, usWeightClass=400); fb.setupPost(); os.makedirs(dossier, exist_ok=True); ch = os.path.join(dossier, nom.replace(' ', '')+'.ttf'); fb.save(ch); return nom, ch
def mesure(n, p, v):
    f, g, no, L, _ = v; x0, y0, x1, y1 = f.bounds; H = [Polygon(h) for q in polys(f) for h in q.interiors]; tr = max(H, key=lambda h: h.area) if H else Point(0, 0); c = p['relief']
    return dict(longueur=round(x1-x0, 1), hauteur=round(y1-y0, 1), taille=p['S'], capitale=round(.7*p['S'], 1), morceaux_fond=len(polys(f)), trous=len([h for h in H if h.area > .05]), trou_mm=round(2*math.sqrt(tr.area/math.pi), 2), paroi_trou=round(min(tr.distance(q.exterior) for q in polys(f)), 2), relief_hors_fond=round(g.difference(f.buffer(.01)).area, 2),
                ecart_lettres=round(min((a.distance(b) for a, b in zip(L, L[1:])), default=9), 2), lettre_motif=round(min(q.distance(c) for q in L), 2) if c is not None else 9, trait=round(min(trait(q) for q in polys(g)), 2), relief_trou=round(tr.distance(g), 2) if n != 'badge' else round(tr.distance(no), 2))

# ---------- relecture des polices comme Bambu Studio ----------
class Lecture(Glyphes):
    """Contours et avances relus dans les fichiers .ttf : ce que Bambu Studio redessine quand on change le prénom."""
    def __init__(s, lettres, fond=None): from fontTools.ttLib import TTFont; s.p = [TTFont(x) if x else None for x in (lettres, fond)]; s.m = {}
    def forme(s, c, fond):
        k = (c, bool(fond)); f = s.p[1 if fond else 0]
        if k not in s.m:
            g = f['glyf'][f.getBestCmap()[ord(c)]]; P = Polygon(); T = Polygon(); a = 0; xy, fin, _ = g.getCoordinates(f['glyf']) if g.numberOfContours else ([], [], 0)
            for e in fin:
                q = Polygon(xy[a:e+1]); t = q.exterior.is_ccw; q = q.buffer(0); a = e+1
                if t: T = T.union(q)
                else: P = P.union(q)
            s.m[k] = P.difference(T)
        return s.m[k]
    def avance(s, c): f = s.p[0]; return f['hmtx'][f.getBestCmap()[ord(c)]][0]

# ---------- volumes et projets ----------
def volume(q, doux=True):
    """Volume d'une pièce ; arêtes hautes adoucies pour le relief, bas légèrement chanfreiné pour la plaque."""
    h = q['z1']-q['z0']
    if doux and q['genre'] in ('motif', 'lettres'): return tranches(q['forme'], 0, h, .2)[0]
    if doux and q['genre'] == 'normal' and q['z0'] == 0 and q['nom'] == 'Fond': return tranches(q['forme'], 0, h, .4 if h == FOND else 0, .2)[0]
    return m3.Manifold.extrude(coupe(q['forme']), h)
def pose3(M, q): x, y, t = q['pose']; return M.rotate((0, 0, t)).translate((x, y, q['z0']))
def solides(n, v, p):
    """(complet, {couleur: volume}) d'un seul tenant, pour les STL."""
    f, r, no, _, O = v; U = lambda L: m3.Manifold.batch_boolean(L, m3.OpType.Add); c1, c2 = STYLES[n]
    if no is None:
        A = tranches(f, 0, FOND, .4, .2)[0]; B = tranches(r, FOND, RELIEF, .2)[0]; return U([A, m3.Manifold.extrude(coupe(r.buffer(-.05)), .1).translate((0, 0, FOND-.05)), B]), {c1: A, c2: B}
    A = tranches(f, 0, NOIR0, 0, .2)[0]; B = m3.Manifold.extrude(coupe(f.difference(no)), FOND-NOIR0).translate((0, 0, NOIR0)); N = m3.Manifold.extrude(coupe(no), FOND-NOIR0).translate((0, 0, NOIR0)); C = tranches(r, FOND, RELIEF, .2)[0]
    return U([m3.Manifold.extrude(coupe(f), FOND), C, m3.Manifold.extrude(coupe(r.buffer(-.05)), .1).translate((0, 0, FOND-.05))])^m3.Manifold.batch_boolean([A, tranches(f, 0, FOND+RELIEF, 0, .2)[0]], m3.OpType.Add), {c1: U([A, B, C]), c2: N}
def reglages(cols):
    """Réglages P2S + PETG officiels, étendus au nombre de filaments voulu."""
    d = lire('reglages_p2s.json'); k = len(cols); H = [COULEURS[c] for c in cols]
    for a, v in d.items():
        if isinstance(v, list) and v and len(v)%2 == 0 and v[:len(v)//2] == v[len(v)//2:] and not a.startswith(('machine_', 'flush', 'inherits', 'different', 'printable', 'printer')): d[a] = v[:len(v)//2]*k
    d.update(filament_colour=H, filament_multi_colour=H, filament_self_index=[str(i+1) for i in range(k) for _ in range(3)], filament_map=['1']*k, flush_volumes_matrix=['0' if i == j else '280' for i in range(k) for j in range(k)], flush_volumes_vector=['140']*(2*k), inherits_group=['']*(k+2), different_settings_to_system=[d['different_settings_to_system'][0]]+['']*(k+1)); return d
def projet(ch, titre, objets, cols, plateaux=1):
    """objets : (nom, pièces, {1: couleur, 2: couleur}, x, y, angle, plateau). Écrit un projet Bambu Studio 2.9 avec textes modifiables."""
    esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;'); mesh = ''; build = ''; conf = ''; pl = {i: '' for i in range(1, plateaux+1)}; i = 0
    for nom, O, C, X, Y, ang, no in objets:
        comp = part = ''
        for q in O:
            i += 1; V, Fa = tri(volume(q)); x, y, t = q['pose']; c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); z = q['z0']; tx = q['texte']; fil = cols.index(C[q['fil']])+1
            mesh += f'<object id="{i}" type="model"><mesh><vertices>'+''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>' % tuple(v) for v in V)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(v) for v in Fa)+'</triangles></mesh></object>\n'
            comp += f'<component objectid="{i}" transform="{c:.6f} {s:.6f} 0 {-s:.6f} {c:.6f} 0 0 0 1 {x:.4f} {y:.4f} {z}"/>'
            ti = '' if tx is None else f'<text_info text="{esc(tx[0])}" font_name="{tx[1]}" font_version="2.8" style_name="" boldness="0" skew="0" font_index="-1" font_size="{tx[2]}" thickness="{q["z1"]-z:g}" embeded_depth="0" rotate_angle="0" text_gap="0" horizontal="{tx[3]}" vertical="middle" bold="0" italic="0" surface_type="0" hit_mesh="0" hit_position="0 0 0" hit_normal="0 0 1"/>'
            part += f'<part id="{i}" subtype="{"negative_part" if q["genre"] == "trou" else "normal_part"}"><metadata key="name" value="{esc(q["nom"])}"/><metadata key="matrix" value="{c:.6f} {-s:.6f} 0 {x:.4f} {s:.6f} {c:.6f} 0 {y:.4f} 0 0 1 {z} 0 0 0 1"/><metadata key="extruder" value="{fil}"/>{ti}</part>\n'
        i += 1; mesh += f'<object id="{i}" type="model"><components>{comp}</components></object>\n'; c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); build += f'<item objectid="{i}" transform="{c:.6f} {s:.6f} 0 {-s:.6f} {c:.6f} 0 0 0 1 {X:.3f} {Y:.3f} 0" printable="1"/>'
        conf += f'<object id="{i}"><metadata key="name" value="{esc(nom)}"/><metadata key="extruder" value="1"/>\n{part}</object>\n'; pl[no] += f'<model_instance><metadata key="object_id" value="{i}"/><metadata key="instance_id" value="0"/></model_instance>'
    mod = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">\n<metadata name="Application">BambuStudio-02.09.02.62</metadata><metadata name="BambuStudio:3mfVersion">1</metadata>'
        f'<metadata name="Title">{esc(titre)}</metadata>\n<resources>\n{mesh}</resources>\n<build>{build}</build>\n</model>')
    conf = '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n'+conf+''.join(f'<plate><metadata key="plater_id" value="{a}"/><metadata key="plater_name" value=""/><metadata key="locked" value="false"/>{b}</plate>\n' for a, b in pl.items())+'</config>'
    with zipfile.ZipFile(ch, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/><Default Extension="png" ContentType="image/png"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', mod); z.writestr('Metadata/model_settings.config', conf); z.writestr('Metadata/project_settings.config', json.dumps(reglages(cols), indent=1, ensure_ascii=False))
def controle(M):
    """Contrôle d'un maillage : fermé, sans erreur, d'un seul tenant ; genre = nombre de trous traversants."""
    D = [x for x in M.decompose() if x.volume() > .01]; return dict(erreur=str(M.status()).split('.')[-1], morceaux=len(D), trous_traversants=D[0].genus() if len(D) == 1 else None, volume_mm3=round(M.volume()), boite_mm=[round(a, 2) for a in (lambda b: (b[3]-b[0], b[4]-b[1], b[5]-b[2]))(M.bounding_box())])
def centre(f): b = f.bounds; return (b[0]+b[2])/2, (b[1]+b[3])/2
def ecrit_projet(ch, n, v, c1, c2, nom):
    a = ANGLE.get(n, 0); x, y = centre(af.rotate(v[0], a, origin=(0, 0))); cols = [c1, c2]; projet(ch, f"{TITRE[n]} {nom}", [(f"{TITRE[n]} {nom}", v[4], {1: c1, 2: c2}, 128-x, 128-y, a, 1)], cols)
