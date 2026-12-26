"""The researched symbols of each faction and culture for the unit maker: 5 main symbols, 5 borders and 5 small decorations each, drawn with pen.py and the bodies of creatures.py.

1. A border is a ring for the shield's edge: one unit (box u wide, h high, y outward) repeated and laid around the circle by band().
2. Objects and decorations are plain shapes; animals and birds come from figures.json (real animals) or creatures.py.
3. TABLE says for each faction and culture what it has and where each is attested; M[(home, row, name)] = (note, shape).
"""
import math
import numpy as np
from pen import *
from creatures import F, fit, over, plain, vase, eyehole, lens, scales, lion, leopard, boar, horseman, pegasus, staggrazing, seated, helmetside, arethusa, eaglehead, rider, scaly
import drawings
from drawings import laurels, palm, wavering2, braidring, wheel, snake, ear, _torc
D = drawings.d

# ---------------- SECTION: BORDERS -- one unit repeated around the shield's edge
def band(unit, n, r=40, h=9, edges=True):
    u = 2 * math.pi * (r + h / 2) / n; g = bend(U(*[at(unit(u, h), i * u) for i in range(n)]), n * u, r)
    return g + ring(0, 0, r + h + 1.6, 1.1) + ring(0, 0, r - .5, 1.1) if edges else g
def u_bead(u, h): return E(.32 * u, h / 2, .24 * u, .32 * h) + E(.74 * u, h / 2, .06 * u, .3 * h) + E(.9 * u, h / 2, .06 * u, .3 * h)
def u_dentil(u, h): return R(.14 * u, .1 * h, .8 * u, .9 * h)
def u_zig(u, h): return Z(f'0,{.15 * h} {.5 * u},{.85 * h} {u},{.15 * h}', .16 * h)
def u_chevron(u, h): return Z(f'{.2 * u},{.12 * h} {.65 * u},{.5 * h} {.2 * u},{.88 * h}', .18 * h)
def u_hatch(u, h): return poly(f'0,0 {u},0 {.5 * u},{.92 * h}') - R(0, .28 * h, u, .36 * h) - R(0, .52 * h, u, .6 * h)
def u_lozenge(u, h): return poly(f'0,{h / 2} {u / 2},0 {u},{h / 2} {u / 2},{h}') - poly(f'{.2 * u},{h / 2} {u / 2},{.2 * h} {.8 * u},{h / 2} {u / 2},{.8 * h}') + C(u / 2, h / 2, .1 * h)
def u_ringdot(u, h): return ring(u / 2, h / 2, .42 * h, .13 * h) + C(u / 2, h / 2, .13 * h)
def u_rosette(u, h): return at(rot(petal(0, 0, -90, .44 * h, .2 * h), 8) + C(0, 0, .1 * h), u / 2, h / 2)
def u_tongue(u, h): return S(f'{.12 * u},0* {.12 * u},{.55 * h} {.5 * u},{.92 * h} {.88 * u},{.55 * h} {.88 * u},0*')
def u_wave(u, h): return curl(f'0,{.22 * h} {.4 * u},{.3 * h} {.6 * u},{.6 * h}', .2 * h, -1, 1.15, .14 * h) + R(0, 0, u, .2 * h)
def u_spiral(u, h): return curl(f'0,{.8 * h} {.3 * u},{.75 * h} {.5 * u},{.45 * h}', .24 * h, 1, 1.3, .13 * h) + curl(f'{u},{.2 * h} {.7 * u},{.25 * h} {.5 * u},{.55 * h}', .24 * h, 1, 1.3, .13 * h)
def u_sscroll(u, h): return curl(f'{.2 * u},{.5 * h} {.8 * u},{.5 * h}', .28 * h, 1, 1.1, .15 * h, None, .28 * h, 1, 1.1)
def u_rope(u, h): return L(f'{.05 * u},{.05 * h} {.95 * u},{.95 * h}', .32 * h)
def u_eggdart(u, h): return E(.45 * u, .5 * h, .36 * u, .44 * h).edge(.1 * h) + E(.45 * u, .44 * h, .2 * u, .3 * h) + poly(f'{.92 * u},{.95 * h} {.97 * u},{.95 * h} {.945 * u},{.15 * h}')
def u_crescent(u, h): return moon(u / 2, h / 2, .4 * h)
def u_pellet(u, h): return C(u / 2, h / 2, .26 * h)
def u_merlon(u, h, k=3):
    s = [(.1 + .4 * i / k, i / k) for i in range(k + 1)]; p = [(a, b) for (a, b), (c, _) in zip(s, s[1:] + [s[-1]]) for a, b in ((a, b), (c, b))][:-1]
    p = [(.1, 0)] + p + [(1 - x, y) for x, y in reversed(p)] + [(.9, 0)]; return poly(' '.join(f'{x * u},{y * h}' for x, y in p))
def u_crowstep(u, h): return u_merlon(u, h, 2) + R(0, 0, u, .14 * h)
def u_lotusbud(u, h):
    flower = petal(.25 * u, .05 * h, -90, .95 * h, .3 * u) + petal(.25 * u, .05 * h, -130, .7 * h, .22 * u) + petal(.25 * u, .05 * h, -50, .7 * h, .22 * u)
    bud = S(f'{.75 * u},{.05 * h}* {.66 * u},{.4 * h} {.75 * u},{.8 * h} {.84 * u},{.4 * h}'); return flower + bud + L(f'{.25 * u},{.06 * h} {.5 * u},{.24 * h} {.75 * u},{.06 * h} {u},{.24 * h}', .1 * h)
def u_palmette(u, h, lotus=True):
    fan = U(*[petal(.25 * u, .12 * h, -90 + a, .82 * h * (1 - abs(a) / 220), .12 * u) for a in (-60, -30, 0, 30, 60)])
    rest = petal(.75 * u, .1 * h, -90, .8 * h, .2 * u) + petal(.75 * u, .1 * h, -135, .55 * h, .14 * u) + petal(.75 * u, .1 * h, -45, .55 * h, .14 * u) if lotus else curl(f'{.25 * u},{.12 * h} {.45 * u},{.2 * h}', .15 * h, -1, 1, .1 * h) + curl(f'{.25 * u},{.12 * h} {.05 * u},{.2 * h}', .15 * h, 1, 1, .1 * h)
    return fan + rest + R(0, 0, u, .1 * h)
def heart(x, y, s, a=0): return at(S('0,0* -.4,-.3 -.45,-.75 0,-1* .45,-.75 .4,-.3'), x, y, s, a)
def u_ivy(u, h): return L(f'0,{.5 * h} {.25 * u},{.3 * h} {.5 * u},{.5 * h} {.75 * u},{.7 * h} {u},{.5 * h}', .09 * h) + heart(.25 * u, .32 * h, .6 * h, 180) + heart(.75 * u, .68 * h, .6 * h, 0)
def u_cell(u, h): return S(f'{.5 * u},{.05 * h}* {.85 * u},{.55 * h} {.5 * u},{.92 * h} {.15 * u},{.55 * h}').edge(.14 * h) + C(.5 * u, .55 * h, .14 * h)
def u_ibex(u, h): return fit(F('ibexreal'), .9 * u, .95 * h, u / 2, h / 2, True)
def u_railing(u, h): return R(.1 * u, 0, .3 * u, h) + R(0, .15 * h, u, .3 * h) + R(0, .45 * h, u, .58 * h) + R(0, .75 * h, u, .88 * h)
def u_trumpet(u, h): return curl(f'0,{.2 * h} {.5 * u},{.35 * h}', .22 * h, -1, 1.1, .08 * h, .26 * h) + C(.9 * u, .7 * h, .1 * h)
def u_basket(u, h): return U(*[R(.06 * u, y, .44 * u, y + .1 * h) for y in (.15 * h, .45 * h, .75 * h)], *[R(x, .06 * h, x + .08 * u, .94 * h) for x in (.58 * u, .74 * u, .9 * u)])
def u_elephant(u, h): return fit(F('elephantind'), .94 * u, .94 * h, u / 2, h / 2)
def u_starmoon(u, h): return star(8, .46 * h, .17 * h, 0, .3 * u, h / 2) + moon(.74 * u, h / 2, .4 * h)
def leaves(r, n, l, w): return laurels(r, n, l, w, 0, 0, 1)      # a closed wreath

# ---------------- SECTION: DECORATIONS -- small signs
def rosette(n=8): return rot(petal(0, -3, -90, 17, 8), n) + C(0, 0, 3.4)
def hexafoil(): return rot(lens(0, -10, 10, 4.6, 90), 6) + ring(0, 0, 21, 1.6)
def palmette(): return fit(F('palmette'), 46, 40)      # Greek anthemion palmette with volutes, a found vector
def lotus(): return leaf(0, 12, -90, 36, 12) + leaf(-2, 12, -122, 30, 9) + leaf(2, 12, -58, 30, 9) + leaf(-4, 12, -150, 22, 6) + leaf(4, 12, -30, 22, 6) + poly('-8,10 8,10 4,22 -4,22')
def ivyleaf(): return fit(F('ivyleaf'), 34, 48)      # found vectors, whole
def oakleaf(): return fit(F('oakleaf'), 46, 46)
def acorn(): return fit(F('acorn'), 32, 42)
def sprig(n=5): return twig('0,24 -2,6 2,-12 0,-26', n, 9, 3.4, 1.4)
def olives(): return sprig(5) + U(*[E(x, y, 2.4, 3) for x, y in ((6, 6), (-6, -4), (5, -14))])
def star8(): return star(8, 22, 7) + C(0, 0, 3)
def star16(): return star(16, 22, 5)
def crescent(): return moon(0, 0, 18)
def disccrescent(): return moon(0, 8, 14, 0, .5) + C(0, -10, 7)
def triskele(): return rot(curl('0,0 0,-8', 6, 1, 1.1, 3.4), 3) + C(0, 0, 3.6)
def spiral_(): return spiral(0, 0, 18, 2.4, 0, 1, 3)
def ringdot(): return ring(0, 0, 18, 4) + C(0, 0, 5)
def threedots(): return C(0, -10, 6) + C(-9, 6, 6) + C(9, 6, 6)
def lozenge(): return poly('0,-24 16,0 0,24 -16,0') - poly('0,-15 10,0 0,15 -10,0') + C(0, 0, 3.4)
def wheel_(n=4): return wheel(0, 0, 20, n, 4)
def comma(): return curl('-14,14 -4,8 4,-2', 6, -1, 1.2, 2, 6)
def eye_(): return lens(0, 0, 22, 10) - C(0, 0, 6) + C(0, 0, 3)
def sun(): return C(0, 0, 9) + rot(poly('-2.6,-12 0,-24 2.6,-12'), 12)
def pomegranate(): return C(0, 4, 15) + poly('-6,-10 -7,-17 -3,-14 0,-19 3,-14 7,-17 6,-10')
def grapes(): return fit(F('grapes'), 38, 48)
def wing_(): return poly('8,-6 30,-12 52,-16 50,-8 54,-2 46,4 30,6 8,6') - U(*[Z(f'{x},-14 {x - 4},6', 1.2) for x in (22, 32, 42)])
def shell(): return S('0,18* -20,-4 -14,-16 0,-20 14,-16 20,-4') - U(*[L(f'0,16 {16 * math.sin(math.radians(a))},{-18 * math.cos(math.radians(a))}', 1.2) for a in range(-60, 61, 20)]) + poly('-5,16 5,16 3,22 -3,22')
def nandipada(): return ring(0, 10, 8, 3.4) + Z('-10,-2 -10,-14', 3.4) + Z('10,-2 10,-14', 3.4) + Z('0,2 0,-18', 3.4) + L('-10,-2 -6,2 0,2 6,2 10,-2', 3.4)
def twofish(): return fit(F('tuna'), 40, 14, 0, -8) + fit(F('tuna'), 40, 14, 0, 8, True)
def tamga1(): return ring(0, 6, 8, 3) + L('-7,0 -12,-10 -6,-18', 3) + L('7,0 12,-10 6,-18', 3) + Z('0,14 0,24', 3)
def tamga2(): return Z('0,-22 0,22', 3.4) + L('0,-6 -10,-12 -14,-22', 3) + L('0,-6 10,-12 14,-22', 3) + Z('-8,22 8,22', 3)
def tamga3(): return Z('-12,-18 -12,10 12,10 12,-18', 3.4) + C(0, -6, 4) + Z('0,10 0,22', 3.4)
def drop(): return S('0,-20* 10,2 0,14 -10,2') - C(0, 3, 4)
def trefoil(): return rot(C(0, -8, 7), 3) + C(0, 0, 4)
def triangle_(): return poly('0,-20 18,14 -18,14') - poly('0,-8 8,8 -8,8')
def target_(): return target(0, 0, 20, 2.6)
def lyreloops(): return X(curl('0,16 6,4 10,-6', 6, 1, 1.2, 3))
def torc_(): return _torc(14, 4.4, 180)
def palmfrond(): return twig('0,24 0,4 0,-24', 7, 14, 3, 1.6, spread=55)
def dolphin_(): return fit(F('dolphin'), 50, 40)
def dove(): return fit(F('dovevase'), 50, 48)
def spearhead(): return S('0,-30* 7,-8 5,8 2,13* -2,13* -5,8 -7,-8') - L('0,-24 0,9', 1.3, .6) + poly('-3.4,13 3.4,13 4.4,30 -4.4,30') - Z('-5,20 5,20', 1)
def koppa(): return ring(0, -12, 13, 5) + Z('0,1 0,32', 5)      # the Corinthian letter on the staters of Corinth
def trident(): return Z('0,-16 0,44', 3) + Z('-14,-32 -14,-16 14,-16 14,-32', 3) + Z('0,-16 0,-34', 3) + U(*[poly(f'{x - 3.6},-31 {x + 3.6},-31 {x},-42') for x in (-14, 0, 14)])
def thyrsos(): return Z('0,-20 0,44', 2.6) + E(0, -29, 6.4, 11) - U(*[L(f'-7,{y} 0,{y + 3} 7,{y}', .9) for y in (-36, -31, -26, -21)]) + X(L('1,-18 8,-12 6,-2 10,6', 1.8, .8))
def scorpion(): return fit(F('scorpion'), 44, 44)
def wheatear(): return ear(9)

# ---------------- SECTION: OBJECTS -- tools, weapons, buildings and signs for the main symbols
def fulmen():
    """The thunderbolt of the coins of Pyrrhos and the Epirote League: a grip, on each side three flames and two zigzag bolts."""
    half = poly('7,-3.6 48,0 7,3.6') + Y(S('7,-3* 18,-10 32,-13 44,-18* 30,-7 18,-4') + Z('12,-8 18,-17 23,-13 30,-23', 2.2) + poly('26,-25 34,-26 30,-19'))
    return E(0, 0, 8, 5.4) - Z('-3,-6 -3,6', 1) - Z('3,-6 3,6', 1) + X(half)
def molossian():
    """The Molossian hound of the silver of the Molossians, after a real mastiff's build: the eye, the mouth, collar, shoulder and thigh."""
    return vase(F('mastiff'), (40, -37), L('44,-27 49,-28', 1.2, .7), L('22,-30 26,-20 30,-12', 1.6, 1), L('18,-12 14,0 17,12', 1.5, .9), L('-30,-14 -26,0 -30,12', 1.5, .9))
def lambda_(): return Z('-24,36 0,-36 24,36', 11)      # the Λ of the Lakedaimonians on their shields
def thunderbolt(): return E(0, 0, 9, 4) + X(poly('6,-3 18,-9 16,-2 30,-8 26,-1 44,0 26,2 30,8 16,3 18,9 6,3'))
def club(): return L('0,-44 -1,-10 0,20 1,44', 5, 11) + U(*[C(x, y, 2.4) for x, y in ((3, -20), (-4, -4), (5, 8), (-5, 22), (5, 34))]) + E(1, 44, 6, 4)
def prow(): return fit(F('prow'), 96, 90)
def ship(oars=True):
    hull = S('-50,-4* -30,0 20,0 36,-4 40,-10* 46,-12 44,-2 54,4* 40,6 -40,6 -50,-14*') + Z('42,5 58,6', 2.6) + R(-8, -40, -5, 0) + R(-30, -36, 18, -34)
    return hull + U(*[Z(f'{x},6 {x - 6},20', 1.3) for x in range(-34, 34, 6)]) if oars else hull
def tripod(): return (C(0, -14, 20) & R(-21, -14, 21, 8)) + X(ring(16, -24, 5, 2)) + X(L('-14,4 -20,30 -24,46', 3.4, 2.2)) + L('0,6 0,46', 3.4, 2.2) + R(-22, -16, 22, -12)
def monogram(): return Z('-20,-26 20,26', 6) + Z('20,-26 -20,26', 6) + Z('-10,13 10,13', 5) + U(*[Z(f'{x - 6},{y} {x + 6},{y}', 3) for x, y in ((-20, -26), (20, -26), (-20, 26), (20, 26))])      # X whose lower arms make an A, as on the league's coins
def horned_horse():
    """The horned horse of Seleukos: a bull's horn grows out of the forehead, ringed with grooves."""
    c = spline('-28,-22 -33,-34 -36,-46 -32,-58'); horn = brush(c, 8, 1.6) - U(*[at(Z('-6,0 6,0', 1.1), *c[i], 1, a) for i, a in ((4, 20), (9, 14), (14, 2), (19, -14))])
    return fit(over(horn, F('horsehead'), 1.2) + (C(-28, -22, 4) & F('horsehead').fat(2)), 80, 96)
def bowquiver(): return L('-20,-44 -8,-20 -6,0 -8,20 -20,44', 2.6, 2.2) + Z('-20,-44 -20,44', 1) + S('6,-32* 18,-34* 20,40* 4,40*') + U(*[L(f'{x},-34 {x},-46', 1.4) for x in (9, 13, 17)])
def elephanthead():
    """The head of an Indian elephant as on the bronzes of Seleukos I: the trunk hanging, the tusk curving forward."""
    head = F('elephantind') & poly('-62,-60 -10,-60 -12,-20 -18,0 -24,10 -40,40 -62,40'); tusk = L('-36,1 -46,8 -55,9 -61,3', 4.6, 1.4)
    return fit(over(tusk, head, 1.4), 76, 90)
def horn(t, w0, w1, ribs):
    """A horn along the points, from w0 wide to w1, ringed by grooves."""
    c = spline(t); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; cuts = []
    for s in np.linspace(.2, .86, ribs):
        i = min(max(int(np.searchsorted(d, s * d[-1])), 1), len(c) - 2); v = c[i + 1] - c[i - 1]; v = v / np.linalg.norm(v); n = np.array([-v[1], v[0]]) * ((w0 + (w1 - w0) * s) / 2 + 1)
        cuts.append(brush([c[i] - n, c[i] + n], 1.1))
    return brush(c, w0, w1) - U(*cuts)
def cornucopia():
    """The horn of plenty of the Ptolemaic coins: a ribbed horn, its tip curled, fruit heaped in its mouth and a fillet hanging from it."""
    h = horn('2,44 -6,40 -10,30 -10,14 -6,0 2,-14 10,-24', 2.4, 17, 6) + curl('2,44 6,42', 2.6, -1, 1, 2.4)
    fruit = U(*[C(x, y, r) for x, y, r in ((4, -33, 5), (14, -31, 5), (9, -41, 4.6), (18, -40, 3.6))]) + poly('-2,-30 0,-46 4,-34')
    return over(fruit, h, 1) + L('-11,0 -18,6 -16,16 -20,24', 2, .8)
def doublehorn():
    """The double horn of plenty of Arsinoe II: two horns of plenty crossed at their tips and bound by a fillet."""
    one = at(horn('4,44 -2,36 -2,20 2,4 8,-10 12,-24', 2.4, 15, 6), 4, 0) + at(U(*[C(x, y, r) for x, y, r in ((8, -32, 4.4), (16, -30, 4.4), (12, -39, 4))]), 4, 0)
    return over(R(-16, 8, 16, 14) - Z('-16,11 16,11', .9), over(flip(one), one, 1.2), 1.2) + X(L('12,14 16,24 13,34', 2, .8))
def isiscrown():
    """The crown of Isis on the Ptolemaic coins: the sun disc between cow's horns, two tall plumes behind, on a low base."""
    plumes = X(S('1,4* 9,-4 10,-34 6,-46* 2,-40') - L('5,-2 6,-38', .9))
    front = C(0, 12, 11) + X(L('2,30 -12,26 -18,14 -16,0 -10,-8', 4.2, 1.6)) + R(-14, 30, 14, 38) - Z('-14,34 14,34', 1)
    return over(front, plumes, 1.2)
def pharos():
    """The lighthouse of Alexandria built under the first Ptolemies: a tall square tower, an eight-sided one, a round one with the fire and a statue on top."""
    t1 = poly('-20,46 20,46 15,2 -15,2') - R(-3, 36, 3, 46) - U(*[R(x - 1.6, y, x + 1.6, y + 5) for x in (-8, 8) for y in (12, 24)]); c1 = R(-18, -2, 18, 2)
    t2 = poly('-11,-2 11,-2 9,-22 -9,-22') - R(-1.6, -15, 1.6, -9); c2 = R(-11, -25, 11, -22)
    t3 = R(-5.4, -25, 5.4, -36) + R(-7, -38, 7, -36) + fit(F('nude'), 8, 12, 0, -45)
    return t1 + c1 + t2 + c2 + t3
def lyre(): return L('-14,24 -20,6 -16,-14 -22,-30', 3.4, 2) + L('14,24 20,6 16,-14 22,-30', 3.4, 2) + R(-20, -26, 20, -23) + E(0, 26, 16, 7) + U(*[Z(f'{x},-24 {x},22', .9) for x in (-6, 0, 6)])
def carnyx(): head = fit(boar() & R(-60, -40, -18, 30), 46, 36, -4, -40); return Z('6,-30 6,46', 7) + head + E(6, 46, 8, 4)
def headtorc(): return fit(plain(F('head')) - eyehole(-14, -12, 2), 70, 80, 0, -6) + at(_torc(12, 4, 200), 4, 32)
def bull3horn(): return fit(F('bullwalk'), 96, 64, 0, 6) + L('-36,-22 -36,-32 -32,-38', 2.6, 1)
def ramserpent():
    head = fit(F('ramreal') & R(-60, -60, -18, 4), 34, 34, -34, -22)
    return head + scaly('-26,-16 -6,-8 10,-16 26,-10 34,6 20,18 0,18 -16,26 -10,36', [14, 14, 13, 12, 10, 8, 6, 4], 20, 0, 1)
def uffington(): return L('-40,-8 -10,-4 22,-6 38,-2', 7) + L('-40,-8 -48,-18 -38,-22 -32,-14', 5.6) + Z('-30,-4 -34,16', 4.6) + Z('-18,-2 -14,18', 4.6) + Z('20,-4 18,16', 4.6) + Z('32,-2 40,14', 4.6) + L('38,-2 50,-10', 3.4) - C(-41, -16, 1.4)
def bigtorc(): return braidring(9, 28, 2.6, 2.4) - poly('0,0 -10,60 10,60') + C(-9, 30, 6) + C(9, 30, 6)
def mirror(): return ring(0, -10, 30, 3) + X(spiral(-10, -14, 8, 1.6, 90, 1, 2)) + C(0, -2, 4) + L('0,20 0,30', 4) + ring(0, 36, 6, 2.6) + X(ring(7, 26, 4, 2))
def eyehelmet(): return (S('-30,10 -28,-14 -16,-30 0,-34 16,-30 28,-14 30,10') & R(-40, -40, 40, 10)) + R(-30, 8, 30, 14) - X(at(lens(0, 0, 9, 4.4) - C(0, 0, 2.4), 12, -6)) - X(L('4,-16 12,-18 22,-14', 1.6))
def falx(): return L('-10,46 -8,20 -4,-4 6,-26 20,-40', 3.4, 6) + L('20,-40 28,-42 32,-34', 5, 2) + R(-14, 30, -6, 48)
def eaglefish(): return fit(F('eagleclosed'), 70, 80, 0, -8) + fit(F('tuna'), 50, 14, 4, 40)
def harpe():
    """The harpe of Perseus on the bronzes of Amisos: a straight sword whose blade throws out a sickle hook near its point."""
    blade = poly('-3,20 3,20 2.6,-34 0,-46 -2.6,-34') + L('2,-4 11,-12 15,-24 11,-36', 4.4, 1.2)
    return blade + R(-9, 20, 9, 24) + R(-2.4, 24, 2.4, 40) + E(0, 42, 4.4, 3.4)
def sheathedsword():
    """The sword in its scabbard of the royal Pontic bronzes (Ares on the front), the baldric looped above."""
    sheath = S('-5,-14* 5,-14* 4,30 2,40 -2,40 -4,30') - Z('-5,-6 5,-6', 1.1) - Z('-5,20 5,20', 1.1) + C(0, 42, 3.4)
    hilt = R(-10, -18, 10, -15) + R(-2.4, -32, 2.4, -18) + C(0, -35, 4)
    return sheath + hilt + L('-5,-10 -16,-16 -20,-30 -12,-44 0,-47 12,-44 20,-30 16,-16 5,-10', 2.2) - C(0, -35, 6).edge(1.4)
def aegis(): return (C(0, 0, 40) - (C(0, 0, 38) & scales(-40, -40, 40, 40, 8, 7, 3, 1.1))) - C(0, 0, 22) + fit(F('gorgon'), 40, 40)
def canoe(): return S('-50,-14* -44,-4 -30,4 30,4 44,-4 50,-14* 46,-2 40,10 -40,10 -46,-2') + Z('-46,-4 -56,-6', 2.4) + Z('46,-4 56,-6', 2.4) + U(*[Z(f'{x},4 {x - 4},-10', 1.6) for x in range(-30, 34, 8)])
def framea(): return Z('0,46 0,-24', 2.6) + leaf(0, -22, -90, 26, 6)
def sunhorse(): return fit(F('horsereal'), 54, 44, -14, 0) + ring(28, -4, 16, 3) + C(28, -4, 9) + X(ring(18, 30, 6, 2)) + R(-34, 28, 34, 30)
def verraco(): return plain(boar(), 2) + R(-44, 28, 44, 36)
def castrotorc(): return ring(0, 0, 26, 4) - poly('0,0 -16,40 16,40') + E(-12, 26, 6, 8) + E(12, 26, 6, 8)
def falcata(): return L('-30,30 -10,8 10,-8 34,-18 42,-14', 4, 9) + L('-30,30 -38,40 -44,36 -40,28', 4) + Z('-34,22 -24,34', 3)
def tanitsign(): return poly('-16,24 16,24 2,0 -2,0') + R(-16, -3, 16, 2) + C(0, -12, 8)
def caduceus(): return Z('0,-36 0,44', 3) + X(L('0,30 10,20 0,10 -10,0 0,-10 10,-20 2,-28', 2.4)) + X(at(feather_wing(0, 0, -20, 14, 4, 3, 40), 2, -34))
def fasces(): return U(*[Z(f'{x},-30 {x},44', 3) for x in (-6, -2, 2, 6)]) + U(*[R(-9, y, 9, y + 2) for y in (-20, 4, 28)]) + Z('0,-30 0,-44', 2) + S('2,-50* 22,-56 24,-40 2,-38')
def incense(): return R(-10, 6, 10, 30) + R(-18, 30, 18, 38) + R(-20, -14, 20, 6) + U(*[R(x, -22, x + 6, -14) for x in (-20, -7, 6, 14)]) - Z('-20,-2 20,-2', 1.6) + leaf(0, -24, -90, 18, 8)
def zeusbolt(): return over(at(thunderbolt(), 30, -2, .6, -60), plain(F('nude'), .8), 1)
def zebu(): return fit(F('bullwalk') + (C(-13, -19, 11) & R(-30, -40, 6, -19)), 96, 70, 0, 6)      # the hump: half a ball above the withers
def camel(): return fit(F('camel2'), 96, 90)
def tiara(): return S('-22,18* -24,-8 -16,-28 0,-34 16,-28 24,-8 22,18*') + poly('-26,14 26,14 30,40 18,40 14,22 -14,22 -18,40 -30,40') - at(star(8, 8, 3), 0, -8) - Z('-24,10 24,10', 1.8) - U(*[C(x, 17, 1.4) for x in range(-20, 21, 5)])
def gorytos(): return S('-14,-30* 18,-40 24,-20 20,10 10,40* -10,40* -16,0') - ring(4, 0, 6, 1.6) + L('-24,-40 -16,-46 -6,-44', 2)
def pointedcap(): return S('-22,26* -18,0 -8,-26 6,-46* 4,-26 14,0 22,26*') + poly('6,22 24,22 26,42 12,38')
def akinakes(): return S('-3,-10 3,-10 2,30 0,44* -2,30') + heart(0, -8, 12, 180) + R(-2, -24, 2, -8) + R(-10, -30, 10, -24)
def treestags(): return Z('0,40 0,-10', 4) + C(0, -24, 16) + U(*[C(x, y, 7) for x, y in ((-12, -14), (12, -14), (0, -40))]) + fit(F('stagreal'), 34, 40, -30, 20, True) + fit(F('stagreal'), 34, 40, 30, 20)
def ringsword(): return S('-3,-24 3,-24 2,40 0,48* -2,40') + R(-8, -26, 8, -22) + R(-2, -40, 2, -26) + ring(0, -46, 6, 2.4)
def raven(): return fit(F('raven'), 90, 96)
def rhomphaia(): return L('0,-44 2,-10 6,20', 3.4, 6) + R(-2, 20, 10, 24) + Z('6,24 8,46', 3)
def rhyton(): return S('8,-44* 30,-40* 26,-20 16,0 2,14 -10,20* -14,10 0,-2 10,-20') + fit(F('ramreal') & poly('-60,-60 -8,-60 -8,-20 -14,10 -30,40 -60,40'), 40, 44, -22, 24)
def phrygian(): return S('-26,20* -26,-4 -18,-24 -4,-36 14,-40 28,-34 22,-28 14,-24 26,-4 26,20*') + poly('8,16 26,16 26,40 12,36')
def wingeddisc(): return ring(0, -4, 9, 3) + C(0, -4, 3) + X(wing_()) + U(*[at(poly('-2,0 2,0 2.6,16 -2.6,16'), 0, 6, 1, a) for a in (-30, -15, 0, 15, 30)])
def bullcapital(): f = fit(F('bullwalk') & R(-60, -60, -6, 60), 44, 50, -22, 0); return f + flip(f)
def firealtar(): return R(-8, -2, 8, 30) + R(-16, 30, 16, 38) + R(-18, -10, 18, -2) + U(*[R(x, -14, x + 7, -10) for x in (-18, -3.5, 11)]) + leaf(0, -16, -90, 26, 12) + leaf(-6, -16, -110, 18, 7) + leaf(6, -16, -70, 18, 7)
def tree(): return Z('0,40 0,0', 5) + Z('0,14 -10,4', 3) + Z('0,8 10,-2', 3) + U(*[C(x, y, 11) for x, y in ((0, -26), (-14, -14), (14, -16), (-8, -36), (10, -36), (0, -10))])
def wagon(): return R(-34, -14, 34, 6) + X(wheel(-22, 14, 10, 6, 2)) + S('-30,-14* -20,-32 20,-32 30,-14*').edge(2.4) + Z('34,0 50,-4', 2.4)
def soliferreum(): return Z('-40,40 36,-36', 2.2) + at(leaf(0, 0, 0, 14, 4), 34, -34, 1, -45)
def stele(): return S('-20,40* -20,-24 0,-40* 20,-24 20,40*').edge(3) + fit(tanitsign(), 24, 34, 0, 4)
def ramhead(): return fit(F('ramreal') & poly('-60,-60 -8,-60 -8,-20 -14,-6 -30,4 -60,4'), 80, 80)
def negau(): return (S('-26,6 -24,-14 -14,-28 0,-32 14,-28 24,-14 26,6') & R(-30, -40, 30, 6)) + E(0, 8, 34, 5) + Z('-26,-2 26,-2', 2) - Z('-24,-6 24,-6', 1)
def taras(): return fit(F('dolphin'), 90, 60, 0, 14) + fit(rider(False) & R(-20, -48, 14, 22), 26, 44, -2, -18)
def cauldron(): return (C(0, -10, 26) & R(-27, -10, 27, 20)) + R(-28, -12, 28, -8) + X(ring(18, -20, 6, 2.6)) + poly('-8,16 8,16 14,40 -14,40')
def griffinhead(): return fit(eaglehead() + L('-4,-40 0,-50 6,-46', 3, 1), 80, 90)
def betyl(): return R(-18, -30, 18, 30) - X(lens(8, -8, 5, 2.4)) - Z('0,-4 0,8', 2)
def javelins(): return U(*[at(Z('0,44 0,-30', 2) + leaf(0, -28, -90, 14, 4), 0, 0, 1, a) for a in (-20, 0, 20)])
def arch(): return U(*[(C(x, y, 9) - C(x, y, 5.6)) & R(x - 10, y - 10, x + 10, y) for x, y in ((0, -12), (-10, 4), (10, 4), (-20, 20), (0, 20), (20, 20))]) + R(-30, 20, 30, 24) + at(moon(0, 0, 6, 0, .5), 0, -26)
def chakra(): return wheel(0, 0, 40, 24, 3, 6)
def twoheroes(): return D['two riders'] + X(at(star(8, 6, 2), 22, -40))
def gorgonhead(): return fit(F('gorgon'), 80, 80)
def stag(): return fit(F('stagreal'), 90, 96)

A = lambda name: fit(F(name), 96, 90)      # a real animal or bird as it stands
TABLE = {
'Makedonia': [
  ('horseman in a kausia', 'tetradrachms of Philip II', lambda: horseman(True)),
  ('eagle of Perseus', 'tetradrachms of Perseus', lambda: fit(F('eagleclosed'), 70, 90)),
  ('club of Herakles', 'bronzes of Philip V', lambda: at(club(), 0, 0, 1, 30)),
  ('prow of a warship', 'coins of Demetrios Poliorketes and Antigonos Gonatas', prow),
  ('lion of Amphipolis', 'the seated lion of the Amphipolis tomb', lambda: A('lionsit')),
  ('wave band', 'borders of the Pella mosaics', lambda: wavering2(18, 42, 7)),
  ('meander band', 'friezes of the Vergina tombs', lambda: keyring(16, 41, 7)),
  ('egg and dart', 'façade of the great tomb of Vergina', lambda: band(u_eggdart, 20)),
  ('bead and reel', 'mouldings of the palace of Aigai', lambda: band(u_bead, 20)),
  ('tendril band', 'stag-hunt mosaic of Pella', lambda: band(u_ivy, 14)),
  ('Argead star', 'gold larnax of Vergina', star16),
  ('larnax rosette', 'gold larnax of Vergina', rosette),
  ('larnax palmette', 'gold larnax of Vergina', palmette),
  ('shield crescent', 'Macedonian bronze shields', crescent),
  ('oak leaf', 'oak wreaths of Philip V and the Vergina gold wreath', oakleaf)],
'Epeiros': [
  ('thunderbolt of Zeus', 'silver of the Molossians, bronzes of Pyrrhos and the Epirote League: the thunderbolt of Zeus of Dodona', fulmen),
  ('Molossian hound', 'silver of the Molossians: the hound standing', lambda: fit(molossian(), 96, 86)),
  ('butting bull', 'didrachms of the Epirote League: the bull pushing', lambda: fit(F('bullbutting'), 98, 70)),
  ('elephant of Pyrrhos', 'Pyrrhos brought Indian elephants to Italy', lambda: A('elephantind')),
  ('sea-horse of Thetis', 'didrachms of Pyrrhos: Thetis on a sea-horse', lambda: fit(F('horseleap') & R(-60, -60, 4, 60), 50, 60, -20, -8) + scaly('2,-4 22,4 30,20 18,32 2,28', [16, 14, 11, 8, 5], 12, 0, 1) + leaf(4, 28, 200, 18, 8)),
  ('oak wreath band', 'oak wreath around the thunderbolt, eagle and bull of the Epirote coins', lambda: leaves(44, 18, 8, 3.4)),
  ('laurel band', 'laurel wreath around the tripod on the bronzes of the Epirote League', lambda: leaves(44, 18, 8, 3)),
  ('meander band', 'Greek vases and mosaics', lambda: keyring(16, 41, 7)),
  ('wave band', 'Greek vases and mosaics', lambda: wavering2(18, 42, 7)),
  ('dot band', 'beaded rims of Epirote coins', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('acorn', 'the oak of Dodona', acorn), ('dove of Dodona', 'the doves of the oracle, flying as on Greek vases', dove), ('oak leaf', 'the oak of Dodona', oakleaf),
  ('ear of corn', 'bronzes of Pyrrhos: an ear of corn', lambda: fit(wheatear(), 22, 48)), ('spearhead', 'bronzes of the Epirote League: a spearhead', spearhead)],
'Koinon Hellenon': [
  ('owl on an amphora', 'New Style tetradrachms of Athens', lambda: fit(F('owlathens'), 56, 50, 0, -24) + fit(F('amphora'), 30, 46, 0, 26)),
  ('Achaean monogram', 'AX on the coins of the Achaean League', monogram),
  ('Lakedaimonian lambda', 'the Λ on the shields of the Spartans', lambda_),
  ('rose of Rhodes', 'the rose on the coins of Rhodes', lambda: fit(F('roserhodes'), 90, 90)),
  ('olive branch', 'olive of Athena on Athenian coins', olives),
  ('meander band', 'Athenian vases', lambda: keyring(16, 41, 7)),
  ('egg and dart', 'Erechtheion mouldings', lambda: band(u_eggdart, 20)),
  ('olive wreath band', 'olive wreath around the New Style tetradrachms', lambda: leaves(44, 18, 8, 3)),
  ('anthemion band', 'Erechtheion frieze', lambda: band(u_palmette, 14)),
  ('dentil band', 'Ionic cornices', lambda: band(u_dentil, 30)),
  ('koppa', 'the letter of Corinth on its staters', koppa), ('crescent', 'the waning moon beside the owl of Athens', crescent), ('ivy leaf', 'Attic vases', ivyleaf),
  ('trident', 'symbol of Poseidon of the Isthmos on Corinthian staters', trident), ('dolphin', 'symbol on Corinthian staters', dolphin_)],
'Arche Seleukeia': [
  ('horned horse head', 'coins of Seleukos I', horned_horse),
  ('tripod of Apollo', 'Seleukid bronzes', tripod),
  ('bow and quiver', 'Seleukid bronzes of Apollo', bowquiver),
  ('elephant head', 'bronzes of Seleukos I', elephanthead),
  ('humped bull', 'bronzes of Seleukos I', zebu),
  ('meander band', 'Hellenistic Antioch mosaics', lambda: keyring(16, 41, 7)),
  ('wave band', 'Seleukid architecture', lambda: wavering2(18, 42, 7)),
  ('band of elephants', 'the war elephants of the Seleukids, on their coins', lambda: band(u_elephant, 14, 40, 11)),
  ('bead and reel', 'Ai Khanoum mouldings', lambda: band(u_bead, 20)),
  ('egg and dart', 'Ai Khanoum capitals', lambda: band(u_eggdart, 20)),
  ('small anchor', 'the anchor of Seleukos', lambda: fit(D['anchor'], 30, 40)), ('laurel sprig', 'Apollo of Daphne', sprig), ('star', 'Seleukid coins', star8),
  ('palmette', 'antefixes of Ai Khanoum', palmette), ('rosette', 'Seleukid coins', rosette)],
'Ptolemaioi': [
  ('eagle of Zeus', 'the eagle on the coins of all the Ptolemies', lambda: fit(F('eagleptolemy'), 84, 96, 0, 0, True)),
  ('double cornucopia', 'coins of Arsinoe II', lambda: fit(doublehorn(), 90, 96)),
  ('crown of Isis', 'Ptolemaic coins: the crown of Isis as a symbol', lambda: fit(isiscrown(), 70, 94)),
  ('head of Alexander', 'Ptolemaic bronzes: the head of Alexander', lambda: fit(F('alexander'), 90, 96)),
  ('Pharos', 'the lighthouse of Alexandria, built under Ptolemy I and II', lambda: fit(pharos(), 60, 96)),
  ('wave band', 'Alexandrian mosaics', lambda: wavering2(18, 42, 7)),
  ('bead and reel', 'Alexandrian architecture', lambda: band(u_bead, 20)),
  ('meander band', 'Hellenistic mosaics and vases', lambda: keyring(16, 41, 7)),
  ('ivy band', 'ivy of Dionysos, the god of the Ptolemies (Ptolemy IV marked his followers with the ivy leaf)', lambda: band(u_ivy, 14)),
  ('dot band', 'beaded rims of Ptolemaic coins', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('club', 'symbol before the eagle on Ptolemaic bronzes of Tyre', lambda: fit(club(), 22, 48)), ('small thunderbolt', 'the thunderbolt under the Ptolemaic eagle', thunderbolt), ('cornucopia', 'filleted cornucopia of the Ptolemaic bronzes', lambda: fit(cornucopia(), 30, 48)),
  ('ivy leaf', 'Dionysos and Ptolemy IV', ivyleaf), ('ear of corn', 'the grain of Ptolemaic Egypt, on the Ptolemaic shields of the mod', lambda: fit(wheatear(), 22, 48))],
'Arverni': [
  ('horse of the staters', 'gold staters of the Arverni', lambda: fit(F('horsewalk'), 90, 80)),
  ('laureate head', 'Arvernian staters after those of Philip II', lambda: fit(plain(F('wreathed')) - eyehole(-28, -18, 2), 90, 96)),
  ('carnyx', 'boar-headed war trumpet of the Gauls', carnyx),
  ('lyre', 'Arvernian staters', lyre),
  ('chariot wheel', 'Gaulish coins', lambda: wheel(0, 0, 40, 8, 5, 8)),
  ('S-scroll band', 'La Tène metalwork', lambda: band(u_sscroll, 16)),
  ('running spirals', 'La Tène metalwork', lambda: band(u_spiral, 14)),
  ('hatched triangles', 'Gaulish pottery', lambda: band(u_hatch, 22)),
  ('ring and dot band', 'Gaulish bronzes', lambda: band(u_ringdot, 22)),
  ('pellet band', 'beaded rims of Gaulish coins', lambda: band(u_pellet, 30)),
  ('three pellets', 'Gaulish coins', threedots), ('ring and dot', 'Gaulish bronzes', ringdot), ('triskele', 'Gaulish coins', triskele),
  ('comma leaf', 'La Tène art', comma), ('small wheel', 'Gaulish coins', wheel_)],
'Aedui': [
  ('head with a torc', 'Gaulish coins and statues', headtorc),
  ('horse and wheel', 'Aeduan coins', lambda: fit(F('horsewalk'), 90, 66, 0, -12) + wheel(0, 34, 10, 6, 2)),
  ('three-horned bull', 'bronze bulls from Autun', bull3horn),
  ('ram-headed serpent', 'Gaulish gods', ramserpent),
  ('stag of Cernunnos', 'Gaulish antlered god', stag),
  ('pellet band', 'Aeduan coins', lambda: band(u_pellet, 30)),
  ('S-scroll band', 'La Tène metalwork', lambda: band(u_sscroll, 16)),
  ('zigzag band', 'Gaulish pottery', lambda: band(u_zig, 18)),
  ('triangles band', 'Gaulish pottery', lambda: teeth(28, 49, 8) + ring(0, 0, 49.6, 1.2)),
  ('cable band', 'Gaulish torcs', lambda: braidring(16, 44, 3, 1.8)),
  ('small torc', 'Gaulish torcs', torc_), ('small wheel', 'Aeduan coins', lambda: wheel_(6)), ('crescent', 'Gaulish coins', crescent),
  ('spiral', 'La Tène art', spiral_), ('three pellets', 'Gaulish coins', threedots)],
'Pritanoi': [
  ('horse of Uffington', 'the chalk horse on the hill of Uffington', uffington),
  ('Snettisham torc', 'gold torc of Snettisham', bigtorc),
  ('Celtic boar', 'boar of a Celtic bronze, traced from the original', lambda: fit(F('celticboar'), 96, 96)),
  ('Desborough mirror', 'bronze mirror of Desborough', mirror),
  ('trumpet scroll band', 'British La Tène metalwork', lambda: band(u_trumpet, 14)),
  ('basketry band', 'hatching of the British mirrors', lambda: band(u_basket, 18)),
  ('running spirals', 'British La Tène metalwork', lambda: band(u_spiral, 14)),
  ('ring and dot band', 'British bronzes', lambda: band(u_ringdot, 22)),
  ('S-scroll band', 'British La Tène metalwork', lambda: band(u_sscroll, 16)),
  ('enamel roundel', 'red enamel studs of British shields', lambda: ring(0, 0, 18, 4) + R(-2, -16, 2, 16) + R(-16, -2, 16, 2)), ('trumpet comma', 'British metalwork', comma),
  ('lyre loops', 'British mirrors', lyreloops), ('small triskele', 'British metalwork', triskele), ('three rings', 'British metalwork', lambda: U(*[ring(x, y, 7, 2.4) for x, y in ((0, -9), (-8, 6), (8, 6))]))],
'Getai': [
  ('eye helmet', 'gold helmets of Coțofenești and Agighiol', eyehelmet),
  ('falx', 'curved blade of the Getai and Dacians', falx),
  ('eagle with a fish', 'Getic helmets: bird of prey with its catch', eaglefish),
  ('stag of Agighiol', 'silver of Agighiol', stag),
  ('wolf', 'the Dacian wolf of the draco', lambda: A('wolfreal')),
  ('running spirals', 'Getic silver', lambda: band(u_spiral, 14)),
  ('zigzag band', 'Getic pottery', lambda: band(u_zig, 18)),
  ('lozenge chain', 'Getic silver', lambda: band(u_lozenge, 18)),
  ('cable band', 'Getic silver', lambda: braidring(16, 44, 3, 1.8)),
  ('ring and dot band', 'Getic silver', lambda: band(u_ringdot, 22)),
  ('rosette', 'silver of Agighiol', rosette), ('eye', 'Getic helmets', eye_), ('spiral', 'Getic silver', spiral_),
  ('lozenge', 'Getic silver', lozenge), ('sun', 'Getic silver', sun)],
'Pontos': [
  ('Pegasos', 'tetradrachms of Mithridates VI', lambda: fit(pegasus(), 100, 90)),
  ('grazing stag', 'tetradrachms of Mithridates VI', lambda: fit(staggrazing(), 98, 90)),
  ('sword in its sheath', 'royal Pontic bronzes: Ares and the sword', sheathedsword),
  ('gorgoneion', 'bronzes of Amisos: the gorgon on the aegis', lambda: fit(F('gorgoneion'), 92, 92)),
  ('harpe of Perseus', 'bronzes of Amisos', harpe),
  ('ivy band', 'ivy wreath around the tetradrachms of Mithridates VI', lambda: band(u_ivy, 14)),
  ('bead band', 'beaded rims of Pontic coins', lambda: band(u_bead, 20)),
  ('egg and dart', 'Pontic architecture', lambda: band(u_eggdart, 20)),
  ('wave band', 'Pontic mosaics', lambda: wavering2(18, 42, 7)),
  ('star and crescent band', 'the royal star and crescent of the Pontic kings, repeated', lambda: band(u_starmoon, 14)),
  ('eight-ray star', 'Pontic royal star', star8), ('crescent', 'Pontic coins', crescent), ('ivy leaf', 'Dionysos on Pontic coins', ivyleaf),
  ('bunch of grapes', 'bronzes of Amisos', grapes), ('thyrsos', 'Pontic bronzes: panther and thyrsos', thyrsos)],
'Hayasdan': [
  ('lion of Urartu', 'Urartian bronzes', lambda: fit(lion(), 98, 74)),
  ('bull of Urartu', 'Urartian bronzes', lambda: A('bullwalk')),
  ('winged sun disc', 'Urartian and Achaemenid art', wingeddisc),
  ('sacred tree', 'Urartian bronzes', lambda: tree() + X(at(palmette(), 24, 30, .5))),
  ('Artaxiad eagle', 'coins of the Artaxiad kings', lambda: A('eagleclosed')),
  ('stepped merlons', 'Urartian fortresses', lambda: band(u_merlon, 18)),
  ('rosette band', 'Urartian bronzes', lambda: band(u_rosette, 20)),
  ('palmette band', 'Urartian bronzes', lambda: band(lambda u, h: u_palmette(u, h, False), 14)),
  ('cable band', 'Urartian bronzes', lambda: braidring(16, 44, 3, 1.8)),
  ('dot band', 'Armenian coins', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('pomegranate', 'Armenian art', pomegranate), ('eight-ray star', 'tiara of Tigranes', star8), ('rosette', 'Urartian art', rosette),
  ('crescent', 'Armenian coins', crescent), ('spiral', 'Urartian art', spiral_)],
'Swêboz': [
  ('war canoe', 'the Hjortspring boat', canoe),
  ('aurochs', 'Caesar: the Germans hunt the aurochs for its horns', lambda: A('bullwalk')),
  ('framea', 'Tacitus: the Germans\' short spear', framea),
  ('sun horse', 'the sun chariot of Trundholm', sunhorse),
  ('wolf', 'the wolf of the northern forests', lambda: A('wolfreal')),
  ('wolf teeth', 'Jastorf pottery', lambda: teeth(30, 49, 7) + teeth(30, 40.5, 6, False) + ring(0, 0, 49.6, 1) + ring(0, 0, 40, 1)),
  ('ring and dot band', 'Germanic bronzes', lambda: band(u_ringdot, 22)),
  ('zigzag band', 'Jastorf pottery', lambda: band(u_zig, 18)),
  ('hatched triangles', 'Jastorf pottery', lambda: band(u_hatch, 22)),
  ('sun wheel', 'Germanic bronzes', wheel_), ('ring and dot', 'Germanic bronzes', ringdot), ('crescent', 'Germanic bronzes', crescent),
  ('spiral', 'Germanic bronzes', spiral_), ('lozenge', 'Germanic pottery', lozenge)],
'Lusotannan': [
  ('verraco boar', 'stone boars of the Vettones', verraco),
  ('Gallaecian torc', 'gold torcs of the castros', castrotorc),
  ('horse of Lusitania', 'Lusitanian horses', lambda: A('horsereal')),
  ('falcata', 'curved sword of Iberia', falcata),
  ('rope band', 'rope mouldings of the castros', lambda: band(u_rope, 30)),
  ('S-scroll band', 'stones of the castros', lambda: band(u_sscroll, 16)),
  ('hatched triangles', 'castro pottery', lambda: band(u_hatch, 22)),
  ('ring and dot band', 'castro stones', lambda: band(u_ringdot, 22)),
  ('lozenge chain', 'castro stones', lambda: band(u_lozenge, 18)),
  ('small hexafoil', 'castro stones', hexafoil), ('triskele', 'castro stones', triskele), ('ring and dot', 'castro stones', ringdot),
  ('spiral', 'castro stones', spiral_), ('three dots', 'castro stones', threedots)],
'Carthage': [
  ('head of Tanit', 'Carthaginian coins: Tanit with a wreath of grain', lambda: fit(arethusa(), 90, 90)),
  ('sign of Tanit', 'Punic stelai', tanitsign),
  ('disc and crescent', 'Punic stelai', disccrescent),
  ('caduceus', 'Punic stelai', caduceus),
  ('Punic Pegasos', 'Carthaginian coins of the Second Punic War', lambda: fit(pegasus(), 100, 90)),
  ('palmette band', 'Punic stelai', lambda: band(lambda u, h: u_palmette(u, h, False), 14)),
  ('lotus and bud', 'Phoenician friezes', lambda: band(u_lotusbud, 12)),
  ('egg and dart', 'Punic architecture', lambda: band(u_eggdart, 20)),
  ('dot band', 'beaded rims of Punic coins', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('cable band', 'Punic stelai', lambda: braidring(16, 44, 3, 1.8)),
  ('small palm', 'Carthaginian coins', lambda: fit(palm(), 30, 40)), ('lotus flower', 'Punic stelai', lotus), ('rosette', 'Punic stelai', rosette),
  ('pomegranate', 'Punic stelai', pomegranate), ('star', 'Punic coins', star8)],
'Rome': [
  ('she-wolf', 'the she-wolf of Rome on its coins', lambda: A('wolfreal')),
  ('prow of the as', 'bronze asses: a ship\'s prow', prow),
  ('Dioskouroi on horseback', 'early denarii: the twins with stars', twoheroes),
  ('fasces', 'rods and axe of the magistrates', fasces),
  ('head of Janus', 'bronze asses: the two-faced Janus', lambda: fit(F('janus'), 90, 96)),
  ('laurel band', 'laurel wreaths on Roman coins', lambda: leaves(44, 18, 8, 3)),
  ('egg and dart', 'Roman temples', lambda: band(u_eggdart, 20)),
  ('bead and reel', 'Roman temples', lambda: band(u_bead, 20)),
  ('dentil band', 'Roman cornices', lambda: band(u_dentil, 30)),
  ('oak leaf', 'the civic crown of oak', oakleaf), ('rosette', 'Roman altars', rosette), ('small thunderbolt', 'Jupiter on Roman shields', thunderbolt),
  ('Dioskouroi star', 'stars over the twins on denarii', star8), ('ear of wheat', 'Roman coins', wheatear)],
'Baktria': [
  ('Zeus with a thunderbolt', 'coins of Diodotos: Zeus hurling the thunderbolt', zeusbolt),
  ('elephant scalp', 'coins of Demetrios I', elephanthead),
  ('humped bull', 'Indo-Greek coins', zebu),
  ('tripod of Apollodotos', 'coins of Apollodotos', tripod),
  ('Bactrian camel', 'the two-humped camel of Baktria', camel),
  ('meander band', 'Ai Khanoum', lambda: keyring(16, 41, 7)),
  ('bead band', 'beaded rims of Graeco-Bactrian coins', lambda: band(u_bead, 20)),
  ('laurel band', 'Graeco-Bactrian coins', lambda: leaves(44, 18, 8, 3)),
  ('lotus petal band', 'Gandharan art', lambda: band(u_tongue, 24)),
  ('dentil band', 'Ai Khanoum cornices', lambda: band(u_dentil, 30)),
  ('star', 'Graeco-Bactrian coins', star8), ('lotus flower', 'Indo-Greek coins', lotus), ('rosette', 'Ai Khanoum', rosette),
  ('small thunderbolt', 'Graeco-Bactrian coins', thunderbolt), ('crescent', 'Graeco-Bactrian coins', crescent)],
'Pahlava': [
  ('seated archer', 'Parthian drachms: the archer on his seat', lambda: fit(seated(), 80, 96)),
  ('Parthian eagle', 'Parthian coins', lambda: A('eagleclosed')),
  ('Arsacid tiara', 'tiara of Mithridates II', tiara),
  ('crescent and star of Arsakes', 'beside the king on Parthian coins', lambda: moon(0, 10, 30, 0, .5) + star(8, 14, 4, 0, 0, -24)),
  ('bow case', 'the Parthian horse archers', gorytos),
  ('stepped merlons', 'Parthian architecture', lambda: band(u_merlon, 18)),
  ('rosette band', 'Parthian stucco', lambda: band(u_rosette, 20)),
  ('bead band', 'beaded rims of Parthian coins', lambda: band(u_bead, 20)),
  ('lotus and bud', 'Parthian stucco', lambda: band(u_lotusbud, 12)),
  ('cable band', 'Parthian stucco', lambda: braidring(16, 44, 3, 1.8)),
  ('eight-ray star', 'Parthian coins', star8), ('crescent', 'Parthian coins', crescent), ('palmette', 'Parthian stucco', palmette),
  ('rosette', 'Parthian stucco', rosette), ('lozenge', 'Parthian stucco', lozenge)],
'Saba': [
  ('disc and crescent of Almaqah', 'Sabaean altars and stelai', disccrescent),
  ('incense altar', 'Sabaean incense burners', incense),
  ('owl of the Sabaean coins', 'Sabaean coins after the owls of Athens', lambda: A('owlfront')),
  ('bolt of Almaqah', 'sign of Almaqah on Sabaean inscriptions', lambda: poly('-6,-39 11,-39 4,-13 16,-15 5,7 14,5.4 -4,40 1,14 -9,16 -3,-5 -15,-3.6')),
  ('serpent of Wadd', 'snakes on South Arabian altars', lambda: fit(snake('-20,40 10,20 -10,0 10,-20 -4,-40', 8), 60, 96)),
  ('ibex frieze', 'rows of ibex on Sabaean temples', lambda: band(u_ibex, 16, 38, 11)),
  ('dentil band', 'false windows of Sabaean temples', lambda: band(u_dentil, 30)),
  ('stepped merlons', 'Sabaean altars', lambda: band(u_merlon, 18)),
  ('zigzag band', 'Sabaean bronzes', lambda: band(u_zig, 18)),
  ('lozenge chain', 'Sabaean stones', lambda: band(u_lozenge, 18)),
  ('star of Athtar', 'Sabaean stelai', star8), ('crescent', 'Sabaean stelai', crescent), ('lozenge', 'Sabaean stones', lozenge),
  ('rosette', 'Sabaean stones', rosette), ('three dots', 'Sabaean stones', threedots)],
'Saka Rauka': [
  ('golden stag', 'Saka gold', stag),
  ('snow leopard', 'Saka gold of Issyk', lambda: fit(leopard(), 100, 80)),
  ('ibex of the Saka', 'Saka gold of Issyk', lambda: A('ibexreal')),
  ('pointed cap', 'the Saka with pointed caps of Persepolis', pointedcap),
  ('akinakes', 'short sword of the Saka', akinakes),
  ('running spirals', 'Saka gold', lambda: band(u_spiral, 14)),
  ('triangles band', 'Saka gold', lambda: teeth(28, 49, 8) + ring(0, 0, 49.6, 1.2)),
  ('cable band', 'Saka gold', lambda: braidring(16, 44, 3, 1.8)),
  ('dot band', 'Saka gold', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('S-scroll band', 'Saka gold', lambda: band(u_sscroll, 16)),
  ('spiral', 'Saka gold', spiral_), ('ring and dot', 'Saka gold', ringdot), ('crescent', 'Saka gold', crescent),
  ('triangle', 'Saka gold', triangle_), ('trefoil', 'Saka gold', trefoil)],
'Sauromatae': [
  ('tamga of the kings', 'Sarmatian tamgas', tamga1),
  ('tree and stags', 'the gold diadem of Khokhlach', treestags),
  ('ring-pommel sword', 'Sarmatian swords', ringsword),
  ('horse of the steppe', 'Sarmatian horses', lambda: A('horsereal')),
  ('wolf', 'Sarmatian gold', lambda: A('wolfreal')),
  ('inlay cells', 'turquoise and garnet inlays of Sarmatian gold', lambda: band(u_cell, 20)),
  ('running spirals', 'Sarmatian gold', lambda: band(u_spiral, 14)),
  ('triangles band', 'Sarmatian gold', lambda: teeth(28, 49, 8) + ring(0, 0, 49.6, 1.2)),
  ('bead band', 'Sarmatian gold', lambda: band(u_bead, 20)),
  ('tamga band', 'Sarmatian tamgas', lambda: band(lambda u, h: fit(tamga2(), .8 * u, .9 * h, u / 2, h / 2), 18)),
  ('forked tamga', 'Sarmatian tamgas', tamga2), ('square tamga', 'Sarmatian tamgas', tamga3), ('heart cell', 'Sarmatian inlays', lambda: heart(0, 16, 34).edge(4)),
  ('drop', 'Sarmatian inlays', drop), ('ring and dot', 'Sarmatian gold', ringdot)],
'hellenic': [
  ('kithara', 'the lyre of Apollo', lambda: fit(F('kithara'), 76, 96)),
  ('trireme', 'Greek warship on black-figure vases', lambda: fit(F('trireme'), 96, 90)),
  ('caduceus of Hermes', 'Greek coins', lambda: fit(F('caduceus'), 50, 96)),
  ('Herakles knot', 'Hellenistic gold', lambda: fit(F('knot'), 96, 60)),
  ('kantharos', 'the cup of Dionysos', lambda: fit(F('kantharos'), 86, 92)),
  ('meander band', 'Greek vases', lambda: keyring(16, 41, 7)),
  ('wave band', 'Greek vases', lambda: wavering2(18, 42, 7)),
  ('egg and dart', 'Ionic mouldings', lambda: band(u_eggdart, 20)),
  ('anthemion band', 'Greek friezes', lambda: band(u_palmette, 14)),
  ('ivy band', 'Greek vases', lambda: band(u_ivy, 14)),
  ('palmette', 'Greek vases', palmette), ('ivy leaf', 'Greek vases', ivyleaf), ('scorpion', 'hoplite shield device on Greek vases', scorpion),
  ('star', 'hoplite shield device on Greek vases', star8), ('dolphin', 'Greek coins', dolphin_)],
'celtic': [
  ('triskelion', 'La Tène metalwork', lambda: fit(triskele(), 90, 90)),
  ('wheel of Taranis', 'Celtic wheel god', lambda: wheel(0, 0, 40, 6, 5, 8)),
  ('raven', 'Celtic coins and helmets', raven),
  ('boar carnyx', 'war trumpet of the Celts', carnyx),
  ('stag', 'Celtic antlered god', stag),
  ('S-scroll band', 'La Tène metalwork', lambda: band(u_sscroll, 16)),
  ('running spirals', 'La Tène metalwork', lambda: band(u_spiral, 14)),
  ('hatched triangles', 'Celtic pottery', lambda: band(u_hatch, 22)),
  ('pellet band', 'Celtic coins', lambda: band(u_pellet, 30)),
  ('trumpet scroll band', 'La Tène metalwork', lambda: band(u_trumpet, 14)),
  ('triskele', 'Celtic metalwork', triskele), ('comma leaf', 'La Tène art', comma), ('ring and dot', 'Celtic bronzes', ringdot),
  ('three pellets', 'Celtic coins', threedots), ('small torc', 'Celtic torcs', torc_)],
'thracian': [
  ('Thracian horseman', 'the riding hero of Thrace', lambda: horseman(False)),
  ('rhomphaia', 'long blade of the Thracians', rhomphaia),
  ('rhyton', 'gold rhyta of Panagyurishte', rhyton),
  ('Phrygian helmet', 'Thracian bronze helmets', phrygian),
  ('running spirals', 'Thracian silver', lambda: band(u_spiral, 14)),
  ('zigzag band', 'Thracian pottery', lambda: band(u_zig, 18)),
  ('palmette band', 'Thracian tombs', lambda: band(lambda u, h: u_palmette(u, h, False), 14)),
  ('lozenge chain', 'Thracian silver', lambda: band(u_lozenge, 18)),
  ('bead band', 'Thracian silver', lambda: band(u_bead, 20)),
  ('rosette', 'Thracian silver', rosette), ('palmette', 'Thracian silver', palmette), ('spiral', 'Thracian silver', spiral_),
  ('lozenge', 'Thracian silver', lozenge), ('crescent', 'Thracian silver', crescent)],
'eastern': [
  ('winged disc', 'Achaemenid reliefs', wingeddisc),
  ('double-bull capital', 'capitals of Persepolis', bullcapital),
  ('fire altar', 'Achaemenid tomb reliefs', firealtar),
  ('lion of Persepolis', 'reliefs of Persepolis', lambda: fit(lion(), 98, 74)),
  ('ibex', 'Achaemenid silver', lambda: A('ibexreal')),
  ('rosette band', 'Persepolis reliefs', lambda: band(u_rosette, 20)),
  ('stepped merlons', 'Persepolis', lambda: band(u_merlon, 18)),
  ('lotus and bud', 'Persepolis reliefs', lambda: band(u_lotusbud, 12)),
  ('bead band', 'Achaemenid gold', lambda: band(u_bead, 20)),
  ('cable band', 'Achaemenid gold', lambda: braidring(16, 44, 3, 1.8)),
  ('twelve-petal rosette', 'Persepolis', lambda: rosette(12)), ('lotus flower', 'Persepolis', lotus), ('palmette', 'Achaemenid art', palmette),
  ('eight-ray star', 'Achaemenid seals', star8), ('pomegranate', 'the spears of the Immortals', pomegranate)],
'germanic': [
  ('sacred white horse', 'Tacitus: white horses kept in the sacred groves', lambda: A('horsereal')),
  ('sacred oak', 'Tacitus: gods worshipped in groves', tree),
  ('boar of the Aestii', 'Tacitus: the Aestii wear boar figures', lambda: fit(boar(), 96, 70)),
  ('wagon of Nerthus', 'Tacitus: the goddess\' wagon', wagon),
  ('northern wolf', 'the wolf of the northern forests', lambda: A('wolfreal')),
  ('wolf teeth', 'Germanic pottery', lambda: teeth(30, 49, 7) + teeth(30, 40.5, 6, False) + ring(0, 0, 49.6, 1) + ring(0, 0, 40, 1)),
  ('ring and dot band', 'Germanic bronzes', lambda: band(u_ringdot, 22)),
  ('zigzag band', 'Germanic pottery', lambda: band(u_zig, 18)),
  ('cable band', 'Germanic bronzes', lambda: braidring(16, 44, 3, 1.8)),
  ('sun wheel', 'Germanic bronzes', wheel_), ('ring and dot', 'Germanic bronzes', ringdot), ('spiral', 'Germanic bronzes', spiral_),
  ('crescent', 'Germanic bronzes', crescent), ('lozenge', 'Germanic pottery', lozenge)],
'iberian': [
  ('falcata', 'curved sword of Iberia', falcata),
  ('Iberian horseman', 'Iberian denarii: the rider with a spear', lambda: horseman(False)),
  ('bull of Guisando', 'stone bulls of Guisando', lambda: plain(fit(F('bullwalk'), 96, 64), 2) + R(-44, 34, 44, 40)),
  ('wolf of Liria', 'painted vases of Liria', lambda: A('wolfreal')),
  ('soliferreum', 'all-iron javelin of Iberia', soliferreum),
  ('ring and dot band', 'Iberian pottery', lambda: band(u_ringdot, 22)),
  ('S-scroll band', 'Iberian pottery', lambda: band(u_sscroll, 16)),
  ('hatched triangles', 'Iberian pottery', lambda: band(u_hatch, 22)),
  ('wave band', 'painted vases of Liria', lambda: wavering2(18, 42, 7)),
  ('lozenge chain', 'Iberian pottery', lambda: band(u_lozenge, 18)),
  ('small hexafoil', 'Iberian pottery', hexafoil), ('spiral', 'Iberian pottery', spiral_), ('ivy leaf', 'painted vases of Liria', ivyleaf),
  ('concentric circles', 'Iberian pottery', target_), ('three dots', 'Iberian pottery', threedots)],
'carthaginian': [
  ('Phoenician warship', 'Punic and Phoenician coins', ship),
  ('tophet stele', 'stelai of the tophet of Carthage', stele),
  ('tuna of Gadir', 'coins of Gadir', twofish),
  ('striding lion', 'Punic coins', lambda: fit(lion(), 98, 74)),
  ('ram\'s head', 'Baal Hammon', ramhead),
  ('palmette band', 'Punic stelai', lambda: band(lambda u, h: u_palmette(u, h, False), 14)),
  ('lotus and bud', 'Phoenician friezes', lambda: band(u_lotusbud, 12)),
  ('egg and dart', 'Punic architecture', lambda: band(u_eggdart, 20)),
  ('cable band', 'Punic stelai', lambda: braidring(16, 44, 3, 1.8)),
  ('chevron band', 'Punic pottery', lambda: band(u_chevron, 26)),
  ('small sign of Tanit', 'Punic stelai', lambda: fit(tanitsign(), 30, 40)), ('small disc and crescent', 'Punic stelai', disccrescent), ('rosette', 'Punic stelai', rosette),
  ('palmette', 'Punic stelai', palmette), ('pomegranate', 'Punic stelai', pomegranate)],
'italic': [
  ('Negau helmet', 'Etruscan and Italic helmets', negau),
  ('Italian bull', 'coins of the Italian allies', lambda: fit(at(F('bullleap'), 0, 0, 1, -20), 100, 80)),
  ('woodpecker of the Picentes', 'the sacred woodpecker that led the Picentes', lambda: A('woodpecker')),
  ('ear of Metapontum', 'coins of Metapontum', lambda: fit(ear(11), 40, 96)),
  ('Taras on a dolphin', 'coins of Taras', taras),
  ('laurel band', 'Italic coins', lambda: leaves(44, 18, 8, 3)),
  ('wave band', 'Italic vases', lambda: wavering2(18, 42, 7)),
  ('egg and dart', 'Italic temples', lambda: band(u_eggdart, 20)),
  ('dentil band', 'Italic temples', lambda: band(u_dentil, 30)),
  ('rosette', 'Italic vases', rosette), ('ivy leaf', 'Italic vases', ivyleaf), ('star', 'Italic coins', star8),
  ('crescent', 'Italic coins', crescent), ('scallop shell', 'coins of Taras', shell)],
'steppe': [
  ('Scythian horseman', 'Scythian gold', lambda: horseman(False)),
  ('Kelermes panther', 'gold panther of Kelermes', lambda: fit(plain(F('leopardwalk'), .6) - eyehole(-41, -20, 1.4), 100, 70)),
  ('gorytos', 'Scythian bow case', gorytos),
  ('steppe cauldron', 'bronze cauldrons of the Scythians', cauldron),
  ('griffin head', 'Scythian and Saka gold', griffinhead),
  ('running spirals', 'Scythian gold', lambda: band(u_spiral, 14)),
  ('triangles band', 'Scythian gold', lambda: teeth(28, 49, 8) + ring(0, 0, 49.6, 1.2)),
  ('cable band', 'Scythian gold', lambda: braidring(16, 44, 3, 1.8)),
  ('dot band', 'Scythian gold', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('zigzag band', 'Scythian gold', lambda: band(u_zig, 18)),
  ('spiral', 'Scythian gold', spiral_), ('ring and dot', 'Scythian gold', ringdot), ('crescent', 'Scythian gold', crescent),
  ('trefoil', 'Scythian gold', trefoil), ('drop', 'Scythian inlays', drop)],
'arabian': [
  ('dromedary', 'the camel of the caravans', lambda: A('dromedary')),
  ('Nabataean eagle', 'tombs of Hegra', lambda: A('eagleclosed')),
  ('date palm', 'Arabian oases', lambda: fit(palm(), 80, 100)),
  ('incense burner', 'South Arabian incense burners', incense),
  ('eye idol', 'Nabataean standing stones with eyes', betyl),
  ('crow-step band', 'tomb façades of Hegra', lambda: band(u_crowstep, 20)),
  ('dentil band', 'South Arabian temples', lambda: band(u_dentil, 30)),
  ('zigzag band', 'South Arabian bronzes', lambda: band(u_zig, 18)),
  ('lozenge chain', 'South Arabian stones', lambda: band(u_lozenge, 18)),
  ('dot band', 'Arabian coins', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('crescent', 'South Arabian stelai', crescent), ('eight-ray star', 'South Arabian stelai', star8), ('lozenge', 'South Arabian stones', lozenge),
  ('rosette', 'Nabataean tombs', rosette), ('palm frond', 'Arabian oases', palmfrond)],
'african': [
  ('Numidian horse', 'coins of Massinissa', lambda: A('horseleap')),
  ('African elephant', 'coins of Mauretania', lambda: A('elephantafr')),
  ('Barbary lion', 'the lion of the Atlas', lambda: fit(lion(), 98, 74)),
  ('ostrich', 'North African rock pictures', lambda: A('ostrich')),
  ('Numidian javelins', 'the javelins of the Numidian riders', javelins),
  ('zigzag band', 'Libyan pottery', lambda: band(u_zig, 18)),
  ('triangles band', 'Libyan pottery', lambda: teeth(28, 49, 8) + ring(0, 0, 49.6, 1.2)),
  ('lozenge chain', 'Libyan pottery', lambda: band(u_lozenge, 18)),
  ('dot band', 'Numidian coins', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('chevron band', 'Libyan pottery', lambda: band(u_chevron, 26)),
  ('star', 'Numidian coins', star8), ('crescent', 'Numidian coins', crescent), ('disc and crescent', 'Numidian stelai', disccrescent),
  ('lozenge', 'Libyan pottery', lozenge), ('three dots', 'Libyan pottery', threedots)],
'indian': [
  ('humped bull', 'Mauryan and Indo-Greek coins', zebu),
  ('lion of Sarnath', 'Ashoka\'s lion capital', lambda: A('lionsit')),
  ('wheel of the law', 'Ashoka\'s pillars', chakra),
  ('peacock', 'the bird of the Maurya kings', lambda: A('peacock')),
  ('arched hill', 'punch-marked coins', arch),
  ('lotus petal band', 'Mauryan pillars', lambda: band(u_tongue, 24)),
  ('bead band', 'Mauryan pillars', lambda: band(u_bead, 20)),
  ('railing band', 'railings of the stupas', lambda: band(u_railing, 22)),
  ('rosette band', 'railings of Bharhut', lambda: band(u_rosette, 20)),
  ('zigzag band', 'punch-marked coins', lambda: band(u_zig, 18)),
  ('nandipada', 'punch-marked coins', nandipada), ('lotus flower', 'Indian art', lotus), ('sun with rays', 'punch-marked coins', sun),
  ('two fish', 'punch-marked coins', twofish), ('eight-ray star', 'punch-marked coins', star8)],
}
ROWS = ('theme', 'border', 'decoration')
M = {}
for home, items in TABLE.items():
    assert len(items) == 15, home
    for i, (name, note, draw) in enumerate(items): M[(home, ROWS[i // 5], name)] = (note, draw())
