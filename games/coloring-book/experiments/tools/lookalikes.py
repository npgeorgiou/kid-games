#!/usr/bin/env python3
"""Finds look-alike brushes in a tool of the tools page by painting every brush with the owner's two strokes and comparing the pictures (owner 2 Dec).

  python3 lookalikes.py paint <tool> <folder> [page.html]     every brush's picture into <folder> (after build.py; carries on where a stopped run left off)
  python3 lookalikes.py compare <folder> <out.json>            each brush's look-alikes, nearest first

His strokes, at the middle size, from full buckets, on clean paper:
1. Blue: a zigzag from top to bottom, slow at the top (550 px a second, a finger's usual speed) speeding up to 15000 px a second at its end.
2. Yellow: a diagonal crossing it, slowest at the top, fastest (15000 px a second) at the bottom.
Compared: the two pictures blurred to what the eye sees at a glance (colour, where paint lies, how it mixes where they cross) and their grain.
Two brushes are alike when they differ less than ALIKE; one that mixes colours and one that does not are never alike (owner: keep both kinds)."""
import json, pathlib, re, sys, time
here = pathlib.Path(__file__).resolve().parent.parent
SLOW, FAST = 550, 15000  # px a second
ZIGZAG = [(60, 30), (340, 110), (60, 190), (340, 270), (60, 350), (340, 430)]  # blue, top to bottom
DIAGONAL = [(40, 30), (380, 430)]  # yellow, crossing every leg of the zigzag
W, H = 420, 460  # the painted part of the paper
ALIKE = 0.18  # chosen by looking at pairs from 0.05 to 0.6 apart: below this they look the same at a glance
def far(x, y, a, b):  # distance from (x, y) to the line a-b
    (x0, y0), (x1, y1) = a, b; dx, dy = x1 - x0, y1 - y0; t = max(0, min(1, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
    return ((x - x0 - t * dx) ** 2 + (y - y0 - t * dy) ** 2) ** 0.5
def name_of(k): return re.sub(r'[^\w]+', '_', k)
def path(points):  # points 4 px apart along the lines, each with its share of the whole length
    out, total = [], sum(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 for (x0, y0), (x1, y1) in zip(points, points[1:]))
    done = 0
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        d = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5; n = max(1, int(d / 4))
        for i in range(n): out.append((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, (done + d * i / n) / total))
        done += d
    return out + [(points[-1][0], points[-1][1], 1.0)]
def paint(tool, folder, page):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); q = b.new_page(viewport={'width': 1600, 'height': 1000})
        q.goto(page.as_uri(), timeout=600000); q.wait_for_function('window.__kb && __kb.ready', timeout=600000)
        cdp = q.context.new_cdp_session(q); q.click('#f-' + re.sub(r'\W+', '_', tool))
        def stroke(points):  # speed rises evenly along the stroke from SLOW to FAST; real times (a made-up clock reads as a standing finger)
            ox, oy = q.evaluate("()=>__kb.screenOf(0,0)"); pts = path(points); t = time.time()
            for k, (x, y, f) in enumerate(pts):
                if k: t += 4 / (SLOW + (FAST - SLOW) * f)
                cdp.send('Input.dispatchMouseEvent', {'type': 'mousePressed' if k == 0 else 'mouseMoved', 'x': ox + x, 'y': oy + y, 'button': 'left', 'buttons': 1, 'clickCount': 1, 'timestamp': t})
            cdp.send('Input.dispatchMouseEvent', {'type': 'mouseReleased', 'x': ox + pts[-1][0], 'y': oy + pts[-1][1], 'button': 'left', 'buttons': 0, 'clickCount': 1, 'timestamp': t + 0.01})
        brushes = json.loads((here / 'krita' / 'candidates' / 'list.json').read_text())
        for d, pack, name, *_ in dict(brushes)[tool]:
            f = folder / (name_of(d + '/' + name) + '.png')
            if f.exists(): continue
            try:
                q.evaluate("(id)=>{const t=document.getElementById(id);t.scrollIntoView({block:'nearest'});t.click()}", 'p-' + name)
                q.wait_for_function("()=>!__kb.loading()&&!__kb.warming()", timeout=20000)
                q.click('#clear'); q.click('#size-2')
                q.evaluate("(id)=>document.getElementById(id).click()", 'c-1e88e5'); stroke(ZIGZAG)
                q.evaluate("(id)=>document.getElementById(id).click()", 'c-fdd835'); stroke(DIAGONAL)
                q.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r())))")
                ox, oy = q.evaluate("()=>__kb.screenOf(0,0)")
                f.write_bytes(q.screenshot(clip={'x': ox, 'y': oy, 'width': W, 'height': H}))
                print(name[:40], flush=True)
            except Exception as e: print('ERROR', name[:40], str(e)[:100], flush=True)
        b.close()
def compare(folder, out):
    import numpy as np
    from PIL import Image
    pics = {f.stem: np.asarray(Image.open(f).convert('RGB'), dtype=float) / 255 for f in sorted(folder.glob('*.png'))}
    vec, mixes = {}, {}
    for k, p in pics.items():
        look = p.reshape(H // 10, 10, W // 10, 10, 3).mean(axis=(1, 3))  # what the eye sees at a glance
        e = p.mean(axis=2); g = np.abs(np.diff(e, axis=1))[:-1] + np.abs(np.diff(e, axis=0))[:, :-1]  # grain: how much the paint changes from pixel to pixel, both ways, per area
        grain = g[:(H - 1) // 20 * 20, :(W - 1) // 20 * 20].reshape((H - 1) // 20, 20, (W - 1) // 20, 20).mean(axis=(1, 3))
        vec[k] = (look.ravel(), grain.ravel())
        c = np.array([p[int(y), int(x)] for x, y, _ in path(DIAGONAL) if min(far(x, y, a, b) for a, b in zip(ZIGZAG, ZIGZAG[1:])) > 45])  # the yellow where no blue lies under it
        painted = c.max(axis=1) - c.min(axis=1) > 0.25
        mixes[k] = bool(painted.any() and (c[painted, 2] > c[painted, 0]).mean() > 0.15)  # it carries blue it picked up: green or blue there
    sd_look = np.std([v[0] for v in vec.values()]); sd_grain = np.std([v[1] for v in vec.values()])
    def dist(a, b): return float(np.abs(a[0] - b[0]).mean() / sd_look + np.abs(a[1] - b[1]).mean() / sd_grain)
    res = {}
    for k in vec:
        near = sorted((dist(vec[k], vec[o]), o) for o in vec if o != k and mixes[o] == mixes[k])
        res[k] = {'mixes': mixes[k], 'alike': [[o, round(d, 3)] for d, o in near if d < ALIKE], 'nearest': [[o, round(d, 3)] for d, o in near[:3]]}
    pathlib.Path(out).write_text(json.dumps(res, indent=0))
    print('%d brushes, %d with look-alikes, %d mix' % (len(res), sum(1 for v in res.values() if v['alike']), sum(mixes.values())))
if __name__ == '__main__':
    if sys.argv[1] == 'paint': paint(sys.argv[2], pathlib.Path(sys.argv[3]), pathlib.Path(sys.argv[4]) if len(sys.argv) > 4 else here / 'candidates.html')
    else: compare(pathlib.Path(sys.argv[2]), sys.argv[3])
