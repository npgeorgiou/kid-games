#!/usr/bin/env python3
"""Writes the hand-drawn symbols (drawings.py) as SVG files, two overview pictures and symbols.json for the unit maker, the researched symbols, borders and decorations and the pieces cut from the full shields (motifs.py) as motifs.json, and the layouts of the full shields (shield_parts.py) as layouts.json for the shield maker.

Usage: draw_symbols.py <output folder>     (needs shapely, numpy, pillow, pycairo)
The shields of Europa Barbarorum 2 (eb2.py) go the same way, after the drawn ones.
set = where a symbol comes from: eb1 (the first mod: eb1_shields.json), eb2 (the second mod: eb2_shields.json, with its number there), user (his own picks).
living = an animal, a person or a face is on it; original = the mod's own picture, in originals/.
Every symbol sits in a box 2000 high. "whole" covers a shield (its box is the shield's face, its middle the shield's middle, u = half its
height in drawing units: the shield's circle has radius 50), "sign" is a single sign for the middle (its box is its own).
A piece's role says where the shield maker puts it (main, border, decoration, whole, division); stroke = its thinnest lines
(about) as a share of its height, fine = the finest line or gap its look depends on; see shield_parts.py.
"""
import json, math, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'accessories')]
import cairo, numpy as np
from PIL import Image, ImageDraw, ImageFont
from units import CULTURES, FACTION
import drawings, eb2, motifs, shield_parts
OUT, HIGH, ORDER = sys.argv[1], 2000, [*FACTION, *CULTURES]

def outlines(shape, kind, length=None):
    """The closed outlines as whole numbers in the box, and the box's width (a strip: its box is length long, STRIP high)."""
    g = shape.g; box = box_of(g.bounds, kind, length); k = HIGH / box[3]
    return rings_in(g, box, k, 2.5 if kind == 'tile' else .045), round(box[2] * k), box[3] / 2
def box_of(bounds, kind, length=None):
    """The box a shape of these bounds is drawn in: x, y, width, height in its own units."""
    x0, y0, x1, y1 = bounds
    if kind == 'strip': return (0, min(0, y0), length, max(STRIP, y1) - min(0, y0))
    if kind == 'tile': return (0, 0, length, length)
    if kind == 'whole': x, y = max(-x0, x1), max(-y0, y1); half = x + max(0, 50 - y); return (-half, -max(50, y), 2 * half, 2 * max(50, y))      # as much room beside it as above it
    return (x0, y0, x1 - x0, y1 - y0)
def rings_in(g, box, k, simple):
    """The closed outlines of g as whole numbers in the box, drawn k times bigger."""
    rings = []
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon' or p.area < .15: continue
        for r in (p.exterior, *p.interiors):
            q = np.round((np.array(r.simplify(simple).coords)[:-1] - box[:2]) * k).astype(int); q = q[np.any(q != np.roll(q, 1, 0), axis=1)]
            if len(q) > 2: rings.append(q)
    return rings
def path(rings):
    num = lambda v: ''.join(('' if i == 0 or n < 0 else ' ') + str(n) for i, n in enumerate(v))
    return ''.join(f'M{num(r[0])}l{num(np.diff(r, axis=0).ravel())}z' for r in rings)
def picture(t, s):
    k = s / max(HIGH, t['w']); W, H = max(1, round(t['w'] * k)), max(1, round(HIGH * k)); f = cairo.ImageSurface(cairo.FORMAT_A8, W, H); c = cairo.Context(f); c.scale(k, k); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    for r in t['rings']:
        for i, (x, y) in enumerate(r): (c.line_to if i else c.move_to)(x, y)
        c.close_path()
    c.fill(); f.flush(); return Image.fromarray(np.frombuffer(f.get_data(), np.uint8).reshape(H, -1)[:, :W].copy())
def overview(made, groups, name, s=150, n=11):
    font = lambda z, b='': ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf', z); L = [(g, [t for t in made if g in t['homes']]) for g in groups]; L = [x for x in L if x[1]]
    im = Image.new('RGB', (24 + n * (s + 16), sum(-(-len(l) // n) * (s + 40) + 50 for _, l in L) + 16), (250, 248, 243)); d = ImageDraw.Draw(im); y = 14
    for g, l in L:
        d.text((16, y), g if g in FACTION else g.capitalize(), (30, 30, 30), font(22, '-Bold')); y += 38
        for j, t in enumerate(l):
            x, yy = 16 + j % n * (s + 16), y + j // n * (s + 40); p = picture(t, s); im.paste((34, 32, 40), (x + (s - p.width) // 2, yy + (s - p.height) // 2), p); d.text((x + s / 2, yy + s + 6), title(t, g), (110, 100, 85), font(11), anchor='mt')
        y += -(-len(l) // n) * (s + 40) + 12
    im.save(f'{OUT}/{name}.png')

EB1 = json.load(open(os.path.join(HERE, 'eb1_shields.json'), encoding='utf-8'))
def title(t, h):
    """Its name in home h: a shield of the second mod goes by the home's own unit that carries it, and its number."""
    return f"{t['by'][h][0]} {t['no']}" if t['set'] == 'eb2' else t['name']
made = []
for line in open(os.path.join(HERE, 'symbols.txt'), encoding='utf-8'):
    if line[0] == '#' or not line.strip(): continue
    name, homes, kind, *units = (x.strip() for x in line.split('|')); homes = homes.split(', ') if homes else []; assert all(h in ORDER for h in homes), line
    e = EB1.get(name); extra = dict(set='eb1', living=e['living'], what=e['what'], original=e['original'] and 'eb1/' + e['original']) if e else dict(set='user')
    rings, w, _ = outlines(drawings.d[name], kind); made.append(dict(name=name, **extra, homes=homes, units=units[0].split(', ') if units else [], kind=kind, w=w, rings=rings))
missing = set(drawings.d) ^ {t['name'] for t in made}; assert not missing, missing
for s in eb2.SHIELDS:
    rings, w, _ = outlines(s['shape'], 'whole'); made.append(dict(name=s['name'], homes=s['homes'], units=s['units'], kind='whole', w=w, rings=rings, set='eb2', no=s['no'], by=s['by'], living=s['living'], what='shield', original=f"eb2/{s['no']}.webp"))
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
for t in made:
    for h in t['homes']:
        os.makedirs(f'{OUT}/{h}', exist_ok=True); open(f"{OUT}/{h}/{title(t, h).replace(':', ' -')}.svg", 'w').write(f"<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 {t['w']} {HIGH}\"><path fill-rule=\"evenodd\" d=\"{path(t['rings'])}\"/></svg>\n")
json.dump([{**{k: v for k, v in t.items() if k != 'rings'}, 'd': path(t['rings'])} for t in made], open(f'{OUT}/symbols.json', 'w'), ensure_ascii=False, separators=(',', ':'))
overview(made, FACTION, 'symbols of the factions'); overview(made, CULTURES, 'symbols of the cultures')
ROLE = {'theme': 'main', 'border': 'border', 'band': 'band', 'decoration': 'decoration'}
STRIP = 10                                                                        # a border unit is drawn 10 thick (its outline kept to a tenth)
def strip_path(g, P, n):
    """A border unit (x along 0..P, y across 0..1) n times in a row: the path and its width in the box 2000 high."""
    from shapely import affinity
    from shapely.ops import unary_union
    rows = unary_union([affinity.translate(g, i * P, 0) for i in range(n)]); rings, _, _ = outlines(motifs.G(affinity.scale(rows, STRIP, STRIP, origin=(0, 0))), 'strip', n * P * STRIP)
    return path(rings), round(n * P * HIGH)
def ring_path(g, P, repeat):
    """A border unit laid round a ring, the way the tile shows it: the path in a box 2000 wide, and the width."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    out, R = 960, 2 * math.pi * 900; n = max(6, round(R / (P * 130))) if repeat else 1; depth = R / (n * P)
    def bend(q, i): a = (i * P + q[:, 0]) / (n * P) * 2 * math.pi - math.pi / 2; rr = out - q[:, 1] * depth; return np.stack([1000 + rr * np.cos(a), 1000 + rr * np.sin(a)], 1)
    parts = [Polygon(bend(np.array(p.exterior.segmentize(.05).coords), i), [bend(np.array(h.segmentize(.05).coords), i) for h in p.interiors]).buffer(0)
             for i in range(n) for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and not p.is_empty]
    rings, _, _ = outlines(motifs.G((unary_union([q.buffer(.6) for q in parts]).buffer(-.6))), 'tile', 2000)
    return path(rings), HIGH
def finest(g):
    """The finest line or gap of a symbol that matters to its look, as a share of its height: the width at which a tenth of its ink is lost, or a tenth filled up. It decides how small a symbol may be shown."""
    h = g.bounds[3] - g.bounds[1]; q = g.simplify(.002 * h)
    for w in np.arange(.005, .2, .005):
        r = w * h / 2
        if q.area - q.buffer(-r, 4).buffer(r, 4).area > .1 * q.area or q.buffer(r, 4).buffer(-r, 4).area - q.area > .1 * q.area: return round(float(w), 3)
    return .2
def piece(h, row, n, note, g):
    """A researched piece or a cut one, with what the shield maker needs to know of it."""
    q = motifs.CUT.get((h, row, n), {}); role = q.get('role', ROLE.get(row)); free = role in shield_parts.FREE
    out = dict(name=n, home=h, row=row, note=note, role=role)
    if role in ('border', 'band'):                                                          # its unit, and a few of them in a row for its tile
        P = q['P']; out.update(kind='strip', P=round(P, 4), plain=q['plain'], plant=q['plant'], repeat=q['repeat'], detail=q['detail'], thick=q['thick'], deep=round(q['T'], 2))
        if q.get('stem'): out['stem'] = q['stem']
        if q.get('tip') is not None: out['foot'], out['tip'] = (strip_path(q[k], P, 1)[0] for k in ('foot', 'tip'))      # a branch's first unit and its end
        out['ud'], out['uw'] = strip_path(g.g, P, 1); out['d'], out['w'] = ring_path(g.g, P, q['repeat'])
    else:
        rings, w, u = outlines(g, 'sign' if free else 'whole'); out.update(kind='sign' if free else 'whole', w=w, d=path(rings))
        if not free: out['u'] = round(u, 2)
    if free:
        y0, y1 = g.g.bounds[1], g.g.bounds[3]; turns = shield_parts.radial(g.g)
        out.update(radial=turns, stroke=round(2 * g.g.area / g.g.length / (y1 - y0), 4), fine=finest(g.g), core=shield_parts.core(g.g), round=shield_parts.roundish(g.g),
                   turns=bool(turns or q.get('turned') or q.get('flips') and not LIVING.get(q.get('src')) or role == 'decoration' and any(t in n.lower() for t in shield_parts.TURNING)))
        if role == 'decoration' and g.g.area > .97 * math.pi / 4 * (y1 - y0) ** 2 and shield_parts.roundish(g.g): out['dot'] = True      # a bare dot is no symbol
    if free and out['round']:                                          # a sign left open in a dark disc
        big = max(shield_parts.polys(g.g), key=lambda p: p.area); disc = math.pi / 4 * (y1 - y0) ** 2
        if big.area > .45 * disc and big.interiors and turns < 10 or big.area > .62 * disc: out['disc'] = True
    for k in ('only', 'fixed', 'split', 'extra', 'fit', 'src'):
        if q.get(k): out[k] = q[k]
    if q: L = motifs.LAYOUTS.get(q.get('src')); out.update(family=L['family'] if L else 'round', aspect=round(L['aspect'], 3) if L else 1)
    return out
LIVING = {t['name']: t.get('living') for t in made}
new = [piece(h, row, n, note, g) for (h, row, n), (note, g) in motifs.M.items()]
assert not {(t['home'], t['name']) for t in new} & {(h, t['name']) for t in made for h in t['homes']}, 'a new one has the name of a symbol in its home'
json.dump(new, open(f'{OUT}/motifs.json', 'w'), ensure_ascii=False, separators=(',', ':'))
def inks(L):
    """Each part's own ink of the drawing, in the drawing's box (the unit maker draws the symbol taken apart from these), and how a point of the
    shield maker's circle (radius 50 = half the shield's height) lands in that box: [scale, x, y]."""
    box = box_of(L['bounds'], 'sign' if L['sign'] else 'whole'); k = HIGH / box[3]; hh = L['hh']      # hh: half the height the parts were measured in
    return dict(inks={lab: path(rings_in(g, box, k, .045)) for lab, g in L['taken'].items()}, to=[round(hh / 50 * k, 4), round(-box[0] * k, 1), round(-box[1] * k, 1)])
layouts = [dict(name=n, family=L['family'], aspect=round(L['aspect'], 3), split=L['split'], inner=round(L['inner'], 3), sign=L['sign'], bands=L['bands'], **inks(L),
                **(dict(zip(('lines', 'lw', 'u'), (lambda o: (path(o[0]), o[1], round(o[2], 2)))(outlines(motifs.G(L['lines']), 'whole')))) if L['lines'] is not None else {}),
                parts=[{k: v for k, v in q.items() if k not in shield_parts.STRIP} for q in L['parts']]) for n, L in motifs.LAYOUTS.items()]
json.dump(layouts, open(f'{OUT}/layouts.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(made), 'symbols', len(new), 'new ones', round(os.path.getsize(f'{OUT}/symbols.json') / 1e6, 2), 'MB')
