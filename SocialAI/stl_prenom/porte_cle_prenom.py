#!/usr/bin/env python3
"""Porte-clés prénom Mora Shoppp (même modèle que les vidéos « Ton prénom en 3D »).
Plaque arrondie + trou d'anneau à gauche + prénom en relief, motif étoile en option.
Usage : python porte_cle_prenom.py PRENOM [--etoile] [--out dossier]
Sorties (mêmes coordonnées, à importer ensemble dans Bambu Studio = 1 objet à 2 couleurs) :
  <PRENOM>_plaque.stl  <PRENOM>_lettres.stl  et  <PRENOM>_complet.stl (une seule pièce, 1 couleur)."""
import argparse, os, numpy as np, trimesh
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import affinity
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
# Dimensions en mm (proportions des vidéos : plaque 3,5 x 1,18 ; épaisseurs 0,16 / 0,15)
H = 20.0        # hauteur de la plaque
BASE = 3.0      # épaisseur de la plaque
RELIEF = 2.0    # hauteur des lettres au-dessus de la plaque
TXT_H = 11.0    # hauteur des majuscules
HOLE_D = 4.5    # diamètre du trou d'anneau
HOLE_ZONE = 12.5  # espace réservé au trou à gauche
MARGIN = 3.5    # marge à droite du texte
RADIUS = 7.0    # rayon des coins
MIN_W = 40.0; MAX_W = 110.0  # au-delà, le texte est réduit pour rester < 11 cm

def glyph_polys(text):
    f = TTFont(FONT); gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f["head"].unitsPerEm
    hmtx = f["hmtx"]; x = 0; polys = []
    for ch in text:
        g = cmap.get(ord(ch))
        if g is None: raise SystemExit(f"caractère non disponible : {ch!r}")
        pen = DecomposingRecordingPen(gs); gs[g].draw(pen)
        rings, cur = [], []
        for op, pts in pen.value:
            if op == "moveTo": cur = [pts[0]]
            elif op == "lineTo": cur.append(pts[0])
            elif op == "qCurveTo":
                p0 = cur[-1]; pts = list(pts)
                # décompose la suite de points de contrôle (TrueType)
                ctrl = pts[:-1]; end = pts[-1]
                segs = []
                for i, c in enumerate(ctrl):
                    nxt = end if i == len(ctrl) - 1 else ((c[0] + ctrl[i+1][0]) / 2, (c[1] + ctrl[i+1][1]) / 2)
                    segs.append((c, nxt))
                for c, e in segs:
                    for t in np.linspace(0, 1, 9)[1:]:
                        cur.append(((1-t)**2*p0[0] + 2*(1-t)*t*c[0] + t*t*e[0], (1-t)**2*p0[1] + 2*(1-t)*t*c[1] + t*t*e[1]))
                    p0 = e
            elif op in ("closePath", "endPath"):
                if len(cur) > 2: rings.append(Polygon(cur).buffer(0))
                cur = []
        # remplissage pair-impair (contours et trous des lettres)
        shape = None
        for r in sorted(rings, key=lambda p: -p.area):
            shape = r if shape is None else (shape.difference(r) if shape.contains(r) else shape.union(r))
        if shape is not None: polys.append(affinity.translate(shape, x, 0))
        x += hmtx[g][0]
    geo = unary_union(polys)
    return affinity.scale(geo, 1 / upm, 1 / upm, origin=(0, 0)), (gs[cmap[ord("H")]].__class__ and _caph(gs, cmap)) / upm

def _caph(gs, cmap):
    from fontTools.pens.boundsPen import BoundsPen
    bp = BoundsPen(gs); gs[cmap[ord("H")]].draw(bp); return bp.bounds[3]

def star(cx, cy, r):
    pts = [(cx + (r if i % 2 == 0 else r * 0.45) * np.sin(i * np.pi / 5), cy + (r if i % 2 == 0 else r * 0.45) * np.cos(i * np.pi / 5)) for i in range(10)]
    return Polygon(pts)

def build(name, etoile=False):
    txt, cap = glyph_polys(name)
    s = TXT_H / cap; txt = affinity.scale(txt, s, s, origin=(0, 0))
    minx, miny, maxx, maxy = txt.bounds
    extra = (TXT_H * 0.9 + 2.0) if etoile else 0
    w = HOLE_ZONE + (maxx - minx) + extra + MARGIN
    if w > MAX_W:  # prénom très long : on réduit le texte
        k = (MAX_W - HOLE_ZONE - MARGIN) / ((maxx - minx) + extra)
        txt = affinity.scale(txt, k, k, origin=(0, 0)); extra *= k
        minx, miny, maxx, maxy = txt.bounds; w = MAX_W
    w = max(w, MIN_W)
    plate = box(0, 0, w, H).buffer(-RADIUS).buffer(RADIUS, resolution=24)
    plate = plate.difference(Point(HOLE_ZONE / 2 + 0.3, H / 2).buffer(HOLE_D / 2, resolution=32))
    zone_w = w - HOLE_ZONE - MARGIN
    tw = (maxx - minx) + extra
    dx = HOLE_ZONE + (zone_w - tw) / 2 - minx
    if maxy - miny > H - 3:  # accents / jambages : on réduit pour tenir dans la hauteur
        k = (H - 3) / (maxy - miny); txt = affinity.scale(txt, k, k, origin=(0, 0)); minx, miny, maxx, maxy = txt.bounds
        tw = (maxx - minx) + extra; dx = HOLE_ZONE + (zone_w - tw) / 2 - minx
    dy = H / 2 - (maxy + miny) / 2
    txt = affinity.translate(txt, dx, dy)
    if etoile:
        tb = txt.bounds; r = (extra - 2.0) / 2
        txt = unary_union([txt, star(tb[2] + 2.0 + r, H / 2, r)])
    txt = txt.intersection(plate.buffer(-0.8))  # rien ne dépasse de la plaque
    pm = trimesh.creation.extrude_polygon(plate, BASE)
    parts = [trimesh.creation.extrude_polygon(p, RELIEF + 0.2) for p in getattr(txt, "geoms", [txt])]
    lm = trimesh.util.concatenate(parts); lm.apply_translation([0, 0, BASE - 0.2])  # 0,2 mm d'ancrage dans la plaque
    full = trimesh.boolean.union([pm, lm], engine="manifold")
    return pm, lm, full, w

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("prenom"); ap.add_argument("--etoile", action="store_true"); ap.add_argument("--out", default=".")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    base = a.prenom + ("_etoile" if a.etoile else "")
    pm, lm, full, w = build(a.prenom, a.etoile)
    pm.export(f"{a.out}/{base}_plaque.stl"); lm.export(f"{a.out}/{base}_lettres.stl"); full.export(f"{a.out}/{base}_complet.stl")
    print(f"{base}: {w:.1f} x {H:.0f} x {BASE + RELIEF:.0f} mm, étanche={full.is_watertight}")
