import os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, "../../../blender"))
from mora import *
S = neuf()
# 4 carnets 11 x 11 cm avec leurs vraies couvertures, et des stickers génériques qui s'en échappent
decor(); lumieres(); C = lambda n: os.path.join(D, 'couvertures', n+'.jpg')
carnet(C('electronic-memory'), (-.82, .25, 1.08), (.16, -.1, .3), 1.6); carnet(C('snack-collection'), (.82, .0, .98), (.14, .09, -.3), 1.6)
carnet(C('delicious-food'), (-.8, -.25, -.8), (-.12, .08, .28), 1.6); carnet(C('pet-paradise'), (.82, -.45, -.9), (-.14, -.08, -.28), 1.6)
noir = (.03, .02, .04); blanc = (.95, .93, .9)
sticker(etoile(), (.98, .62, .03), (0, -1.1, 2.35), .23, (0, .25, .3), ((rond(-.24, .06, .08), noir), (rond(.24, .06, .08), noir)))
sticker(coeur(), (.95, .1, .3), (1.38, -1.0, .05), .17, (0, .3, -.35))
sticker(rect(0, 0, 2, 1.3, .18), (.95, .3, .04), (-1.32, -1.0, .14), .2, (0, -.25, .3), ((rect(0, .1, 1.5, .6, .1), blanc), (rond(-.4, .1, .2), noir), (rond(.4, .1, .2), noir)))
sticker([(.0, .95), (.3, .8), (.95, -.45), (.85, -.75), (.6, -.85), (-.6, -.85), (-.85, -.75), (-.95, -.45), (-.3, .8)], blanc, (-.75, -1.15, -2.2), .28, (0, .2, .2), ((rect(0, -.55, .75, .62, .05), (.02, .07, .03)), (rond(-.28, .12, .08), noir), (rond(.28, .12, .08), noir)))
sticker(rond(0, 0, 1), (.45, .28, .85), (.8, -1.15, -2.2), .25, (0, -.2, -.2), ((rond(0, -.25, .42, .34), blanc), (rond(-.52, .15, .17), blanc), (rond(-.19, .42, .17), blanc), (rond(.19, .42, .17), blanc), (rond(.52, .15, .17), blanc)))
bulles((((-1.45, .8, 2.65), .36), ((1.3, .9, 2.6), .42), ((.05, -.6, .08), .15), ((-.1, .5, -2.65), .3), ((1.6, .3, -2.4), .2), ((-1.6, .2, -2.3), .17)))
camera((0, -10.5, .4), (0, 0, .08), 50, (0, -.4, .1), 1.2)
rendre(D, 'image_cle', 56, 100)
