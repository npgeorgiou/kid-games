"""Are two pieces the same shape? Compares their surfaces, so different triangles for one shape still count as the same."""
import numpy as np
from scipy.spatial import cKDTree
def points(o, n=500):
    """n points spread evenly over the surface, always the same ones for one piece."""
    if '_pts' not in o:
        T = np.asarray(o['P'])[np.asarray(o['F'])]; a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); r = np.random.default_rng(1)
        k = r.choice(len(T), n, p=a / a.sum()); u = r.random((n, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u)
        o['_pts'] = T[k, 0] + (T[k, 1] - T[k, 0]) * u[:, :1] + (T[k, 2] - T[k, 0]) * u[:, 1:]
    return o['_pts']
def apart(a, b, slide=False):
    """How far the two surfaces lie from each other, as a share of the piece's size; slide = ignore where they sit."""
    A, B = points(a), points(b); size = max(np.linalg.norm(np.ptp(A, 0)), np.linalg.norm(np.ptp(B, 0)))
    if slide: A, B = A - (A.max(0) + A.min(0)) / 2, B - (B.max(0) + B.min(0)) / 2
    return max(np.percentile(cKDTree(A).query(B)[0], 95), np.percentile(cKDTree(B).query(A)[0], 95)) / size
def same(a, b, limit=.035, slide=False): return apart(a, b, slide) < limit
def stick(P):
    """A loose part that is a javelin or a shaft: long and thin along its main direction."""
    q = np.asarray(P) - np.mean(P, 0); e = np.ptp(q @ np.linalg.svd(q, full_matrices=False)[2].T, 0); return e[0] > .9 and e[1] < .16
def tip(P, a):
    """+1 if a javelin's head is at its +a end: the end that closes in one point, else the one that swells."""
    P = np.asarray(P); q = P - P.mean(0); t = q @ a; L = np.ptp(t); r = np.linalg.norm(q - np.outer(t, a), axis=1)
    end = [(len(np.unique(np.round(P[u > u.max() - .03 * L], 4), axis=0)), -r[u > u.max() - .25 * L].max()) for u in (t, -t)]; return 1 if end[0] < end[1] else -1
