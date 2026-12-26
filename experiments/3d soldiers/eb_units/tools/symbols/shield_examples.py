"""Example shields for every faction and culture, put together from its 5 main symbols, 5 borders and 5 decorations (motifs.py).

1. Shield: its outline seen face-on and its boss, from the unit maker's shields (unit_data.json): the boss is a round bump on the
   mesh near the middle (a bump fitted against the shield's smooth curve, least squares).
2. Composition: a border laid along the outline (the unit of band() repeated along the edge, like bend() does on a circle),
   always a main symbol (none only where the boss hides every one) whose shape fits the free field (round in round, long in long) and that the boss does not hide (or whose round
   middle piece the boss covers), decorations in slots around it, the field split in halves or quarters only where the home's own
   full shields are split (symbols.txt).
3. Level: how elaborate it is = length of all painted edges as seen from afar / length of the shield's edge, +2 for a split field; the thirds of
   all compositions are levels 1, 2, 3. A unit of level 1 carries level 1 only, level 2: 60% level 2 and 40% level 1, level 3:
   60% level 3, 30% level 2, 10% level 1.

Usage: shield_examples.py ../../unit_maker/unit_data.json "../../../shield_examples.html"
"""
import json, math, os, random, re, sys
import numpy as np
from shapely import affinity
from shapely.geometry import Point, Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import transform as transform_xy
import motifs
from pen import G, ring

HERE = os.path.dirname(os.path.abspath(__file__))
BANNERS = json.loads(re.search(r"const BANNERS = (\{.*?\});", open(os.path.join(HERE, '../../unit_maker/template.html'), encoding='utf-8').read()).group(1).replace("'", '"'))
MIX = {1: {1: 1}, 2: {2: .6, 1: .4}, 3: {3: .6, 2: .3, 1: .1}}
SHOWN = 8              # shields per unit level row
TRIED = 90             # compositions tried per shield
H = 100                # shield height in drawing units

# ---------------- SECTION: SHIELDS -- outline and boss of each shield seen face-on
def shields(path):
    out = []
    for o in json.load(open(path, encoding='utf-8'))['objects']:
        if o['slot'] != 'shield' or 'face' not in o: continue
        f = np.array([v for v in o['face'] if v is not None], float).reshape(-1, 3, 2) * [H, -H]
        outline = unary_union([Polygon(t).buffer(.05) for t in f if Polygon(t).area > 1e-6]).buffer(.8).buffer(-.8).simplify(.3)
        if outline.geom_type != 'Polygon': outline = max(outline.geoms, key=lambda p: p.area)
        outline = Polygon(outline.exterior)
        P = np.array(o['points']).reshape(-1, 3); a, up, n = np.array(o['look']).reshape(3, 3)
        q, h = np.stack([P @ a, P @ up], 1), P @ n
        lo, hi = q.min(0), q.max(0); s = hi[1] - lo[1]; q = (q - (lo + hi) / 2) / s; h = (h - np.median(h)) / s
        A = np.stack([np.ones(len(q)), q[:, 0], q[:, 1], q[:, 0] ** 2, q[:, 1] ** 2, q[:, 0] * q[:, 1]], 1)
        bump = q[(h - A @ np.linalg.lstsq(A, h, rcond=None)[0]) > .035]
        boss = None
        if len(bump) >= 3 and np.abs(bump).max() < .25:              # a bump all over is the bowl of a round shield, not a boss
            c = bump.mean(0); boss = (c[0] * H, -c[1] * H, max(6., np.abs(bump - c).max() * H * 1.2))
        out.append(dict(name=o['name'], units=o['units'], cultures=o['cultures'], wide=o['wide'], outline=outline, boss=boss))
    return out

def homes_of(shield, factions):
    return {*shield['cultures'], *(f for u in shield['units'].split(', ') for f in factions.get(u, []))}

def distinct(L):
    """One shield per look: round or long, with or without a boss."""
    seen, out = set(), []
    for s in sorted(L, key=lambda s: -s['outline'].area):
        k = (round(s['wide'] * 4), s['boss'] is not None)
        if k not in seen: seen.add(k); out.append(s)
    return out

# ---------------- SECTION: PIECES -- borders laid along any outline, symbols fitted into the field
BAND = {}
def record(unit, n, r=40, h=9, edges=True): return ('band', unit, n, r, h, edges)

def along(strip, length, path, d):
    """Lays a strip (0..length along x, y up to the outside) along a closed path, d inside the shield's edge (bend() for any outline)."""
    L = path.length; s = np.linspace(0, L, max(200, int(L * 4)) + 1); P = np.array([path.interpolate(v).coords[0] for v in s])
    T = np.roll(P, -2, 0) - P; T[-2:] = T[:2]; T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N = np.stack([T[:, 1], -T[:, 0]], 1)   # outward for a clockwise path
    def f(x, y):
        v = (np.asarray(x) / length) % 1 * L; y = np.asarray(y)
        px, py = np.interp(v, s, P[:, 0]), np.interp(v, s, P[:, 1]); nx, ny = np.interp(v, s, N[:, 0]), np.interp(v, s, N[:, 1])
        return px + nx * y, py + ny * y
    return transform_xy(strip.segmentize(1), lambda c: np.stack(f(c[:, 0], c[:, 1]), 1)).buffer(0)

BORDERS = {}
def border(home, name, outline, wide):
    key = (home, name, id(outline))
    if key not in BORDERS: BORDERS[key] = make_border(home, name, outline, wide)
    return BORDERS[key]

def make_border(home, name, outline, wide):
    rec = BAND.get((home, name))
    k = max(.6, min(wide, 1))
    if rec:
        _, unit, n, r, h, edges = rec; h = h * k; inner = outline.buffer(-(h + 2.2 * k), join_style=1)
        path = inner.exterior if inner.exterior.is_ccw is False else Polygon(inner.exterior.coords[::-1]).exterior
        path = shift_to_top(path)
        u = 2 * math.pi * (r + h / 2) / n * k; m = max(6, round(path.length / u)); u = path.length / m
        strip = unary_union([affinity.translate(unit(u, h).g, i * u) for i in range(m)])
        g = along(strip, m * u, path, 0)
        if edges: g = unary_union([g, outline.buffer(-.6 * k) .difference(outline.buffer(-1.7 * k)), inner.difference(inner.buffer(-1.1 * k))])
        return g, inner.buffer(-1.5)
    g = motifs.M[(home, 'border', name)][1].g                         # not a band of units: its ring stretched to the outline
    b = g.bounds; x0, y0, x1, y1 = outline.bounds
    g = affinity.scale(g, (x1 - x0) / (b[2] - b[0]) * .99, (y1 - y0) / (b[3] - b[1]) * .99)
    g = affinity.translate(g, (x0 + x1) / 2 - g.centroid.x, (y0 + y1) / 2 - g.centroid.y).intersection(outline)
    return g, outline.buffer(-0.14 * min(x1 - x0, y1 - y0), join_style=1)

def shift_to_top(path):
    c = list(path.coords)[:-1]; i = min(range(len(c)), key=lambda j: (c[j][1], abs(c[j][0]))); c = c[i:] + c[:i]
    return Polygon(c).exterior

def fit(g, field, centre, scale=.9):
    """g scaled as large as fits inside field, its middle at centre."""
    b = g.bounds; g = affinity.translate(g, -(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)
    fb = field.bounds; k = min((fb[2] - fb[0]) / (b[2] - b[0]), (fb[3] - fb[1]) / (b[3] - b[1]))
    for _ in range(30):
        t = affinity.translate(affinity.scale(g, k, k, origin=(0, 0)), *centre)
        if field.contains(t.envelope) or field.buffer(.5).contains(t): return affinity.translate(affinity.scale(g, k * scale, k * scale, origin=(0, 0)), *centre)
        k *= .94
    return None

def round_middle(g):
    """For a sign laid round its middle: the radius of a round piece at its's middle (a filled disc, its spokes or rays may touch it) or of a round hole there, else None."""
    b = g.bounds; c = Point((b[0] + b[2]) / 2, (b[1] + b[3]) / 2); size = min(b[2] - b[0], b[3] - b[1]); found = None
    turned = affinity.rotate(g, 90, origin=c)
    if g.intersection(turned).area < .5 * g.union(turned).area: return None      # only a sign laid round its middle has a middle piece
    for r in np.linspace(.04, .3, 14) * size:
        disc, band = c.buffer(r, 32), c.buffer(1.35 * r, 32).difference(c.buffer(r, 32))
        inside, outside = g.intersection(disc).area / disc.area, g.intersection(band).area / band.area
        if inside > .85 and outside < .5 or inside < .1 and outside > .6: found = r
    return found

def aspect(g): b = g.bounds; return (b[2] - b[0]) / (b[3] - b[1])

# ---------------- SECTION: COMPOSE -- every composition of a home on a shield, with its elaborateness
SLOTS = {'pair': [(-1, 0), (1, 0)], 'four': [(-1, 0), (1, 0), (0, -1), (0, 1)], 'six': [(math.cos(a), math.sin(a)) for a in np.arange(6) * math.pi / 3 + math.pi / 6],
         'top and bottom': [(0, -1), (0, 1)]}

def compose(home, sh, main, bord, deco, split):
    out, wide = sh['outline'], sh['wide']; x0, y0, x1, y1 = out.bounds
    ink, field = [], out.buffer(-3, join_style=1)
    if bord: g, field = border(home, bord, out, wide); ink.append(g)
    boss = sh['boss']; centre = (boss[0], boss[1]) if boss else ((x0 + x1) / 2, (y0 + y1) / 2)
    fb = field.bounds; fw, fh = fb[2] - fb[0], fb[3] - fb[1]
    room = field
    if deco:
        d = motifs.M[(home, 'decoration', deco[0])][1].g; size = .2 * min(fw, fh)
        dd = []
        for sx, sy in SLOTS[deco[1]]:
            p = (centre[0] + sx * .36 * fw, centre[1] + sy * .36 * fh)
            t = fit(d, Point(p).buffer(size / 2), p, 1)
            if t is None or not field.contains(t): return None
            dd.append(t)
        dg = unary_union(dd); ink.append(dg); room = field.difference(dg.buffer(.04 * min(fw, fh)))
    if main:
        g = motifs.M[(home, 'theme', main)][1].g
        if boss:
            r = round_middle(g)
            if r is None: return None
            b = g.bounds; k = boss[2] / r; g = affinity.scale(g, k, k, origin=((b[0] + b[2]) / 2, (b[1] + b[3]) / 2))
            b = g.bounds; g = affinity.translate(g, centre[0] - (b[0] + b[2]) / 2, centre[1] - (b[1] + b[3]) / 2)
            if not room.buffer(.5).contains(g): return None
        else:
            core = room.buffer(0) if not deco else Point(centre).buffer(.36 * min(fw, fh) - .13 * min(fw, fh)).intersection(room)
            if deco and deco[1] == 'top and bottom': core = room.intersection(Polygon([(fb[0], centre[1] - .25 * fh), (fb[2], centre[1] - .25 * fh), (fb[2], centre[1] + .25 * fh), (fb[0], centre[1] + .25 * fh)]))
            cb = core.bounds
            if abs(math.log(aspect(g) / ((cb[2] - cb[0]) / (cb[3] - cb[1])))) > math.log(1.6): return None     # round in round, long in long
            g = fit(g, core, centre)
            if g is None or g.area < .06 * field.area: return None
        ink.append(g)
    if not ink and not split: return None
    g = unary_union(ink).intersection(out) if ink else Polygon()
    if boss: g = g.difference(Point(boss[:2]).buffer(boss[2]))
    score = g.buffer(1.2).buffer(-1.2).boundary.length / out.length + (2 if split else 0)      # edges as seen from afar: fine dots melt into a band
    return dict(shield=sh, outline=out, ink=g, boss=boss, split=split, score=score, parts=[x for x in (main, bord, deco and f'{deco[0]} ×{len(SLOTS[deco[1]])}', split) if x])

def splits(home):
    kinds = set()
    for line in open(os.path.join(HERE, 'symbols.txt'), encoding='utf-8'):
        if line[0] == '#' or '|' not in line: continue
        name, homes, kind, *_ = (x.strip() for x in line.split('|'))
        if kind == 'whole' and home in homes.split(', '):
            if re.search(r'\bhal(f|ves)\b', name): kinds.add('halves')
            if 'quarter' in name: kinds.add('quarters')
    return sorted(kinds)

# ---------------- SECTION: PAGE -- three rows per home, one per unit level
def svg_path(g):
    g = g.simplify(.3); out = []
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon' or p.is_empty: continue
        for r in (p.exterior, *p.interiors):
            c = np.round(np.array(r.coords)[:-1], 1)
            if len(c) > 2: out.append('M' + ' '.join(f'{x:g},{y:g}' for x, y in c) + 'z')
    return ''.join(out)

def svg(c, colours, i):
    a, b = colours; o = c['outline']; x0, y0, x1, y1 = o.bounds; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    s = [f'<svg viewBox="{x0 - 2:.1f} {y0 - 2:.1f} {x1 - x0 + 4:.1f} {y1 - y0 + 4:.1f}"><defs><clipPath id="c{i}"><path d="{svg_path(o)}"/></clipPath></defs><g clip-path="url(#c{i})">',
         f'<path d="{svg_path(o)}" fill="{a}"/>']
    second = None
    if c['split'] == 'halves': second = f'M{cx},{y0 - 5}H{x1 + 5}V{y1 + 5}H{cx}z'
    if c['split'] == 'quarters': second = f'M{cx},{y0 - 5}H{x1 + 5}V{cy}H{cx}zM{x0 - 5},{cy}H{cx}V{y1 + 5}H{x0 - 5}z'
    ink = svg_path(c['ink'])
    if second:
        s += [f'<path d="{second}" fill="{b}"/>', f'<clipPath id="s{i}"><path d="{second}"/></clipPath>',
              f'<path d="{ink}" fill="{b}" fill-rule="evenodd"/>', f'<path d="{ink}" fill="{a}" fill-rule="evenodd" clip-path="url(#s{i})"/>']
    else: s.append(f'<path d="{ink}" fill="{b}" fill-rule="evenodd"/>')
    s.append('</g>')
    if c['boss']: x, y, r = c['boss']; s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#9a9488" stroke="#3a352c" stroke-width=".8"/><circle cx="{x - r * .3:.1f}" cy="{y - r * .3:.1f}" r="{r * .3:.1f}" fill="#d8d2c4"/>')
    s.append(f'<path d="{svg_path(o)}" fill="none" stroke="#2b2620" stroke-width="1.2"/></svg>')
    return ''.join(s)

def main(data_path, out_path):
    for home, items in motifs.TABLE.items():                            # which borders are bands of units, to lay along any edge
        for name, note, draw in items[5:10]:
            motifs.band = record; r = draw(); BAND[(home, name)] = r if isinstance(r, tuple) else None
    S = shields(data_path); factions = json.load(open(os.path.join(HERE, '../../unit_maker/unit_factions.json'), encoding='utf-8'))
    rows = {k[0]: {'theme': [], 'border': [], 'decoration': []} for k in motifs.M}
    for (home, row, name) in motifs.M: rows[home][row].append(name)
    every = {}; rnd = random.Random(7)
    for home in motifs.TABLE:
        mine = distinct([s for s in S if home in homes_of(s, factions)])[:4]
        R = rows[home]; sp = splits(home); C = []
        for sh in mine:
            long = sh['wide'] < .8
            pats = ['top and bottom', 'four'] if long else (['six', 'four'] if sh['boss'] else ['pair', 'four'])
            combos = [(m, bd, dc, x) for m in R['theme'] for bd in [None, *R['border']] for dc in [None, *[(d, p) for d in R['decoration'] for p in pats]] for x in [None, *sp]]
            for m, bd, dc, x in rnd.sample(combos, min(TRIED, len(combos))):
                c = compose(home, sh, m, bd, dc, x)
                if c: C.append(c)
            if not any(c['shield'] is sh for c in C):                   # no main symbol fits (a boss hides them all): border, decorations, split field
                for bd, dc, x in [(bd, dc, x) for bd in [None, *R['border']] for dc in [None, *[(d, p) for d in R['decoration'] for p in pats]] for x in [None, *sp]]:
                    c = compose(home, sh, None, bd, dc, x)
                    if c: C.append(c)
        every[home] = C
    allscores = sorted(c['score'] for C in every.values() for c in C); cut = (allscores[len(allscores) // 3], allscores[2 * len(allscores) // 3])
    html = []; i = 0
    for home, C in every.items():
        for c in C: c['level'] = 1 + (c['score'] > cut[0]) + (c['score'] > cut[1])
        colours = BANNERS.get(home, BANNERS[''])
        html.append(f'<section><h2>{home if home[0].isupper() else home.capitalize()}</h2>')
        if not C: html.append('<p>No shield of its units in the unit maker.</p></section>'); continue
        for lvl in (1, 2, 3):
            html.append(f'<div class="row"><b>Level {lvl} unit</b>')
            for _ in range(SHOWN):
                want = rnd.choices(list(MIX[lvl]), list(MIX[lvl].values()))[0]
                pool = [c for c in C if c['level'] == want] or [c for c in C if abs(c['level'] - want) == 1] or C
                c = rnd.choice(pool); i += 1
                html.append(f'<figure title="{" + ".join(c["parts"])}">{svg(c, colours, i)}<figcaption>L{c["level"]} · {c["score"]:.1f}</figcaption></figure>')
            html.append('</div>')
        html.append('</section>')
    page = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Shield examples</title><style>
body{{font-family:sans-serif;background:#f4f1ea;color:#222;margin:16px}} h2{{margin:18px 0 6px}}
.row{{display:flex;align-items:flex-end;gap:10px;margin:6px 0}} .row b{{width:110px;flex:none}}
figure{{margin:0;text-align:center}} svg{{height:120px;display:block;margin:auto}} figcaption{{font-size:12px;color:#776}}
</style></head><body><h1>Shield examples</h1>
<p>Each shield: the home's own main symbol, border and decorations, on the shapes of its units' shields; grey disc = boss. Hold a finger or mouse on a shield to see its pieces. L = level, number = how elaborate (painted edge length as seen from afar / shield edge length, +2 for a split field).</p>
{"".join(html)}</body></html>'''
    open(out_path, 'w', encoding='utf-8').write(page)
    print(len(allscores), 'compositions;', 'level cuts', [round(x, 2) for x in cut])

if __name__ == '__main__': main(*sys.argv[1:3])
