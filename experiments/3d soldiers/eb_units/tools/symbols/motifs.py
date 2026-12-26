"""The researched symbols of each faction and culture for the unit maker: 5 main symbols, 5 borders and 5 small decorations each, drawn with pen.py and the bodies of creatures.py.

1. A border is a ring for the shield's edge: one unit (box u wide, h high, y outward) repeated and laid around the circle by band().
2. Objects and decorations are plain shapes; animals and birds come from figures.json (real animals) or creatures.py.
3. TABLE says for each faction and culture what it has and where each is attested; M[(home, row, name)] = (note, shape).
"""
import math
import numpy as np
from pen import *
from creatures import F, fit, over, plain, eyehole, lens, scales, lion, leopard, boar, horseman, pegasus, staggrazing, seated, helmetside, arethusa, eaglehead, rider, scaly, wingfor, celtic, eastern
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
def u_railing(u, h): return R(.1 * u, 0, .3 * u, h) + R(0, .15 * h, u, .3 * h) + R(0, .45 * h, u, .58 * h) + R(0, .75 * h, u, .88 * h)
def u_trumpet(u, h): return curl(f'0,{.2 * h} {.5 * u},{.35 * h}', .22 * h, -1, 1.1, .08 * h, .26 * h) + C(.9 * u, .7 * h, .1 * h)
def u_basket(u, h): return U(*[R(.06 * u, y, .44 * u, y + .1 * h) for y in (.15 * h, .45 * h, .75 * h)], *[R(x, .06 * h, x + .08 * u, .94 * h) for x in (.58 * u, .74 * u, .9 * u)])
def u_lion(u, h): return fit(lion(), .92 * u, .9 * h, u / 2, h / 2, True)
def u_stag(u, h): return fit(plain(F('staglie'), .4), .94 * u, .9 * h, u / 2, h / 2)
def u_rosette12(u, h): return at(rot(petal(0, 0, -90, .42 * h, .16 * h).edge(.07 * h), 12) + ring(0, 0, .14 * h, .06 * h), u / 2, h / 2)
def u_cypress(u, h): return S(f'{.5 * u},0* {.66 * u},{.3 * h} {.7 * u},{.7 * h} {.6 * u},{.88 * h} {.4 * u},{.88 * h} {.3 * u},{.7 * h} {.34 * u},{.3 * h}') + R(.46 * u, .86 * h, .54 * u, h) - L(f'{.5 * u},{.2 * h} {.5 * u},{.8 * h}', .06 * h)
def u_vine(u, h): return L(f'0,{.5 * h} {.25 * u},{.25 * h} {.5 * u},{.5 * h} {.75 * u},{.75 * h} {u},{.5 * h}', .09 * h) + at(vineleaf(), .25 * u, .62 * h, .016 * h, 180) + at(grapes(), .75 * u, .36 * h, .012 * h, 0)
def u_ibexhead(u, h):
    head = S(f'{.38 * u},{.34 * h} {.42 * u},{.9 * h} {.5 * u},{h} {.58 * u},{.9 * h} {.62 * u},{.34 * h}'); horn = L(f'{.42 * u},{.36 * h} {.24 * u},{.2 * h} {.1 * u},{.4 * h} {.14 * u},{.7 * h}', .1 * h, .05 * h)
    return head + horn + at(flip(horn), u) - C(.45 * u, .5 * h, .04 * h) - C(.55 * u, .5 * h, .04 * h)
def u_falsewindow(u, h): return R(.12 * u, .1 * h, .88 * u, .9 * h) - R(.28 * u, .26 * h, .72 * u, .74 * h) + R(.38 * u, .36 * h, .62 * u, .64 * h)
def u_arrow(u, h): return Z(f'{.05 * u},{.5 * h} {.7 * u},{.5 * h}', .1 * h) + poly(f'{.95 * u},{.5 * h} {.66 * u},{.26 * h} {.72 * u},{.5 * h} {.66 * u},{.74 * h}') + Z(f'{.05 * u},{.5 * h} {.18 * u},{.25 * h}', .07 * h) + Z(f'{.05 * u},{.5 * h} {.18 * u},{.75 * h}', .07 * h)
def u_heartcell(u, h): return at(heart(0, 0, .86 * h).edge(.08 * h), u / 2, .07 * h, 1, 180)
def u_leafdots(u, h): return at(leaf(0, 0, -60, .8 * h, .34 * h), .2 * u, .85 * h) + C(.72 * u, .5 * h, .1 * h) + C(.86 * u, .3 * h, .07 * h) + C(.86 * u, .7 * h, .07 * h)
def u_ibexrock(u, h): return fit(rockart(F('ibexreal'), 4.4), .8 * u, .92 * h, u / 2, h / 2, True)
def u_river(u, h): return U(*[L(f'0,{y} {.25 * u},{y - .14 * h} {.5 * u},{y} {.75 * u},{y + .14 * h} {u},{y}', .11 * h) for y in (.32 * h, .68 * h)])
def leaves(r, n, l, w): return laurels(r, n, l, w, 0, 0, 1)      # a closed wreath

# ---------------- SECTION: DECORATIONS -- small signs
def rosette(n=8): return rot(petal(0, -3, -90, 17, 8), n) + C(0, 0, 3.4)
def hexafoil(): return rot(lens(0, -10, 10, 4.6, 90), 6) + ring(0, 0, 21, 1.6)
def palmette():
    """Open fronds as on the Vergina larnax and Attic stelai: each a line from the heart, with the two volutes below."""
    tip = lambda a, l: (l * math.cos(math.radians(a - 90)), 10 + l * math.sin(math.radians(a - 90)))
    fronds = U(*[L(f'0,8 {tip(a * .8, l * .5)[0]:.1f},{tip(a * .8, l * .5)[1]:.1f} {tip(a, l)[0]:.1f},{tip(a, l)[1]:.1f}', 3, 1.4) for a, l in ((a, 28 * (1 - abs(a) / 220)) for a in (-75, -50, -25, 0, 25, 50, 75))])
    return fronds + curl('0,12 -8,14', 4, 1, 1.2, 2.2) + curl('0,12 8,14', 4, -1, 1.2, 2.2)
def lotus(): return leaf(0, 12, -90, 36, 12) + leaf(-2, 12, -122, 30, 9) + leaf(2, 12, -58, 30, 9) + leaf(-4, 12, -150, 22, 6) + leaf(4, 12, -30, 22, 6) + poly('-8,10 8,10 4,22 -4,22')
def ivyleaf(): return heart(0, 14, 30, 0) + L('0,14 2,22 6,26', 1.8, 1)
def oakleaf(): return S('0,-24* 4,-18 9,-16 6,-10 11,-6 7,0 12,5 6,9 8,14 2,16 0,24* -2,16 -8,14 -6,9 -12,5 -7,0 -11,-6 -6,-10 -9,-16 -4,-18') - L('0,-20 0,22', 1.1, .6)
def acorn(): return E(0, 4, 7, 10) + (E(0, -5, 9, 6) & R(-10, -14, 10, -3)) + L('0,-10 1,-15', 2)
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
def grapes(): return U(*[C(x * 5, y * 5 - 2, 2.8) for y, row in enumerate(((-1.5, -.5, .5, 1.5), (-1, 0, 1), (-1.5, -.5, .5, 1.5), (-1, 0, 1), (-.5, .5), (0,))) for x in row]) + heart(0, -10, 14, 220) + L('0,-8 0,-18', 1.6)
def shell(): return S('0,18* -20,-4 -14,-16 0,-20 14,-16 20,-4') - U(*[L(f'0,16 {16 * math.sin(math.radians(a))},{-18 * math.cos(math.radians(a))}', 1.2) for a in range(-60, 61, 20)]) + poly('-5,16 5,16 3,22 -3,22')
def nandipada(): return ring(0, 10, 8, 3.4) + Z('-10,-2 -10,-14', 3.4) + Z('10,-2 10,-14', 3.4) + Z('0,2 0,-18', 3.4) + L('-10,-2 -6,2 0,2 6,2 10,-2', 3.4)
def twofish(): return fit(F('tuna'), 40, 14, 0, -8) + fit(F('tuna'), 40, 14, 0, 8, True)
def tamga1(): return ring(0, 6, 8, 3) + L('-7,0 -12,-10 -6,-18', 3) + L('7,0 12,-10 6,-18', 3) + Z('0,14 0,24', 3)
def tamga2(): return Z('0,-22 0,22', 3.4) + L('0,-6 -10,-12 -14,-22', 3) + L('0,-6 10,-12 14,-22', 3) + Z('-8,22 8,22', 3)
def tamga3(): return Z('-12,-18 -12,10 12,10 12,-18', 3.4) + C(0, -6, 4) + Z('0,10 0,22', 3.4)
def drop(): return S('0,-20* 10,2 0,14 -10,2') - C(0, 3, 4)
def triangle_(): return poly('0,-20 18,14 -18,14') - poly('0,-8 8,8 -8,8')
def target_(): return target(0, 0, 20, 2.6)
def lyreloops(): return X(curl('0,16 6,4 10,-6', 6, 1, 1.2, 3))
def torc_(): return _torc(14, 4.4, 180)
def palmfrond(): return twig('0,24 0,4 0,-24', 7, 14, 3, 1.6, spread=55)
def dolphin_(): return fit(F('dolphin'), 50, 40)
def dove(): return fit(F('doveflying'), 50, 50)
def wheatear(): return ear(9)
def openrosette(n=8): return rot(petal(0, -3, -90, 17, 8).edge(1.6) + L('0,-5 0,-15', 1.2), n) + ring(0, 0, 3.6, 1.4)
def rosette12(): return rot(petal(0, -5, -90, 17, 6).edge(1.4), 12) + ring(0, 0, 5, 1.6) + C(0, 0, 2.2)
def lotusopen(): return leaf(0, 12, -90, 34, 11).edge(1.6) + leaf(-2, 12, -128, 26, 9).edge(1.6) + leaf(2, 12, -52, 26, 9).edge(1.6) + poly('-7,10 7,10 4,20 -4,20') + L('0,8 0,-14', 1.2)
def persianbow(): return L('-6,-34 4,-26 6,-14 2,-4 2,4 6,14 4,26 -6,34', 3, 1.6) + Z('-6,-34 -6,34', .9) + C(2, 0, 2.4)
def pomegranateopen(): return C(0, 6, 14) - ring(0, 6, 9, 1.2) - Z('0,-3 0,15', 1.2) + poly('-6,-6 -8,-16 -3,-12 0,-18 3,-12 8,-16 6,-6')
def pinecone(): return S('0,-22 9,-14 11,0 8,14 0,22 -8,14 -11,0 -9,-14') - scales(-12, -18, 12, 20, 6, 5, 2.6, 1.2) + R(-2, -28, 2, -22)
def situla(): return S('-10,-8* 10,-8* 8,14 4,20 -4,20 -8,14') + L('-10,-8 -10,-20 0,-26 10,-20 10,-8', 1.8) - Z('-9,-2 9,-2', 1.2) - Z('-8,6 8,6', 1.2)
def teishebafork(): return Z('0,24 0,-10', 3) + X(Z('0,-6 8,-12 6,-18 12,-26', 2.4)) + Z('0,-10 -2,-18 2,-22 0,-30', 2.4) + R(-5, 20, 5, 24)
def diadem(): return (E(0, -6, 18, 8) - E(0, -6, 15.4, 5.4)) + C(0, 2, 3) + X(L('1,3 6,12 4,24', 2.4, 1.2))
def vineleaf(): return S('0,18* -8,10 -18,10 -14,2 -22,-6 -12,-8 -10,-18 -2,-12 0,-24* 2,-12 10,-18 12,-8 22,-6 14,2 18,10 8,10') - L('0,16 0,-14', 1.1) - X(L('0,4 10,-4', 1)) + L('0,18 2,24', 1.6)
def arrow_(): return Z('0,26 0,-14', 2) + poly('0,-28 6,-12 0,-16 -6,-12') + X(Z('0,18 6,26', 1.6)) + X(Z('0,12 6,20', 1.6))
def crescentdisc(): return moon(0, 6, 16, 0, .52) + C(0, -2, 7)
def ibexhead(): return fit(u_ibexhead(30, 30), 40, 40)
def arrowhead3(): return S('0,-24* 7,-6 4,6 0,10 -4,6 -7,-6') - Z('0,-18 0,8', 1.2) + R(-1.6, 10, 1.6, 22)
def ramhorn(): return curl('-14,16 -12,0 -4,-10', 7, 1, 1.4, 4.4, 2.4)
def birdhead(): return fit(plain(eaglehead(), .8) - ring(-11, -26, 3, 1.2) - L('-22,-20 -14,-18 -8,-20', 1.2) - L('-4,-24 -2,-10 -6,4', 1.2), 40, 46)
def antlercurl(): return curl('-14,10 -4,8 2,-2', 6, -1, 1.25, 3.4, 2.4, 5, 1, 1.25)
def frankincense(): return S('0,-16* 9,0 6,12 -4,14 -9,4').edge(2) + L('-2,-6 2,4', 1.4)
def dates(): return L('0,-26 -2,-14 0,-6', 1.6) + U(*[E(x, y, 3, 4) for x, y in ((-6, -2), (0, 0), (6, -2), (-8, 6), (-2, 8), (4, 8), (9, 4), (-5, 14), (2, 16), (7, 12))])
def sixarmed(): return rot(Z('0,-5 0,-17', 2.6) + ring(0, -21, 4, 1.8), 6) + C(0, 0, 5)
def palmbranch(): return twig('0,26 1,6 0,-12 -2,-28', 8, 10, 2.4, 1.4, spread=50)

# ---------------- SECTION: OBJECTS -- tools, weapons, buildings and signs for the main symbols
def thunderbolt(): return E(0, 0, 9, 4) + X(poly('6,-3 18,-9 16,-2 30,-8 26,-1 44,0 26,2 30,8 16,3 18,9 6,3'))
def club(): return L('0,-44 -1,-10 0,20 1,44', 5, 11) + U(*[C(x, y, 2.4) for x, y in ((3, -20), (-4, -4), (5, 8), (-5, 22), (5, 34))]) + E(1, 44, 6, 4)
def prow(): return fit(F('prow'), 96, 90)
def ship(oars=True):
    hull = S('-50,-4* -30,0 20,0 36,-4 40,-10* 46,-12 44,-2 54,4* 40,6 -40,6 -50,-14*') + Z('42,5 58,6', 2.6) + R(-8, -40, -5, 0) + R(-30, -36, 18, -34)
    return hull + U(*[Z(f'{x},6 {x - 6},20', 1.3) for x in range(-34, 34, 6)]) if oars else hull
def tripod(): return (C(0, -14, 20) & R(-21, -14, 21, 8)) + X(ring(16, -24, 5, 2)) + X(L('-14,4 -20,30 -24,46', 3.4, 2.2)) + L('0,6 0,46', 3.4, 2.2) + R(-22, -16, 22, -12)
def monogram(): return Z('-20,-26 20,26', 6) + Z('20,-26 -20,26', 6) + Z('-10,13 10,13', 5) + U(*[Z(f'{x - 6},{y} {x + 6},{y}', 3) for x, y in ((-20, -26), (20, -26), (-20, 26), (20, 26))])      # X whose lower arms make an A, as on the league's coins
def horned_horse(): return fit(F('horsehead'), 70, 80, 0, 6) + L('-6,-30 -10,-40 -6,-50', 4, 1.2)
def bowquiver(): return L('-20,-44 -8,-20 -6,0 -8,20 -20,44', 2.6, 2.2) + Z('-20,-44 -20,44', 1) + S('6,-32* 18,-34* 20,40* 4,40*') + U(*[L(f'{x},-34 {x},-46', 1.4) for x in (9, 13, 17)])
def elephanthead(): return fit(F('elephantind') & poly('-60,-60 -10,-60 -12,-20 -18,0 -24,10 -40,40 -60,40'), 70, 90)
def cornucopia(): return L('-4,40 4,20 12,0 18,-18 20,-30', 3, 16) + U(*[C(x, y, 4.4) for x, y in ((14, -38), (22, -40), (27, -33), (18, -32))])
def doublehorn(): return X(cornucopia())
def isiscrown(): return L('-26,-2 -24,-20 -14,-34 -6,-36', 3.4, 1.4) + flip(L('-26,-2 -24,-20 -14,-34 -6,-36', 3.4, 1.4)) + C(0, -20, 12) + R(-30, -4, 30, 4)
def apis(): return fit(F('bullwalk'), 96, 64, 0, 10) + C(-32, -34, 7)
def lyre(): return L('-14,24 -20,6 -16,-14 -22,-30', 3.4, 2) + L('14,24 20,6 16,-14 22,-30', 3.4, 2) + R(-20, -26, 20, -23) + E(0, 26, 16, 7) + U(*[Z(f'{x},-24 {x},22', .9) for x in (-6, 0, 6)])
def kithara(): return S('-24,-34* -18,-34 -14,10 14,10 18,-34 24,-34* 22,28 -22,28') - S('-12,-26 12,-26 10,6 -10,6') + R(-24, -36, 24, -32) + U(*[Z(f'{x},-32 {x},12', .9) for x in (-6, -2, 2, 6)])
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
def harpe(): return Z('0,46 0,-34', 4) + L('0,-20 10,-26 14,-36 8,-44', 3.4, 1.4) + R(-6, 30, 6, 34) + E(0, 40, 4, 6)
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
def gorytos(): return S('-14,-30* 18,-40 24,-20 20,10 10,40* -10,40* -16,0') - ring(4, 0, 6, 1.6) + L('-24,-40 -16,-46 -6,-44', 2)
def pointedcap(): return S('-22,26* -18,0 -8,-26 6,-46* 4,-26 14,0 22,26*') + poly('6,22 24,22 26,42 12,38')
def akinakes(): return S('-3,-10 3,-10 2,30 0,44* -2,30') + heart(0, -8, 12, 180) + R(-2, -24, 2, -8) + R(-10, -30, 10, -24)
def treestags(): return Z('0,40 0,-10', 4) + C(0, -24, 16) + U(*[C(x, y, 7) for x, y in ((-12, -14), (12, -14), (0, -40))]) + fit(F('stagreal'), 34, 40, -30, 20, True) + fit(F('stagreal'), 34, 40, 30, 20)
def ringsword(): return S('-3,-24 3,-24 2,40 0,48* -2,40') + R(-8, -26, 8, -22) + R(-2, -40, 2, -26) + ring(0, -46, 6, 2.4)
def knot(): return L('-30,-6 -14,-14 2,-8 8,0 2,8 -14,14 -30,6', 4) + flip(L('-30,-6 -14,-14 2,-8 8,0 2,8 -14,14 -30,6', 4)) - R(-1, 4, 1, 12)
def kantharos(): return S('-22,-20* 22,-20* 18,0 6,6 2,20 10,26* -10,26* -2,20 -6,6 -18,0') + X(L('22,-18 30,-28 26,-36 20,-30', 3)) + R(-24, -22, 24, -19)
def raven(): return fit(F('raven'), 90, 96)
def rhomphaia(): return L('0,-44 2,-10 6,20', 3.4, 6) + R(-2, 20, 10, 24) + Z('6,24 8,46', 3)
def rhyton(): return S('8,-44* 30,-40* 26,-20 16,0 2,14 -10,20* -14,10 0,-2 10,-20') + fit(F('ramreal') & poly('-60,-60 -8,-60 -8,-20 -14,10 -30,40 -60,40'), 40, 44, -22, 24)
def phrygian(): return S('-26,20* -26,-4 -18,-24 -4,-36 14,-40 28,-34 22,-28 14,-24 26,-4 26,20*') + poly('8,16 26,16 26,40 12,36')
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
def sacredtree():
    """The Urartian sacred tree, as on the bronze helmets and belts: a bound trunk with pairs of volutes stacked up it, a palmette fan rising out of each pair, a larger fan on top."""
    trunk = R(-2.4, -14, 2.4, 40) + R(-10, 38, 10, 42)
    def fan(y, l, n): return U(*[L(f'0,{y} {l * math.sin(math.radians(a)):.1f},{y - l * math.cos(math.radians(a)):.1f}', 2, .9) for a in np.linspace(-62, 62, n)])
    def node(y, k): return X(curl(f'1,{y} {9 * k},{y - 2} {14 * k},{y - 7 * k}', 4.4 * k, 1, 1.3, 2.4, 1.8)) + R(-5, y - 1.2, 5, y + 1.2) + fan(y - 3, 13 * k, 5)
    return trunk + node(30, 1.15) + node(10, 1.05) + node(-10, .95) + fan(-14, 26, 9) + E(0, -14, 4, 2.4)
def lionpersepolis():
    """The lion of the Persepolis reliefs: the mane in rows of flame-shaped locks, the eye and mouth, the line of the shoulder and haunch."""
    g = F('lionwalk'); mane = (g.fat(-2) & S('-24,-38 -14,-30 -16,-12 -20,2 -26,10 -44,8 -52,-20 -40,-38')) - E(-41, -20, 9, 9)
    locks = scales(-56, -42, -8, 14, 5, 4.6, 2.3, 1.2)
    return g - (locks & mane) - eyehole(-42, -24, 1.4, 12) - L('-50,-14 -46,-13.4 -43,-12', 1.2, .7) - L('-16,-30 -14,-16 -18,-2 -24,8', 1.4, .9) - L('16,-14 10,-4 12,10', 1.4, .8) - L('20,-18 26,-12 34,-12', 1, .6)
def wingedibex():
    """The winged ibex of the Achaemenid silver amphora handles: the wing rising from the shoulder and curling forward, ringed horns, the eye."""
    g = F('ibexreal'); w = wingfor(.58, -6, -12, -30)
    return over(w, g - eyehole(-22, -24, 1.4, 20) - L('-10,-14 -6,0 -10,12', 1.4, .8), 1.4)
def urartubull():
    """The bull of the Urartian bronzes: the eye, a row of curls down the neck, the folds of the dewlap and the lines of shoulder and haunch, as on the Near Eastern reliefs."""
    g = F('bullwalk'); curls = U(*[spiral(x, y, 2, 1.3, 0, 1, 1) for x, y in ((-36, -16), (-31, -13), (-27, -9), (-34, -10), (-29, -5))])
    return g - eyehole(-47, -14, 1.5, 0) - (curls & g.fat(-1.5)) - L('-36,-2 -34,6 -28,12', 1.2, .7) - L('-20,-16 -24,-4 -22,8', 1.4, .8) - L('30,-14 24,-2 28,10', 1.4, .8)
def elephantcoin():
    """The elephant of the square coins of Apollodotos: walking, its tusk and the folds of the trunk, the ear and the eye."""
    g = over(L('-34,-4 -40,4 -47,4', 3.6, 1.4), F('elephantind'), 1)
    return g - eyehole(-42, -16, 1.4, 0) - L('-28,-30 -16,-30 -12,-16 -16,-6 -26,-8', 1.4, .8) - U(*[L(f'{-46 + i},{y} {-40 + i},{y}', 1, .6) for i, y in ((0, 0), (0, 6), (-1, 12), (-1, 18))])
def dioskouroicaps():
    """The caps of the Dioskouroi on the coins of Eukratides: two egg-shaped felt caps, each with its rolled brim."""
    cap = S('-10,14* -11,0 -8,-12 0,-20 8,-12 11,0 10,14*') + R(-13, 12, 13, 18) - Z('-12,15 12,15', 1)
    return at(cap, -16, 4) + at(cap, 16, 4)
def horseeuthydemos():
    """The prancing horse of the bronzes of Euthydemos: a plain body with the eye and the line of mane and shoulder."""
    return plain(F('horseleap'), .8) - eyehole(-28, -40, 1.4, 20) - L('-20,-46 -10,-36 -8,-22', 1.4, .8) - L('-10,-16 -14,-6 -12,4', 1.3, .8)
def parthianeagle():
    """The eagle of the Parthian bronzes and drachms: a plain coin silhouette, the eye, the edge of the wing and its long feathers, the diadem in its beak."""
    g = plain(F('eagleclosed'), .8); wing = L('-30,-24 -22,-10 -6,8 14,24 30,36', 1.4, .8) + U(*[L(f'{x},{y} {x + 14},{y + 12}', 1.1, .6) for x, y in ((-12, 4), (-4, 10), (4, 16), (12, 22))])
    diadem = (E(-43, -37, 5, 3) - E(-43, -37, 3.4, 1.6)) + L('-45,-35 -48,-27 -46,-20', 1.5, .8)
    return g - eyehole(-34, -44, 1.4, 0) - wing + diadem
def cataphract():
    """The armoured rider scratched on a wall of Dura-Europos: horse and rider covered in scale armour, the long lance held forward."""
    h = F('horserun'); hs = h - (scales(-40, -24, 34, 20, 4, 3.6, 1.7, .9) & h.fat(-1.6) & R(-24, -24, 30, 6))
    r = rider(True); return over(r - (scales(-8, -32, 10, 0, 3, 3, 1.3, .7) & r.fat(-1.2) & R(-6, -30, 8, -8)), hs, 1.2)
def nisarhyton():
    """An ivory drinking horn of the Parthian kings from Nisa: the curved horn with bands of figures and the forepart of a horse at its tip."""
    horn = S('10,-44* 34,-42* 30,-22 22,-4 8,10 -4,16* -8,6 4,-4 12,-22') - U(*[L(f'{a},{b} {c},{d}', 1.2) for a, b, c, d in ((12, -40, 33, -38), (12, -30, 31, -27), (9, -18, 27, -12))])
    front = fit(F('horseleap') & poly('-60,-60 0,-60 0,20 -60,20'), 40, 44, -22, 20)
    return over(front, horn, 1.2)
def parthianarcher():
    """Arsakes on the Parthian drachms: in riding dress and the soft cap, seated on the navel stone, the bow held out before him."""
    head = S('-6,-30 -2,-32.6 3,-31 5,-27 4,-22 1,-19.6* -3,-20* -4,-22.6 -6.6,-23* -5.6,-26') - lens(-2.8, -26.4, 1.1, .6)
    cap = S('-7,-27 -6.4,-33 -2,-37 4,-36 7,-32 7,-26 9,-20 8,-15* 4,-15 4,-22 1,-24 -3,-30')
    torso = S('-2,-19* 4,-19 9,-15 11,-6 12,4 9,8 2,8 1,0 -2,-8 -4,-14') - L('-3,-4 11,-2', 1)
    leg = brush(spline('8,5 -4,3 -12,4'), 9, [8, 6]) + brush(spline('-12,4 -11.4,14 -13,26'), 6.4, [6, 4.4]) + S('-15,24.6* -11,24.6* -10.6,28.6* -20,28.6*')
    arm = brush(spline('2,-16 -6,-14 -14,-14'), 4.6, [4, 3]) + C(-15, -14, 1.9)
    bow = L('-19,-34 -15,-26 -17,-20 -16,-14 -17,-8 -15,-2 -19,6', 1.8, 1.4) + Z('-19,-34 -19,6', .6)
    stone = S('2,28.6* 4,18 9,10 15,8 20,14 23,28.6*') - L('6,24 12,12 18,12', .9) - L('9,28 15,14 21,20', .9)
    g = over(cap, over(torso, head, .7), .7); g = over(leg, over(g, stone, 1), 1); return over(arm, over(bow, g, .8), .9)
def bullheadsaba():
    """The bull's head of the Sabaean stelae of Almaqah: seen from the front, long and flat, horns curving up, ears out to the sides, round eyes."""
    face = S('-12,-16 -14,-4 -11,14 -8,30 0,36 8,30 11,14 14,-4 12,-16 0,-20')
    horns = X(L('8,-16 20,-22 28,-34 26,-46', 4.6, 2)); ears = X(S('12,-8* 26,-12 30,-6 24,-2 13,0*'))
    return face + horns + ears - X(ring(6, -4, 3.4, 1.3)) - X(C(4, 28, 2)) - L('-6,-14 0,-16 6,-14', 1.2) - L('0,6 0,22', 1.2)
def stepped(w, h, n):
    """A stepped merlon: n steps up to the middle and down again."""
    u, v = w / (2 * n + 1), h / n; p = [(0, 0)] + [q for i in range(n) for q in ((i * u, -i * v - v), ((i + 1) * u, -i * v - v))]
    p = p + [(w - x, y) for x, y in reversed(p)]; return poly(' '.join(f'{x:.2f},{y:.2f}' for x, y in p))
def almaqahbolt():
    """The sign of Almaqah: a curved, sickle-like weapon among bundles of lightning."""
    blade = (C(10, -14, 22) - C(16, -18, 19)) & poly('-14,-14 -14,-40 40,-40 40,-20 10,-14'); sickle = blade + R(-13, -16, -8, 40)
    bolt = lambda: Z('0,0 4,8 -2,12 4,22', 2.2) + poly('4,21 -1,30 8,24')
    return sickle + at(bolt(), -30, -26) + at(bolt(), -30, 6) + at(bolt(), 8, -2) + at(bolt(), 8, 20)
def kelermes():
    """The gold panther of Kelermes: a plain crouching body, ring eye and ear, the paws and the tip of the tail each rolled into a ring, as on the original."""
    g = plain(F('leopardwalk'), .6) - ring(-41, -20, 3, 1.3) - ring(-37, -25, 2.4, 1)
    return g + U(*[ring(x, y, 3.6, 1.7) for x, y in ((-37, 24), (-4, 24), (18, 23), (29, 23), (49, 13))])
def sakaibex():
    """The ibex of the Saka gold: a plain body, the horns in rings, a spiral at shoulder and haunch as in the steppe animal style."""
    return celtic(F('ibexreal'), (-22, -24), (-12, -8), (24, -6))
def rockart(g, step=3.4):
    """The pecked rock art of Arabia: the body cut out of the rock and pocked all over with small hollows."""
    g = plain(g, .8); rng = np.random.default_rng(7); x0, y0, x1, y1 = g.g.bounds
    holes = U(*[C(x + rng.uniform(-1, 1), y + rng.uniform(-1, 1), rng.uniform(.45, .8)) for x in np.arange(x0, x1, step) for y in np.arange(y0, y1, step)])
    return g - (holes & g.fat(-1.8))
def nabataeantomb():
    """A rock tomb of Hegra: a smooth façade, a door under a lintel, a cornice, and above it a stepped merlon at each end."""
    face = R(-24, -12, 24, 40) - R(-7, 14, 7, 40) + R(-10, 10, 10, 13) - Z('-24,-6 24,-6', 1.6) - Z('-24,0 24,0', 1.4)
    return face + at(stepped(16, 20, 4), -24, -12) + at(stepped(16, 20, 4), 8, -12)
def treeinrailing():
    """The tree in a railing of the punch-marked coins: a branching tree standing in a square fence of posts and rails."""
    tree = Z('0,10 0,-30', 3) + U(*[L(f'0,{y} {s * 10},{y - 8} {s * 14},{y - 16}', 2.4, 1.4) for y in (-2, -12, -22) for s in (-1, 1)]) + U(*[C(s * 14, y - 18, 3.4) for y in (-2, -12, -22) for s in (-1, 1)]) + C(0, -34, 4)
    rail = R(-20, 10, 20, 40) - R(-17, 14, 17, 37) + U(*[R(x, 10, x + 3, 40) for x in (-9, -1.5, 6)]) + R(-20, 22, 20, 25)
    return tree + rail
def peacockcoin():
    """The peacock of the punch-marked coins: a plain body with the eye, the crest and eye-spots on its train."""
    g = plain(F('peacock'), .6) + U(*[L(f'{-48 + i * 1.8},-36 {-50 + i * 3},-42', .9) for i in range(3)]) + U(*[C(-50 + i * 3, -42.5, 1) for i in range(3)])
    return g - eyehole(-44, -29, 1.1, 0) - U(*[ring(x, y, 2.4, 1) for x, y in ((14, 24), (24, 22), (34, 22), (20, 30), (30, 30), (40, 28))])
def horseparthian():
    """The horse of the Parthian bronzes: a plain body as in Parthian relief, the eye, the bridle."""
    return eastern(F('horsewalk'), (-37, -35)) - L('-46,-28 -40,-29 -33,-33 -26,-40', 1.4) - L('-40,-29 -38,-22', 1.2)
def firealtar():
    """The fire altar of the royal tombs of Naqsh-e Rustam: three steps below, a plain shaft, three steps above upside down, and the flames."""
    steps = U(R(-12, 26, 12, 31), R(-17, 31, 17, 36), R(-22, 36, 22, 41)); top = U(R(-12, -10, 12, -5), R(-17, -15, 17, -10), R(-22, -20, 22, -15))
    shaft = poly('-8,-5 8,-5 9,26 -9,26') - poly('-4,0 4,0 4.6,21 -4.6,21').edge(1.1)
    flames = L('0,-20 -3,-30 2,-41 -1,-54', 10, 1) + L('-7,-20 -11,-28 -9,-37 -13,-46', 7, 1) + L('7,-20 11,-28 9,-37 13,-46', 7, 1)
    return steps + top + shaft + flames
def incense():
    """A Sabaean incense altar: a stepped foot, a square body with a recessed panel, a cornice of false windows and a crown of stepped merlons."""
    foot = R(-24, 30, 24, 36) + R(-20, 24, 20, 30); body = R(-20, 2, 20, 24) - R(-14, 6, 14, 20).edge(1.4)
    cornice = R(-24, -6, 24, 2) - U(*[R(x, -4, x + 3, 0) for x in range(-21, 22, 6)])
    return foot + body + cornice + U(*[at(stepped(12, 9, 3), x, -6) for x in (-24, -6, 12)])
def zebu():
    """The humped bull of the coins of Apollodotos: the hump a half ball above the shoulders, the dewlap under the neck, the eye."""
    g = F('bullwalk') + (E(-20, -17, 9, 8) & R(-30, -30, -10, -16)) + S('-42,-6* -38,2 -32,7 -26,6 -24,0*')
    return g - eyehole(-47, -14, 1.5, 0) - L('-20,-12 -24,-2 -22,8', 1.3, .8) - L('30,-14 24,-2 28,10', 1.3, .8)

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
  ('oak of Dodona', 'oracle of Zeus at Dodona, doves in the sacred oak', lambda: tree() + fit(F('doveflying'), 16, 16, -16, -40) + fit(F('doveflying'), 16, 16, 18, -42, True)),
  ('elephant of Pyrrhos', 'Pyrrhos brought Indian elephants to Italy', lambda: A('elephantind')),
  ('eagle on a thunderbolt', 'coins of the Epirote League', lambda: fit(F('eagleclosed'), 60, 70, 0, -14) + fit(thunderbolt(), 80, 22, 0, 34)),
  ('sea-horse of Thetis', 'didrachms of Pyrrhos: Thetis on a sea-horse', lambda: fit(F('horseleap') & R(-60, -60, 4, 60), 50, 60, -20, -8) + scaly('2,-4 22,4 30,20 18,32 2,28', [16, 14, 11, 8, 5], 12, 0, 1) + leaf(4, 28, 200, 18, 8)),
  ('cauldron of Dodona', 'bronze tripods of the sanctuary of Dodona', tripod),
  ('oak wreath band', 'oak wreath around the Epirote League coins', lambda: leaves(44, 18, 8, 3.4)),
  ('meander band', 'Epirote pottery', lambda: keyring(16, 41, 7)),
  ('wave band', 'theatre of Dodona mouldings', lambda: wavering2(18, 42, 7)),
  ('tongue band', 'mouldings of Dodona', lambda: band(u_tongue, 24)),
  ('dot band', 'beaded rims of Epirote coins', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('acorn', 'oak of Dodona', acorn), ('dove of Dodona', 'the doves of the oracle', dove), ('small thunderbolt', 'Zeus of Dodona', thunderbolt),
  ('oak leaf', 'oak of Dodona', oakleaf), ('eight-ray star', 'Epirote coins', star8)],
'Koinon Hellenon': [
  ('owl on an amphora', 'New Style tetradrachms of Athens', lambda: fit(F('owlathens'), 56, 50, 0, -24) + fit(F('amphora'), 30, 46, 0, 26)),
  ('Achaean monogram', 'AX on the coins of the Achaean League', monogram),
  ('Corinthian helmet', 'coins of Corinth: Athena in a Corinthian helmet', lambda: fit(helmetside(), 90, 90)),
  ('olive branch', 'olive of Athena on Athenian coins', olives),
  ('meander band', 'Athenian vases', lambda: keyring(16, 41, 7)),
  ('egg and dart', 'Erechtheion mouldings', lambda: band(u_eggdart, 20)),
  ('olive wreath band', 'olive wreath around the New Style tetradrachms', lambda: leaves(44, 18, 8, 3)),
  ('anthemion band', 'Erechtheion frieze', lambda: band(u_palmette, 14)),
  ('dentil band', 'Ionic cornices', lambda: band(u_dentil, 30)),
  ('palmette', 'Attic grave stelai', palmette), ('eight-petal rosette', 'Attic vases', rosette), ('ivy leaf', 'Attic vases', ivyleaf),
  ('star', 'Spartan and Achaean shields', star8), ('olive spray', 'Athenian coins', sprig)],
'Arche Seleukeia': [
  ('horned horse head', 'coins of Seleukos I', horned_horse),
  ('tripod of Apollo', 'Seleukid bronzes', tripod),
  ('bow and quiver', 'Seleukid bronzes of Apollo', bowquiver),
  ('elephant head', 'bronzes of Seleukos I', elephanthead),
  ('humped bull', 'bronzes of Seleukos I', zebu),
  ('meander band', 'Hellenistic Antioch mosaics', lambda: keyring(16, 41, 7)),
  ('wave band', 'Seleukid architecture', lambda: wavering2(18, 42, 7)),
  ('laurel band', 'laurel wreath of Apollo on Seleukid coins', lambda: leaves(44, 18, 8, 3)),
  ('bead and reel', 'Ai Khanoum mouldings', lambda: band(u_bead, 20)),
  ('egg and dart', 'Ai Khanoum capitals', lambda: band(u_eggdart, 20)),
  ('small anchor', 'the anchor of Seleukos', lambda: fit(D['anchor'], 30, 40)), ('laurel sprig', 'Apollo of Daphne', sprig), ('star', 'Seleukid coins', star8),
  ('palmette', 'Ai Khanoum antefixes', palmette), ('rosette', 'Seleukid coins', rosette)],
'Ptolemaioi': [
  ('double cornucopia', 'coins of Arsinoe II', doublehorn),
  ('crown of Isis', 'Ptolemaic coins and temples', isiscrown),
  ('Apis bull', 'the bull of Memphis with the sun disc', apis),
  ('wave band', 'Alexandrian mosaics', lambda: wavering2(18, 42, 7)),
  ('bead and reel', 'Alexandrian architecture', lambda: band(u_bead, 20)),
  ('chevron band', 'Egyptian painted borders', lambda: band(u_chevron, 26)),
  ('dot band', 'beaded rims of Ptolemaic coins', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('star', 'Ptolemaic coins', star8)],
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
  ('bow case', 'bronzes of Amisos', gorytos),
  ('aegis', 'bronzes of Amisos: the gorgon on the aegis', aegis),
  ('harpe of Perseus', 'bronzes of Amisos', harpe),
  ('ivy band', 'ivy wreath around the tetradrachms of Mithridates VI', lambda: band(u_ivy, 14)),
  ('bead band', 'beaded rims of Pontic coins', lambda: band(u_bead, 20)),
  ('egg and dart', 'Pontic architecture', lambda: band(u_eggdart, 20)),
  ('wave band', 'Pontic mosaics', lambda: wavering2(18, 42, 7)),
  ('eight-ray star', 'Pontic royal star', star8), ('crescent', 'Pontic coins', crescent), ('ivy leaf', 'Dionysos on Pontic coins', ivyleaf),
  ('bunch of grapes', 'bronzes of Amisos', grapes), ('rosette', 'Pontic coins', rosette)],
'Hayasdan': [
  ('lion of Urartu', 'Urartian bronzes', lambda: fit(lion(), 98, 74)),
  ('bull of Urartu', 'bronze bulls of the Urartian belts and cauldrons', lambda: fit(urartubull(), 96, 90)),
  ('winged sun disc', 'the winged disc of Urartian seals and bronzes, taken over from Assyria', lambda: A('wingeddiscassyrian')),
  ('sacred tree', 'Urartian bronze helmets and belts', lambda: fit(sacredtree(), 90, 96)),
  ('Artaxiad eagle', 'coins of the Artaxiad kings', lambda: A('eagleartaxiad')),
  ('stepped merlons', 'bronze model of a fortress from Toprakkale', lambda: band(u_merlon, 18)),
  ('lion frieze', 'rows of lions on the bronze shields of Argishti I and Sarduri II from Karmir Blur', lambda: band(u_lion, 12, 38, 11)),
  ('rosette band', 'Urartian bronze belts', lambda: band(u_rosette, 20)),
  ('cable band', 'Urartian bronze belts', lambda: braidring(16, 44, 3, 1.8)),
  ('dot band', 'dotted border of the Artaxiad coins', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('eight-ray star', 'tiara of Tigranes the Great', star8), ('rosette', 'Urartian bronze belts', openrosette), ('pine cone', 'the cone held by the winged spirits of the Urartian bronzes', pinecone),
  ('bucket', 'the bucket held by the winged spirits of the Urartian bronzes', situla), ('lightning fork', 'the lightning of Teisheba, storm god of Urartu', teishebafork)],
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
  ('Zeus with a thunderbolt', 'coins of Diodotos: Zeus striding and hurling the thunderbolt', lambda: A('zeusstriding')),
  ('elephant', 'square coins of Apollodotos I', lambda: fit(elephantcoin(), 96, 86)),
  ('humped bull', 'square coins of Apollodotos I', lambda: fit(zebu(), 96, 70)),
  ('caps of the Dioskouroi', 'coins of Eukratides I', lambda: fit(dioskouroicaps(), 90, 60)),
  ('prancing horse', 'bronzes of Euthydemos I', lambda: fit(horseeuthydemos(), 90, 96)),
  ('meander band', 'Ai Khanoum', lambda: keyring(16, 41, 7)),
  ('bead and reel', 'mouldings of Ai Khanoum', lambda: band(u_bead, 20)),
  ('egg and dart', 'Ionic capitals of Ai Khanoum', lambda: band(u_eggdart, 20)),
  ('tongue band', 'mouldings of Ai Khanoum', lambda: band(u_tongue, 24)),
  ('dentil band', 'cornices of Ai Khanoum', lambda: band(u_dentil, 30)),
  ('star', 'stars over the caps of the Dioskouroi on the coins of Eukratides I', star8), ('lotus flower', 'Indo-Greek coins', lotusopen), ('palm branch', 'palms beside the caps of the Dioskouroi on the coins of Eukratides I', palmbranch),
  ('small thunderbolt', 'coins of Diodotos', thunderbolt), ('arrow', 'the arrow of Apollo on the coins of Apollodotos I', arrow_)],
'Pahlava': [
  ('seated archer', 'Parthian drachms: Arsakes in riding dress on the navel stone, holding out his bow', lambda: fit(parthianarcher(), 80, 96)),
  ('Parthian eagle', 'the eagle of the Parthian bronzes, with the diadem of the kings', lambda: fit(parthianeagle(), 80, 96)),
  ('cataphract', 'the armoured rider scratched on a wall of Dura-Europos', lambda: fit(cataphract(), 100, 90)),
  ('horse of the Parthian bronzes', 'Parthian bronze coins', lambda: fit(horseparthian(), 96, 90)),
  ('rhyton of Nisa', 'ivory drinking horns of the Parthian kings from Old Nisa', lambda: fit(nisarhyton(), 90, 96)),
  ('stepped merlons', 'crenellations of Hatra and Old Nisa', lambda: band(u_merlon, 18)),
  ('vine scroll', 'vine friezes of Hatra and of Parthian stucco', lambda: band(u_vine, 12)),
  ('bead band', 'beaded border of the Parthian drachms', lambda: band(u_bead, 20)),
  ('rosette band', 'Parthian stucco of Seleucia on the Tigris', lambda: band(u_rosette, 20)),
  ('cable band', 'Parthian stucco of Assur', lambda: braidring(16, 44, 3, 1.8)),
  ('eight-ray star', 'star before the king on Parthian coins', star8), ('crescent', 'crescent before the king on Parthian coins', crescent), ('diadem', 'the diadem of the Arsacid kings', diadem),
  ('vine leaf', 'vine friezes of Hatra', vineleaf), ('arrow', 'the arrows of the Parthian horse archers', arrow_)],
'Saba': [
  ("bull's head of Almaqah", "Sabaean stelae with a bull's head, the animal of Almaqah", lambda: fit(bullheadsaba(), 80, 96)),
  ('incense altar', 'Sabaean incense altars', lambda: fit(incense(), 86, 90)),
  ('owl of the Sabaean coins', 'Sabaean coins after the owls of Athens', lambda: A('owlsaba')),
  ('sign of Almaqah', 'his sign on Sabaean monuments: a curved weapon among lightning bolts', lambda: fit(almaqahbolt(), 80, 96)),
  ('serpent of Wadd', 'snakes on South Arabian altars', lambda: fit(snake('-20,40 10,20 -10,0 10,-20 -4,-40', 8), 60, 96)),
  ('ibex-head frieze', 'friezes of ibex heads on the temples of Almaqah at Sirwah and Marib', lambda: band(u_ibexhead, 18)),
  ('false windows', 'false-window friezes of Sabaean temples and altars', lambda: band(u_falsewindow, 26)),
  ('stepped merlons', 'Sabaean incense altars', lambda: band(u_merlon, 18)),
  ('vine scroll', 'the vine of Almaqah on Sabaean reliefs', lambda: band(u_vine, 14)),
  ('dot band', 'dotted border of the Sabaean coins', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('crescent and disc', 'above the owl on the Sabaean coins', crescentdisc), ('ibex head', 'Almaqah, lord of the ibexes', ibexhead), ('bunch of grapes', 'the vine of Almaqah', grapes),
  ('vine leaf', 'the vine of Almaqah', vineleaf), ('star of Athtar', 'Athtar, the morning star', star8)],
'Saka Rauka': [
  ('twisted stag', 'gold and tattoos of the Altai Saka', lambda: A('stagtwisted')),
  ('curled panther', 'gold plaques of the Saka', lambda: A('panthercurled')),
  ('ibex of the Saka', 'ibexes on the headdress of the golden man of Issyk', lambda: fit(sakaibex(), 90, 96)),
  ('pointed cap', 'the Saka with pointed caps of Persepolis', pointedcap),
  ('akinakes', 'short sword of the Saka', akinakes),
  ('running spirals', 'Saka gold', lambda: band(u_spiral, 14)),
  ('triangles band', 'triangular gold plaques sewn on the coat of the golden man of Issyk', lambda: teeth(28, 49, 8) + ring(0, 0, 49.6, 1.2)),
  ('cable band', 'twisted gold torc of Issyk', lambda: braidring(16, 44, 3, 1.8)),
  ('dot band', 'granulated Saka gold', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('arrow band', 'gold arrows on the headdress of the golden man of Issyk', lambda: band(u_arrow, 20)),
  ('spiral', 'Saka gold', spiral_), ('triangle', 'triangular gold plaques of Issyk', triangle_), ('arrowhead', 'three-bladed bronze arrowheads of the Saka', arrowhead3),
  ('ring and dot', 'Saka gold', ringdot), ('argali horn', 'argali on the headdress of the golden man of Issyk', ramhorn)],
'Sauromatae': [
  ('tamga of the kings', 'Sarmatian tamgas', tamga1),
  ('tree and stags', 'the gold diadem of Khokhlach', treestags),
  ('ring-pommel sword', 'Sarmatian swords', ringsword),
  ('griffin seizing an elk', 'animal combat on Sarmatian and Altai gold', lambda: A('griffinelk')),
  ('curled beast of prey', 'curled beasts on Sarmatian gold plaques', lambda: A('beastcurled')),
  ('inlay cells', 'turquoise and garnet inlays of Sarmatian gold', lambda: band(u_cell, 20)),
  ('heart cells', 'heart-shaped turquoise cells of Sarmatian polychrome gold', lambda: band(u_heartcell, 20)),
  ('triangles band', 'Sarmatian gold', lambda: teeth(28, 49, 8) + ring(0, 0, 49.6, 1.2)),
  ('bead band', 'granulated Sarmatian gold', lambda: band(u_bead, 20)),
  ('tamga band', 'Sarmatian tamgas', lambda: band(lambda u, h: fit(tamga2(), .8 * u, .9 * h, u / 2, h / 2), 18)),
  ('forked tamga', 'Sarmatian tamgas', tamga2), ('square tamga', 'Sarmatian tamgas', tamga3), ('heart cell', 'Sarmatian inlays', lambda: heart(0, 16, 34).edge(4)),
  ('drop', 'Sarmatian inlays', drop), ('ring and dot', 'Sarmatian gold', ringdot)],
'hellenic': [
  ('kithara', 'the lyre of Apollo', kithara),
  ('trireme', 'Greek warship on black-figure vases', lambda: fit(F('trireme'), 96, 90)),
  ('caduceus of Hermes', 'Greek coins', caduceus),
  ('Herakles knot', 'Hellenistic gold', knot),
  ('kantharos', 'the cup of Dionysos', kantharos),
  ('meander band', 'Greek vases', lambda: keyring(16, 41, 7)),
  ('wave band', 'Greek vases', lambda: wavering2(18, 42, 7)),
  ('egg and dart', 'Ionic mouldings', lambda: band(u_eggdart, 20)),
  ('anthemion band', 'Greek friezes', lambda: band(u_palmette, 14)),
  ('ivy band', 'Greek vases', lambda: band(u_ivy, 14)),
  ('palmette', 'Greek vases', palmette), ('ivy leaf', 'Greek vases', ivyleaf), ('vase rosette', 'Greek vases', rosette),
  ('star', 'Greek shields', star8), ('dolphin', 'Greek coins', dolphin_)],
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
  ('winged disc', 'Ahuramazda in the winged disc, reliefs of Persepolis and Behistun', lambda: A('wingeddiscpersian')),
  ('double-bull capital', 'capitals of the Apadana of Persepolis and of Susa', lambda: A('bullcapital')),
  ('fire altar', 'the fire altar on the royal tombs of Naqsh-e Rustam', lambda: fit(firealtar(), 80, 96)),
  ('lion of Persepolis', 'lions of the Apadana reliefs of Persepolis', lambda: fit(lionpersepolis(), 98, 74)),
  ('winged ibex', 'winged ibex handles of Achaemenid silver amphorae', lambda: fit(wingedibex(), 90, 96)),
  ('rosette band', 'rows of twelve-petal rosettes framing the Persepolis reliefs', lambda: band(u_rosette12, 20)),
  ('stepped merlons', 'parapets of Persepolis', lambda: band(u_merlon, 18)),
  ('lotus and bud', 'Apadana reliefs of Persepolis', lambda: band(u_lotusbud, 12)),
  ('cypress band', 'cypresses between the delegations on the Apadana stairs', lambda: band(u_cypress, 24)),
  ('bead band', 'granulated gold of the Oxus Treasure', lambda: band(u_bead, 20)),
  ('twelve-petal rosette', 'Persepolis reliefs', rosette12), ('lotus flower', 'Persepolis reliefs', lotusopen), ('bow', 'the bow of the king on the gold darics', persianbow),
  ('eight-ray star', 'Achaemenid seals', star8), ('pomegranate', 'the pomegranates on the spears of the Immortals', pomegranateopen)],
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
  ('Scythian horse archer', 'Scythian horse archers in the steppe animal style', lambda: A('horsearcher')),
  ('stag of Kostromskaya', 'gold stag of the Kostromskaya kurgan', lambda: A('stagkostromskaya')),
  ('Kelermes panther', 'gold panther of Kelermes', lambda: fit(kelermes(), 100, 70)),
  ('gorytos', 'Scythian bow case', gorytos),
  ('griffin head', 'Scythian and Saka gold', griffinhead),
  ('cable band', 'twisted gold cables of the Tolstaya Mogila pectoral', lambda: braidring(16, 44, 3, 1.8)),
  ('stag frieze', 'rows of lying stags on Scythian gold plaques', lambda: band(u_stag, 12, 38, 11)),
  ('running spirals', 'Scythian gold', lambda: band(u_spiral, 14)),
  ('triangles band', 'Scythian gold', lambda: teeth(28, 49, 8) + ring(0, 0, 49.6, 1.2)),
  ('dot band', 'granulated Scythian gold', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('bird head', 'bird-head ends of Scythian gold', birdhead), ('arrowhead', 'three-bladed Scythian arrowheads', arrowhead3), ('antler curl', 'the S-curled antlers of the Scythian stags', antlercurl),
  ('spiral', 'Scythian gold', spiral_), ('ring and dot', 'Scythian gold', ringdot)],
'arabian': [
  ('dromedary', 'camels pecked into the rocks of Arabia', lambda: fit(rockart(F('dromedary')), 96, 90)),
  ('ostrich', 'ostriches pecked into the rocks of Arabia', lambda: fit(rockart(F('ostrich')), 80, 96)),
  ('date palm', 'Arabian oases', lambda: fit(palm(), 80, 100)),
  ('tomb of Hegra', 'rock tombs of Hegra crowned with stepped merlons', lambda: fit(nabataeantomb(), 80, 96)),
  ('eye idol', 'Nabataean standing stones with eyes', betyl),
  ('crow-step band', 'tomb façades of Hegra', lambda: band(u_crowstep, 20)),
  ('dentil band', 'South Arabian temples', lambda: band(u_dentil, 30)),
  ('leaf band', 'Nabataean painted pottery', lambda: band(u_leafdots, 18)),
  ('ibex frieze', 'rows of ibexes pecked into the rocks of Arabia', lambda: band(u_ibexrock, 12, 38, 11)),
  ('dot band', 'dotted border of the Nabataean coins', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('crescent', 'the moon gods of Arabia', crescent), ('star of al-Uzza', 'the morning star of the Nabataeans', star8), ('frankincense tear', 'the incense of Arabia', frankincense),
  ('cluster of dates', 'Arabian oases', dates), ('palm frond', 'Arabian oases', palmfrond)],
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
  ('tree in a railing', 'punch-marked coins', lambda: fit(treeinrailing(), 80, 96)),
  ('lion of Sarnath', "the lions of Ashoka's capital at Sarnath", lambda: A('lionssarnath')),
  ('wheel of the law', "Ashoka's pillars", chakra),
  ('peacock', 'the peacock of the punch-marked coins, bird of the Maurya kings', lambda: fit(peacockcoin(), 96, 90)),
  ('arched hill', 'punch-marked coins', arch),
  ('lotus petal band', 'bell capitals of the Mauryan pillars', lambda: band(u_tongue, 24)),
  ('bead and reel', 'abacus of the Ashokan capitals', lambda: band(u_bead, 20)),
  ('railing band', 'railings of the stupas', lambda: band(u_railing, 22)),
  ('lotus medallions', 'railings of Bharhut', lambda: band(u_rosette, 20)),
  ('river band', 'the river of the punch-marked coins', lambda: band(u_river, 16)),
  ('nandipada', 'punch-marked coins', nandipada), ('lotus flower', 'Indian art', lotusopen), ('sun with rays', 'punch-marked coins', sun),
  ('two fish', 'punch-marked coins', twofish), ('six-armed sign', 'punch-marked coins', sixarmed)],
}
ROWS = ('theme', 'border', 'decoration')
M = {}
for home, items in TABLE.items():
    assert len(items) == 15, home
    for i, (name, note, draw) in enumerate(items): M[(home, ROWS[i // 5], name)] = (note, draw())
