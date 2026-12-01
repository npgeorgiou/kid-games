#!/usr/bin/env python3
"""Cuts each tool to its distinct brushes (owner 1 Dec: at most 50 a tool, whole packs kept where they can be, David Revoy's first) from what
tools/brush_sheet.py painted.

  python3 pick_brushes.py <sheet folder>       rewrites krita/candidates/list.json: the kept brushes, each with its size factor

1. Out: brushes that painted nothing, paint black whatever the colour, or spread far wider than the chosen size.
2. Size: the band holding 90% of a slow stroke's paint, against the chosen size, gives the factor that paints it that wide.
3. Basic is no tool of its own (owner 1 Dec): each basic brush goes to the tool of the brush it paints most like.
4. Distinct: two brushes are alike when their four strokes (slow, fast, a third of a bucket, yellow over blue) differ little; two at least as alike
   as the pair he named are one brush. Packs go in order (David Revoy's first, then the pack with the most brushes in the tool), and a brush is
   kept only if it is unlike every brush kept so far, with the likeness allowed the smallest that leaves at most 50."""
import json, pathlib, re, sys
here = pathlib.Path(__file__).resolve().parent.parent
LIST = here / 'krita' / 'candidates' / 'list.json'
SIZE, MAX = 56, 50  # the middle size the sheet painted at (diameter), the most brushes a tool keeps
ALIKE = ('Krita-4-Default-Resources/j)_Watercolor_Fringe', 'Deevad-deevad-krita-brushpresets/deevad 3d watercolor')  # owner 1 Dec: these two look the same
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
def dist(a, b): return sum(abs(x - y) for x, y in zip(a, b)) / len(a)
vec, info, gone = {}, {}, {}
for tool, brushes in tools:
    f = sheets / (re.sub(r'[^A-Za-z]', '_', tool) + '.json'); sheet = json.loads(f.read_text()) if f.exists() else {}
    for d, pack, name, *_ in brushes:
        k, s = d + '/' + name, sheet.get(d + '/' + name)
        why = 'nothing' if not s or 'error' in s or not s['mean'] or not s['width'] else 'black' if max(s['mean']) < 70 else 'too wide' if s['width'] > 4 * SIZE else None
        if why: gone.setdefault(tool, {}).setdefault(why, 0); gone[tool][why] += 1; continue
        vec[k] = [v for g in ('slow', 'fast', 'third', 'mix') for v in traits(s['grid'][g])]
        info[k] = [d, pack, name, round(min(3, max(0.2, SIZE / s['width'])), 2), tool]
n = len(next(iter(vec.values())))  # each trait in units of its own spread over all brushes, so no one trait decides
for i in range(n):
    col = [v[i] for v in vec.values()]; mu = sum(col) / len(col); sd = (sum((x - mu) ** 2 for x in col) / len(col)) ** 0.5 or 1
    for v in vec.values(): v[i] = (v[i] - mu) / sd
floor = dist(vec[ALIKE[0]], vec[ALIKE[1]]) * 1.05 if all(a in vec for a in ALIKE) else 0.0
others = [k for k in vec if info[k][4] != 'Basic']
for k in [k for k in vec if info[k][4] == 'Basic']:  # part 3
    info[k][4] = info[min(others, key=lambda o: dist(vec[k], vec[o]))][4]
out, report = [], ['two brushes are one when they differ by under %.4f' % floor]
for tool, _ in tools:
    if tool == 'Basic': continue
    mine = [k for k in vec if info[k][4] == tool]
    packs = sorted({info[k][1] for k in mine}, key=lambda p: (FIRST not in p.lower(), -sum(1 for k in mine if info[k][1] == p)))
    order = [k for p in packs for k in mine if info[k][1] == p]
    def pick(limit):
        kept = []
        for k in order:
            if all(dist(vec[k], vec[o]) > limit for o in kept): kept.append(k)
        return kept
    lo, hi = floor, max(floor, 3.0)
    if len(pick(floor)) <= MAX: kept = pick(floor)
    else:
        for _ in range(16):  # the smallest likeness limit that keeps at most MAX
            mid = (lo + hi) / 2
            if len(pick(mid)) > MAX: lo = mid
            else: hi = mid
        kept = pick(hi)
    out.append([tool, [info[k][:4] for k in kept]])
    report.append('%s: %d of %d kept (out: %s)' % (tool, len(kept), len(mine), ', '.join('%d %s' % (v, w) for w, v in gone.get(tool, {}).items()) or 'none'))
LIST.write_text(json.dumps(out, ensure_ascii=False, indent=0))
print('\n'.join(report))
