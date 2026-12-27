"""Example shields for every faction and culture: its own full shields ("whole" symbols) taken apart (shield_parts.py) are the
examples; each new shield copies the layout of one of them and fills it with the home's researched pieces (motifs.py).

1. Shield: its outline seen face-on, stood upright and made mirror-even, and its boss, from the unit maker's shields
   (unit_data.json); the boss is a round bump on the mesh near the middle (a bump against the shield's smooth curve, least squares).
2. Composition: a full shield of the home (or, with fewer than four, also of its culture) whose shape is nearest the shield's is the
   example; each of its copies keeps its place and size, filled with a researched piece of the same kind (a decoration may fill a
   main symbol's place when the example's main is a sign laid round its middle); mirrored copies stay mirrored (a figure only left to right), copies set round the
   middle turn their foot to the middle and are only pieces that may turn; a tall place may turn a wide main sign upright (never a figure); nothing
   is smaller than half the shield's width for a lone main symbol (a third for a pair, a quarter for more) or a fifth for a
   decoration (a sixth for several); a sign
   laid round its middle sits on a boss with its middle stretched or shrunk to it (radial warp), anything else leaves the boss
   free; the example's border is laid along the shield's own edge; its split field is kept, and no piece may cross the divider.
3. Level: how elaborate it is = length of all painted edges as seen from afar / length of the shield's edge, + .6 per kind of
   piece (main, each decoration, border), +1 for a split field; the thirds of all compositions are levels 1, 2, 3. A unit of
   level 1 carries level 1 only, level 2: 60% level 2 and 40% level 1, level 3: 60% level 3, 30% level 2, 10% level 1.

Usage: shield_examples.py ../../unit_maker/unit_data.json "../../../shield_examples.html"
"""
import json, math, os, random, re, sys
import numpy as np
from shapely import affinity, orient_polygons, transform as transform_xy
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'accessories'))
import motifs, shield_parts
from units import FACTION

BANNERS = json.loads(re.search(r"const BANNERS = (\{.*?\});", open(os.path.join(HERE, '../../unit_maker/template.html'), encoding='utf-8').read()).group(1).replace("'", '"'))
MIX = {1: {1: 1}, 2: {2: .6, 1: .4}, 3: {3: .6, 2: .3, 1: .1}}
SHOWN = 8              # shields per unit level row
TRIED = 60             # compositions tried per shield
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

# ---------------- SECTION: BORDERS -- a border ring unrolled into a strip and laid along any edge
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

def border(home, name, out, k):
    """The border laid along the shield's edge, and the field left inside it."""
    s, L, t = strip(home, name); b = out.bounds; k = min(k, .12 * min(b[2] - b[0], b[3] - b[1]) / t)      # at most an eighth of the shield deep
    inner = out.buffer(-(.8 + t * k), join_style=1)
    return lay_along(s, L, top_ccw(inner), k), inner.buffer(-2.5, join_style=1)

# ---------------- SECTION: PIECES -- placing symbols, and the radial warp onto a boss
def place(g, c, size, mirror=False, flip=False):
    b = g.bounds; k = size / max(b[2] - b[0], b[3] - b[1])
    g = affinity.scale(affinity.translate(g, -(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2), -k if mirror else k, -k if flip else k, origin=(0, 0))
    return affinity.translate(g, *c)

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

# ---------------- SECTION: EXAMPLES -- the full shields taken apart, and which pieces may turn
TURNING = ('star', 'rosette', 'crescent', 'moon', 'spiral', 'triskele', 'whirl', 'leaf', 'petal', 'wheel', 'sun', 'ring', 'lozenge', 'knot',
           'circle', 'pellet', 'scroll', 'torc', 'S-', 'cross', 'roundel', 'hexafoil', 'triquetra', 'palmette', 'sprig', 'lotus', 'shell',
           'zigzag', 'arrow', 'spearhead', 'feather', 'wave', 'curl', 'hook', 'sign')      # signs that look right turned any way
def examples():
    """Every full shield taken apart, by home."""
    out = {}
    for line in open(os.path.join(HERE, 'symbols.txt'), encoding='utf-8'):
        if line[0] == '#' or '|' not in line: continue
        name, homes, kind, *_ = (x.strip() for x in line.split('|'))
        if kind != 'whole': continue
        if name not in motifs.PARTS: motifs.PARTS[name] = shield_parts.parts(motifs.D[name].g)
        p = motifs.PARTS[name]; main = [s for s in p['slots'] if s['piece'] == 0]
        if main and max(main[0]['w'], main[0]['h']) >= .5:                      # its main symbol at least a quarter of the shield high
            for h in homes.split(', '): out.setdefault(h, []).append(dict(p, name=name))
    return out

def turns(name, row):
    """May this piece be turned to stand round the middle: a sign of a kind that does, or a piece cut from copies set round a full shield's middle."""
    m = re.match(r'(.+), (main|decoration(?: (\d))?)$', name)
    if m and m.group(1) in motifs.PARTS:
        i = 0 if m.group(2) == 'main' else int(m.group(3) or 1)
        return any(s['piece'] == i and s['how'] == 'turned' for s in motifs.PARTS[m.group(1)]['slots'])
    return row == 'decoration' and any(w in name.lower() for w in TURNING)

# ---------------- SECTION: COMPOSE -- one shield after one full shield of the home
def fill(g, box, rnd, upright_ok):
    """g fitted inside box (x0, y0, x1, y1), turned upright first if the box is tall, g wide and it may turn."""
    b = g.bounds; pw, ph = b[2] - b[0], b[3] - b[1]; bw, bh = box[2] - box[0], box[3] - box[1]
    if upright_ok and bh > 1.4 * bw and pw > 1.4 * ph: g = affinity.rotate(g, 90, origin='centroid'); b = g.bounds; pw, ph = b[2] - b[0], b[3] - b[1]
    k = min(bw / pw, bh / ph) * rnd.uniform(.9, 1)
    g = affinity.scale(affinity.translate(g, -(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2), k, k, origin=(0, 0))
    return affinity.translate(g, (box[0] + box[2]) / 2, (box[1] + box[3]) / 2)

LEAST = ((.5, .36, .28), (.2, .16, .16))      # smallest main symbol and decoration, share of the shield's width: one, two, more copies

def compose(home, sh, ex, rnd):
    P = {r: [n for (h, row, n) in motifs.M if h == home and row == r] for r in ('theme', 'border', 'decoration')}
    shape = lambda row, n: motifs.M[(home, row, n)][1].g
    out = sh['outline']; boss = sh['boss']; x0, y0, x1, y1 = out.bounds; W, Hh = (x1 - x0) / 2, (y1 - y0) / 2
    counter, alone, kinds, parts = [], [], 0, [ex['name']]
    field = out.buffer(-2, join_style=1)
    if ex['border'] is not None and P['border']:
        name = rnd.choice(P['border']); g, field = border(home, name, out, rnd.uniform(.8, 1.2)); counter.append(g); kinds += 1; parts.append(name)
    elif ex['rim']: counter.append(out.buffer(-.6).difference(out.buffer(-2.2)))
    chosen = {}
    for i in sorted({s['piece'] for s in ex['slots']}):
        slots = [s for s in ex['slots'] if s['piece'] == i]; turned = any(s['how'] == 'turned' for s in slots)
        if i == 0:
            exmain = motifs.PARTS[ex['name']]['main']; pool = [('theme', n) for n in P['theme']]
            if radial(exmain): pool += [('decoration', n) for n in P['decoration']]
        else: pool = [('decoration', n) for n in P['decoration']]
        if turned: pool = [x for x in pool if turns(x[1], x[0])]
        if not pool: return None
        chosen[i] = rnd.choice(pool); kinds += 1; parts.append(chosen[i][1])
    for i, (row, n) in chosen.items():
        slots = [s for s in ex['slots'] if s['piece'] == i]; first = slots[0]
        for s in slots:
            g = shape(row, n); c = (s['cx'] * W, s['cy'] * Hh); box = (c[0] - s['w'] * W / 2, c[1] - s['h'] * Hh / 2, c[0] + s['w'] * W / 2, c[1] + s['h'] * Hh / 2)
            if s['how'] == 'turned':                                            # its foot to the middle
                g = affinity.rotate(g, math.degrees(math.atan2(c[0], -c[1])) + 180, origin='centroid')
            elif s['how'] == 'mirrored':
                dx, dy = s['cx'] - first['cx'], s['cy'] - first['cy']
                if abs(dx) >= abs(dy): g = affinity.scale(g, -1, 1, origin='centroid')
                elif turns(n, row): g = affinity.scale(g, 1, -1, origin='centroid')          # a figure stays upright
            if boss and Point(boss[:2]).buffer(boss[2]).intersects(box_poly(box)):
                if not (abs(c[0] - boss[0]) < .1 * W and abs(c[1] - boss[1]) < .1 * Hh and radial(g)): return None
                g = on_boss(g, boss, min(box[2] - box[0], box[3] - box[1]) / 2)
                if g is None: return None
            else:
                g = fill(g, box, rnd, i == 0 and s['how'] == 'same' and turns(n, row)); b = g.bounds; least = LEAST[i > 0][min(len(slots), 3) - 1] * 2 * min(W, Hh)
                if max(b[2] - b[0], b[3] - b[1]) < least: g = affinity.scale(g, *(2 * [least / max(b[2] - b[0], b[3] - b[1])]), origin='centroid')
            for _ in range(4):
                if field.contains(g): break
                g = affinity.scale(g, .9, .9, origin='centroid')
            else: return None
            alone.append(g)
    for i, g in enumerate(alone):
        if any(g.buffer(.5).intersects(o) for o in alone[i + 1:]): return None
    split = ex['split']
    if split:
        line = divider(split, out)
        if any(g.intersects(line) for g in alone): return None
    metal = Point(boss[:2]).buffer(boss[2], 48) if boss else Polygon()
    counter = unary_union(counter).intersection(out).difference(metal) if counter else Polygon()
    alone = [g.difference(metal) for g in alone]
    allink = unary_union([counter, *alone])
    if allink.is_empty: return None
    score = allink.buffer(2).buffer(-2).boundary.length / out.length + .6 * kinds + (1 if split else 0)      # edges as seen from afar, kinds of pieces
    return dict(outline=out, counter=counter, alone=alone, metal=metal, boss=boss, split=split, score=score, parts=parts + ([split] if split else []))

def box_poly(b): return box(*b)

def divider(split, o):
    x0, y0, x1, y1 = o.bounds
    return {'halves': LineString([(0, y0), (0, y1)]), 'upper': LineString([(x0, 0), (x1, 0)]), 'lower': LineString([(x0, 0), (x1, 0)]),
            'quarters': LineString([(0, y0), (0, y1)]).union(LineString([(x0, 0), (x1, 0)]))}[split].buffer(1)

def nearest(exs, sh):
    """The full shields whose shape is nearest this shield's."""
    a = sh['wide']; d = sorted(exs, key=lambda e: abs(math.log(e['aspect'] / a)))
    near = [e for e in d if abs(math.log(e['aspect'] / a)) < math.log(1.25)]
    return near if len(near) >= 3 else d[:max(3, len(near))]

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
    every = {}; rnd = random.Random(7); EX = examples(); used_ex = {}
    for home in motifs.TABLE:
        C = []; exs = EX.get(home, []) + (EX.get(FACTION.get(home), []) if len(EX.get(home, [])) < 4 else [])
        if exs:
            for sh in distinct([s for s in S if home in homes_of(s, factions)])[:4]:
                near = nearest(exs, sh)
                for _ in range(TRIED):
                    c = compose(home, sh, rnd.choice(near), rnd)
                    if c: C.append(c)
        every[home] = C; used_ex[home] = sorted({e['name'] for e in exs})
    allscores = sorted(c['score'] for C in every.values() for c in C); cut = (allscores[len(allscores) // 3], allscores[2 * len(allscores) // 3])
    html = []; i = 0
    for home, C in every.items():
        for c in C: c['level'] = 1 + (c['score'] > cut[0]) + (c['score'] > cut[1])
        colours = BANNERS.get(home, BANNERS[''])
        html.append(f'<section><h2>{home if home[0].isupper() else home.capitalize()}</h2><p class="src">After the full shields: {", ".join(used_ex[home])}</p>')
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
<p>Each shield copies the layout of one full shield of its home (or culture), filled with the home's own main symbols, decorations and borders, on the shapes of its units' shields; grey = metal boss. Hold a finger or mouse on a shield to see which full shield it follows and its pieces. L = level, number = how elaborate (painted edge length as seen from afar / shield edge length, + .6 per kind of piece, +1 for a split field).</p>
{"".join(html)}</body></html>'''
    open(out_path, 'w', encoding='utf-8').write(page)
    print(len(allscores), 'compositions;', 'level cuts', [round(x, 2) for x in cut])

if __name__ == '__main__': main(*sys.argv[1:3])
