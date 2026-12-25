"""Step 2d: chest armour. The mod only paints cuirasses on flat torsos, so each design is modelled here on the user's base body, after the paint.

1. The torso is unrolled: 'round' (sideways = the way round the body from the middle of the chest, up = height), 'front', 'back' and 'top' (seen flat from there).
2. A plate is an outline on that picture, laid on the body's own faces at a height above the skin; its middle may stand out further, with a bevelled rim.
3. An armour is a list of plates; UNITS_OF names the mod's models that wear it.
"""
import os, sys, json, pickle; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mapbox_earcut, numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from lib import cult
from paint import cross, wearers
R = json.load(open(os.environ['ACC_WORK'] + '/ref.json'))['BASE BODY.001']; V = np.array(R['v'])
T = np.array([(p[0], p[i], p[i + 1]) for p in R['polys'] for i in range(1, len(p) - 1)])
c = V[T].mean(1); T = T[(c[:, 2] > .45) & (c[:, 2] < 1.37) & (abs(c[:, 0]) < .5)]
N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); AREA = np.linalg.norm(N, axis=1); T, N = T[AREA > 1e-9], N[AREA > 1e-9]
out = np.sign((N * (V[T].mean(1) - [0, 0, .95]) * [1, 1, .3]).sum(1)); T[out < 0] = T[out < 0][:, ::-1]; N *= out[:, None]; N /= np.linalg.norm(N, axis=1, keepdims=True)
_n = {}
for t, n in zip(T, N):
    for v in t: _n.setdefault(tuple(V[v].round(3)), []).append(n)
VN = np.array([(lambda s: s / np.linalg.norm(s))(sum(_n[k])) if (k := tuple(p.round(3))) in _n else [0, 0, 0] for p in V])
WAY = .30                                                                        # one radian round the body counts as this much width
VIEW = dict(front=(lambda p: p[:, [0, 2]], lambda n: n[1] > .15), back=(lambda p: p[:, [0, 2]] * [-1, 1], lambda n: n[1] < -.15), top=(lambda p: p[:, [0, 1]], lambda n: n[2] > .45))
def faces(view):
    """The body's faces on the unrolled picture: (triangle, its corners there)."""
    for t, n in zip(T, N):
        if view != 'round':
            f, ok = VIEW[view]
            if ok(n): yield t, f(V[t])
        elif abs(n[2]) < .75:
            a = np.arctan2(V[t][:, 0], V[t][:, 1])
            if np.ptp(a) > np.pi: a = np.where(a < 0, a + 2 * np.pi, a)
            for s in (-2 * np.pi, 0, 2 * np.pi): yield t, np.stack([(a + s) * WAY, V[t][:, 2]], 1)
def dome(view, x, z, r, low, high, around=12):
    """A round boss: a disc standing on the skin at (x, z), rising to `high` in its middle."""
    for t, u in faces(view):
        if abs(cross(u[1] - u[0], u[2] - u[0])) > 1e-8 and Polygon(u).buffer(1e-6).contains(Point(x, z)):
            b, g = np.linalg.solve(np.array([u[1] - u[0], u[2] - u[0]]).T, np.array([x, z]) - u[0]); w = np.array([1 - b - g, b, g]); break
    o, n = w @ V[t], w @ VN[t]; n = n / np.linalg.norm(n); up = np.array([0, 0, 1.]) - n * n[2]; up /= np.linalg.norm(up); side = np.cross(up, n); a = np.arange(around) * 2 * np.pi / around
    ring = lambda q, h: o + n * h + (np.cos(a)[:, None] * side + np.sin(a)[:, None] * up) * q
    P = np.concatenate([ring(r, low - .03), ring(r, low), ring(r * .62, low + (high - low) * .78), [o + n * high]]); F = []; k = np.arange(around); j = (k + 1) % around
    for s in (0, around): F += [(s + p, s + q, s + q + around) for p, q in zip(k, j)] + [(s + p, s + q + around, s + p + around) for p, q in zip(k, j)]
    return P, np.array(F + [(2 * around + p, 2 * around + q, 3 * around) for p, q in zip(k, j)])
def plate(view, G, low=.02, more=0., rim=.02):
    """Outline G as a plate: `low` above the skin, `more` in its middle, reached over `rim`."""
    G = G.buffer(0); P, F = [], []; e = G.boundary; inner = G.buffer(-rim) if more else None
    zones = [G] if inner is None or inner.is_empty else [inner, G.difference(inner)]
    def rise(q):
        d = e.distance(Point(q))
        return low + (more * min(d / rim, 1) if more else 0)
    for t, u in faces(view):
        tri = Polygon(u); w = cross(u[1] - u[0], u[2] - u[0])
        if abs(w) < 1e-8 or not tri.intersects(G): continue
        M = np.linalg.inv(np.array([u[1] - u[0], u[2] - u[0]]).T)
        def lift(q, h): b, g = M @ (q - u[0]); a = np.array([1 - b - g, b, g]); n = a @ VN[t]; return a @ V[t] + n / np.linalg.norm(n) * h
        for z in zones:
            x = tri.intersection(z)
            for s in getattr(x, 'geoms', [x]):
                if s.geom_type != 'Polygon' or s.area < 2e-6: continue
                rings = [np.array(r_.coords)[:-1] for r_ in (s.exterior, *s.interiors)]; v = np.concatenate(rings)
                I = mapbox_earcut.triangulate_float64(v, np.cumsum([len(r_) for r_ in rings]).astype(np.uint32)).reshape(-1, 3).astype(int); n = len(P)
                P += [lift(q, rise(q)) for q in v]
                for a in I:
                    k = cross(v[a[1]] - v[a[0]], v[a[2]] - v[a[0]])
                    if abs(k) > 1e-8: F.append((a if k * w > 0 else a[::-1]) + n)
                ring = rings[0]; ccw = 1 if Polygon(ring).exterior.is_ccw else -1
                for a, b in zip(ring[::ccw], np.roll(ring[::ccw], -1, 0)):        # the plate's edge, down to the skin
                    if np.linalg.norm(a - b) > 1e-5 and e.distance(Point((a + b) / 2)) < 1e-5:
                        n = len(P); P += [lift(a, rise(a)), lift(b, rise(b)), lift(b, .002), lift(a, .002)]; q = [(n, n + 3, n + 2), (n, n + 2, n + 1)]; F += q if w > 0 else [f[::-1] for f in q]
    return np.array(P), np.array(F)
both = lambda g: unary_union([g, affinity.scale(g, -1, 1, origin=(0, 0))])
poly = lambda *p: Polygon(p).buffer(0)
def tube(low, high):
    """All the way round: lower and upper edge as (degrees from the chest's middle, height) of one half."""
    return both(poly(*[(np.radians(a) * WAY, z) for a, z in low], *[(np.radians(a) * WAY, z) for a, z in high[::-1]]))
strap = lambda w, *p: LineString(p).buffer(w / 2, cap_style=2, join_style=2)
HIGH = [(0, 1.215), (30, 1.245), (62, 1.27), (76, 1.14), (92, 1.10), (106, 1.14), (118, 1.27), (150, 1.27), (180, 1.27)]    # neckline and arm openings
OVER = [('top', both(box(.135, -.16, .285, .16)), .02)]                         # over the shoulders
SHORT = [(0, .70), (25, .725), (60, .79), (90, .80), (125, .79), (180, .765)]
EVEN = [(0, .765), (180, .765)]
MUSCLE = [('round', tube(SHORT, HIGH), .02), *OVER,
    ('front', both(poly((.015, 1.075), (.03, 1.21), (.20, 1.225), (.285, 1.17), (.27, 1.08), (.17, 1.035), (.07, 1.04))), .02, .024, .045),
    *[('front', both(poly((.012, a), (.012, b), (.105, b + .006), (.115, a + .008))), .02, .011, .018) for a, b in ((.955, 1.02), (.88, .945), (.785, .87))],
    ('front', both(poly((.135, .84), (.135, 1.005), (.225, 1.03), (.235, .90))), .02, .009, .03),
    ('back', both(poly((.02, 1.00), (.03, 1.20), (.21, 1.24), (.27, 1.12), (.17, 1.00))), .02, .016, .05), ('back', both(poly((.015, .82), (.02, .98), (.10, .97), (.12, .83))), .02, .010, .03)]
SASH = [('round', box(-np.pi * WAY, .80, np.pi * WAY, .85), .034), ('front', poly((-.035, .79), (-.035, .86), (.035, .86), (.035, .79)), .05), ('front', both(poly((.005, .80), (.03, .80), (.075, .655), (.045, .645))), .042)]
FLAPS = [('front', both(poly((.075, 1.02), (.075, 1.30), (.27, 1.30), (.25, 1.10), (.17, 1.02))), .036), ('top', both(box(.125, -.16, .30, .16)), .036), ('back', poly((-.27, 1.12), (-.27, 1.36), (.27, 1.36), (.27, 1.12)), .036)]
LINEN = [('round', tube(EVEN, HIGH), .02), *FLAPS]
CROSS = [('back', unary_union([strap(.05, (-.27, 1.30), (.22, .86)), strap(.05, (.27, 1.30), (-.22, .86))]), .014), ('top', both(box(.20, -.16, .27, .16)), .014)]
BELT = ('round', box(-np.pi * WAY, .795, np.pi * WAY, .855), .016)
GIRTH = ('round', box(-np.pi * WAY, .93, np.pi * WAY, .985), .014)
ARMOUR = {
    'muscle cuirass': MUSCLE, 'muscle cuirass with sash': MUSCLE + SASH, 'linen cuirass': LINEN,
    'linen cuirass with scales': LINEN + [('round', box(-np.pi * WAY, a, np.pi * WAY, a + .036), .030) for a in (.86, .90, .94)],
    'scale corselet': [*[('round', tube([(k * 9, z + .035 * ((k + n) % 2)) for k in range(21)], [(0, z + .045), (180, z + .045)]), low) for n, (z, low) in enumerate(((.765, .03), (.865, .038), (.965, .046)))],
        ('round', tube([(0, .81), (180, .81)], [(0, .91), (180, .91)]), .03), ('round', tube([(0, .91), (180, .91)], [(0, 1.01), (180, 1.01)]), .038), ('round', tube([(0, 1.01), (180, 1.01)], HIGH), .046), ('top', both(box(.135, -.16, .285, .16)), .046)],
    'mail coat': [('round', tube([(0, .53), (180, .53)], [(0, .80), (180, .80)]), .035), ('round', tube([(0, .78), (180, .78)], HIGH), .022), *OVER, ('round', box(-np.pi * WAY, .785, np.pi * WAY, .835), .04)],
    'three discs': [*[(v, (x, z, .1), .026, .055) for v in ('front', 'back') for x, z in ((-.105, 1.135), (.105, 1.135), (0, .96))],
        *[(v, poly((-.215, 1.09), (-.20, 1.235), (.20, 1.235), (.215, 1.09), (.10, .87), (-.10, .87)), .016) for v in ('front', 'back')], ('top', both(box(.15, -.16, .22, .16)), .016), GIRTH],
    'square breastplate': [('front', box(-.135, .935, .135, 1.205), .022, .016, .02), ('front', box(-.085, .985, .085, 1.155), .042, .006, .012), ('front', both(strap(.05, (.235, 1.30), (.125, 1.18))), .014), GIRTH, *CROSS],
    'round breastplate': [('front', (0, 1.075, .15), .03, .06), ('front', (0, 1.075, .045), .06, .078), ('back', (0, 1.075, .12), .03, .055),
        *[(v, both(strap(.045, (.25, 1.30), (0, 1.07))), .012) for v in ('front', 'back')], ('front', both(strap(.045, (0, 1.07), (.27, .86))), .012), ('back', both(strap(.045, (0, 1.07), (.24, .86))), .012), ('top', both(box(.215, -.16, .275, .16)), .012), BELT],
    'harness with medals': [*[(v, both(strap(.035, (.19, 1.30), (.17, .80))), .014) for v in ('front', 'back')], *[(v, box(-.19, z - .0175, .19, z + .0175), .016) for v in ('front', 'back') for z in (1.15, 1.00, .87)],
        *[('front', (x, z, .05), .026, .042) for x, z in ((-.17, 1.15), (0, 1.15), (.17, 1.15), (-.165, 1.00), (0, 1.00), (.165, 1.00), (0, .87))], ('top', both(box(.17, -.16, .215, .16)), .014)],
}
UNITS_OF = {'muscle cuirass': [10, 13, 14, 80, 95, (97, 'Thureophoroi'), 129, 136, 141], 'muscle cuirass with sash': [89, 100, 122],
    'linen cuirass': [15, 86, 101, (97, 'Aanatim'), (91, 'Deuteroi')], 'linen cuirass with scales': [92, 93, (11, 'Dorkim'), (12, '^Thorakitai')], 'scale corselet': [43, 111, (81, 'Auxilia')],
    'mail coat': [(12, 'Mesoorianim'), 64, (81, 'Agema|Thorakitai'), 133, 138], 'three discs': [142], 'square breastplate': [113], 'round breastplate': [24, 77, (12, 'Scortamareva')], 'harness with medals': [125]}
OUT = []
for name, plates in ARMOUR.items():
    Ps, Fs, n = [], [], 0
    for view, G, *how in plates:
        P, F = dome(view, *G, *how) if isinstance(G, tuple) else plate(view, G, *how)
        if len(F): Ps.append(P); Fs.append(F + n); n += len(P)
    P, F = np.concatenate(Ps), np.concatenate(Fs); models = [m if isinstance(m, int) else m[0] for m in UNITS_OF[name]]
    OUT.append(dict(cat='chest piece', coll='chest pieces', bone='bone_torso', P=P, F=F, uv=P[:, [0, 2]], src=models, units=wearers(UNITS_OF[name]), cult=[c for c in dict.fromkeys(map(cult, models)) if c], mode='traced', what=name))
if __name__ == '__main__': pickle.dump(OUT, open(os.environ['ACC_WORK'] + '/armour.pkl', 'wb')); print(len(OUT), [(o['what'], len(o['F'])) for o in OUT])
