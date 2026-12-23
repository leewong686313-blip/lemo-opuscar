"""Moteur des 6 porte-clés prénom Mora Shoppp : contour 2D -> deux pièces 3D (fond, relief) -> .3mf, .stl, aperçu.
Cotes en millimètres. Ne pas modifier : changer le prénom dans generateur.py."""
import json, math, os, unicodedata, zipfile
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity as af
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
import manifold3d as m3
from PIL import Image, ImageDraw

ICI = os.path.dirname(os.path.abspath(__file__))
FOND, RELIEF, TROU, PATTE, MINI = 3.0, 1.0, 5.0, 2.8, 1.2      # base, relief, diamètre du trou, paroi autour, trait mini
L_MIN, L_MAX = 60.0, 90.0
COULEURS = {'noir': '#1A1A1A', 'blanc': '#FFFFFF', 'bleu': '#0B3FD1', 'rouge': '#E01010', 'jaune': '#FFD800', 'vert': '#0E7A35', 'orange': '#FF7A00', 'gris': '#8C9096',
            'violet': '#8A45CC', 'creme': '#F3E3BC'}
A_CONFIRMER = {'violet', 'creme'}

# ---------- texte ----------
class _Plume(BasePen):
    def __init__(s, g): super().__init__(g); s.c = []; s.p = None
    def _moveTo(s, p): s.p = [p]; s.c.append(s.p)
    def _lineTo(s, p): s.p.append(p)
    def _curveToOne(s, a, b, c):
        q = s.p[-1]
        for i in range(1, 13):
            t = i/12; u = 1-t; s.p.append(tuple(u**3*q[k]+3*u*u*t*a[k]+3*u*t*t*b[k]+t**3*c[k] for k in (0, 1)))
_polices = {}
def lettre(police, ch):
    """Contour d'une lettre, hauteur de capitale = 1."""
    if police not in _polices:
        f = TTFont(os.path.join(ICI, 'polices', police)); g = f.getGlyphSet(); c = f.getBestCmap(); p = _Plume(g); g[c[ord('H')]].draw(p)
        _polices[police] = (g, c, max(y for q in p.c for _, y in q))
    g, c, h = _polices[police]
    if ord(ch) not in c: raise SystemExit(f"Le caractère « {ch} » n'existe pas dans la police de ce modèle.")
    p = _Plume(g); g[c[ord(ch)]].draw(p); P = [Polygon(q).buffer(0) for q in p.c if len(q) > 2]; aire = lambda q: sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1]))
    A = [aire(q) for q in p.c if len(q) > 2]; s = max(A, key=abs) > 0
    r = unary_union([x for x, a in zip(P, A) if (a > 0) == s]).difference(unary_union([x for x, a in zip(P, A) if (a > 0) != s]))
    return af.scale(r, 1/h, 1/h, origin=(0, 0))
def nettoie(nom):
    nom = unicodedata.normalize('NFC', nom.strip()).upper()
    if not 3 <= len(nom) <= 10: raise SystemExit(f"« {nom} » : il faut de 3 à 10 lettres ({len(nom)} trouvées).")
    return nom
def pose(formes, ecart):
    """Aligne les lettres en gardant exactement le même espace réel entre voisines."""
    out = [af.translate(formes[0], -formes[0].bounds[0])]
    for f in formes[1:]:
        prec = unary_union(out[-2:]); a = prec.bounds[0]-f.bounds[0]; b = prec.bounds[2]-f.bounds[0]+ecart+1
        for _ in range(26):
            c = (a+b)/2
            if af.translate(f, c).distance(prec) >= ecart and af.translate(f, c).bounds[0] > prec.bounds[0]+.3*(f.bounds[2]-f.bounds[0]): b = c
            else: a = c
        out.append(af.translate(f, b))
    return out
def mot(nom, police, H, sx, gras, ecart, rond=0, transf=None):
    """gras et rond en part de H ; renvoie la liste des lettres en mm."""
    L = []
    for i, ch in enumerate(nom):
        p = af.scale(lettre(police, ch), H*sx, H, origin=(0, 0))
        if transf: p = transf(i, len(nom), p)
        Q = [q.buffer(gras*H, join_style='round' if rond else 'mitre', mitre_limit=2.5) for q in sorted(polys(p), key=lambda q: -q.area)]
        if rond: Q = [q.buffer(-rond*H).buffer(rond*H) if q.buffer(-rond*H).area > .5*q.area else q for q in Q]
        Q = [renforce(q) for q in Q]
        for k in range(1, len(Q)):              # accent, tréma, cédille : au moins 0,7 mm du corps de la lettre
            haut = Q[k].centroid.y > Q[0].centroid.y
            if haut and Q[k].distance(Q[0]) == 0 and Q[k].area < 1.2*H*H*.02: continue
            while Q[k].distance(Q[0]) < .7: Q[k] = af.translate(Q[k], 0, .1 if haut else -.1)
        L.append(unary_union(Q))
    return pose(L, ecart)

# ---------- outils 2D ----------
def polys(g): return [p for p in getattr(g, 'geoms', [g]) if isinstance(p, Polygon) and p.area > 1e-3]
def bouche(g, mini=1e9): return unary_union([Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > mini]) for p in polys(g)])
def lisse(g, r): return g.buffer(r).buffer(-2*r).buffer(r)
def renforce(g):
    """Aucun trait sous MINI : les zones trop fines sont épaissies."""
    for _ in range(8):
        fin = g.difference(g.buffer(-MINI/2).buffer(MINI/2+.02)); fin = unary_union([p for p in polys(fin) if p.area > .12])
        if fin.is_empty: break
        g = g.union(fin.buffer(.16))
    return bouche(g, .6)
def tronque(g):
    """Coupe net les pointes plus fines que MINI au lieu de les épaissir (éclairs, cœur)."""
    q = g.buffer(-MINI/2-.03, join_style='mitre').buffer(MINI/2+.03, join_style='mitre', mitre_limit=1.5); return max(polys(q), key=lambda p: p.area)
def trait(g):
    """Largeur du trait le plus fin (mm) : plus grande ouverture qui conserve 97 % de la surface."""
    a, b = 0, 12
    for _ in range(18):
        c = (a+b)/2
        if g.buffer(-c/2).buffer(c/2).area > .97*g.area: a = c
        else: b = c
    return a
def effile(pts, large, mini=1.5):
    """Trait courbe plus fin aux deux bouts."""
    n = len(pts); return unary_union([LineString(pts[i:i+2]).buffer(max(mini, large*math.sin(math.pi*(i+.5)/(n-1))**.6)/2) for i in range(n-1)])
HAUT = [(915, 222), (940, 182), (1062, 154), (1036, 194), (1086, 203), (958, 240), (979, 205)]
BAS = [(884, 387), (916, 361), (1014, 350), (1000, 369), (1080, 348), (948, 410), (970, 379)]
def eclair_forme(P, h):
    """Éclairs relevés sur la photo (capitale = 120 px), redressés de 8°."""
    return af.scale(af.rotate(Polygon([(x, -y) for x, y in P]), -8), h/120, h/120)
def coeur_forme(h):
    P = [(16*math.sin(t)**3, 13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t)) for t in np.linspace(0, math.tau, 90, endpoint=False)]
    p = Polygon(P); return af.translate(af.scale(p, h/29, h/29, origin=(0, 0)), 0, h*17/29)

# ---------- les 6 styles : renvoient (fond, relief, lettres) ----------
def bulle(nom, H, sx):
    def t(i, n, p):
        k = 1.16 if i in (0, n-1) else 1; p = af.scale(p, k*(1.05 if i else 1), k*1.16, origin=(0, 0)); p = af.translate(p, 0, -(k*1.16-1)*H/2); return af.rotate(p, (3, -2, 2, -3)[i % 4], origin='centroid')
    L = mot(nom, 'Sniglet-ExtraBold.ttf', H, .9*sx, .012, .6, .02, t); g = unary_union(L)
    return bouche(g.buffer(3.4).buffer(1.2).buffer(-1.2)), g, L
def eclair(nom, H, sx):
    L = mot(nom, 'Quantico-BoldItalic.ttf', H, .98*sx, .062, .9); g = unary_union(L); x0, y0, x1, y1 = g.bounds; w = x1-x0
    k = min(max(1, .42*w/(1.4*H)), 1.25); hi = tronque(af.scale(eclair_forme(HAUT, H), k, 1)); lo = tronque(af.scale(eclair_forme(BAS, H), k, 1.12))
    hi = af.translate(hi, x0+.5*w-.5*(hi.bounds[0]+hi.bounds[2]), y1+3-hi.bounds[1]); lo = af.translate(lo, x0+.46*w-.5*(lo.bounds[0]+lo.bounds[2]), y0-3-lo.bounds[3])
    while hi.distance(g) > 1: hi = af.translate(hi, 0, -.1)
    while lo.distance(g) > 1: lo = af.translate(lo, 0, .1)
    M = [hi, lo]; L = [af.rotate(p, 7, origin=(0, 0)) for p in L]; M = [af.rotate(p, 7, origin=(0, 0)) for p in M]; g = unary_union(L+M)
    f = g.buffer(1.2).buffer(-1.2).simplify(.5).buffer(2.9, join_style='mitre', mitre_limit=2.2); f = f.buffer(1.5, join_style='mitre', mitre_limit=2).buffer(-1.5, join_style='mitre', mitre_limit=2)
    return lisse(bouche(f), .6), g, L
def coeur(nom, H, sx):
    L = mot(nom, 'Sriracha-Regular.ttf', H, .95*sx, .052, .75, .02, lambda i, n, p: af.scale(af.skew(p, 5, 0, origin=(0, 0)), 1, 1.14 if i == 0 else 1, origin=(0, H)))
    x0, y0, x1, y1 = unary_union(L).bounds; hh = 1.32*H; c = coeur_forme(hh).buffer(-.8).buffer(.8); e = max(2, .2*H); c = af.rotate(c.difference(c.buffer(-e)), -7); c = af.translate(c, x1+1.4-c.bounds[0], -.12*H-c.bounds[1])
    for _ in range(30):
        if c.distance(unary_union(L)) > 1.0: c = af.translate(c, -.3)
    c = af.translate(c, .3); xf = c.bounds[0]+.3*(c.bounds[2]-c.bounds[0])
    y = min(0, unary_union([p.intersection(box(-99, -99, xf, 99)) for p in L]).bounds[1])
    n = 40; P = [(x0+.12*H+(xf-x0)*t, y-1.0-.12*H-.22*H*(1-t)**1.5+.07*H*math.sin(math.pi*t)) for t in np.linspace(0, 1, n)]; s = effile(P, max(2.1, .21*H))
    d = s.distance(unary_union(L+[c]))
    if d < .9: s = af.translate(s, 0, d-.9-.1)
    M = [c, s]; L = [af.rotate(p, 5, origin=(0, 0)) for p in L]; M = [af.rotate(p, 5, origin=(0, 0)) for p in M]; g = unary_union(L+M)
    return bouche(g.buffer(3.1).buffer(2).buffer(-2)), g, L
def badge(nom, H, sx):
    L = mot(nom, 'Quantico-Bold.ttf', H, 1.02*sx, .05, .9); b = unary_union(L).bounds; L = [af.translate(p, -(b[0]+b[2])/2, -H/2) for p in L]; g = unary_union(L); b = g.bounds
    W = b[2]; U = max(H, 9); e = max(1.4, .14*U); T = b[3]; B = -b[1]; k = max(.45*U, W-1.15*U); m = lambda P: P+[(-x, y) for x, y in reversed(P)]
    yh = T+.95+e/2; yb = -B-.95-e/2; pas = (T+B)/3.1
    a = W+.95+e/2; lig = [LineString([(k, yh), (W+.06*U, yh), (a+.16*U, T-.12*U), (a+.72*U, T-.12*U)])]
    lig += [LineString([(a-e/2+.02*U, T-.12*U-pas), (a+.52*U, T-.12*U-pas)]), LineString([(a-e/2+.02*U, T-.12*U-2*pas), (a+.3*U, T-.12*U-2*pas)])]
    lig = [af.skew(l, 0, 0) for l in lig]; M = [l.buffer(e/2, cap_style='flat', join_style='mitre') for l in lig]; M += [af.scale(p, -1, 1, origin=(0, 0)) for p in M]
    bas = LineString([(W-.1*U, yb), (.5*U, yb), (0, yb-.5*U), (-.5*U, yb), (-W+.1*U, yb)]) if W > .7*U else LineString([(.5*U, yb), (0, yb-.5*U), (-.5*U, yb)])
    M.append(bas.buffer(e/2, cap_style='flat', join_style='mitre', mitre_limit=3)); z = e/2+2.4
    D = [(0, yh-.18*U+z), (max(k-.3*U, .1*U), yh-.18*U+z), (max(k-.12*U, .2*U), yh+z), (W+.2*U, yh+z), (a+.3*U, T-.12*U+z), (a+.72*U+2.6, T-.12*U+z), (a+.46*U, T-.12*U-2*pas-z), (a+.2*U, T-.12*U-2*pas-z), (W+.3, yb-z), (.5*U+1, yb-z), (0, yb-.5*U-1.45*z)]
    D[0] = (0, max(D[0][1], T+2.4)); D[1] = (D[1][0], D[0][1]); f = Polygon([(x, y) for x, y in D]+[(-x, y) for x, y in reversed(D)]).buffer(0)
    M = [renforce(p) for p in M]; g = unary_union(L+M); f = f.union(g.buffer(2, join_style='mitre', mitre_limit=1.6)); return lisse(bouche(f), .6), g, L
def classique(nom, H, sx):
    L = mot(nom, 'Caprasimo-Regular.ttf', H, .95*sx, .004, .8, .025); x0, y0, x1, y1 = unary_union(L).bounds; w, h = x1-x0, y1-y0; cx, cy = (x0+x1)/2, (y0+y1)/2; a, b = w/2+.34*H+2.2, h/2+.17*H+2.2
    c = box(cx-a, cy-b, cx+a, cy+b).buffer(-.55*b).buffer(.55*b, quad_segs=32); dome = affinity_ellipse(cx, cy, a*.62, b+.19*H); c = lisse(c.union(dome), .3*H); per = c.exterior.length; n = max(10, round(per/(1.15*H))); n += n % 2; P = []
    for i in range(720):
        s = per*i/720; p = c.exterior.interpolate(s); q = c.exterior.interpolate((s+.05) % per); tx, ty = q.x-p.x, q.y-p.y; k = math.hypot(tx, ty) or 1; sg = 1 if c.exterior.is_ccw else -1
        o = .075*H*math.cos(math.tau*n*i/720); P.append((p.x+sg*ty/k*o, p.y-sg*tx/k*o))
    lis = Polygon(P).buffer(0); lis = lis.buffer(.5).buffer(-.5); e = max(1.6, .125*H); t = unary_union(L).buffer(.9); lis = lis.union(t.buffer(e).buffer(2).buffer(-2)); r = lis.difference(lis.buffer(-e)); g = unary_union(L+[r])
    return bouche(lis.buffer(2.3)), g, L
def affinity_ellipse(cx, cy, a, b): return af.scale(Point(cx, cy).buffer(1, quad_segs=48), a, b)
def vague(nom, H, sx):
    on = lambda u: math.cos(math.tau*1.25*(u-.5)); A = .13*H
    L = mot(nom, 'Caprasimo-Regular.ttf', H, .9*sx, .03, .9, .03, lambda i, n, p: af.scale(p, 1, 1.12, origin=(0, 0))); x0, _, x1, _ = unary_union(L).bounds; w = x1-x0; g0 = x0-.26*H-1; l = w+.56*H+2
    f = lambda x: A*on((x-g0)/l); L = [af.translate(p, 0, .75*f((p.bounds[0]+p.bounds[2])/2)) for p in L]; t = unary_union(L); X = np.linspace(g0, g0+l, 80); e = max(2, .2*H)
    haut = lambda x: max((q.bounds[3] for q in [t.intersection(box(x-2.2, -99, x+2.2, 99))] if not q.is_empty), default=-99); bas = lambda x: min((q.bounds[1] for q in [t.intersection(box(x-2.2, -99, x+2.2, 99))] if not q.is_empty), default=99)
    dh = max(haut(x)-1.15*f(x) for x in X)+.9+e/2; db = min(bas(x)-1.15*f(x) for x in X)-.9-e/2
    M = [effile([(x, dh+1.15*f(x)) for x in X], e, 1.4), effile([(x, db+1.15*f(x)) for x in X], e, 1.4)]; X2 = np.linspace(g0-3.4, g0+l+4.2, 90); z = e/2+2.6
    c = Polygon([(x, dh+z+1.15*f(x)) for x in X2]+[(x-1.5, db-z+1.15*f(x)) for x in X2[::-1]]).buffer(0); M = [renforce(m) for m in M]; g = unary_union(L+M); c = c.buffer(-2.2).buffer(2.2).union(g.buffer(2.2)); return bouche(lisse(c, .9)), g, L
STYLES = {'bulle': (bulle, 'noir', 'blanc', 1.1), 'eclair': (eclair, 'bleu', 'blanc', .4), 'coeur': (coeur, 'rouge', 'blanc', .7), 'badge': (badge, 'jaune', 'noir', .35), 'classique': (classique, 'vert', 'blanc', .5), 'vague': (vague, 'violet', 'creme', .7)}

def patte(f, relief):
    """Patte renforcée à gauche, trou de 5 mm qui ne touche jamais le relief."""
    R = TROU/2+PATTE; x0, y0, x1, y1 = f.bounds; cy = (y0+y1)/2
    bande = f.intersection(box(x0, y0+.3*(y1-y0), x0+.25*(x1-x0), y0+.75*(y1-y0))); b = bande.bounds; cand = [p for p in np.linspace(y0+.34*(y1-y0), y0+.7*(y1-y0), 25)]
    bord = lambda y: f.intersection(LineString([(x0-1, y), (x1, y)])).bounds[0]; y = min(cand, key=lambda v: bord(v)+.35*abs(v-cy)); x = bord(y)-R+PATTE*.75
    while Point(x, y).buffer(TROU/2+1.6).intersects(relief): x -= .25
    c = Point(x, y).buffer(R, quad_segs=40); pont = box(x, y-R*.86, bord(y)+2.5, y+R*.86); f2 = f.union(c).union(pont.difference(relief.buffer(0)) if not pont.within(f) else pont)
    f2 = f2.union(f2.buffer(1.6).buffer(-1.6).intersection(box(x0-20, y-R-4, bord(y)+4, y+R+4))); return bouche(f2), Point(x, y).buffer(TROU/2, quad_segs=40), (x, y)

def dessine(style, nom, H, sx):
    f, g, L = STYLES[style][0](nom, H, sx); L = [renforce(p) for p in L]; g = bouche(unary_union([g]+L), .5); f = bouche(f.union(g.buffer(1.8))); f2, trou, c = patte(f, g); return f2.difference(trou), g, L, c
def ajuste(style, nom):
    """Taille naturelle 15 mm de capitale, puis échelle pour tenir entre 60 et 90 mm ; au-delà, lettres resserrées avant d'être rapetissées."""
    lon = lambda H, sx: (lambda b: b[2]-b[0])(dessine(style, nom, H, sx)[0].bounds)
    H, sx = 14.5, 1; l = lon(H, sx); but = min(max(l, L_MIN+1), L_MAX-1)
    if l > but: sx = max(.8, 1-.35*(l-but)/but)
    if abs(l-but) > .05 or sx != 1:
        a, b = 4, 30
        for _ in range(13):
            H = (a+b)/2
            if lon(H, sx) > but: b = H
            else: a = H
        H = a
    return H, sx, *dessine(style, nom, H, sx)

# ---------- 3D ----------
def coupe(g):
    c = []
    for p in polys(g.simplify(.012)):
        p = orient(p)      # extérieur en sens direct, trous en sens inverse
        for r in [p.exterior, *p.interiors]: c.append(np.array(r.coords[:-1], float))
    return m3.CrossSection(c)
def tranches(g, z0, h, haut, bas=0, pas=.1):
    """Empile des tranches de 0,1 mm : arêtes arrondies en haut (rayon) et léger chanfrein en bas."""
    n = round(h/pas); S = []; prec = None
    for i in range(n):
        z = (i+.5)*pas; r = 0
        if h-z < haut: k = haut-(h-z); r = haut-math.sqrt(max(0, haut*haut-k*k))
        if z < bas: r = max(r, bas-z)
        r = round(r, 3)
        if S and S[-1][2] == r: S[-1][1] = (i+1)*pas
        else: S.append([i*pas, (i+1)*pas, r])
    P = [m3.Manifold.extrude(coupe(g.buffer(-r) if r else g), b-a).translate((0, 0, z0+a)) for a, b, r in S if not g.buffer(-r).is_empty]
    return m3.Manifold.batch_boolean(P, m3.OpType.Add), S
def tri(M): m = M.to_mesh(); return np.array(m.vert_properties, float)[:, :3], np.array(m.tri_verts, int)
def stl(ch, V, F):
    a = np.zeros(len(F), np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])); t = V[F]; n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); a['n'] = n/np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); a['v'] = t
    with open(ch, 'wb') as f: f.write(b'Mora Shoppp porte-cle'.ljust(80)); f.write(np.uint32(len(F)).tobytes()); f.write(a.tobytes())
def trois_mf(ch, titre, pieces):
    """3MF : un objet, deux pièces ; Bambu Studio lit l'affectation filament 1 / filament 2 dans model_settings.config."""
    ob = ''; comp = ''; part = ''
    for i, (n, V, F) in enumerate(pieces, 1):
        ob += f'<object id="{i}" name="{n}" type="model"><mesh><vertices>'+''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>' % tuple(v) for v in V)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(t) for t in F)+'</triangles></mesh></object>'
        comp += f'<component objectid="{i}"/>'
        part += f'<part id="{i}" subtype="normal_part"><metadata key="name" value="{n}"/><metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/><metadata key="extruder" value="{i}"/></part>'
    k = len(pieces)+1; mod = ('<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="fr-FR" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">'
        f'<metadata name="Application">BambuStudio-02.00.00.00</metadata><metadata name="BambuStudio:3mfVersion">1</metadata><metadata name="Title">{titre}</metadata><resources>{ob}<object id="{k}" type="model"><components>{comp}</components></object></resources>'
        f'<build><item objectid="{k}" transform="1 0 0 0 1 0 0 0 1 128 128 0" printable="1"/></build></model>')
    conf = f'<?xml version="1.0" encoding="UTF-8"?><config><object id="{k}"><metadata key="name" value="{titre}"/><metadata key="extruder" value="1"/>{part}</object></config>'
    with zipfile.ZipFile(ch, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', mod); z.writestr('Metadata/model_settings.config', conf)
def flou(a, s):
    """Flou gaussien en numpy (image flottante)."""
    n = max(1, int(3*s)); w = np.exp(-.5*(np.arange(-n, n+1)/s)**2); w /= w.sum(); a = np.asarray(a, np.float32)
    for ax in (0, 1):
        p = np.pad(a, [(n, n) if i == ax else (0, 0) for i in (0, 1)], mode='edge'); L = a.shape[ax]
        a = sum(v*np.take(p, range(i, i+L), axis=ax) for i, v in enumerate(w.astype(np.float32)))
    return a
def apercu(ch, S1, f, S2, g, c1, c2, trou, k=14, noir=None):
    """Vue de dessus ombrée, calculée à partir des vraies hauteurs (aucun rendu 3D, aucune carte graphique)."""
    x0, y0, x1, y1 = f.bounds; m = 9; W, Hh = int((x1-x0+2*m)*k), int((y1-y0+2*m)*k); h = np.zeros((Hh, W), np.float32); rel = np.zeros((Hh, W), bool)
    def masque(p):
        im = Image.new('L', (W, Hh)); d = ImageDraw.Draw(im); T = lambda r: [((x-x0+m)*k, (y1+m-y)*k) for x, y in r.coords]
        for q in polys(p):
            d.polygon(T(q.exterior), fill=255)
            for r in q.interiors: d.polygon(T(r), fill=0)
        return np.asarray(im) > 0
    for a, b, r in S1: q = masque(f.buffer(-r)); h[q] = np.maximum(h[q], b)
    for a, b, r in S2: q = masque(g.buffer(-r)); h[q] = np.maximum(h[q], FOND+b); rel |= q
    pl = h > 0; H2 = flou(h, k*.11); gy, gx = np.gradient(H2*k); n = np.stack([-gx, gy, np.full_like(gx, 1.0)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    l = np.array([-.45, .6, .66]); l /= np.linalg.norm(l); d = np.clip(n@l, 0, 1); s = np.clip(n@((l+[0, 0, 1])/np.linalg.norm(l+[0, 0, 1])), 0, 1)**40
    rgb = lambda c: np.array([int(c[i:i+2], 16)/255 for i in (1, 3, 5)]); col = np.where(rel[..., None], rgb(COULEURS[c2]), rgb(COULEURS[c1])) if noir is None else np.where((masque(noir)&~rel)[..., None], rgb(COULEURS[c2]), rgb(COULEURS[c1])); om = flou(pl, k*1.1)
    om = np.roll(om, (int(k*1.2), int(k*.7)), (0, 1)); ro = flou(rel, k*.35); ro = np.roll(ro, (int(k*.4), int(k*.3)), (0, 1))*(~rel)
    im = np.ones((Hh, W, 3))*(1-.33*om[..., None]); obj = col*(.42+.8*d[..., None])*(1-.35*ro[..., None])+.16*s[..., None]; im = np.where(pl[..., None], obj, im); im = Image.fromarray((np.clip(im, 0, 1)*255).astype('uint8')); im.save(ch)

def genere(style, prenom, fond=None, lettres=None, dossier='.', verbeux=True):
    fonc, c1, c2, arr = STYLES[style]; c1, c2 = (fond or c1).lower().replace('è', 'e'), (lettres or c2).lower().replace('è', 'e'); nom = nettoie(prenom)
    for c in (c1, c2):
        if c not in COULEURS: raise SystemExit(f"Couleur inconnue : {c}. Choix : {', '.join(COULEURS)}")
        if c in A_CONFIRMER and verbeux: print(f"  Attention : {c} à confirmer en stock avant de le promettre au client.")
    H, sx, f, g, L, centre = ajuste(style, nom); t = trait(g); arr = min(arr, max(.25, (t-.7)/2)); M1, S1 = tranches(f, 0, FOND, .6, .3); M2, S2 = tranches(g, FOND, RELIEF, arr)
    os.makedirs(dossier, exist_ok=True); base = os.path.join(dossier, f"{style}_{nom}"); V1, F1 = tri(M1); V2, F2 = tri(M2); cx, cy = (f.bounds[0]+f.bounds[2])/2, (f.bounds[1]+f.bounds[3])/2
    for V in (V1, V2): V -= [cx, cy, 0]
    trois_mf(base+'.3mf', f"{style} {nom}", [('Fond - filament 1', V1, F1), ('Lettres - filament 2', V2, F2)]); stl(base+'_1-fond.stl', V1, F1); stl(base+'_2-lettres.stl', V2, F2); apercu(base+'.png', S1, f, S2, g, c1, c2, centre)
    x0, y0, x1, y1 = f.bounds; trou = Point(centre).buffer(TROU/2, quad_segs=40); fin = lambda p: sum(q.area for q in polys(p.difference(p.buffer(-MINI/2+.02).buffer(MINI/2+.02))) if q.area > .15)
    r = dict(style=style, prenom=nom, longueur=round(x1-x0, 1), hauteur=round(y1-y0, 1), epaisseur=round(float(V2[:, 2].max()), 2), capitale=round(H, 1), ecart_lettres=round(min((a.distance(b) for i, a in enumerate(L) for b in L[i+1:]), default=9), 2), trait=round(t, 2),
             zones_fines_mm2=round(fin(f)+fin(g), 2), relief_dans_fond=bool(g.within(f.buffer(.001))), marge_relief=round(g.distance(f.exterior) if isinstance(f, Polygon) else -1, 2), fond_en_un_morceau=isinstance(f, Polygon), paroi_trou=round(trou.distance(f.exterior) if isinstance(f, Polygon) else -1, 2), relief_trou=round(trou.distance(g), 2), etanche=M1.status() == m3.Error.NoError and M2.status() == m3.Error.NoError and M1.volume() > 0, morceaux_fond=len(M1.decompose()), volume_cm3=round((M1.volume()+M2.volume())/1000, 2))
    if verbeux: print(f"  {nom} ({style}) : {r['longueur']} x {r['hauteur']} x {r['epaisseur']} mm -> {base}.3mf")
    return r
