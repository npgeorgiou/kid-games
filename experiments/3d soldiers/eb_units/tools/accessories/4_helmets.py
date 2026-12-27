"""Step 4: helmets, cut off the mod's heads.

1. The whole head of a model is taken (skin, hair, helmet in one mesh) and unrolled around its axis.
2. The mesh that carries the face is cut along the helmet's lower edge (helmet_edges.py); helmets, crests and guards that are parts of their own stay whole, hair and torcs go.
3. See-through paint is cut away (cheek pieces, plumes). The helmet is moved from the mod's head shape to the user's (radial morph: in every
   direction from the head's middle, by how much his head reaches farther or less far than the mod's bare heads), then all of it out or in
   alike until it stands off his head as much as his SMURF HELMET does (the middle gap between skin and helmet), and pushed out where his head
   would show through. Its pieces that are seldom the first thing seen from his skin and lie above the brow half of the head, narrow from above (crests, plumes,
   feathers, horns, knobs) are marked 'second' (the faction's second colour); the rest is the helmet itself, brims and guards too.
"""
import collections, functools, json, os, sys, pickle; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, mapbox_earcut, numpy as np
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
HEAD, GAP = np.array([0, .057, 1.66]), .012
ref = lambda: json.load(open(os.environ['ACC_WORK'] + '/ref.json')); mesh = lambda R: (np.array(R['v']), np.array([(p[0], p[i], p[i + 1]) for p in R['polys'] for i in range(1, len(p) - 1)]))
@functools.lru_cache(None)
def skin():
    """Samples of the user's head skin: where, how far from the head's middle, and the way out."""
    V, T = mesh(ref()['BASE BODY.001'])
    T = T[(V[T][:, :, 2] > 1.44).all(1)]; S = np.concatenate([np.einsum('ab,tbc->tac', [(a / 8, b / 8, (8 - a - b) / 8) for a in range(9) for b in range(9 - a)], V[T]).reshape(-1, 3)]); S = S[S[:, 2] > 1.5]
    r = np.linalg.norm(S - HEAD, axis=1); return S, r, (S - HEAD) / r[:, None]
def first(P, F):
    """For every skin sample: the helmet's first layer out from it, as (distance, triangle), or (nan, None)."""
    g = BVHTree.FromPolygons([Vector(p) for p in P], [tuple(map(int, f)) for f in F]); _, r, U = skin()
    return [(h[3], h[2]) if (h := g.ray_cast(Vector(HEAD + u * d), Vector(u), .5))[0] is not None else (np.nan, None) for u, d in zip(U, r)]
UPPER, BROAD = 1.73, .12                                                        # half way from his brow line (1.663) to his crown (1.79); half his head's width
def decor(P, F):
    """Per triangle: True on the pieces that are seldom the first thing out from the skin (a fifth as often as the piece seen most, or less)
    and whose middle is above UPPER, and that are narrow from above (under BROAD one way or the other: crests, plumes, feathers, horns, knobs;
    not brims, neck or cheek guards, nor a tall crown), unless they lie on a helmet piece (a second sheet of it)."""
    seen = collections.Counter(t for _, t in first(P, F) if t is not None); cs = parts(P.round(4), F); idx = {tuple(map(int, f)): k for k, f in enumerate(F)}
    tri = [[idx[tuple(map(int, f))] for f in c] for c in cs]; hits = [sum(seen[t] for t in ts) for ts in tri]
    shape = lambda c: frozenset(map(tuple, P[np.unique(c)].round(3)))
    mine = {shape(c) for c, h in zip(cs, hits) if h > max(hits) / 5 or P[np.unique(c), 2].mean() <= UPPER or np.ptp(P[np.unique(c), :2], 0).min() >= BROAD}; out = np.ones(len(F), bool)
    for c, ts in zip(cs, tri):
        if shape(c) in mine: out[ts] = False
    return out
SPHERE = (lambda i: np.stack([np.cos(np.pi * (1 + 5 ** .5) * i) * np.sin(np.arccos(1 - 2 * i / 400)), np.sin(np.pi * (1 + 5 ** .5) * i) * np.sin(np.arccos(1 - 2 * i / 400)), 1 - 2 * i / 400], 1))(np.arange(400) + .5)
def reach(P, F):
    """How far a head reaches from its middle in each SPHERE direction (its outermost surface), nan where it does not."""
    g = BVHTree.FromPolygons([Vector(p) for p in P], [tuple(map(int, f)) for f in F])
    return np.array([.5 - h[3] if (h := g.ray_cast(Vector(HEAD + u * .5), Vector(-u), .5))[0] is not None else np.nan for u in SPHERE])
MOD_HEAD = lambda P: P * 1.46 + [0, .052, 1.663 - .735 * 1.46]                  # the mod's head coordinates onto his head
@functools.lru_cache(None)
def anatomy():
    """Per SPHERE direction: his head's reach minus the mod's bare heads' (their lower quarter, so hair does not count), smoothed over 0.3 radians."""
    mod = np.nanpercentile([reach(MOD_HEAD(p), f) for p, f, _ in map(head, BARE)], 25, axis=0); d = reach(*mesh(ref()['BASE BODY.001'])) - mod
    ok = ~np.isnan(d); W = np.exp(-(np.arccos(np.clip(SPHERE @ SPHERE[ok].T, -1, 1)) / .3) ** 2); return W @ d[ok] / W.sum(1)
def morph(P):
    """Each point moves out (or in) from the head's middle by the difference between the heads in its direction."""
    D = P - HEAD; u = D / np.linalg.norm(D, axis=1, keepdims=True); W = np.exp(-(np.arccos(np.clip(u @ SPHERE.T, -1, 1)) / .15) ** 2)
    return P + u * (W @ anatomy() / W.sum(1))[:, None]
def on_head(P, F):
    """Onto the user's head: shaped to it, as far off the skin as his SMURF HELMET, then only the spots that still touch move out."""
    S, r, U = skin(); P = morph(MOD_HEAD(P))
    gap = lambda P, F: np.array([d for d, _ in first(P, F)])
    def short(P):
        """For every skin sample under the helmet: how far the helmet falls short of it, and the triangle there."""
        g = BVHTree.FromPolygons([Vector(p) for p in P], [tuple(map(int, f)) for f in F]); out = []
        for u, d in zip(U, r):
            far, at, tri = 0, 0., None
            while True:                                                           # the outermost layer counts
                h = g.ray_cast(Vector(HEAD + u * at), Vector(u), .5 - at)
                if h[0] is None: break
                far, tri = at + h[3], h[2]; at = far + 1e-4
            out.append((d + GAP - far, tri, far) if tri is not None else (-1, None, 1))
        return out
    def push(P):
        """Only the spots that still touch move out; neighbours move along, so no seam opens."""
        D = (P - HEAD) / np.linalg.norm(P - HEAD, axis=1, keepdims=True); near = np.exp(-(np.arccos(np.clip(D @ D.T, -1, 1)) / .3) ** 2)
        rest, out = P.copy(), np.zeros(len(P))
        for _ in range(12):
            move = np.zeros(len(P))
            for (d, t, f) in short(P):
                if d > 0:
                    for v in F[t]: move[v] = max(move[v], d * 1.05)
            if not move.any(): break
            out = np.minimum(out + (near * move).max(1), .06); P = rest + D * out[:, None]
        return P
    want, k, P0 = np.nanmedian(gap(*mesh(ref()['SMURF HELMET']))), 0., P                # how far out the finished helmet stands off like his
    out = lambda k: P0 + (P0 - HEAD) / np.linalg.norm(P0 - HEAD, axis=1, keepdims=True) * k
    for _ in range(4): P = push(out(k)); k += want - np.nanmedian(gap(P, F))
    return push(out(k))
if __name__ == '__main__':
    from shape import same
    from scipy.spatial import cKDTree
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
    for o in O: o.pop('_pts', None); o['P'] = on_head(o['P'], o['F']); o['second'] = decor(o['P'], o['F'])
    pickle.dump(O, open(os.environ['ACC_WORK'] + '/heads.pkl', 'wb')); print('helmets', len(O), sum(len(o['units']) for o in O), 'units')
