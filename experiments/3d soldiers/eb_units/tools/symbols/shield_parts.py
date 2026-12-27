"""Cuts each full shield ("whole" in symbols.txt) into its border, main symbol and decorations, from its own vectors, nothing redrawn.

1. Border: seen in the shield's own oval (its outline made a circle), the rings of ink from the edge inward, up to a wide gap;
   kept only if it goes round all four quarters and is more than plain rings.
2. The rest falls into pieces (ink closer than 1.2 apart is one piece); fields of a split shield (big pieces along the edge), the boss
   and its plate (a square piece in the middle), plain discs, plain rings and frames, ribs (thin bars top to bottom), lines, chequers, bands
   (pieces across the whole width), long bars and plain bars are left out.
3. Pieces that are copies of each other (turned or mirrored) count once; copies turned round the middle that reach it make one
   sign together (rays of a star). The biggest is the main symbol, the next two are decorations; where each copy lies is kept as the
   shield's layout, the example the shield maker (shield_examples.py) composes after.
"""
import math
import numpy as np
from shapely import affinity
from shapely.geometry import Point, LineString
from shapely.ops import unary_union

def polys(g): return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 1e-5]

def oval(r, k=1, n=180):
    t = np.linspace(0, 2 * math.pi, n + 1); return LineString(np.stack([np.cos(t) * r * k, np.sin(t) * r], 1))

def coverage(g, r): c = oval(r); return g.intersection(c).length / c.length

def quarters(g):
    """How much of each quarter turn the ink reaches, seen from the middle."""
    rings = [np.array(p.exterior.segmentize(.02).coords) for p in polys(g)]
    if not rings: return 0
    a = np.concatenate([np.degrees(np.arctan2(r[:, 1], r[:, 0])) % 360 for r in rings])
    bins = set((a // 10).astype(int)); return min(len([b for b in bins if q * 9 <= b < q * 9 + 9]) / 9 for q in range(4))

def border(n):
    """The border of the shield seen as a circle of radius 1 (n), and the radius inside it: rings of ink from the edge inward, each
    starting within .2 of the last one's end."""
    end, inside = None, False
    for r in np.arange(1.0, .45, -.01):
        c = coverage(n, r)
        if c > .5:
            if end is not None and end - r > .2: break
            inside = True
        elif inside and c < .2: end, inside = r, False
    if end is None: return None, 1.0
    b = n.difference(Point(0, 0).buffer(end, 128))
    if b.is_empty or quarters(b) < .6: return None, 1.0
    plain = all(round_ring(p) for p in polys(b))
    return (None if plain else b), end

def round_ring(p):
    """A plain ring: one hole, both edges true circles round the middle."""
    if len(p.interiors) != 1: return False
    return all(LineString(r).hausdorff_distance(oval(np.hypot(*np.array(r.coords).T).mean())) < .01 for r in (p.exterior, p.interiors[0]))

def same(a, b):
    """Copies of each other: equal size and, turned or mirrored, lying on each other. Returns how ('turned' or 'mirrored') or None."""
    if abs(a.area - b.area) > .2 * max(a.area, b.area): return None
    A = affinity.translate(a, -a.centroid.x, -a.centroid.y); B0 = affinity.translate(b, -b.centroid.x, -b.centroid.y)
    for how, B in (('same', B0), ('mirrored', affinity.scale(B0, -1, 1, origin=(0, 0))), ('mirrored', affinity.scale(B0, 1, -1, origin=(0, 0))),
                   *[('turned', affinity.rotate(B0, t, origin=(0, 0))) for t in range(15, 360, 15)]):
        if A.intersection(B).area > .6 * A.union(B).area: return how
    return None

def parts(g):
    """One full shield taken apart, in its own size: 'border' (a ring of radius 50, or None), 'main', 'decorations' (shapes), and how
    they lie, seen in the shield's oval made a circle of radius 1: 'aspect' (width / height), 'rim' (plain rings at the edge),
    'split' (None, 'halves', 'upper', 'lower', 'quarters'), 'slots' (one per copy: which piece 0 = main, 1, 2 = decorations; its
    middle cx, cy and size w, h; 'mirrored' or 'turned' against the first copy)."""
    x0, y0, x1, y1 = g.bounds; hw, hh = max(-x0, x1, 1), max(-y0, y1, 50)
    b, cut = border(affinity.scale(g, 1 / hw, 1 / hh, origin=(0, 0)))
    if cut == 1: hw = hh                                                                       # no rim: the design does not show the shield's width
    n = affinity.scale(g, 1 / hw, 1 / hh, origin=(0, 0)); back = lambda s: affinity.scale(s, hw, hh, origin=(0, 0))
    rest = n.intersection(Point(0, 0).buffer(cut - .005, 128)) if cut < 1 else n
    pieces, fields = [], []
    for c in polys(unary_union([p.buffer(.012) for p in polys(rest)])):
        m = unary_union([p for p in polys(rest) if c.contains(p.representative_point())])
        if m.is_empty: continue
        bx = m.bounds; w, h = bx[2] - bx[0], bx[3] - bx[1]
        if m.area > .15 * math.pi and m.area > .8 * m.convex_hull.area and m.buffer(.03).intersection(oval(cut)).length > .1 * oval(cut).length: fields.append(m); continue      # a field of a split shield
        if Point(m.centroid).distance(Point(0, 0)) < .1 and m.area < .2 and m.area > .88 * m.minimum_rotated_rectangle.area: continue      # the boss plate
        if 4 * math.pi * m.area / m.length ** 2 > .85: continue                                # a plain disc: the boss or a pellet
        if len(polys(m)) == 1 and (round_ring(affinity.translate(m, -m.centroid.x, -m.centroid.y)) or len(polys(m)[0].interiors) == 1 and m.area < .3 * m.convex_hull.area): continue      # a plain ring or frame
        if h > 1.2 and w < .1: continue                                                        # a rib
        if min(w, h) < .05: continue                                                           # a line
        if len(polys(m)) >= 6 and sum(q.area > .9 * q.minimum_rotated_rectangle.area for q in polys(m)) > .7 * len(polys(m)): continue      # chequer
        r = np.array(m.minimum_rotated_rectangle.exterior.coords); side = sorted(np.hypot(*np.diff(r[:3], axis=0).T))
        if w > 1.5 and h < .5 or side[1] > 3.5 * side[0]: continue                             # a band or bar
        if len(polys(m)) <= 3 and all(q.area > .9 * q.minimum_rotated_rectangle.area for q in polys(m)): continue      # plain bars
        pieces.append(m)
    groups = []
    for m in sorted(pieces, key=lambda m: -m.area):
        for gr in groups:
            how = same(gr[0], m)
            if how: gr[1].append((m, how)); break
        else: groups.append([m, [(m, 'same')]])
    signs = []
    for one, copies in groups:
        hows = {h for _, h in copies}
        if len(copies) >= 3 and 'turned' in hows and min(Point(0, 0).distance(c) for c, _ in copies) < .25: u = unary_union([c for c, _ in copies]); signs.append((u, [(u, 'same')]))
        else: signs.append((one, copies))
    signs = sorted([s for s in signs if s[0].area > .002 * math.pi], key=lambda s: -s[0].area)[:3]
    slots = []
    for i, (one, copies) in enumerate(signs):
        for c, how in copies:
            bx = c.bounds; slots.append(dict(piece=i, cx=(bx[0] + bx[2]) / 2, cy=(bx[1] + bx[3]) / 2, w=bx[2] - bx[0], h=bx[3] - bx[1], how=how))
    split = None
    if fields:
        f = unary_union(fields); c = f.centroid; fb = f.bounds
        if len(fields) >= 2 and fb[0] < -.3 and fb[2] > .3 and fb[1] < -.3 and fb[3] > .3: split = 'quarters'
        elif fb[0] > -.2 or fb[2] < .2: split = 'halves'
        elif fb[1] > -.2: split = 'lower'
        elif fb[3] < .2: split = 'upper'
    return dict(border=affinity.scale(b, 50, 50, origin=(0, 0)) if b is not None else None, main=back(signs[0][0]) if signs else None,
                decorations=[back(s[0]) for s in signs[1:3]], aspect=hw / hh, rim=cut < 1 and b is None, split=split, slots=slots)
