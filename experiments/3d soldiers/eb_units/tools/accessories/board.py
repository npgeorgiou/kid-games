"""A shield's board made anew, whole: the mod's boards are sheets torn by the paint cut (gaps, slivers, doubled layers), with bosses that hang in the air.

1. Outline: every sheet of the board laid flat, as one shape, with its long axis (or its axis of symmetry) upright and left and right alike.
2. Surface: the height of the mod's uncut board under rings of that outline; the outer side, and an inner side THICK behind it, and the edge between them.
3. The loose parts sit on it: the boss (or spine) in the middle, its rim laid on the surface; the grip in the middle behind, touching it; what lies beside the board goes, and so does the mod's own edge.
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from shapely import affinity
from shapely.geometry import LineString, MultiPoint, Point, Polygon
from shapely.ops import unary_union
from comp import comps
THICK, ROUND, STEP = 1.5 * 2 * .0173 - .01, 1.06, 5                                                  # board thickness (m): one and a half of the soldier's eyes (bake_fabric.py) less 1 cm, his numbers; longer than wide by less than this is a round shield; degrees between the rim's samples
RINGS = [(1, .5), (1, .85, .5), (1, .85, .6, .3), (1, .92, .8, .6, .4, .2)]          # shares of the outline that get a ring of points: the first set that follows the surface within CLOSE
CLOSE = .008
parts = lambda F, P: [np.array(c) for c in comps(type('o', (), dict(p=[tuple(x) for x in P], f=[tuple(x) for x in F])))]
def flat_area(P, c): T = P[c][:, :, :2]; a, b = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; return abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum() / 2
def normal(P, F): N = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); return np.linalg.eigh(N.T @ N)[1][:, 2]
def biggest(g): return Polygon(max(getattr(g, 'geoms', [g]), key=lambda p: p.area).exterior)
def upright(g):
    """The turn (degrees) that stands the outline up, and whether it is long. Long: its long axis (second moments of the area), the broader end up.
    Else the axis it is most alike on both sides of, if one stands out, a notch (crescent) up; else none."""
    x0, y0, x1, y1 = g.bounds; xs, ys = np.meshgrid(np.linspace(x0, x1, 80), np.linspace(y0, y1, 80)); q = np.array([(x, y) for x, y in zip(xs.ravel(), ys.ravel()) if g.contains(Point(x, y))]); q -= q.mean(0)
    w, v = np.linalg.eigh(q.T @ q); turn = lambda a: affinity.rotate(g, a, origin=(0, 0)); shift = lambda t: t.centroid.y - (t.bounds[1] + t.bounds[3]) / 2; high = lambda t: t.bounds[3] - t.bounds[1]
    def alike(a): t = turn(a); m = affinity.scale(t, -1, 1, origin=t.centroid); return t.intersection(m).area / t.union(m).area
    A = np.arange(0, 180, 3); s = [alike(a) for a in A]; a = 90 - np.degrees(np.arctan2(v[1, 1], v[0, 1]))
    if w[1] > ROUND ** 2 * w[0] and alike(a) > max(s) - .05:
        return (a + 180 if shift(turn(a)) < -.01 * high(turn(a)) else a), True
    a = A[int(np.argmax(s))]
    if max(s) - min(s) < .06: return 0., False
    return (a + 180 if shift(turn(a)) > .01 * high(turn(a)) else a), False
def rebuild(P, F, small, whole, up):
    """P, F: the board's painted sheets; whole: (P, F) of the uncut board; small: (P, F) of the loose parts. The outer side looks to +z, the arm is stretched out.
    up: roughly the way up of a round shield. Returns points, triangles, side (1 outer, -1 inner, 3 edge, 2 boss, 0 grip) and the frame: middle (on the inner side), right, up, out."""
    n = normal(*whole); n = n * np.sign(n[2]); u = up - n * (up @ n); u /= np.linalg.norm(u); a = np.cross(u, n); M = np.stack([a, u, n]); flat = lambda X: X @ M.T
    g = lambda P, F: unary_union([t for t in (Polygon(q).buffer(.004) for q in flat(P)[F][:, :, :2]) if t.area > 0]); g = biggest(g(P, F).buffer(.02).buffer(-.054, join_style='mitre').buffer(.03, join_style='mitre'))
    c = g.centroid; g = affinity.translate(g, -c.x, -c.y); t, long = upright(g); g = affinity.rotate(g, t, origin=(0, 0)); r = np.radians(t); Z = np.array([[np.cos(r), -np.sin(r), 0], [np.sin(r), np.cos(r), 0], [0, 0, 1]])
    M = Z @ M; x0, y0, x1, y1 = g.bounds; o = np.array([c.x, c.y, 0]) @ Z.T + [(x0 + x1) / 2, (y0 + y1) / 2, 0]; put = lambda X: X @ M.T - o; g = affinity.translate(g, -(x0 + x1) / 2, -(y0 + y1) / 2)
    # rim: how far it reaches in each direction from a point well inside, left and right averaged
    mid = 0. if g.buffer(-.03).contains(Point(0, 0)) else min((y for y in np.linspace(g.bounds[1], g.bounds[3], 60) if g.contains(Point(0, y))), key=lambda y: -g.exterior.distance(Point(0, y)))
    A = np.radians(np.arange(0, 360, STEP) + 90.); far = lambda s: np.array([max(Point(0, mid).distance(Point(p)) for p in np.concatenate([np.array(q.coords) for q in getattr(h, 'geoms', [h])])) if not (h := LineString([(0, mid), (s * 3 * np.cos(b), mid + 3 * np.sin(b))]).intersection(g)).is_empty else 0 for b in A])
    R = (far(1) + far(-1)) / 2; rim = np.stack([R * np.cos(A), mid + R * np.sin(A)], 1); q = np.array(Polygon(rim).simplify(.004).exterior.coords)[:-1]
    q = q[np.argsort((np.arctan2(q[:, 1] - mid, q[:, 0]) - np.pi / 2) % (2 * np.pi))]; w = []
    for i in range(len(q)):                                                          # no rim edge longer than a fifth of the shield
        k = int(np.ceil(np.linalg.norm(q[(i + 1) % len(q)] - q[i]) / (.2 * (y1 - y0)))); w += [q[i] + (q[(i + 1) % len(q)] - q[i]) * j / k for j in range(k)]
    q = np.array(w); m = len(q); W = put(whole[0]); tree = BVHTree.FromPolygons([Vector(p) for p in W], [tuple(map(int, f)) for f in whole[1]])
    def height(x, y):
        """The outer surface there, left and right averaged; beyond the mod's board, its nearest point."""
        z = [h[0][2] if (h := tree.ray_cast(Vector((s * x, y, 5)), Vector((0, 0, -1))))[0] is not None else tree.find_nearest(Vector((s * x, y, 0)))[0][2] for s in (1, -1)]; return sum(z) / 2
    ring = lambda s: np.array([[x * s, mid + (y - mid) * s, height(x * min(s, .98), mid + (y - mid) * min(s, .98))] for x, y in q])
    for shares in RINGS:
        S = [ring(s) for s in shares]; tip = [0, mid, height(0, mid)]; L = [*S, np.tile(tip, (m, 1))]; s_ = [*shares, 0]
        if max(abs(ring((s_[i] + s_[i + 1]) / 2)[:, 2] - (L[i][:, 2] + L[i + 1][:, 2]) / 2).max() for i in range(len(S))) < CLOSE: break
    V = np.concatenate([*S, [tip]]); k = len(S); T = []
    for i in range(k - 1):
        for j in range(m): a_, b_ = i * m + j, i * m + (j + 1) % m; T += [[a_, b_, b_ + m], [a_, b_ + m, a_ + m]]
    T += [[(k - 1) * m + j, (k - 1) * m + (j + 1) % m, k * m] for j in range(m)]; T = np.array(T); N_ = np.zeros_like(V); [np.add.at(N_, T[:, c], np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])) for c in range(3)]; back = V - N_ / np.linalg.norm(N_, axis=1, keepdims=True) * THICK
    I = T[:, ::-1] + len(V); j = np.arange(m); nxt = (j + 1) % m; W_ = np.concatenate([np.stack([j, j + len(V), nxt + len(V)], 1), np.stack([j, nxt + len(V), nxt], 1)])
    V = np.concatenate([V, back]); G = [T[:, ::-1], I[:, ::-1], W_[:, ::-1]]; side = [np.ones(len(T), int), -np.ones(len(I), int), np.full(len(W_), 3)]; Pts, N = [V], len(V)
    # the loose parts (triangles are wound the mod's way, clockwise from outside: 5_build turns them)
    X, f = put(small[0]), np.asarray(small[1]); C = parts(f, X.round(4)) if len(f) else []; box = lambda c: (X[np.unique(c)].min(0), X[np.unique(c)].max(0)); H = y1 - y0
    C = [c for c in C if g.buffer(.01).contains(Point(*X[np.unique(c)].mean(0)[:2])) and np.ptp(X[np.unique(c)], 0).max() < 1.02 * H and not (np.ptp(X[np.unique(c)], 0)[:2] > .8 * np.array([x1 - x0, H])).all() and len(c) > 1]
    above = lambda c: (lambda p: np.mean([z - height(x, y) for x, y, z in p]))(X[np.unique(c)])
    for front in (True, False):
        mine = [c for c in C if (above(c) > -.007) == front and abs(above(c)) < .25]
        near = [c for c in mine if np.abs(sum(box(c)) / 2)[:2].max() < H / 4]
        if near: b = min(near, key=lambda c: np.linalg.norm(sum(box(c))[:2]) - (flat_area(X, c) if front else 0) * 9); at = sum(box(b)) / 2 * [1, 1, 0]
        for c in mine:
            v = np.unique(c); p = X[v] - (at if near else 0); e = c[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2); _, inv, cnt = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); open_ = np.isin(v, e[cnt[inv.ravel()] == 1])
            if front and open_.any() and not open_.all():                            # its rim on the surface, the rest along with the nearest of the rim
                dz = np.array([height(x, y) - .002 - z for x, y, z in p[open_]]); D = np.linalg.norm(p[:, None, :2] - p[open_][None, :, :2], axis=2); w = np.exp(-(D / .04) ** 2) + 1e-9; dz_ = w @ dz / w.sum(1); dz_[open_] = dz; p[:, 2] += dz_
            elif front: p[:, 2] += max(height(x, y) - .002 - z for x, y, z in p[p[:, 2] <= np.quantile(p[:, 2], .3)])
            else: p[:, 2] += min(height(x, y) - THICK - z for x, y, z in p[p[:, 2] >= np.quantile(p[:, 2], .8)])
            if not g.buffer(.02).contains(MultiPoint(p[:, :2])): continue
            mp = np.zeros(len(X), int); mp[v] = np.arange(len(v)); Pts.append(p); G.append(mp[c] + N); side.append(np.full(len(c), 2 if front else 0)); N += len(v)
    V = np.concatenate(Pts); start = np.array([0, 0, height(0, 0) - THICK]); return V - start, np.concatenate(G), np.concatenate(side), (y1 - y0, x1 - x0)
