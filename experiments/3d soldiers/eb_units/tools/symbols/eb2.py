"""The shields of Europa Barbarorum 2 as symbols (eb2_shields.json, written by tools/eb2_shields/9_draw.py): drawn by hand over the mod's own 2048-pixel paint, one colour, the shield
100 high with its middle at 0,0 (outlines in hundredths); free = its symbols and fields without the borders and lines; half = half the shield's width; each with its factions and cultures, its units and its tags (the words of shield_tags.txt)."""
import json, os
import numpy as np
from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union
from pen import G

SHIELDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'eb2_shields.json'), encoding='utf-8'))
def shape(rings):
    """Even-odd: an outline inside another is a hole."""
    g = Polygon()
    for p in sorted((Polygon(np.array(r) / 100).buffer(0) for r in rings), key=lambda p: -p.area): g = g.symmetric_difference(p)
    return G(g)
ROOM, CRUMB = .85, .002                                                             # a figure on a disc reaches at most this share of its radius; light bits under this share of the disc are paint, not drawing
polys = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]
def centred_discs(g):
    """A sign left open in a dark disc inside the shield (standard technique: bounding-box centring) stands in the disc's middle, its top and bottom
    and its sides as far from the rim; a figure reaching further than ROOM of the radius is made smaller to ROOM; crumbs of paint are left out."""
    P = [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and not p.is_empty]; discs = []
    for p in P:
        D = p.convex_hull; r = (D.area / np.pi) ** .5; c = D.centroid; far = np.hypot(*(np.array(D.exterior.coords) - [c.x, c.y]).T).max()      # the disc is its hull: a figure may break through its rim
        if r < 45 and p.area > .45 * D.area and D.area > .9 * np.pi * far ** 2 and D.difference(p).area > .02 * D.area and D.exterior.intersection(p.buffer(.4)).length > .85 * D.exterior.length: discs.append((p, D, r, c))      # its rim whole but where the figure breaks through
    if not discs: return G(g)
    taken = {id(p) for p, *_ in discs}; out = []
    for p, D, r, c in discs:
        inside = [q for q in P if id(q) not in taken and D.contains(q.representative_point())]; taken.update(map(id, inside))
        fig = unary_union([q for q in polys(D.difference(p)) if q.area > CRUMB * D.area]); isl = inside
        if fig.is_empty: out.append(D); continue
        x0, y0, x1, y1 = fig.bounds; mx, my = (x0 + x1) / 2, (y0 + y1) / 2; far = max(np.hypot(*(np.array(q.exterior.coords) - [mx, my]).T).max() for q in getattr(fig, 'geoms', [fig])); k = min(1, ROOM * r / far)
        put = lambda q: affinity.translate(affinity.scale(affinity.translate(q, -mx, -my), k, k, origin=(0, 0)), c.x, c.y)
        out += [D.difference(put(fig)), *map(put, isl)]
    return G(unary_union(out + [q for q in P if id(q) not in taken]))
OTHERS = {'Aedui', 'Baktria', 'Bosporos', 'Numidia'}                                  # no work on the shields of the other factions
for s in SHIELDS: fix = (lambda g: G(g)) if OTHERS & set(s['homes']) else centred_discs; s['shape'], s['free'] = fix(shape(s.pop('rings')).g), fix(shape(s.pop('free')).g); s['tags'] = [p.split() for p in s['tags'].split(';')]
D = {s['name']: s['shape'] for s in SHIELDS}
