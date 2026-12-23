"""Éléments 3D communs aux vidéos de mora.shoppp : décor pastel, bulles, pilules, siwak, carnets."""
from commun import *
import random, bmesh
from mathutils import noise
POLICE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'polices', 'Baloo2-ExtraBold.ttf')

def maillage(n, V, F, M, uv=None, lisse=True):
    m = bpy.data.meshes.new(n); m.from_pydata(V, [], F); m.update(); o = bpy.data.objects.new(n, m)
    bpy.context.scene.collection.objects.link(o)
    for x in (M if isinstance(M, (list, tuple)) else [M]): m.materials.append(x)
    if uv:
        U = m.uv_layers.new()
        for l in m.loops: U.data[l.index].uv = uv[l.vertex_index]
    for p in m.polygons: p.use_smooth = lisse
    return o

def groupe(n, objets, l=(0, 0, 0), rot=(0, 0, 0), ech=1):
    g = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(g)
    for o in objets: o.parent = g
    g.location = l; g.rotation_euler = rot; g.scale = (ech,)*3; return g

def film(n='Film', rugo=.09, voile=.1, bosses=None, force=.35):
    """Plastique transparent mince : transparent de face, brillant sur les bords."""
    M = bpy.data.materials.get(n)
    if M: return M
    M = bpy.data.materials.new(n); M.use_nodes = True; T = M.node_tree; T.nodes.clear(); N = T.nodes.new; L = T.links.new
    s = N('ShaderNodeOutputMaterial'); t = N('ShaderNodeBsdfTransparent'); g = N('ShaderNodeBsdfGlossy'); d = N('ShaderNodeBsdfDiffuse')
    g.inputs['Roughness'].default_value = rugo; d.inputs['Color'].default_value = (1, 1, 1, 1)
    f = N('ShaderNodeLayerWeight'); f.inputs['Blend'].default_value = .3; a = N('ShaderNodeMixShader'); b = N('ShaderNodeMixShader'); b.inputs[0].default_value = voile
    L(f.outputs['Facing'], a.inputs[0]); L(t.outputs[0], a.inputs[1]); L(g.outputs[0], a.inputs[2]); L(a.outputs[0], b.inputs[1]); L(d.outputs[0], b.inputs[2]); L(b.outputs[0], s.inputs['Surface'])
    if bosses:
        c = N('ShaderNodeTexCoord'); x = N('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = bosses; p = N('ShaderNodeBump'); p.inputs['Strength'].default_value = force; p.inputs['Distance'].default_value = .03
        L(c.outputs['Object'], x.inputs['Vector']); L(x.outputs[0], p.inputs['Height'])
        for q in (g, f, d): L(p.outputs[0], q.inputs['Normal'])
    return M

def bulles(liste):
    M = film('Bulle', .03, 0)
    for l, r in liste: boule('Bulle', l, r, M)

def decor(teintes=None, graine=3):
    """Fond du compte : halos flous roses, lavande et pêche."""
    random.seed(graine)
    C = teintes or [(.9, .3, .48), (.4, .28, .85), (.95, .5, .35)]
    H = [mat('Halo%d' % i, c, .9, e=.12) for i, c in enumerate(C)]
    boite('Fond', (0, 12, 0), (60, .1, 60), mat('Fond', (.75, .3, .55), 1, e=.15), 0)
    for i in range(26): boule('Halo', (random.uniform(-6, 6), random.uniform(7, 11), random.uniform(-8, 8)), random.uniform(.7, 1.8), H[i % len(H)])

def lumieres():
    ciel((.95, .85, .95), .5); lampe('Cle', (-3.5, -5, 5), (0, 0, 0), 2.2, 400, (1, .95, .9)); lampe('Decor', (0, 0, 9), (0, 10, 0), 5, 900, (1, .9, .95))
    lampe('Appoint', (4, -5, -.5), (0, 0, 0), 3, 150, (1, .88, .9)); lampe('Contre', (2.5, 3, 4), (0, 0, 0), 1.5, 380, (.85, .8, 1))

def plaque(n, w, h, ep, r, M, l=(0, 0, 0), bev=.02, seg=14):
    """Rectangle à coins ronds, face vers la caméra (-y)."""
    P = []
    for cx, cz, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(seg+1): a = math.radians(a0+90*i/seg); P.append((cx+r*math.cos(a), cz+r*math.sin(a)))
    k = len(P); V = [(x, -ep/2, z) for x, z in P]+[(x, ep/2, z) for x, z in P]
    F = [tuple(range(k-1, -1, -1))[::-1], tuple(range(2*k-1, k-1, -1))]+[(i, i+k, (i+1) % k+k, (i+1) % k) for i in range(k)]
    o = maillage(n, V, F, M, lisse=False); o.location = l
    b = o.modifiers.new('B', 'BEVEL'); b.width = bev; b.segments = 4; b.limit_method = 'ANGLE'; b.angle_limit = 1
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return o

def pilule(t, l, taille=.3, larg=None, rot=(0, 0, 0)):
    """Étiquette blanche arrondie, texte orange : style du compte."""
    h = taille*1.45; w = larg or taille*(.56*len(t)+.9)
    p = plaque('Pilule', w, h, .1, h/2-.001, mat('PiluleBlanche', (.95, .95, .95), .3, coat=.5), bev=.03)
    x = texte('TextePilule', t, (0, -.06, -.02), taille, mat('Orange', (.95, .16, .01), .35), POLICE, .015, .004)
    return groupe('Pilule_'+t, [p, x], l, rot)

def ecorce():
    """Bâton de siwak : bois doré, plaques claires, fibres et taches brunes (d'après les photos produit)."""
    M = bpy.data.materials.get('Siwak')
    if M: return M
    M = mat('Siwak', (.7, .4, .12), .62); T = M.node_tree; N = T.nodes.new; L = T.links.new; b = next(x for x in T.nodes if x.type == 'BSDF_PRINCIPLED')
    c = N('ShaderNodeTexCoord'); m = N('ShaderNodeMapping'); m.inputs['Scale'].default_value = (5, 5, 1.3); L(c.outputs['Object'], m.inputs[0])
    def bruit(e, d, src): x = N('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = e; x.inputs['Detail'].default_value = d; L(src, x.inputs['Vector']); return x.outputs[0]
    def rampe(src, *pts):
        r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements
        while len(e) < len(pts): e.new(.5)
        for q, (p, col) in zip(e, pts): q.position = p; q.color = (*col, 1)
        L(src, r.inputs[0]); return r.outputs[0]
    def mel(fac, x, y, mode='MIX'):
        k = N('ShaderNodeMix'); k.data_type = 'RGBA'; k.blend_type = mode; L(fac, k.inputs[0]) if not isinstance(fac, float) else setattr(k.inputs[0], 'default_value', fac); L(x, k.inputs[6]); L(y, k.inputs[7]); return k.outputs[2]
    base = rampe(bruit(1.1, 4, m.outputs[0]), (.3, (.3, .1, .012)), (.5, (.62, .29, .045)), (.72, (.76, .43, .1)))
    clair = rampe(bruit(2.2, 6, m.outputs[0]), (.0, (.85, .64, .3)), (1, (.92, .76, .45)))
    fac = rampe(bruit(1.7, 5, m.outputs[0]), (.56, (0, 0, 0)), (.63, (.75, .75, .75)))
    m2 = N('ShaderNodeMapping'); m2.inputs['Scale'].default_value = (38, 38, 2.2); L(c.outputs['Object'], m2.inputs[0]); fib = bruit(1, 5, m2.outputs[0])
    L(mel(.35, mel(fac, base, clair), rampe(fib, (.3, (.35, .3, .25)), (.65, (1, 1, 1))), 'MULTIPLY'), b.inputs['Base Color'])
    p = N('ShaderNodeBump'); p.inputs['Strength'].default_value = .45; p.inputs['Distance'].default_value = .02; L(fib, p.inputs['Height']); L(p.outputs[0], b.inputs['Normal']); return M

def baton(graine, L=3, r=.125):
    """Bâton nu : 15 cm (1 unité = 5 cm), légèrement noueux et courbe."""
    A, B = 48, 160; V, F = [], []; q = graine*7.3
    def axe(t): return .05*math.sin(t*2.6+q), .02*math.sin(t*3.3+q)
    for j in range(B+1):
        t = j/B; z = (t-.5)*L; ax, ay = axe(t); k = r*(1+.1*noise.noise((q, 0, z*1.6))+.05*noise.noise((0, q, z*6)))
        k *= 1-.12*(1-min(1, min(t, 1-t)*L/.03))
        for i in range(A):
            a = math.tau*i/A; rr = k*(1+.05*noise.noise((math.cos(a)*1.4+q, math.sin(a)*1.4, z*2.2))); V.append((ax+rr*math.cos(a), ay+rr*math.sin(a), z))
    for j in range(B):
        for i in range(A): n = (i+1) % A; F.append((j*A+i, j*A+n, (j+1)*A+n, (j+1)*A+i))
    F += [tuple(range(A))[::-1], tuple(range(B*A, B*A+A))]
    o = maillage('Baton', V, F, [ecorce(), mat('Coupe', (.86, .68, .4), .8)]); o.data.polygons[-1].material_index = o.data.polygons[-2].material_index = 1
    o.data.polygons[-1].use_smooth = o.data.polygons[-2].use_smooth = False; return o, axe

def siwak_sachet(graine, l, rot=(0, 0, 0), ech=1, L=3, r=.125):
    """Bâton dans son sachet sous vide transparent, sans étiquette (comme la photo produit)."""
    b, axe = baton(graine, L, r); W, H0, H1, nx, nz = .74, -L/2-.28, L/2+.62, 60, 260; O = [b]; M = film('Sachet', .1, .015, 5, .4); q = graine*3.1
    for s in (-1, 1):
        V, F = [], []
        for j in range(nz+1):
            z = H0+(H1-H0)*j/nz; t = max(0, min(1, z/L+.5)); ax, ay = axe(t); bout = max(0, 1-max(0, abs(z)-L/2)/.16); bout = bout*bout*(3-2*bout)
            for i in range(nx+1):
                x = (i/nx-.5)*W; d = abs(x-ax)/(r*1.12); h = math.sqrt(max(0, 1-d*d)) if d < .82 else .572*math.exp(-(d-.82)*2.6)
                pli = .022*noise.noise((x*5+q, z*2.3, s))+.012*noise.noise((x*17, z*7+q, s)); soud = min(1, (H1-z)/.25, (z-H0)/.1, (W/2-abs(x))/.06); soud = max(0, soud)
                V.append((x, ay*bout+s*(.006+h*r*1.12*bout)+pli*soud+.03*math.sin(z*1.7+q)*(1-bout), z))
        for j in range(nz):
            for i in range(nx): a = j*(nx+1)+i; F.append((a, a+1, a+nx+2, a+nx+1))
        O.append(maillage('Film', V, F, M))
    S = film('Soudure', .3, .3, 90, .5)
    for z, h in ((H1-.05, .1), (H0+.04, .08)): O.append(boite('Soudure', (0, .03*math.sin(z*1.7+q), z), (W, .012, h), S, 0))
    return groupe('SiwakSachet', O, l, rot, ech)

def feuille(l, L, w, M, rot=(0, 0, 0), dents=0, creux=.12, courbe=.2, nerv=7):
    """Feuille : dents>0 = menthe dentelée et gaufrée, sinon feuille lisse."""
    nx, ny = 24, 60; V, F = [], []
    for j in range(ny+1):
        t = j/ny; e = w*(math.sin(math.pi*t**.8)**.75 if 0 < t < 1 else 0)
        if dents: e *= 1+.1*((t*dents) % 1-.5)
        for i in range(nx+1):
            u = i/nx*2-1; v = t*nerv-abs(u)*1.1; y = creux*w*abs(u)**1.3-courbe*L*(t-.3)**2+(.05*w*abs(math.sin(math.pi*v))*(1-abs(u)**3) if dents else .015*w*abs(math.sin(math.pi*v)))-.05*w*math.exp(-(u*9)**2)*-1
            V.append((u*e, y, t*L))
    for j in range(ny):
        for i in range(nx): a = j*(nx+1)+i; F.append((a, a+1, a+nx+2, a+nx+1))
    o = maillage('Feuille', V, F, M); o.location = l; o.rotation_euler = rot; m = o.modifiers.new('E', 'SOLIDIFY'); m.thickness = .008; return o

def menthe(l, ech=1, rot=(0, 0, 0)):
    M = mat('Menthe', (.06, .42, .1), .42, coat=.25); M2 = mat('MentheClaire', (.16, .6, .16), .42, coat=.25); O = []
    for k, (n, L, w, inc) in enumerate(((4, .62, .22, 1.05), (4, .42, .17, .65), (3, .24, .1, .25))):
        for i in range(n):
            a = math.tau*i/n+k*.75; O.append(groupe('F', [feuille((0, 0, .03), L, w, M2 if k else M, (inc, 0, 0), 11)], (0, 0, k*.05), (0, 0, a)))
    O.append(cyl('Tige', (0, 0, -.3), .022, .6, M2, .005)); return groupe('BrinMenthe', O, l, rot, ech)

def rondelle(l, R, rot=(0, 0, 0)):
    """Tranche de citron : écorce, peau blanche, 9 quartiers bombés."""
    Z = mat('Zeste', (.95, .62, .02), .35, coat=.4); B = mat('Albedo', (.97, .9, .66), .7); P = mat('Pulpe', (.98, .72, .06), .15, coat=.8, trans=.25)
    O = [cyl('Zeste', (0, 0, 0), R, .16*R, Z, .05*R), cyl('Blanc', (0, 0, 0), .93*R, .175*R, B, .01*R)]
    n = 9
    for s in (-1, 1):
        for i in range(n):
            a0 = math.tau*i/n+.05; a1 = math.tau*(i+1)/n-.05; am = (a0+a1)/2; c = (.07*R*math.cos(am), .07*R*math.sin(am)); pts = [c]+[(.85*R*math.cos(a0+(a1-a0)*k/10), .85*R*math.sin(a0+(a1-a0)*k/10)) for k in range(11)]
            V = [(x, y, 0) for x, y in pts]+[(x, y, s*.1*R) for x, y in pts]; k = len(pts); F = [tuple(range(k)), tuple(range(k, 2*k))]+[(j, (j+1) % k, (j+1) % k+k, j+k) for j in range(k)]
            o = maillage('Quartier', V, F, P); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
            m = o.modifiers.new('B', 'BEVEL'); m.width = .035*R; m.segments = 4; O.append(o)
    return groupe('Rondelle', O, l, rot)

def citron(l, r, rot=(0, 0, 0)):
    Z = mat('CitronPeau', (.96, .66, .03), .36, coat=.45); T = Z.node_tree; b = next(x for x in T.nodes if x.type == 'BSDF_PRINCIPLED')
    v = T.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 22/r*.4; c = T.nodes.new('ShaderNodeTexCoord'); p = T.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value = .16; p.inputs['Distance'].default_value = .02
    T.links.new(c.outputs['Object'], v.inputs['Vector']); T.links.new(v.outputs[0], p.inputs['Height']); T.links.new(p.outputs[0], b.inputs['Normal'])
    P = [(0, -1.36)]+[(max(.09, math.sqrt(max(0, 1-(z/1.18)**2)))*(1 if abs(z) < 1.15 else .8), z) for z in [-1.32+2.64*i/40 for i in range(41)]]+[(0, 1.36)]
    return tour('Citron', [(a*r, z*r) for a, z in P], Z, l, rot)

def carnet(image, l, rot=(0, 0, 0), t=2.2):
    """Carnet 11 x 11 cm (1 unité = 5 cm) avec la vraie couverture."""
    M = bpy.data.materials.new('Couv'); M.use_nodes = True; T = M.node_tree; b = next(x for x in T.nodes if x.type == 'BSDF_PRINCIPLED')
    i = T.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(image); T.links.new(i.outputs[0], b.inputs['Base Color'])
    for k, v in (('Roughness', .3), ('Coat Weight', .5), ('Coat Roughness', .12)): b.inputs[k].default_value = v
    ep = .24; O = []; pap = mat('Papier', (.93, .92, .9), .85); dos = mat('Dos', (.09, .05, .12), .5)
    for k in range(10): O.append(boite('Planche', (random.uniform(-.006, .006), -ep/2+.03+k*(ep-.05)/9, random.uniform(-.006, .006)), (t-.04, (ep-.05)/9-.004, t-.04), pap, .003))
    O.append(plaque('Verso', t, t, .02, .03, dos, (0, ep/2, 0), .004)); O.append(boite('Reliure', (0, 0, t/2-.005), (t, ep+.02, .03), dos, .008))
    c = plaque('Couverture', t, t, .025, .03, [dos, M], (0, -ep/2, 0), .004); U = c.data.uv_layers.new()
    for p in c.data.polygons:
        p.material_index = int(p.normal.y < -.9)
        for x in p.loop_indices: v = c.data.vertices[c.data.loops[x].vertex_index].co; U.data[x].uv = (v.x/t+.5, v.z/t+.5)
    O.append(c); return groupe('Carnet', O, l, rot)

def sticker(contour, coul, l, taille, rot=(0, 0, 0), motifs=()):
    """Autocollant bombé à bord blanc ; contour = [(x, z)] centré, motifs = [(contour, couleur)]."""
    O = []
    def piece(pts, M, y, ep, marge=0, bev=.02):
        c = bpy.data.curves.new('Sticker', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = ep; c.bevel_depth = bev; c.bevel_resolution = 4; c.offset = marge
        s = c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u = True
        for p, (x, z) in zip(s.points, pts): p.co = (x, z, 0, 1)
        o = bpy.data.objects.new('Sticker', c); bpy.context.scene.collection.objects.link(o); c.materials.append(M); o.rotation_euler = (math.pi/2, 0, 0); o.location = (0, y, 0); O.append(o)
    if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(contour, contour[1:]+contour[:1])) < 0: contour = contour[::-1]
    contour = adoucir(contour); piece(contour, mat('BordBlanc', (.96, .96, .96), .35, coat=.4), .17, .012, 0, .13); piece(contour, mat('S%s' % (coul,), coul, .3, coat=.8), -.03, .02, 0, .03)
    for k, (p, c) in enumerate(motifs): piece(p, mat('S%s' % (c,), c, .3, coat=.8), -.085-.012*k, .008, 0, .012)
    return groupe('Sticker', O, l, rot, taille)

def adoucir(P, n=3):
    """Arrondit les pointes (Chaikin) pour que le bord blanc ne fasse pas de pics."""
    if len(P) > 30: P = P[::2]
    for _ in range(n): P = [q for a, b in zip(P, P[1:]+P[:1]) for q in ((.75*a[0]+.25*b[0], .75*a[1]+.25*b[1]), (.25*a[0]+.75*b[0], .25*a[1]+.75*b[1]))]
    return P
def rond(x=0, z=0, a=1, b=None, n=40): return [(x+a*math.cos(math.tau*i/n), z+(b or a)*math.sin(math.tau*i/n)) for i in range(n)]
def etoile(R=1, r=.52): return [((R if i % 2 == 0 else r)*math.sin(math.pi*i/5), (R if i % 2 == 0 else r)*math.cos(math.pi*i/5)) for i in range(10)]
def coeur(k=.062, n=60): return [(k*16*math.sin(t)**3, k*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for t in [math.tau*i/n for i in range(n)]]
def rect(x, z, w, h, r=.1, n=6):
    P = []
    for cx, cz, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        P += [(x+cx+r*math.cos(math.radians(a0+90*i/n)), z+cz+r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    return P
