#!/usr/bin/env python3
"""Every helmet on the page he judges is a copy: cut out of the original, ONE scale for everything, moved, and only the parts he ordered changed (helmet_orders.json).
The page holds the original and ours. The scale and the move that fit best are found; then every spot of ours must lie on the scaled original.
An ordered part may differ only the way he ordered it (PARTS). Not seen by this check: a piece that is missing, and an order that was not carried out.
python3 helmet_copy.py page.html [numbers]"""
import base64, itertools, json, multiprocessing, os, sys
import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree
OFF = .003      # how far (metres) a spot may lie off the original: the width of a clean cut
STRAY = .02     # the share of spots that may lie further off: the cut edge itself
FEWER = .010    # how far a knob, crest or feather may lie off, because it may have fewer triangles
ORDERS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'helmet_orders.json')
METAL, CHEEK, NOSE, HAIR, TOP = range(5)   # what a piece is ("q" on the page)
PARTS = {   # what he may order -> how that part may differ
    'front rim': 'the low front of the metal: further out', 'neck guard': 'the low back of the metal: further out or in', 'lower back': 'the low back of the metal: further down',
    'plumes': 'crests, plumes, feathers: each its own size, with fewer triangles', 'metal on top': 'knobs, metal under a plume, antennas: each its own size, with fewer triangles', 'nose guard': 'the nose guard: its own size',
    'nose guard shape': 'nose guard or mask: any shape', 'face opening': 'the low front of the metal: any shape', 'cloth': 'the low part of the metal: any shape', 'tail': 'the back of the metal: any shape',
    'soft tip': 'the upper part of the metal: further forward', 'front ridge': 'the middle of the forehead: further out', 'own width and length': 'one scale each for width, length and height', 'new feathers': 'feathers and hair: any shape'}
def triangles(s): return np.frombuffer(base64.b64decode(s), np.int16).reshape(-1, 3, 3) / 8000
def spots(T, step):
    """points spread evenly over the triangles"""
    out = []
    for t in T:
        n = max(1, int(np.ceil(max(np.linalg.norm(t[i] - t[i - 1]) for i in range(3)) / step)))
        out += [(t[0] * a + t[1] * b + t[2] * (n - a - b)) / n for a in range(n + 1) for b in range(n + 1 - a)]
    return np.array(out)
def off_the_copy(tree, c, ours, apart=False, near=None):
    """the best scale (three with apart) and move, and how far every spot of ours is then from the original; near: start there and stay near it"""
    few = ours[:: max(1, len(ours) // 500)]; best = None; n = 3 if apart else 1
    def back(q, S): return (S - [0, q[n], q[n + 1]] - c) / q[:n] + c
    def far(q, S): return tree.query(back(q, S))[0] * np.min(q[:n])
    def cost(q):
        if q[:n].min() < .5 or q[:n].max() > (2 if near is None else 3 * near[0]): return 9
        if near is not None and (q[:n].min() < .95 * near[0] or np.linalg.norm(back(q, few).mean(0) - ((few - [0, *near[1:]] - c) / near[0] + c).mean(0)) > .04): return 9
        return np.minimum(far(q, few), .02).mean()
    starts = [[k] * n + [0, z] for k in (1.0, 1.1, 1.2, 1.3) for z in (-.05, 0, .05)] if near is None else [[near[0] * g] * n + list(near[1:] + (1 - g) * (few.mean(0) - c)[1:]) for g in (1, 1.25, 1.5)]
    for x in starts:
        x = np.array(x, float); r = minimize(cost, x, method='Nelder-Mead', options=dict(maxiter=160 * n, initial_simplex=np.vstack([x, x + np.diag([.05] * n + [.03, .03])])))
        if best is None or r.fun < best.fun: best = r
    return best.x, far(best.x, ours)
def moved_back(S, mid, ways):
    """the spots moved back by every mix of the ordered ways; out: from the middle outwards, down, forward (each: how far, metres)"""
    u = S - mid; u[:, 2] = 0; u /= np.maximum(np.linalg.norm(u, axis=1), 1e-6)[:, None]
    for steps in itertools.product(*[np.arange(a, b + 1e-6, .005) for a, b in ways.values()]):
        T = S.copy()
        for w, t in zip(ways, steps): T = T - (u * t if w == 'out' else np.array([0, 0, -t]) if w == 'down' else np.array([0, t, 0]))
        yield T
def off_the_metal(S, metal, far, d, order):
    """how far the spots of a metal piece are off, after what he ordered is taken back"""
    d = d.copy(); lo, hi = metal.min(0), metal.max(0); mid = (lo + hi) / 2; low = S[:, 2] < lo[2] + .45 * (hi - lo)[2]; back = S[:, 1] < mid[1]
    for part, k in (('face opening', low & ~back), ('cloth', low), ('tail', back)):
        if part in order: d[k] = 0
    ways = [(low & ~back, {'out': (-.005, .08)} if 'front rim' in order else {}), (low & back, {**({'out': (-.03, .08)} if 'neck guard' in order else {}), **({'down': (0, .06)} if 'lower back' in order else {})}),
            (S[:, 2] > lo[2] + .6 * (hi - lo)[2], {'forward': (0, .06)} if 'soft tip' in order else {}), (~low & ~back & (abs(S[:, 0]) < .03), {'out': (0, .03)} if 'front ridge' in order else {})]
    for k, way in ways:
        k = k & (d > OFF)
        if way and k.any(): d[k] = np.min([far(T) for T in moved_back(S[k], mid, way)], 0)
    return d
def check(h, order):
    """None when it is a copy with only the ordered parts changed, else what is not"""
    A = spots(triangles(h['op']), .004); tree = cKDTree(A); c = A.mean(0); parts = [spots(triangles(p['p']), .008) for p in h['parts']]; kind = [p['q'] for p in h['parts']]
    held = [i for i, k in enumerate(kind) if not (k == HAIR and {'plumes', 'new feathers'} & set(order) or k == TOP and 'metal on top' in order or k == NOSE and {'nose guard', 'nose guard shape'} & set(order))]
    base = np.vstack([parts[i] for i in held if kind[i] == METAL] or parts); q, _ = off_the_copy(tree, c, base, 'own width and length' in order); n = len(q) - 2; far = lambda S: tree.query((S - [0, q[n], q[n + 1]] - c) / q[:n] + c)[0] * q[:n].min(); bad = []
    for i, S in enumerate(parts):
        k = kind[i]; most = OFF
        if k == HAIR and 'new feathers' in order or k == NOSE and 'nose guard shape' in order: continue
        d = far(S)
        if k == METAL: d = off_the_metal(S, base, far, d, order)
        elif i not in held and (d > OFF + .002).mean() > STRAY: d = off_the_copy(tree, c, S, True, np.array([q[:n].mean(), *q[n:]]))[1]; most = FEWER if k != NOSE else OFF
        wrong = d > most + .002                                                          # the spots of the original are 4 mm apart
        if wrong.mean() > STRAY: bad.append('%d%% of its %s, up to %d mm' % (100 * wrong.mean(), ('metal', 'cheek guard', 'nose guard or mask', 'crest or feather', 'metal on top')[k], 1000 * d.max()))
    return 'not the original: ' + '; '.join(bad) + ' (scale %s)' % ' '.join('%.2f' % x for x in q[:n]) if bad else None
def ordered(orders, number):
    """what he ordered for this helmet: for all, for this one, less what he refused on it"""
    return [p for p in orders['all'] + orders['helmets'].get(number, []) if p not in orders['refused'].get(number, [])]
def page(text):
    i = text.index('const D=') + 8; return json.JSONDecoder().raw_decode(text[i:])[0]
def refusals(text, only=()):
    orders = json.load(open(ORDERS, encoding='utf-8'))
    assert all(p in PARTS for v in [orders['all'], *orders['helmets'].values(), *orders['refused'].values()] for p in v), 'helmet_orders.json names an unknown part'
    H = [h for h in page(text)['h'] if not only or h['name'].split()[0] in only]; N = [h['name'].split()[0] for h in H]
    with multiprocessing.Pool() as pool: found = pool.starmap(check, [(h, ordered(orders, n)) for n, h in zip(N, H)])
    return ['helmet %s: %s' % (n, r) for n, r in zip(N, found) if r]
if __name__ == '__main__':
    bad = refusals(open(sys.argv[1], encoding='utf-8').read(), sys.argv[2:])
    print('\n'.join(bad) or 'every helmet is a copy'); sys.exit(bool(bad))
