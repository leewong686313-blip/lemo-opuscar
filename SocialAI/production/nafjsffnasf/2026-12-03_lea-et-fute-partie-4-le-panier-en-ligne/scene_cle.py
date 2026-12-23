import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, "../../../blender"))
from commun import *
POLICE = os.path.join(D, "../../../blender/polices/Baloo2-ExtraBold.ttf")

S = neuf()
orange = mat('Orange', (.95, .23, .015), .3, coat=.6); creme = mat('Creme', (1, .8, .55), .4, coat=.4); brun = mat('Brun', (.12, .035, .015), .35, coat=.5)
noir = mat('Noir', (.008, .008, .012), .08, coat=1); blanc = mat('Blanc', (1, 1, 1), .4, e=.15); bleu = mat('Bleu', (.03, .2, .75), .35, coat=.5)
j1 = mat('Jaune', (1, .68, .03), .8, e=.25); j2 = mat('JauneFonce', (1, .42, .01), .8, e=.25); vert = mat('Vert', (.12, .55, .08), .4); rouge = mat('Rouge', (.85, .02, .02), .25, coat=.8)
nuit = mat('Contour', (.05, .02, .06), .6); peau = brun
# rayons et sol
import math as m
V, Fc = [], []
for i in range(32):
    a, b = 2*m.pi*i/32, 2*m.pi*(i+1)/32; k = len(V); V += [(0, 5, 2.6), (40*m.cos(a), 5, 2.6+40*m.sin(a)), (40*m.cos(b), 5, 2.6+40*m.sin(b))]; Fc.append((k, k+1, k+2))
me = bpy.data.meshes.new('Rayons'); me.from_pydata(V, [], Fc); me.materials.append(j1); me.materials.append(j2)
for i, p in enumerate(me.polygons): p.material_index = i % 2
S.collection.objects.link(bpy.data.objects.new('Rayons', me))
for i in range(-12, 13): boite('Bande', (i*.9, 0, -.05), (.9, 11, .1), j1 if i % 2 else j2, 0)
# renard
X = -.35
boule('Corps', (X, 0, 1.0), .68, orange, (1, .85, 1.18)); boule('Ventre', (X, -.17, .92), .56, creme, (.9, .8, 1.15))
boule('Queue', (X-.85, .62, 1.0), .42, orange, (1, .9, 1.7), (0, -.5, 0)); boule('BoutQueue', (X-1.17, .62, 1.6), .32, creme, (1, .92, 1.35), (0, -.45, 0))
for s in (-1, 1):
    boule('Pied', (X+s*.36, -.22, .16), .27, brun, (1, 1.4, .62))
    o = cyl('Oreille', (X+s*.66, .05, 3.3), .4, .85, orange, .08, (0, s*.33, 0), .06); o.scale = (1, .55, 1)
    o = cyl('OreilleInt', (X+s*.655, -.13, 3.24), .25, .6, creme, .05, (.06, s*.33, 0), .04); o.scale = (1, .4, 1)
    boule('Joue', (X+s*.5, -.42, 2.12), .47, creme, (1, .8, .78)); boule('Blanc', (X+s*.36, -.79, 2.52), .235, blanc, (.85, .5, 1.12))
    boule('Pupille', (X+s*.33, -.89, 2.51), .165, noir, (.85, .45, 1.1)); boule('Reflet', (X+s*.33-.05, -.97, 2.59), .048, blanc)
    ruban('Sourcil', [(X+s*.19, -.88, 2.86+(s > 0)*.05, .8), (X+s*.36, -.86, 2.95+(s > 0)*.09, 1.1), (X+s*.55, -.74, 2.88+(s > 0)*.05, .7)], brun, .045)
boule('Tete', (X, 0, 2.4), .95, orange, (1.06, .88, .88)); boule('Museau', (X, -.82, 2.12), .3, creme, (1.15, 1, .78)); boule('Nez', (X, -1.1, 2.24), .115, noir, (1.25, .8, .85))
ruban('Sourire', [(X-.24, -1.0, 2.07, .5), (X-.1, -1.1, 1.985, 1), (X+.08, -1.11, 1.985, 1), (X+.28, -.99, 2.11, .5)], brun, .026)
# bras : un sur la hanche, l'autre montre le panier
ruban('BrasG', [(X-.5, -.1, 1.45, 1), (X-.88, -.22, 1.22, 1), (X-.78, -.45, .92, 1), (X-.5, -.52, .95, 1)], orange, .15); boule('MainG', (X-.5, -.55, .95), .19, brun)
ruban('BrasD', [(X+.5, -.1, 1.45, 1), (X+.78, -.3, 1.4, 1), (X+1.0, -.5, 1.55, 1), (X+1.1, -.55, 1.72, 1)], orange, .15); boule('MainD', (X+1.12, -.57, 1.78), .19, brun)
# badge
cyl('Badge', (X, -.735, 1.2), .31, .08, bleu, .025, (m.pi/2-.12, 0, 0)); tore('BordBadge', (X, -.77, 1.2), .3, .03, blanc, (m.pi/2-.12, 0, 0))
texte('TxtBadge', 'FUTÉ', (X, -.81, 1.18), .235, blanc, POLICE, .012, .004, (m.pi/2-.12, 0, 0))
# panier et courses qui tombent
px, py = 1.12, -.75
for z, l in ((.08, .82), (.3, .9), (.52, .98), (.74, 1.06)):
    for a, b, w in ((0, -1, 0), (0, 1, 0), (-1, 0, 1), (1, 0, 1)):
        boite('Fil', (px+a*l/2, py+b*l*.36, z), (l+.05, .05, .05) if not w else (.05, l*.72+.05, .05), bleu, .02)
for i in range(6):
    f = i/5-.5
    for b in (-1, 1): ruban('Mont', [(px+f*.82, py+b*.3, .08, 1), (px+f*.9, py+b*.33, .3, 1), (px+f*.98, py+b*.355, .52, 1), (px+f*1.06, py+b*.38, .76, 1)], bleu, .022)
boite('Fond', (px, py, .06), (.8, .58, .05), bleu, .02)
boite('Lait', (px-.27, py, .72), (.3, .3, .75), blanc, .04, (0, .1, 0)); boite('BandeLait', (px-.27, py, .74), (.31, .31, .2), vert, .03, (0, .1, 0))
boule('Orange', (px+.12, py-.12, .72), .19, mat('Agrume', (1, .35, .01), .5)); boule('Orange2', (px+.34, py+.05, .74), .19, rouge)
def pomme(l, r, M): boule('Pomme', l, r, M, (1, 1, .92)); cyl('Tige', (l[0], l[1], l[2]+r), .018, .12, brun, 0); boule('Feuille', (l[0]+.07, l[1], l[2]+r+.04), .07, vert, (1, .5, .3), (0, -.4, 0))
pomme((px+.28, py, 1.5), .2, rouge); boule('Pain', (px-.1, py, 1.32), .13, mat('Pain', (.8, .36, .08), .7), (1, 1, 3), (0, .9, 0))
boite('Boite', (px+.12, py, 2.15), (.36, .2, .46), mat('Violet', (.4, .06, .65), .35, coat=.5), .03, (.2, .35, .3)); pomme((px+.42, py, 2.62), .15, vert)
# titre
for M, y, g, e in ((nuit, .06, .05, .06), (mat('TitreO', (1, .27, .01), .35, coat=.5, e=.15), -.06, 0, .06)):
    texte('Montant', '+27 €', (0, y-.4, 4.42), 1.3, M, POLICE, e, .03, gras=g)
for M, y, g in ((nuit, .05, .035), (mat('BlancT', (.92, .92, .92), .7), -.05, 0)): texte('Accroche', '3 clics. 0 réflexion.', (0, y-.4, 5.18), .43, M, POLICE, .03, .006, gras=g)
ciel((1, .9, .75), .55); lampe('Cle', (-4, -7, 7), (0, 0, 1.8), 3, 750, (1, .95, .87)); lampe('Appoint', (5, -6, 3), (0, 0, 1.6), 4, 220, (1, .85, .7)); lampe('Contre', (3, 3.5, 6), (0, 0, 2.4), 2, 500)
camera((.08, -12.5, 2.9), (.08, 0, 2.72), 56)
rendre(D, 'image_cle')
