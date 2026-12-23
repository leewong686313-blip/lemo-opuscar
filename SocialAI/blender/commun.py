"""Outils Blender communs aux images clés. Usage : python scene.py [apercu]"""
import bpy, math, sys, time, os
from mathutils import Vector
APERCU = 'apercu' in sys.argv

def neuf(vue='Standard'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    S.view_settings.view_transform = vue
    return S

def mat(n, c, r=.45, m=0, e=0, coat=0, trans=0, ior=1.45):
    M = bpy.data.materials.new(n); M.use_nodes = True
    b = next(x for x in M.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs
    b['Base Color'].default_value = (*c, 1); b['Roughness'].default_value = r
    b['Metallic'].default_value = m; b['Coat Weight'].default_value = coat
    b['Transmission Weight'].default_value = trans; b['IOR'].default_value = ior
    if e:
        b['Emission Color'].default_value = (*c, 1); b['Emission Strength'].default_value = e
    return M

def fin(o, n, M, bev=0, rot=None, ech=None, lisse=True):
    o.name = n; o.data.materials.append(M)
    if rot: o.rotation_euler = rot
    if ech: o.scale = ech
    if bev:
        b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bev; b.segments = 5
    if lisse:
        for p in o.data.polygons: p.use_smooth = True
        if bev: o.modifiers.new('Normales', 'WEIGHTED_NORMAL')
    return o

def boite(n, l, s, M, bev=.04, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=l); o = bpy.context.object
    for v in o.data.vertices: v.co = Vector(a*b for a, b in zip(v.co, s))
    return fin(o, n, M, bev, rot, lisse=bool(bev))

def boule(n, l, r, M, ech=None, rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=l)
    return fin(bpy.context.object, n, M, 0, rot, ech)

def cyl(n, l, r, d, M, bev=.02, rot=None, r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=r, radius2=r if r2 is None else r2, depth=d, location=l)
    return fin(bpy.context.object, n, M, bev, rot)

def tore(n, l, R, r, M, rot=None, ech=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=64, minor_segments=20, location=l)
    return fin(bpy.context.object, n, M, 0, rot, ech)

def tour(n, profil, M, l=(0, 0, 0), rot=None, seg=72):
    """Objet de révolution à partir d'un profil [(rayon, z)]."""
    V, F = [], []
    for i in range(seg):
        a = 2*math.pi*i/seg
        V += [(r*math.cos(a), r*math.sin(a), z) for r, z in profil]
    k = len(profil)
    for i in range(seg):
        j = (i+1) % seg
        F += [(i*k+q, j*k+q, j*k+q+1, i*k+q+1) for q in range(k-1)]
    me = bpy.data.meshes.new(n); me.from_pydata(V, [], F); me.validate()
    o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); o.location = l
    return fin(o, n, M, 0, rot)

def ruban(n, pts, M, r=.1):
    """Tube lisse ; pts = [(x, y, z, facteur de rayon)]."""
    c = bpy.data.curves.new(n, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 8; c.use_fill_caps = True
    s = c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u = True; s.order_u = 4; s.resolution_u = 16
    for p, (x, y, z, f) in zip(s.points, pts): p.co = (x, y, z, 1); p.radius = f
    o = bpy.data.objects.new(n, c); bpy.context.scene.collection.objects.link(o); c.materials.append(M); return o

def texte(n, t, l, taille, M, police, ep=.08, bev=.02, rot=(math.pi/2, 0, 0), gras=0):
    c = bpy.data.curves.new(n, 'FONT'); c.body = t; c.font = bpy.data.fonts.load(police, check_existing=True)
    c.size = taille; c.extrude = ep; c.bevel_depth = bev; c.bevel_resolution = 4; c.offset = gras
    c.align_x = 'CENTER'; c.align_y = 'CENTER'
    o = bpy.data.objects.new(n, c); o.location = l; o.rotation_euler = rot
    bpy.context.scene.collection.objects.link(o); c.materials.append(M); return o

def vise(o, cible):
    t = bpy.data.objects.new('Cible_'+o.name, None); t.location = cible
    bpy.context.scene.collection.objects.link(t)
    c = o.constraints.new('TRACK_TO'); c.target = t; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'

def lampe(n, l, cible, taille, p, c=(1, 1, 1), genre='AREA'):
    L = bpy.data.lights.new(n, genre); L.energy = p; L.color = c
    if genre == 'AREA': L.size = taille
    else: L.angle = taille
    o = bpy.data.objects.new(n, L); o.location = l; bpy.context.scene.collection.objects.link(o); vise(o, cible)

def camera(l, cible, focale, nettete=None, f=2.8):
    C = bpy.data.cameras.new('Camera'); o = bpy.data.objects.new('Camera', C); o.location = l
    S = bpy.context.scene; S.collection.objects.link(o); vise(o, cible); S.camera = o
    C.lens = focale; C.sensor_fit = 'VERTICAL'; C.sensor_height = 32
    if nettete:
        C.dof.use_dof = True; C.dof.focus_distance = (Vector(l)-Vector(nettete)).length; C.dof.aperture_fstop = f

def ciel(c, force=1):
    S = bpy.context.scene; W = bpy.data.worlds.new('Monde'); W.use_nodes = True; S.world = W
    b = next(x for x in W.node_tree.nodes if x.type == 'BACKGROUND')
    b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = force

def rendre(dossier, nom, ech=40, taille=67):
    S = bpy.context.scene; r = S.render; r.engine = 'CYCLES'
    r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = 34 if APERCU else taille
    S.cycles.device = 'CPU'; S.cycles.samples = 20 if APERCU else ech
    S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
    d = os.environ.get('APERCU_DIR', os.path.join(dossier, 'apercu')) if APERCU else dossier; os.makedirs(d, exist_ok=True)
    r.filepath = os.path.join(d, nom+'.png')
    if not APERCU: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(d, nom+'.blend'), compress=True)
    t = time.time(); bpy.ops.render.render(write_still=True); print(nom, 'rendu en', round(time.time()-t, 1), 's')
