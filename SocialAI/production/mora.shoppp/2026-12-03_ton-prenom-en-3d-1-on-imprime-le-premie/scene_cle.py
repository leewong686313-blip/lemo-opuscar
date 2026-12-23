import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, "../../../blender"))
from commun import *
POLICE = os.path.join(D, "../../../blender/polices/Baloo2-ExtraBold.ttf")

import random
random.seed(3); S = neuf()
def couches(M, echelle=62):
    """Stries fines horizontales : aspect impression 3D."""
    n = M.node_tree; b = next(x for x in n.nodes if x.type == 'BSDF_PRINCIPLED')
    c = n.nodes.new('ShaderNodeTexCoord'); w = n.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Z'; w.inputs['Scale'].default_value = echelle
    p = n.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value = .12; p.inputs['Distance'].default_value = .01
    n.links.new(c.outputs['Object'], w.inputs['Vector']); n.links.new(w.outputs[0], p.inputs['Height']); n.links.new(p.outputs[0], b.inputs['Normal']); return M
base = couches(mat('PlastiqueBase', (.93, .9, .86), .42)); lettres = couches(mat('PlastiqueLettres', (.95, .2, .03), .38), 30)
acier = mat('Acier', (.75, .75, .78), .16, 1); laiton = mat('Laiton', (.85, .6, .25), .22, 1)
G = bpy.data.objects.new('PorteCles', None); S.collection.objects.link(G); avant = set(bpy.data.objects)
plaque = boite('Plaque', (0, 0, 0), (3.3, .26, 1.12), base, 0); b = plaque.modifiers.new('Coins', 'BEVEL'); b.width = .5; b.segments = 16; b.limit_method = 'WEIGHT'
at = plaque.data.attributes.new('bevel_weight_edge', 'FLOAT', 'EDGE')
for e in plaque.data.edges:
    p, q = (plaque.data.vertices[i].co for i in e.vertices); at.data[e.index].value = 1 if abs(p.y-q.y) > .1 else 0
b2 = plaque.modifiers.new('Aretes', 'BEVEL'); b2.width = .035; b2.segments = 4; plaque.modifiers.new('N', 'WEIGHTED_NORMAL')
for p in plaque.data.polygons: p.use_smooth = True
tore('Oeillet', (-1.78, 0, .2), .22, .1, base, (math.pi/2, 0, 0))
texte('Prenom', 'PRÉNOM', (.03, -.2, -.05), .86, lettres, POLICE, .1, .018)
tore('Anneau', (-2.02, 0, .62), .42, .042, acier, (math.pi/2, 0, .9)); tore('Anneau2', (-2.02, .05, .62), .42, .042, acier, (math.pi/2+.05, 0, .9))
# cles
def cle(l, rot, M):
    K = bpy.data.objects.new('Cle', None); S.collection.objects.link(K); av = set(bpy.data.objects)
    tore('Tete', (0, 0, 0), .24, .075, M, (math.pi/2, 0, 0)); boite('Tige', (0, 0, -.78), (.15, .06, 1.1), M, .02)
    for i, h in enumerate((.12, .18, .1, .16)): boite('Dent', (.07+h/2, 0, -.88-i*.13), (h, .055, .08), M, .012)
    for o in set(bpy.data.objects)-av: o.parent = K
    K.location = l; K.rotation_euler = rot
cle((-2.2, .12, .02), (0, .22, .35), laiton); cle((-1.98, .3, .0), (.1, -.12, -.3), acier)
for o in set(bpy.data.objects)-avant:
    if o.parent is None: o.parent = G
G.rotation_euler = (.08, -.2, .3); G.scale = (.74,)*3; G.location = (.3, 0, .15)
# fond pastel flou et bulles
rose = mat('Rose', (.9, .3, .48), .9, e=.12); lavande = mat('Lavande', (.4, .28, .85), .9, e=.12); peche = mat('Peche', (.95, .5, .35), .9, e=.12)
boite('Fond', (0, 12, 0), (60, .1, 60), mat('FondRose', (.75, .3, .55), 1, e=.15), 0)
for i in range(26): boule('Halo', (random.uniform(-6, 6), random.uniform(7, 11), random.uniform(-8, 8)), random.uniform(.7, 1.8), (rose, lavande, peche)[i % 3])
def bulle(l, r):
    M = bpy.data.materials.get('Bulle')
    if not M:
        M = bpy.data.materials.new('Bulle'); M.use_nodes = True; n = M.node_tree; n.nodes.clear()
        o = n.nodes.new('ShaderNodeOutputMaterial'); t = n.nodes.new('ShaderNodeBsdfTransparent'); g = n.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .03
        x = n.nodes.new('ShaderNodeMixShader'); f = n.nodes.new('ShaderNodeLayerWeight'); f.inputs['Blend'].default_value = .25
        n.links.new(f.outputs['Facing'], x.inputs[0]); n.links.new(t.outputs[0], x.inputs[1]); n.links.new(g.outputs[0], x.inputs[2]); n.links.new(x.outputs[0], o.inputs['Surface'])
    boule('Bulle', l, r, M)
for l, r in (((-1.25, .8, 2.3), .42), ((1.3, .3, 1.75), .27), ((1.0, 1.5, 3.1), .5), ((-.4, -.3, 1.7), .13), ((1.45, .2, -1.35), .34), ((.35, .8, -2.1), .46), ((-1.4, .4, -2.2), .25), ((.6, -.4, -1.25), .12), ((-.7, 1.6, 3.6), .22)): bulle(l, r)
ciel((.95, .8, .95), .42); lampe('Cle', (-3.5, -4.5, 5), (0, 0, 0), 2.2, 420, (1, .95, .9)); lampe('Decor', (0, 0, 9), (0, 10, 0), 5, 900, (1, .9, .95)); lampe('Appoint', (4, -4, -.5), (0, 0, 0), 3, 110, (1, .8, .9)); lampe('Contre', (2.5, 3, 4), (0, 0, 0), 1.5, 380, (.85, .8, 1))
camera((0, -9.5, .5), (0, 0, .25), 48, (0, -.2, .15), .9)
rendre(D, 'image_cle')
