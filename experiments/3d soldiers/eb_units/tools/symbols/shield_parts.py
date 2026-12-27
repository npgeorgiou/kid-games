"""Takes each full shield, and the signs and researched pieces named in shield_tags.txt, apart by its tags, from its own vectors, nothing redrawn.

1. Seen in its oval made a circle of radius 1 (a sign or researched piece: the circle round its farthest point), each tagged part takes
   the ink of its region that earlier parts left: each piece of ink goes whole to the side where most of it lies (one lying well across
   both is cut), specks are no pieces. A split field is turned into ink first (the second part's field becomes ink, its ink field).
2. Copies: a main or decoration region falls into pieces (ink closer than .024 is one piece); copies of one shape (turned or mirrored)
   are one group: the first is the piece, each copy a slot with its middle, turn and mirror. A main is one piece unless it is all copies
   of one figure standing (upright or mirrored); copies turned round make one sign (rays of a star). A single piece round the middle of a
   decoration region is a line of the layout. A design repeated mirrored or turned is never cut: it is one whole piece.
3. The result: the layout of a full shield (its slots, for the shield maker) and its pieces (for its home's rows); the whole design
   inside the border is also a ready-made main symbol, and with 'figures' each figure copied in it is one too.
"""
import math, os, re
import numpy as np
from shapely import affinity
from shapely.geometry import Point, box
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
TURNING = ('star', 'rosette', 'crescent', 'moon', 'spiral', 'triskele', 'whirl', 'leaf', 'petal', 'wheel', 'sun', 'ring', 'lozenge', 'knot',
           'circle', 'pellet', 'scroll', 'torc', 'S-', 'cross', 'roundel', 'hexafoil', 'triquetra', 'palmette', 'sprig', 'lotus', 'shell',
           'zigzag', 'arrow', 'spearhead', 'feather', 'wave', 'curl', 'hook', 'sign', 'awen', 'dot')      # signs that look right turned any way
ROW = {'main': 'theme', 'centre': 'centre', 'border': 'border', 'decoration': 'decoration', 'whole': 'whole', 'band': 'band', 'vband': 'band'}
FREE = ('main', 'centre', 'decoration', 'whole')  # pieces placed by their own shape; a border is laid along the edge, bands and lines lie where they are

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
def region(words, part):
    """The area named by the words after the part's name, in the circle of radius 1; None = all that is left."""
    w = [x for x in words if x not in ('fixed', 'long')]
    if not w: return None
    k = w[0]
    if re.match(r'^[\d.]+$', k):
        r = float(k); disc = Point(0, 0).buffer(r, 256)
        return box(-BIG, -BIG, BIG, BIG).difference(disc) if part == 'border' else disc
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

def hollow(g):
    """A radial sign with an empty middle (rays round nothing): it wants a centre piece."""
    A = centred(g); x0, y0, x1, y1 = A.bounds; r = max(x1 - x0, y1 - y0) / 2
    return bool(radial(g)) and not A.intersects(Point(0, 0).buffer(.18 * r))

def pieces(ink):
    """The ink split into pieces: ink closer than .024 is one piece."""
    out = []
    for c in polys(unary_union([p.buffer(.012) for p in polys(ink)])):
        m = unary_union([p for p in polys(ink) if c.contains(p.representative_point())])
        if not m.is_empty: out.append(m)
    return out

def groups(ink):
    """Copies of one shape together: [(first piece, [(piece, (turn, mirrored))...])], biggest first."""
    out = []
    for m in sorted(pieces(ink), key=lambda m: -m.area):
        for gr in out:
            how, o = pose(gr[0], m)
            if o > .6: gr[1].append((m, how)); break
        else: out.append([m, [(m, (0, False))]])
    return out

def upright_first(gr):
    """The copy nearest the top stands first, and the others' turns are taken against it."""
    one, copies = gr
    if len(copies) < 2: return gr
    top = min(copies, key=lambda c: (round(c[0].centroid.y, 2), abs(c[0].centroid.x)))
    if top[0] is one: return gr
    return [top[0], [(m, pose(top[0], m)[0]) for m, _ in copies]]

# ---------------- SECTION: PARTS -- one full shield, sign or researched piece taken apart
def family(aspect, part_tags):
    """'round', 'long' or 'rect' (a border along straight sides): the shape of shield a full shield is drawn for."""
    if any(t[:2] == ['border', 'box'] for t in part_tags): return 'rect'
    return 'round' if aspect > .85 else 'long'

def take(left, area):
    """The ink of left that lies in area: each piece goes whole to the side where most of it lies; one lying well across both is cut."""
    if area is None: return left, left.difference(left)
    inside = []
    for m in pieces(left):
        share = m.intersection(area).area / m.area if m.area else 0
        if share >= .7: inside.append(m)
        elif share > .3: inside.append(m.intersection(area))
    ink = unary_union(inside) if inside else left.difference(left)
    return ink, left.difference(ink.buffer(1e-6)) if not ink.is_empty else left

SPECK = 1e-3 * math.pi                    # a piece smaller than this share of the circle is not a piece

def take_apart(g, part_tags, whole=True):
    """g taken apart by its tags. Returns dict(family, aspect, split, inner, parts=[dict(role, label, g, slots, ...)], lines).
    Borders lie in the circle of radius 50; all else is in real proportions with the shield 100 high (a sign: its circle 100 wide):
    free pieces (main, centre, decoration, whole) centred, bands and lines where they lie. Slots are in the circle of radius 1.
    Parts marked extra have no slot: the whole design inside the border, and with 'figures' each figure copied in it."""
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
    left, parts, lines, inner, counts, design = n, [], [], 1.0, {}, []
    def label(role):
        counts[role] = counts.get(role, 0) + 1; return role if counts[role] == 1 else f'{role} {counts[role]}'
    def free(role, one, slots, **more):
        b = one.bounds
        parts.append(dict(role=role, label=label(role), g=centred(real(one)), size=[round(b[2] - b[0], 3), round(b[3] - b[1], 3)], slots=slots, **more))
    for t in part_tags:
        if not t or t[0] in ('split', 'figures'): continue
        role, w = t[0], t[1:]
        ink, left = take(left, region(w, role))
        if ink.is_empty or ink.area < SPECK: continue
        only = 'long' if 'long' in w else None
        if role == 'border':
            r = [float(x) for x in w if re.match(r'^[\d.]+$', x)]; inner = min(inner, r[-1] if w[0] not in ('box', 'ax') else float(w[1]))
            parts.append(dict(role='border', label=label('border'), g=affinity.scale(ink, 50, 50, origin=(0, 0)), fixed='fixed' in w)); continue
        design.append(ink)
        if role == 'lines': lines.append(ink)
        elif role == 'whole':
            b = ink.bounds; free('whole', ink, [[round((b[0] + b[2]) / 2, 3), round((b[1] + b[3]) / 2, 3), 0, 0]], only=only, split=split)
        elif role in ('bands', 'vbands'):
            axis = 1 if role == 'bands' else 0; spans = []
            for p in sorted(polys(ink), key=lambda p: p.bounds[axis]):
                a, b = p.bounds[axis], p.bounds[axis + 2]
                if spans and a <= spans[-1][1] + .02: spans[-1] = [spans[-1][0], max(spans[-1][1], b), spans[-1][2] + [p]]
                else: spans.append([a, b, [p]])
            kind, rows = ('band' if role == 'bands' else 'vband'), []
            for a, b, ps in spans:
                strip = unary_union(ps)
                if strip.area < SPECK: continue
                flipped = affinity.scale(strip, 1, -1, origin=(0, 0)) if axis else affinity.scale(strip, -1, 1, origin=(0, 0))
                twin = next((r for r in rows if overlap(r['g0'], flipped) > .6), None)
                if twin: twin['slots'].append([round(a, 3), round(b, 3), 1]); continue
                rows.append(dict(role=kind, label=label(kind), g0=strip, g=real(strip), slots=[[round(a, 3), round(b, 3), 0]], only=only))
            for r in rows: r.pop('g0'); parts.append(r)
        else:                                                                               # main, centre, decoration: pieces in their own shape
            G = [upright_first(gr) for gr in groups(ink) if gr[0].area >= SPECK]
            if role in ('main', 'centre'):
                standing = len(G) == 1 and len(G[0][1]) >= 2 and all(t in (0, 180) for _, (t, _) in G[0][1])
                G = G if standing else [[ink, [(ink, (0, False))]]]                          # copies turned round (rays) are one sign
            for k, (one, copies) in enumerate(G):
                if role == 'decoration' and len(copies) == 1 and Point(0, 0).distance(one.centroid) < .1: lines.append(one); continue      # a ring round the middle
                slots = [[round((c.bounds[0] + c.bounds[2]) / 2, 3), round((c.bounds[1] + c.bounds[3]) / 2, 3), t, int(m)] for c, (t, m) in copies]
                place = slots[0][:2] if len(slots) == 1 and math.hypot(*slots[0][:2]) > .3 else None
                free(role, one, slots, turned=any(t not in (0, 180) for _, (t, _) in copies), only=only, place=place, keep=k > 0)
    inside = unary_union(design) if design else None
    if inside is not None and not any(p['role'] == 'whole' for p in parts) and sum(p['role'] != 'border' for p in parts) > 1:
        free('whole', inside, [], extra=True, split=split)                             # the whole design, ready-made, as a main symbol
    if 'figures' in words and inside is not None:
        for one, copies in groups(inside):
            b = one.bounds
            if len(copies) >= 2 and max(b[2] - b[0], b[3] - b[1]) >= .25 and all(t in (0, 180) for _, (t, _) in copies):      # copies standing, not rays round
                free('main', upright_first([one, copies])[0], [], extra=True)
    return dict(family=family(hw / hh, part_tags) if whole else 'round', aspect=hw / hh, split=split, inner=inner, parts=parts,
                lines=real(unary_union(lines)) if lines else None)
