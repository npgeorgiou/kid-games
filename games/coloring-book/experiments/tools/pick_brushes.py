#!/usr/bin/env python3
"""Cuts each tool to its distinct brushes (owner 1 Dec: at most 50 a tool, whole packs kept where they can be, David Revoy's first) from what
tools/brush_sheet.py painted.

  python3 pick_brushes.py <sheet folder>       rewrites krita/candidates/list.json: the kept brushes, each with its size factor

1. Out: brushes that paint nothing, or black or grey whatever the colour. A faint one lays more paint (opacity and flow raised) until a full bucket paints three quarters solid.
2. Size: at each of the five sizes, the band holding 90% of a slow stroke's paint against that size gives the factor that paints it that wide.
3. Basic is no tool of its own (owner 1 Dec): each basic brush goes to the tool of the brush it paints most like.
4. Distinct: two brushes are alike when their four strokes (slow, fast, a third of a bucket, yellow over blue) differ little; two at least as alike
   as the pair he named are one brush. Packs go in order (David Revoy's first, then the pack with the most brushes in the tool), and a brush is
   kept only if it is unlike every brush kept so far, with the likeness allowed the smallest that leaves at most 50."""
import json, pathlib, re, sys
here = pathlib.Path(__file__).resolve().parent.parent
LIST = here / 'krita' / 'candidates' / 'list.json'
SIZES, MAX = [16, 32, 56, 96, 160], 50  # the five sizes the sheet painted at (diameters), the most brushes a tool keeps
ALIKE = ('Krita-4-Default-Resources/j)_Watercolor_Fringe', 'Deevad-deevad-krita-brushpresets/deevad 3d watercolor')  # owner 1 Dec: these two look the same
SHAPES = {'Stamps', 'Textures', 'Effects', 'Impasto', 'Screentone'}  # owner 1 Dec: keep Memileo's impasto brushes; looked at by hand
FIRST = 'deevad'  # owner 1 Dec: David Revoy's brushes are a staple
sheets = pathlib.Path(sys.argv[1])
tools = json.loads(LIST.read_text())
ROWS, COLS = 27, 91  # the sheet's grid across and along each stroke
def traits(g):  # what a stroke looks like, wherever its dabs fell: its profile across, how much of it is see-through, how it varies along, its colour, its grain
    al = [[g[(r * COLS + c) * 4 + 3] / 255 for c in range(COLS)] for r in range(ROWS)]
    profile = [sum(row) / COLS for row in al]
    cells = [(r, c) for r in range(ROWS) for c in range(COLS) if al[r][c] > 0.05]
    hist = [0] * 8
    for r, c in cells: hist[min(7, int(al[r][c] * 8))] += 1 / max(1, len(cells))
    cols = [sum(al[r][c] for r in range(ROWS)) for c in range(COLS)]; m = sum(cols) / COLS or 1
    along = (sum((v - m) ** 2 for v in cols) / COLS) ** 0.5 / m
    colour = [sum(g[(r * COLS + c) * 4 + i] for r, c in cells) / 255 / max(1, len(cells)) for i in range(3)]
    grain = sum(abs(al[r][c] - al[r][c - 1]) for r, c in cells if c) / max(1, len(cells))
    return profile + hist + [along, grain] + colour
def solid(g):  # how solid the paint it lays is where it paints (grain and gaps do not count), 0..1
    a = [g[i] / 255 for i in range(3, len(g), 4) if g[i] > 12]
    return sum(a) / len(a) if a else 0
def dist(a, b): return sum(abs(x - y) for x, y in zip(a, b)) / len(a)
left = {l.strip() for l in (here / 'krita' / 'candidates' / 'left-out.txt').read_text(encoding='utf-8').splitlines() if l.strip() and not l.startswith('#')}  # brushes taken out by hand, with why
moved = dict(reversed(l.split(' | ', 1)) for l in (here / 'krita' / 'candidates' / 'moved.txt').read_text(encoding='utf-8').splitlines() if ' | ' in l and not l.startswith('#'))  # brush -> the tool it belongs to
vec, info, gone = {}, {}, {}
for tool, brushes in tools:
    f = sheets / (re.sub(r'[^A-Za-z]', '_', tool) + '.json'); sheet = json.loads(f.read_text()) if f.exists() else {}
    for d, pack, name, *_ in brushes:
        k, s = d + '/' + name, sheet.get(d + '/' + name)
        if name.strip() in left: continue
        why = ('nothing' if not s or 'error' in s or not s['mean'] or not all(s['widths']) else
               'black or grey' if s['mean'][2] - max(s['mean'][:2]) < 20 else  # it was given blue: what it paints must be blue
               'nothing to speak of at a full bucket' if solid(s['grid']['slow']) < 0.12 else None)  # owner 1 Dec; paint spread all over is brought inside the circle by the size factor
        if why: gone.setdefault(tool, {}).setdefault(why, 0); gone[tool][why] += 1; continue
        vec[k] = [v for g in ('slow', 'fast', 'third', 'mix') for v in traits(s['grid'][g])]
        info[k] = [d, pack, name, [round(min(5, max(0.1, want / w)), 2) for want, w in zip(SIZES, s['widths'])], round(min(4, max(1, 0.75 / solid(s['grid']['slow']))), 2), moved.get(name, tool)]  # each size's own factor; how much more paint a full bucket lays (owner 1 Dec: faint brushes fixed)
n = len(next(iter(vec.values())))  # each trait in units of its own spread over all brushes, so no one trait decides
for i in range(n):
    col = [v[i] for v in vec.values()]; mu = sum(col) / len(col); sd = (sum((x - mu) ** 2 for x in col) / len(col)) ** 0.5 or 1
    for v in vec.values(): v[i] = (v[i] - mu) / sd
floor = 0.29  # his look-alike pair (Watercolor Fringe and deevad 3d watercolor) measured 0.2765 apart on these traits; both are out now, so the number is kept
others = [k for k in vec if info[k][5] != 'Basic']
for k in [k for k in vec if info[k][5] == 'Basic' and info[k][2] not in moved]:  # part 3 (brushes moved by hand already have their tool)
    info[k][5] = info[min(others, key=lambda o: dist(vec[k], vec[o]))][5]
out, report = [], ['two brushes are one when they differ by under %.4f' % floor]
for tool, _ in tools:
    if tool == 'Basic': continue
    mine = [k for k in vec if info[k][5] == tool]
    packs = sorted({info[k][1] for k in mine}, key=lambda p: (FIRST not in p.lower(), -sum(1 for k in mine if info[k][1] == p)))
    order = [k for p in packs for k in mine if info[k][1] == p]
    def pick(limit):
        kept = []
        for k in order:
            if all(dist(vec[k], vec[o]) > limit for o in kept): kept.append(k)
        return kept
    least = 0.0 if tool in SHAPES else floor  # stamps, textures and effects differ by their shapes, which these traits do not see: only the 50 limit cuts them
    lo, hi = least, max(least, 3.0)
    if len(pick(least)) <= MAX: kept = pick(least)
    else:
        for _ in range(16):  # the smallest likeness limit that keeps at most MAX
            mid = (lo + hi) / 2
            if len(pick(mid)) > MAX: lo = mid
            else: hi = mid
        kept = pick(hi)
    out.append([tool, [info[k][:5] for k in kept]])
    report.append('%s: %d of %d kept (out: %s)' % (tool, len(kept), len(mine), ', '.join('%d %s' % (v, w) for w, v in gone.get(tool, {}).items()) or 'none'))
LIST.write_text(json.dumps(out, ensure_ascii=False, indent=0))
print('\n'.join(report))
