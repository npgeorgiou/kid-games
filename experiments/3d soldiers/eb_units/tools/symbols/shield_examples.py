"""Example shields for every faction and culture, put together from its 5 main symbols, 5 borders and 5 decorations (motifs.py)
by the layouts of its own full shields (shield_rules.py).

1. Shield: its outline seen face-on, stood upright and made mirror-even, and its boss, from the unit maker's shields
   (unit_data.json); the boss is a round bump on the mesh near the middle (a bump against the shield's smooth curve, least squares).
2. Composition: a layout picked by how often it appears on the home's full shields, with sizes drawn at random inside each
   layout's range: a border unrolled from its ring and laid along the shield's own edge (at the rim, inset, round the middle, or
   straight across as bands); main symbols and decorations placed by the layout; a sign laid round its middle sits on the boss with
   its middle stretched or shrunk to the boss (radial warp); a split field only where the home's full shields are split, its
   decorations each inside one part in the other colour.
3. Level: how elaborate it is = length of all painted edges as seen from afar / length of the shield's edge, +2 for a split
   field; the thirds of all compositions are levels 1, 2, 3. A unit of level 1 carries level 1 only, level 2: 60% level 2 and
   40% level 1, level 3: 60% level 3, 30% level 2, 10% level 1.

Usage: shield_examples.py ../../unit_maker/unit_data.json "../../../shield_examples.html"
"""
import json, math, os, random, re, sys
import numpy as np
from shapely import affinity, orient_polygons, transform as transform_xy
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import unary_union
import motifs
from shield_rules import R as RULES

HERE = os.path.dirname(os.path.abspath(__file__))
BANNERS = json.loads(re.search(r"const BANNERS = (\{.*?\});", open(os.path.join(HERE, '../../unit_maker/template.html'), encoding='utf-8').read()).group(1).replace("'", '"'))
MIX = {1: {1: 1}, 2: {2: .6, 1: .4}, 3: {3: .6, 2: .3, 1: .1}}
SHOWN = 8              # shields per unit level row
TRIED = 70             # compositions tried per shield
H = 100                # shield height in drawing units
METAL = '#9a9488'

# ---------------- SECTION: SHIELDS -- outline and boss of each shield seen face-on, upright and mirror-even
def shields(path):
    out = []
    for o in json.load(open(path, encoding='utf-8'))['objects']:
        if o['slot'] != 'shield' or 'face' not in o: continue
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
        if len(bump) >= 3 and np.abs(bump).max() < .25:              # a bump all over is the bowl of a round shield, not a boss
            c = bump.mean(0); y = affinity.rotate(Point(c[0] * H, -c[1] * H), -a, origin=(0, 0)).y
            boss = (0., (y - m[1]) * k, max(6., np.abs(bump - c).max() * H * 1.2 * k))
        w = (g.bounds[2] - g.bounds[0]) / H
        out.append(dict(name=o['name'], units=o['units'], cultures=o['cultures'], wide=w, outline=g, boss=boss))
    return out

def homes_of(shield, factions):
    return {*shield['cultures'], *(f for u in shield['units'].split(', ') for f in factions.get(u, []))}

def distinct(L):
    """One shield per look: round, oval or long, with or without a boss."""
    seen, out = set(), []
    for s in sorted(L, key=lambda s: -s['outline'].area):
        k = (round(s['wide'] * 5), s['boss'] is not None)
        if k not in seen: seen.add(k); out.append(s)
    return out

# ---------------- SECTION: BORDERS -- a border ring unrolled into a strip and laid along any edge or straight across
STRIPS = {}
def strip(home, name):
    """The border's ring unrolled: x along the ring (0 = top, going round), y outward from its inner edge; and its length and depth."""
    if (home, name) not in STRIPS:
        g = motifs.M[(home, 'border', name)][1].g; d = np.hypot(*np.array([c for p in getattr(g, 'geoms', [g]) for r in (p.exterior, *p.interiors) for c in r.coords]).T)
        r0, r1 = d.min(), d.max(); L = 2 * math.pi * (r0 + r1) / 2; parts = []
        for side in (box(0, -200, 200, 200), box(-200, -200, 0, 200)):          # each half alone, so no piece crosses the seam
            half = g.intersection(side).segmentize(.8)
            def f(c, right=side.bounds[0] == 0):
                x = np.abs(c[:, 0]) if right else -np.abs(c[:, 0])     # the cut line belongs to both halves: top is 0 on the right, a full turn on the left
                t = np.arctan2(x, -c[:, 1]); t = t if right else np.where(t <= 1e-9, t + 2 * math.pi, t)
                return np.stack([t / (2 * math.pi) * L, np.hypot(c[:, 0], c[:, 1]) - r0], 1)
            parts.append(transform_xy(half, f).buffer(0))
        STRIPS[(home, name)] = (unary_union(parts).buffer(0), L, r1 - r0)
    return STRIPS[(home, name)]

def lay_along(s, L, path, k):
    """The strip laid along a closed path (counter-clockwise, starting at its top), y outward from the path, depth times k."""
    n = max(400, int(path.length * 4)); P = np.array([path.interpolate(v).coords[0] for v in np.linspace(0, path.length, n + 1)]); S = np.linspace(0, path.length, n + 1)
    T = np.roll(P, -2, 0) - P; T[-2:] = T[:2]; T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N = np.stack([T[:, 1], -T[:, 0]], 1)
    def f(c):
        v = (c[:, 0] / L) % 1 * path.length; y = c[:, 1] * k
        return np.stack([np.interp(v, S, P[:, 0]) + np.interp(v, S, N[:, 0]) * y, np.interp(v, S, P[:, 1]) + np.interp(v, S, N[:, 1]) * y], 1)
    return transform_xy(s.segmentize(1), f).buffer(0)

def top_ccw(poly):
    c = list(orient_polygons(Polygon(poly.exterior)).exterior.coords)[:-1]
    i = min(range(len(c)), key=lambda j: (round(c[j][1], 1), abs(c[j][0]))); return LineString(c[i:] + c[:i + 1])

def border(home, name, out, mode, k, centre, radius):
    """The border's shape and the field left inside it."""
    s, L, t = strip(home, name); t *= k
    if mode == 'inner':
        path = top_ccw(Point(centre).buffer(radius, 64)); return lay_along(s, L, path, k), out.buffer(-3)
    gap = .8 if mode == 'rim' else 3.5 + 2 * k
    inner = out.buffer(-(gap + t), join_style=1)
    g = lay_along(s, L, top_ccw(inner), k)
    if mode == 'inset': g = g.union(out.buffer(-.4).difference(out.buffer(-1.4)))
    return g, inner.buffer(-2.5, join_style=1)

def bands(home, name, out, field, k, y):
    s, L, t = strip(home, name); x0, _, x1, _ = out.bounds; w = x1 - x0
    s = affinity.scale(s, w / min(L, w * 3) * 3 if L < w else 1, k, origin=(0, 0))
    g = unary_union([affinity.translate(s, x0, yy - t * k / 2) for yy in (-y, y)])
    return g.intersection(field)

# ---------------- SECTION: PIECES -- placing symbols, and the radial warp onto a boss
def place(g, c, size, mirror=False, flip=False):
    b = g.bounds; k = size / max(b[2] - b[0], b[3] - b[1])
    g = affinity.scale(affinity.translate(g, -(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2), -k if mirror else k, -k if flip else k, origin=(0, 0))
    return affinity.translate(g, *c)

def even(g):
    """Mirror-even left to right (a crescent, a wreath, a tool): the lower copy of a pair above and below is turned over; a figure stays upright."""
    m = affinity.scale(g, -1, 1); return g.intersection(m).area > .7 * g.union(m).area

def radial(g):
    """A sign laid round its middle: it matches itself turned by a fifth, sixth, quarter or eighth of a turn."""
    b = g.bounds; c = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
    return max(g.intersection(t).area / g.union(t).area for t in (affinity.rotate(g, 360 / n, origin=c) for n in (4, 5, 6, 8))) > .6

def middle(g):
    """Radius of the sign's round middle: its filled hub or its empty hole."""
    b = g.bounds; c = Point((b[0] + b[2]) / 2, (b[1] + b[3]) / 2); size = max(b[2] - b[0], b[3] - b[1]); found = None
    fill = lambda r: g.intersection(c.buffer(r, 32)).area / c.buffer(r, 32).area
    empty = fill(.03 * size) < .1
    for r in np.linspace(.03, .35, 17) * size:
        if (fill(r) < .1) if empty else (fill(r) > .85): found = r
    return found or .1 * size

def on_boss(g, boss, outer):
    """The sign centred on the boss, its middle stretched or shrunk to the boss and its rim at radius outer (radial warp)."""
    b = g.bounds; g = affinity.translate(g, -(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2); rc = middle(g)
    r0 = max(np.hypot(*np.array(p.exterior.coords).T).max() for p in getattr(g, 'geoms', [g])); rb = boss[2]
    if outer <= rb * 1.3: return None
    def f(c):
        r = np.hypot(c[:, 0], c[:, 1]) + 1e-9; q = np.where(r < rc, rb * r / rc, rb + (r - rc) * (outer - rb) / max(r0 - rc, 1e-6))
        return np.stack([c[:, 0] / r * q + boss[0], c[:, 1] / r * q + boss[1]], 1)
    return transform_xy(g.segmentize(1), f).buffer(0)

# ---------------- SECTION: COMPOSE -- one composition by the home's layouts
def pick(rnd, weights): return rnd.choices(list(weights), list(weights.values()))[0]

def compose(home, sh, rnd):
    rule = RULES[home]; P = {r: [n for (h, row, n) in motifs.M if h == home and row == r] for r in ('theme', 'border', 'decoration')}
    shape = lambda row, n: motifs.M[(home, row, n)][1].g
    out = sh['outline']; boss = sh['boss']; C = (boss[0], boss[1]) if boss else (0., 0.); rb = boss[2] if boss else 0
    layout = pick(rnd, rule['layouts']); split = rnd.choice(rule['splits']) if rule['splits'] and rnd.random() < .4 else None
    frame, counter, alone, metal, parts = [], [], [], [], [layout]    # frame: border, rib, bands; counter: changes colour across a split; alone: one colour, against the part it sits in
    field = out.buffer(-3, join_style=1)
    fb = field.bounds; S = min(fb[2] - fb[0], fb[3] - fb[1])
    if rule['modes'] and layout != 'bands' and rnd.random() < rule['border']:
        name, mode, k = rnd.choice(P['border']), rnd.choice(rule['modes']), rnd.uniform(.7, 1.4)
        mode = mode if mode != 'inner' or layout in ('centre', 'big-decoration', 'pair') else 'rim'; rr = S * rnd.uniform(.36, .44)
        g, field = border(home, name, out, mode, k, C, rr)
        frame.append(g); parts.append(f'{name} ({mode})')
        if mode == 'inner': field = field.intersection(Point(C).buffer(rr - 2))
    fb = field.bounds; fw, fh = fb[2] - fb[0], fb[3] - fb[1]; S = min(math.sqrt(fw * fh) * .85, fw)      # size of the free field
    main = rnd.choice(P['theme']); deco = rnd.choice(P['decoration']); parts += [main, deco]
    M, D = shape('theme', main), shape('decoration', deco)
    ds = S * rnd.uniform(.14, .26)                                      # decoration size
    def decos(points, size=None, mirror_low=False):
        return [place(D, p, size or ds, flip=mirror_low and p[1] > C[1]) for p in points]
    diag = lambda dx, dy: [(C[0] - dx, C[1] - dy), (C[0] + dx, C[1] - dy), (C[0] - dx, C[1] + dy), (C[0] + dx, C[1] + dy)]
    if layout in ('centre', 'big-decoration'):
        sign = M if layout == 'centre' else D; size = S * rnd.uniform(.4, .85) if layout == 'centre' else S * rnd.uniform(.55, .9)
        if boss:
            if not radial(sign): return None
            g = on_boss(sign, boss, size / 2)
        else: g = place(sign, C, size)
        if g is None: return None
        counter.append(g)
        gb = g.bounds; extra = pick(rnd, {'none': 3, 'above': 1, 'below': 1, 'sides': 1, 'corners': 2, 'above-below': 1})
        other = D if layout == 'centre' else shape('decoration', rnd.choice([d for d in P['decoration'] if d != deco] or [deco]))
        pts = {'none': [], 'above': [(C[0], gb[1] - ds * .7)], 'below': [(C[0], gb[3] + ds * .7)], 'sides': [(gb[0] - ds * .7, C[1]), (gb[2] + ds * .7, C[1])],
               'corners': diag(fw * .3, fh * .3), 'above-below': [(C[0], gb[1] - ds * .7), (C[0], gb[3] + ds * .7)]}[extra]
        alone += [place(other, p, ds) for p in pts]
        if extra != 'none': parts.append(extra)
    elif layout == 'above-below':
        size = S * rnd.uniform(.26, .42); dy = max(rb, S * .04) + size * .6
        counter += [place(M, (C[0], C[1] - dy), size), place(M, (C[0], C[1] + dy), size, flip=even(M))]
        if rnd.random() < .5: alone += decos([(C[0] - fw * .32, C[1]), (C[0] + fw * .32, C[1])]); parts.append('sides')
    elif layout == 'pair':
        size = S * rnd.uniform(.3, .46); y = C[1] + (rb + size * .55 if boss else 0); dx = size * .55
        counter += [place(M, (C[0] - dx, y), size, mirror=True), place(M, (C[0] + dx, y), size)]
        if rnd.random() < .6: alone += decos([(C[0], y - size * .5 - ds * .8 - (2 * rb if boss else 0))]); parts.append('above')
    elif layout == 'quarters':
        size = S * rnd.uniform(.32, .46); dx, dy = fw * rnd.uniform(.2, .26), fh * rnd.uniform(.2, .26)
        pts = diag(dx, dy); figures = [0, 3] if split == 'quarters' else [0, 1, 2, 3]
        alone += [place(M, p, size, mirror=p[0] < C[0]) for i, p in enumerate(pts) if i in figures]
        alone += decos([p for i, p in enumerate(pts) if i not in figures], size * .7)
        if not boss and rnd.random() < .5: counter.append(place(D, C, ds)); parts.append('middle')
    elif layout == 'spine':
        w = S * rnd.uniform(.025, .045); frame.append(box(C[0] - w / 2, fb[1], C[0] + w / 2, fb[3]).intersection(field))
        if not boss and rule['plate']: metal.append(box(C[0] - S * .12, C[1] - S * .05, C[0] + S * .12, C[1] + S * .05))
        how = pick(rnd, {'above-below': 2, 'corners': 2, 'both': 2, 'main above-below': 1})
        size = S * rnd.uniform(.18, .32); ends = [(C[0], C[1] - fh * .3), (C[0], C[1] + fh * .3)]; corner = diag(fw * .25, fh * .2)
        if how == 'main above-below': counter += [place(M, ends[0], size), place(M, ends[1], size, flip=even(M))]
        if how in ('above-below', 'both'): counter += decos(ends, size, True)
        if how in ('corners', 'both'): alone += [place(D, p, ds, mirror=p[0] > C[0], flip=p[1] > C[1]) for p in corner]
        parts.append(how)
    elif layout == 'ring':
        n = rnd.choice((6, 8, 10, 12)); rr = S * rnd.uniform(.3, .38); size = min(2 * math.pi * rr / n * .75, S * .18)
        alone += [place(D, (C[0] + rr * math.sin(2 * math.pi * i / n), C[1] - rr * math.cos(2 * math.pi * i / n)), size) for i in range(n)]
        if not boss and rnd.random() < .6: counter.append(place(M, C, (rr - size) * 1.6)); parts.append('main in the middle')
        parts.append(f'{n} round')
    elif layout == 'bands':
        name, k = rnd.choice(P['border']), rnd.uniform(.8, 1.5); y = fh * rnd.uniform(.24, .34)
        frame.append(bands(home, name, out, field, k, y)); parts.append(name)
        size = min(2 * y - strip(home, name)[2] * k - 6, S * .5)
        if boss:
            if radial(M): g = on_boss(M, boss, size / 2); g is not None and counter.append(g)
        else: counter.append(place(M, C, size))
    placed = counter + alone
    for i, g in enumerate(placed):
        if g.is_empty or not field.buffer(1).contains(g): return None
        if any(g.buffer(.6).intersects(o) for o in placed[i + 1:]): return None
    counter += frame
    if boss: metal.append(Point(boss[:2]).buffer(boss[2], 48))
    hole = unary_union(metal) if metal else Polygon()
    counter = unary_union(counter).intersection(out).difference(hole) if counter else Polygon()
    alone = [g.difference(hole) for g in alone]
    allink = unary_union([counter, *alone])
    if allink.is_empty and not split: return None
    score = allink.buffer(1.2).buffer(-1.2).boundary.length / out.length + (2 if split else 0)      # edges as seen from afar
    return dict(outline=out, counter=counter, alone=alone, metal=hole, boss=boss, split=split, score=score, parts=parts + ([split] if split else []))

# ---------------- SECTION: PAGE -- three rows per home, one per unit level
def svg_path(g):
    g = g.simplify(.3); out = []
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon' or p.is_empty: continue
        for r in (p.exterior, *p.interiors):
            c = np.round(np.array(r.coords)[:-1], 1)
            if len(c) > 2: out.append('M' + ' '.join(f'{x:g},{y:g}' for x, y in c) + 'z')
    return ''.join(out)

def second_part(split, o):
    x0, y0, x1, y1 = o.bounds; x0, y0, x1, y1 = x0 - 5, y0 - 5, x1 + 5, y1 + 5
    return {'halves': box(0, y0, x1, y1), 'upper': box(x0, y0, x1, 0), 'lower': box(x0, 0, x1, y1),
            'quarters': box(0, y0, x1, 0).union(box(x0, 0, 0, y1))}[split] if split else None

def svg(c, colours, i):
    a, b = colours; o = c['outline']; x0, y0, x1, y1 = o.bounds; two = second_part(c['split'], o); op = svg_path(o)
    s = [f'<svg viewBox="{x0 - 2:.1f} {y0 - 2:.1f} {x1 - x0 + 4:.1f} {y1 - y0 + 4:.1f}"><defs><clipPath id="c{i}"><path d="{op}"/></clipPath></defs><g clip-path="url(#c{i})">',
         f'<path d="{op}" fill="{a}"/>']
    ink = svg_path(c['counter'])
    if two is not None:
        tp = svg_path(two)
        s += [f'<path d="{tp}" fill="{b}"/>', f'<clipPath id="s{i}"><path d="{tp}"/></clipPath>',
              f'<path d="{ink}" fill="{b}" fill-rule="evenodd"/>', f'<path d="{ink}" fill="{a}" fill-rule="evenodd" clip-path="url(#s{i})"/>']
    else: s.append(f'<path d="{ink}" fill="{b}" fill-rule="evenodd"/>')
    for g in c['alone']:
        inside = two is not None and two.contains(g.centroid)
        s.append(f'<path d="{svg_path(g)}" fill="{a if inside else b}" fill-rule="evenodd"/>')
    if not c['metal'].is_empty: s.append(f'<path d="{svg_path(c["metal"])}" fill="{METAL}" stroke="#3a352c" stroke-width=".8"/>')
    if c['boss']: x, y, r = c['boss']; s.append(f'<circle cx="{x - r * .3:.1f}" cy="{y - r * .3:.1f}" r="{r * .3:.1f}" fill="#d8d2c4"/>')
    s.append(f'</g><path d="{op}" fill="none" stroke="#2b2620" stroke-width="1.2"/></svg>')
    return ''.join(s)

def main(data_path, out_path):
    S = shields(data_path); factions = json.load(open(os.path.join(HERE, '../../unit_maker/unit_factions.json'), encoding='utf-8'))
    every = {}; rnd = random.Random(7)
    for home in motifs.TABLE:
        C = []
        for sh in distinct([s for s in S if home in homes_of(s, factions)])[:4]:
            for _ in range(TRIED):
                c = compose(home, sh, rnd)
                if c: C.append(c)
        every[home] = C
    allscores = sorted(c['score'] for C in every.values() for c in C); cut = (allscores[len(allscores) // 3], allscores[2 * len(allscores) // 3])
    html = []; i = 0
    for home, C in every.items():
        for c in C: c['level'] = 1 + (c['score'] > cut[0]) + (c['score'] > cut[1])
        colours = BANNERS.get(home, BANNERS['']); rule = RULES[home]
        html.append(f'<section><h2>{home if home[0].isupper() else home.capitalize()}</h2><p class="src">From its full shields: {rule["source"]}</p>')
        if not C: html.append('<p>No shield of its units in the unit maker.</p></section>'); continue
        for lvl in (1, 2, 3):
            html.append(f'<div class="row"><b>Level {lvl} unit</b>')
            used = set()
            for _ in range(SHOWN):
                want = rnd.choices(list(MIX[lvl]), list(MIX[lvl].values()))[0]
                free = [c for c in C if id(c) not in used] or C
                pool = [c for c in free if c['level'] == want] or [c for c in free if abs(c['level'] - want) == 1] or free
                c = rnd.choice(pool); used.add(id(c)); i += 1
                html.append(f'<figure title="{" + ".join(c["parts"])}">{svg(c, colours, i)}<figcaption>L{c["level"]} · {c["score"]:.1f}</figcaption></figure>')
            html.append('</div>')
        html.append('</section>')
    page = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Shield examples</title><style>
body{{font-family:sans-serif;background:#f4f1ea;color:#222;margin:16px}} h2{{margin:18px 0 2px}} .src{{font-size:12px;color:#776;margin:0 0 6px}}
.row{{display:flex;align-items:flex-end;gap:10px;margin:6px 0}} .row b{{width:110px;flex:none}}
figure{{margin:0;text-align:center}} svg{{height:120px;display:block;margin:auto}} figcaption{{font-size:12px;color:#776}}
</style></head><body><h1>Shield examples</h1>
<p>Each shield: the home's own main symbol, border and decorations, laid out as on its own full shields, on the shapes of its units' shields; grey = metal boss. Hold a finger or mouse on a shield to see its layout and pieces. L = level, number = how elaborate (painted edge length as seen from afar / shield edge length, +2 for a split field).</p>
{"".join(html)}</body></html>'''
    open(out_path, 'w', encoding='utf-8').write(page)
    print(len(allscores), 'compositions;', 'level cuts', [round(x, 2) for x in cut])

if __name__ == '__main__': main(*sys.argv[1:3])
