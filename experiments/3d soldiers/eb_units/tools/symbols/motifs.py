"""The researched symbols of each faction and culture for the unit maker: main symbols, borders (cultures only) and small decorations, each a found finished vector (figures.json, R: sources).

1. A border is a text of rows for borders.py; border() makes one from a unit drawn here (box u wide, h high, y outward).
2. Objects and decorations are plain shapes; animals and birds come from figures.json (real animals) or creatures.py.
3. TABLE says for each faction and culture what it has in each row (theme, border, decoration) and where each is attested; M[(home, row, name)] = (note, shape).
"""
import math, os
import numpy as np
from pen import *
from creatures import F, fit, over, plain, eyehole, lens, scales, staggrazing, lion, horseman, pegasus, scaly, antlers, boar, celtic, crest, eastern, rider, vase, wingfor
import borders, drawings, eb2, shield_parts
from drawings import laurels, wavering, wavering2, braidring, ear, palm, wheel, snake
D = drawings.d

# ---------------- SECTION: BORDERS -- one unit repeated around the shield's edge
def band(unit, n, r=40, h=9, edges=True):
    u = 2 * math.pi * (r + h / 2) / n; g = bend(U(*[at(unit(u, h), i * u) for i in range(n)]), n * u, r)
    return g + ring(0, 0, r + h + 1.6, 1.1) + ring(0, 0, r - .5, 1.1) if edges else g
def u_zig(u, h): return Z(f'0,{.15 * h} {.5 * u},{.85 * h} {u},{.15 * h}', .16 * h)
def u_chevron(u, h): return Z(f'{.2 * u},{.12 * h} {.65 * u},{.5 * h} {.2 * u},{.88 * h}', .18 * h)
def u_hatch(u, h): return poly(f'0,0 {u},0 {.5 * u},{.92 * h}') - R(0, .28 * h, u, .36 * h) - R(0, .52 * h, u, .6 * h)
def u_hourglass(u, h): return poly(f'{.15 * u},0 {.85 * u},0 {.5 * u},{.5 * h}') + poly(f'{.15 * u},{h} {.85 * u},{h} {.5 * u},{.5 * h}')
def u_lozenge(u, h): return poly(f'0,{h / 2} {u / 2},0 {u},{h / 2} {u / 2},{h}') - poly(f'{.2 * u},{h / 2} {u / 2},{.2 * h} {.8 * u},{h / 2} {u / 2},{.8 * h}') + C(u / 2, h / 2, .1 * h)
def u_ringdot(u, h): return ring(u / 2, h / 2, .42 * h, .13 * h) + C(u / 2, h / 2, .13 * h)
def u_tongue(u, h): return S(f'{.12 * u},0* {.12 * u},{.55 * h} {.5 * u},{.92 * h} {.88 * u},{.55 * h} {.88 * u},0*')
def u_wave(u, h): return curl(f'0,{.22 * h} {.4 * u},{.3 * h} {.6 * u},{.6 * h}', .2 * h, -1, 1.15, .14 * h) + R(0, 0, u, .2 * h)
def u_sscroll(u, h): return curl(f'{.2 * u},{.5 * h} {.8 * u},{.5 * h}', .28 * h, 1, 1.1, .15 * h, None, .28 * h, 1, 1.1)
def u_rope(u, h): return L(f'{.05 * u},{.05 * h} {.95 * u},{.95 * h}', .32 * h)
def u_eggdart(u, h): return E(.45 * u, .5 * h, .36 * u, .44 * h).edge(.1 * h) + E(.45 * u, .44 * h, .2 * u, .3 * h) + poly(f'{.92 * u},{.95 * h} {.97 * u},{.95 * h} {.945 * u},{.15 * h}')
def u_crescent(u, h): return moon(u / 2, h / 2, .4 * h)
def u_merlon(u, h, k=3):
    s = [(.1 + .4 * i / k, i / k) for i in range(k + 1)]; p = [(a, b) for (a, b), (c, _) in zip(s, s[1:] + [s[-1]]) for a, b in ((a, b), (c, b))][:-1]
    p = [(.1, 0)] + p + [(1 - x, y) for x, y in reversed(p)] + [(.9, 0)]; return poly(' '.join(f'{x * u},{y * h}' for x, y in p))
def u_lotusbud(u, h):
    flower = petal(.25 * u, .05 * h, 90, .95 * h, .3 * u) + petal(.25 * u, .05 * h, 130, .7 * h, .22 * u) + petal(.25 * u, .05 * h, 50, .7 * h, .22 * u)
    bud = S(f'{.75 * u},{.05 * h}* {.66 * u},{.4 * h} {.75 * u},{.8 * h} {.84 * u},{.4 * h}'); return flower + bud + L(f'{.25 * u},{.06 * h} {.5 * u},{.24 * h} {.75 * u},{.06 * h} {u},{.24 * h}', .1 * h)
def u_palmette(u, h, lotus=True):
    fan = U(*[petal(.25 * u, .12 * h, 90 - a, .82 * h * (1 - abs(a) / 220), .12 * u) for a in (-60, -30, 0, 30, 60)])
    rest = petal(.75 * u, .1 * h, 90, .8 * h, .2 * u) + petal(.75 * u, .1 * h, 135, .55 * h, .14 * u) + petal(.75 * u, .1 * h, 45, .55 * h, .14 * u) if lotus else curl(f'{.25 * u},{.12 * h} {.45 * u},{.2 * h}', .15 * h, -1, 1, .1 * h) + curl(f'{.25 * u},{.12 * h} {.05 * u},{.2 * h}', .15 * h, 1, 1, .1 * h)
    return fan + rest + R(0, 0, u, .1 * h)
def u_pomegranates(u, h): return C(.5 * u, .56 * h, .26 * h) + poly(f'{.38 * u},{.34 * h} {.36 * u},{.1 * h} {.5 * u},{.22 * h} {.64 * u},{.1 * h} {.62 * u},{.34 * h}') + R(0, .86 * h, u, .96 * h) + Z(f'{.5 * u},{.8 * h} {.5 * u},{.9 * h}', .08 * h)
def u_runspiral(u, h): return curl(f'0,{.8 * h} {.4 * u},{.82 * h} {.62 * u},{.55 * h}', .26 * h, -1, 1.5, .13 * h)
def u_net(u, h): return Z(f'0,0 {.5 * u},{h} {u},0', .1 * h) + Z(f'0,{h} {.5 * u},0 {u},{h}', .1 * h)
def u_semicircles(u, h): return U(*[ring(.5 * u, h, q * h, .11 * h) & R(0, 0, u, h) for q in (.88, .6, .32)])      # concentric half circles of Iberian painted pots
def u_circles(u, h): return ring(.5 * u, .5 * h, .46 * h, .1 * h) + ring(.5 * u, .5 * h, .24 * h, .09 * h) + C(.5 * u, .5 * h, .07 * h)
def u_melena(u, h): return U(*[L(f'{x},0 {x + .12 * u},{.33 * h} {x - .12 * u},{.66 * h} {x},{h}', .11 * h) for x in (.25 * u, .75 * u)])      # the 'manes' of hanging wavy lines
def u_checker(u, h): return chequer(0, 0, u, h, 2, 2)
def u_belt(u, h): return C(.32 * u, .5 * h, .34 * h) - C(.32 * u, .5 * h, .14 * h) + C(.78 * u, .5 * h, .14 * h)      # bosses and rivets of the Samnite bronze belts
def heart(x, y, s, a=0): return at(S('0,0* -.4,-.3 -.45,-.75 0,-1* .45,-.75 .4,-.3'), x, y, s, a)
def u_ivy(u, h): return L(f'0,{.5 * h} {.25 * u},{.3 * h} {.5 * u},{.5 * h} {.75 * u},{.7 * h} {u},{.5 * h}', .09 * h) + heart(.25 * u, .32 * h, .6 * h, 180) + heart(.75 * u, .68 * h, .6 * h, 0)
def u_tendril(u, h): return L(f'0,{.5 * h} {.25 * u},{.25 * h} {.5 * u},{.5 * h} {.75 * u},{.75 * h} {u},{.5 * h}', .13 * h) + curl(f'{.25 * u},{.28 * h} {.4 * u},{.12 * h}', .16 * h, 1, 1.1, .11 * h) + curl(f'{.75 * u},{.72 * h} {.6 * u},{.88 * h}', .16 * h, 1, 1.1, .11 * h)      # Waldalgesheim tendril: a wave with a spiral off each crest
def u_lyre(u, h): return at(X(curl(f'0,{.92 * h} {-.22 * u},{.7 * h} {-.3 * u},{.38 * h}', .2 * h, 1, 1.25, .12 * h)), u / 2, 0)      # lyre: two spirals rising from one stem, as on Gaulish scabbards
def u_triskchain(u, h): return at(rot(curl('0,0 0,-.2', .26, 1, 1.05, .12), 3), u / 2, h / 2, h * 1.15) + Z(f'0,{h / 2} {.14 * u},{h / 2}', .1 * h) + Z(f'{.86 * u},{h / 2} {u},{h / 2}', .1 * h)
def u_stampcircles(u, h): return ring(u / 2, h / 2, .44 * h, .1 * h) + ring(u / 2, h / 2, .24 * h, .1 * h)      # stamped concentric circles of Thracian pottery
def u_hooks(u, h): return curl(f'0,{.85 * h} {.45 * u},{.85 * h} {.6 * u},{.55 * h}', .28 * h, -1, 1.15, .14 * h) + R(0, .78 * h, u, .92 * h)      # running hooked spirals of Thracian and Getic silver
def u_comma(u, h): return L(f'{.95 * u},{.82 * h} {.6 * u},{.8 * h} {.36 * u},{.6 * h}', .05 * h, .34 * h) + C(.3 * u, .48 * h, .2 * h) - C(.3 * u, .48 * h, .06 * h)      # swelling commas head to tail, La Tene scabbards and the 'Motifs de la Tene'
def u_birdhead(u, h):      # Germanic Style I bird head: eye in a round skull, hooked beak, neck band
    head = S(f'{.08 * u},{.85 * h}* {.06 * u},{.35 * h} {.3 * u},{.08 * h} {.62 * u},{.12 * h} {.9 * u},{.3 * h} {.96 * u},{.62 * h}* {.8 * u},{.52 * h} {.62 * u},{.62 * h} {.5 * u},{.85 * h}*')
    return head - C(.36 * u, .4 * h, .2 * h) + C(.36 * u, .4 * h, .09 * h) + R(0, .86 * h, u, h)
def u_cells(u, h): w = .12 * h; return Z(f'0,{h} 0,{.55 * h} {.25 * u},{.55 * h} {.25 * u},{.15 * h} {.75 * u},{.15 * h} {.75 * u},{.55 * h} {u},{.55 * h} {u},{h}', w) + Z(f'0,{w / 2} {u},{w / 2}', w) + Z(f'{.5 * u},{.15 * h} {.5 * u},{h}', w)      # stepped garnet cells of Germanic cloisonne
def u_nordicspiral(u, h): return spiral(.5 * u, .5 * h, .38 * h, 1.6, 90, 1, .12 * h) + L(f'{.5 * u},{.88 * h} {.85 * u},{.92 * h} {1.15 * u},{.08 * h} {1.5 * u},{.12 * h}', .12 * h)      # running spirals tied by S-lines, Nordic bronzes

# ---------------- SECTION: DECORATIONS -- small signs
def rosette(n=8): return rot(petal(0, -3, -90, 17, 8), n) + C(0, 0, 3.4)
def hexafoil(): return rot(lens(0, -10, 10, 4.6, 90), 6) + ring(0, 0, 21, 1.6)
def palmette(): return fit(F('palmette'), 46, 40)      # Greek anthemion palmette with volutes, a found vector
def lotus(): return leaf(0, 12, -90, 36, 12) + leaf(-2, 12, -122, 30, 9) + leaf(2, 12, -58, 30, 9) + leaf(-4, 12, -150, 22, 6) + leaf(4, 12, -30, 22, 6) + poly('-8,10 8,10 4,22 -4,22')
def ivyleaf(): return fit(F('ivyleaf'), 34, 48)      # found vectors, whole
def oakleaf(): return fit(F('oakleaf'), 46, 46)
def acorn(): return fit(F('acorn'), 32, 42)
def sprig(n=5): return twig('0,24 -2,6 2,-12 0,-26', n, 9, 3.4, 1.4)
def crescent(): return moon(0, 0, 18)
def triskele(): return rot(curl('0,0 0,-8', 6, 1, 1.1, 3.4), 3) + C(0, 0, 3.6)
def lozenge(): return poly('0,-24 16,0 0,24 -16,0') - poly('0,-15 10,0 0,15 -10,0') + C(0, 0, 3.4)
def sun(): return C(0, 0, 9) + rot(poly('-2.6,-12 0,-24 2.6,-12'), 12)
def pomegranate(): return C(0, 4, 15) + poly('-6,-10 -7,-17 -3,-14 0,-19 3,-14 7,-17 6,-10')
def grapes(): return fit(F('grapes'), 38, 48)
def shell(): return S('0,18* -20,-4 -14,-16 0,-20 14,-16 20,-4') - U(*[L(f'0,16 {16 * math.sin(math.radians(a))},{-18 * math.cos(math.radians(a))}', 1.2) for a in range(-60, 61, 20)]) + poly('-5,16 5,16 3,22 -3,22')
def dove(): return fit(F('dovevase'), 50, 48)
def spearhead(): return S('0,-30* 7,-8 5,8 2,13* -2,13* -5,8 -7,-8') - L('0,-24 0,9', 1.3, .6) + poly('-3.4,13 3.4,13 4.4,30 -4.4,30') - Z('-5,20 5,20', 1)
def trident(): return Z('0,-16 0,44', 3) + Z('-14,-32 -14,-16 14,-16 14,-32', 3) + Z('0,-16 0,-34', 3) + U(*[poly(f'{x - 3.6},-31 {x + 3.6},-31 {x},-42') for x in (-14, 0, 14)])
def scorpion(): return fit(F('scorpion'), 44, 44)
def wheatear(): return ear(9)
def circles(): return ring(0, 0, 20, 3.4) + ring(0, 0, 11, 3.4) + C(0, 0, 3.4)      # stamped circles of Thracian pottery


# ---------------- SECTION: OBJECTS -- tools, weapons, buildings and signs for the main symbols
def thunderbolt(): return E(0, 0, 9, 4) + X(poly('6,-3 18,-9 16,-2 30,-8 26,-1 44,0 26,2 30,8 16,3 18,9 6,3'))
def club(): return L('0,-44 -1,-10 0,20 1,44', 5, 11) + U(*[C(x, y, 2.4) for x, y in ((3, -20), (-4, -4), (5, 8), (-5, 22), (5, 34))]) + E(1, 44, 6, 4)
def prow(): return fit(F('prow'), 96, 90)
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
def pharos():
    """The lighthouse of Alexandria built under the first Ptolemies: a tall square tower, an eight-sided one, a round one with the fire and a statue on top."""
    t1 = poly('-20,46 20,46 15,2 -15,2') - R(-3, 36, 3, 46) - U(*[R(x - 1.6, y, x + 1.6, y + 5) for x in (-8, 8) for y in (12, 24)]); c1 = R(-18, -2, 18, 2)
    t2 = poly('-11,-2 11,-2 9,-22 -9,-22') - R(-1.6, -15, 1.6, -9); c2 = R(-11, -25, 11, -22)
    t3 = R(-5.4, -25, 5.4, -36) + R(-7, -38, 7, -36) + fit(F('nude'), 8, 12, 0, -45)
    return t1 + c1 + t2 + c2 + t3
def lyre(): return L('-14,24 -20,6 -16,-14 -22,-30', 3.4, 2) + L('14,24 20,6 16,-14 22,-30', 3.4, 2) + R(-20, -26, 20, -23) + E(0, 26, 16, 7) + U(*[Z(f'{x},-24 {x},22', .9) for x in (-6, 0, 6)])
def aegis(): return (C(0, 0, 40) - (C(0, 0, 38) & scales(-40, -40, 40, 40, 8, 7, 3, 1.1))) - C(0, 0, 22) + fit(F('gorgon'), 40, 40)
def framea(): return Z('0,46 0,-24', 2.6) + leaf(0, -22, -90, 26, 6)
def caduceus(): return Z('0,-36 0,44', 3) + X(L('0,30 10,20 0,10 -10,0 0,-10 10,-20 2,-28', 2.4)) + X(at(feather_wing(0, 0, -20, 14, 4, 3, 40), 2, -34))
def fasces(): return U(*[Z(f'{x},-30 {x},44', 3) for x in (-6, -2, 2, 6)]) + U(*[R(-9, y, 9, y + 2) for y in (-20, 4, 28)]) + Z('0,-30 0,-44', 2) + S('2,-50* 22,-56 24,-40 2,-38')
def incense():
    """A Sabaean incense altar: a stepped foot, a square body with a recessed panel, a cornice of false windows and a crown of stepped merlons."""
    foot = R(-24, 30, 24, 36) + R(-20, 24, 20, 30); body = R(-20, 2, 20, 24) - R(-14, 6, 14, 20).edge(1.4)
    cornice = R(-24, -6, 24, 2) - U(*[R(x, -4, x + 3, 0) for x in range(-21, 22, 6)])
    return foot + body + cornice + U(*[at(stepped(12, 9, 3), x, -6) for x in (-24, -6, 12)])
def tree(): return Z('0,40 0,0', 5) + Z('0,14 -10,4', 3) + Z('0,8 10,-2', 3) + U(*[C(x, y, 11) for x, y in ((0, -26), (-14, -14), (14, -16), (-8, -36), (10, -36), (0, -10))])
def cauldron(): return (C(0, -10, 26) & R(-27, -10, 27, 20)) + R(-28, -12, 28, -8) + X(ring(18, -20, 6, 2.6)) + poly('-8,16 8,16 14,40 -14,40')
def stag(): return fit(F('stagreal'), 90, 96)
def whole(g): return G(max(getattr(g.g, 'geoms', [g.g]), key=lambda p: p.area))      # the body alone, without the bits a rounded edge cuts off
A = lambda name: fit(F(name), 96, 90)      # a real animal or bird as it stands
def u_rosette12(u, h): return at(rot(petal(0, 0, -90, .42 * h, .16 * h).edge(.07 * h), 12) + ring(0, 0, .14 * h, .06 * h), u / 2, h / 2)
def u_fringe(u, h): return petal(u / 2, .02 * h, 90, .96 * h, .6 * u)      # pointed leaves standing in a row
def u_cypress(u, h): return S(f'{.5 * u},0* {.66 * u},{.3 * h} {.7 * u},{.7 * h} {.6 * u},{.88 * h} {.4 * u},{.88 * h} {.3 * u},{.7 * h} {.34 * u},{.3 * h}') + R(.46 * u, .86 * h, .54 * u, h) - L(f'{.5 * u},{.2 * h} {.5 * u},{.8 * h}', .06 * h)
def palmbranch(): return twig('0,26 1,6 0,-12 -2,-28', 8, 10, 2.4, 1.4, spread=50)
def stepped(w, h, n):
    """A stepped merlon: n steps up to the middle and down again."""
    u, v = w / (2 * n + 1), h / n; p = [(0, 0)] + [q for i in range(n) for q in ((i * u, -i * v - v), ((i + 1) * u, -i * v - v))]
    p = p + [(w - x, y) for x, y in reversed(p)]; return poly(' '.join(f'{x:.2f},{y:.2f}' for x, y in p))
def u_pellet(u, h): return C(u / 2, h / 2, .26 * h)
def u_anthemion(u, h):      # palmette and lotus standing on the band, as on Greek friezes and vase necks
    fan = U(*[petal(.28 * u, .16 * h, 90 + a, .8 * h * (1 - abs(a) / 180), .1 * u) for a in (-60, -30, 0, 30, 60)]) + E(.28 * u, .14 * h, .07 * u, .1 * h)
    lotus = petal(.78 * u, .1 * h, 90, .9 * h, .16 * u) + petal(.7 * u, .1 * h, 115, .7 * h, .12 * u) + petal(.86 * u, .1 * h, 65, .7 * h, .12 * u)
    return fan + lotus + R(0, 0, u, .12 * h)
def raisedhand(): return fit(plain(F('hand'), .4), 34, 46)
def jug(): return S('-10,-4 -12,10 -8,22* 8,22* 12,10 10,-4 4,-10 4,-16* 10,-22* -8,-22* -4,-16* -4,-10') + L('10,-2 18,-8 16,-18 6,-18', 2.4)
def murex(): return S('0,-26* 7,-14 10,0 6,12 2,18 1,28* -1,28* -2,18 -6,12 -10,0 -7,-14') - L('-6,-12 6,-6 -7,2 6,10', 1.2) + U(*[at(poly('0,-2 5,0 0,2'), x, y, 1, a) for x, y, a in ((9, -6, -20), (-9, -6, 200), (10, 4, 0), (-10, 4, 180), (6, 14, 20), (-6, 14, 160))])
def ship(oars=True):
    hull = S('-50,-4* -30,0 20,0 36,-4 40,-10* 46,-12 44,-2 54,4* 40,6 -40,6 -50,-14*') + Z('42,5 58,6', 2.6) + R(-8, -40, -5, 0) + R(-30, -36, 18, -34)
    return hull + U(*[Z(f'{x},6 {x - 6},20', 1.3) for x in range(-34, 34, 6)]) if oars else hull
def harpe():
    """The harpe of Perseus on the bronzes of Amisos: a straight sword whose blade throws out a sickle hook near its point."""
    blade = poly('-3,20 3,20 2.6,-34 0,-46 -2.6,-34') + L('2,-4 11,-12 15,-24 11,-36', 4.4, 1.2)
    return blade + R(-9, 20, 9, 24) + R(-2.4, 24, 2.4, 40) + E(0, 42, 4.4, 3.4)
def falcata():
    """The Iberian falcata after the swords of Almedinilla and the Met's: the blade narrow at the hilt and broad towards the point, the edge hollow then bellied, two grooves along the back; the grip ends in a hook with a bird's head, a bar from its beak closes over the hand."""
    blade = S('0,-3.6* 30,-5 56,-5.4 72,-3.4 84,2* 74,6 60,11.6 44,13.4 28,10 14,6 0,4*')
    hilt = L('1,0 -10,.6 -18,1.6 -23,5 -24.4,10 -21.6,13.6', 6.4, [5.6, 5.6, 6.4, 7.4]) + S('-22,10.6* -16,12.4 -13.4,14.6* -18,16.4 -22.6,16')
    guard = L('-14,13.4 -6,10.8 1,6.8', 2) + R(-1, -6, 3, 8)
    g = blade + hilt + guard - L('6,-1.4 34,-2.2 60,-2', .9, .6) - L('8,1.4 34,1.6 52,3.4', .9, .6) - C(-20.6, 12.6, 1)
    return fit(at(g, 0, 0, 1, -38), 96, 96)
def tanitsign(): return poly('-16,24 16,24 2,0 -2,0') + R(-16, -3, 16, 2) + C(0, -12, 8)
def kalathos():
    """The Iberian kalathos, the 'top hat' vase of Liria and Elche: a tall drum narrowing a little to the foot, a broad flat lip, painted bands."""
    g = S('-26,-34* -24,0 -20,34* 20,34* 24,0 26,-34*') + R(-36, -40, 36, -34) + R(-22, 34, 22, 40)
    return g - Z('-25,-24 25,-24', 1.6) - Z('-23,22 23,22', 1.6) - wave(-22, 22, 4, 8, -2, 1.6)
def ramhead():
    """The ram's head of Baal Hammon on the Punic stelai and razors: the head of a real ram cut off below the throat, with the curl of its horn."""
    g = plain(F('ramreal') & poly('-60,-60 -8,-60 -8,-26 -16,-14 -30,-8 -60,-8'), .6)
    return fit(g - spiral(-17, -29, 9.6, 1.7, 200, 1, 1.4) - eyehole(-31, -28, 1.1, 10) - L('-49,-21 -45,-20', .9), 86, 80)
def datepalm():
    """The date palm of the Carthaginian coins, the phoinix that named the Phoenicians: a scaled trunk, the crown of fronds and two bunches of dates."""
    return fit(palm(64, 26), 80, 96)
def woodpecker():
    """The woodpecker, picus, the sacred bird of Mars that led the Picentes: on a trunk, the eye, the wing and its feathers cut in."""
    g = fit(plain(F('woodpecker'), .6), 86, 96)
    return g - eyehole(-23, -36, 1.6) - L('-6,-18 4,-4 14,10 24,24', 1.3, .8) - U(*[L(f'{x},{y} {x + 10},{y + 6}', 1.1, .6) for x, y in ((0, -6), (6, 4), (12, 14))])
def dates(): return L('0,-26 -2,-14 0,-6', 1.6) + U(*[E(x, y, 3, 4) for x, y in ((-6, -2), (0, 0), (6, -2), (-8, 6), (-2, 8), (4, 8), (9, 4), (-5, 14), (2, 16), (7, 12))])
def oakband(): return U(*[at(oakleaf(), 41 * math.sin(math.radians(a)), -41 * math.cos(math.radians(a)), .5, a + 62) for a in range(0, 360, 24)]) + ring(0, 0, 41.6, 1.2)
def u_arcs(u, h): return ((C(u / 2, h, .92 * h) - C(u / 2, h, .66 * h)) & R(0, 0, u, h)) + C(u / 2, .7 * h, .1 * h)
def u_basket(u, h): return U(*[R(.06 * u, y, .44 * u, y + .1 * h) for y in (.15 * h, .45 * h, .75 * h)], *[R(x, .06 * h, x + .08 * u, .94 * h) for x in (.58 * u, .74 * u, .9 * u)])
def u_bead(u, h): return E(.32 * u, h / 2, .24 * u, .32 * h) + E(.74 * u, h / 2, .06 * u, .3 * h) + E(.9 * u, h / 2, .06 * u, .3 * h)
def u_brokenback(u, h): return curl(f'0,{.8 * h} {.35 * u},{.82 * h} {.55 * u},{.6 * h} {.62 * u},{.35 * h}', .26 * h, -1, 1.2, .13 * h, .2 * h) + E(.9 * u, .75 * h, .08 * u, .14 * h)
def u_dentil(u, h): return R(.14 * u, .1 * h, .8 * u, .9 * h)
def u_eggzig(u, h): return Z(f'0,{.12 * h} {.5 * u},{.88 * h} {u},{.12 * h}', .12 * h) + C(.5 * u, .3 * h, .1 * h) + C(0, .74 * h, .1 * h) + C(u, .74 * h, .1 * h)
def u_elephant(u, h): return fit(F('elephantind'), .94 * u, .94 * h, u / 2, h / 2)
def u_eyes(u, h): return lens(u / 2, h / 2, .4 * u, .3 * h).edge(.1 * h) + C(u / 2, h / 2, .13 * h)
def u_fingertip(u, h): return E(u / 2, h / 2, .3 * u, .3 * h).edge(.12 * h)
def u_herring(u, h): return R(0, .44 * h, u, .56 * h) + Z(f'{.1 * u},{.06 * h} {.62 * u},{.46 * h}', .13 * h) + Z(f'{.1 * u},{.94 * h} {.62 * u},{.54 * h}', .13 * h)
def u_herringpot(u, h): return Z(f'{.1 * u},{.1 * h} {.45 * u},{.45 * h}', .12 * h) + Z(f'{.1 * u},{.9 * h} {.45 * u},{.55 * h}', .12 * h) + Z(f'{.55 * u},{.1 * h} {.9 * u},{.45 * h}', .12 * h) + Z(f'{.55 * u},{.9 * h} {.9 * u},{.55 * h}', .12 * h)
def u_lion(u, h): return fit(lion(), .92 * u, .9 * h, u / 2, h / 2, True)
def u_lozfill(u, h): return poly(f'0,{h / 2} {u / 2},{.06 * h} {u},{h / 2} {u / 2},{.94 * h}').edge(.12 * h) + Z(f'{u / 4},{.28 * h} {.75 * u},{.72 * h}', .08 * h) + Z(f'{u / 4},{.72 * h} {.75 * u},{.28 * h}', .08 * h)
def u_rosette(u, h): return at(rot(petal(0, 0, -90, .44 * h, .2 * h), 8) + C(0, 0, .1 * h), u / 2, h / 2)
def u_spiral(u, h): return curl(f'0,{.8 * h} {.3 * u},{.75 * h} {.5 * u},{.45 * h}', .24 * h, 1, 1.3, .13 * h) + curl(f'{u},{.2 * h} {.7 * u},{.25 * h} {.5 * u},{.55 * h}', .24 * h, 1, 1.3, .13 * h)
def u_sstamp(u, h): return at(curl(f'0,{-.08 * h} 0,{.08 * h}', .2 * h, 1, 1, .13 * h, None, .2 * h, 1, 1), u / 2, h / 2, 1, 70)
def u_starmoon(u, h): return star(8, .46 * h, .17 * h, 0, .3 * u, h / 2) + moon(.74 * u, h / 2, .4 * h)
def u_trumpet(u, h): return curl(f'0,{.2 * h} {.5 * u},{.35 * h}', .22 * h, -1, 1.1, .08 * h, .26 * h) + C(.9 * u, .7 * h, .1 * h)
def u_vine(u, h): return L(f'0,{.5 * h} {.25 * u},{.25 * h} {.5 * u},{.5 * h} {.75 * u},{.75 * h} {u},{.5 * h}', .09 * h) + at(vineleaf(), .25 * u, .62 * h, .016 * h, 180) + at(grapes(), .75 * u, .36 * h, .012 * h, 0)
def vineleaf(): return S('0,18* -8,10 -18,10 -14,2 -22,-6 -12,-8 -10,-18 -2,-12 0,-24* 2,-12 10,-18 12,-8 22,-6 14,2 18,10 8,10') - L('0,16 0,-14', 1.1) - X(L('0,4 10,-4', 1)) + L('0,18 2,24', 1.6)
def arracada(): return moon(0, 2, 18, 0, .5) + (dots(9, 21.6, 1.9, 1, 120) & R(-30, 8, 30, 30)) + ring(0, -15, 3.6, 1.6) + Z('0,-11 0,-6', 1.6)
def arrow_(): return Z('0,26 0,-14', 2) + poly('0,-28 6,-12 0,-16 -6,-12') + X(Z('0,18 6,26', 1.6)) + X(Z('0,12 6,20', 1.6))
def aurochscrude(): return whole(plain(F('bull'), .8)) - ring(-41, -18, 2.4, 1.1)
def bigtorc(): return braidring(9, 28, 2.6, 2.4) - poly('0,0 -10,60 10,60') + C(-9, 30, 6) + C(9, 30, 6)
def bowquiver(): return L('-20,-44 -8,-20 -6,0 -8,20 -20,44', 2.6, 2.2) + Z('-20,-44 -20,44', 1) + S('6,-32* 18,-34* 20,40* 4,40*') + U(*[L(f'{x},-34 {x},-46', 1.4) for x in (9, 13, 17)])
def bull3(): b = whole(plain(F('bullwalk'), 1)) - ring(-42, -15, 2.6, 1.1) - spiral(-20, -2, 6, 1.6, 20, 1, 1.5) - spiral(22, -2, 6, 1.6, 200, 1, 1.5); return b + L('-34,-22 -34,-30 -32,-36', 3.4, 1.2)
def castro_sstamp(): return curl('-10,8 10,-8', 9, 1, 1.15, 3.4, None, 9, 1, 1.15)
def castrotorc(): return ring(0, 0, 26, 4) - poly('0,0 -16,40 16,40') + E(-12, 26, 6, 8) + E(12, 26, 6, 8)
def cataphract():
    """The armoured rider scratched on a wall of Dura-Europos: horse and rider covered in scale armour, the long lance held forward."""
    h = F('horserun'); hs = h - (scales(-40, -24, 34, 20, 4, 3.6, 1.7, .9) & h.fat(-1.6) & R(-24, -24, 30, 6))
    r = rider(True); return over(r - (scales(-8, -32, 10, 0, 3, 3, 1.3, .7) & r.fat(-1.2) & R(-6, -30, 8, -8)), hs, 1.2)
def crownring(): return ring(0, 0, 18, 5) + U(*[at(poly('-3.4,-16 3.4,-16 4.6,-26 0,-21 -4.6,-26'), 0, 0, 1, a) for a in range(-60, 61, 30)])
def diadem(): return (E(0, -6, 18, 8) - E(0, -6, 15.4, 5.4)) + C(0, 2, 3) + X(L('1,3 6,12 4,24', 2.4, 1.2))
def disccrescent(): return moon(0, 8, 14, 0, .5) + C(0, -10, 7)
def dolphin_(): return fit(F('dolphin'), 50, 40)
def doublehorn():
    """The double horn of plenty of Arsinoe II: two horns of plenty crossed at their tips and bound by a fillet."""
    one = at(horn('4,44 -2,36 -2,20 2,4 8,-10 12,-24', 2.4, 15, 6), 4, 0) + at(U(*[C(x, y, r) for x, y, r in ((8, -32, 4.4), (16, -30, 4.4), (12, -39, 4))]), 4, 0)
    return over(R(-16, 8, 16, 14) - Z('-16,11 16,11', .9), over(flip(one), one, 1.2), 1.2) + X(L('12,14 16,24 13,34', 2, .8))
def doublespiral(): return spiral(-13, 0, 10, 1.7, -90, 1, 3.4) + flip(spiral(-13, 0, 10, 1.7, -90, 1, 3.4), -1, -1) + L('-13,-10 -2,-8 2,8 13,10', 3.4)
def eaglesnake(): return over(fit(plain(F('eagleclosed'), 1.2), 70, 80, 0, -8), fit(snake('-30,0 -18,-7 -4,0 10,7 24,0 32,-8'), 80, 18, 0, 38), 1.2)
def elephantcoin():
    """The elephant of the square coins of Apollodotos: walking, its tusk and the folds of the trunk, the ear and the eye."""
    g = over(L('-34,-4 -40,4 -47,4', 3.6, 1.4), F('elephantind'), 1)
    return g - eyehole(-42, -16, 1.4, 0) - L('-28,-30 -16,-30 -12,-16 -16,-6 -26,-8', 1.4, .8) - U(*[L(f'{-46 + i},{y} {-40 + i},{y}', 1, .6) for i, y in ((0, 0), (0, 6), (-1, 12), (-1, 18))])
def elephanthead():
    """The head of an Indian elephant as on the bronzes of Seleukos I: the trunk hanging, the tusk curving forward."""
    head = F('elephantind') & poly('-62,-60 -10,-60 -12,-20 -18,0 -24,10 -40,40 -62,40'); tusk = L('-36,1 -46,8 -55,9 -61,3', 4.6, 1.4)
    return fit(over(tusk, head, 1.4), 76, 90)
def eye_(): return lens(0, 0, 22, 10) - C(0, 0, 6) + C(0, 0, 3)
def firealtar():
    """The fire altar of the royal tombs of Naqsh-e Rustam: three steps below, a plain shaft, three steps above upside down, and the flames."""
    steps = U(R(-12, 26, 12, 31), R(-17, 31, 17, 36), R(-22, 36, 22, 41)); top = U(R(-12, -10, 12, -5), R(-17, -15, 17, -10), R(-22, -20, 22, -15))
    shaft = poly('-8,-5 8,-5 9,26 -9,26') - poly('-4,0 4,0 4.6,21 -4.6,21').edge(1.1)
    flames = L('0,-20 -3,-30 2,-41 -1,-54', 10, 1) + L('-7,-20 -11,-28 -9,-37 -13,-46', 7, 1) + L('7,-20 11,-28 9,-37 13,-46', 7, 1)
    return steps + top + shaft + flames
def fulmen():
    """The thunderbolt of the coins of Pyrrhos and the Epirote League: a grip, on each side three flames and two zigzag bolts."""
    half = poly('7,-3.6 48,0 7,3.6') + Y(S('7,-3* 18,-10 32,-13 44,-18* 30,-7 18,-4') + Z('12,-8 18,-17 23,-13 30,-23', 2.2) + poly('26,-25 34,-26 30,-19'))
    return E(0, 0, 8, 5.4) - Z('-3,-6 -3,6', 1) - Z('3,-6 3,6', 1) + X(half)
def gadirtuna():
    """The two tunny of the coins of Gadir, side by side and looking the same way: the eye, the gill and the finlets cut in."""
    one = vase(F('tuna'), (-40, -2)) - L('-30,-12 -27,-2 -30,8', 1.4, .8) - U(*[C(x, 4.6, .9) for x in (16, 20, 24)])
    return fit(one, 90, 34, 0, -18) + fit(one, 90, 34, 0, 18)
def hatchlozenge(): return poly('0,-24 16,0 0,24 -16,0').edge(2.6) + (poly('0,-24 16,0 0,24 -16,0') & U(*[Z(f'{x - 30},30 {x + 30},-30', 1.4) for x in range(-24, 25, 6)]))
def horseaedui(): return celtic(F('horserun'), (-33, -18), (-16, 0), (17, -6))
def horseparthian():
    """The horse of the Parthian bronzes: a plain body as in Parthian relief, the eye, the bridle."""
    return eastern(F('horsewalk'), (-37, -35)) - L('-46,-28 -40,-29 -33,-33 -26,-40', 1.4) - L('-40,-29 -38,-22', 1.2)
def horsewhite(): return plain(F('horsereal'), 3.4) - ring(-36, -30, 2.6, 1.1)
def lambda_(): return Z('-24,36 0,-36 24,36', 11)
def lionpersepolis():
    """The lion of the Persepolis reliefs: the mane in rows of flame-shaped locks, the eye and mouth, the line of the shoulder and haunch."""
    g = F('lionwalk'); mane = (g.fat(-2) & S('-24,-38 -14,-30 -16,-12 -20,2 -26,10 -44,8 -52,-20 -40,-38')) - E(-41, -20, 9, 9)
    locks = scales(-56, -42, -8, 14, 5, 4.6, 2.3, 1.2)
    return g - (locks & mane) - eyehole(-42, -24, 1.4, 12) - L('-50,-14 -46,-13.4 -43,-12', 1.2, .7) - L('-16,-30 -14,-16 -18,-2 -24,8', 1.4, .9) - L('16,-14 10,-4 12,10', 1.4, .8) - L('20,-18 26,-12 34,-12', 1, .6)
def lituus(): return L('2,26 0,4 0,-8 -3,-17 -10,-21 -16,-17 -14,-10', 3.2)
def lyreloops(): return X(curl('0,16 6,4 10,-6', 6, 1, 1.2, 3))
def lyrescroll(): return X(curl('0,22 -4,10 -12,0 -14,-12', 7, -1, 1.3, 4))
def mirror(): return ring(0, -10, 30, 3) + X(spiral(-10, -14, 8, 1.6, 90, 1, 2)) + C(0, -2, 4) + L('0,20 0,30', 4) + ring(0, 36, 6, 2.6) + X(ring(7, 26, 4, 2))
def monogram(): return Z('-20,-26 20,26', 6) + Z('20,-26 -20,26', 6) + Z('-10,13 10,13', 5) + U(*[Z(f'{x - 6},{y} {x + 6},{y}', 3) for x, y in ((-20, -26), (20, -26), (-20, 26), (20, 26))])
def olives(): return sprig(5) + U(*[E(x, y, 2.4, 3) for x, y in ((6, 6), (-6, -4), (5, -14))])
def openrosette(n=8): return rot(petal(0, -3, -90, 17, 8).edge(1.6) + L('0,-5 0,-15', 1.2), n) + ring(0, 0, 3.6, 1.4)
def parthianeagle():
    """The eagle of the Parthian bronzes and drachms: a plain coin silhouette, the eye, the edge of the wing and its long feathers, the diadem in its beak."""
    g = plain(F('eagleclosed'), .8); wing = L('-30,-24 -22,-10 -6,8 14,24 30,36', 1.4, .8) + U(*[L(f'{x},{y} {x + 14},{y + 12}', 1.1, .6) for x, y in ((-12, 4), (-4, 10), (4, 16), (12, 22))])
    diadem = (E(-43, -37, 5, 3) - E(-43, -37, 3.4, 1.6)) + L('-45,-35 -48,-27 -46,-20', 1.5, .8)
    return g - eyehole(-34, -44, 1.4, 0) - wing + diadem
def pelletrose(): return rot(C(0, -13, 5), 6) + C(0, 0, 5.4)
def persianbow(): return L('-6,-34 4,-26 6,-14 2,-4 2,4 6,14 4,26 -6,34', 3, 1.6) + Z('-6,-34 -6,34', .9) + C(2, 0, 2.4)
def pinecone(): return S('0,-22 9,-14 11,0 8,14 0,22 -8,14 -11,0 -9,-14') - scales(-12, -18, 12, 20, 6, 5, 2.6, 1.2) + R(-2, -28, 2, -22)
def pomegranate_(): return ring(0, 5, 15, 3.4) + poly('-6,-9 -7,-17 -3,-13 0,-19 3,-13 7,-17 6,-9') + U(*[C(x, y, 2.4) for x, y in ((-5, 2), (5, 2), (0, 10))])
def punic_caduceus():
    """The caduceus of the Punic stelai of Carthage: a staff whose head is two crossed snakes, a closed loop below and two horns curling inward above, with two fillets hanging at the joint."""
    head = X(L('0,-14 -9,-20 -10,-29 0,-35 10,-41 10,-49 5,-52', 3.4, 2.4) + C(5, -52, 2.2))
    return fit(Z('0,-14 0,48', 3.4) + head + X(L('-1,-12 -7,-6 -9,2 -7,10', 2, 1.2)) + R(-4, -15, 4, -11), 90, 96)
def punic_lotus(): return U(*[leaf(0, 14, a, l, w).edge(2) for a, l, w in ((-90, 34, 13), (-125, 28, 10), (-55, 28, 10))]) + leaf(-2, 14, -160, 18, 5) + leaf(2, 14, -20, 18, 5) + poly('-7,12 7,12 3,24 -3,24')
def ramserpent():
    """The ram-horned serpent of the Gaulish gods: a thick body in an S, a ram's head with a curled horn, a row of pellets along its back."""
    body = L('32,42 36,28 24,16 2,14 -14,4 -14,-10 -22,-22', 3, [5, 7, 8.6, 8.6, 8.6, 8])
    head = S('-22,-30 -30,-30 -42,-24* -44,-20 -40,-16 -26,-14 -16,-18'); horn = spiral(-24, -26, 8, 1.6, 200, -1, 3)
    return body + head - horn.fat(.9) + horn - C(-33, -24, 1.4) - U(*[C(x, y, 1.6) for x, y in ((30, 32), (16, 15), (0, 13), (-12, 2), (-15, -10))])
def ringdot(): return ring(0, 0, 18, 4) + C(0, 0, 5)
def roda():
    """The wheel of curved rays of the castros, as on the stones of Briteiros and Santa Tegra: rays that sweep round from the middle to a ring."""
    ray = S('0,-4* 7,-12 9,-24 5,-36* 2,-25 -1,-14')
    return ring(0, 0, 44, 5) + ring(0, 0, 37, 1.6) + rot(ray, 8) + C(0, 0, 4)
def roleo(): return curl('-14,20 -12,4 -2,-6', 8, 1, 1.3, 3) + leaf(-12, 6, -160, 14, 6)
def rosette12(): return rot(petal(0, -5, -90, 17, 6).edge(1.4), 12) + ring(0, 0, 5, 1.6) + C(0, 0, 2.2)
def sacredtree():
    """The Urartian sacred tree, as on the bronze helmets and belts: a bound trunk with pairs of volutes stacked up it, a palmette fan rising out of each pair, a larger fan on top."""
    trunk = R(-2.4, -14, 2.4, 40) + R(-10, 38, 10, 42)
    def fan(y, l, n): return U(*[L(f'0,{y} {l * math.sin(math.radians(a)):.1f},{y - l * math.cos(math.radians(a)):.1f}', 2, .9) for a in np.linspace(-62, 62, n)])
    def node(y, k): return X(curl(f'1,{y} {9 * k},{y - 2} {14 * k},{y - 7 * k}', 4.4 * k, 1, 1.3, 2.4, 1.8)) + R(-5, y - 1.2, 5, y + 1.2) + fan(y - 3, 13 * k, 5)
    return trunk + node(30, 1.15) + node(10, 1.05) + node(-10, .95) + fan(-14, 26, 9) + E(0, -14, 4, 2.4)
def samnitebull():
    """The bull of the Samnites, who were led to their land by a bull and put it on the coins of the Italian war: head down to charge, the eye, the dewlap and the lines of shoulder and thigh cut in, as on the coins."""
    g = vase(fit(F('bull'), 96, 70), (-36, -16)); return g - L('-18,-18 -14,-4 -18,8', 1.4, .8) - L('20,-14 16,-2 20,8', 1.4, .8)
def shook(): return curl('0,-14 0,14', 9, -1, 1.1, 4.4) + curl('0,14 0,-14', 9, -1, 1.1, 4.4)
def situla(): return S('-10,-8* 10,-8* 8,14 4,20 -4,20 -8,14') + L('-10,-8 -10,-20 0,-26 10,-20 10,-8', 1.8) - Z('-9,-2 9,-2', 1.2) - Z('-8,6 8,6', 1.2)
def spiral_(): return spiral(0, 0, 18, 2.4, 0, 1, 3)
def ssign(): return curl('0,-4 0,4', 9, 1, 1.15, 4.4, None, 9, 1, 1.15)
def stagagighiol(): return getic(F('staglie'), (-26, -18), (-2, 6, 10, 7), (16, -2, 10, 6))
def stagrunning(): return celtic(F('stagrun'), (-29, -27), (-16, 8), (16, 6))
def standinghorse():
    """The standing horse of the gold and electrum staters of Carthage: a free horse at a walk with a foreleg raised, looking right, the eye, the edge of the mane and the lines of shoulder and thigh cut in, as on the coins."""
    g = vase(fit(F('horsewalk'), 96, 90), (-33, -33))
    g = g - L('-27,-42 -20,-30 -15,-14', 1.4, .8) - L('-18,-6 -14,6 -18,14', 1.4, .8) - L('26,-6 22,6 26,14', 1.4, .8); return flip(g)
def star16(): return star(16, 22, 5)
def star8(): return star(8, 22, 7) + C(0, 0, 3)
def sunchariot():
    """The sun chariot of Trundholm: the horse on its wheels draws the sun disc, spirals on the disc."""
    horse = fit(plain(F('horsestand'), 2) - ring(-38, -26, 2.4, 1), 50, 46, -20, -2); disc = C(28, -6, 21) - C(28, -6, 18.6) + (C(28, -6, 17) - spiral(28, -6, 13, 2.2, 0, 1, 1.8)) - ring(28, -6, 17.8, .8)
    wheels = U(*[ring(x, 28, 6, 2) + Z(f'{x - 4},28 {x + 4},28', 1.4) + Z(f'{x},24 {x},32', 1.4) for x in (-34, -8, 28)])
    return horse + disc + wheels + Z('-34,20 -34,24', 2) + Z('-8,20 -8,24', 2) + Z('-8,18 28,18', 2.4) + Z('28,15 28,22', 2.4)
def target_(): return target(0, 0, 20, 2.6)
def teishebafork(): return Z('0,24 0,-10', 3) + X(Z('0,-6 8,-12 6,-18 12,-26', 2.4)) + Z('0,-10 -2,-18 2,-22 0,-30', 2.4) + R(-5, 20, 5, 24)
def threedots(): return C(0, -10, 6) + C(-9, 6, 6) + C(9, 6, 6)
def thyrsos(): return Z('0,-20 0,44', 2.6) + E(0, -29, 6.4, 11) - U(*[L(f'-7,{y} 0,{y + 3} 7,{y}', .9) for y in (-36, -31, -26, -21)]) + X(L('1,-18 8,-12 6,-2 10,6', 1.8, .8))
def tripod(): return (C(0, -14, 20) & R(-21, -14, 21, 8)) + X(ring(16, -24, 5, 2)) + X(L('-14,4 -20,30 -24,46', 3.4, 2.2)) + L('0,6 0,46', 3.4, 2.2) + R(-22, -16, 22, -12)
def trozzella(): return wheel(0, 0, 16, 4, 3.4, 4) + dots(4, 20, 3, 1, 45)
def urartubull():
    """The bull of the Urartian bronzes: the eye, a row of curls down the neck, the folds of the dewlap and the lines of shoulder and haunch, as on the Near Eastern reliefs."""
    g = F('bullwalk'); curls = U(*[spiral(x, y, 2, 1.3, 0, 1, 1) for x, y in ((-36, -16), (-31, -13), (-27, -9), (-34, -10), (-29, -5))])
    return g - eyehole(-47, -14, 1.5, 0) - (curls & g.fat(-1.5)) - L('-36,-2 -34,6 -28,12', 1.2, .7) - L('-20,-16 -24,-4 -22,8', 1.4, .8) - L('30,-14 24,-2 28,10', 1.4, .8)
def wheel_(n=4): return wheel(0, 0, 20, n, 4)
def wolfcrude(): return plain(F('wolfreal'), 2) - ring(-42, -20, 2.4, 1.1)
def zebu():
    """The humped bull of the coins of Apollodotos: the hump a half ball above the shoulders, the dewlap under the neck, the eye."""
    g = F('bullwalk') + (E(-20, -17, 9, 8) & R(-30, -30, -10, -16)) + S('-42,-6* -38,2 -32,7 -26,6 -24,0*')
    return g - eyehole(-47, -14, 1.5, 0) - L('-20,-12 -24,-2 -22,8', 1.3, .8) - L('30,-14 24,-2 28,10', 1.3, .8)
def getic(g, eye, *bands, r=1.2):
    """Getic silver: a plain body, a ring eye and bands of short hatched lines across it."""
    g = plain(g, r) - ring(*eye, 2.6, 1.1)
    return g - U(*[U(*[at(Z('0,-5 0,5', 1), x0 + i * 2.4, y0, 1, a) for i in range(n)]) for x0, y0, a, n in bands]) if bands else g
# ---------------- SECTION: KEPT -- pieces no table row uses, kept as extra symbols of their home (symbols.txt)
drawings.d['running hound'] = fit(F('hound'), 96, 80)
def border(unit, n, r=40, h=9):
    """The rows of a border whose unit is drawn here (u wide, h high, y outward), n round a ring of radius r, between two lines."""
    name = unit.__name__; borders.KINDS[name] = (0, borders.outer_up(unit)); return f'line 1.1 . 1 {name} {h}:{2 * math.pi * (r + h / 2) / n / h:.3f} . 1 line 1.1'
def u_palmettes(u, h): return u_palmette(u, h, False)
border(u_crescent, 22)      # the crescent band's
drawings.d['running wave band'] = band(u_wave, 18)
drawings.d['crescent band'] = band(u_crescent, 22)
drawings.d['small hexafoil'] = hexafoil()

TABLE = {
'Makedonia': dict(
  theme=[
    ('horseman', 'the horseman of the tetradrachms of Philip II, here after an Attic black-figure cup', lambda: fit(F('horsemanbf'), 92, 96)),
    ('goat of Aigai', 'the goat of the Argead legend of Aigai on the coins of the Macedonian kings before Philip II', lambda: fit(F('goatbf'), 96, 90)),
    ('lion', 'the lion of Amphipolis and of the Macedonian royal hunts, here in black-figure', lambda: fit(F('lionbf'), 98, 70)),
    ('Pan', 'tetradrachms of Antigonos Gonatas: Pan, the goat-legged god, here a black-figure satyr', lambda: fit(F('satyrbf'), 70, 96)),
    ('horseman in a kausia', 'tetradrachms of Philip II', lambda: horseman(True)),
    ('eagle of Perseus', 'tetradrachms of Perseus', lambda: fit(F('eagleclosed'), 70, 90)),
    ('club of Herakles', 'bronzes of Philip V', lambda: at(club(), 0, 0, 1, 30)),
  ],
  border=[
    ('wave band', 'borders of the Pella mosaics', lambda: 'wave 7'),
    ('egg and dart', 'façade of the great tomb of Vergina', lambda: border(u_eggdart, 20)),
    ('bead and reel', 'mouldings of the palace of Aigai', lambda: border(u_bead, 20)),
    ('tendril band', 'stag-hunt mosaic of Pella', lambda: border(u_ivy, 14)),
  ],
  decoration=[
    ('Argead star', 'gold larnax of Vergina', lambda: fit(F('verginasun'), 46, 46)),
    ('larnax palmette', 'gold larnax of Vergina', palmette),
    ('shield crescent', 'Macedonian bronze shields', lambda: fit(F('crescentmoon'), 40, 40)),
    ('oak leaf', 'oak wreaths of Philip V and the Vergina gold wreath', oakleaf),
    ('Argead star (before)', 'gold larnax of Vergina', star16),
    ('larnax rosette', 'gold larnax of Vergina', rosette),
    ('shield crescent (before)', 'Macedonian bronze shields', crescent),
  ]),
'Epeiros': dict(
  theme=[
    ('Molossian hound', 'silver of the Molossians: the hound standing', lambda: fit(F('houndvase'), 96, 90)),
    ('butting bull', 'didrachms of the Epirote League: the bull pushing', lambda: fit(F('bullbutting'), 98, 70)),
    ('sea-horse of Thetis', 'didrachms of Pyrrhos: Thetis on a sea-horse', lambda: fit(F('hippocamp'), 98, 80)),
    ('thunderbolt of Zeus', 'silver of the Molossians, bronzes of Pyrrhos and the Epirote League: the thunderbolt of Zeus of Dodona', fulmen),
    ('elephant of Pyrrhos (before)', 'Pyrrhos brought Indian elephants to Italy', lambda: A('elephantind')),
  ],
  border=[
    ('oak wreath band', 'oak wreath around the thunderbolt, eagle and bull of the Epirote coins', lambda: 'laurel 8:.7'),
    ('wave band', 'Greek vases and mosaics', lambda: 'wave 7'),
    ('dot band', 'beaded rims of Epirote coins', lambda: '. 1.2 dots 3.2:2.2 . 1.4 line 1.1'),
    ('anthemion band', 'palmettes and lotuses of Greek friezes and vase necks', lambda: border(u_anthemion, 13)),
  ],
  decoration=[
    ('oak leaf', 'the oak of Dodona', oakleaf),
    ('ear of corn', 'bronzes of Pyrrhos: an ear of corn', lambda: fit(F('wheatear'), 30, 48)),
    ('spearhead', 'bronzes of the Epirote League: a spearhead', lambda: fit(F('spearheadsocket'), 24, 48)),
    ('ear of corn (before)', 'bronzes of Pyrrhos: an ear of corn', lambda: fit(wheatear(), 22, 48)),
  ]),
'Koinon Hellenon': dict(
  theme=[
    ('owl of Athens', 'New Style tetradrachms of Athens', lambda: fit(F('owlathens'), 80, 92)),
    ('Pegasus of Corinth', 'the Pegasus on the staters of Corinth', lambda: fit(F('pegasusbf'), 98, 86)),
    ('rose of Rhodes', 'the rose on the coins of Rhodes', lambda: fit(F('roserhodes'), 90, 90)),
    ('olive branch', 'olive of Athena on Athenian coins', lambda: fit(F('olivebranch'), 90, 90)),
    ('Achaean monogram', 'AX on the coins of the Achaean League', monogram),
    ('Lakedaimonian lambda', 'the Λ on the shields of the Spartans', lambda_),
    ('olive branch (before)', 'olive of Athena on Athenian coins', olives),
  ],
  border=[
    ('olive wreath band', 'olive wreath around the New Style tetradrachms', lambda: 'laurel 8'),
    ('meander band', 'Athenian vases', lambda: 'key 7'),
    ('anthemion band', 'Erechtheion frieze', lambda: border(u_palmette, 14)),
    ('dentil band', 'Ionic cornices', lambda: border(u_dentil, 30)),
    ('ivy band', 'Greek vases', lambda: border(u_ivy, 14)),
  ],
  decoration=[
    ('crescent', 'the waning moon beside the owl of Athens', lambda: fit(F('crescentmoon'), 40, 40)),
    ('ivy leaf', 'Attic vases', ivyleaf),
    ('trident', 'symbol of Poseidon of the Isthmos on Corinthian staters', lambda: fit(F('tridentpos'), 34, 48)),
    ('dolphin', 'symbol on Corinthian staters', lambda: fit(F('dolphinvase_greek'), 50, 40)),
    ('crescent (before)', 'the waning moon beside the owl of Athens', crescent),
    ('trident (before)', 'symbol of Poseidon of the Isthmos on Corinthian staters', trident),
    ('dolphin (before)', 'symbol on Corinthian staters', dolphin_),
  ]),
'Arche Seleukeia': dict(
  theme=[
    ('Nike', 'tetradrachms of Seleukos I: Nike crowning a trophy, here in black-figure', lambda: fit(F('nikebf'), 98, 86)),
    ('horse', 'bronzes of Seleukos I and Antiochos I: a horse', lambda: fit(F('horsestandbf'), 96, 86)),
    ('humped bull', 'bronzes of Seleukos I', lambda: fit(F('zebuhump'), 98, 84)),
    ('tripod of Apollo', 'Seleukid bronzes', tripod),
    ('bow and quiver', 'Seleukid bronzes of Apollo', bowquiver),
    ('elephant head', 'bronzes of Seleukos I', elephanthead),
  ],
  border=[
    ('wave band', 'Seleukid architecture', lambda: 'wave 7'),
    ('band of elephants', 'the war elephants of the Seleukids, on their coins', lambda: border(u_elephant, 14, 40, 11)),
    ('bead and reel', 'Ai Khanoum mouldings', lambda: border(u_bead, 20)),
    ('egg and dart', 'Ai Khanoum capitals', lambda: border(u_eggdart, 20)),
  ],
  decoration=[
    ('laurel sprig', 'Apollo of Daphne', lambda: fit(F('laurelbranch'), 48, 40)),
    ('star', 'Seleukid coins', lambda: fit(F('star8b'), 40, 40)),
    ('palmette', 'antefixes of Ai Khanoum', palmette),
    ('crescent', 'Seleukid coins', lambda: fit(F('crescentmoon'), 40, 40)),
    ('palm branch', 'Seleukid coins: the palm of victory', lambda: fit(F('palmbranch'), 46, 46)),
    ('small anchor', 'the anchor of Seleukos', lambda: fit(D['anchor'], 30, 40)),
    ('laurel sprig (before)', 'Apollo of Daphne', sprig),
    ('star (before)', 'Seleukid coins', star8),
    ('rosette', 'Seleukid coins', rosette),
  ]),
'Ptolemaioi': dict(
  theme=[
    ('eagle of Zeus', 'the eagle on the coins of all the Ptolemies', lambda: fit(F('eagleptolemy'), 84, 96)),
    ('elephant', 'gold of Ptolemy I: Alexander in a chariot of elephants; the African elephants of the Ptolemies', lambda: fit(F('elephantafrican'), 98, 70)),
    ('eagle of Zeus (before)', 'the eagle on the coins of all the Ptolemies', lambda: fit(F('eagleptolemy'), 84, 96, 0, 0, True)),
    ('double cornucopia', 'coins of Arsinoe II', lambda: fit(doublehorn(), 90, 96)),
  ],
  border=[
    ('wave band', 'Alexandrian mosaics', lambda: 'wave 7'),
    ('bead and reel', 'Alexandrian architecture', lambda: border(u_bead, 20)),
    ('ivy band', 'ivy of Dionysos, the god of the Ptolemies (Ptolemy IV marked his followers with the ivy leaf)', lambda: border(u_ivy, 14)),
    ('dot band', 'beaded rims of Ptolemaic coins', lambda: '. 1.2 dots 3.2:2.2 . 1.4 line 1.1'),
  ],
  decoration=[
    ('palm branch', 'the palm over the shoulder of the eagle on Ptolemaic tetradrachms of Cyprus', lambda: fit(F('palmbranch'), 46, 46)),
    ('ivy leaf', 'Dionysos and Ptolemy IV', ivyleaf),
    ('ear of corn', 'the grain of Ptolemaic Egypt, on the Ptolemaic shields of the mod', lambda: fit(F('wheateartall'), 20, 48)),
    ('club (before)', 'symbol before the eagle on Ptolemaic bronzes of Tyre', lambda: fit(club(), 22, 48)),
    ('small thunderbolt', 'the thunderbolt under the Ptolemaic eagle', thunderbolt),
    ('ear of corn (before)', 'the grain of Ptolemaic Egypt, on the Ptolemaic shields of the mod', lambda: fit(wheatear(), 22, 48)),
  ]),
'Arverni': dict(
  theme=[
    ('horse', 'the horse of the Arvernian staters, here a Gaulish horse in the La Tene manner; found vector', lambda: fit(F('horsegaul'), 90, 86)),
    ('boar', 'the boar of the Gaulish war standards; found vector', lambda: fit(F('boargaul'), 98, 70)),
    ('La Tene roundel', 'whirl of trumpet scrolls in a disc, La Tene metalwork; found vector', lambda: fit(F('roundellatene'), 92, 92)),
    ('torc', 'the gold neck-ring of the Gaulish nobles; found vector', lambda: fit(F('torcsolid'), 84, 84)),
    ('triskele', 'triskele of Gaulish coins and metalwork; found vector', lambda: fit(F('triskelebold'), 92, 92)),
    ('horse of the staters', 'gold staters of the Arverni', lambda: fit(F('horsewalk'), 90, 80)),
    ('carnyx', 'boar-headed war trumpet of the Gauls; found vector', lambda: fit(F('carnyxgaul'), 60, 98)),
    ('lyre', 'Arvernian staters', lyre),
    ('chariot wheel', 'Gaulish coins', lambda: wheel(0, 0, 40, 8, 5, 8)),
  ],
  border=[
    ('pellet band', 'beaded rims of the Arvernian staters', lambda: border(u_pellet, 30)),
    ('tendril band', 'Waldalgesheim tendril of early La Tene metalwork', lambda: border(u_tendril, 14)),
    ('lyre scroll band', 'lyre scrolls of Gaulish scabbards', lambda: border(u_lyre, 16)),
    ('S-scroll band', 'La Tene metalwork', lambda: border(u_sscroll, 16)),
    ('triskele chain', 'Gaulish metalwork and coins', lambda: border(u_triskchain, 14)),
  ],
  decoration=[
    ('small triskele', 'Gaulish coins and metalwork; found vector', lambda: fit(F('triskelea'), 44, 44)),
    ('whirl', 'whirl discs of La Tene metalwork; found vector', lambda: fit(F('whirldisc'), 42, 42)),
    ('spearhead', 'the spears of the Gauls; found vector', lambda: fit(F('spearheadceltic'), 18, 48)),
    ('double spiral', 'La Tene metalwork; found vector', lambda: fit(F('spiraldouble'), 48, 48)),
    ('trumpet triskele', 'La Tene metalwork; found vector', lambda: fit(F('triskeleb'), 44, 44)),
    ('three pellets', 'Gaulish coins', threedots),
    ('pellet rosette', 'Gaulish coins', pelletrose),
    ('triskele', 'Gaulish coins', triskele),
    ('S-sign', 'the S of the Gaulish coins', ssign),
    ('small wheel', 'Gaulish coins', wheel_),
  ]),
'Aedui': dict(
  theme=[
    ('head with a torc', 'deity of the Gundestrup cauldron; found vector', lambda: fit(F('headtorc'), 90, 96)),
    ('stag of Cernunnos', 'the stag beside the antlered god of Gundestrup; found vector', lambda: fit(F('stagspiral'), 90, 96)),
    ('bull', 'the bronze bulls from Autun; found vector', lambda: fit(F('bullspiral'), 98, 72)),
    ('serpent', 'the serpent of the Gaulish gods, as on the Gundestrup cauldron; found vector', lambda: fit(F('serpentring'), 90, 90)),
    ('howling wolf', 'the wolf of the Gaulish coins; found vector', lambda: fit(F('wolfhowl'), 70, 96)),
    ('galloping horse', 'Aeduan coins: the horse in the Gaulish manner', lambda: fit(horseaedui(), 96, 80)),
    ('three-horned bull', 'bronze bulls from Autun', lambda: fit(bull3(), 96, 72)),
    ('ram-headed serpent', 'Gaulish gods', lambda: fit(ramserpent(), 90, 96)),
  ],
  border=[
    ('pellet band', 'Aeduan coins', lambda: border(u_pellet, 30)),
    ('S-stamp band', 'stamped La Tene pottery', lambda: border(u_sstamp, 22)),
    ('lozenge band', 'painted pottery of Bibracte', lambda: border(u_lozfill, 18)),
    ('zigzag band', 'painted pottery of Bibracte', lambda: border(u_zig, 18)),
    ('cable band', 'Gaulish torcs', lambda: 'plait 7.8'),
  ],
  decoration=[
    ('small triskele', 'La Tene metalwork; found vector', lambda: fit(F('triskelec'), 44, 44)),
    ('three spirals', 'La Tene metalwork; found vector', lambda: fit(F('triskeled'), 44, 44)),
    ('trumpet triskele', 'La Tene metalwork; found vector', lambda: fit(F('triskelee'), 44, 44)),
    ('whirl', 'whirl discs of La Tene metalwork; found vector', lambda: fit(F('whirldisc'), 42, 42)),
    ('small torc', 'twisted Gaulish torc; found vector', lambda: fit(F('torctwisted'), 46, 46)),
    ('small wheel', 'Aeduan coins', lambda: wheel_(6)),
    ('crescent', 'Gaulish coins', crescent),
    ('spiral', 'La Tene art', spiral_),
    ('three pellets', 'Gaulish coins', threedots),
  ]),
'Pritanoi': dict(
  theme=[
    ('horse of Uffington', 'the chalk horse on the hill of Uffington; found vector', lambda: fit(F('uffington'), 98, 80)),
    ('Celtic boar', 'boar of the British bronzes; found vector', lambda: fit(F('boarspiral'), 98, 60)),
    ('trumpet triskele', 'the triskeles of the British bronzes, as the plaque of Llyn Cerrig Bach; found vector', lambda: fit(F('triskeleopen'), 92, 92)),
    ('twisted torc', 'the twisted gold torcs of Snettisham; found vector', lambda: fit(F('torcbuffers'), 84, 84)),
    ('Snettisham torc', 'gold torc of Snettisham', bigtorc),
    ('Celtic boar (before)', 'boar of a Celtic bronze, traced from the original', lambda: fit(F('celticboar'), 96, 96)),
    ('Desborough mirror', 'bronze mirror of Desborough', mirror),
  ],
  border=[
    ('trumpet scroll band', 'British La Tene metalwork', lambda: border(u_trumpet, 14)),
    ('basketry band', 'hatching of the British mirrors', lambda: border(u_basket, 18)),
    ('broken-backed scroll band', 'the Torrs and Witham bronzes', lambda: border(u_brokenback, 12)),
    ('compass arcs band', 'compass-drawn arcs of the British mirrors', lambda: border(u_arcs, 16)),
    ('lyre loop band', 'British mirrors', lambda: border(u_lyre, 16)),
  ],
  decoration=[
    ('small triskele', 'British metalwork; found vector', lambda: fit(F('triskelee'), 44, 44)),
    ('three spirals', 'British metalwork; found vector', lambda: fit(F('triskelef'), 44, 44)),
    ('double spiral', 'British metalwork; found vector', lambda: fit(F('spiraldouble'), 48, 48)),
    ('whirl', 'whirl discs of British metalwork; found vector', lambda: fit(F('whirldisc'), 42, 42)),
    ('spearhead', 'the spears of the Britons; found vector', lambda: fit(F('spearheadceltic'), 18, 48)),
    ('enamel roundel', 'red enamel studs of British shields', lambda: ring(0, 0, 18, 4) + R(-2, -16, 2, 16) + R(-16, -2, 16, 2)),
    ('lyre loops', 'British mirrors', lyreloops),
    ('small triskele (before)', 'British metalwork', triskele),
    ('three rings', 'British metalwork', lambda: U(*[ring(x, y, 7, 2.4) for x, y in ((0, -9), (-8, 6), (8, 6))])),
  ]),
'Getai': dict(
  theme=[
    ('eagle', 'the bird of prey of the Getic helmets of Agighiol and Peretu; found vector', lambda: fit(F('eagleancient'), 84, 96)),
    ('lying horse', 'horses of the Getic silver, in the animal style; found vector', lambda: fit(F('horselying'), 98, 60)),
    ('stag of Agighiol', 'silver of Agighiol, in the Getic manner', lambda: fit(stagagighiol(), 96, 90)),
  ],
  border=[
    ('hatched triangles', 'Getic silver', lambda: border(u_hatch, 22)),
    ('zigzag band', 'Getic pottery', lambda: border(u_zig, 18)),
    ('lozenge chain', 'Getic silver', lambda: border(u_lozenge, 18)),
    ('cable band', 'Getic silver', lambda: 'plait 7.8'),
    ('eye band', 'apotropaic eyes of the Getic helmets', lambda: border(u_eyes, 14)),
  ],
  decoration=[
    ('sun', 'the sun of the Getic and Dacian sanctuaries; found vector', lambda: fit(F('sunrays'), 46, 46)),
    ('rosette', 'rosettes of the silver of Agighiol; found vector', lambda: fit(F('rosettegreek'), 44, 44)),
    ('rosette (before)', 'silver of Agighiol', rosette),
    ('eye', 'Getic helmets', eye_),
    ('spiral', 'Getic silver', spiral_),
    ('lozenge', 'Getic silver', lozenge),
    ('sun (before)', 'Getic silver', sun),
  ]),
'Pontos': dict(
  theme=[
    ('Pegasos', 'tetradrachms of Mithridates VI; found vector', lambda: fit(F('pegasusgreek'), 96, 90)),
    ('grazing stag', 'tetradrachms of Mithridates VI; found vector', lambda: fit(staggrazing(), 98, 90)),
    ('gorgoneion', 'bronzes of Amisos: the gorgon on the aegis; found vector', lambda: fit(F('gorgoneion'), 92, 92)),
    ('Nike', 'bronzes of Amisos: Nike with a wreath; found vector', lambda: fit(F('nikegreek'), 96, 90)),
    ('Pegasos (before)', 'tetradrachms of Mithridates VI', lambda: fit(pegasus(), 100, 90)),
    ('grazing stag (before)', 'tetradrachms of Mithridates VI', lambda: fit(staggrazing(), 98, 90)),
  ],
  border=[
    ('ivy band', 'ivy wreath around the tetradrachms of Mithridates VI', lambda: border(u_ivy, 14)),
    ('bead band', 'beaded rims of Pontic coins', lambda: border(u_bead, 20)),
    ('egg and dart', 'Pontic architecture', lambda: border(u_eggdart, 20)),
    ('wave band', 'Pontic mosaics', lambda: 'wave 7'),
    ('star and crescent band', 'the royal star and crescent of the Pontic kings, repeated', lambda: border(u_starmoon, 14)),
  ],
  decoration=[
    ('eight-ray star', 'the star of the Pontic kings; found vector', lambda: fit(F('star8incised'), 46, 46)),
    ('crescent with a star', 'the royal badge of Pontos; found vector', lambda: fit(F('starcrescent'), 40, 46)),
    ('ivy leaf', 'Dionysos on Pontic coins; found vector', ivyleaf),
    ('bunch of grapes', 'bronzes of Amisos; found vector', grapes),
    ('dolphin', 'the eagle on a dolphin of the coins of Sinope; found vector', lambda: fit(F('dolphinstylized'), 50, 22)),
    ('eight-ray star (before)', 'Pontic royal star', star8),
    ('crescent', 'Pontic coins', crescent),
    ('ivy leaf (before)', 'Dionysos on Pontic coins', ivyleaf),
    ('bunch of grapes (before)', 'bronzes of Amisos', grapes),
    ('thyrsos', 'Pontic bronzes: panther and thyrsos', thyrsos),
  ]),
'Hayasdan': dict(
  theme=[
    ('lion of Urartu', 'striding lions of the Urartian bronzes, in the Assyrian manner; found vector', lambda: fit(F('lionassyrian'), 98, 80)),
    ('sacred tree', 'the sacred tree of the Urartian bronze helmets and belts; found vector', lambda: fit(F('treeassyrian'), 90, 96)),
    ('war chariot', 'chariots of the Urartian bronze belts and quivers; found vector', lambda: fit(F('chariotassyrian'), 98, 80)),
    ('winged griffin', 'griffin-demons of the Urartian bronzes; found vector', lambda: fit(F('griffinassyrian'), 96, 90)),
    ('Artaxiad eagle', 'coins of the Artaxiad kings', lambda: A('eagleartaxiad')),
    ('lion of Urartu (before)', 'Urartian bronzes', lambda: fit(lion(), 98, 74)),
    ('bull of Urartu', 'bronze bulls of the Urartian belts and cauldrons', lambda: fit(urartubull(), 96, 90)),
    ('winged sun disc', 'the winged disc of Urartian seals and bronzes, taken over from Assyria', lambda: A('wingeddiscassyrian')),
    ('sacred tree (before)', 'Urartian bronze helmets and belts', lambda: fit(sacredtree(), 90, 96)),
  ],
  border=[
    ('stepped merlons', 'bronze model of a fortress from Toprakkale', lambda: border(u_merlon, 18)),
    ('lion frieze', 'rows of lions on the bronze shields of Argishti I and Sarduri II from Karmir Blur', lambda: border(u_lion, 12, 38, 11)),
    ('rosette band', 'Urartian bronze belts', lambda: border(u_rosette, 20)),
    ('cable band', 'Urartian bronze belts', lambda: 'plait 7.8'),
    ('dot band', 'dotted border of the Artaxiad coins', lambda: '. 1.2 dots 3.2:2.2 . 1.4 line 1.1'),
  ],
  decoration=[
    ('eight-ray star', 'tiara of Tigranes the Great; found vector', lambda: fit(F('star8solid'), 46, 46)),
    ('rosette', 'Urartian bronze belts; found vector', lambda: fit(F('rosettegreek'), 44, 44)),
    ('pomegranate', 'the pomegranate of Armenia; found vector', lambda: fit(F('pomegranatepersian'), 40, 44)),
    ('bunch of grapes', 'the vineyards of the Urartian kings; found vector', grapes),
    ('sun', 'Shivini, the sun god of Urartu; found vector', lambda: fit(F('sunrays'), 46, 46)),
    ('eight-ray star (before)', 'tiara of Tigranes the Great', star8),
    ('rosette (before)', 'Urartian bronze belts', openrosette),
    ('pine cone', 'the cone held by the winged spirits of the Urartian bronzes', pinecone),
    ('bucket', 'the bucket held by the winged spirits of the Urartian bronzes', situla),
    ('lightning fork', 'the lightning of Teisheba, storm god of Urartu', teishebafork),
  ]),
'Swêboz': dict(
  theme=[
    ('war ship', 'crewed ship of the northern rock carvings, the tradition of the Hjortspring boat; found vector', lambda: fit(F('shipfigures'), 98, 64)),
    ('warrior', 'armed man of the northern rock carvings; found vector', lambda: fit(F('warriorrock'), 70, 96)),
    ('bird of prey', 'bird of prey of the Germanic brooches; found vector', lambda: fit(F('falconbrooch'), 90, 94)),
    ('war ship (before)', 'crewed ship of the northern rock carvings, the tradition of the Hjortspring boat; found vector', lambda: fit(F('shiprock'), 98, 60)),
    ('aurochs', 'Caesar: the Germans hunt the aurochs for its horns', lambda: fit(aurochscrude(), 96, 80)),
    ('sun chariot', 'the sun chariot of Trundholm', lambda: fit(sunchariot(), 98, 80)),
    ('wolf', 'the wolf of the northern forests', lambda: fit(wolfcrude(), 96, 80)),
  ],
  border=[
    ('wolf teeth', 'Jastorf pottery', lambda: 'line 1 . .4 teeth 5 . .8 ^teeth 5 . .4 line 1'),
    ('fingertip band', 'fingertip dimples on the rims of Jastorf pots', lambda: border(u_fingertip, 24)),
    ('zigzag band', 'Jastorf pottery', lambda: border(u_zig, 18)),
    ('hatched triangles', 'Jastorf pottery', lambda: border(u_hatch, 22)),
    ('ring and dot band', 'Germanic bronzes', lambda: border(u_ringdot, 22)),
  ],
  decoration=[
    ('framea', 'Tacitus: the Germans\' short spear; found vector', lambda: fit(F('spearheadceltic'), 18, 48)),
    ('arrow sign', 'the arrow of the god Tiwaz; found vector', lambda: fit(F('arrowtiwaz'), 40, 46)),
    ('double spiral', 'Nordic bronzes; found vector', lambda: fit(F('spiraldouble'), 48, 48)),
    ('small triskele', 'triskeles of the northern picture stones; found vector', lambda: fit(F('triskelef'), 44, 44)),
    ('whirl', 'whirl discs of the northern picture stones; found vector', lambda: fit(F('whirldisc'), 42, 42)),
    ('sun cross', 'Germanic bronzes', wheel_),
    ('crown neck-ring', 'crown neck-rings of the Jastorf culture', crownring),
    ('double spiral (before)', 'Nordic bronzes', doublespiral),
    ('ring and dot', 'Germanic bronzes', ringdot),
    ('crescent', 'Germanic bronzes', crescent),
  ]),
'Lusotannan': dict(
  theme=[
    ('horse of Lusitania', 'the horses of the Lusitanians, in the Celtic manner of the north-west; found vector', lambda: fit(F('horseceltic'), 96, 90)),
    ('hexafoil rosette', 'the hexafoil rosettes of the castro stones (Citania de Briteiros, Sanfins); found vector', lambda: fit(F('hexafoil'), 90, 90)),
    ('wheel of curved rays', 'the swirling rosettes of the castro stones (Santa Tegra, Briteiros); found vector', lambda: fit(F('swirlrosette'), 90, 90)),
    ('four spirals', 'linked spirals of the castro stones; found vector', lambda: fit(F('quadspiral'), 90, 90)),
    ('triskele', 'the triskeles of the castro stones and Gallaecian gold; found vector', lambda: fit(F('triskelespiral'), 90, 90)),
    ('Gallaecian torc', 'gold torcs of the castros', castrotorc),
    ('wheel of curved rays (before)', 'carved stones of the castros: Citânia de Briteiros, Santa Tegra', roda),
  ],
  border=[
    ('rope band', 'rope mouldings of the castros of Briteiros and Sanfins', lambda: border(u_rope, 30)),
    ('S-scroll band', 'carved lintels of the castros', lambda: border(u_sscroll, 16)),
    ('herringbone band', 'castro pottery and stones: the espiga', lambda: border(u_herring, 24)),
    ('ring and dot band', 'stamped circles of castro pottery', lambda: border(u_ringdot, 22)),
    ('interlace band', 'carved stones of Citânia de Briteiros', lambda: 'plait 10.4:2'),
  ],
  decoration=[
    ('spiral', 'castro stones; found vector', lambda: fit(F('spiralfound'), 46, 46)),
    ('Solomon knot', 'the interlace of the castro stones of Briteiros; found vector', lambda: fit(F('solomonknot'), 46, 46)),
    ('ring and dot', 'castro pottery stamps; found vector', lambda: fit(F('ringdotfound'), 46, 46)),
    ('curved cross', 'the curved four-armed crosses of the castro stones; found vector', lambda: fit(F('curvedcross'), 46, 46)),
    ('moon earring', 'the crescent gold arracadas of the castros; found vector', lambda: fit(F('crescentfound'), 40, 46)),
    ('triskele', 'castro stones', triskele),
    ('ring and dot (before)', 'castro pottery stamps', ringdot),
    ('spiral (before)', 'castro stones', spiral_),
    ('double spiral', 'S stamps of castro pottery', castro_sstamp),
    ('moon earring (before)', 'gold arracadas of the castros (Laias, Recadiña)', arracada),
  ]),
'Carthage': dict(
  theme=[
    ('sign of Tanit', 'Punic stelai; found vector', lambda: fit(F('tanitsign'), 80, 96)),
    ('war elephant', 'the elephants of Hannibal and the Barcids; found vector', lambda: fit(F('warelephant'), 90, 96)),
    ('lion', 'the striding lion of the Siculo-Punic coins; found vector in the Greek vase manner', lambda: fit(F('lionblackfigure'), 98, 70)),
    ('sign of Tanit (before)', 'Punic stelai', tanitsign),
    ('disc and crescent', 'Punic stelai', disccrescent),
    ('caduceus', 'stelai of the tophet of Carthage', punic_caduceus),
    ('standing horse (before)', 'gold and electrum staters of Carthage', standinghorse),
  ],
  border=[
    ('lotus and bud', 'Phoenician ivories and bronze bowls', lambda: border(u_lotusbud, 12)),
    ('egg and dart', 'cornices of the Punic stelai', lambda: border(u_eggdart, 20)),
    ('zigzag and dots', 'painted ostrich eggs of the Punic tombs', lambda: border(u_eggzig, 18)),
    ('dot band', 'beaded rims of Punic coins', lambda: '. 1.2 dots 3.2:2.2 . 1.4 line 1.1'),
    ('cable band', 'Punic stelai', lambda: 'plait 7.8'),
  ],
  decoration=[
    ('pomegranate', 'Punic stelai; found vector', lambda: fit(F('pomegranatefound'), 42, 46)),
    ('dolphin', 'Siculo-Punic coins; found vector in the Greek vase manner', lambda: fit(F('dolphinvase'), 50, 36)),
    ('crescent', 'the crescent over the disc on Punic stelai; found vector', lambda: fit(F('crescentfound'), 40, 46)),
    ('star', 'Punic coins; found vector', lambda: fit(F('star8found'), 44, 44)),
    ('raised hand (before)', 'stelai of the tophet: the open right hand', raisedhand),
    ('lotus flower', 'Punic stelai', punic_lotus),
    ('pomegranate (before)', 'Punic stelai', pomegranate_),
    ('star (before)', 'Punic coins', star8),
  ]),
'Rome': dict(
  theme=[
    ('fasces', 'rods and axe of the magistrates', lambda: fit(F('fasces'), 90, 96)),
    ('head of Janus', 'bronze asses: the two-faced Janus', lambda: fit(F('janus'), 90, 96)),
    ('Dioskouroi on horseback', 'early denarii: the twins riding', lambda: D['two riders']),
    ('oak band', 'the civic crown of oak leaves', oakband),
  ],
  border=[
    ('laurel band', 'laurel wreaths on Roman coins', lambda: 'laurel 8'),
    ('egg and dart', 'Roman temples', lambda: border(u_eggdart, 20)),
    ('bead and reel', 'Roman temples', lambda: border(u_bead, 20)),
    ('dentil band', 'Roman cornices', lambda: border(u_dentil, 30)),
  ],
  decoration=[
    ('laurel wreath', 'the wreath of the triumphing general; found vector', lambda: fit(F('laurelwreath'), 48, 44)),
    ('jug', 'the sacrificial jug on denarii; found vector', lambda: fit(F('jugfound'), 40, 46)),
    ('trident', 'the trident of Neptune on denarii; found vector', lambda: fit(F('tridentfound'), 40, 48)),
    ('Dioskouroi star', 'stars over the twins on denarii; found vector', lambda: fit(F('star8found'), 44, 44)),
    ('ear of wheat', 'Roman coins; found vector', lambda: fit(F('wheatearfound'), 34, 48)),
    ('lituus', 'the augur\'s staff on denarii', lituus),
    ('jug (before)', 'the sacrificial jug on denarii', jug),
    ('small thunderbolt', 'Jupiter on Roman shields', thunderbolt),
    ('Dioskouroi star (before)', 'stars over the twins on denarii', star8),
    ('ear of wheat (before)', 'Roman coins', wheatear),
  ]),
'Baktria': dict(
  theme=[
    ('archer', 'Apollo with bow and arrow on the coins of Apollodotos I, here a black-figure archer', lambda: fit(F('archerbf'), 86, 96)),
    ('elephant (before)', 'square coins of Apollodotos I', lambda: fit(elephantcoin(), 96, 86)),
    ('humped bull (before)', 'square coins of Apollodotos I', lambda: fit(zebu(), 96, 70)),
  ],
  border=[
    ('meander band', 'Ai Khanoum', lambda: 'key 7'),
    ('bead and reel', 'mouldings of Ai Khanoum', lambda: border(u_bead, 20)),
    ('egg and dart', 'Ionic capitals of Ai Khanoum', lambda: border(u_eggdart, 20)),
    ('tongue band', 'mouldings of Ai Khanoum', lambda: border(u_tongue, 24)),
    ('dentil band', 'cornices of Ai Khanoum', lambda: border(u_dentil, 30)),
  ],
  decoration=[
    ('star', 'stars over the caps of the Dioskouroi on the coins of Eukratides I', lambda: fit(F('star8solid_greek'), 40, 40)),
    ('lotus flower', 'Indo-Greek coins', lambda: fit(F('lotusflower'), 48, 36)),
    ('palm branch', 'palms beside the caps of the Dioskouroi on the coins of Eukratides I', lambda: fit(F('palmbranch'), 46, 46)),
    ('trident', 'coins of Antimachos I: the trident of Poseidon', lambda: fit(F('tridenticon'), 30, 48)),
    ('star (before)', 'stars over the caps of the Dioskouroi on the coins of Eukratides I', star8),
    ('palm branch (before)', 'palms beside the caps of the Dioskouroi on the coins of Eukratides I', palmbranch),
    ('small thunderbolt', 'coins of Diodotos', thunderbolt),
    ('arrow', 'the arrow of Apollo on the coins of Apollodotos I', arrow_),
  ]),
'Pahlava': dict(
  theme=[
    ('griffin', 'griffin protomes of the ivory rhyta of Old Nisa; found vector', lambda: fit(F('gryphonpersian'), 98, 84)),
    ('Parthian eagle (before)', 'the eagle of the Parthian bronzes, with the diadem of the kings', lambda: fit(parthianeagle(), 80, 96)),
    ('cataphract', 'the armoured rider scratched on a wall of Dura-Europos', lambda: fit(cataphract(), 100, 90)),
    ('horse of the Parthian bronzes', 'Parthian bronze coins', lambda: fit(horseparthian(), 96, 90)),
  ],
  border=[
    ('stepped merlons', 'crenellations of Hatra and Old Nisa', lambda: border(u_merlon, 18)),
    ('vine scroll', 'vine friezes of Hatra and of Parthian stucco', lambda: border(u_vine, 12)),
    ('bead band', 'beaded border of the Parthian drachms', lambda: border(u_bead, 20)),
    ('rosette band', 'Parthian stucco of Seleucia on the Tigris', lambda: border(u_rosette, 20)),
    ('cable band', 'Parthian stucco of Assur', lambda: 'plait 7.8'),
  ],
  decoration=[
    ('arrow', 'the arrows of the Parthian horse archers; found vector', lambda: fit(F('arrowpersian'), 46, 46)),
    ('star and crescent', 'star and crescent before the king on Parthian coins; found vector', lambda: fit(F('starcrescent'), 40, 46)),
    ('eight-ray star', 'star before the king on Parthian coins; found vector', lambda: fit(F('star8incised'), 46, 46)),
    ('date palm', 'the palms of Parthian Mesopotamia; found vector', lambda: fit(F('palmtree'), 40, 46)),
    ('bunch of grapes', 'vine friezes of Hatra; found vector', grapes),
    ('eight-ray star (before)', 'star before the king on Parthian coins', star8),
    ('crescent', 'crescent before the king on Parthian coins', crescent),
    ('diadem', 'the diadem of the Arsacid kings', diadem),
    ('vine leaf', 'vine friezes of Hatra', vineleaf),
    ('arrow (before)', 'the arrows of the Parthian horse archers', arrow_),
  ]),
'hellenic': dict(
  theme=[
    ('caduceus of Hermes', 'Greek coins', lambda: fit(F('caduceus'), 50, 96)),
  ],
  border=[
    ('meander band', 'Greek vases', lambda: 'key 7'),
    ('wave band', 'Greek vases', lambda: 'wave 7'),
    ('egg and dart', 'Ionic mouldings', lambda: border(u_eggdart, 20)),
    ('tongue band', 'the tongues on the shoulders and lips of black-figure vases', lambda: border(u_tongue, 26)),
    ('anthemion band (before)', 'Greek friezes', lambda: border(u_palmette, 14)),
  ],
  decoration=[
    ('palmette', 'Greek vases', palmette),
    ('ivy leaf', 'Greek vases', ivyleaf),
    ('star', 'hoplite shield device on Greek vases', lambda: fit(F('star8solid_greek'), 40, 40)),
    ('dolphin', 'hoplite shield device on Greek vases and Greek coins', lambda: fit(F('dolphinstyl'), 50, 30)),
    ('scorpion (before)', 'hoplite shield device on Greek vases', scorpion),
    ('star (before)', 'hoplite shield device on Greek vases', star8),
    ('dolphin (before)', 'Greek coins', dolphin_),
  ]),
'celtic': dict(
  theme=[
    ('triskele disc', 'triple spiral of La Tene metalwork; found vector', lambda: fit(F('triskeledisc'), 92, 92)),
    ('stag', 'the stag of Celtic gods and coins; found vector', lambda: fit(F('stagknot'), 86, 98)),
    ('boar', 'boar figures of the Celts, as the bronze boar of Neuvy-en-Sullias; found vector', lambda: fit(F('boarsmall'), 98, 60)),
    ('triskelion', 'La Tene metalwork', lambda: fit(triskele(), 90, 90)),
    ('wheel of Taranis', 'Celtic wheel god', lambda: wheel(0, 0, 40, 6, 5, 8)),
    ('stag (before)', 'leaping stag of La Tene art', lambda: fit(stagrunning(), 96, 90)),
    ('leaping stag', 'animal-style leaping stag; found vector (his picture)', lambda: fit(F('staganimal'), 94, 96)),
  ],
  border=[
    ('triskele chain', 'linked triskeles of La Tene metalwork', lambda: border(u_triskchain, 14)),
    ('tendril band', 'Waldalgesheim tendril of La Tene metalwork', lambda: border(u_tendril, 14)),
    ('S-scroll band', 'S-scrolls of La Tene metalwork', lambda: border(u_sscroll, 16)),
    ('lyre band', 'lyre scrolls of La Tene scabbards', lambda: border(u_lyre, 16)),
    ('comma band', 'swelling commas of La Tene scabbards', lambda: border(u_comma, 16)),
    ('S-scroll band (before)', 'La Tene metalwork', lambda: border(u_sscroll, 16)),
    ('running spirals', 'La Tene metalwork', lambda: border(u_spiral, 14)),
    ('pellet band', 'Celtic coins', lambda: border(u_pellet, 30)),
    ('cable band', 'Celtic torcs', lambda: 'plait 7.8'),
    ('cable ring', 'his picture: Celtic knot set, drawn as two strands woven over and under', lambda: 'line 1.4 . .8 plait 11 . .8 line 1.4'),
  ],
  decoration=[
    ('small torc', 'Celtic buffer torc; found vector', lambda: fit(F('torcbuffer'), 46, 46)),
    ('small triskele', 'Celtic metalwork; found vector', lambda: fit(F('triskeleg'), 44, 44)),
    ('three spirals', 'Celtic metalwork; found vector', lambda: fit(F('triskeleh'), 44, 44)),
    ('double spiral', 'Celtic metalwork; found vector', lambda: fit(F('spiraldouble'), 48, 48)),
    ('triskele', 'Celtic metalwork', triskele),
    ('lyre scroll', 'lyre scrolls of La Tene scabbards', lyrescroll),
    ('ring and dot', 'Celtic bronzes', ringdot),
    ('three pellets', 'Celtic coins', threedots),
    ('spiral roundel', 'his picture: Celtic knot set', lambda: fit(F('ckspiralroundel'), 40, 40)),
    ('four-cornered knot', 'his picture: Celtic knot set', lambda: fit(F('ckfourcorneredknot'), 40, 40)),
    ('square knot', 'his picture: Celtic knot set', lambda: fit(F('cksquareknot'), 40, 40)),
    ('knot wheel', 'his picture: Celtic knot set', lambda: fit(F('ckknotwheel'), 40, 40)),
    ('knot disc', 'his picture: Celtic knot set', lambda: fit(F('ckknotdisc'), 40, 40)),
    ('awen', 'his picture: Celtic knot set', lambda: fit(F('ckawen'), 40, 40)),
    ('spiral triskele', 'his picture: Celtic knot set', lambda: fit(F('cktriskele'), 40, 40)),
    ('cross knot', 'his picture: Celtic knot set', lambda: fit(F('ckcrossknot'), 40, 40)),
    ('triquetra', 'his picture: Celtic knot set', lambda: fit(F('cktriquetra'), 40, 40)),
    ('knotted triquetra', 'his picture: Celtic knot set', lambda: fit(F('ckknottedtriquetra'), 40, 40)),
    ('shield knot', 'his picture: Celtic knot set', lambda: fit(F('ckshieldknot'), 40, 40)),
  ]),
'thracian': dict(
  theme=[
    ('rhyton', 'horn rhyton with a beast protome, as the gold rhyta of Panagyurishte; found vector', lambda: fit(F('rhyton'), 96, 90)),
    ('griffin seizing a stag', 'animal-style silver of the Thracians and their steppe neighbours; found vector', lambda: fit(F('griffinstag'), 98, 70)),
    ('Thracian horseman (before)', 'the riding hero of Thrace', lambda: horseman(False)),
    ('eagle with a snake', 'coins of the Odrysian king Sparadokos', lambda: fit(eaglesnake(), 90, 96)),
  ],
  border=[
    ('bead band', 'beaded frames of the silver plaques of Letnitsa', lambda: border(u_pellet, 30)),
    ('cable band', 'twisted frames of the silver plaques of Letnitsa', lambda: border(u_rope, 28)),
    ('hooked spirals', 'spirals of the Thracian and Dacian silver', lambda: border(u_hooks, 14)),
    ('lobed band', 'lobes round the silver phalerae and phialai of Thrace', lambda: border(u_tongue, 24)),
    ('concentric circles band', 'stamped pottery of the Thracian Iron Age', lambda: border(u_stampcircles, 20)),
    ('S-spiral stamps', 'stamped pottery of the Thracian Iron Age', lambda: border(u_sstamp, 22)),
    ('zigzag band', 'Thracian pottery', lambda: border(u_zig, 18)),
    ('hooked spirals (before)', 'Thracian silver', lambda: border(u_hooks, 14)),
    ('lozenge chain', 'Thracian silver', lambda: border(u_lozenge, 18)),
  ],
  decoration=[
    ('rosette', 'rosettes of the Thracian silver; found vector', lambda: fit(F('rosettegreek'), 44, 44)),
    ('rosette (before)', 'Thracian silver', rosette),
    ('stamped circles', 'stamped pottery of the Thracian Iron Age', circles),
    ('spiral', 'Thracian silver', spiral_),
    ('lozenge', 'Thracian silver', lozenge),
    ('crescent', 'Thracian silver', crescent),
  ]),
'eastern': dict(
  theme=[
    ('winged disc', 'Ahuramazda in the winged disc, reliefs of Persepolis and Behistun; found vector', lambda: A('wingeddiscpersian')),
    ('winged lion-griffin', 'horned lion-griffins of the glazed bricks of Susa and of Achaemenid seals; found vector', lambda: fit(F('liongriffin'), 98, 74)),
    ('bull-man', 'the winged bull-men of the Gate of All Nations at Persepolis; found vector', lambda: fit(F('lamassu'), 98, 84)),
    ('winged disc (before)', 'Ahuramazda in the winged disc, reliefs of Persepolis and Behistun', lambda: A('wingeddiscpersian')),
    ('lion of Persepolis', 'lions of the Apadana reliefs of Persepolis', lambda: fit(lionpersepolis(), 98, 74)),
  ],
  border=[
    ('rosette band', 'rows of twelve-petal rosettes framing the Persepolis reliefs', lambda: border(u_rosette12, 20)),
    ('stepped merlons', 'parapets of Persepolis', lambda: border(u_merlon, 18)),
    ('lotus and bud', 'Apadana reliefs of Persepolis', lambda: border(u_lotusbud, 12)),
    ('cypress band', 'cypresses between the delegations on the Apadana stairs', lambda: border(u_cypress, 24)),
    ('leaf fringe', 'the row of pointed leaves crowning the Persepolis panels', lambda: border(u_fringe, 22)),
    ('bead band', 'granulated gold of the Oxus Treasure', lambda: border(u_bead, 20)),
  ],
  decoration=[
    ('lotus flower', 'Persepolis reliefs; found vector', lambda: fit(F('lotuspersian'), 46, 46)),
    ('pomegranate', 'the pomegranates on the spears of the Immortals; found vector', lambda: fit(F('pomegranatepersian'), 40, 44)),
    ('date palm', 'palms on Achaemenid seals; found vector', lambda: fit(F('palmtree'), 40, 46)),
    ('pomegranate tree', 'the pomegranate of Persian gardens; found vector', lambda: fit(F('pomegranatetree'), 44, 46)),
    ('twelve-petal rosette', 'Persepolis reliefs', rosette12),
    ('bow', 'the bow of the king on the gold darics', persianbow),
    ('eight-ray star', 'Achaemenid seals', star8),
  ]),
'germanic': dict(
  theme=[
    ('eagle brooch', 'the garnet eagle brooches of the Goths; found vector', lambda: fit(F('eaglecloisonne'), 70, 98)),
    ('ship with suns', 'ship and sun discs of the northern rock carvings; found vector', lambda: fit(F('shipsuns'), 96, 80)),
    ('sun man', 'man with a sun head, northern rock carvings; found vector', lambda: fit(F('sunman'), 70, 96)),
    ('sacred white horse', 'Tacitus: white horses kept in the sacred groves', lambda: fit(horsewhite(), 96, 90)),
    ('mask between serpents', 'his picture; Germanic mask and serpents', lambda: fit(F('maskserpents'), 92, 96)),
    ('intertwined beasts', 'his picture; Germanic animal style', lambda: fit(F('serpentsintertwined'), 60, 96)),
    ('Style I beast', 'his picture; Germanic animal style', lambda: fit(F('beaststyleibody'), 96, 74)),
    ('roundel of knotted beasts', 'his picture; Germanic animal style', lambda: fit(F('roundelknot'), 92, 92)),
    ('crouching beast', 'his picture; Germanic animal style', lambda: fit(F('friezebeast'), 98, 30)),
    ('roundel with a man and a beast', 'his picture; Germanic animal style', lambda: fit(F('roundelmanbeast'), 92, 96)),
  ],
  border=[
    ('ribbon interlace', 'two-strand interlace of Germanic animal ornament', lambda: 'plait 7.8'),
    ('bird heads', 'bird heads of the Germanic animal style', lambda: border(u_birdhead, 14)),
    ('garnet cells', 'stepped garnet cells of Germanic cloisonne', lambda: border(u_cells, 18)),
    ('ring and dot band', 'stamped rings of Germanic bronzes', lambda: border(u_ringdot, 22)),
    ('running spirals', 'running spirals of the Nordic bronzes', lambda: border(u_nordicspiral, 13)),
    ('wolf teeth', 'Germanic pottery', lambda: 'line 1 . .4 teeth 5 . .8 ^teeth 5 . .4 line 1'),
    ('ring and dot band (before)', 'Germanic bronzes', lambda: border(u_ringdot, 22)),
    ('zigzag band', 'Germanic pottery', lambda: border(u_zig, 18)),
    ('cable band', 'Germanic bronzes', lambda: 'plait 7.8'),
    ('herringbone band', 'Germanic pottery', lambda: border(u_herringpot, 18)),
  ],
  decoration=[
    ('arrow sign', 'the arrow of the god Tiwaz; found vector', lambda: fit(F('arrowtiwaz'), 40, 46)),
    ('double spiral', 'Nordic bronzes; found vector', lambda: fit(F('spiraldouble'), 48, 48)),
    ('whirl', 'whirl discs of the northern picture stones; found vector', lambda: fit(F('whirldisc'), 42, 42)),
    ('spearhead', 'Tacitus: the Germans\' short spear; found vector', lambda: fit(F('spearheadceltic'), 18, 48)),
    ('small triskele', 'triskeles of the northern picture stones; found vector', lambda: fit(F('triskelec'), 44, 44)),
    ('sun wheel', 'Germanic bronzes', wheel_),
    ('ring and dot', 'Germanic bronzes', ringdot),
    ('S-hook', 'S-shaped belt hooks of Germanic graves', shook),
    ('crescent', 'Germanic bronzes', crescent),
    ('lozenge', 'Germanic pottery', lozenge),
    ('sun rosette', 'his picture; Germanic animal style', lambda: fit(F('sunrosettegerm'), 40, 40)),
    ('three-leaf sign', 'his picture; Germanic animal style', lambda: fit(F('trefoilgerm'), 34, 34)),
  ]),
'iberian': dict(
  theme=[
    ('bull with a man\'s head', 'the man-headed bull of Balazote; found vector', lambda: fit(F('bullmanhead'), 98, 70)),
    ('boar', 'the stone boars of the Iberian sanctuaries and the verracos of the meseta; found vector in the Greek vase manner', lambda: fit(F('boarblackfigure'), 98, 60)),
  ],
  border=[
    ('half circles band', 'concentric half circles of Iberian painted pots', lambda: border(u_semicircles, 18)),
    ('circles band', 'concentric circles of Iberian painted pots', lambda: border(u_circles, 22)),
    ('hatched triangles', 'Iberian painted pots', lambda: border(u_hatch, 22)),
    ('wavy lines band', 'bands of wavy lines on Iberian painted pots', lambda: 'waves 4.4 . .6 waves 4.4'),
    ('hanging waves band', 'the melenas of Iberian painted pots', lambda: border(u_melena, 14)),
  ],
  decoration=[
    ('concentric half circles', 'Iberian painted pots; found vector', lambda: fit(F('semicircles'), 48, 38)),
    ('rosette', 'rosettes of the painted vases of Liria; found vector', lambda: fit(F('rosette8'), 46, 46)),
    ('ivy leaves', 'painted vases of Liria; found vector', lambda: fit(F('ivyfound'), 42, 48)),
    ('tendril', 'painted vases of Liria', roleo),
    ('spiral', 'Iberian painted pots', spiral_),
    ('concentric circles', 'Iberian painted pots', target_),
    ('hatched lozenge', 'Iberian painted pots', hatchlozenge),
  ]),
'carthaginian': dict(
  theme=[
    ('Punic mask', 'the grinning terracotta masks of the Punic tombs; found vector', lambda: fit(F('punicmask'), 84, 96)),
    ('date palm', 'Siculo-Punic coins: the phoinix; found vector', lambda: fit(F('datepalm'), 76, 96)),
    ('tunny of Gadir', 'coins of Gadir; found vector', lambda: fit(F('tunafound'), 98, 50)),
    ('winged sphinx', 'the sphinxes of Phoenician ivories and Punic razors; found vector', lambda: fit(F('sphinxarchaic'), 98, 80)),
    ('tunny of Gadir (before)', 'coins of Gadir', gadirtuna),
    ('date palm (before)', 'Siculo-Punic coins: the phoinix', datepalm),
  ],
  border=[
    ('palmette band', 'Punic stelai', lambda: border(u_palmettes, 14)),
    ('pomegranate band', 'Phoenician bronze bowls and ivories', lambda: border(u_pomegranates, 16)),
    ('running spiral', 'Phoenician ivories', lambda: border(u_runspiral, 16)),
    ('net band', 'painted ostrich eggs of the Punic tombs', lambda: border(u_net, 22)),
    ('chevron band', 'painted ostrich eggs and Punic pottery', lambda: border(u_chevron, 26)),
    ('chevron band (before)', 'Punic pottery', lambda: border(u_chevron, 26)),
  ],
  decoration=[
    ('dolphin', 'Siculo-Punic coins', dolphin_),
    ('palmette', 'Punic stelai', palmette),
  ]),
'italic': dict(
  theme=[
    ('Chimera', 'the bronze Chimera of Arezzo; found vector in the vase manner', lambda: fit(F('chimera'), 98, 76)),
    ('Etruscan dancers', 'the dancers of the Etruscan painted tombs; found vector', lambda: fit(F('etruscandancers'), 98, 90)),
    ('winged demon', 'the running winged figures of archaic Etruscan art; found vector', lambda: fit(F('wingeddemon'), 96, 90)),
    ('Samnite bull (before)', 'the bull that led the Samnites, on the coins of the Italian war', samnitebull),
  ],
  border=[
    ('wave band', 'Lucanian tomb paintings of Paestum', lambda: 'wave 7'),
    ('ivy band', 'Lucanian tomb paintings and Apulian vases', lambda: border(u_ivy, 14)),
    ('chequer band', 'Daunian painted pots', lambda: border(u_checker, 26)),
    ('belt band', 'bosses of the Samnite bronze belts', lambda: border(u_belt, 18)),
    ('tongue band', 'terracotta revetments of Italic temples', lambda: border(u_tongue, 24)),
  ],
  decoration=[
    ('lily', 'flowers of the Apulian and Etruscan painted vases; found vector', lambda: fit(F('lilyvase'), 46, 46)),
    ('scallop shell', 'coins of Taras; found vector', lambda: fit(F('scallop'), 46, 44)),
    ('dolphin', 'the dolphin of Taras; found vector in the Greek vase manner', lambda: fit(F('dolphinvase'), 50, 36)),
    ('star', 'Italic coins; found vector', lambda: fit(F('star8found'), 44, 44)),
    ('little wheel', 'Messapian trozzella jugs', trozzella),
    ('star (before)', 'Italic coins', star8),
    ('crescent', 'Italic coins', crescent),
    ('scallop shell (before)', 'coins of Taras', shell),
  ]),
'african': dict(                                                                # no culture of the game: on the page these wait under Deleted
  theme=[
    ('ram of Ammon', 'the ram god of the Libyans; found vector', lambda: fit(F('ramhead'), 96, 80)),
    ('antelope of the rock pictures', 'Libyan rock pictures of the Sahara; found vector', lambda: fit(F('rockantelope'), 98, 60)),
  ],
  border=[
    ('zigzag band', 'Libyan and Berber painted pottery', lambda: border(u_zig, 18)),
    ('triangles band', 'Libyan and Berber painted pottery', lambda: 'line 1.2 teeth 8'),
    ('lozenge chain', 'Libyan and Berber painted pottery', lambda: border(u_lozenge, 18)),
    ('hourglass band', 'triangles tip to tip of Berber painted pottery', lambda: border(u_hourglass, 22)),
    ('chevron band', 'Libyan and Berber painted pottery', lambda: border(u_chevron, 26)),
    ('zigzag band (before)', 'Libyan pottery', lambda: border(u_zig, 18)),
    ('triangles band (before)', 'Libyan pottery', lambda: 'line 1.2 teeth 8'),
    ('lozenge chain (before)', 'Libyan pottery', lambda: border(u_lozenge, 18)),
    ('dot band', 'beaded rims of Numidian coins', lambda: '. 1.2 dots 3.2:2.2 . 1.4 line 1.1'),
    ('chevron band (before)', 'Libyan pottery', lambda: border(u_chevron, 26)),
  ],
  decoration=[
    ('lozenge', 'Libyan and Berber signs; found vector', lambda: fit(F('amazighlozenge'), 36, 48)),
    ('zigzag', 'Libyan and Berber signs; found vector', lambda: fit(F('amazighzigzag'), 48, 40)),
    ('hand', 'Libyan and Berber signs; found vector', lambda: fit(F('amazighhand'), 40, 48)),
    ('sun', 'Libyan and Berber signs; found vector', lambda: fit(F('amazighsun'), 46, 46)),
    ('star', 'Libyan and Berber signs; found vector', lambda: fit(F('amazighstar'), 46, 46)),
    ('star (before)', 'Numidian coins', star8),
    ('crescent', 'Numidian coins', crescent),
    ('lozenge (before)', 'Libyan pottery', lozenge),
  ]),
}
for _row, _list in TABLE.pop('carthaginian').items():                         # the Carthaginian culture's pieces belong to Carthage
    _have = {n for n, *_ in TABLE['Carthage'].get(_row, [])}; TABLE['Carthage'].setdefault(_row, []).extend(x for x in _list if x[0] not in _have)
ROWS = ('theme', 'border', 'band', 'decoration', 'whole')
M = {}
for home, rows in TABLE.items():
    for row in ROWS:
        for name, note, draw in rows.get(row, []): M[(home, row, name)] = (note, draw())

# ---------------- SECTION: CUT -- every symbol and the researched pieces named in shield_tags.txt taken apart (shield_parts.py)
_eb2 = {s['name']: s for s in eb2.SHIELDS}
LAYOUTS, CUT = {}, {}      # the layout of each symbol for the shield maker; what each cut piece is (role, slots, ...)
_where = {n.strip(): (h.strip().split(', ') if h.strip() else [], k.strip()) for n, h, k, *_ in (l.split('|') for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'symbols.txt'), encoding='utf-8') if l[0] != '#' and '|' in l)}
_tags = shield_parts.tags(); _where.update({s['name']: (s['homes'], 'whole') for s in eb2.SHIELDS}); _tags.update({s['name']: s['tags'] for s in eb2.SHIELDS})
for _name in [*_where, *(n for n in _tags if n[0] == '@')]:
    if _name[0] == '@':
        _home, _n = _name[1:].split(': '); _row = next(r for r in ROWS if (_home, r, _n) in M); _g = M.pop((_home, _row, _n))[1]; _homes, _whole = [_home], False
    else: _n = _name; _homes, _whole = _where[_name][0], _where[_name][1] == 'whole'; _g = _eb2[_name]['free'] if _name in _eb2 else D[_name]
    _p = shield_parts.take_apart(_g.g, _tags.get(_name, [['main']]), _whole, drawings.figures, _eb2.get(_name, {}).get('half'), _eb2[_name]['shape'].g if _name in _eb2 else None)
    if _name in _eb2: _p = shield_parts.tidy(_p)
    if _name[0] != '@': LAYOUTS[_name] = _p
    for _q in _p['parts']:                                                         # once, under its symbol's first home: the unit maker keeps it with its symbol
        if _q['role'] == 'route': continue
        _key = (_homes[0] if _homes else '', shield_parts.ROW[_q['role']], f"{_n}, {_q['label']}")
        M[_key] = (f"cut from {'the full shield ' if _whole else 'the sign ' if _name[0] != '@' else ''}{_n}", G(_q['g'])); CUT[_key] = {**_q, **({'src': _n} if _name[0] != '@' else {})}
for _key in [k for k in M if k[1] == 'border' and k not in CUT]:                 # a researched border: generated from its rows
    _u = borders.strip(M[_key][1]); M[_key] = (M[_key][0], G(_u['g'])); CUT[_key] = dict(role='border', **{k: _u[k] for k in shield_parts.STRIP if k in _u and k != 'g'})
