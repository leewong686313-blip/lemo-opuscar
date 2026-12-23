import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, "../../../blender"))
from commun import *
POLICE = os.path.join(D, "../../../blender/polices/Baloo2-ExtraBold.ttf")

import random
random.seed(7); S = neuf()
rouge = mat('Rouge', (.8, .03, .03), .3, coat=.6); blanc = mat('Blanc', (.9, .9, .88), .5)
cafe = mat('Cafe', (.1, .032, .01), .12, coat=1); neige = mat('Neige', (.95, .97, 1), .6, e=.25)
route = mat('Route', (.17, .18, .22), .8); trottoir = mat('Trottoir', (.6, .57, .52), .8)
vitre = mat('Vitre', (.16, .4, .65), .15); dore = mat('Dore', (.95, .55, .08), .3, .6); noir = mat('Noir', (.03, .03, .04), .5)
murs = [mat(f'Mur{i}', c, .7) for i, c in enumerate([(.85, .13, .1), (.4, .14, .7), (.98, .62, .06), (.1, .45, .75), (.95, .4, .12)])]
nuage = mat('Nuage', (1, 1, 1), 1, e=.35); peau = mat('Peau', (.72, .42, .26), .5); feuille = mat('Feuille', (.12, .55, .14), .8)
# rue
boite('Route', (0, 30, -.05), (7, 90, .1), route, 0)
for s in (-1, 1):
    boite(f'Trottoir{s}', (s*5, 30, .02), (3, 90, .2), trottoir, 0); y = 7
    for i in range(6):
        h = 5+((i*3+(s > 0)*2) % 5)*1.1; M = murs[(i*2+(s > 0)) % 5]
        boite(f'Immeuble{s}{i}', (s*8.4, y, h/2), (4.4, 5, h), M, .12)
        boite(f'Toit{s}{i}', (s*8.4, y, h+.1), (4.8, 5.3, .3), blanc, .06)
        for z in range(int(h/1.5)):
            for k in (-1.4, 0, 1.4):
                boite('Fenetre', (s*6.18, y+k, 1.2+z*1.5), (.08, .8, .95), vitre if z else noir, 0)
        y += 5.6
for i in range(12): boite('Ligne', (0, 3+i*4, .02), (.18, 1.8, .03), blanc, 0)
for s, y in ((-1, 9), (1, 14), (-1, 20)):
    cyl('Tronc', (s*4.2, y, .9), .13, 1.8, mat('Tronc', (.3, .14, .06)), 0); boule('Feuillage', (s*4.2, y, 2.4), .95, feuille)
# horloge de la ville
H = 13.6; HX = -6.1
boite('Tour', (HX, 46, H/2+1), (4, 3.4, H+2), murs[4], .1); cyl('ToitTour', (HX, 46, H+3.4), 3.1, 2.8, murs[1], 0, r2=.05)
cyl('Cadran', (HX, 44.2, H), 1.85, .2, dore, .05, (math.pi/2, 0, 0)); cyl('Cadran2', (HX, 44.05, H), 1.5, .2, blanc, .02, (math.pi/2, 0, 0))
boite('Aiguille1', (HX, 43.9, H+.55), (.2, .06, 1.15), noir, 0); boite('Aiguille2', (HX+.4, 43.9, H), (.85, .06, .22), noir, 0)
# passants figes (hommes)
def passant(x, y, haut, bas, a, pas=.45):
    P = bpy.data.objects.new('Passant', None); S.collection.objects.link(P); avant = set(bpy.data.objects)
    boite('Torse', (0, 0, 1.05), (.5, .32, .62), haut, .12); boule('Tete', (0, 0, 1.62), .25, peau); boule('Cheveux', (0, .03, 1.7), .25, noir, (1.04, 1.04, .8))
    for s in (-1, 1):
        cyl('Jambe', (s*.13, s*.16, .4), .1, .76, bas, .03, (s*pas, 0, 0)); cyl('Bras', (s*.34, -s*.12, 1.05), .075, .56, haut, .03, (-s*pas*1.3, 0, 0))
    for o in set(bpy.data.objects)-avant: o.parent = P
    P.location = (x, y, .1); P.rotation_euler = (0, 0, a)
jean = mat('Jean', (.06, .12, .35), .8)
passant(-2.5, 8.5, murs[2], jean, .5); passant(2.7, 10.5, murs[0], noir, -2.6); passant(1.2, 17, murs[3], noir, .2)
# nuages et flocons suspendus
for x, y, z in ((-8, 60, 24), (9, 62, 28), (2, 64, 33)):
    for i in range(6): boule('Nuage', (x+i*1.7-4, y, z+random.uniform(-.4, .9)), random.uniform(1.4, 2.3), nuage)
for i in range(150):
    y = random.uniform(-3.2, 14); e = 2.6+(y+6)*.28
    boule('Flocon', (random.uniform(-e, e)*.6, y, 2.2+random.uniform(-1, 1)*e), random.uniform(.018, .04), neige)
# tasse et ruban de cafe
T = bpy.data.objects.new('Tasse', None); S.collection.objects.link(T)
t = tour('Corps', [(0, -.5), (.36, -.5), (.42, -.46), (.55, 0), (.62, .46), (.615, .5), (.58, .5), (.56, .46), (.49, 0), (.37, -.4), (0, -.41)], rouge)
a = tore('Anse', (.68, 0, .02), .25, .068, rouge, (math.pi/2, 0, 0), (.95, 1.15, 1))
c = cyl('Surface', (0, 0, .3), .565, .02, cafe, 0)
for o in (t, a, c): o.parent = T
T.location = (.28, 0, 2.85); T.rotation_euler = (0, math.radians(-62), math.radians(-14))
ruban('Cafe', [(.15, 0, 2.72, 3.2), (-.1, -.02, 2.72, 2.9), (-.36, -.04, 2.68, 1.9), (-.6, -.08, 2.52, 1.15), (-.7, -.1, 2.25, .8), (-.68, -.12, 2.0, .62), (-.74, -.1, 1.78, .8), (-.72, -.08, 1.62, .5), (-.72, -.08, 1.5, .1)], cafe, .1)
for x, z, r in ((-.71, 1.36, .08), (-.68, 1.16, .05), (-.95, 2.95, .06), (-1.05, 2.72, .04), (-.25, 2.02, .045)): boule('Goutte', (x, -.1, z), r, cafe)
ciel((.13, .42, .95), 1.0); lampe('Soleil', (-6, -7, 9), (0, 5, 0), .03, 4.2, (1, .93, .8), 'SUN')
camera((.0, -6.4, 2.0), (0, 0, 2.62), 46, (0, -.2, 2.7), 1.1)
rendre(D, 'image_cle')
