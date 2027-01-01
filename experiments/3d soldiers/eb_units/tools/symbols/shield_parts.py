"""Takes every symbol (full shields and signs alike) and the researched pieces named in shield_tags.txt apart by its tags. The pieces are its
own vectors, nothing redrawn; the borders are generated from their patterns (borders.py). A symbol without a tag line is one main symbol.

1. Pieces (standard technique: connected components, then a nesting test): seen in its oval made a circle of radius 1 (a sign or
   researched piece: the circle round its farthest point), each tagged part takes the ink of its region that earlier parts left. A shape goes
   whole to the side where most of it lies; only the ink under a border is cut along its region. A main part is one piece whatever it is
   made of; "main each" and decorations are split: ink closer than .024 is one piece, a piece inside another's outline or a much smaller
   one close by belongs to it.
2. Copies: copies of one shape (turned or mirrored) are one group: the first is the piece, each copy a slot (a pair of mirrored figures is
   one figure in two slots); each other group is its own piece, a much smaller one a decoration.
3. The result: the layout of each symbol (its slots and routes, for the shield maker) and its pieces (for its home's rows).
"""
import math, os, re
import numpy as np
from shapely import affinity, make_valid
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import borders

HERE = os.path.dirname(os.path.abspath(__file__))
TURNING = ('star', 'rosette', 'crescent', 'moon', 'spiral', 'triskele', 'whirl', 'leaf', 'petal', 'wheel', 'sun', 'ring', 'lozenge', 'knot',
           'circle', 'pellet', 'scroll', 'torc', 'S-', 'cross', 'roundel', 'hexafoil', 'triquetra', 'palmette', 'sprig', 'lotus', 'shell',
           'zigzag', 'arrow', 'spearhead', 'feather', 'wave', 'curl', 'hook', 'sign', 'awen', 'dot')      # signs that look right turned any way
BENDING = ('sprig', 'branch', 'ear of')                       # long plants: bent along the shield's curve
ROW = {'main': 'theme', 'border': 'border', 'band': 'band', 'decoration': 'decoration', 'whole': 'whole', 'division': 'whole'}
STRIP = ('g', 'P', 'plain', 'plant', 'stem', 'foot', 'tip', 'repeat', 'detail', 'thick', 'T')      # what borders.py says of a border's unit
FREE = ('main', 'decoration', 'whole')  # pieces placed by their own shape; a border is a strip laid along a route; a division fits the shield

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
WORDS = ('fixed', 'long', 'fit', 'each')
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
    raise ValueError(f'unknown region {words}')

SECOND = {'halves': box(0, -BIG, BIG, BIG), 'upper': box(-BIG, -BIG, BIG, 0), 'lower': box(-BIG, 0, BIG, BIG),
          'quarters': box(0, -BIG, BIG, 0).union(box(-BIG, 0, 0, BIG))}

# ---------------- SECTION: COPIES -- pieces that are copies of each other, and how each lies against the first
def centred(g): c = g.centroid; return affinity.translate(g, -c.x, -c.y)

def centred_box(g): x, y = mid(g); return affinity.translate(g, -x, -y)

def slant(g):
    """The angle of a long sign's axis against upright, in degrees (the main axis of its area)."""
    P = np.concatenate([np.array(p.exterior.segmentize(.5).coords) for p in polys(g)]); w, v = np.linalg.eigh(np.cov((P - P.mean(0)).T)); return round((math.degrees(math.atan2(v[1, 1], v[0, 1])) + 90) % 180, 1)

def overlap(a, b):
    u = a.union(b).area; return a.intersection(b).area / u if u else 0

def pose(a, b):
    """How b lies against a: (turn in degrees, mirrored left-right) with the best overlap, and that overlap."""
    if abs(a.area - b.area) > .25 * max(a.area, b.area): return (None, False), 0
    A, B = centred(a).simplify(.004), centred(b).simplify(.004); best = ((None, False), 0)
    if abs(A.length - B.length) > .3 * max(A.length, B.length): return (None, False), 0
    look = lambda t, mir: overlap(affinity.rotate(affinity.scale(A, -1, 1, origin=(0, 0)) if mir else A, t, origin=(0, 0)), B)
    for mir in (False, True):
        for t in range(0, 360, 15):
            o = look(t, mir)
            if o > best[1]: best = ((t, mir), o)
    (t, mir), o = best
    if t is None: return best
    for d in (-10, -5, 5, 10):                                                        # the coarse turn made finer
        o2 = look((t + d) % 360, mir)
        if o2 > best[1]: best = (((t + d) % 360, mir), o2)
    return best

def lies(a, b):
    """How the copy b lies against a: [x, y, turn, mirrored], x, y = where the middle of a's box goes. Straight turns and mirrors first: a copy is tilted only if it clearly is."""
    A, B = centred(a), centred(b); put = lambda t, m: affinity.rotate(affinity.scale(A, -1, 1, origin=(0, 0)) if m else A, t, origin=(0, 0))
    o, t, m = max((overlap(put(t, m), B), t, m) for m in (False, True) for t in (0, 90, 180, 270)); (t2, m2), o2 = pose(a, b)
    if t2 is not None and o2 > o + .15: t, m = t2, m2
    x, y = mid(a); c = a.centroid; d = affinity.rotate(affinity.scale(Point(x - c.x, y - c.y), -1 if m else 1, 1, origin=(0, 0)), t, origin=(0, 0)); return [b.centroid.x + d.x, b.centroid.y + d.y, t, int(m)]

def radial(g):
    """Looks the same turned by a part of a full turn (a star, a rosette, a wheel): the number of parts, else 0."""
    A = centred(g)
    if A.area == 0: return 0
    for n in (12, 10, 8, 6, 5, 4, 3):
        if overlap(A, affinity.rotate(A, 360 / n, origin=(0, 0))) > .8: return n
    return 0

def mid(g): x0, y0, x1, y1 = g.bounds; return (x0 + x1) / 2, (y0 + y1) / 2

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
        host = next((h for h in merged if h[0].area > m.area and h[0].area > .2 * filled(h[0]).area and filled(h[0]).buffer(.005).contains(m) or filled(h[0]).contains(m) and math.hypot(mid(m)[0] - mid(h[0])[0], mid(m)[1] - mid(h[0])[1]) < .03 and m.bounds[2] - m.bounds[0] > .55 * (h[0].bounds[2] - h[0].bounds[0])), None)      # or one outline inside the other, round one middle
        if host: host[0] = host[0].union(m)
        else: merged.append([m])
    out = [m[0] for m in merged]
    def size(m): b = m.bounds; return max(b[2] - b[0], b[3] - b[1])
    alone = list(out); many = [sum(abs(h.area - m.area) < .1 * m.area for h in out) for m in out]      # four or more alike belong only to something there is as often
    for i in sorted(range(len(out)), key=lambda i: out[i].area):                   # a much smaller part close by is part of it (a beard, a wing, a brow, a trunk's rings)
        m = out[i]
        near = [j for j, h in enumerate(out) if h is not None and m is not None and j != i and (many[i] < 4 or many[i] == many[j]) and alone[j].distance(m) < .1 and (m.area < .35 * h.area or m.bounds[3] - m.bounds[1] < .5 * (h.bounds[3] - h.bounds[1]) and m.area < h.area) and h.distance(m) < .1 and h.area > .2 * unary_union([Polygon(p.exterior) for p in polys(h)]).area]
        if near: j = min(near, key=lambda j: out[j].distance(m)); out[j] = out[j].union(m); out[i] = None
    for i in sorted((i for i, m in enumerate(out) if m is not None), key=lambda i: out[i].area):      # what lies in the hollow of a symbol (the dot in a crescent) belongs to it
        m = out[i]; hosts = [j for j, h in enumerate(out) if h is not None and m is not None and j != i and size(m) < .9 * size(h) and size(h) < 1.1 and h.convex_hull.intersection(m).area > .4 * m.area]
        if hosts: j = min(hosts, key=lambda j: out[j].area); out[j] = out[j].union(m); out[i] = None
    out = bunches(out)
    for i, m in enumerate(out):                                                     # two small mirrored copies close together are one sign
        if m is None or size(m) > .35 or radial(m): continue
        for j in range(i + 1, len(out)):
            h = out[j]
            if h is not None and size(h) <= .35 and h.distance(m) < .3 * size(m) and pose(m, h)[1] > .6: out[i] = m = m.union(h); out[j] = None
    return [m for m in out if m is not None] + level

def bunches(out):
    """Small equal signs standing in equal bunches of 2 to 5, the bunches well apart (three dots in each half circle): each bunch is one piece."""
    small = [i for i, m in enumerate(out) if m is not None and max(m.bounds[2] - m.bounds[0], m.bounds[3] - m.bounds[1]) < .34]
    for i in small:
        L = [j for j in small if out[i] is not None and out[j] is not None and abs(out[j].area - out[i].area) < .4 * out[i].area]
        if len(L) < 4: continue
        C = np.array([out[j].centroid.coords[0] for j in L]); D = np.hypot(*(C[:, None] - C[None]).transpose(2, 0, 1)); np.fill_diagonal(D, 9); link = 1.5 * D.min(1).max(); name = list(range(len(L)))
        for a, b in zip(*np.nonzero(D < link)): old, new = name[a], name[b]; name = [new if x == old else x for x in name]
        B = [[j for j, x in zip(L, name) if x == k] for k in dict.fromkeys(name)]; apart = min((D[a, b] for a in range(len(L)) for b in range(len(L)) if name[a] != name[b]), default=0)
        if len(B) > 1 and len({len(b) for b in B}) == 1 and 2 <= len(B[0]) <= 5 and apart > 1.25 * link:
            for b in B: out[b[0]] = unary_union([out[j] for j in b]); out[:] = [None if j in b[1:] else m for j, m in enumerate(out)]
    return out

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

# ---------------- SECTION: ROUTES -- the lines a border is laid on
def circle_pts(r, cx=0, cy=0, a0=0, a1=360, n=180):
    return [[round(cx + r * math.cos(math.radians(a)), 4), round(cy + r * math.sin(math.radians(a)), 4)] for a in np.linspace(a0, a1, n, endpoint=a1 - a0 < 360)]

def route_of(w):
    """A route tag: line x0 y0 x1 y1 w | arc cx cy r w | bow cx cy r a b w (from a to b degrees, 0 = up) -> (points in the circle, the width of ink its border replaces)."""
    k, v = w[0], [float(x) for x in w[1:]]
    if k == 'line': (x0, y0, x1, y1, t), n = v, 40; return [[x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n] for i in range(n + 1)], t
    if k == 'arc':                                                                 # a half circle bulging to the middle, its two ends straight on out past the edge
        cx, cy, r, t = v; a = math.degrees(math.atan2(-cy, -cx)); half = circle_pts(r, cx, cy, a - 90, a + 90, 61); u = np.array([cx, cy]) / math.hypot(cx, cy)
        leg = [(u * s).round(4) for s in np.linspace(.8, .05, 12)]; return [list(np.add(half[0], q)) for q in leg] + half + [list(np.add(half[-1], q)) for q in leg[::-1]], t
    if k == 'bow': cx, cy, r, a, b, t = v; return circle_pts(r, cx, cy, a - 90, b - 90, 120), t
    raise ValueError(f'unknown route {w}')

def ring_of(w, T):
    """The middle line of a border round the middle, T thick, its outer side as its tag says: [r] = a circle, [half height, half width] = a lozenge; in the drawing's own units."""
    w = [float(x) for x in w]
    if len(w) == 1: return np.array(circle_pts(w[0] - T / 2, n=120))
    a, b = w; k = 1 - T / 2 * math.hypot(a, b) / (a * b); P = np.array([(0, -a), (b, 0), (0, a), (-b, 0)]) * k
    return np.concatenate([p + (q - p) * np.linspace(0, 1, 24, endpoint=False)[:, None] for p, q in zip(P, np.roll(P, -1, 0))])

def closed_lines(ink, n):
    """The n outermost closed lines round the middle (a frame of any shape)."""
    rings = [p for p in polys(ink) if any(Polygon(h).contains(Point(0, 0)) for h in p.interiors)]
    return unary_union(sorted(rings, key=lambda p: -Polygon(p.exterior).area)[:n])

# ---------------- SECTION: PARTS -- one symbol or researched piece taken apart
def family(aspect, part_tags):
    """'round', 'long' or 'rect' (a border along straight sides): the shape of shield a full shield is drawn for."""
    if any(t[0] == 'border' and 'fixed' in t for t in part_tags): return 'rect'
    return 'round' if aspect > .85 else 'long'

def take(left, area, cut=False):
    """The ink of left that lies in area: each shape goes whole to the side where most of it lies; the ink a border replaces is cut at the area."""
    if area is None: return left, left.difference(left)
    if cut: ink = left.intersection(area)
    else:
        inside = [m for m in polys(left) if m.area and m.intersection(area).area / m.area >= .5]
        ink = unary_union(inside) if inside else left.difference(left)
    return ink, left.difference(ink.buffer(1e-6)) if not ink.is_empty else left

def picture(g, n=40):
    """A small blurred picture of a piece, of length 1, to compare pieces by."""
    import cv2
    x0, y0, x1, y1 = g.bounds; k = (n - 4) / max(x1 - x0, y1 - y0); im = np.zeros((n, n), np.uint8); f = lambda c: ((np.array(c.coords) - [(x0 + x1) / 2, (y0 + y1) / 2]) * k * 8 + n * 4).round().astype(np.int32)
    for p in polys(g): cv2.fillPoly(im, [f(c) for c in (p.exterior, *p.interiors)], 255, 8, 3)
    s = cv2.GaussianBlur(im.astype(np.float32), (0, 0), 1.6); s -= s.mean(); return s / (np.linalg.norm(s) + 1e-6)

def tidy(layout):
    """For traced shields (their copies are never exactly alike): crumbs are no pieces, and a piece that looks like an earlier one of its shield, turned or mirrored, is a copy of it."""
    out, seen, T = [], [], layout['taken']
    def keep(lab, to):                                                             # the ink of a part that goes goes with the one it joins
        if lab in T: ink = T.pop(lab); T[to] = unary_union([T[to], ink]) if to in T else ink
    for p in layout['parts']:
        if p['role'] in ('main', 'decoration') and not p.get('extra') and p.get('slots'):
            size, n = p['size'], len(p['slots']); solid = p['g'].area / max(p['g'].convex_hull.area, 1e-6)
            if p['role'] == 'decoration' and (max(size) < .1 and n < 3 or n == 1 and solid > .8 and max(size) < .35 or n < 3 and solid > .88 and min(size) < .3 * max(size)): keep(p['label'], 'left'); continue
            pic = picture(p['g']); like = [q for q in seen if q[0]['role'] == p['role'] and .6 < max(size) / max(q[0]['size']) < 1.65]
            hit = next((q for q, B in like for m in (0, 1) for t in (0, 90, 180, 270) if (np.rot90(B[:, ::-1] if m else B, -t // 90) * pic).sum() > .78), None)
            if hit: how, o = pose(hit['g'], p['g']); t, m = how if o > .5 else (0, False)
            if hit: hit['slots'] += [[x, y, (a + t) % 360, int(bool(f) != bool(m))] for x, y, a, f in p['slots']]; keep(p['label'], hit['label']); continue
            seen.append((p, pic))
        out.append(p)
    free = [p for p in out if p['role'] in ('main', 'decoration') and not p.get('extra')]
    if sum(len(p['slots']) for p in free) < 2: out = [p for p in out if not (p['role'] == 'whole' and p.get('extra'))]      # one figure left: it is the whole design itself
    layout['parts'] = out; return layout

SPECK = 1e-3 * math.pi                    # a piece smaller than this share of the circle is not a piece

def take_apart(g, part_tags, whole=True, figures={}, half=None, frame=None):
    """g taken apart by its tags; half = half the width of the shield itself, where it is known (else its ink reaches the edge). Returns dict(family, aspect, split, inner, bands, parts=[dict(role, label, g, slots, ...)], lines, taken={label: the drawing's ink that part took; left: what none took}).
    Free pieces (main, decoration, whole) are in real proportions with the shield 100 high (a sign: its circle 100 wide), centred; a border
    piece is its unit, 1 thick; a division and the lines are in the circle of radius 50. Slots and routes are in the circle of radius 1,
    a route's thickness t and an edge's way in from the rim (off) in half shield heights. Parts marked extra have no slot: the whole design
    inside the border, and the mains named by also."""
    x0, y0, x1, y1 = (0, 0, 0, 0) if g.is_empty else g.bounds; drawn = frame if frame is not None and not frame.is_empty else g      # frame: the whole drawing, when g is only its symbols (a traced shield)
    hw, hh = (half or max(-x0, x1, 1), max(-y0, y1, 50)) if whole else (max(-x0, x1, -y0, y1),) * 2
    n = affinity.scale(g, 1 / hw, 1 / hh, origin=(0, 0)); real = lambda s: affinity.scale(s, 50 * hw / hh, 50, origin=(0, 0))
    words = dict((t[0], t[1:]) for t in part_tags if t)
    split = words['split'][0] if 'split' in words else None
    if split:                                                                       # the dark field is the second part: turned into ink
        inside = n.convex_hull.buffer(-.02)
        if 'border' in words: inside = inside.difference(region(words['border'][:words['border'].index('=')], 'border'))
        S = SECOND[split].intersection(inside)
        if n.intersection(S).area < n.intersection(inside.difference(S)).area:       # the dark field lies on the other side: mirror it there
            if split == 'upper': split = 'lower'
            elif split == 'lower': split = 'upper'
            else: n, inside = (affinity.scale(x, -1, 1, origin=(0, 0)) for x in (n, inside))
            S = SECOND[split].intersection(inside)
        n, rim = n.difference(S).union(S.difference(n)), S.boundary.buffer(.045)
        n = unary_union([p for p in polys(n) if not p.buffer(-.02).is_empty or max(p.bounds[2] - p.bounds[0], p.bounds[3] - p.bounds[1]) < .6 and not rim.contains(p)])      # without the slivers along the fields' edges
    left, parts, lines, inner, counts, design, units, taken = n, [], [], 1.0, {}, [], {}, {}
    rest = make_valid(affinity.scale(frame.buffer(0).difference(g.buffer(0)), 1 / hw, 1 / hh, origin=(0, 0))) if frame is not None else n.difference(n)      # the drawing's borders and lines that g has not
    def lined(area):                                                               # that ink of them in a border's or band's area
        nonlocal rest
        ink = make_valid(rest.intersection(area)); rest = make_valid(rest.difference(area)); return ink
    def got(lab, ink):                                                             # the drawing's own ink each part took, for the unit maker's taken-apart picture
        if ink is not None and not ink.is_empty: taken[lab] = unary_union([taken[lab], ink]) if lab in taken else ink
    def label(role):
        counts[role] = counts.get(role, 0) + 1; return role if counts[role] == 1 else f'{role} {counts[role]}'
    def free(role, one, slots, **more):
        one = unary_union(polys(one)); b = one.bounds
        parts.append(dict(role=role, label=label(role), g=centred_box(real(one)), size=[round(b[2] - b[0], 3), round(b[3] - b[1], 3)], slots=slots, **more))
    def border(text, role='border'):                                               # the border (along the edge) or band (inside) of these rows, a piece once
        if (text, role) not in units:
            u = borders.strip(text); units[text, role] = u; u['label'] = label(role)
            parts.append(dict(role=role, label=u['label'], **{k: u[k] for k in STRIP if k in u}))
        return units[text, role]
    def route(text, pts, kind, flip=False, **more):
        u = border(text, 'border' if kind in ('edge', 'ring') else 'band'); parts.append(dict(role='route', label=u['label'], kind=kind, pts=[[round(x, 3), round(y, 3)] for x, y in pts], closed=kind in ('edge', 'ring'), t=round(u['T'] / hh, 4), flip=flip, **more))
    def starts(spec):                                                              # "@-44 line 2 / @-24! key 8" -> [(where, only there, rows)]
        for one in spec.split(' / '):
            at, rows = one.split(' ', 1) if one[0] == '@' else ('@' + str(hh), one); yield at.strip('@!'), at.endswith('!'), rows
    for t in part_tags:
        if not t or t[0] == 'split': continue
        role, w = t[0], t[1:]; spec = None
        if '=' in w: spec, w = ' '.join(w[w.index('=') + 1:]), w[:w.index('=')]
        elif role in ('bands', 'vbands', 'band', 'ring'): i = next(i for i, x in enumerate(w) if x[0] == '@'); spec, w = ' '.join(w[i:]), w[:i]
        if role == 'route':
            pts, wide = route_of(w); ink, left = take(left, LineString(pts).buffer(wide / 2), True); route(spec, pts, 'line' if w[0] == 'line' else 'arc'); got(units[spec, 'band']['label'], ink.union(lined(LineString(pts).buffer(wide / 2)))); continue
        if role == 'ring':                                                         # a border round the middle: @r rows, its outer side at r; @a,b rows = a lozenge a high and b wide to each side
            for r, _, rows in starts(spec):
                T = borders.strip(rows)['T']; P = ring_of(r.split(','), T); q = P / [hw, hh]; area = affinity.scale(LineString([*P, P[0]]).buffer(T / 2 + .25), 1 / hw, 1 / hh, origin=(0, 0)); ink, left = take(left, area, True); route(rows, q, 'ring'); got(units[rows, 'border']['label'], ink.union(lined(area)))
            continue
        if role == 'border':                                                       # along the edge, one or more, outer first
            if w[0] == 'peel':                                                      # only the line itself: what grows out of it stays
                T = max(borders.strip(rows)['T'] for _, _, rows in starts(spec)) / min(hh, hw); rim = unary_union([p.intersection(Polygon(p.exterior).exterior.buffer(1.3 * T)) for p in polys(closed_lines(left, int(w[1])))])
            if w[0] == 'peel': ink, left = left.intersection(rim), left.difference(rim.buffer(1e-6)); ink = ink.union(lined(rim))
            else: ink, left = take(left, region(w, role), True); ink = ink.union(lined(region(w, role)))
            if w[0] != 'peel': edge = region(w, role).buffer(.01); crumbs = [p for p in polys(left) if p.area <= SPECK and p.intersects(edge)]; left = unary_union([p for p in polys(left) if p.area > SPECK or not p.intersects(edge)]); ink = unary_union([ink, *crumbs])      # and the crumbs the cut leaves
            out_r, rings_ = BIG, list(starts(spec))
            for i, (r, _, rows) in enumerate(rings_):
                r, *branch = (float(x) for x in r.split('~')); route(rows, [], 'edge', off=round(1 - r / hh, 4), fixed='fixed' in w, **(dict(open=branch) if branch else {})); inner = min(inner, (r - units[rows, 'border']['T']) / hh)
                own_r = 0 if i == len(rings_) - 1 else (r - units[rows, 'border']['T']) / hh      # each border takes the ink of its own ring, the last one all that is left inside
                got(units[rows, 'border']['label'], ink.intersection(Point(0, 0).buffer(out_r, 256).difference(Point(0, 0).buffer(own_r, 256)) if own_r else Point(0, 0).buffer(out_r, 256))); out_r = own_r
            continue
        if role in ('bands', 'vbands', 'band'):                                     # straight strips across the shield, each on its line
            up = role == 'vbands'; size = hw if up else hh; T = {}
            for y, single, rows in starts(spec): y = float(y); route_t = border(rows, 'band')['T']; T[y] = (single, rows, y + route_t / 2, route_t)
            for single, rows, c, th in T.values():
                for k in (1,) if single else (1, -1):
                    m = k * c / size; pts = [[m, y] for y in np.linspace(1.2, -1.2, 25)] if up else [[x, m] for x in np.linspace(-1.2, 1.2, 25)]
                    route(rows, pts, 'line', k < 0, band=role != 'band')
                    if not w: area = box(m - th / 2 / size - .004, -BIG, m + th / 2 / size + .004, BIG) if up else box(-BIG, m - th / 2 / size - .004, BIG, m + th / 2 / size + .004); ink, left = take(left, area, True); got(units[rows, 'band']['label'], ink.union(lined(area)))
            if w: ink, left = take(left, region(w, role), True); got(units[next(iter(T.values()))[1], 'band']['label'], ink.union(lined(region(w, role))))
            continue
        if w[:1] == ['q']: w = [max(('qa', 'qb'), key=lambda q: left.intersection(region([q], role)).area)] + w[1:]      # the quarters with more ink
        if role == 'also': free('main', affinity.scale(figures[' '.join(w)].g, 1 / hw, 1 / hh, origin=(0, 0)), [], extra=True); continue      # one figure of the main, a main by itself
        ink, left = take(left, region(w, role))
        if ink.is_empty or role == 'drop' or ink.area < SPECK: continue
        only = 'long' if 'long' in w else None
        if role == 'division':                                                     # a field division: fitted to the shield's edge
            parts.append(dict(role='division', label=label('division'), g=affinity.scale(ink, 50, 50, origin=(0, 0)))); got(parts[-1]['label'], ink); continue
        design.append(ink); b = ink.bounds; one_slot = [[round((b[0] + b[2]) / 2, 3), round((b[1] + b[3]) / 2, 3), 0, 0]]
        if role == 'whole': free('whole', ink, one_slot, only=only, split=split); got(parts[-1]['label'], ink); continue
        if role == 'main' and 'each' not in w: free('main', ink, one_slot, only=only, fit='fit' in w); got(parts[-1]['label'], ink); continue
        G = [upright_first(gr) for gr in groups(ink) if gr[0].area * len(gr[1]) >= SPECK]      # many small copies (dots) are a pattern, a single crumb is none
        tall = max((gr[0].bounds[3] - gr[0].bounds[1] for gr in G), default=0); heart = next((gr[0].area for gr in G if len(gr[1]) == 1 and math.hypot(*mid(gr[0])) < .15), 0)      # one in the middle: what stands round it is secondary
        for one, copies in G:
            b = one.bounds
            if max(b[2] - b[0], b[3] - b[1]) > 6 * min(b[2] - b[0], b[3] - b[1]) and (len(copies) == 1 or b[3] - b[1] < .045 and b[2] - b[0] > .35): lines += [c for c, _ in copies]; got('lines', unary_union([c for c, _ in copies])); continue      # ground lines
            r = 'decoration' if role == 'main' and (b[3] - b[1] < .5 * tall or len(copies) > 1 and one.area < heart) else role       # beside the main subject a figure under half its height is a secondary symbol
            slots = [[round(x / 50 * hh / hw, 3), round(y / 50, 3), t, m] for x, y, t, m in (lies(real(one), real(c)) for c, _ in copies)]
            D_ = [math.hypot(x, y) for x, y, *_ in slots]
            if len(slots) >= 3 and min(D_) > .2 and max(D_) < 1.15 * min(D_) and any(q[2] % 90 for q in slots):     # copies turned round the middle: each exactly the same way to it
                a0 = math.degrees(math.atan2(slots[0][1], slots[0][0])) - slots[0][2]; way = [(math.degrees(math.atan2(y, x)) - a0) % 360 for x, y, *_ in slots]
                if all(not q[3] and abs((q[2] - w + 180) % 360 - 180) < 12 for q, w in zip(slots, way)):
                    for q, w in zip(slots, way): q[2] = round(w, 1)
            free(r, one, slots, turned=any(q[2] not in (0, 180) for q in slots), flips=any(q[2] == 180 for q in slots), only=only); got(parts[-1]['label'], unary_union([c for c, _ in copies]))
    inside = unary_union(design) if design else None
    small = [p for p in parts if p['role'] == 'decoration' and max(p['size']) < .3]      # a design with tiny signs, or without the bands or fields between its parts, is no main
    if inside is not None and not small and not any(p['role'] in ('whole', 'division') or p.get('kind') in ('line', 'arc', 'ring') for p in parts) and sum(p['role'] in FREE and not p.get('extra') for p in parts) > 1:
        free('whole', inside, [], extra=True, split=split)                             # the whole design, ready-made, as a main symbol
    got('left', left.union(rest))
    return dict(family=family(hw / hh, part_tags) if whole or 'border' in words else 'any', aspect=hw / hh, split=split, inner=inner, sign=not whole,
                taken={k: affinity.scale(v, hw, hh, origin=(0, 0)) for k, v in taken.items()},      # each part's ink (and what no part took: left), back in the symbol's own units
                bands=any(p.get('band') for p in parts), parts=parts, bounds=(0, 0, 0, 0) if drawn.is_empty else drawn.bounds, hh=hh,
                lines=affinity.scale(unary_union(lines), 50, 50, origin=(0, 0)) if lines else None)
