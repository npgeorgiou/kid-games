"""The pen for the hand-drawn symbols: shapes that can be added (+), cut (-) and clipped (&).

Coordinates: 0,0 is the middle, x to the right, y down; a shield face is 100 high (-50..50). Points are written "x,y x,y"; a * after a point makes it a sharp corner.
1. S = closed outline, L = brush line (one width, or from one width to another), curl = brush line whose ends roll up; the rest are plain shapes.
2. X, Y, Q mirror a shape (sideways, up-down, both); rot repeats it around the middle; at moves, sizes and turns it.
"""
import math, os, re
import numpy as np
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import transform, unary_union

class G:
    def __init__(s, g): s.g = g if g.is_valid else g.buffer(0)
    def __add__(s, o): return G(unary_union([s.g, o.g]))
    def __sub__(s, o): return G(s.g.difference(o.g))
    def __and__(s, o): return G(s.g.intersection(o.g))
    def fat(s, d): return G(s.g.buffer(d))
    def edge(s, w): return G(s.g.difference(s.g.buffer(-w)))                      # only a line along its edge
NONE = G(Polygon())
def U(*a): return G(unary_union([x.g for x in a]))
def pts(t):
    if not isinstance(t, str): return np.asarray(t, float), [False] * len(t)
    t = t.split(); return np.array([tuple(map(float, p.rstrip('*').split(','))) for p in t]), [p.endswith('*') for p in t]
def spline(t, closed=False, k=9):
    """A smooth curve through the points (Catmull-Rom); it breaks at sharp corners."""
    P, c = pts(t); n = len(P); out = []
    if n == 2 and not closed: return P
    for i in range(n if closed else n - 1):
        a, b = P[i], P[(i + 1) % n]; pa = P[i - 1] if closed or i else None; pb = P[(i + 2) % n] if closed or i + 2 < n else None
        d = math.dist(a, b) or 1e-6
        def tangent(p, q, r, d1, d2): return (q - p) / (d1 or 1) * d2 + (r - q) / (d2 or 1) * d1       # the nearer neighbour counts more
        ta = tangent(pa, a, b, math.dist(pa, a), d) if pa is not None and not c[i] else None; tb = tangent(a, b, pb, d, math.dist(b, pb)) if pb is not None and not c[(i + 1) % n] else None
        unit = lambda v: v / (np.linalg.norm(v) or 1) * d
        ta = unit(ta) if ta is not None else None; tb = unit(tb) if tb is not None else None
        if ta is None and tb is None: out.append(a); continue
        if ta is None: ta = 2 * (b - a) - tb if np.dot(tb, b - a) > 0 else b - a
        if tb is None: tb = 2 * (b - a) - ta if np.dot(ta, b - a) > 0 else b - a
        for s in np.arange(k) / k: out.append((2 * s ** 3 - 3 * s * s + 1) * a + (s ** 3 - 2 * s * s + s) * ta + (3 * s * s - 2 * s ** 3) * b + (s ** 3 - s * s) * tb)
    if not closed: out.append(P[-1])
    return np.array(out)
def S(t): return G(Polygon(spline(t, True)).buffer(0))
def poly(t): return G(Polygon(pts(t)[0]).buffer(0))
def brush(c, w, w2=None, flat=False):
    if w2 is None: return G(LineString(c).buffer(w / 2, cap_style=2 if flat else 1, join_style=1))
    c = np.asarray(c); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; r = np.interp(d, d[[0, -1]], [w / 2, w2 / 2]) if not isinstance(w2, (list, tuple)) else np.interp(d, np.linspace(0, d[-1], len(w2) + 1), np.array([w, *w2]) / 2)
    return G(unary_union([MultiPolygon([Point(c[i]).buffer(max(r[i], .02), 12), Point(c[i + 1]).buffer(max(r[i + 1], .02), 12)]).convex_hull for i in range(len(c) - 1)]))
def L(t, w, w2=None, flat=False): return brush(spline(t), w, w2, flat)
def Z(t, w): return G(LineString(pts(t)[0]).buffer(w / 2, cap_style=2, join_style=2, mitre_limit=8))      # straight pieces, sharp corners
def roll(p, h, r, side, turns, end=.16):
    """Points of a spiral that goes on from p in direction h and closes to the given side (1 = clockwise on the picture)."""
    h = np.asarray(h) / np.linalg.norm(h); m = np.array([-h[1], h[0]]) * side; c = np.asarray(p) + m * r; a0 = math.atan2(*(-m)[::-1]); t = np.linspace(0, 1, int(26 * turns) + 4)[1:]
    q = r * (1 - (1 - end) * t); a = a0 + side * t * turns * 2 * math.pi; return np.stack([c[0] + q * np.cos(a), c[1] + q * np.sin(a)], 1)
def curl(t, r, side, turns=1.3, w=2.6, w2=None, r0=0, side0=1, turns0=1.3, ball=0):
    """A line through the points whose end (and, with r0, whose start) rolls up into a spiral."""
    c = spline(t); e = roll(c[-1], c[-1] - c[-2], r, side, turns); q = np.concatenate([c, e])
    if r0: q = np.concatenate([roll(c[0], c[0] - c[1], r0, side0, turns0)[::-1], q])
    g = brush(q, w, w2); return g + C(*e[-1], ball) if ball else g
def spiral(x, y, r, turns=2, a=0, side=1, w=2.4, end=.1): t = np.linspace(0, 1, int(30 * turns)); q = r * (end + (1 - end) * t); f = math.radians(a) - side * (1 - t) * turns * 2 * math.pi; return brush(np.stack([x + q * np.cos(f), y + q * np.sin(f)], 1), w)
def C(x, y, r): return G(Point(x, y).buffer(r, 24))
def ring(x, y, r, w): return C(x, y, r) - C(x, y, r - w)
def target(x, y, r, w): return U(*[ring(x, y, q, w) for q in np.arange(r, w * 1.2, -2 * w)], C(x, y, w * .9 if (r / w) % 2 else w * .8))
def E(x, y, a, b, t=0): return G(affinity.rotate(affinity.scale(Point(x, y).buffer(1, 32), a, b), t, origin=(x, y)))
def oval(w, h=100): return E(0, 0, w / 2, h / 2)
def R(x0, y0, x1, y1): return G(box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))
def flip(s, x=-1, y=1): return G(affinity.scale(s.g, x, y, origin=(0, 0)))
def X(*s): s = U(*s); return s + flip(s)
def Y(*s): s = U(*s); return s + flip(s, 1, -1)
def Q(*s): return X(Y(*s))
def at(s, x=0, y=0, k=1, a=0, mirror=False):
    g = affinity.rotate(affinity.scale(s.g, -k if mirror else k, k, origin=(0, 0)), a, origin=(0, 0)); return G(affinity.translate(g, x, y))
def rot(s, n, a=0): return U(*[G(affinity.rotate(s.g, a + 360 * i / n, origin=(0, 0))) for i in range(n)])
def squash(s, kx, ky=1): return flip(s, kx, ky)
def star(n, r, r2, a=0, x=0, y=0): f = np.radians(a - 90 + np.arange(2 * n) * 180 / n); q = np.where(np.arange(2 * n) % 2, r2, r); return G(Polygon(np.stack([x + q * np.cos(f), y + q * np.sin(f)], 1)))
def leaf(x, y, a, l, w):
    """A pointed leaf that starts at x,y and grows in direction a (0 = right, 90 = down)."""
    return at(S(f'0,0* {l * .35},{-w / 2} {l},0* {l * .35},{w / 2}'), x, y, 1, a)
def petal(x, y, a, l, w): return at(S(f'0,0* {l * .6},{-w / 2} {l},0 {l * .6},{w / 2}'), x, y, 1, a)
def moon(x, y, r, a=0, k=.42): return at(C(0, 0, r) - C(0, -r * k * 1.25, r * (1.02 - k * .32)), x, y, 1, a)      # horns up when a = 0
def twig(t, n, l, w, stem=1.2, sides=(-1, 1), spread=42):
    """A branch along a line, with pairs of leaves."""
    c = LineString(spline(t)); out = [brush(np.array(c.coords), stem)]
    for i in range(n):
        s = (i + .5) / n; p, q = c.interpolate(s, True), c.interpolate(min(1, s + .01), True); a = math.degrees(math.atan2(q.y - p.y, q.x - p.x)); out += [leaf(p.x, p.y, a + k * spread, l, w) for k in sides]
    e, f = c.interpolate(1, True), c.interpolate(.98, True); return U(*out, leaf(e.x, e.y, math.degrees(math.atan2(e.y - f.y, e.x - f.x)), l, w))
def chequer(x0, y0, x1, y1, nx, ny, odd=0): a, b = (x1 - x0) / nx, (y1 - y0) / ny; return U(*[R(x0 + i * a, y0 + j * b, x0 + (i + 1) * a, y0 + (j + 1) * b) for i in range(nx) for j in range(ny) if (i + j) % 2 == odd])
def key(n, h, u=None, w=None):
    """A running key (meander): n units, h high, starting at 0,0."""
    u = u or h * 1.25; w = w or h / 7; k = lambda x, y: f'{x * u},{y * h}'; e = w / 2 / h
    return U(*[Z(' '.join(k(i + a, b) for a, b in ((-.02, 1 - e), (.1, 1 - e), (.1, e), (.86, e), (.86, .72), (.42, .72), (.42, .40), (.60, .40))), w) + Z(' '.join(k(i + a, b) for a, b in ((.1, 1 - e), (1.02, 1 - e))), w) for i in range(n)])
def fret(n, h, u=None, w=None): u = u or h * 1.2; w = w or h / 4; return U(*[Z(' '.join(f'{(i + a) * u},{b * h}' for a, b in ((-.02, .88), (.25, .88), (.25, .12), (.75, .12), (.75, .88), (1.02, .88))), w) for i in range(n)])      # battlements
def bend(s, length, r, kx=1):
    """Lays a strip (0..length along x, y up to the outside) around a circle of radius r; kx makes it an oval."""
    g = s.g.segmentize(1); f = lambda x, y: (np.asarray(r + np.asarray(y)) * np.sin(np.asarray(x) / length * 2 * np.pi) * kx, -np.asarray(r + np.asarray(y)) * np.cos(np.asarray(x) / length * 2 * np.pi)); return G(transform(f, g).buffer(0))
def keyring(n, r, h, kx=1): return bend(at(flip(key(n, h), 1, -1), 0, h), n * h * 1.25, r, kx)
def fretring(n, r, h, kx=1, w=None): return bend(fret(n, h, w=w), n * h * 1.2, r, kx)
def teeth(n, r, h, inside=True, kx=1):
    """A ring of triangles, points to the middle or outward."""
    return U(*[squash(G(affinity.rotate(Polygon([(-math.pi * r / n * .92, -r), (math.pi * r / n * .92, -r), (0, -r + (h if inside else -h))]), 360 * i / n, origin=(0, 0))), kx) for i in range(n)])
def dots(n, r, d, kx=1, a=0): return U(*[C(r * kx * math.sin(math.radians(a + 360 * i / n)), -r * math.cos(math.radians(a + 360 * i / n)), d) for i in range(n)])
def saw(x0, x1, n, h, y=0): u = (x1 - x0) / n; return U(*[poly(f'{x0 + i * u},{y} {x0 + (i + 1) * u},{y} {x0 + (i + .5) * u},{y + h}') for i in range(n)])
def zigzag(x0, x1, n, h, y=0, w=1.6): u = (x1 - x0) / n / 2; return Z(' '.join(f'{x0 + i * u},{y + (h if i % 2 else 0)}' for i in range(2 * n + 1)), w)
def wave(x0, x1, n, h, y=0, w=2): u = (x1 - x0) / n / 2; return L(' '.join(f'{x0 + i * u},{y + (h / 2 if i % 2 else -h / 2)}' for i in range(2 * n + 1)), w)
def rim(kx, w=2.5, r=50): return squash(C(0, 0, r), kx) - squash(C(0, 0, r), kx).fat(-w)
def feather_wing(x, y, a, l, n=7, w=4.2, spread=62, k=1):
    """A wing of n feathers that fan out from x,y; the first points to a."""
    return U(*[at(S(f'0,0* {q * .5},{-w * .5} {q},{-w * .25} {q * 1.03},{w * .3} {q * .5},{w * .45}'), x, y, 1, a + spread * i / (n - 1) * k) for i in range(n) for q in [l * (1 - .5 * (i / (n - 1)) ** 1.3)]])
def finished(file):
    """A finished drawing (an svg: closed outlines, a first point and then steps), 100 high round the middle."""
    head, d = re.search(r'viewBox="0 0 (\d+) 2000".* d="([^"]+)"', open(file, encoding='utf-8').read(), re.S).groups(); g = Polygon()
    for r in d.split('z')[:-1]: g = g.symmetric_difference(Polygon(np.cumsum(np.array(re.findall(r'-?\d+', r), int).reshape(-1, 2), 0)).buffer(0))
    return G(affinity.scale(affinity.translate(g, -int(head) / 2, -1000), .05, .05, origin=(0, 0)))
def his(name):
    """A figure from a picture the user sent (his_pictures/<name>.svg): only its background is cut away."""
    return finished(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'his_pictures', name + '.svg'))
