#!/usr/bin/env python3
"""Cuts each tool to its distinct brushes (owner 1 Dec: at most 50 a tool, whole packs kept where they can be) from what tools/brush_sheet.py painted.

  python3 pick_brushes.py <sheet folder>       rewrites krita/candidates/list.json: the kept brushes, each with its size fix

1. Out: brushes that painted nothing, paint black whatever the colour, or paint far wider than the chosen size (elements too big).
2. Size: each brush's slow stroke against the chosen size gives the factor that makes it paint that wide.
3. Distinct: two brushes are alike when their four strokes (slow, fast, a third of a bucket, yellow over blue) differ little. Packs go in order,
   the pack with the most brushes in the tool first, and a brush is kept only if it is unlike every brush kept so far; the likeness allowed is the
   smallest that leaves at most 50."""
import json, pathlib, re, sys
here = pathlib.Path(__file__).resolve().parent.parent
LIST = here / 'krita' / 'candidates' / 'list.json'
SIZE, MAX = 56, 50  # the middle size the sheet painted at (diameter), the most brushes a tool keeps
sheets = pathlib.Path(sys.argv[1])
tools = json.loads(LIST.read_text())
out, report = [], []
for tool, brushes in tools:
    f = sheets / (re.sub(r'[^A-Za-z]', '_', tool) + '.json')
    if not f.exists(): out.append([tool, brushes]); report.append('%s: not painted, kept as it was' % tool); continue
    sheet = json.loads(f.read_text())
    good, gone = [], {'nothing': 0, 'black': 0, 'too big': 0}
    for d, pack, name, *_ in brushes:
        s = sheet.get(d + '/' + name)
        if not s or 'error' in s or not s['mean'] or not s['width']: gone['nothing'] += 1; continue
        if max(s['mean']) < 70: gone['black'] += 1; continue
        if s['width'] > 3 * SIZE: gone['too big'] += 1; continue
        vec = [v / 255 for k in ('slow', 'fast', 'third', 'mix') for v in s['grid'][k]]
        good.append((d, pack, name, round(min(3, max(0.3, SIZE / s['width'])), 2), vec))
    packs = sorted({g[1] for g in good}, key=lambda p: -sum(1 for g in good if g[1] == p))
    order = [g for p in packs for g in good if g[1] == p]
    def pick(limit):
        kept = []
        for g in order:
            if all(sum(abs(a - b) for a, b in zip(g[4], k[4])) / len(g[4]) > limit for k in kept): kept.append(g)
        return kept
    lo, hi = 0.0, 0.5
    for _ in range(20):  # the smallest likeness limit that keeps at most MAX
        mid = (lo + hi) / 2
        if len(pick(mid)) > MAX: lo = mid
        else: hi = mid
    kept = pick(hi) if len(pick(0.0)) > MAX else pick(0.0)
    keep = {(k[0], k[2]): k[3] for k in kept}
    out.append([tool, [[d, p, n, keep[(d, n)]] for d, p, n, *_ in brushes if (d, n) in keep]])
    report.append('%s: %d of %d kept (out: %s)' % (tool, len(kept), len(brushes), ', '.join('%d %s' % (v, k) for k, v in gone.items() if v) or 'none'))
LIST.write_text(json.dumps(out, ensure_ascii=False, indent=0))
print('\n'.join(report))
