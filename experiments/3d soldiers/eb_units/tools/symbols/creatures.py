"""Animals, birds and people for the symbols. figures.json holds their bodies, taken from reference drawings of the real creatures (longest side 100, middle at 0,0, most of them look left); here they get their final lines, weapons and wings.

1. F(name) is a body as it is stored; fit() makes any figure the size a symbol needs.
2. The functions and names below are finished creatures; drawings.py puts them on the shields.
"""
import json, os
from pen import *

_FIG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'figures.json')))
def F(name): return G(unary_union([Polygon(p[0], p[1:]).buffer(0) for p in _FIG[name]]))
def fit(g, w, h, x=0, y=0, mirror=False):
    """The figure as large as fits in w by h, with its middle at x,y."""
    a, b, c, e = g.g.bounds; k = min(w / (c - a), h / (e - b)); g = G(affinity.translate(g.g, -(a + c) / 2, -(b + e) / 2)); return at(g, x, y, k, 0, mirror)
def over(front, back, gap=1.2): return front + (back - front.fat(gap))      # one thing before another, with a thin gap around it
def solid(g): return G(unary_union([Polygon(p.exterior) for p in getattr(g.g, 'geoms', [g.g]) if p.geom_type == 'Polygon']))
def lens(x, y, a, b, t=0): return at(S(f'{-a},0* 0,{-b} {a},0* 0,{b}'), x, y, 1, t)
def eyehole(x, y, r=1.5, t=0): return lens(x, y, r * 1.8, r * 1.05, t) - C(x, y, r * .6)
def ticks(points, shape, w=1.2, w2=.7): return U(*[at(L(shape, w, w2), *map(float, p.split(',')[:2]), 1, float((p.split(',') + ['0'])[2])) for p in points.split()])
def scales(x0, y0, x1, y1, dx, dy, r, w=1): return U(*[at(L(f'{-r},{-r * .6} 0,{r * .6} {r},{-r * .6}', w, w), x + (j % 2) * dx / 2, y) for j, y in enumerate(np.arange(y0, y1, dy)) for x in np.arange(x0, x1, dx)])

# ---------------- SECTION: BEASTS -- lion, leopard, wolf, horses, stags
def lion():
    """A real lion's build: the eye, the mouth, the edge of the mane and the line of shoulder and thigh."""
    return F('lionwalk') - eyehole(-41, -26, 1.5, 12) - L('-49.6,-15.4 -45,-14.6 -42,-13.6', 1.2, .7) - L('-25,-35 -23,-25 -26,-13 -32,-2', 1.6, 1) - L('-12,-13 -9,-3 -12,9', 1.4, .8) - L('23,-12 17,-3 18,9', 1.4, .8)
def leopard():
    """A real leopard's build: the eye and rosettes, each a ring broken in three, scattered as on the animal; small spots on head and legs."""
    g = F('leopardwalk'); rng = np.random.default_rng(4); spots = []
    for y in np.arange(-24, 32, 6.4):
        for x in np.arange(-44, 40, 6.8):
            px, py = x + (y // 6.4 % 2) * 3.4 + rng.uniform(-1.4, 1.4), y + rng.uniform(-1.4, 1.4); body = -32 < px < 30 and py < 4
            spots.append(at(ring(0, 0, 2, .8) - rot(R(-.4, -3, .4, 0), 3), px, py, 1, rng.uniform(0, 120)) if body else C(px, py, .9))
    return g - (U(*spots) & g.fat(-1.4)) - eyehole(-41, -20, 1.2, 20)
def boar():
    """A real wild boar's build: the tusk and the mane of bristles along its back, longest over the shoulders, as on Celtic and Greek boars."""
    g = F('boarwild') - R(44.6, -2, 60, 30); top = lambda x: g.g.intersection(LineString([(x, -60), (x, 60)])).bounds[1]
    hair = U(*[at(poly('-1.4,1.6 0,-1 1.4,1.6'), x, top(x) + 1.6, 1 + 6 * (1 - (x + 34) / 58) ** 1.5, math.degrees(math.atan2(top(x + 1) - top(x - 1), 2)) + 28) for x in np.arange(-34, 24, 2.4)])
    return g + hair + L('-44.6,9 -48.4,5.6 -47.6,1.6', 2.2, .7) + L('41,-6 45,0 44,6', 1.6, 1)
def lionhead():
    """The head of a real lion with its mane, its locks cut off ragged below: the eye, the mouth and the edge of the mane."""
    g = (F('lionmane') & (E(-30, -22, 20, 28) + R(-60, -60, -36, 8))) - saw(-54, -10, 7, -5, 9) - U(*[at(L('0,0 2,6 0,12', 1.2, .6), x, y, 1, a) for x, y, a in ((-24, -40, 20), (-18, -30, 10), (-15, -18, 0), (-17, -6, -10), (-26, -28, 15), (-23, -14, 0))])
    return g - eyehole(-40.6, -32, 1.6, 10) - L('-51,-23 -47,-22 -44,-20.6', 1.3, .8) - L('-33,-46 -30.6,-36 -31.6,-26 -36,-16 -44,-10', 1.8, 1.1)
def wolfhead():
    """A wolf's head, jaws open; no beard: plain cheek and a smooth throat."""
    g = F('wolfhead') - S('-52,0* -46,4 -40,9.6 -34,8.4 -29.4,9* -28.8,15* -36,18.6 -52,18*')
    return g + (solid(g) & poly('-4,-4 24,-4 24,24 -4,24')) - S('-34,14 -14,22 6,29 24,37 46,43 60,60 -40,60')
def staglying(): return F('staglie') - poly('-45,-13.4 -36.6,-12.6 -36.6,-9.6 -45,-9')
def horsebridled():
    g = F('horsehead')
    return g - L('-37,-12 -33.6,-4 -34.4,6', 1.7) - L('-34,-3 -20,-3 -6,2', 1.7) - L('-24,-28 -15,-20 -8,-8 -6,2 -10,9', 1.7) - ring(-34, -3, 3, 1.2) - ring(-6, 2, 3, 1.2) - L('-34,0 -18,18 0,26 26,24', 1.7)
def houndleaping():
    """A leaping hound: the running body with the head of the real hound."""
    return (F('houndrun') - R(-60, -60, -33, -14)) + (at(F('houndreal'), 0, 3.5) & R(-60, -60, -32, -14))
def wingfor(k, x, y, a): return at(at(F('wing'), 32, -18), x, y, k, a)      # its root at x,y
def pegasus():
    h = F('horserun'); w = wingfor(.62, -13, 2, -14); return over(w, h, 1.4)
def horsecelt():
    """The horse of the Celtic coins, with a wing and spirals."""
    h = F('horsewalk') - spiral(-13, 0, 6.6, 1.6, 20, 1, 1.7) - spiral(30, 0, 6.6, 1.6, 200, 1, 1.7); return over(wingfor(.5, -4, -10, -20), h, 1.4)
def antlers(k=1): return U(at(L('0,0 -3,-8 1,-18 9,-26 20,-30', 3, 1.6), k=k), *[at(L(t, 2.2, .9), k=k) for t in ('-2,-5 -9,-8 -13,-14', '-1,-14 -8,-19 -10,-26', '4,-22 1,-30 3,-36', '12,-28 12,-35 16,-40', '20,-30 26,-31 30,-36')])
def staggrazing():
    g = F('cowgraze') - poly('-34,-14 -14,-14 -14,-45 -34,-45'); g = g + leaf(-36, -13, -40, 11, 5)
    return g + at(antlers(.62), -35, -11, 1, -58) + at(antlers(.62), -33, -13, 1, -32) - eyehole(-42, -4, 1.1, -60) - L('-8,-24 -14,-12 -8,2', 1.5, 1) - L('26,-22 18,-10 26,2', 1.5, 1) - L('-49,6 -45,8', 1)

# ---------------- SECTION: BIRDS -- eagles, falcon, owl
def eaglehead(): return at(F('eaglerise') & S('-46,-46* -6,-46* -11,-36 -12.4,-27 -9.6,-16 -14,-8 -26,-7 -34,-13 -34,-22 -46,-27*'), 21.6, 4.4, 1.04)      # with its neck
def romaneagle(bolt=True, spread=-17):
    """The eagle of the legions: body to the front, head to the side, wings stretched up, a thunderbolt in its claws."""
    body = S('-6,-17 -11.6,-11 -12.6,-3 -10.4,7 -6,16 0,19 6,16 10.4,7 12.6,-3 11.6,-11 6,-17') - scales(-7.4, -5, 9, 12, 5, 4.4, 1.9, 1.05)
    thigh = X(S('3.6,10* 10.4,5 12.6,10 11.6,17 9.4,23* 6,22* 4,16') - ticks('8,11 10,14 7.4,16', '-1.4,-1 0,1 1.4,-1', 1, .8)); claw = X(U(*[L(t, 2.2, 1.1) for t in ('7.6,22 7.4,26 4,30', '8,23 9,27 8.6,31', '8,23 12,26 13,30')]))
    tail = U(*[at(S('-2.4,0* -3.3,16 0,20 3.3,16 2.4,0*') - L('0,6 0,17', .9), 0, 15, 1, a) for a in (30, 15, 0, -15, -30)]); wings = X(wingfor(.6, 8.6, -7, spread))
    g = over(eaglehead(), over(body, wings, 1.1), 1.1); g = over(thigh + claw, over(g, tail, 1.1), 1.1)
    if bolt: b = X(S('0,28* 12,26.4 24,29.4 12,33* 0,31.4*') + L('10,28 20,23.6 27,24.4', 1.5, .9) + L('10,31.6 20,35.6 27,34.6', 1.5, .9)); g = over(claw, over(b, g - claw, 1), .8)
    return g
def horus():
    """The falcon god with the sun above his head: a plain silhouette, only the eye cut in."""
    g = solid(romaneagle(False, 36)).fat(.8).fat(-.8); return g - eyehole(-4.5, -32, 1.3) + C(0, -52, 7)
def eaglestooping():
    """An eagle diving with its wings raised, as a real eagle stoops on its prey: the eye and the edge of the near wing."""
    return F('eaglestoop')
def eagleswooping():
    g = F('eagleswoop')
    return g - eyehole(-43, 11, 1.2, -20) - ticks('18,-18,58 25,-24,58 32,-30,58', '0,-9 0,9', 1.2, .8) - L('-8,-4 0,2 10,-6 22,-16 34,-26', 1.4, .9) - ticks('8,1,55 15,-4,55 22,-10,55 29,-16,55', '0,-5 0,6', 1.2, .8) \
        - L('-41,-21 -34,-14 -30,-6 -22,-4', 1.4, .9) - ticks('-40,-28,10 -34,-27,5 -28,-25,0 -22,-22,-8', '0,-4 0,7', 1.2, .8) - ticks('6,24,-75 6,29,-85', '0,-7 0,7', 1.2, .8) - ticks('-26,6 -20,4 -14,7 -24,12 -18,12 -12,14 -22,18 -16,20 -9,20', '-1.8,-1.1 0,1.2 1.8,-1.1', 1.2, .9)
def eagleonhare(): return over(F('eaglerise'), at(F('hare'), -8, 48, .72), 1.2)

# ---------------- SECTION: PEOPLE -- Zeus, Arethusa, riders, heroes, archers
def zeus():
    """Head of Zeus as on the coins: straight nose, laurel wreath, full beard, long locks."""
    h = F('head'); face = solid(h) & S('-60,-50* -4,-50* 8,-10 6,10 -20,20 -60,20*') ; face = face + S('-34,-28* -37,-15 -43,-1* -35,3* -28,-10*')
    face = face - eyehole(-28, -12, 2.4, 6) - L('-36,-20 -29,-21.6 -20,-18', 1.8, 1) - L('-37.4,1.6 -34,-.6', 1.1) - L('-36,10.4 -29,10', 1.3, .8)
    beard = S('-37,6.6* -30,5 -26,7.6 -20,3 -8,-4 4,-4* 9,8 8,20 1,31 -9,40 -20,46 -29,47 -34,43 -34,38 -38,35 -38.4,30 -40.6,26 -39.6,20 -38,14*') - S('-37.4,9* -31,8.4 -27,10 -31,12.4 -37,12*')
    beard = beard - (beard.fat(-1.3) & U(*[at(L('-5,-6 0,-3 1,2 -4,6 -5,3', 1.5, .9), x, y, k, a) for x, y, k, a in ((-26, 17, 1, 10), (-16, 13, 1, 0), (-6, 8, 1, -10), (3, 6, .9, -15), (-30, 28, 1, 15), (-20, 25, 1, 5), (-10, 21, 1, -5), (0, 17, 1, -15), (-26, 38, 1, 15), (-16, 35, 1, 0), (-6, 31, 1, -10))]))
    hair = S('-35,-28* -33,-38 -24,-46 -10,-50 6,-48 20,-41 29,-29 32,-14 30,0 32,12 38,24 39,36 34,44* 33,36 29,42 24,46* 25,37 20,40 15,40* 18,30 12,20 7,8* 6,-4 4,-12 -4,-18 -10,-25 -22,-27')
    hair = hair - U(*[L(t, 1.4, .8) for t in ('-28,-39 -14,-44 2,-43', '-26,-34.6 -10,-39 8,-37 19,-28', '10,-14 17,-4 17,10 24,24 26,36', '16,-16 24,-4 23,10 30,24 33,36', '9,0 12,12 19,24 21,34', '20,-18 28,-6')])
    band = '-35,-29 -20,-32.6 -4,-30 11,-21 23,-8'; c = LineString(spline(band)); wreath = L(band, 1.6)
    for i in range(8): p, q = c.interpolate(i / 7.6, True), c.interpolate(i / 7.6 + .02, True); a = math.degrees(math.atan2(q.y - p.y, q.x - p.x)) + 180; wreath += leaf(p.x, p.y, a - 34, 11.5, 5) + leaf(p.x, p.y, a + 34, 11.5, 5)
    ear = S('5,-9* 9,-13 13,-9 11,-3 7,1 5,-3') ; neck = S('6,14* 22,26 24,38 30,50* 0,50* 2,40 1,28*')
    g = over(beard, over(hair, face, 1.4) + (neck - hair.fat(1.4)), 1.3); g = over(ear, g, 1.2) - L('8,-9.6 10,-7 8,-4', 1, .6); return over(wreath, g, 1.2)
def arethusa():
    """The nymph of the coins of Syracuse: a young woman's face with a straight Greek nose, full lips and a round chin, her hair in waves, an earring, a slender neck."""
    h = F('wreathed'); g = h - L('5,6 5,13', 1.2) - C(5, 14.6, 2.2) + C(5, 14.6, 1.1)
    face = S('-30,-40 -33,-30 -35.4,-22 -38,-15 -40,-10.6* -37.2,-8.6 -37.8,-6.2* -36.4,-5.2 -37.2,-3.4* -35.6,-1.6 -35.4,1.6 -33.4,4.4 -29.4,6.6 -26.6,10 -25,20 -24,32* -6,36* -8,20 -12,4 -16,-20 -20,-44*')
    cut = poly('-60,-60 -22,-60 -20,-30 -18,0 -12,20 -10,60 -60,60'); old = g
    g = (g - cut) + (face & poly('-60,-60 -14,-60 -8,60 -60,60')) + (solid(old) & cut & poly('-40,-60 -26,-44 -20,-40 -18,-60'))
    g = g - poly('-60,31 -24,31.4 -12,34 0,36.6 8,38 12,60 -60,60')
    eye = lens(-29.4, -18, 2.6, 1.2, 6) - C(-29.6, -17.8, .7)
    return g - eye - L('-34.4,-22.2 -30,-23.4 -25.6,-22', .9, .5) - L('-36.6,-4.4 -34.4,-4', .8, .5) - L('-30,-39 -24,-32 -16,-22 -9,-13', 1.1, .7) - U(*[C(-25 + i * 3.1, 27 + i * .5, .9) for i in range(5)])
def rider(helmet=True, thyrsos=False):
    """A horseman for the running horse: he sits behind its shoulders and lifts his spear (or the ivy staff of Dionysos)."""
    body = S('-3,-30 2,-31 6,-27 7.6,-18 8,-9 3,-5 -3,-7 -4,-14 -6.4,-22') ; leg = brush(spline('2,-8 -8,0 -10,3'), 8.6, [7, 5.4]) + brush(spline('-10,3 -5,10 -1,17'), 5.4, [5, 2.8]) + S('-1.4,15* 1.4,16 -2,20.6 -7,20.4*')
    head = S('-5.6,-39* -4.6,-36 -6.6,-33.6* -4.8,-31 -2,-29.6* 2,-30* 3.6,-36 1,-41 -3.6,-41.4'); hat = S('-7.6,-38.6* -6,-43 -1,-46 4,-43 5.6,-38* 6.6,-33* 3,-34 1.4,-38* -3,-37.6')
    arm = brush(spline('4,-27 10,-33 7,-40'), 4.8, [4, 2.8]) + C(6.8, -40.6, 1.9); rein = brush(spline('-4,-26 -11,-21 -16,-17'), 4.6, [3.8, 2.4]); spear = Z('9.4,-22 4.6,-56', 1.5) + at(rot(petal(0, 0, -90, 5, 3), 6), 4.4, -58) if thyrsos else Z('30,-45.6 -40,-37.4', 1.4) + at(leaf(0, 0, 0, 10, 4), -38, -37.7, 1, 173.4)
    cloak = S('4,-30* 12,-28 20,-23 28,-22* 24,-17 26,-13* 17,-14 9,-12 6,-18')
    g = over(body, cloak, 1) - L('-5,-10.6 7.6,-11.4', 1) - L('-1,-28 1,-20 0,-13', .9, .6); g = over(leg, over(rein, g, .9), 1) - L('-8,8.6 -4,7', .9); g = over(hat, over(head - C(-3.4, -36.6, .7), g, .8), .8) if helmet else over(head - C(-3.4, -36.6, .7), g, .8)
    return over(arm, over(spear, g, .9), .9)
def horseman(helmet=True): return over(rider(helmet), F('horserun'), 1.2)
def dioskouros():
    """One of the Dioskouroi, with cap and spear."""
    g = F('nude'); g = (g - R(-14, -52, 14, -36.4)) + S('-7,-6* 7,-6* 5,3 0,6 -5,3') - L('-7,-4.6 0,.6 7,-4.6', 1.1)
    head = S('-3,-34* 3,-34* 2.8,-37 4.6,-41 4.8,-46* -4.8,-46* -4.6,-41 -2.8,-37') + S('-6.2,-45.6* -3.6,-51 0,-53.6 3.6,-51 6.2,-45.6* 0,-44.6') + X(S('4.4,-45* 6.6,-42 5.6,-38 7,-35* 3.4,-38*'))
    g = g + head - L('-5.6,-45.2 0,-44.2 5.6,-45.2', .9) - X(lens(2.2, -42.2, 1.1, .6)) - L('0,-42.6 0,-40.4', .7) - L('-1.3,-38.8 1.3,-38.8', .7)
    spear = Z('26,-52 26,50', 1.7) + S('26,-64* 29,-56 26,-50* 23,-56'); g = over(spear, g - R(23, 0, 40, 12), .9) + C(26, 4, 2.6); return g
def herakles():
    """Herakles as a god, as on the coins of Baktria: standing nude, the club resting on the ground in one hand, the lion skin over the other arm."""
    body = F('nude') - R(-14, -60, 14, -36) - poly('-14,-36 -3,-36 -9,-33 -14,-33'); hair = U(*[C(4.6 * math.sin(math.radians(a)), -45 - 6.4 * math.cos(math.radians(a)), 1.7) for a in range(-100, 101, 25)])
    head = E(0, -44, 5.4, 7) + R(-2.8, -39, 2.8, -34.5) + hair - X(lens(2.2, -45, 1.2, .6)) - L('0,-45 -.4,-41.6 .6,-41.2', .7) - L('-1.6,-39.4 1.6,-39.4', .7) - L('-4,-48.4 0,-49.6 4,-48.4', .8)
    club = L('-29,-2 -30,12 -31.6,28 -33,44', 3, 7) + U(*[C(x, y, 1.5) for x, y in ((-31, 10), (-27.4, 20), (-33.6, 26), (-29, 34), (-35.4, 40))]) + E(-33, 45, 4, 3)
    skin = S('24,4* 31,1 34.6,10 36,22 35,34 32.6,38* 31,32 29,38* 26.4,32 24.6,38* 23.4,30 23,16') + S('29,-2* 33,-4 36,0 34.6,4 30,4') + C(33.4, -4, 1.4)
    return over(club, over(skin, body + head, .9), .9)
def archer(crown=True, moon_=False):
    g = F('archer'); a = R(-2, -32, 20, -16.4); cut = g & S('0,-32* 18,-32* 18,-16.6* 6,-15.4 0,-19*'); g = g - cut
    head = S('2.6,-26* 2,-22.6 .4,-20* 1.8,-19 1.6,-13 4,-12* 8,-15 11.4,-14.6* 12.6,-19 12,-26*') - lens(4.4, -22, 1.2, .7) - L('1.8,-18.4 4,-18.2', .8) - ticks('4,-15.6 6,-16.4', '0,-1 0,1.4', .8)
    top = poly('1.8,-26.8 1.4,-33.4 3.8,-30.6 5,-34.4 7.2,-31 9.4,-34.4 10.6,-30.6 13,-33.4 12.8,-26.8') if crown else at(moon(0, 0, 6, 0, .36), 7, -32)
    return over(head, g, .7) + top
def seated():
    """Apollo on the navel stone, testing an arrow."""
    head = S('-6,-30 -2,-32.6 3,-31 5,-27 4,-22 1,-19.6* -3,-20* -4,-22.6 -6.6,-23* -5.6,-26'); torso = S('-2,-19* 4,-19 9,-15 11,-6 12,4 9,8 2,8 1,0 -2,-8 -4,-14')
    leg = brush(spline('8,5 -4,3 -12,4'), 9, [8, 6]) + brush(spline('-12,4 -11.4,14 -13,26'), 6.4, [6, 3.6]) + S('-15,24.6* -11,24.6* -10.6,28.6* -20,28.6*'); leg2 = brush(spline('8,7 0,10 -4,12'), 7, [6, 5]) + brush(spline('-4,12 -1,20 0,26'), 5, [4.6, 3]) + S('-1.6,24.6* 1.8,24.6* 2,28.6* -7,28.6*')
    arm = brush(spline('3,-15 -4,-7 -13,-9'), 4.8, [4, 2.8]) + C(-13.6, -9.4, 1.8); arrow = Z('-24,-19 -4,1', 1.2) + at(leaf(0, 0, 0, 5, 3), -22, -17, 1, 225); bow = L('16,-20 21,-10 18,0 21,10 17,18', 1.7, 1.3)
    stone = S('2,9* 16,9* 21,20 22,28.6* 3,28.6* 1,20') - Z('3,15 19,15', 1) - Z('2.4,21.6 21,21.6', 1); g = over(torso, head - lens(-2.8, -26.4, 1.1, .6) - L('-1,-31 2,-27 1,-23', .9, .6), .7); g = over(leg, over(leg2, over(g, stone, 1), 1), 1); return over(arm, over(arrow, g, .8), .9) + (bow - stone.fat(.8))
def dionysos(): return over(rider(False, True) + ticks('-4,-41,-20 -1,-42,0 2,-41.4,20', '-2,1.6 0,-1.6 2,1.6', 1.6), at(leopard(), 6, 14, 1), 1.2)
def sphinx():
    b = F('lionsit') - S('-52,-40* 0,-40* 0,-16 -2,2* -14,8 -52,6*') + S('-34,14* -34,2 -28,-6 -26,-16* -13,-16* -10,-8 -2,-2 6,2 4,14*')
    return over(fit(arethusa(), 23, 26, -22, -27), over(wingfor(.66, -14, 4, -12), b, 1.2), .9)
def runningleg(): return S('-6,-2* -6,-12 -1,-24 4,-30 10,-31.6 17,-29.6 25,-28.6 30,-29.4 33,-33* 36,-34 37,-31 35,-23 33,-16* 29.6,-17 29.6,-23.6* 24,-24 16,-24 10.4,-22 8,-13 6,0*') - L('5,-28 8,-26 9,-23', 1, .6) - L('14,-26.6 22,-26 27,-26.6', 1, .6) - L('0,-20 2,-12 1,-5', 1.1, .6)
def warelephant():
    """An elephant with a tower and three spearmen."""
    el = F('elephant2'); tower = R(-16, -62, 20, -34) + U(*[R(x, -66, x + 6, -61) for x in (-16, -6, 4, 14)]) - Z('-16,-57 20,-57', 1.2) - Z('-16,-40 20,-40', 1.2) - U(*[Z(f'{x},-57 {x},-40', 1) for x in (-7, 2, 11)])
    man = lambda x: over(S(f'{x - 5},-60* {x - 4.6},-70 {x},-73 {x + 4.6},-70 {x + 5},-60*') + E(x, -77, 3.4, 4.2) + S(f'{x - 4.4},-77.4* {x - 3},-82 {x},-85 {x + 3},-82 {x + 4.4},-77.4*'), Z(f'{x + 6.4},-60 {x + 6.4},-92', 1.4) + at(leaf(0, 0, -90, 8, 3.4), x + 6.4, -91), .9) - Z(f'{x - 4.4},-77.6 {x + 4.4},-77.6', .9)
    girth = L('-14,-36 -15,-10 -12,6', 1.3) + L('-9,-36 -10,-10 -7,7', 1.3) + L('14,-36 16,-10 14,6', 1.3) + L('19,-36 21,-10 19,6', 1.3); return over(tower, man(-11) + man(0) + man(11), 1) + (over(NONE, el - girth, 0) - tower.fat(1.2))

# ---------------- SECTION: DRAGONS -- the wolf-headed dragon standard, the crested serpent, the ring, the curled dragon
def scaly(path, w, n=24, crest=0, side=1):
    """A snake's body along a line: scales on the back, a plated belly on the given side, teeth of a crest if wanted; w are its widths from neck to tail."""
    c = spline(path); l = LineString(c); g = brush(c, w[0], w[1:]); cut, out, belly = [], [], []
    for i in range(1, n):
        s = i / n; p, q = l.interpolate(s, True), l.interpolate(min(1, s + .01), True); t = np.array([q.x - p.x, q.y - p.y]); t /= np.linalg.norm(t); m = np.array([-t[1], t[0]]) * side; o = np.array([p.x, p.y]); a = math.degrees(math.atan2(t[1], t[0])); h = np.interp(s, np.linspace(0, 1, len(w)), w)
        if h < 4: break
        spot = lambda k: o + m * h * k
        belly.append(spot(.2)); cut.append(brush([spot(.23), spot(.44)], 1))
        for k in ((-.3, -.02) if i % 2 else (-.16,)): x, y = spot(k); cut.append(at(L(f'{-h * .08},{-h * .13} {h * .08},0 {-h * .08},{h * .13}', 1.2, 1), x, y, 1, a))
        if crest and i % 2: b, d, e = spot(-.46) - t * 2.6, spot(-.46) + t * 2.6, spot(-.5) - m * crest * h / max(w) + t * 2.4; out.append(G(Polygon([b, d, e])))
    return g + U(*out) - U(*cut) - brush(np.array(belly), 1.1)
def _dragonhead(): return F('dragonhead') - S('-52,-26* -44,-20.4 -34,-19.4 -24,-18.4 -14,-17.4* -12,-13 -20,-10.6 -32,-10.4 -38,-13* -44,-6* -52,-8*') - R(-46, -14.4, -33.4, -6)                                                    # no beard: the jaw and cheek are plain and nothing hangs below them
def dragonhead(): g = _dragonhead(); return g + (solid(g) & (R(-22, -7, 3, 1) + R(-8, -18, 8, -2))) - poly('-60,-2 -6,-2 4,6 12,60 -60,60')
def dragonstandard():
    """The Dacian standard: a wolf's head of bronze and a snake's body of cloth that fills with wind."""
    body = scaly('-20,-22 -2,-33 18,-34 34,-24 34,-8 16,2 -4,8 -16,20 -8,33 10,37 26,33', [20, 21, 21, 20, 18, 15, 12, 8, 5], 34, 5, 1)
    tail = U(*[leaf(25, 33.4, a, 22, 6) for a in (-42, -14, 14)]); return over(fit(wolfhead(), 40, 38, -30, -22), body + tail, 1.3)
def crestedserpent():
    """The great serpent of the Greeks and Getai, with ears, crest and a fish's tail."""
    body = scaly('-15,-22 -6,-12 8,-7 24,-3 36,8 34,24 18,33 -2,33 -20,29 -34,34 -44,26', [17, 18, 19, 19, 18, 16, 13, 9, 5], 34, 6, 1); tail = over(leaf(-43, 28, -148, 20, 8), leaf(-43, 28, -92, 20, 8), 0)
    return over(fit(dragonhead() & S('-60,-60* 60,-60* 60,-14* 20,2* 2,14* -60,14*'), 40, 34, -22, -30), body + tail, 1.3)      # the head without its neck
def ringserpent():
    a = np.radians(np.linspace(-118, 206, 40)); body = scaly(np.stack([35 * np.cos(a), 35 * np.sin(a)], 1), [14, 16, 16, 16, 15, 13, 10, 7, 3], 48, 5, 1)
    return over(at(fit(dragonhead() & S('-60,-60* 60,-60* 60,-14* 20,2* 2,14* -60,14*'), 30, 30), -24, -29, 1, -38), body, 1.3)
def curleddragon():
    """A dragon rolled up like the beasts on the gold plaques of the steppe."""
    body = scaly('-20,-28 -4,-36 16,-33 31,-19 35,2 27,23 8,34 -13,32 -26,19 -24,4 -12,-2 -4,6', [20, 23, 24, 24, 23, 20, 15, 10, 6, 3], 34, 6, 1)
    paw = lambda x, y, a: at(brush(spline('0,0 7,5 6,13'), 9, [6.4, 4.6]) + U(*[at(S('-1.4,0* 0,6 -1.6,8* -3,4 1.4,0*'), 6 + i * 2.6, 13, 1, -i * 24) for i in (-1, 0, 1)]) - spiral(1, 1, 3, 1.3, 0, 1, 1), x, y, 1, a)
    return over(fit(dragonhead() & S('-60,-60* 60,-60* 60,2* 24,9* 4,0* -60,14*'), 38, 36, -27, -25), over(paw(18, -20, 38), over(paw(22, 14, 98), body, 1.2), 1.2), 1.3)
def helmetside():
    """A Corinthian helmet side-on, looking left, with its horsehair crest."""
    bowl = S('-25,-12 -21,-26 -9,-34 7,-34 20,-27 27,-14 28,0 31,10 38,18* 27,19 19,12 13,10 8,14 3,26 -4,33* -10,30 -15,22 -20,12 -27,4* -26,-4')
    bowl = bowl - S('-28,-5* -18,-9 -8,-9 -3,-6 -9,-3 -19,-2') - poly('-23,10 -15,12 -10,31 -15,34') - L('-24,-14 -6,-15 12,-14 25,-9', 1.1, .7) - L('14,12 24,16 34,18', 1, .6)
    crest = S('-30,-30 -24,-44 -8,-52 10,-51 26,-44 36,-32 40,-18 34,-16 26,-26 12,-31 -4,-31 -18,-26') - U(*[at(L('0,0 0,9', 1, .6), x, -47 + ((x - 5) / 26) ** 2 * 16, 1, (x - 5) * 1.6) for x in range(-18, 34, 4)])
    return over(bowl, crest, 1.2)
def plain(g, r=2.5):
    """The silhouette alone, its edge rounded by r, as a plain hand would cut it."""
    return solid(g).fat(-r).fat(r)
# Animals in the hand of their own people: the plain silhouette (no heraldic shading) with that people's few marks.
def vase(g, eye=None, *cuts, r=.6):
    """Greek vase painting: a black silhouette, the eye and a few incised lines."""
    g = plain(g, r) - U(*cuts) if cuts else plain(g, r); return g - eyehole(*eye, 1.4) if eye else g
def celtic(g, eye, *joints, r=.6):
    """Celtic coin and metalwork: a plain body, a round eye, a spiral at each joint."""
    g = plain(g, r) - ring(*eye, 3, 1.3); return g - U(*[spiral(x, y, 5, 1.6, 20 if i % 2 == 0 else 200, 1, 1.6) for i, (x, y) in enumerate(joints)]) if joints else g
def eastern(g, eye, r=.6):
    """Persian and Parthian relief: a plain body and the eye."""
    return plain(g, r) - eyehole(*eye, 1.4)
def crest(*pts):
    """A Celtic boar's raised bristles along its back."""
    return U(*[at(poly('-2.6,1 0,-6.4 2.6,1'), x, y, 1, a) for x, y, a in pts])
