"""Step 4: helmets, cut off the mod's heads.

1. The whole head of a model is taken (skin, hair, helmet in one mesh) and unrolled around its axis.
2. The mesh that carries the face is taken apart into its islands (triangles that share points): cheek cards, brims and flaps stay whole, hair goes, the rest is cut along the
   helmet's lower edge (helmet_edges.py), let down to the guards and cheek pieces that hang below it and along the bowl's own flare, so nothing hangs loose.
3. See-through paint is cut away (cheek pieces, plumes). Points in the same place are joined and doubled faces go, so the whole helmet can be shaded smooth.
4. The pieces are told apart (decor): what covers the head is the helmet, what stands on it is 'second' (the faction's second colour).
5. The helmet is moulded from the mod's head to the user's (mould): his head is as wide, but shorter, lower and boxy seen from above, where the mod's is round.
"""
import collections, functools, json, os, sys, pickle; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, cv2, mapbox_earcut, numpy as np, scipy.sparse as sp
from scipy.optimize import nnls
from scipy.spatial import cKDTree
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union
from lib import *
from comp import comps
from paint import shown, seen, cut, cross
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
def islands(f):
    """The pieces of a mesh as the mod's painter laid them out: triangles that share points (not only places), biggest first."""
    n = f.max() + 1; g = sp.coo_matrix((np.ones(2 * len(f)), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (n, n)); k = sp.csgraph.connected_components(g, directed=False)[1][f[:, 0]]
    return sorted((f[k == x] for x in dict.fromkeys(k)), key=len, reverse=True)
def flat(P, T):
    """Triangles on the unrolled head, one array of corners each, whole across the back seam (x may pass 360)."""
    p = P[T]; th = np.arctan2(p[..., 0], p[..., 1] - AXIS); th = np.where((np.ptp(th, axis=1) > np.pi)[:, None] & (th < 0), th + 2 * np.pi, th)
    return np.stack([(th + np.pi) / (2 * np.pi) * WIDE, (TOP - p[..., 2]) / (TOP - BOTTOM) * HIGH], 2)
def drawn(L, fine=4):
    """These outlines as a picture of the unrolled head, all the way round."""
    m = np.zeros((400 * fine, 1080 * fine), np.uint8)
    for u in L: cv2.fillPoly(m, [np.round((np.asarray(u) + [360 + d, 100]) * fine).astype(np.int32) for d in (-360, 0, 360)], 1)
    return m[:, 360 * fine:720 * fine] > 0
JOIN = 18, 12                                                                     # how far below the traced edge a guard behind the ears, or a cheek piece before them, may begin and still be joined to the bowl (10 = 1.9 cm x 1.46)
def lowered(g, hung, own):
    """The helmet's area g, let down to what hangs below its edge: to the top of loose pieces (hung), and as far as the bowl's own flare goes (own)."""
    fine = 4; G = drawn([np.array(x.exterior.coords) for x in getattr(g, 'geoms', [g])]); H, O = drawn(hung), drawn(own); add = []; rows = np.arange(len(G))
    for x in range(G.shape[1]):
        i = np.nonzero(G[:, x])[0]
        if not len(i): continue
        k = np.nonzero(~G[i[0]:, x])[0]; e = i[0] + (k[0] if len(k) else len(G) - i[0]); u = x / fine; far = JOIN[0 if abs(u - 180) > 85 else 1] * fine; to = e
        h = np.nonzero(H[e:e + far, x])[0]; o = np.nonzero(O[:, x])[0]
        if len(h) and h[0] and not H[max(0, e - 2):e, x].any(): to = e + h[0] + 2 * fine
        if len(o) and o[-1] > e: to = max(to, o[-1])
        if to > e: add.append(Polygon([(u, e / fine - 102), (u + 1.02 / fine, e / fine - 102), (u + 1.02 / fine, to / fine - 100), (u, to / fine - 100)]))
    if not add: return g
    a = unary_union(add).simplify(.3); return unary_union([g] + [affinity.translate(a, d, 0) for d in (-360, 0, 360)]).buffer(.05)
def one_side(P, F):
    """A card with a back to it: the island that lies wholly on the points of a bigger one goes, so the two do not flicker through each other."""
    keep = []
    for f in islands(F):
        v = P[np.unique(f)]
        if not any(len(f) <= len(g) and cKDTree(P[np.unique(g)]).query(v)[0].max() < .002 for g in keep): keep.append(f)
    return np.concatenate(keep)
def helmet(i):
    P0, F0, U0 = head(i); units, q = shown(i, U0, F0); PP, FF, UU, n = [], [], [], 0
    if not q: return None                                                         # no unit's paint shows it
    def take(P, F, U, card=False):
        nonlocal n
        if card and len(F): P, F, U = cut(P, one_side(P, F), U, q, lines=True)                 # cheek pieces, plumes: painted shapes on plain cards
        if len(F): PP.append(P); FF.append(F + n); UU.append(U); n += len(P)
        return P, F
    heads, loose = [], []
    for k, c in enumerate(parts(P0, F0)):
        v = P0[np.unique(c)]; big = len(c) >= 30 and np.ptp(v[:, 0]) > .09 and np.ptp(v[:, 1]) > .09
        if k in HE.DROP.get(i, ()) or seen(U0, c, q) < .02: continue                 # hair, or a part this unit's paint hides
        if i in HE.PARTS:
            if not big or k in HE.PARTS[i]: take(P0, c, U0, not big) if v[:, 2].max() >= .68 else None
        elif k in HE.CLIP.get(i, ()) or big and ((v[:, 1] > .10) & (v[:, 2] < .70)).any():                    # the mesh with the face
            for x, f in enumerate(islands(c)):
                if x in HE.HAIR.get(i, ()): continue
                if x in HE.WHOLE.get(i, ()) or len(f) <= 3: loose.append(take(P0, f, U0, True))
                else: heads.append(f)
        elif v[:, 2].max() >= .68: loose.append(take(P0, c, U0, not big))
    if heads:
        f = np.concatenate(heads); N = np.cross(P0[f[:, 1]] - P0[f[:, 0]], P0[f[:, 2]] - P0[f[:, 0]]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; m = P0[f].mean(1); r = m - [0, AXIS, 0]
        N *= np.sign((N[:, :2] * r[:, :2]).sum()); g = region(i); u = flat(P0, f); low = np.array([not g.contains(Polygon(x).centroid) for x in u]) & (abs(np.arctan2(r[:, 0], r[:, 1])) > 1.4) & (m[:, 2] < .77)
        own = low & (N[:, 2] > FLARE) if i in HE.GUARD else low & False            # the bowl's own neck guard: what flares out below the traced edge
        under = low & (N[:, 2] < -FLARE) if i in HE.GUARD else own
        hung = [x for P, F in loose if len(F) for x in flat(P, F) if x[:, 1].mean() > (TOP - .80) / (TOP - BOTTOM) * HIGH]
        take(P0, f[own], U0); take(*clip(P0, f[~own & ~under], U0, lowered(g, hung, list(u[own]))))
    P, F, U = map(np.concatenate, (PP, FF, UU)); keep = [c for c in parts(P.round(3), F) if len(c) > 6 or P[np.unique(c), 2].max() > .68]    # no crumbs at the neck
    F = np.concatenate(keep); v = np.unique(F); mp = np.full(len(P), -1); mp[v] = np.arange(len(v)); return P[v], mp[F], U[v], units, q
FLARE = .15                                                                       # how much a neck guard faces up (its underside down)
HEAD, GAP = np.array([0, .057, 1.66]), .004                                       # the middle of his head; how far the helmet stands off his skin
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
        if len(L) != 2: continue                                                     # where three sheets meet each is wound on its own (outward)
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
def outward(P, F):
    """Every sheet (triangles joined two by two over their edges) wound so that its outer side is the one away from the head, the way the mod winds its triangles."""
    E = np.sort(F[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1); _, inv, n = np.unique(E, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); o = np.argsort(inv, kind='stable'); o = o[n[inv[o]] == 2] // 3
    c = sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(o) // 2), (o[::2], o[1::2])), (len(F),) * 2), directed=False)[1]; m = P[F].mean(1) - HEAD; g = tree(P, F); m = m / np.linalg.norm(m, axis=1, keepdims=True); out = np.array([g.ray_cast(Vector(p + 1e-3 * d), Vector(d))[0] is None for p, d in zip(P[F].mean(1), m)])
    o = (np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]) * m).sum(1) * (out + 1e-3)    # judged by the triangles with nothing further out
    turned = np.bincount(c, o)[c] > 0; F = np.where(turned[:, None], F[:, ::-1], F); n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    return np.where(((n * m).sum(1) > .25)[:, None], F[:, ::-1], F)                 # no triangle that plainly looks out is left looking in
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
DEEP = .035                                                                       # a layer deeper in his head than this belongs to the other side of it or to a strap under the chin
def layers(P, F):
    """Every skin sample under the helmet: the way out, how far the skin is, and where the helmet's outermost layer is hit (distance, triangle, point)."""
    _, r, U = skin(); g = tree(P, F)
    for u, d in zip(U[U[:, 2] > -.65], r[U[:, 2] > -.65]):                       # not the skin under the chin, where straps cross
        at, hit = max(0., d - DEEP), None
        while (h := g.ray_cast(Vector(HEAD + u * at), Vector(u), .5 - at))[0] is not None:
            at += h[3] + 1e-4
            if abs(np.dot(h[1], u)) > .3 and not (u[2] < .15 and abs(h[1][2]) > .7): hit = (at, h[2], h[0])    # a plate seen edge-on, or the underside of a brim, covers nothing
        if hit: yield u, d, hit
ROUND, UP, FINE = .4, 1., .3                                                      # how far neighbouring spots move together: round the head, up and down it (shares of the radius), and in the fine correction
def near(A, B):
    """How much two ways out from the middle of the head move together: his head is boxy seen from above where the mod's is round, so a corner swells from rim to crown and little to the sides."""
    d = lambda a, b: ((a[:, None] - b[None]) ** 2).sum(2); return np.exp(-d(A[:, :2], B[:, :2]) / ROUND ** 2 - d(A[:, 2:], B[:, 2:]) / UP ** 2) + .15 * np.exp(-d(A, B) / FINE ** 2)
def split(P, F, second, longest=.075):
    """Long triangles are halved at their longest side until none is longer, both sides of an edge alike, so that the bowl can follow his head."""
    P, F, second = list(P), [tuple(f) for f in F], list(second); mid = {}
    while True:
        new, sec, again = [], [], False
        for f, s in zip(F, second):
            k = max(range(3), key=lambda k: (round(np.linalg.norm(P[f[k]] - P[f[k - 2]]), 6), min(f[k], f[k - 2]), max(f[k], f[k - 2]))); a, b, c = f[k], f[k - 2], f[k - 1]
            if s or np.linalg.norm(P[a] - P[b]) <= longest and not any((min(x, y), max(x, y)) in mid for x, y in ((a, b), (b, c), (c, a))): new.append(f); sec.append(s); continue
            if np.linalg.norm(P[a] - P[b]) <= longest: a, b, c = next((x, y, z) for x, y, z in ((a, b, c), (b, c, a), (c, a, b)) if (min(x, y), max(x, y)) in mid)
            e = (min(a, b), max(a, b))
            if e not in mid: mid[e] = len(P); P.append((P[a] + P[b]) / 2)
            m = mid[e]; new += [(a, m, c), (m, b, c)]; sec += [s, s]; again = True
        F, second = new, sec
        if not again: return np.array(P), np.array(F), np.array(second, bool)
WIDER, SHORTER, LOWER = 1.02, .88, .96                                            # his head against the mod's bare heads (BARE, at MOD_HEAD's size): as wide, this much shorter from brow to back, this much lower in the crown
def mould(P, G):
    """The helmet moulded from the mod's head to his:
    1. the whole is made as wide, as short and as low as his head is against the mod's; from the brow down to the jaw the shortening fades out, for his jaw is as long. Round stays round;
    2. where his skin would still show through the shell G, points move straight out from the middle of the head by the least smooth swell that covers it by GAP (least squares under these conditions)."""
    x, y, z = (P - HEAD).T; t = np.clip((z + .1) / .1, 0, 1); t = t * t * (3 - 2 * t); P = HEAD + np.stack([x * WIDER, y * (1 - (1 - SHORTER) * t), np.where(z > 0, z * LOWER, z)], 1)
    r = np.linalg.norm(P - HEAD, axis=1, keepdims=True); D = (P - HEAD) / r; M = np.array([-1, 1, 1])
    for _ in range(6):
        L = [(u, need + GAP - far, k, at) for u, need, (far, k, at) in layers(P, G) if far < need + GAP - 1e-4]
        if not L: break
        L.sort(key=lambda x: -x[1]); rows, b = [], []
        for u, short, k, at in L[:400]:
            t = G[k]; q = np.linalg.lstsq(np.vstack([P[t].T, np.ones(3)]), np.append(np.array(at), 1), rcond=None)[0]; row = np.zeros(len(P)); row[t] = np.clip(q, 0, 1); rows.append(row); b.append(short)
        A = sp.csr_matrix(np.array(rows)); K = near(D, D) + near(D, D * M); S = A @ (A @ K).T; S = (S + S.T) / 2 + 1e-4 * np.eye(len(b)); C = np.linalg.cholesky(S)
        P = P + D * (K @ (A.T @ nnls(C.T, np.linalg.solve(C, np.array(b)), maxiter=20000)[0]))[:, None]
    return P
def on_head(P, F):
    """The finished helmet: points, triangles, and which of them take the second colour."""
    P, F, _ = clean(MOD_HEAD(P), F); F = outward(P, F); second = decor(P, F); P, F, second = split(P, F, second); return mould(P, F[~second]), F, second
if __name__ == '__main__':
    from shape import same
    O = []; mine = sorted(set(HE.EDGE) | set(HE.PARTS))
    for i in mine:
        h = helmet(i)
        if h is None: continue
        P, F, U, units, q = h
        o = dict(cat='helmet', coll='helmets', bone='bone_head', P=P, F=F, uv=U, src=[i], units=units, tex=q)
        twin = next((x for x in O if same(x, o) and (x['src'][0], i) not in HE.APART), None)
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
