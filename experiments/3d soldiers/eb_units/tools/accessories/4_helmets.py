"""Step 4: helmets, cut off the mod's heads.

1. The whole head of a model is taken (skin, hair, helmet in one mesh) and unrolled around its axis.
2. The mesh that carries the face is cut along the helmet's lower edge (helmet_edges.py); helmets, crests and guards that are parts of their own stay whole, hair and torcs go.
3. See-through paint is cut away (cheek pieces, plumes). Points in the same place are joined and doubled faces go, so the whole helmet can be shaded smooth.
4. The pieces are told apart (decor): what covers the head is the helmet, what stands on it is 'second' (the faction's second colour).
5. The helmet goes onto the user's head by one smooth stretch of the whole (fit: linear programming, the least change that keeps his skin inside), so its shape stays
   the mod's and pieces that touch keep touching; then slits in it are closed (fill) and its loose guards are drawn up to the bowl (join).
"""
import collections, functools, json, os, sys, pickle; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, mapbox_earcut, numpy as np, scipy.sparse as sp
from scipy.optimize import linprog
from scipy.spatial import cKDTree
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union
from lib import *
from comp import comps
from paint import shown, cut, cross
import helmet_edges as HE
BARE = [1,3,15,22,25,29,35,37,41,47,49,55,63,66,69,74,75,76,90,98,110,114,117,120,124,145,19,34,36,54,65,68,71,72,24,116,57,0]   # heads without helmet
AXIS, TOP, BOTTOM, WIDE, HIGH = .01162, .92, .60, 360, 170                       # the unrolled picture that helmet_edges.py uses

def head(i):
    """Everything of model i that sits on its head bone: points, triangles, texture coordinates."""
    m = load(D + FS[i]); k = m.w[7][1] / .659; Ps, Fs, Us, n = [], [], [], 0
    for o in m.meshes:
        if o.rigid is not None and m.names[o.rigid] != 'bone_head': continue
        P, f = np.array(o.p)[:, [0, 2, 1]] / k, np.array(o.f)
        if o.rigid is None:
            hb = np.array([m.names[b] == 'bone_head' for b in o.b]); keep = []
            for c in comps(o):
                c = np.array(c); v = np.unique(c); z = P[v]
                if hb[v].mean() >= .8 or (z[:, 2].min() > .52 and len(c) > 4 and z[:, 2].max() > .72): keep.append(c)
                else: keep.append(c[hb[c].all(1)])
            f = np.concatenate(keep) if keep else f[:0]
        if len(f): Ps.append(P); Fs.append(f + n); Us.append(np.array(o.uv)); n += len(P)
    P, F, U = map(np.concatenate, (Ps, Fs, Us)); v = np.unique(F); mp = np.full(len(P), -1); mp[v] = np.arange(len(v))
    return P[v], mp[F], U[v]
def parts(P, F): return [np.array(c) for c in sorted(comps(type('o', (), dict(p=[tuple(x) for x in P], f=[tuple(x) for x in F]))), key=len, reverse=True)]
def region(i):
    """The helmet's area on the unrolled head."""
    r = unary_union([Polygon([(180, -400)] + HE.EDGE[i] + [(360, -400)]).buffer(0), Polygon(HE.CHEEK.get(i, [])).buffer(0)])
    r = unary_union([r, affinity.scale(r, -1, 1, origin=(180, 0))]).buffer(.01); return unary_union([affinity.translate(r, x, 0) for x in (-360, 0, 360)])
def clip(P, F, uv, g):
    NP, NU, NF = list(P), list(uv), []
    for t in F:
        p = P[t]; th = np.arctan2(p[:, 0], p[:, 1] - AXIS)
        if np.ptp(th) > np.pi: th = np.where(th < 0, th + 2 * np.pi, th)
        if np.hypot(p[:, 0], p[:, 1] - AXIS).min() < .004 or np.ptp(th) > 2.2:    # over the crown or under the chin
            if p[:, 2].mean() > .75: NF.append(t)
            continue
        u = np.stack([(th + np.pi) / (2 * np.pi) * WIDE, (TOP - p[:, 2]) / (TOP - BOTTOM) * HIGH], 1); T = Polygon(u)
        if T.area < .05:
            if g.contains(T.centroid): NF.append(t)
            continue
        x = T.intersection(g)
        if x.area > .97 * T.area: NF.append(t); continue
        if x.area < .04 * T.area: continue
        M = np.linalg.inv(np.array([u[1] - u[0], u[2] - u[0]]).T); side = np.sign(cross(u[1] - u[0], u[2] - u[0]))
        for s in getattr(x, 'geoms', [x]):
            if s.geom_type != 'Polygon' or s.area < .5: continue
            v = np.array(s.exterior.coords)[:-1]; I = mapbox_earcut.triangulate_float64(v, np.array([len(v)], np.uint32)).reshape(-1, 3).astype(int); n = len(NP)
            for q in v: b, c = M @ (q - u[0]); w = np.array([1 - b - c, b, c]); NP.append(w @ p); NU.append(w @ uv[t])
            for a in I:
                e = cross(v[a[1]] - v[a[0]], v[a[2]] - v[a[0]])
                if abs(e) > 1e-3: NF.append((a if e * side > 0 else a[::-1]) + n)
    return np.array(NP), np.array(NF), np.array(NU)
_trees = []
def bare(P, F, near=.008):
    """Which triangles lie on the skin or hair of a bare head."""
    if not _trees:
        for b in BARE: p, f, _ = head(b); _trees.append(BVHTree.FromPolygons([Vector(x) for x in p], [tuple(map(int, t)) for t in f]))
    N = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; out = []
    for f, n in zip(F, N):
        S = [P[f].mean(0), *P[f]]
        out.append(any(all((h := t.find_nearest(Vector(s)))[3] <= near and (k or abs(np.dot(h[1], n)) >= .8) for k, s in enumerate(S)) for t in _trees))
    return np.array(out, bool)
def helmet(i):
    P0, F0, U0 = head(i); units, q = shown(i, U0, F0); PP, FF, UU, n = [], [], [], 0
    if not q: return None                                                         # no unit's paint shows it
    def take(P, F, U, card=False):
        nonlocal n
        if card and len(F): P, F, U = cut(P, F, U, q)                              # cheek pieces, plumes: painted shapes on plain cards
        if len(F): PP.append(P); FF.append(F + n); UU.append(U); n += len(P)
    for k, c in enumerate(parts(P0, F0)):
        v = P0[np.unique(c)]; big = len(c) >= 30 and np.ptp(v[:, 0]) > .09 and np.ptp(v[:, 1]) > .09
        if k in HE.DROP.get(i, ()): continue
        if i in HE.PARTS:
            if not big or k in HE.PARTS[i]: take(P0, c, U0, not big) if v[:, 2].max() >= .68 else None
        elif k in HE.CLIP.get(i, ()) or big and ((v[:, 1] > .10) & (v[:, 2] < .70)).any():                    # the mesh with the face
            if i in HE.GUARD:
                t = P0[c].mean(1); g = (abs(np.arctan2(t[:, 0], t[:, 1] - AXIS)) > 2.) & (t[:, 2] < .76) & ~bare(P0, c); take(P0, c[g], U0); c = c[~g]
            take(*clip(P0, c, U0, region(i)))
        elif v[:, 2].max() >= .68: take(P0, c, U0, not big)
    P, F, U = map(np.concatenate, (PP, FF, UU)); keep = [c for c in parts(P.round(3), F) if len(c) > 6 or P[np.unique(c), 2].max() > .68]    # no crumbs at the neck
    F = np.concatenate(keep); v = np.unique(F); mp = np.full(len(P), -1); mp[v] = np.arange(len(v)); return P[v], mp[F], U[v], units, q
HEAD, GAP = np.array([0, .057, 1.66]), .012                                       # the middle of his head; how far the helmet stands off his skin
ref = lambda: json.load(open(os.environ['ACC_WORK'] + '/ref.json')); mesh = lambda R: (np.array(R['v']), np.array([(p[0], p[i], p[i + 1]) for p in R['polys'] for i in range(1, len(p) - 1)]))
@functools.lru_cache(None)
def skin():
    """Samples of the user's head skin: where, how far from the head's middle, and the way out."""
    V, T = mesh(ref()['BASE BODY.001'])
    T = T[(V[T][:, :, 2] > 1.44).all(1)]; S = np.concatenate([np.einsum('ab,tbc->tac', [(a / 8, b / 8, (8 - a - b) / 8) for a in range(9) for b in range(9 - a)], V[T]).reshape(-1, 3)]); S = S[S[:, 2] > 1.5]
    r = np.linalg.norm(S - HEAD, axis=1); return S, r, (S - HEAD) / r[:, None]
tree = lambda P, F: BVHTree.FromPolygons([Vector(p) for p in P], [tuple(map(int, f)) for f in F])
MOD_HEAD = lambda P: P * 1.46 + [0, .052, 1.663 - .735 * 1.46]                  # the mod's head coordinates onto his head
def clean(P, F, near=.002):
    """Points in the same place become one, faces that lie on the same points one, all wound alike. Returns points, triangles and which triangles of before they are."""
    first_of = np.arange(len(P)); pairs = cKDTree(P).query_pairs(near, output_type='ndarray')
    for a, b in pairs[np.lexsort((pairs[:, 1], pairs[:, 0]))]: first_of[b] = min(first_of[b], first_of[a])
    T = first_of[F]; k = np.unique(np.sort(T, 1), axis=0, return_index=True)[1]; k = np.sort(k[[len(set(t)) == 3 for t in T[k]]]); v, T = np.unique(T[k], return_inverse=True); return P[v], wound(P[v], T.reshape(-1, 3)), k
def wound(P, F):
    """Every triangle wound like its neighbours: spread from face to face, over the edges between the flattest neighbours first (minimum spanning tree)."""
    N = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; at = collections.defaultdict(list); I, J, W, same_way = [], [], [], {}
    for k, f in enumerate(F.tolist()):
        for a, b in ((0, 1), (1, 2), (2, 0)): at[min(f[a], f[b]), max(f[a], f[b])].append((k, f[a] < f[b]))
    for L in at.values():
        for x, (i, a) in enumerate(L):
            for j, b in L[:x]: q = 1 if a != b else -1; I.append(i); J.append(j); W.append(1.001 - q * N[i] @ N[j]); same_way[i, j] = same_way[j, i] = q
    n = len(F); g = sp.coo_matrix((W, (I, J)), (n, n)).tocsr(); t = sp.csgraph.minimum_spanning_tree(g); t = t + t.T; turn = np.zeros(n)
    for s in range(n):
        if turn[s]: continue
        turn[s] = 1; mine = [s]
        for i in mine:
            for j in t.indices[t.indptr[i]:t.indptr[i + 1]]:
                if not turn[j]: turn[j] = turn[i] * same_way[i, j]; mine.append(j)
        if turn[mine].sum() < 0: turn[mine] *= -1                                    # as most of the piece was
    return np.where(turn[:, None] < 0, F[:, ::-1], F)
def pieces(F):
    """The loose pieces: a piece number per triangle."""
    n = F.max() + 1; g = sp.coo_matrix((np.ones(2 * len(F)), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (n, n)); return sp.csgraph.connected_components(g, directed=False)[1][F[:, 0]]
UPPER, CROWN, WIDE_AS = 1.74, 1.8, .2                                             # above every cheek piece, brim and neck guard (his brow line is at 1.663); just above his crown (1.79); most of his head's width (.27)
def decor(P, F):
    """Per triangle: True on crests, plumes, feathers, horns and knobs: the pieces that reach above UPPER, unless they go round the head: as wide as it,
    and either lying over at least a fifth as much of the skin as the piece that covers most, or a band that stays under the crown."""
    c = pieces(F); n = c.max() + 1; over = np.zeros(n); _, r, U = skin(); g = tree(P, F)
    for u, d in zip(U, r):
        at = d * .7
        while (h := g.ray_cast(Vector(HEAD + u * at), Vector(u), d * .3 + .08 + d * .7 - at))[0] is not None: over[c[h[2]]] += 1; at += h[3] + 1e-4
    V = [P[np.unique(F[c == k])] for k in range(n)]; top = np.array([v[:, 2].max() for v in V]); wide = np.array([np.ptp(v[:, 0]) for v in V])
    return ((top > UPPER) & ~((wide >= WIDE_AS) & ((over >= max(over) / 5) | (top < CROWN))))[c]
def moves(P):
    """The stretches a helmet may make (points x moves x 3), all alike left and right, with their price and bounds: wider, forward, longer, up, higher;
    then the bowl squarer and wider at the back or front; then the guards below the brow opening at the sides and back."""
    x, y, z = (P - HEAD).T; Y, U = np.tanh(y / .2), np.tanh(np.maximum(z, 0) / .1) ** 2; low = np.clip(-z, 0, .2); side, back = np.tanh(x / .05), np.tanh(np.maximum(-y, 0) / .05); o = np.zeros_like(x)
    M = [(1, -.03, .36, (x, o, o)), (1, -.04, .04, (o, o + 1, o)), (1, -.03, .4, (o, y, o)), (1, -.02, .03, (o, o, o + 1)), (1.5, -.03, .25, (o, o, z)),
         (2, -.1, .5, (x * U, o, o)), (2, -.3, .3, (x * Y, o, o)), (2, -.3, .3, (x * Y * U, o, o)), (2, -.04, .04, (o, U, o)), (2, -.04, .04, (o, Y * U, o)),
         (2, 0, .45, (side * low, o, o)), (2, 0, .45, (o, -back * low, o))]
    return np.stack([np.stack(m[3], 1) for m in M], 1), *(np.array([m[k] for m in M]) for k in range(3))
DEEP = .05                                                                        # a layer deeper in his head than this belongs to the other side of it or to a strap under the chin
def layers(P, F):
    """Every skin sample under the helmet: the way out, how far the skin is, and where the helmet's outermost layer is hit (distance, triangle, point)."""
    _, r, U = skin(); g = tree(P, F)
    for u, d in zip(U[U[:, 2] > -.65], r[U[:, 2] > -.65]):                       # not the skin under the chin, where straps cross
        at, hit = max(0., d - DEEP), None
        while (h := g.ray_cast(Vector(HEAD + u * at), Vector(u), .5 - at))[0] is not None: hit = (at + h[3], h[2], h[0]); at += h[3] + 1e-4
        if hit: yield u, d, hit
def fit(P0, G):
    """All points P0 moved by the least of the moves that puts the shell G at least GAP off his skin; sequential linear programming, the best round kept."""
    B, price, lo, hi = moves(P0); m = len(price); size = np.linalg.norm(B[np.unique(G)], axis=2).mean(0) * price; c, P, best = np.zeros(m), P0, (np.inf, P0)
    for it in range(8):
        A, b, short = [], [], 0
        for u, d, (far, k, at) in layers(P, G):
            t = G[k]; T = P[t]; n = np.cross(T[1] - T[0], T[2] - T[0]); n /= np.linalg.norm(n) + 1e-12; short += max(0, d + .004 - far)
            if abs(n @ u) < .3: continue                                          # seen edge-on: says nothing about how far the helmet is
            w = np.linalg.lstsq(np.vstack([T.T, np.ones(3)]), np.append(np.array(at), 1), rcond=None)[0]; a = np.einsum('i,ikc,c->k', w, B[t], n) / (n @ u); A.append(a); b.append(d + GAP - far + a @ c)
        if short < best[0] - 1e-6: best = (short, P)
        if it and short < 1e-6: break
        A, K = np.array(A), len(b)
        z = linprog(np.r_[size, size, np.full(K, .02)], A_ub=sp.hstack([-A, A, -sp.eye(K)]).tocsr(), b_ub=-np.array(b), bounds=[(0, v) for v in hi] + [(0, -v) for v in lo] + [(0, None)] * K, method='highs').x
        c = c + (z[:m] - z[m:2 * m] - c) * .5 ** max(0, it - 3); P = P0 + np.einsum('ikc,k->ic', B, c)
    return best[1]
def push(P, F, G):
    """The spots of the shell that still touch the skin move out; everything near them moves along, so no seam opens."""
    D = (P - HEAD) / np.linalg.norm(P - HEAD, axis=1, keepdims=True); near = np.exp(-(np.arccos(np.clip(D @ D.T, -1, 1)) / .3) ** 2); rest, out = P, np.zeros(len(P))
    for _ in range(12):
        move = np.zeros(len(P))
        for u, d, (far, k, _) in layers(P, G):
            if d + .004 > far: move[G[k]] = np.maximum(move[G[k]], d + .006 - far)
        if not move.any(): break
        out = np.minimum(out + (near * move).max(1), .03); P = rest + D * out[:, None]
    return P
def edges(F):
    """The open edges (used by one triangle), as directed pairs."""
    E = F[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2); _, inv, n = np.unique(np.sort(E, 1), axis=0, return_inverse=True, return_counts=True); return E[n[inv.ravel()] == 1]
SLIT = .03                                                                        # an opening narrower than this on average is a slit, not the opening for the face
def fill(P, F):
    """Closes slits: each round of open edges is filled by the triangles of least area (dynamic programming over the round), if that is a narrow strip.
    Where the helmet has another layer in front or behind, the round is a fold of its rim and stays; so do the holes in front (eyes, mouth)."""
    new = []; g0 = tree(P, F); nxt = collections.defaultdict(list)
    for a, b in edges(F): nxt[int(b)].append(int(a))
    while any(nxt.values()):
        path = [next(a for a, L in nxt.items() if L)]
        while nxt[path[-1]]:
            b = nxt[path[-1]].pop()
            if b in path:                                                          # a round is complete
                k = path.index(b); R = path[k:]; path = path[:k + 1]; n = len(R)
                if not 3 <= n <= 90: continue
                Q = P[R]; area = lambda i, j, k: np.linalg.norm(np.cross(Q[j] - Q[i], Q[k] - Q[i])) / 2; W, S = np.zeros((n, n)), {}
                for g in range(2, n):
                    for i in range(n - g): W[i, i + g], S[i, i + g] = min((W[i, k] + W[k, i + g] + area(i, k, i + g), k) for k in range(i + 1, i + g))
                mid = Q.mean(0)
                todo, T = [(0, n - 1)], []
                while todo:
                    i, j = todo.pop()
                    if j - i > 1: k = S[i, j]; T.append([R[i], R[k], R[j]]); todo += [(i, k), (k, j)]
                T = np.array(T); m = P[T].mean(1); a = np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1); D = (m - HEAD) / np.linalg.norm(m - HEAD, axis=1, keepdims=True)
                open_ = np.array([g0.ray_cast(Vector(p - u * .05), Vector(u), .1)[0] is None for p, u in zip(m, D)])
                if 4 * W[0, n - 1] / np.linalg.norm(Q - np.roll(Q, 1, 0), axis=1).sum() > SLIT or mid[1] > HEAD[1] + .08 or a[open_].sum() < .7 * a.sum(): continue
                new += T.tolist()
            else: path.append(b)
    return np.array(new, int).reshape(-1, 3)
def inward(P, F):
    """Per point: the way from it into the piece it belongs to (to the middle of its triangles)."""
    m = P[F].mean(1); s = np.zeros_like(P); n = np.zeros(len(P))
    for c in range(3): np.add.at(s, F[:, c], m); np.add.at(n, F[:, c], 1)
    d = s / np.maximum(n, 1)[:, None] - P; return d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)
def join(P, F, second):
    """Every loose guard (cheek pieces, brims, neck guards) is drawn onto the bowl: the points of its edge that face the bowl
    move onto the nearest point of the rest of the helmet, the piece beside them stretches along, its far end stays."""
    c = pieces(F); size = [np.linalg.norm(np.cross(P[F[c == k, 1]] - P[F[c == k, 0]], P[F[c == k, 2]] - P[F[c == k, 0]]), axis=1).sum() if not second[c == k].any() else 0 for k in range(c.max() + 1)]
    done = [int(np.argmax([s if P[F[c == k], 2].max() > UPPER else 0 for k, s in enumerate(size)]))]; P = P.copy(); left = {k for k, s in enumerate(size) if s} - set(done)
    while left:                                                                    # nearest first, so a guard on a guard is joined to it
        g = tree(P, F[np.isin(c, done)]); far = lambda k: min(g.find_nearest(Vector(p))[3] for p in P[np.unique(F[c == k])]); k = min(left, key=far); left.remove(k); done.append(k)
        f = F[c == k]; v = np.unique(edges(f) if len(edges(f)) else f); body = inward(P, f)[v]; hits = [g.find_nearest(Vector(p)) for p in P[v]]; d = np.array([h[3] for h in hits]); way = np.array([np.array(h[0]) for h in hits]) - P[v]
        rim = (d < max(REACH, d.min() + .01)) & (((way * body).sum(1) < .3 * d) | (d < .003))
        if not rim.any() or d[rim].max() < .003: continue
        to = np.array([np.array(h[0]) for h in hits])[rim] - P[v][rim]; to += to / (np.linalg.norm(to, axis=1, keepdims=True) + 1e-9) * .003
        u = np.unique(f); D = np.linalg.norm(P[u][:, None] - P[v][rim][None], axis=2); w = np.exp(-(D / .03) ** 2) + 1e-9; t = np.exp(-(D.min(1) / .05) ** 2); P[u] += w @ to / w.sum(1, keepdims=True) * t[:, None]; P[v[rim]] = np.array([np.array(h[0]) for h in hits])[rim]
    return P
REACH = .045                                                                      # gaps up to this are closed (1.6 times as wide behind the head, where no face shows through)
def zipped(P, F):
    """Closes tears that run in from the rim: an open edge that has another open edge close by across the gap (not along the rim) meets it half way.
    Only behind the middle of the head: the openings in front are for the face."""
    P = P.copy()
    for _ in range(5):
        E = edges(F); v = np.unique(E)
        if not len(v): break
        g = sp.coo_matrix((np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1) + 1e-6, (E[:, 0], E[:, 1])), (len(P),) * 2); body = inward(P, F); along = sp.csgraph.dijkstra(g, directed=False, indices=v, limit=.3); move = {}
        A, B = P[E[:, 0]], P[E[:, 1]]; L = ((B - A) ** 2).sum(1) + 1e-12
        for row, i in zip(along, v):
            t = np.clip(((P[i] - A) * (B - A)).sum(1) / L, 0, 1); q = A + (B - A) * t[:, None]; d = np.linalg.norm(q - P[i], axis=1); d[(np.minimum(row[E[:, 0]], row[E[:, 1]]) < np.maximum(.05, 3 * d)) | ((q - P[i]) @ body[i] > .3 * d) | (P[i, 1] > HEAD[1])] = np.inf
            k = d.argmin()
            if .0005 < d[k] < 1.6 * REACH: move[i] = (q[k] - P[i]) * .55
        if not move: break
        for i, m in move.items(): P[i] = P[i] + m
    return P
def on_head(P, F):
    """The finished helmet: points, triangles, and which of them take the second colour."""
    P, F, _ = clean(MOD_HEAD(P), F); second = decor(P, F); G = F[~second]; P = push(fit(P, G), F, G); P = zipped(join(P, F, second), G)
    new = fill(P, G); P = push(P, F, np.concatenate([G, new])); F = np.concatenate([F, new]); second = np.r_[second, np.zeros(len(new), bool)]
    P, F, k = clean(P, F, .0005); return P, F, second[k]
if __name__ == '__main__':
    from shape import same
    O = []; mine = sorted(set(HE.EDGE) | set(HE.PARTS))
    for i in mine:
        h = helmet(i)
        if h is None: continue
        P, F, U, units, q = h
        o = dict(cat='helmet', coll='helmets', bone='bone_head', P=P, F=F, uv=U, src=[i], units=units, tex=q)
        twin = next((x for x in O if same(x, o)), None)
        if twin: twin['units'] += [u for u in units if u not in twin['units']]; twin['src'].append(i)
        else: O.append(o)
    for i in set(range(len(FS))) - set(mine) - set(BARE):                              # the same head on another model: only its units are new
        P0, F0, U0 = head(i); units = shown(i, U0, F0)[0]
        for o in O:
            if any(len(P := head(k)[0]) and abs(len(P) - len(P0)) <= 6 and cKDTree(P).query(P0)[0].max() < .02 for k in o['src'][:1]):
                o['units'] += [u for u in units if u not in o['units']]; o['src'].append(i); break
    for o in O:
        o.pop('_pts', None); P, F, second = on_head(o['P'], o['F']); o.update(P=P, F=F, uv=np.zeros((len(P), 2)), second=second)
    pickle.dump(O, open(os.environ['ACC_WORK'] + '/heads.pkl', 'wb')); print('helmets', len(O), sum(len(o['units']) for o in O), 'units')
