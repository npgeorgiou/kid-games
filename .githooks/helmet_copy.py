#!/usr/bin/env python3
"""Every helmet on the page he judges is a plain copy: cut out of the original, ONE scale for everything, moved, nothing else.
The page holds the original and ours. The scale and the move that fit best are found; then every spot of ours must lie on the scaled original.
A helmet may differ only in the part he ordered changed (helmet_orders.json: his number -> parts). Not seen by this check: a piece that is missing.
python3 helmet_copy.py page.html [numbers]"""
import base64, json, multiprocessing, os, sys
import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree
OFF = .003      # how far (metres) a spot may lie off the original: the width of a clean cut
STRAY = .02     # the share of spots that may lie further off: the cut edge itself
ORDERS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'helmet_orders.json')
PARTS = ('neck guard', 'front rim', 'metal under the plume', 'plume')
def triangles(s): return np.frombuffer(base64.b64decode(s), np.int16).reshape(-1, 3, 3) / 8000
def spots(T, step):
    """points spread evenly over the triangles"""
    out = []
    for t in T:
        n = max(1, int(np.ceil(max(np.linalg.norm(t[i] - t[i - 1]) for i in range(3)) / step)))
        out += [(t[0] * a + t[1] * b + t[2] * (n - a - b)) / n for a in range(n + 1) for b in range(n + 1 - a)]
    return np.array(out)
def part_of(parts, tops):
    """which part of the helmet every spot belongs to; None: the helmet itself"""
    metal = parts[0]; low = metal[:, 2].min() + .45 * np.ptp(metal[:, 2]); mid = (metal[:, 1].min() + metal[:, 1].max()) / 2; out = []
    for i, p in enumerate(parts):
        for q in p:
            out.append(('neck guard' if q[1] < mid else 'front rim') if i == 0 and q[2] < low else None if i == 0 else 'plume' if tops[i] else 'metal under the plume' if p[:, 2].mean() > low else None)
    return np.array(out, object)
def off_the_copy(original, ours):
    """the best single scale and move, and how far every spot of ours is then from the original"""
    A = spots(original, .004); tree = cKDTree(A); c = A.mean(0); best = None
    few = ours[:: max(1, len(ours) // 500)]
    def far(q, S): return tree.query((S - [0, q[1], q[2]] - c) / q[0] + c)[0] * q[0]
    def cost(q): return np.minimum(far(q, few), .02).mean() if .5 < q[0] < 2 else 9
    for k in (1.0, 1.1, 1.2, 1.3):
        for z in (-.05, 0, .05):
            x = np.array([k, 0, z]); r = minimize(cost, x, method='Nelder-Mead', options=dict(maxiter=160, initial_simplex=np.vstack([x, x + np.diag([.05, .03, .03])])))
            if best is None or r.fun < best.fun: best = r
    return best.x[0], far(best.x, ours)
def check(h, ordered):
    """None when it is a copy, else what is not"""
    parts = [spots(triangles(p['p']), .008) for p in h['parts']]
    k, d = off_the_copy(triangles(h['op']), np.vstack(parts)); part = part_of(parts, [p['c'] for p in h['parts']])
    held = np.array([p not in ordered for p in part]); bad = held & (d > OFF + .002)     # the spots of the original are 4 mm apart
    of = np.repeat(np.arange(len(parts)), [len(p) for p in parts])                       # every piece by itself, so that a small made-up one is seen
    if all(bad[of == i].sum() <= STRAY * held[of == i].sum() for i in range(len(parts))): return None
    return '%d%% of it is not the original, up to %d mm off (scale %.2f)' % (100 * bad.sum() / held.sum(), 1000 * d[held].max(), k)
def page(text):
    i = text.index('const D=') + 8; return json.JSONDecoder().raw_decode(text[i:])[0]
def refusals(text, only=()):
    orders = json.load(open(ORDERS, encoding='utf-8'))
    assert all(p in PARTS for v in orders.values() for p in v), 'helmet_orders.json names an unknown part'
    H = [h for h in page(text)['h'] if not only or h['name'].split()[0] in only]; N = [h['name'].split()[0] for h in H]
    with multiprocessing.Pool() as pool: found = pool.starmap(check, [(h, orders.get(n, [])) for n, h in zip(N, H)])
    return ['helmet %s: %s' % (n, r) for n, r in zip(N, found) if r]
if __name__ == '__main__':
    bad = refusals(open(sys.argv[1], encoding='utf-8').read(), sys.argv[2:])
    print('\n'.join(bad) or 'every helmet is a copy'); sys.exit(bool(bad))
