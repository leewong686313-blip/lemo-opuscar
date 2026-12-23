"""Images 3D d'une pub.  blender -b --factory-startup --python 3_rendu.py -- 1 [--moteur eevee|cycles] [--images 0-413 | 12,80] [--pourcent 100] [--sortie dossier]
Reprend là où il s'est arrêté : les images déjà faites sont gardées (--refaire pour tout refaire)."""
import bpy, sys, os, math, json, argparse, random, numpy as np
from mathutils import Vector, Euler, Matrix
D = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True; sys.path.insert(0, D); import choregraphie as C
P = argparse.ArgumentParser(); P.add_argument('n'); P.add_argument('--moteur', default='eevee'); P.add_argument('--images'); P.add_argument('--pourcent', type=int, default=100); P.add_argument('--sortie'); P.add_argument('--echantillons', type=int); P.add_argument('--refaire', action='store_true'); P.add_argument('--blend')
a = P.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]); pub = C.PUBS[a.n](); FPS = 24; N = pub.d['images']; INFO = json.load(open(D+'/donnees/modeles.json', encoding='utf-8'))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 0, N-1
HEX = dict(noir='#17181B', blanc='#F5F4F0', bleu='#0B45D8', rouge='#D9161E', jaune='#FFC20A', vert='#0F8A3D', orange='#FF6A13', gris='#8C9096'); lin = lambda h: [((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 if int(h[i:i+2], 16) > 10 else int(h[i:i+2], 16)/255/12.92 for i in (1, 3, 5)]+[1]
MUR = dict(zip('12345', ('#A9CBEA', '#C9D8E6', '#F6C3A2', '#C3C9D1', '#A9D8BC')))[a.n]; MACRO = a.n == '4'

def petg(nom):
    """PETG imprimé : couleur unie, reflet doux, fines lignes de couche de 0,2 mm sur les côtés et de buse sur le dessus."""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; T = m.node_tree; N = T.nodes; L = T.links; b = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = lin(HEX[nom]); b.inputs['Roughness'].default_value = .5; b.inputs['Specular IOR Level'].default_value = .28
    t = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); L.new(t.outputs['Object'], s.inputs[0]); g = N.new('ShaderNodeNewGeometry')
    def M(op, *v):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, x in enumerate(v): (L.new(x, n.inputs[i]) if hasattr(x, 'links') else setattr(n.inputs[i], 'default_value', x))
        return n.outputs[0]
    n = N.new('ShaderNodeVectorTransform'); n.vector_type = 'NORMAL'; n.convert_from = 'WORLD'; n.convert_to = 'OBJECT'; L.new(g.outputs['True Normal'], n.inputs[0]); q = N.new('ShaderNodeSeparateXYZ'); L.new(n.outputs[0], q.inputs[0]); haut = M('GREATER_THAN', M('ABSOLUTE', q.outputs[2]), .5)
    cote = M('SINE', M('MULTIPLY', s.outputs[2], 2*math.pi/.2)); dessus = M('SINE', M('MULTIPLY', M('ADD', s.outputs[0], s.outputs[1]), 2*math.pi/.6)); h = M('ADD', M('MULTIPLY', cote, M('SUBTRACT', 1, haut)), M('MULTIPLY', M('MULTIPLY', dessus, haut), .35))
    u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .55 if MACRO else .22; u.inputs['Distance'].default_value = .02; L.new(h, u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal']); return m
def simple(nom, c, r, metal=0):
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = metal; return m
ACIER = simple('Acier', (.62, .63, .65, 1), .16, 1)

def stl(f):
    v = np.fromfile(f, dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]), offset=84)['v'].reshape(-1, 3).astype(np.float64); u, i = np.unique(v.round(4), axis=0, return_inverse=True); return u, i.reshape(-1, 3)
def morceaux(u, i):
    p = np.arange(len(u))
    while True:
        m = p[i].min(1); q = p.copy(); [np.minimum.at(q, i[:, k], m) for k in range(3)]; q = q[q]
        if (q == p).all(): break
        p = q
    r = [(u, i[p[i[:, 0]] == k]) for k in np.unique(p[i[:, 0]])]; return sorted(r, key=lambda x: x[0][x[1]].reshape(-1, 3)[:, 0].mean())
def maille(nom, u, i, mat, parent, c):
    ix, inv = np.unique(i, return_inverse=True); me = bpy.data.meshes.new(nom); me.from_pydata((u[ix]-[c[0], c[1], 0]).tolist(), [], inv.reshape(-1, 3).tolist()); me.materials.append(petg(mat)); o = bpy.data.objects.new(nom, me); sc.collection.objects.link(o); o.parent = parent; return o
def anneau(parent, t, c):
    """Anneau brisé en acier, 24 mm : deux tours de fil, passé dans le trou, orienté à l'opposé du prénom."""
    cu = bpy.data.curves.new('Anneau', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .75; cu.bevel_resolution = 5; s = cu.splines.new('POLY'); n = 2*72; s.points.add(n)
    for k in range(n+1): x = 2*math.pi*k/72+2.4; s.points[k].co = (11.2*math.cos(x), 11.2*math.sin(x), (k/n-.5)*1.5, 1)
    cu.materials.append(ACIER); o = bpy.data.objects.new('Anneau', cu); sc.collection.objects.link(o); o.parent = parent; [setattr(p, 'use_smooth', True) for p in cu.splines]
    x = Vector((-1, 0, 0)); z = Matrix.Rotation(math.radians(38), 3, 'X') @ Vector((0, 0, 1)); y = z; ax = x.cross(y); R = Matrix((x, y, ax)).transposed(); o.matrix_local = Matrix.Translation(Vector((t[0]-c[0], t[1]-c[1], 1.6))+x*10.9) @ R.to_4x4(); return o
class Acteur:
    def __init__(s, k, d):
        i = INFO[d['mod']]; b, h = d['couleurs'] or C.MOD[d['mod']][2:]; s.k, s.d = k, d; s.e = bpy.data.objects.new(k, None); sc.collection.objects.link(s.e); c = i['centre']; s.haut = []
        for col, f in i['fichiers'].items():
            u, t = stl(os.path.normpath(os.path.join(D, f)))
            if col == i['base']: maille(k+' base', u, t, b, s.e, c)
            else: s.haut += [maille(f'{k} dessus {j}', *q, h, s.e, c) for j, q in enumerate(morceaux(u, t) if d['mod'] == 'emma' else [(u, t)])]
        s.anneau = anneau(s.e, i['trou'], c)
R1 = lambda x: 0 if x <= 0 else 1-math.exp(-7*x)*(math.cos(11*x)+7/11*math.sin(11*x))
R2 = lambda x: 0 if x <= 0 else 1-(1+7*x)*math.exp(-7*x)
def valeur(clefs, t):
    v = list(clefs[0][1]); av = clefs[0][1]
    for t0, p, e in clefs[1:]: f = (R1 if e == 'vif' else R2)(t-t0); v = [x+(b-c)*f for x, b, c in zip(v, p, av)]; av = p
    return v
def confetti():
    random.seed(4); L = []
    for j, t0 in enumerate(pub.confettis):
        for k in range(46):
            bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.scale = (random.uniform(1.6, 3), random.uniform(1, 2), 1); o.data.materials.append(petg(random.choice(['orange', 'bleu', 'jaune', 'rouge', 'vert']))); L.append((o, t0, random.uniform(-46, 46), random.uniform(75, 100), random.uniform(-15, 25), random.uniform(20, 48), [random.uniform(-6, 6) for _ in range(3)], random.uniform(0, 6)))
    return L
ACT = [Acteur(k, d) for k, d in pub.act.items()]; CONF = confetti(); cam = bpy.data.cameras.new('Caméra'); cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 36; cam.lens = 85; cam.clip_end = 5000; oc = bpy.data.objects.new('Caméra', cam); sc.collection.objects.link(oc); sc.camera = oc; cam.dof.use_dof = MACRO; cam.dof.aperture_fstop = .9
T = pub.T; ref = {x.k: valeur(x.d['clefs'], T) for x in ACT}
def pose(im):
    t = im/FPS; w = 2*math.pi*t/T
    for n, x in enumerate(ACT):
        v = valeur(x.d['clefs'], t); fi = n*1.7; k = v[6]; v[1] += 1.1*math.sin(3*w+fi)-1.1*math.sin(fi); v[3] += 3*(math.sin(4*w+fi)-math.sin(fi)); v[4] += 7*(math.sin(3*w+fi)-math.sin(fi)); x.e.location = v[:3]; x.e.rotation_euler = Euler([math.radians(q) for q in v[3:6]], 'XYZ'); x.e.scale = (max(k, .001),)*3
        g = x.d.get('fenetre', (-9, 999)); cache = abs(v[0]) > 128 or abs(v[1]) > 140 or not g[0] <= t < g[1]; objs = [x.e, *x.e.children]
        for o in objs[1:]: o.hide_render = cache; o.keyframe_insert('hide_render', frame=im)
        for p in ('location', 'rotation_euler', 'scale'): x.e.keyframe_insert(p, frame=im)
        if x.d.get('lettres'):
            for j, o in enumerate(x.haut):
                ec = 1-R1(t-x.d['lettres'][j]) + R2(t-x.d['eclate_fin']-.04*j); f = 24*max(ec, 0); o.location = ((j-1.7)*3*ec, 5*ec*(1 if j % 2 else -1)-5*ec+1.5*ec*math.sin(6*w+j), f); o.rotation_euler = (ec*(.35 if j % 2 else -.3), ec*(.45-.3*j), ec*(.25 if j % 2 else -.2)); [o.keyframe_insert(p, frame=im) for p in ('location', 'rotation_euler')]
        if x.d.get('ecarte'):
            ec = 0
            for t0, b in x.d['ecarte']: ec += (1 if b else -1)*R1(t-t0)
            for o in x.haut: o.location.z = 16*ec; o.keyframe_insert('location', frame=im)
    for o, t0, px, py, pz, vit, r, ph in CONF:
        s = (t-t0); y = py-vit*s; o.location = (px+3*math.sin(2*s+ph), y, pz); o.rotation_euler = [q*s+ph for q in r]; o.hide_render = s < 0 or y < -105; o.keyframe_insert('location', frame=im); o.keyframe_insert('rotation_euler', frame=im); o.keyframe_insert('hide_render', frame=im)
    x, y, d, ro = valeur(pub.cam, t); oc.location = (x, y, d); oc.rotation_euler = (0, 0, math.radians(ro)); cam.dof.focus_distance = d-6; oc.keyframe_insert('location', frame=im); oc.keyframe_insert('rotation_euler', frame=im); cam.dof.keyframe_insert('focus_distance', frame=im)
images = list(range(N)) if not a.images else [i for p in a.images.split(',') for i in (range(int(p.split('-')[0]), int(p.split('-')[1])+1) if '-' in p else [int(p)])]
for im in sorted({k for i in images for k in (i-1, i, i+1)}): pose(im)
bpy.ops.mesh.primitive_plane_add(size=3000, location=(0, 0, -34)); bpy.context.object.data.materials.append(simple('Mur', lin(MUR), .9)); bpy.context.object.name = 'Mur studio'
def lampe(p, taille, w, c=(1, 1, 1)):
    l = bpy.data.lights.new('Lampe', 'AREA'); l.size = taille; l.energy = w; l.color = c; o = bpy.data.objects.new('Lampe', l); o.location = p; o.rotation_euler = (-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
lampe((-190, 240, 300), 150, 1900000, (1, .97, .93)); lampe((260, -60, 260), 260, 520000, (.93, .96, 1)); lampe((60, 260, 30), 90, 260000)
w = bpy.data.worlds.new('Monde'); sc.world = w; w.use_nodes = True; B = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); B.inputs[0].default_value = (1, 1, 1, 1); B.inputs[1].default_value = .5
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, a.pourcent; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = 0; r.use_motion_blur = True; r.motion_blur_shutter = .4; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 96; r.use_persistent_data = True
if a.moteur == 'cycles':
    import addon_utils; addon_utils.enable('cycles'); r.engine = 'CYCLES'; sc.cycles.samples = a.echantillons or 64; sc.cycles.max_bounces = 4; sc.cycles.use_denoising = True
    try:
        pr = bpy.context.preferences.addons['cycles'].preferences
        for k in ('OPTIX', 'CUDA'):
            try: pr.compute_device_type = k; pr.get_devices(); ok = [d for d in pr.devices if d.type == k]
            except Exception: ok = []
            if ok: [setattr(d, 'use', d.type == k) for d in pr.devices]; sc.cycles.device = 'GPU'; print('Carte graphique :', ok[0].name); break
    except KeyError: pass
else:
    r.engine = next(e for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT') if e in {i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} | {'BLENDER_EEVEE'}); e = sc.eevee; e.taa_render_samples = a.echantillons or 64
    for k, v in dict(use_shadows=True, use_raytracing=True, shadow_ray_count=2, shadow_step_count=8).items(): hasattr(e, k) and setattr(e, k, v)
if a.blend: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend), compress=True)
S = a.sortie or f'{D}/images/{a.n}'; os.makedirs(S, exist_ok=True); import time
for q, im in enumerate(images):
    f = f'{S}/{im:04d}.jpg'
    if os.path.exists(f) and not a.refaire: continue
    t0 = time.time(); sc.frame_set(im); r.filepath = f+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(f+'.tmp.jpg', f); print(f'pub {a.n} image {im} ({q+1}/{len(images)}) {time.time()-t0:.1f} s', flush=True)
