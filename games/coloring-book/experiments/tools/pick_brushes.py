#!/usr/bin/env python3
"""Marks each brush's near-duplicates on the tools page (owner 1 Dec: every brush back, "mark it as I click it, mark the other buttons") from what
tools/brush_sheet.py painted; every brush stays.

  python3 pick_brushes.py <sheet folder>       rewrites krita/candidates/list.json: each brush with its near-duplicates (its size factors are tools/fit_brushes.py's)

1. Out: only brushes that paint nothing.
2. Near-duplicates: two brushes of one tool are alike when their four strokes (slow, fast, a third of a bucket, yellow over blue) differ less than
   the pair he named as the same (Watercolor Fringe and deevad 3d watercolor). Stamps, textures, effects, impasto and screentone differ by shapes these strokes do not see: none marked."""
import json, pathlib, re, sys
here = pathlib.Path(__file__).resolve().parent.parent
LIST = here / 'krita' / 'candidates' / 'list.json'
SHAPES = {'Stamps', 'Textures', 'Effects', 'Impasto', 'Screentone'}  # owner 1 Dec: keep Memileo's impasto brushes; looked at by hand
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
moved = dict(reversed(l.split(' | ', 1)) for l in (here / 'krita' / 'candidates' / 'moved.txt').read_text(encoding='utf-8').splitlines() if ' | ' in l and not l.startswith('#'))  # brush -> the tool he moved it to
vec, out, gone = {}, [], 0
for tool, brushes in tools:
    f = sheets / (re.sub(r'[^A-Za-z]', '_', tool) + '.json'); sheet = json.loads(f.read_text()) if f.exists() else {}
    for b in brushes:
        s = sheet.get(b[0] + '/' + b[2])
        if s and 'grid' in s and s['mean'] and any(s['widths']): vec[b[0] + '/' + b[2]] = [v for g in ('slow', 'fast', 'third', 'mix') for v in traits(s['grid'][g])]
        elif s: gone += 1; b.append(None)  # painted nothing: out
n = len(next(iter(vec.values())))  # each trait in units of its own spread over all brushes, so no one trait decides
for i in range(n):
    col = [v[i] for v in vec.values()]; mu = sum(col) / len(col); sd = (sum((x - mu) ** 2 for x in col) / len(col)) ** 0.5 or 1
    for v in vec.values(): v[i] = (v[i] - mu) / sd
floor = 0.29  # his look-alike pair (Watercolor Fringe and deevad 3d watercolor) measured 0.2765 apart on these traits
for tool, brushes in tools:
    kept = [b[:4] for b in brushes if b[-1] is not None]
    for b in kept:
        k = b[0] + '/' + b[2]
        b.append([] if tool in SHAPES or k not in vec else [o[0] + '/' + o[2] for o in kept if o is not b and o[0] + '/' + o[2] in vec and dist(vec[k], vec[o[0] + '/' + o[2]]) < floor])
    out.append([tool, kept])
LIST.write_text(json.dumps(out, ensure_ascii=False, indent=0))
print('%d brushes, %d out (paint nothing), %d with near-duplicates' % (sum(len(b) for _, b in out), gone, sum(1 for _, b in out for x in b if x[4])))
