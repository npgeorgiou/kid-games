"""Borders generated from their unit (standard technique: one unit drawn flat, repeated along a line), never cut out of a picture.

1. KINDS: one row of a pattern: (length of its unit as a share of its height, its shape for a unit u long and h high). x runs along the border,
   y across it: 0 = the outer (upper) side, h = the inner (lower) side. A unit may reach into its neighbours; the whole row is cut at its ends.
2. strip(text) builds a border's unit from its rows, outer first: "line 1.4 . 1 key 6.6 . 1.4 line 1.2" = a line 1.4 thick, a gap of 1, a
   key 6.6 high, a gap, a line; "teeth 6:1.8" makes the unit 1.8 times as long as high; "^teeth 6" turns the row upside down, "!dots 6" leaves the pattern
   open in a solid band. All rows
   share the longest unit: a shorter one goes into it a whole number of times.
   A branch (PLANTS) has two units more: foot, its first, without leaves of one before it, and tip, its end, only the leaves that reach past its last.
3. The unit is made 1 thick and P long; plain = lines only; detail = its thinnest line or gap and thick = its thickest line, as shares of
   the thickness: the shield maker lays it only where that detail can be seen and that line is not a black slab.
"""
import math
from shapely import affinity
from shapely.geometry import box
from pen import *

def triangle(u, h): return poly(f'0,0 {u},0 {u / 2},{h}')
def strand(u, h, w, turn):
    """One wavy strand of a plait: half a wave per unit, up or down."""
    a = (h - w) / 2; return G(LineString([(x * u, h / 2 + turn * a * math.sin(math.pi * x)) for x in np.linspace(-1, 2, 61)]).buffer(w / 2, cap_style=2))
def plait(u, h):
    """Two strands woven over and under: a crossing at each end of a half unit, the upper strand cut clear of the lower."""
    w, v = .22 * h, u / 2; a = (h - w) / 2; f = lambda s: G(LineString([(x * v, h / 2 + s * a * math.sin(math.pi * x)) for x in np.linspace(-1, 3, 81)]).buffer(w / 2, cap_style=2))
    A, B = f(1), f(-1); near = lambda k: U(*[R((i - .5) * v, 0, (i + .5) * v, h) for i in range(-2, 5) if i % 2 == k])
    return (A - (B.fat(.07 * h) & near(0))) + (B - (A.fat(.07 * h) & near(1)))
def links(u, h):
    """A chain of rings, each over the one before it on one side and under it on the other."""
    r, w = h / 2, .13 * h; o = lambda i: ring((i + .5) * u, r, r, w); up, down = R(-9 * u, 0, 9 * u, r), R(-9 * u, r, 9 * u, h)
    return U(*[o(i) - (o(i + 1).fat(.04 * h) & up) - (o(i - 1).fat(.04 * h) & down) for i in range(-2, 4)])
def crest(u, h):
    c = S('-1.2,1* 1,-1 3.4,-5.4 7,-8.8 10.6,-7.6 11.6,-4.6 10,-2.4 7.8,-3.2* 9.2,-4.4 8.4,-6 6.8,-5.4 6.4,-2.6 8.6,-.2 11.2,1*'); return at(squash(c, u / 10, h / 9.8), 0, .9 * h) + R(0, .86 * h, u, h)
def leafpair(u, h):
    s = LineString([(0, h / 2), (u, h / 2)]).buffer(.045 * h, cap_style=2); a = min(48, max(24, math.degrees(math.asin(min(.9, .43 * h / (1.15 * u)))))); l = .43 * h / math.sin(math.radians(a))
    return G(s) + leaf(0, h / 2, a, l, .36 * l) + leaf(0, h / 2, -a, l, .36 * l)
def lens(x, y, a, l, w):
    """A leaf pointed at both ends, from x, y at the angle a (0 = on along the border)."""
    return at(S(f'0,0* {.45 * l},{-w / 2} {l},0* {.45 * l},{w / 2}'), x, y, 1, a)
def stem(u, h, w): return G(LineString([(-.1 * u, h / 2), (1.1 * u, h / 2)]).buffer(w / 2 * h, cap_style=2))
def willow(u, h):
    """Long narrow leaves in pairs close together on a thin stem."""
    return stem(u, h, .05) + lens(0, h / 2, 41, .7 * h, .145 * h) + lens(0, h / 2, -41, .7 * h, .145 * h)
def myrtle(u, h):
    """Broad leaves in pairs on short stalks, each leaf clear of the next."""
    g = stem(u, h, .06)
    for s in (1, -1):
        t = math.radians(s * 52); p, q = .13 * h * math.cos(t), h / 2 + .13 * h * math.sin(t); g = g + G(LineString([(0, h / 2), (p, q)]).buffer(.027 * h)) + lens(p, q, s * 46, .44 * h, .24 * h)
    return g
def olive(u, h):
    """A thin stem with a stalked leaf on one side and a berry on the other, in turn."""
    g = stem(u, h, .05)
    for x, s in ((0, 1), (.5 * u, -1)):
        t = math.radians(s * 50); p, q = x + .1 * h * math.cos(t), h / 2 + .1 * h * math.sin(t); g = g + G(LineString([(x, h / 2), (p, q)]).buffer(.025 * h)) + lens(p, q, s * 40, .56 * h, .2 * h) + C(x + .16 * h, h / 2 - s * .2 * h, .05 * h)
    return g
def oakleaf(x, y, a, l):
    """An oak leaf: three round lobes on each side and one at the tip."""
    return at(R(0, -.035 * l, .9 * l, .035 * l) + U(*[G(affinity.rotate(affinity.scale(C(c * l, 0, 1).g, .13 * l, r * l), t)) for c, r, t in ((.34, .2, 0), (.55, .27, 0), (.77, .2, 0))]) + C(.92 * l, 0, .12 * l), x, y, 1, a)
def oak(u, h):
    """A winding stem with an oak leaf and an acorn on one side and then on the other."""
    g = stem(u, h, .045)
    for x, s in ((0, 1), (.5 * u, -1)): g = g + oakleaf(x, h / 2, s * 50, .62 * h) + G(LineString([(x + .1 * u, h / 2), (x + .1 * u + .13 * h, h / 2 - s * .13 * h)]).buffer(.02 * h)) + lens(x + .1 * u + .1 * h, h / 2 - s * .1 * h, -s * 40, .24 * h, .14 * h)
    return g
def bay(u, h):
    """Large loose leaves without a stem, an outer and an inner one and a short one between them."""
    return lens(0, .42 * h, -30, .78 * h, .2 * h) + lens(.1 * u, .6 * h, 30, .74 * h, .2 * h) + lens(.42 * u, .5 * h, 0, .48 * h, .14 * h)
def garland(u, h):
    """A thick garland: leaves lying over each other, thin gaps between them."""
    one = lambda x: (lens(x, .5 * h, -33, .84 * h, .27 * h), lens(x, .5 * h, 33, .84 * h, .27 * h), lens(x + .12 * h, .5 * h, 0, .66 * h, .2 * h)); g = None
    for p in one(0): g = p if g is None else (g - p.fat(.06 * h)) + p
    return g - U(*[p.fat(.06 * h) for i in (-1, -2) for p in one(i * u)])
def berried(u, h): return garland(u, h) + C(.75 * u, .09 * h, .08 * h) + C(.25 * u, .91 * h, .08 * h)
def lily(u, h):
    """Flowers of three petals, each out of the one before, with two thin stamens."""
    o, y = .04 * u, h / 2; l = .62 * u; g = lens(o, y, 0, l, .24 * h) + lens(o, y, 33, l, .2 * h) + lens(o, y, -33, l, .2 * h)
    for s in (1, -1): a = math.radians(s * 24); g = g + G(LineString([(o, y), (o + .88 * u * math.cos(a), y + .88 * u * math.sin(a))]).buffer(.022 * h)) + C(o + .88 * u * math.cos(a), y + .88 * u * math.sin(a), .05 * h)
    return g
def scroll(u, h):
    """Running spirals: each wave rises from the base line and rolls in."""
    c, r, n = (.5 * u, .46 * h), .4 * h, 60; P = [(c[0] - r - .32 * u, .93 * h), (c[0] - r - .1 * u, .86 * h)]
    for i in range(n + 1): a, q = math.pi + 2 * math.pi * 1.35 * i / n, r * (1 - .86 * i / n); P.append((c[0] + q * math.cos(a), c[1] + q * math.sin(a)))
    return G(LineString(P).buffer(.07 * h)) + R(0, .86 * h, u, h)
def tendril(u, h):
    """A wavy stem with a spiral in every bend, above and below in turn."""
    L = [LineString([(x, h / 2 + .4 * h * math.cos(2 * math.pi * x / u)) for x in np.linspace(-u, 2 * u, 121)])]
    for x, s in ((-.02 * u, 1), (.48 * u, -1)):
        c, r = (x + .02 * u, h / 2 - s * .12 * h), .27 * h; L.append(LineString([(x - .27 * u, h / 2 + s * .05 * h), *[(c[0] + r * (1 - .8 * i / 40) * math.cos(t), c[1] - s * r * (1 - .8 * i / 40) * math.sin(t)) for i in range(41) for t in (math.pi - 2 * math.pi * 1.2 * i / 40,)]]))
    return G(unary_union([l.buffer(.06 * h) for l in L]))
def wavedots(u, h): return G(LineString([(x, h / 2 - .36 * h * math.cos(2 * math.pi * x / u)) for x in np.linspace(-u, 2 * u, 97)]).buffer(.1 * h, cap_style=2)) + U(*[C(x * u, y * h, .14 * h) for x, y in ((0, .78), (.5, .22), (1, .78))])
def sprigs(u, h):
    """Bunches of three leaves, pointed at both ends and widest in the middle, each bunch out of the tip of the one before."""
    f = lambda a, l, w: at(S(f'0,0* {.5 * l},{-w / 2} {l},0* {.5 * l},{w / 2}'), .02 * u, h / 2, 1, a)
    return f(0, .98 * u, .22 * h) + f(46, .66 * h, .22 * h) + f(-46, .66 * h, .22 * h)
def keyrow(u, h): return at(key(3, h, u, h / 7), -u)
def chequers(n): return lambda u, h: chequer(0, 0, u, h, 2, n)
def lozenge(x, y, a, b): return poly(f'{x - a},{y} {x},{y - b} {x + a},{y} {x},{y + b}')
def ivy(u, h): return at(X(S('0,4* 3,1.6 6,1 5,-2* 3,-3 2,-3.4 0,-7*')) - L('0,2 0,-4', .7), .3 * u, .62 * h, h / 11.5) + U(*[C(.8 * u + x * h / 11, h / 2 + y * h / 11, 1.5 * h / 11) for x, y in ((0, -1.4), (-1.6, 1.4), (1.6, 1.4))])
def cloth(u, h):
    m = h / 2; z = lambda y0, y1: Z(f'{-u},{y0} {-u / 2},{y1} 0,{y0} {u / 2},{y1} {u},{y0} {1.5 * u},{y1} {2 * u},{y0}', .055 * h)
    return lozenge(u / 2, m, .5 * u, .44 * h) - lozenge(u / 2, m, .33 * u, .3 * h) + lozenge(u / 2, m, .18 * u, .17 * h) + z(.04 * h, .3 * h) + z(.96 * h, .7 * h)

KINDS = {
    'line': (0, lambda u, h: R(0, 0, u, h)),
    'key': (1.3, keyrow),
    'fret': (1.25, lambda u, h: at(fret(3, h, u, h / 4), -u)),
    'teeth': (1.3, triangle),
    'spikes': (.9, lambda u, h: poly(f'{.14 * u},0 {.86 * u},0 {u / 2},{h}')),
    'cutteeth': (1.6, lambda u, h: R(0, 0, u, h) - poly(f'{.04 * u},0 {.96 * u},0 {u / 2},{.9 * h}')),
    'tongues': (1.35, lambda u, h: S(f'{.19 * u},0* {.19 * u},{.55 * h} {.5 * u},{h} {.81 * u},{.55 * h} {.81 * u},0*')),
    'scallops': (2.1, lambda u, h: C(u / 2, -.12 * u, .5 * u) & R(0, 0, u, h)),
    'dots': (2.6, lambda u, h: C(u / 2, h / 2, h / 2)),
    'holes': (2.4, lambda u, h: R(0, 0, u, h) - C(u / 2, h / 2, .2 * h)),
    'blocks': (3, lambda u, h: R(.08 * u, 0, .92 * u, h)),
    'dentils': (1.4, lambda u, h: R(.14 * u, 0, .86 * u, h)),
    'bars': (.55, lambda u, h: R(.3 * u, 0, .7 * u, h)),
    'rungs': (.6, lambda u, h: R(.4 * u, 0, .6 * u, h)),
    'bricks': (.73, lambda u, h: R(.12 * u, 0, .88 * u, .37 * h) + R(-.38 * u, .63 * h, .38 * u, h) + R(.62 * u, .63 * h, 1.38 * u, h)),
    'box': (1.25, lambda u, h: at(R(-3.9, -3.9, 3.9, 3.9) - R(-2.5, -2.5, 2.5, 2.5) + R(-1, -1, 1, 1), u / 2, h / 2, h / 7.8)),
    'wave': (2, crest),
    'surf': (2.5, lambda u, h: at(L('-5,0 -2,-4.5 2.5,-3.5 2,0 0,-.5', 1.7, 1.2), .55 * u, .95 * h, h / 5.6)),
    'plait': (2.4, plait),
    'eyes': (.9, lambda u, h: strand(u, h, .19 * h, 1) + strand(u, h, .19 * h, -1) + C(u / 2, h / 2, .14 * h)),
    'twist': (1.05, lambda u, h: strand(u, h, .2 * h, 1) + strand(u, h, .2 * h, -1)),
    'links': (.8, links),
    'laurel': (.62, leafpair),
    'olive': (.72, olive),
    'sprigs': (.62, sprigs),
    'willow': (.55, willow),
    'myrtle': (.6, myrtle),
    'oak': (1.1, oak),
    'bay': (.85, bay),
    'garland': (.62, garland),
    'berried': (.7, berried),
    'lily': (.95, lily),
    'scroll': (1, scroll),
    'tendril': (2.2, tendril),
    'wavedots': (1.9, wavedots),
    'lines': (.5, lambda u, h: poly(f'{.1 * u},{h} {.42 * u},{h} {.9 * u},0 {.58 * u},0')),
    'ivy': (1.55, ivy),
    'chequer4': (.5, chequers(4)),
    'lozenges': (.46, lambda u, h: U(*[lozenge(u / 2, y, .5 * u, .25 * h) for y in (h / 4, 3 * h / 4)])),
    'diamonds': (1.6, lambda u, h: lozenge(u / 2, h / 2, .5 * u, .5 * h)),
    'beads': (.5, lambda u, h: G(affinity.scale(C(u / 2, h / 2, 1).g, .37 * u, .47 * h))),
    'lozenges3': (.4, lambda u, h: U(*[lozenge(u / 2, h * (i + .5) / 3, .5 * u, h / 6) for i in range(3)])),
    'lozblock': (.95, lambda u, h: R(0, 0, u, h) - lozenge(u / 2, h / 2, .43 * u, .36 * h) + lozenge(u / 2, h / 2, .2 * u, .16 * h)),
    'zigzag': (1.1, lambda u, h: Z(f'{-u / 2},{.86 * h} 0,{.14 * h} {u / 2},{.86 * h} {u},{.14 * h} {1.5 * u},{.86 * h}', .2 * h) & R(0, 0, u, h)),
    'cloth': (.34, cloth),
    'arcs': (2.3, lambda u, h: (ring(u / 2, .46 * u, .46 * u, .26 * h) & R(0, 0, u, h))),
    'cups': (1.4, lambda u, h: R(0, 0, u, h) - at(S('-4.2,-7* 4.2,-7* 4.4,0 0,5 -4.4,0'), u / 2, .5 * h, h / 12.5)),
    'sprouts': (2, lambda u, h: at(X(L('0,2.4 0,-1 2.2,-2.6', 1.3, .8)), u / 2, .53 * h, h / 6.4)),
    'feather': (.48, lambda u, h: R(0, .41 * h, u, .59 * h) + R(.2 * u, 0, .78 * u, h)),
    'waves': (1.9, lambda u, h: G(LineString([(x, h / 2 - .36 * h * math.cos(2 * math.pi * x / u)) for x in np.linspace(-u, 2 * u, 97)]).buffer(.13 * h, cap_style=2))),
}

def outer_up(unit): return lambda u, h: at(flip(unit(u, h), 1, -1), 0, h)      # a unit drawn with y outward (motifs.py)

def slim(g):
    """About the thinnest line of a shape: twice its area over the length of its outline."""
    return 2 * g.area / g.length if g.length else 1

OPEN = ('teeth', 'spikes', 'tongues', 'scallops', 'cutteeth')      # patterns that stand on the band's edge: left open to it
def rows(text):
    """[(kind, turned, height, unit's length / height)] of a border's rows, '.' = a gap."""
    out, w = [], text.split()
    for k, v in zip(w[::2], w[1::2]):
        h, _, a = v.partition(':'); name = k.lstrip('^!'); out.append((name, k[:len(k) - len(name)], float(h), float(a) if a else KINDS[name][0] if name != '.' else 0))
    return out

PLANTS = ('laurel', 'olive', 'sprigs', 'ivy', 'willow', 'myrtle', 'oak', 'bay', 'garland', 'berried', 'lily')
STEMS = {'laurel': .09, 'willow': .05, 'myrtle': .06, 'olive': .05, 'oak': .045, 'lily': .06}      # branches on a stem: where the two of a wreath meet, their stems cross; a stem's thickness, share of the height
def strip(text):
    """The unit of a border: dict(g, P, T = its thickness in the drawing's units, plain, repeat, detail, thick)."""
    Q = rows(text); T = sum(h for _, _, h, _ in Q); u = max(h * a for _, _, h, a in Q); plain = u == 0; u = u or T; y, out, thin, ends = 0, [], [], ([], [])
    for name, turned, h, a in Q:
        if name != '.':
            n = max(1, round(u / (h * a))) if a else 1; one = KINDS[name][1](u / n, h).g
            if turned and '!' in turned and name == 'dots': one = affinity.scale(one, .62, .62, origin=(u / n / 2, h / 2))
            row = unary_union([affinity.translate(one, i * u / n, 0) for i in range(-2, n + 2)]).intersection(box(0, -.02 * h, u, 1.02 * h))
            own = unary_union([affinity.translate(one, i * u / n, 0) for i in range(n)]) if name in PLANTS else row; ends[0].append(affinity.translate(own.intersection(box(0, 0, u, h)), 0, y)); ends[1].append(affinity.translate(affinity.translate(own, -u, 0).intersection(box(0, 0, u, h)) if name in PLANTS else row, 0, y))
            if '!' in turned: row = box(0, 0, u, h).difference(affinity.scale(row, 1, .74, origin=(0, h / 2)) if name not in OPEN + ('dots',) else row)
            if '^' in turned: row = affinity.scale(row, 1, -1, origin=(0, h / 2))
            if name == 'line': thin.append(h)
            else: thin += [slim(p) for p in getattr(one, 'geoms', [one]) if p.area > .03 * u / n * h]; gap = box(0, 0, u, h).difference(row); thin += [slim(gap)] if gap.area > .05 * u * h else []
            out.append(affinity.translate(row, 0, y))
        elif 0 < y < T - h: thin.append(h)
        y += h
    out = [p for g in out for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon']
    unit = lambda L: affinity.scale(unary_union(L), 1 / T, 1 / T, origin=(0, 0)); plant = any(n in PLANTS for n, *_ in Q)
    return dict(g=unit(out), **(dict(foot=unit(ends[0]), tip=unit(ends[1])) if plant else {}), P=u / T, T=T, plain=plain, plant=plant, stem=round(max([STEMS[n] * h / T for n, _, h, _ in Q if n in STEMS], default=0), 4), repeat=True, detail=round(min(thin) / T, 4), thick=round(max([h for n, _, h, _ in Q if n == 'line'], default=0) / T, 4))
