#!/usr/bin/env python3
"""Adds to unit_data.json (after export_data.py and draw_symbols.py) what the Symbols and Shields views need: the symbols (symbols.json), the
researched and cut pieces (motifs.json), the layouts of the symbols (layouts.json), and the outline and boss of every shield seen face-on.

1. Outline: the shield's outer side seen face-on, stood upright (a long shield's long axis up) and made mirror-even, 100 high.
2. Boss: a round bump on the mesh near the middle (a bump against the shield's smooth curve, least squares) that falls off on every side; a bump all
   over is the bowl of the shield and a long one its rib, not a boss.
3. Homes: the cultures of the shield and the factions of its units (unit_factions.json).

Usage: add_shields.py     (needs shapely, numpy, opencv)
"""
import base64, io, json, math, os
import numpy as np
from PIL import Image
from shapely import affinity, orient_polygons
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
import alike
HERE = os.path.dirname(os.path.abspath(__file__)); SYM = os.path.join(HERE, '..', 'source', 'symbols')
H = 100

def shield(o):
    f = np.array([v for v in o['face'] if v is not None], float).reshape(-1, 3, 2) * [H, -H]
    g = unary_union([Polygon(t).buffer(.05) for t in f if Polygon(t).area > 1e-6]).buffer(1.5).buffer(-1.5)
    if g.geom_type != 'Polygon': g = max(g.geoms, key=lambda p: p.area)
    g = Polygon(g.exterior)
    E = np.array(g.exterior.segmentize(.5).coords); E = E - E.mean(0); w, v = np.linalg.eigh(E.T @ E); a = 0      # principal axes of the edge
    if w[1] > 1.1 ** 2 * w[0]:                                               # a long shield: its long axis upright
        a = (math.degrees(math.atan2(v[1, 1], v[0, 1])) - 90) % 180; a = a - 180 if a > 90 else a
    g = affinity.rotate(g, -a, origin=(0, 0))
    P = np.array(o['points']).reshape(-1, 3); ax, up, n = np.array(o['look']).reshape(3, 3)
    q, h = np.stack([P @ ax, P @ up], 1), P @ n
    lo, hi = q.min(0), q.max(0); s = hi[1] - lo[1]; q = (q - (lo + hi) / 2) / s; h = (h - np.median(h)) / s
    A = np.stack([np.ones(len(q)), q[:, 0], q[:, 1], q[:, 0] ** 2, q[:, 1] ** 2, q[:, 0] * q[:, 1]], 1)
    bump = q[(h - A @ np.linalg.lstsq(A, h, rcond=None)[0]) > .035]
    x0, y0, x1, y1 = g.bounds; cx = (x0 + x1) / 2
    g = g.intersection(affinity.scale(g, -1, 1, origin=(cx, 0)))                                     # mirror-even
    if g.geom_type != 'Polygon': g = max(g.geoms, key=lambda p: p.area)
    x0, y0, x1, y1 = g.bounds; m = ((x0 + x1) / 2, (y0 + y1) / 2); k = H / (y1 - y0)
    g = orient_polygons(affinity.scale(affinity.translate(g, -m[0], -m[1]), k, k, origin=(0, 0)).simplify(.2))
    boss = None
    r = np.hypot(*q.T); round_ = r.min() < .05 and h[r < .05].max() - h[(r > .11) & (r < .26)].max(initial=-1) > .025      # it falls off on every side: a rib or the bowl of the shield does not
    if len(bump) >= 3 and np.abs(bump).max() < .25 and round_:
        c = bump.mean(0); y = affinity.rotate(Point(c[0] * H, -c[1] * H), -a, origin=(0, 0)).y
        half = (bump.max(0) - bump.min(0)) / 2; boss = [0, round((y - m[1]) * k, 1), round(max(6., half.min() * H * 1.2 * k), 1)]      # as wide as the bump is across: a rib up and down from it is no boss
    return g, boss

data = json.load(open(os.path.join(HERE, 'unit_data.json'), encoding='utf-8'))
factions = json.load(open(os.path.join(HERE, 'unit_factions.json'), encoding='utf-8'))
data['shields'] = []
for o in data['objects']:
    if o['slot'] != 'shield' or 'face' not in o: continue
    g, boss = shield(o)
    homes = sorted({*o['cultures'], *(f for u in o['units'].split(', ') for f in factions.get(u, []))})
    data['shields'].append(dict(name=o['name'], homes=homes, outline=np.round(np.array(g.exterior.coords)[:-1], 1).ravel().tolist(), boss=boss))
data['motifs'] = json.load(open(os.path.join(SYM, 'motifs.json'), encoding='utf-8'))
data['layouts'] = json.load(open(os.path.join(SYM, 'layouts.json'), encoding='utf-8'))
data['symbols'] = json.load(open(os.path.join(SYM, 'symbols.json'), encoding='utf-8'))          # the symbols as drawn now, and their names before
for t in data['symbols']:                                                                         # the mod's own picture of a shield, small, for its tooltip
    if t.get('original'):
        im = Image.open(os.path.join(HERE, '..', 'tools', 'symbols', 'originals', t['original'])).convert('RGB'); im.thumbnail((200, 200)); f = io.BytesIO(); im.save(f, 'WEBP', quality=62); t['original'] = base64.b64encode(f.getvalue()).decode()
data['renamed'] = json.load(open(os.path.join(HERE, 'renamed.json'), encoding='utf-8'))
data['alikeKeys'], data['alike'] = alike.pairs(data['motifs'], data['symbols'])                    # near twins, for the Cut view
json.dump(data, open(os.path.join(HERE, 'unit_data.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(data['shields']), 'shields', len(data['motifs']), 'pieces', len(data['layouts']), 'layouts', len(data['alike']), 'pairs of near twins')
