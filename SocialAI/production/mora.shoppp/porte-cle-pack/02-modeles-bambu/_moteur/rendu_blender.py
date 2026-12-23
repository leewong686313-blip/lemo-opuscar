"""Planches de contrôle des six modèles (vrais STL) + scène Blender. Usage : python rendu_blender.py <dossier 02-modeles-bambu> <sortie> <vue: trois-quarts|profil|dos|face|scene>"""
import bpy, sys, math, glob, os
R, S, V = sys.argv[-3:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = .001; sc.unit_settings.length_unit = 'MILLIMETERS'
COL = dict(noir='#1A1A1A', blanc='#F4F4F2', bleu='#0B3FD1', rouge='#D8141C', jaune='#FFC400', vert='#0E7A35', creme='#F3E3BC', violet='#8A45CC'); lin = lambda h: [((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 if int(h[i:i+2], 16) > 10 else 0 for i in (1, 3, 5)]+[1]
def mat(n, c, r=.42):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = r; return m
M = {k: mat('PETG '+k, lin(v)) for k, v in COL.items()}; P = [('01-bulle', 'EMMA', 0), ('02-eclair', 'LUCAS', 3.2), ('03-coeur', 'LÉA', 6.5), ('04-gaming', 'HUGO', 0), ('05-vintage', 'NOAH', 0), ('06-vague', 'INÈS', 0)]
for i, (d, n, a) in enumerate(P):
    e = bpy.data.objects.new(f'{d} {n}', None); sc.collection.objects.link(e); L = []
    for f in sorted(glob.glob(f'{R}/{d}/stl/{n}_*.stl')):
        c = f.rsplit('_', 1)[1][:-4]
        if c == 'complet': continue
        bpy.ops.wm.stl_import(filepath=f); o = bpy.context.object; o.name = f'{n} {c}'; o.data.materials.append(M[c]); L.append(o)
        for p in o.data.polygons: p.use_smooth = False
    q = [o.matrix_world @ __import__('mathutils').Vector(v) for o in L for v in o.bound_box]; cx, cy = [(min(v[k] for v in q)+max(v[k] for v in q))/2 for k in (0, 1)]
    for o in L: o.location.x -= cx; o.location.y -= cy; o.parent = e
    e.rotation_euler.z = math.radians(a); e.location = ((i % 2)*78-39, 48-(i//2)*48, 0)
    if V == 'dos': e.rotation_euler = (0, math.pi, -math.radians(a)); e.location.z = 4
bpy.ops.mesh.primitive_plane_add(size=2000, location=(0, 0, -.02)); bpy.context.object.data.materials.append(mat('Studio', (.86, .86, .87, 1), .8)); bpy.context.object.name = 'Studio'
def lampe(x, y, z, t, w):
    l = bpy.data.lights.new('Lampe', 'AREA'); l.size = t; l.energy = w; o = bpy.data.objects.new('Lampe', l); o.location = (x, y, z); sc.collection.objects.link(o); o.rotation_euler = (-__import__('mathutils').Vector((x, y, z))).to_track_quat('-Z', 'Y').to_euler()
lampe(-150, 130, 200, 130, 900000); lampe(180, 40, 160, 160, 260000)
w = bpy.data.worlds.new('Monde'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
c = bpy.data.cameras.new('Camera'); c.type = 'ORTHO'; c.ortho_scale = 160 if V in ('face', 'dos', 'profil') else 196; c.clip_end = 5000; o = bpy.data.objects.new('Camera', c); sc.collection.objects.link(o); sc.camera = o; el, az = dict(face=(90, 0), dos=(90, 0), profil=(28, 0), scene=(50, -18)).get(V, (50, -18)); el, az = math.radians(el), math.radians(az)
o.location = (600*math.cos(el)*math.sin(az), -600*math.cos(el)*math.cos(az), 600*math.sin(el)); o.rotation_euler = (math.pi/2-el, 0, az)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 14; sc.cycles.max_bounces = 3; sc.cycles.use_denoising = True; sc.render.resolution_x = 1200; sc.render.resolution_y = 680 if V == 'profil' else (1000 if V in ('trois-quarts', 'scene') else 1160); sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = -.1
if V == 'scene': bpy.ops.wm.save_as_mainfile(filepath=S, compress=True)
else: sc.render.filepath = S; bpy.ops.render.render(write_still=True); print('ok', S)
