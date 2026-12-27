"""Takes every symbol (full shields and signs alike) and the researched pieces named in shield_tags.txt apart by its tags, from its own
vectors, nothing redrawn. A symbol without a tag line is one main symbol.

1. Pieces (standard technique: connected components, then a nesting test): seen in its oval made a circle of radius 1 (a sign or
   researched piece: the circle round its farthest point), each tagged part takes the ink of its region that earlier parts left. Ink
   closer than .024 is one piece, and a piece lying inside another's outline belongs to it (an eye's pupil, a star's centre). A piece
   is never cut: it goes whole to the side where most of it lies. Only strips (borders, bands, routes) are cut along their region.
2. Copies and strips: copies of one shape (turned or mirrored) are one group: the first is the piece, each copy a slot (a pair of
   mirrored figures is one figure in two slots); copies turned round make one sign (rays of a star); each other group is its own piece,
   a much smaller one a decoration. A strip (border, band, line route, arc route) is unrolled along its route (nearest point on the
   route, offset across it); its repeat is found by autocorrelation and one clean unit is kept, so it can be laid along any route.
3. The result: the layout of each symbol (its slots and routes, for the shield maker) and its pieces (for its home's rows); a radial
   main keeps the circular centre inside it (the centre is also a piece by itself); the whole design inside the border is also a main.
"""
import math, os, re
import cairo
import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
TURNING = ('star', 'rosette', 'crescent', 'moon', 'spiral', 'triskele', 'whirl', 'leaf', 'petal', 'wheel', 'sun', 'ring', 'lozenge', 'knot',
           'circle', 'pellet', 'scroll', 'torc', 'S-', 'cross', 'roundel', 'hexafoil', 'triquetra', 'palmette', 'sprig', 'lotus', 'shell',
           'zigzag', 'arrow', 'spearhead', 'feather', 'wave', 'curl', 'hook', 'sign', 'awen', 'dot')      # signs that look right turned any way
ROW = {'main': 'theme', 'centre': 'centre', 'border': 'border', 'decoration': 'decoration', 'whole': 'whole', 'division': 'whole'}
FREE = ('main', 'centre', 'decoration', 'whole')  # pieces placed by their own shape; a border is a strip laid along a route; a division fits the shield

def polys(g): return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and not p.is_empty]

def tags():
    """name -> list of (part, words) for every line of shield_tags.txt; '@home: name' for a researched piece."""
    out = {}
    for line in open(os.path.join(HERE, 'shield_tags.txt'), encoding='utf-8'):
        if line[0] == '#' or '|' not in line: continue
        name, rest = (x.strip() for x in line.split('|'))
        out[name] = [p.split() for p in rest.split(';')]
    return out

# ---------------- SECTION: REGIONS -- the words of a tag as an area of the circle
BIG = 3
WORDS = ('fixed', 'long', 'fit')
def region(words, part):
    """The area named by the words after the part's name, in the circle of radius 1; None = all that is left."""
    w = [x for x in words if x not in WORDS]
    if not w: return None
    k = w[0]
    if re.match(r'^[\d.]+$', k):
        r = float(k); disc = Point(0, 0).buffer(r, 256)
        return box(-BIG, -BIG, BIG, BIG).difference(disc) if part == 'border' else disc
    if k in ('qa', 'qb'): return SECOND['quarters'] if k == 'qa' else box(-BIG, -BIG, 0, 0).union(box(0, 0, BIG, BIG))
    a, b = float(w[1]), float(w[2]) if len(w) > 2 else BIG
    if k == 'r': return Point(0, 0).buffer(b, 256).difference(Point(0, 0).buffer(a, 256))
    if k == 'x': return box(a, -BIG, b, BIG)
    if k == 'y': return box(-BIG, a, BIG, b)
    if k == 'ax': return box(a, -BIG, b, BIG).union(box(-b, -BIG, -a, BIG))
    if k == 'ay': return box(-BIG, a, BIG, b).union(box(-BIG, -b, BIG, -a))
    if k == 'box': return box(-BIG, -BIG, BIG, BIG).difference(box(-a, -a, a, a))
    raise ValueError(f'unknown region {words}')

SECOND = {'halves': box(0, -BIG, BIG, BIG), 'upper': box(-BIG, -BIG, BIG, 0), 'lower': box(-BIG, 0, BIG, BIG),
          'quarters': box(0, -BIG, BIG, 0).union(box(-BIG, 0, 0, BIG))}

# ---------------- SECTION: COPIES -- pieces that are copies of each other, and how each lies against the first
def centred(g): c = g.centroid; return affinity.translate(g, -c.x, -c.y)

def overlap(a, b):
    u = a.union(b).area; return a.intersection(b).area / u if u else 0

def pose(a, b):
    """How b lies against a: (turn in degrees, mirrored left-right) with the best overlap, and that overlap."""
    if abs(a.area - b.area) > .25 * max(a.area, b.area): return None, 0
    A, B = centred(a).simplify(.004), centred(b).simplify(.004); best = (None, 0)
    if abs(A.length - B.length) > .3 * max(A.length, B.length): return None, 0
    look = lambda t, mir: overlap(affinity.rotate(affinity.scale(A, -1, 1, origin=(0, 0)) if mir else A, t, origin=(0, 0)), B)
    for mir in (False, True):
        for t in range(0, 360, 15):
            o = look(t, mir)
            if o > best[1]: best = ((t, mir), o)
    if best[0] is None: return best
    (t, mir), o = best
    for d in (-10, -5, 5, 10):                                                        # the coarse turn made finer
        o2 = look((t + d) % 360, mir)
        if o2 > best[1]: best = (((t + d) % 360, mir), o2)
    return best

def radial(g):
    """Looks the same turned by a part of a full turn (a star, a rosette, a wheel): the number of parts, else 0."""
    A = centred(g)
    if A.area == 0: return 0
    for n in (12, 10, 8, 6, 5, 4, 3):
        if overlap(A, affinity.rotate(A, 360 / n, origin=(0, 0))) > .8: return n
    return 0

def mid(g): x0, y0, x1, y1 = g.bounds; return (x0 + x1) / 2, (y0 + y1) / 2

def hollow(g):
    """A radial sign with an empty middle (rays round nothing): it wants a centre piece."""
    A = centred(g); x0, y0, x1, y1 = A.bounds; r = max(x1 - x0, y1 - y0) / 2
    return bool(radial(g)) and not A.intersects(Point(0, 0).buffer(.18 * r))

def core(g):
    """The radius (share of the piece's height) round its middle inside which the piece is a circular design of its own (a disc, rings,
    a star's round centre: circular ink closed by its own round outline, not the inside of a solid body): what a boss may hide.
    1 = the whole piece is circular; 0 = none."""
    x0, y0, x1, y1 = g.bounds; c = mid(g); h = y1 - y0; R = math.hypot(x1 - x0, y1 - y0) / 2; best = 0
    E = np.array(g.boundary.segmentize(R / 200).coords if g.boundary.geom_type == 'LineString' else [p for l in g.boundary.geoms for p in l.segmentize(R / 200).coords])
    dist = np.sort(np.hypot(*(E - c).T)); step = R / 200                              # outline points by distance: a closed circle has 2 pi d / step of them near d
    circles = [d for d in np.unique(np.round(dist / step)) * step if d > 0 and ((dist > d * .97) & (dist < d * 1.03)).sum() * step > .6 * 2 * math.pi * d]
    for f in np.arange(.02, 1.001, .02):
        d = Point(c).buffer(f * R, 128); part = g.intersection(d)
        if part.area > 1e-9 and min(overlap(part, affinity.rotate(part, a, origin=c)) for a in (11, 23, 37)) < .97: break
        if any(x <= f * R for x in circles): best = f * R
    else: return 1 if best else 0
    return round(best / h, 3)

def roundish(g):
    """A circular thing: a ring or disc closes its outline (ink at the outermost tenth of its radius all round)."""
    c = Point(mid(g)); R = max(c.distance(Point(p)) for p in polys(g) for p in p.exterior.coords) if polys(g) else 0
    if not R: return False
    band = g.intersection(c.buffer(R * 1.001, 128).difference(c.buffer(R * .9, 128)))
    hits = sum(1 for a in range(0, 360, 5) if band.intersects(LineString([c.coords[0], (c.x + 1.1 * R * math.cos(math.radians(a)), c.y + 1.1 * R * math.sin(math.radians(a)))])))
    return hits >= 70

def pieces(ink):
    """The ink split into pieces: ink closer than .024 is one piece, a straight level line is its own piece (a ground line under
    figures), a smaller piece inside another's outline or close by it belongs to it, and two small mirrored copies close together are one."""
    level = [p for p in polys(ink) if p.bounds[2] - p.bounds[0] > .35 and p.bounds[3] - p.bounds[1] < .045]
    if level: ink = ink.difference(unary_union(level).buffer(.001))
    out = []
    for c in polys(unary_union([p.buffer(.012) for p in polys(ink)])):
        m = unary_union([p for p in polys(ink) if c.contains(p.representative_point())])
        if not m.is_empty: out.append(m)
    out.sort(key=lambda m: -m.area); merged = []
    for m in out:
        filled = lambda h: unary_union([Polygon(p.exterior) for p in polys(h)])          # a thin ring round other pieces is no body that holds them
        host = next((h for h in merged if h[0].area > m.area and h[0].area > .2 * filled(h[0]).area and filled(h[0]).buffer(.005).contains(m)), None)
        if host: host[0] = host[0].union(m)
        else: merged.append([m])
    out = [m[0] for m in merged]
    def size(m): b = m.bounds; return max(b[2] - b[0], b[3] - b[1])
    for i in sorted(range(len(out)), key=lambda i: out[i].area):                   # a much smaller part close by is part of it (a beard, a wing, a brow, a trunk's rings)
        m = out[i]
        near = [j for j, h in enumerate(out) if h is not None and m is not None and j != i and (m.area < .35 * h.area or m.bounds[3] - m.bounds[1] < .5 * (h.bounds[3] - h.bounds[1]) and m.area < h.area) and h.distance(m) < .1 and h.area > .2 * unary_union([Polygon(p.exterior) for p in polys(h)]).area]
        if near: j = min(near, key=lambda j: out[j].distance(m)); out[j] = out[j].union(m); out[i] = None
    for i, m in enumerate(out):                                                     # two small mirrored copies close together are one sign
        if m is None or size(m) > .35: continue
        for j in range(i + 1, len(out)):
            h = out[j]
            if h is not None and size(h) <= .35 and h.distance(m) < .3 * size(m) and pose(m, h)[1] > .6: out[i] = m = m.union(h); out[j] = None
    return [m for m in out if m is not None] + level

def group(ps):
    out = []
    for m in ps:
        for gr in out:
            how, o = pose(gr[0], m)
            if o > .6: gr[1].append((m, how)); break
        else: out.append([m, [(m, (0, False))]])
    return out

def groups(ink):
    """Copies of one shape together: [(first piece, [(piece, (turn, mirrored))...])], biggest first. Copies turned round one point
    close by, away from the middle (the rays of a star), are one piece with what lies among them."""
    ps = sorted(pieces(ink), key=lambda m: -m.area)
    for one, copies in group(ps):
        if len(copies) < 3 or all(t in (0, 180) for _, (t, _) in copies): continue
        C = np.array([c.centroid.coords[0] for c, _ in copies]); m = C.mean(0); b = one.bounds; size = max(b[2] - b[0], b[3] - b[1])
        if np.hypot(*(C - m).T).max() > 1.6 * size or math.hypot(*m) < .2: continue      # copies round the shield's middle stay copies
        star = Point(m).buffer(np.hypot(*(C - m).T).max() + size)
        inside = [p for p in ps if star.contains(p.centroid)]; ps = [p for p in ps if p not in inside] + [unary_union(inside)]
    return group(sorted(ps, key=lambda m: -m.area))

def upright_first(gr):
    """The copy nearest the top stands first, and the others' turns are taken against it."""
    one, copies = gr
    if len(copies) < 2: return gr
    top = min(copies, key=lambda c: (round(c[0].centroid.y, 2), abs(c[0].centroid.x)))
    if top[0] is one: return gr
    return [top[0], [(m, pose(top[0], m)[0]) for m, _ in copies]]

# ---------------- SECTION: STRIPS -- a border or band unrolled along its route, and its repeating unit
ROWS_PX = 32                                                                       # raster rows across a strip

def frame(pts, closed):
    P = np.array(pts, float)
    if closed: P = np.vstack([P, P[:1]])
    seg = P[1:] - P[:-1]; ln = np.hypot(*seg.T); return P, seg, ln, np.concatenate([[0], np.cumsum(ln)])

def project(V, P, seg, ln, cum):
    """Each point's place along the route and its offset to the route's left (normal = tangent turned a quarter)."""
    s, off = np.empty(len(V)), np.empty(len(V))
    for i in range(0, len(V), 2000):
        v = V[i:i + 2000]; d = v[:, None, :] - P[None, :-1, :]
        t = np.clip((d * seg[None]).sum(2) / ln[None] ** 2, 0, 1); q = P[None, :-1, :] + t[..., None] * seg[None]
        j = np.argmin(((v[:, None, :] - q) ** 2).sum(2), 1); k = np.arange(len(v)); tan = seg[j] / ln[j, None]
        s[i:i + 2000] = cum[j] + t[k, j] * ln[j]; off[i:i + 2000] = ((v - q[k, j]) * np.stack([-tan[:, 1], tan[:, 0]], 1)).sum(1)
    return s, off

def raster(g, length, cpd=ROWS_PX):
    """The strip as a picture: ROWS_PX rows across, cpd columns per thickness along."""
    cols = max(8, int(math.ceil(length * cpd))); f = cairo.ImageSurface(cairo.FORMAT_A8, cols, ROWS_PX); c = cairo.Context(f)
    c.scale(cpd, ROWS_PX); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    for p in polys(g):
        for r in (p.exterior, *p.interiors):
            for i, (x, y) in enumerate(r.coords): (c.line_to if i else c.move_to)(x, y)
            c.close_path()
    c.fill(); f.flush(); return np.frombuffer(f.get_data(), np.uint8).reshape(ROWS_PX, -1)[:, :cols].astype(float) / 255

def strip(ink, pts, closed, t):
    """The ink unrolled along the route (x along it, y across: 0 on the side away from the normal, 1 on it, thickness t made 1) and
    its unit: dict(g, P = the unit's length, plain = the same all along, repeat = a repeating unit (else laid once along a route))."""
    P, seg, ln, cum = frame(pts, closed); L = cum[-1]; s0 = 0
    if closed:                                                                     # the seam where least ink crosses the route
        def across(s):
            j = min(np.searchsorted(cum, s) - 1, len(seg) - 1); j = max(j, 0); tan = seg[j] / ln[j]; p = P[j] + tan * (s - cum[j]); n = np.array([-tan[1], tan[0]])
            return LineString([p - n * t, p + n * t])
        s0 = min(np.linspace(0, L, 181)[:-1], key=lambda s: ink.intersection(across(s)).length); ink = ink.difference(across(s0).buffer(.002))
    out = []
    for p in polys(ink.segmentize(t / 10)):
        rings = []
        for r in (p.exterior, *p.interiors):
            V = np.array(r.coords); s, off = project(V, P, seg, ln, cum)
            x = ((s - s0) % L if closed else s) / t; y = off / t + .5; rings.append(np.stack([x, y], 1))
        q = Polygon(rings[0], rings[1:]).buffer(0)
        if not q.is_empty: out.append(q)
    g = unary_union(out); length = L / t
    if not closed:                                                                 # an open route: from the ink's first to its last
        x0, _, x1, _ = g.bounds; cut = .15 * (x1 - x0)                          # without its ends, which the shield's edge cuts
        g = affinity.translate(g.intersection(box(x0 + cut, -1, x1 - cut, 2)), -x0 - cut, 0); length = x1 - x0 - 2 * cut
    cpd = min(ROWS_PX, 1600 / length); A = raster(g, length, cpd)                # columns per thickness: at most 1600 columns
    cols = A.shape[1]; top = min(cols // 2, int(16 * cpd)); ink_rows = A.mean(1) > .05; E = A.mean(1)[ink_rows, None] + .02
    def miss(k):                                                                   # how unlike each inked row is to itself moved by k (the worst third of the columns left out: a boss, a centre)
        d = (np.abs(A - np.roll(A, -k, 1)) if closed else np.abs(A[:, :cols - k] - A[:, k:]))[ink_rows]
        keep = max(1, int(.65 * d.shape[1])); d = np.partition(d, keep - 1, 1)[:, :keep].mean(1, keepdims=True) / E; return d.mean(), d.max()
    M, Mx = (np.array(v) for v in zip(*([(0, 0)] + [miss(k) for k in range(1, top)]))) if top > 2 and ink_rows.any() else (np.zeros(1), np.zeros(1))
    if top > 4 and Mx[1:].max() < .2:                                             # every row the same all along: one square of it
        x = length / 2 - .5; return dict(g=affinity.translate(g.intersection(box(x, -1, x + 1, 2)), -x, 0), P=1, plain=True, repeat=True)
    lows = [k for k in range(max(2, int(.3 * cpd)), top - 1) if M[k] <= M[k - 1] and M[k] <= M[k + 1]]          # the repeat: the shortest move nearly as good as the best
    tau = next((k for k in lows if M[k] < .15 and M[k] <= min(M[j] for j in lows) + .05), None)
    if tau is None: return dict(g=g, P=length, plain=False, repeat=False)
    if closed: tau = cols / round(cols / tau)
    T = int(round(tau)); n = cols if closed else cols - 2 * T                   # the cleanest full unit: least ink at its cuts, most like the next
    B = np.concatenate([A, A, A], 1) if closed else A; col = B.sum(0); D = np.abs(B[:, :-T] - B[:, T:]).sum(0)
    ink = np.concatenate([[0], np.cumsum(col)]); dif = np.concatenate([[0], np.cumsum(D)]); xs = np.arange(n)
    win = ink[xs + T] - ink[xs]; score = col[xs] + col[xs + T] + (dif[xs + T] - dif[xs]) / 4
    score = np.where(win >= .8 * np.percentile(win, 90), score, np.inf); x0 = int(np.argmin(score))
    U = length if closed else 0
    G = unary_union([g, affinity.translate(g, U, 0)]) if closed else g
    a, b = x0 / cpd, x0 / cpd + tau / cpd
    return dict(g=affinity.translate(G.intersection(box(a, -1, b, 2)), -a, 0), P=b - a, plain=False, repeat=True)

def same_strip(a, b):
    """Two units alike (or one the other turned across): their rasters overlap well."""
    if a['plain'] != b['plain'] or a['repeat'] != b['repeat'] or abs(math.log(a['P'] / b['P'])) > .25: return None
    L = max(a['P'], b['P']); cpd = min(ROWS_PX, 800 / L); A = raster(affinity.scale(a['g'], L / a['P'], 1, origin=(0, 0)), L, cpd)
    for flip in (False, True):
        g = affinity.scale(b['g'], L / b['P'], -1 if flip else 1, origin=(0, .5)); B = raster(g, L, cpd)
        for k in range(0, A.shape[1], 2):
            Bk = np.roll(B, k, 1); u = np.maximum(A, Bk).sum()
            if u and np.minimum(A, Bk).sum() / u > .75: return flip
    return None

def circle_pts(r, cx=0, cy=0, a0=0, a1=360, n=180):
    return [[round(cx + r * math.cos(math.radians(a)), 4), round(cy + r * math.sin(math.radians(a)), 4)] for a in np.linspace(a0, a1, n, endpoint=a1 - a0 < 360)]

# ---------------- SECTION: PARTS -- one symbol or researched piece taken apart
def family(aspect, part_tags):
    """'round', 'long' or 'rect' (a border along straight sides): the shape of shield a full shield is drawn for."""
    if any(t[:2] == ['border', 'box'] for t in part_tags): return 'rect'
    return 'round' if aspect > .85 else 'long'

def take(left, area, cut=False):
    """The ink of left that lies in area: each piece goes whole to the side where most of it lies; a strip's ink is cut at the area."""
    if area is None: return left, left.difference(left)
    if cut: ink = left.intersection(area)
    else:
        inside = [m for m in pieces(left) if m.area and m.intersection(area).area / m.area >= .5]
        ink = unary_union(inside) if inside else left.difference(left)
    return ink, left.difference(ink.buffer(1e-6)) if not ink.is_empty else left

SPECK = 1e-3 * math.pi                    # a piece smaller than this share of the circle is not a piece

def route_of(w):
    """A route tag: line x0 y0 x1 y1 t | arc cx cy r t | ring r t -> (points in the circle, closed, thickness)."""
    k, v = w[0], [float(x) for x in w[1:]]
    if k == 'line':
        (x0, y0, x1, y1, t), n = v, 40; return [[x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n] for i in range(n + 1)], False, t
    if k == 'arc':
        cx, cy, r, t = v; a = math.degrees(math.atan2(-cy, -cx)); return circle_pts(r, cx, cy, a - 120, a + 120, 120), False, t
    if k == 'ring': r, t = v; return circle_pts(r), True, t
    raise ValueError(f'unknown route {w}')

def take_apart(g, part_tags, whole=True):
    """g taken apart by its tags. Returns dict(family, aspect, split, inner, bands, parts=[dict(role, label, g, slots, ...)], lines).
    Free pieces (main, centre, decoration, whole) are in real proportions with the shield 100 high (a sign: its circle 100 wide),
    centred; a border piece is its unit, 1 thick; a division and the lines are in the circle of radius 50. Slots and routes are in the
    circle of radius 1. Parts marked extra have no slot: the whole design inside the border, a centre kept inside its main, and with
    'figures' each figure copied in it."""
    x0, y0, x1, y1 = g.bounds
    hw, hh = (max(-x0, x1, 1), max(-y0, y1, 50)) if whole else (max(-x0, x1, -y0, y1),) * 2
    n = affinity.scale(g, 1 / hw, 1 / hh, origin=(0, 0)); real = lambda s: affinity.scale(s, 50 * hw / hh, 50, origin=(0, 0))
    words = dict((t[0], t[1:]) for t in part_tags if t)
    split = words['split'][0] if 'split' in words else None
    if split:                                                                       # the dark field is the second part: turned into ink
        inside = n.convex_hull.buffer(-.02)
        if 'border' in words: inside = inside.difference(region(words['border'], 'border'))
        S = SECOND[split].intersection(inside)
        if n.intersection(S).area < n.intersection(inside.difference(S)).area:       # the dark field lies on the other side: mirror it there
            if split == 'upper': split = 'lower'
            elif split == 'lower': split = 'upper'
            else: n = affinity.scale(n, -1, 1, origin=(0, 0))
            S = SECOND[split].intersection(inside)
        n = n.difference(S).union(S.difference(n))
    left, parts, lines, inner, counts, design, units = n, [], [], 1.0, {}, [], []
    def label(role):
        counts[role] = counts.get(role, 0) + 1; return role if counts[role] == 1 else f'{role} {counts[role]}'
    def free(role, one, slots, **more):
        b = one.bounds
        parts.append(dict(role=role, label=label(role), g=centred(real(one)), size=[round(b[2] - b[0], 3), round(b[3] - b[1], 3)], slots=slots, **more))
    def route(ink, pts, closed, t, kind, **more):                                 # a strip on its route: its unit is a border piece
        u = strip(ink, pts, closed, t); twin = next(((q, f) for q in units for f in [same_strip(q, u)] if f is not None), None)
        if twin: name, flip = twin[0]['label'], twin[1]
        else:
            name, flip = label('border'), False; u['label'] = name; units.append(u)
            parts.append(dict(role='border', label=name, g=u['g'], P=round(u['P'], 4), plain=u['plain'], repeat=u['repeat']))
        parts.append(dict(role='route', label=name, kind=kind, pts=[[round(x, 3), round(y, 3)] for x, y in pts] if kind != 'edge' else [], closed=closed, t=round(t, 3), flip=flip, **more))
    for t in part_tags:
        if not t or t[0] in ('split', 'figures'): continue
        role, w = t[0], t[1:]
        if role == 'route':
            pts, closed, th = route_of(w); ink, left = take(left, LineString(pts).buffer(th / 2), True)
            if ink.area >= SPECK: route(ink, pts, closed, th, 'ring' if closed else 'line'); design.append(ink)
            continue
        if w[:1] == ['q']: w = [max(('qa', 'qb'), key=lambda q: left.intersection(region([q], role)).area)] + w[1:]      # the quarters with more ink
        ink, left = take(left, region(w, role), role in ('border', 'bands', 'vbands', 'band', 'vband'))
        if ink.is_empty or ink.area < SPECK: continue
        only = 'long' if 'long' in w else None
        if role == 'border':                                                       # along the edge: a ring, or a square on a straight-sided shield
            sq = w[0] == 'box'; V = np.concatenate([np.array(p.exterior.coords) for p in polys(ink)])
            r = np.abs(V).max(1) if sq else np.hypot(*V.T); lo, hi = np.percentile(r, 1), r.max(); m = (lo + hi) / 2
            pts = [[m * x, m * y] for x, y in ([[1, -1], [1, 1], [-1, 1], [-1, -1]] if sq else [])] or circle_pts(m)
            if sq: pts = [list(p) for a, b in zip(pts, pts[1:] + pts[:1]) for p in np.linspace(a, b, 30, endpoint=False)]
            inner = min(inner, lo); route(ink, pts, True, max(hi - lo, .02), 'edge', fixed='fixed' in w); continue
        if role in ('bands', 'vbands', 'band', 'vband'):                            # straight strips across the shield, each on its line
            axis = 1 if role in ('bands', 'band') else 0; spans = []
            for p in sorted(polys(ink), key=lambda p: p.bounds[axis]):
                a, b = p.bounds[axis], p.bounds[axis + 2]
                if spans and a <= spans[-1][1] + .02 and role in ('bands', 'vbands'): spans[-1] = [spans[-1][0], max(spans[-1][1], b), spans[-1][2] + [p]]
                elif spans and role in ('band', 'vband'): spans[-1] = [min(spans[-1][0], a), max(spans[-1][1], b), spans[-1][2] + [p]]
                else: spans.append([a, b, [p]])
            for a, b, ps in spans:
                s = unary_union(ps)
                if s.area < SPECK: continue
                c = (a + b) / 2; pts = [[x, c] for x in np.linspace(-1.2, 1.2, 25)] if axis else [[c, y] for y in np.linspace(1.2, -1.2, 25)]
                route(s, pts, False, b - a, 'line', band=role in ('bands', 'vbands'))
            design.append(ink); continue
        if role == 'division':                                                     # a field division: fitted to the shield's edge
            parts.append(dict(role='division', label=label('division'), g=affinity.scale(ink, 50, 50, origin=(0, 0)))); continue
        design.append(ink)
        if role == 'lines': lines.append(ink)
        elif role == 'whole':
            b = ink.bounds; free('whole', ink, [[round((b[0] + b[2]) / 2, 3), round((b[1] + b[3]) / 2, 3), 0, 0]], only=only, split=split, fit='fit' in w)
        else:                                                                               # main, centre, decoration: pieces in their own shape
            G = [upright_first(gr) for gr in groups(ink) if gr[0].area >= SPECK]
            if role in ('main', 'centre') and G and len(G[0][1]) >= 3 and any(t not in (0, 180) for _, (t, _) in G[0][1]): G = [[ink, [(ink, (0, False))]]]      # the biggest shape turned round (rays) makes one sign
            tall = max((gr[0].bounds[3] - gr[0].bounds[1] for gr in G), default=0)
            for k, (one, copies) in enumerate(G):
                b = one.bounds; filled = unary_union([Polygon(p.exterior) for p in polys(one)]).area
                thin = len(copies) == 1 and (max(b[2] - b[0], b[3] - b[1]) > 6 * min(b[2] - b[0], b[3] - b[1]) or Point(0, 0).distance(one.centroid) < .1 and one.area < .15 * filled)
                if role == 'decoration' and len(copies) == 1 and Point(0, 0).distance(one.centroid) < .1 or role == 'main' and thin: lines.append(one); continue      # a ring round the middle, a ground line
                r = 'decoration' if role == 'main' and one.bounds[3] - one.bounds[1] < .5 * tall else role       # beside the main subject a figure under half its height is a secondary symbol
                slots = [[round((c.bounds[0] + c.bounds[2]) / 2, 3), round((c.bounds[1] + c.bounds[3]) / 2, 3), t, int(m)] for c, (t, m) in copies]
                D_ = [math.hypot(x, y) for x, y, *_ in slots]
                if len(slots) >= 3 and min(D_) > .2 and max(D_) < 1.15 * min(D_):     # copies round the middle: each turned the same way to it (the first one's way)
                    a0 = math.degrees(math.atan2(slots[0][1], slots[0][0])) - slots[0][2]
                    for q in slots: q[2] = round((math.degrees(math.atan2(q[1], q[0])) - a0) % 360) if not q[3] else q[2]
                place = slots[0][:2] if len(slots) == 1 and math.hypot(*slots[0][:2]) > .3 else None
                free(r, one, slots, turned=any(t not in (0, 180) for _, (t, _) in copies), only=only, place=place, fit='fit' in w and r == 'main')
    centres = [p for p in parts if p['role'] == 'centre' and len(p['slots']) == 1 and math.hypot(*p['slots'][0][:2]) < .1]
    for c in centres:                                                              # a centre inside the main round it stays in that main
        host = next((p for p in parts if p['role'] == 'main' and len(p['slots']) == 1 and math.hypot(*p['slots'][0][:2]) < .1), None)
        if host is None: continue
        dx, dy = (c['slots'][0][0] - host['slots'][0][0]) * 50 * hw / hh, (c['slots'][0][1] - host['slots'][0][1]) * 50
        hb = host['g'].bounds; hc = ((hb[0] + hb[2]) / 2, (hb[1] + hb[3]) / 2); cb = c['g'].bounds
        cg = affinity.translate(c['g'], dx - (cb[0] + cb[2]) / 2 + hc[0], dy - (cb[1] + cb[3]) / 2 + hc[1])
        if Polygon(host['g'].convex_hull.exterior).buffer(.5).contains(cg) if host['g'].convex_hull.geom_type == 'Polygon' else False:
            host['g'] = host['g'].union(cg); c['extra'] = True; c['slots'] = []
    inside = unary_union(design) if design else None
    if inside is not None and not any(p['role'] == 'whole' for p in parts) and sum(p['role'] in FREE and not p.get('extra') for p in parts) > 1:
        free('whole', inside, [], extra=True, split=split)                             # the whole design, ready-made, as a main symbol
    if 'figures' in words and inside is not None:
        for one, copies in groups(inside):
            b = one.bounds
            if len(copies) >= 2 and max(b[2] - b[0], b[3] - b[1]) >= .25 and all(t in (0, 180) for _, (t, _) in copies):      # copies standing, not rays round
                free('main', upright_first([one, copies])[0], [], extra=True)
    return dict(family=family(hw / hh, part_tags) if whole or 'border' in words else 'any', aspect=hw / hh, split=split, inner=inner, sign=not whole,
                bands=any(p.get('band') for p in parts), parts=parts,
                lines=affinity.scale(unary_union(lines), 50, 50, origin=(0, 0)) if lines else None)
