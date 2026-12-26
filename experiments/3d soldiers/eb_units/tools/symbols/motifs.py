"""The researched symbols of each faction and culture for the unit maker: 5 main symbols, 5 borders and 5 small decorations each, drawn with pen.py and the bodies of creatures.py.

1. A border is a ring for the shield's edge: one unit (box u wide, h high, y outward) repeated and laid around the circle by band().
2. Objects and decorations are plain shapes; animals and birds come from figures.json (real animals) or creatures.py.
3. TABLE says for each faction and culture what it has and where each is attested; M[(home, row, name)] = (note, shape).
"""
import math
import numpy as np
from pen import *
from creatures import F, fit, over, plain, vase, eyehole, lens, scales, lion, boar, horseman, pegasus, staggrazing, eaglehead, rider, scaly, celtic, antlers, crest, wingfor, eastern
import drawings
from drawings import laurels, palm, wavering, wavering2, braidring, wheel, snake, ear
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
def u_herring(u, h): return R(0, .44 * h, u, .56 * h) + Z(f'{.1 * u},{.06 * h} {.62 * u},{.46 * h}', .13 * h) + Z(f'{.1 * u},{.94 * h} {.62 * u},{.54 * h}', .13 * h)      # the herringbone (espiga) of castro pots and stones
def u_eggzig(u, h): return Z(f'0,{.12 * h} {.5 * u},{.88 * h} {u},{.12 * h}', .12 * h) + C(.5 * u, .3 * h, .1 * h) + C(0, .74 * h, .1 * h) + C(u, .74 * h, .1 * h)      # zigzag and dots of the painted ostrich eggs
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
def u_cell(u, h): return S(f'{.5 * u},{.05 * h}* {.85 * u},{.55 * h} {.5 * u},{.92 * h} {.15 * u},{.55 * h}').edge(.14 * h) + C(.5 * u, .55 * h, .14 * h)
def u_railing(u, h): return R(.1 * u, 0, .3 * u, h) + R(0, .15 * h, u, .3 * h) + R(0, .45 * h, u, .58 * h) + R(0, .75 * h, u, .88 * h)
def u_trumpet(u, h): return curl(f'0,{.2 * h} {.5 * u},{.35 * h}', .22 * h, -1, 1.1, .08 * h, .26 * h) + C(.9 * u, .7 * h, .1 * h)
def u_basket(u, h): return U(*[R(.06 * u, y, .44 * u, y + .1 * h) for y in (.15 * h, .45 * h, .75 * h)], *[R(x, .06 * h, x + .08 * u, .94 * h) for x in (.58 * u, .74 * u, .9 * u)])
def u_tendril(u, h): return L(f'0,{.5 * h} {.25 * u},{.25 * h} {.5 * u},{.5 * h} {.75 * u},{.75 * h} {u},{.5 * h}', .13 * h) + curl(f'{.25 * u},{.28 * h} {.4 * u},{.12 * h}', .16 * h, 1, 1.1, .11 * h) + curl(f'{.75 * u},{.72 * h} {.6 * u},{.88 * h}', .16 * h, 1, 1.1, .11 * h)      # Waldalgesheim tendril: a wave with a spiral off each crest
def u_lyre(u, h): return at(X(curl(f'0,{.92 * h} {-.22 * u},{.7 * h} {-.3 * u},{.38 * h}', .2 * h, 1, 1.25, .12 * h)), u / 2, 0)      # lyre: two spirals rising from one stem, as on Gaulish scabbards
def u_sstamp(u, h): return at(curl(f'0,{-.08 * h} 0,{.08 * h}', .2 * h, 1, 1, .13 * h, None, .2 * h, 1, 1), u / 2, h / 2, 1, 70)      # S-shaped stamp of La Tene pottery
def u_triskchain(u, h): return at(rot(curl('0,0 0,-.2', .26, 1, 1.05, .12), 3), u / 2, h / 2, h * 1.15) + Z(f'0,{h / 2} {.14 * u},{h / 2}', .1 * h) + Z(f'{.86 * u},{h / 2} {u},{h / 2}', .1 * h)
def u_lozfill(u, h): return poly(f'0,{h / 2} {u / 2},{.06 * h} {u},{h / 2} {u / 2},{.94 * h}').edge(.12 * h) + Z(f'{u / 4},{.28 * h} {.75 * u},{.72 * h}', .08 * h) + Z(f'{u / 4},{.72 * h} {.75 * u},{.28 * h}', .08 * h)      # lozenge with a cross hatch, painted pottery of Bibracte
def u_brokenback(u, h): return curl(f'0,{.8 * h} {.35 * u},{.82 * h} {.55 * u},{.6 * h} {.62 * u},{.35 * h}', .26 * h, -1, 1.2, .13 * h, .2 * h) + E(.9 * u, .75 * h, .08 * u, .14 * h)      # broken-backed scroll of the Torrs and Witham bronzes
def u_arcs(u, h): return ((C(u / 2, h, .92 * h) - C(u / 2, h, .66 * h)) & R(0, 0, u, h)) + C(u / 2, .7 * h, .1 * h)      # compass-drawn arcs of the British mirrors
def u_fingertip(u, h): return E(u / 2, h / 2, .3 * u, .3 * h).edge(.12 * h)      # fingertip dimples on the rims of Jastorf pots
def u_herringpot(u, h): return Z(f'{.1 * u},{.1 * h} {.45 * u},{.45 * h}', .12 * h) + Z(f'{.1 * u},{.9 * h} {.45 * u},{.55 * h}', .12 * h) + Z(f'{.55 * u},{.1 * h} {.9 * u},{.45 * h}', .12 * h) + Z(f'{.55 * u},{.9 * h} {.9 * u},{.55 * h}', .12 * h)      # herringbone of Germanic pots
def u_eyes(u, h): return lens(u / 2, h / 2, .4 * u, .3 * h).edge(.1 * h) + C(u / 2, h / 2, .13 * h)      # apotropaic eyes of the Getic helmets
def u_stampcircles(u, h): return ring(u / 2, h / 2, .44 * h, .1 * h) + ring(u / 2, h / 2, .24 * h, .1 * h)      # stamped concentric circles of Thracian pottery
def u_hooks(u, h): return curl(f'0,{.85 * h} {.45 * u},{.85 * h} {.6 * u},{.55 * h}', .28 * h, -1, 1.15, .14 * h) + R(0, .78 * h, u, .92 * h)      # running hooked spirals of Thracian and Getic silver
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
def oakband(): return U(*[at(oakleaf(), 41 * math.sin(math.radians(a)), -41 * math.cos(math.radians(a)), .5, a + 62) for a in range(0, 360, 24)]) + ring(0, 0, 41.6, 1.2)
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
def eye_(): return lens(0, 0, 22, 10) - C(0, 0, 6) + C(0, 0, 3)
def sun(): return C(0, 0, 9) + rot(poly('-2.6,-12 0,-24 2.6,-12'), 12)
def pomegranate(): return C(0, 4, 15) + poly('-6,-10 -7,-17 -3,-14 0,-19 3,-14 7,-17 6,-10')
def grapes(): return fit(F('grapes'), 38, 48)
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
def palmfrond(): return twig('0,24 0,4 0,-24', 7, 14, 3, 1.6, spread=55)
def dolphin_(): return fit(F('dolphin'), 50, 40)
def dove(): return fit(F('dovevase'), 50, 48)
def spearhead(): return S('0,-30* 7,-8 5,8 2,13* -2,13* -5,8 -7,-8') - L('0,-24 0,9', 1.3, .6) + poly('-3.4,13 3.4,13 4.4,30 -4.4,30') - Z('-5,20 5,20', 1)
def koppa(): return ring(0, -12, 13, 5) + Z('0,1 0,32', 5)      # the Corinthian letter on the staters of Corinth
def trident(): return Z('0,-16 0,44', 3) + Z('-14,-32 -14,-16 14,-16 14,-32', 3) + Z('0,-16 0,-34', 3) + U(*[poly(f'{x - 3.6},-31 {x + 3.6},-31 {x},-42') for x in (-14, 0, 14)])
def thyrsos(): return Z('0,-20 0,44', 2.6) + E(0, -29, 6.4, 11) - U(*[L(f'-7,{y} 0,{y + 3} 7,{y}', .9) for y in (-36, -31, -26, -21)]) + X(L('1,-18 8,-12 6,-2 10,6', 1.8, .8))
def scorpion(): return fit(F('scorpion'), 44, 44)
def wheatear(): return ear(9)
def ssign(): return curl('0,-4 0,4', 9, 1, 1.15, 4.4, None, 9, 1, 1.15)      # the S of the Gaulish coins
def pelletrose(): return rot(C(0, -13, 5), 6) + C(0, 0, 5.4)      # pellets round a pellet, Gaulish coins
def lyrescroll(): return X(curl('0,22 -4,10 -12,0 -14,-12', 7, -1, 1.3, 4))      # two spirals from one stem, La Tene scabbards
def trumpettriskele(): return rot(L('0,-5 8,-12 10,-22 4,-26', 3, 6.4) + lens(2, -26, 6, 3, 160), 3) + C(0, 0, 4.4)      # three trumpet curves about a boss, as on the plaque of Llyn Cerrig Bach
def doublespiral(): return spiral(-13, 0, 10, 1.7, -90, 1, 3.4) + flip(spiral(-13, 0, 10, 1.7, -90, 1, 3.4), -1, -1) + L('-13,-10 -2,-8 2,8 13,10', 3.4)      # the double spiral of the Nordic bronzes
def crownring(): return ring(0, 0, 18, 5) + U(*[at(poly('-3.4,-16 3.4,-16 4.6,-26 0,-21 -4.6,-26'), 0, 0, 1, a) for a in range(-60, 61, 30)])      # crown neck-ring of the Jastorf culture
def circles(): return ring(0, 0, 20, 3.4) + ring(0, 0, 11, 3.4) + C(0, 0, 3.4)      # stamped circles of Thracian pottery
def shook(): return curl('0,-14 0,14', 9, -1, 1.1, 4.4) + curl('0,14 0,-14', 9, -1, 1.1, 4.4)      # S-shaped belt hook of the Germanic graves

def castro_sstamp(): return curl('-10,8 10,-8', 9, 1, 1.15, 3.4, None, 9, 1, 1.15)
def arracada(): return moon(0, 2, 18, 0, .5) + (dots(9, 21.6, 1.9, 1, 120) & R(-30, 8, 30, 30)) + ring(0, -15, 3.6, 1.6) + Z('0,-11 0,-6', 1.6)      # the moon-shaped gold earrings of the castros, granules along the rim
def punic_lotus(): return U(*[leaf(0, 14, a, l, w).edge(2) for a, l, w in ((-90, 34, 13), (-125, 28, 10), (-55, 28, 10))]) + leaf(-2, 14, -160, 18, 5) + leaf(2, 14, -20, 18, 5) + poly('-7,12 7,12 3,24 -3,24')
def lotusopen(): return leaf(0, 12, -90, 34, 11).edge(1.6) + leaf(-2, 12, -128, 26, 9).edge(1.6) + leaf(2, 12, -52, 26, 9).edge(1.6) + poly('-7,10 7,10 4,20 -4,20') + L('0,8 0,-14', 1.2)
def raisedhand(): return fit(plain(F('hand'), .4), 34, 46)
def bottleidol(): return C(0, -17, 6.4) + R(-2.4, -12, 2.4, -6) + S('-7,-6* 7,-6* 13,8 13,22* -13,22* -13,8') + R(-15, 22, 15, 26)
def pomegranate_(): return ring(0, 5, 15, 3.4) + poly('-6,-9 -7,-17 -3,-13 0,-19 3,-13 7,-17 6,-9') + U(*[C(x, y, 2.4) for x, y in ((-5, 2), (5, 2), (0, 10))])
def lituus(): return L('2,26 0,4 0,-8 -3,-17 -10,-21 -16,-17 -14,-10', 3.2)
def jug(): return S('-10,-4 -12,10 -8,22* 8,22* 12,10 10,-4 4,-10 4,-16* 10,-22* -8,-22* -4,-16* -4,-10') + L('10,-2 18,-8 16,-18 6,-18', 2.4)      # the sacrificial jug of the denarii
def murex(): return S('0,-26* 7,-14 10,0 6,12 2,18 1,28* -1,28* -2,18 -6,12 -10,0 -7,-14') - L('-6,-12 6,-6 -7,2 6,10', 1.2) + U(*[at(poly('0,-2 5,0 0,2'), x, y, 1, a) for x, y, a in ((9, -6, -20), (-9, -6, 200), (10, 4, 0), (-10, 4, 180), (6, 14, 20), (-6, 14, 160))])      # the purple shell of Tyre
def betyls(): return U(*[R(x - 5, y, x + 5, 22) + C(x, y, 5) for x, y in ((-13, -4), (0, -12), (13, -4))]) + R(-20, 22, 20, 26)      # three standing stones of the gods
def ostrichegg(): return E(0, 0, 15, 20) - Z('-15,-6 -10,-12 -5,-6 0,-12 5,-6 10,-12 15,-6', 1.6) - Z('-15,6 15,6', 1.6) - U(*[C(x, 13, 1.4) for x in (-6, 0, 6)])
def ivyline(): return heart(0, 14, 30, 0).edge(2.6) + L('0,8 0,-6', 1.6) + L('0,14 2,22 6,26', 1.8, 1)
def hatchlozenge(): return poly('0,-24 16,0 0,24 -16,0').edge(2.6) + (poly('0,-24 16,0 0,24 -16,0') & U(*[Z(f'{x - 30},30 {x + 30},-30', 1.4) for x in range(-24, 25, 6)]))
def roleo(): return curl('-14,20 -12,4 -2,-6', 8, 1, 1.3, 3) + leaf(-12, 6, -160, 14, 6)      # the spiral tendril of the vases of Liria
def daunianhand(): return R(-11, 0, 11, 22).edge(2.4) + U(*[Z(f'{x},0 {x},-20', 2.4) for x in (-9, -4.5, 0, 4.5, 9)]) + Z('-11,10 -20,0', 2.4) + Z('-6,22 -6,28 6,28 6,22', 2.4)      # the open hand painted on Daunian pots
def trozzella(): return wheel(0, 0, 16, 4, 3.4, 4) + dots(4, 20, 3, 1, 45)      # the little wheels on the handles of Messapian trozzella jugs
def ostrichfeather(): return L('-2,26 0,0 4,-24', 1.6) + (S('4,-26* 12,-10 12,8 0,24* -6,8 -8,-8') - U(*[Z(f'{x - 12},{y + 6} {x + 12},{y - 6}', .9) for x, y in ((0, -10), (0, -3), (0, 4), (0, 11), (0, 18))]))      # Libyans wore ostrich feathers in their hair
def ammonhorn(): return curl('-12,24 -14,8 -8,-4', 10, 1, 1.5, 6, 2.4) - U(*[at(Z('-4,0 4,0', 1), x, y, 1, a) for x, y, a in ((-13, 18, 10), (-13, 10, 0), (-11, 2, -30))])      # the spiral horn of Ammon, the ram god of the Libyans

# ---------------- SECTION: OBJECTS -- tools, weapons, buildings and signs for the main symbols
def fulmen():
    """The thunderbolt of the coins of Pyrrhos and the Epirote League: a grip, on each side three flames and two zigzag bolts."""
    half = poly('7,-3.6 48,0 7,3.6') + Y(S('7,-3* 18,-10 32,-13 44,-18* 30,-7 18,-4') + Z('12,-8 18,-17 23,-13 30,-23', 2.2) + poly('26,-25 34,-26 30,-19'))
    return E(0, 0, 8, 5.4) - Z('-3,-6 -3,6', 1) - Z('3,-6 3,6', 1) + X(half)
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
def bigtorc(): return braidring(9, 28, 2.6, 2.4) - poly('0,0 -10,60 10,60') + C(-9, 30, 6) + C(9, 30, 6)
def mirror(): return ring(0, -10, 30, 3) + X(spiral(-10, -14, 8, 1.6, 90, 1, 2)) + C(0, -2, 4) + L('0,20 0,30', 4) + ring(0, 36, 6, 2.6) + X(ring(7, 26, 4, 2))
def falx(): return L('-10,46 -8,20 -4,-4 6,-26 20,-40', 3.4, 6) + L('20,-40 28,-42 32,-34', 5, 2) + R(-14, 30, -6, 48)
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
def framea(): return Z('0,46 0,-24', 2.6) + leaf(0, -22, -90, 26, 6)
def verraco(): return plain(boar(), 2) + R(-44, 28, 44, 36)
def roda():
    """The wheel of curved rays of the castros, as on the stones of Briteiros and Santa Tegra: rays that sweep round from the middle to a ring."""
    ray = S('0,-4* 7,-12 9,-24 5,-36* 2,-25 -1,-14')
    return ring(0, 0, 44, 5) + ring(0, 0, 37, 1.6) + rot(ray, 8) + C(0, 0, 4)
def castrotorc(): return ring(0, 0, 26, 4) - poly('0,0 -16,40 16,40') + E(-12, 26, 6, 8) + E(12, 26, 6, 8)
def falcata():
    """The Iberian falcata after the swords of Almedinilla and the Met's: the blade narrow at the hilt and broad towards the point, the edge hollow then bellied, two grooves along the back; the grip ends in a hook with a bird's head, a bar from its beak closes over the hand."""
    blade = S('0,-3.6* 30,-5 56,-5.4 72,-3.4 84,2* 74,6 60,11.6 44,13.4 28,10 14,6 0,4*')
    hilt = L('1,0 -10,.6 -18,1.6 -23,5 -24.4,10 -21.6,13.6', 6.4, [5.6, 5.6, 6.4, 7.4]) + S('-22,10.6* -16,12.4 -13.4,14.6* -18,16.4 -22.6,16')
    guard = L('-14,13.4 -6,10.8 1,6.8', 2) + R(-1, -6, 3, 8)
    g = blade + hilt + guard - L('6,-1.4 34,-2.2 60,-2', .9, .6) - L('8,1.4 34,1.6 52,3.4', .9, .6) - C(-20.6, 12.6, 1)
    return fit(at(g, 0, 0, 1, -38), 96, 96)
def tanitsign(): return poly('-16,24 16,24 2,0 -2,0') + R(-16, -3, 16, 2) + C(0, -12, 8)
def caduceus(): return Z('0,-36 0,44', 3) + X(L('0,30 10,20 0,10 -10,0 0,-10 10,-20 2,-28', 2.4)) + X(at(feather_wing(0, 0, -20, 14, 4, 3, 40), 2, -34))
def punic_caduceus():
    """The caduceus of the Punic stelai of Carthage: a staff whose head is two crossed snakes, a closed loop below and two horns curling inward above, with two fillets hanging at the joint."""
    head = X(L('0,-14 -9,-20 -10,-29 0,-35 10,-41 10,-49 5,-52', 3.4, 2.4) + C(5, -52, 2.2))
    return fit(Z('0,-14 0,48', 3.4) + head + X(L('-1,-12 -7,-6 -9,2 -7,10', 2, 1.2)) + R(-4, -15, 4, -11), 90, 96)
def fasces(): return U(*[Z(f'{x},-30 {x},44', 3) for x in (-6, -2, 2, 6)]) + U(*[R(-9, y, 9, y + 2) for y in (-20, 4, 28)]) + Z('0,-30 0,-44', 2) + S('2,-50* 22,-56 24,-40 2,-38')
def incense():
    """A Sabaean incense altar: a stepped foot, a square body with a recessed panel, a cornice of false windows and a crown of stepped merlons."""
    foot = R(-24, 30, 24, 36) + R(-20, 24, 20, 30); body = R(-20, 2, 20, 24) - R(-14, 6, 14, 20).edge(1.4)
    cornice = R(-24, -6, 24, 2) - U(*[R(x, -4, x + 3, 0) for x in range(-21, 22, 6)])
    return foot + body + cornice + U(*[at(stepped(12, 9, 3), x, -6) for x in (-24, -6, 12)])
def zebu():
    """The humped bull of the coins of Apollodotos: the hump a half ball above the shoulders, the dewlap under the neck, the eye."""
    g = F('bullwalk') + (E(-20, -17, 9, 8) & R(-30, -30, -10, -16)) + S('-42,-6* -38,2 -32,7 -26,6 -24,0*')
    return g - eyehole(-47, -14, 1.5, 0) - L('-20,-12 -24,-2 -22,8', 1.3, .8) - L('30,-14 24,-2 28,10', 1.3, .8)
def gorytos(): return S('-14,-30* 18,-40 24,-20 20,10 10,40* -10,40* -16,0') - ring(4, 0, 6, 1.6) + L('-24,-40 -16,-46 -6,-44', 2)
def pointedcap(): return S('-22,26* -18,0 -8,-26 6,-46* 4,-26 14,0 22,26*') + poly('6,22 24,22 26,42 12,38')
def akinakes(): return S('-3,-10 3,-10 2,30 0,44* -2,30') + heart(0, -8, 12, 180) + R(-2, -24, 2, -8) + R(-10, -30, 10, -24)
def treestags(): return Z('0,40 0,-10', 4) + C(0, -24, 16) + U(*[C(x, y, 7) for x, y in ((-12, -14), (12, -14), (0, -40))]) + fit(F('stagreal'), 34, 40, -30, 20, True) + fit(F('stagreal'), 34, 40, 30, 20)
def ringsword(): return S('-3,-24 3,-24 2,40 0,48* -2,40') + R(-8, -26, 8, -22) + R(-2, -40, 2, -26) + ring(0, -46, 6, 2.4)
def firealtar():
    """The fire altar of the royal tombs of Naqsh-e Rustam: three steps below, a plain shaft, three steps above upside down, and the flames."""
    steps = U(R(-12, 26, 12, 31), R(-17, 31, 17, 36), R(-22, 36, 22, 41)); top = U(R(-12, -10, 12, -5), R(-17, -15, 17, -10), R(-22, -20, 22, -15))
    shaft = poly('-8,-5 8,-5 9,26 -9,26') - poly('-4,0 4,0 4.6,21 -4.6,21').edge(1.1)
    flames = L('0,-20 -3,-30 2,-41 -1,-54', 10, 1) + L('-7,-20 -11,-28 -9,-37 -13,-46', 7, 1) + L('7,-20 11,-28 9,-37 13,-46', 7, 1)
    return steps + top + shaft + flames
def tree(): return Z('0,40 0,0', 5) + Z('0,14 -10,4', 3) + Z('0,8 10,-2', 3) + U(*[C(x, y, 11) for x, y in ((0, -26), (-14, -14), (14, -16), (-8, -36), (10, -36), (0, -10))])
def soliferreum(): return Z('-40,40 36,-36', 2.2) + at(leaf(0, 0, 0, 14, 4), 34, -34, 1, -45)
def votivehorse():
    """A stone horse of the Iberian horse sanctuary of El Cigarralejo: a plain bridled horse standing on its slab, the eye, the bridle and the edge of the saddle cloth cut in."""
    g = fit(plain(F('horsestand'), 1.6), 92, 78, 0, -4); return g - eyehole(-33, -32, 1.6) - L('-40,-24 -32,-27 -24,-34', 1.4, 1) - L('-12,-12 -6,2 4,4 16,0 20,-12', 1.4) + R(-44, 34, 44, 40)
def ibericbull():
    """A stone bull of the Iberians, as those of Porcuna and Osuna: a heavy plain body on its slab, the eye, the folds of the dewlap and the line of the shoulder cut in."""
    g = plain(fit(F('bullwalk'), 96, 64), 2)
    return g - eyehole(-38, -18, 1.6) - L('-30,-6 -28,4 -30,12', 1.3, .8) - L('-24,-4 -22,6 -24,14', 1.3, .8) - L('-14,-16 -12,-2 -16,10', 1.5, .9) + R(-44, 31, 44, 38)
def liriawolf():
    """The wolf of the painted vases of Liria: open jaws with the tongue out, and the body filled with bands of lines, as the painters of Edeta filled their beasts."""
    g = fit(plain(F('wolfwalk'), .8), 96, 70); body = g.fat(-2.4) & R(-28, -40, 40, 40)
    return g - eyehole(-38, -18, 1.6) - (body & U(*[at(Z('0,-40 0,40', 1.3), x, 0, 1, 14) for x in range(-24, 44, 7)]))
def kalathos():
    """The Iberian kalathos, the 'top hat' vase of Liria and Elche: a tall drum narrowing a little to the foot, a broad flat lip, painted bands."""
    g = S('-26,-34* -24,0 -20,34* 20,34* 24,0 26,-34*') + R(-36, -40, 36, -34) + R(-22, 34, 22, 40)
    return g - Z('-25,-24 25,-24', 1.6) - Z('-23,22 23,22', 1.6) - wave(-22, 22, 4, 8, -2, 1.6)
def gadirtuna():
    """The two tunny of the coins of Gadir, side by side and looking the same way: the eye, the gill and the finlets cut in."""
    one = vase(F('tuna'), (-40, -2)) - L('-30,-12 -27,-2 -30,8', 1.4, .8) - U(*[C(x, 4.6, .9) for x in (16, 20, 24)])
    return fit(one, 90, 34, 0, -18) + fit(one, 90, 34, 0, 18)
def ramhead():
    """The ram's head of Baal Hammon on the Punic stelai and razors: the head of a real ram cut off below the throat, with the curl of its horn."""
    g = plain(F('ramreal') & poly('-60,-60 -8,-60 -8,-26 -16,-14 -30,-8 -60,-8'), .6)
    return fit(g - spiral(-17, -29, 9.6, 1.7, 200, 1, 1.4) - eyehole(-31, -28, 1.1, 10) - L('-49,-21 -45,-20', .9), 86, 80)
def standinghorse():
    """The standing horse of the gold and electrum staters of Carthage: a free horse at a walk with a foreleg raised, looking right, the eye, the edge of the mane and the lines of shoulder and thigh cut in, as on the coins."""
    g = vase(fit(F('horsewalk'), 96, 90), (-33, -33))
    g = g - L('-27,-42 -20,-30 -15,-14', 1.4, .8) - L('-18,-6 -14,6 -18,14', 1.4, .8) - L('26,-6 22,6 26,14', 1.4, .8); return flip(g)      # it looks right, as on the staters
def horsehead_():
    """The horse's head of the Siculo-Punic coins of Carthage: cut off at the neck, the eye, the nostril and the mane in locks."""
    g = fit(plain(F('horsehead'), .8), 80, 90); return g - eyehole(-14, -14, 2) - C(-34, 14, 1.8) - U(*[L(f'{x},{y} {x + 6},{y + 8}', 1.4, .7) for x, y in ((6, -36), (10, -26), (14, -16), (18, -6), (22, 4))])
def datepalm():
    """The date palm of the Carthaginian coins, the phoinix that named the Phoenicians: a scaled trunk, the crown of fronds and two bunches of dates."""
    return fit(palm(64, 26), 80, 96)
def samnitebull():
    """The bull of the Samnites, who were led to their land by a bull and put it on the coins of the Italian war: head down to charge, the eye, the dewlap and the lines of shoulder and thigh cut in, as on the coins."""
    g = vase(fit(F('bull'), 96, 70), (-36, -16)); return g - L('-18,-18 -14,-4 -18,8', 1.4, .8) - L('20,-14 16,-2 20,8', 1.4, .8)
def woodpecker():
    """The woodpecker, picus, the sacred bird of Mars that led the Picentes: on a trunk, the eye, the wing and its feathers cut in."""
    g = fit(plain(F('woodpecker'), .6), 86, 96)
    return g - eyehole(-23, -36, 1.6) - L('-6,-18 4,-4 14,10 24,24', 1.3, .8) - U(*[L(f'{x},{y} {x + 10},{y + 6}', 1.1, .6) for x, y in ((0, -6), (6, 4), (12, 14))])
def tripledisc():
    """The cuirass of three discs of the Samnite warriors (as found at Alfedena and painted at Paestum): three bossed discs joined into one breast plate, two above and one below, with the shoulder straps."""
    at3 = ((-15, -12), (15, -12), (0, 15)); disc = lambda x, y: ring(x, y, 12, 1.8) + ring(x, y, 7.6, 1.3) + C(x, y, 2.8)
    plate = U(*[C(x, y, 16) for x, y in at3], poly('-15,-12 15,-12 0,15'))
    return plate - U(*[C(x, y, 12.6) for x, y in at3]) + U(*[disc(x, y) for x, y in at3]) + X(L('-22,-22 -26,-36 -22,-44', 4, 3))
def negau():
    """The Negau helmet of the Etruscans and Italic peoples: a high bowl with a ridge along its top, a groove round its foot and a narrow brim all round."""
    bowl = S('-24,10* -25,-6 -20,-22 -10,-32 0,-35 10,-32 20,-22 25,-6 24,10*')
    return bowl - Z('-23,2 23,2', 1.6) - L('0,-33 0,6', 1.4) + S('-38,10* -24,7 24,7 38,10* 24,15 -24,15')
def wildlion():
    """The lion of the rock pictures of the Atlas and the Sahara, pecked into the stone: its outline only, the eye a pecked dot."""
    g = fit(plain(F('lionwalk'), 1), 98, 74); return g.edge(3.2) + C(-41, -26, 2)
def rockostrich():
    """The ostrich of the rock pictures of the Libyans, pecked into the stone: its outline only, the eye a pecked dot."""
    g = fit(plain(F('ostrich'), 1), 70, 96); return g.edge(3) + C(-23, -40, 1.6)
def numidianhorse():
    """The free horse of the coins of Massinissa and the Numidian kings, galloping: the eye, the mane in locks and the line of the shoulder cut in."""
    g = vase(fit(F('horserun'), 98, 64), (-40, -18)); return g - L('-22,-10 -20,0 -24,8', 1.4, .8) - L('20,-8 16,2 18,10', 1.4, .8)
def mauretelephant():
    """The African elephant of the coins of the Mauretanian and Numidian kings: big ears, a saddled back, the eye and the edge of the ear cut in."""
    g = vase(fit(F('elephantafr'), 98, 74), (-30, -12)); return g - L('-22,-26 -12,-24 -8,-10 -14,4 -24,6', 1.5, .9)
def taras(): return fit(F('dolphin'), 90, 60, 0, 14) + fit(rider(False) & R(-20, -48, 14, 22), 26, 44, -2, -18)
def cauldron(): return (C(0, -10, 26) & R(-27, -10, 27, 20)) + R(-28, -12, 28, -8) + X(ring(18, -20, 6, 2.6)) + poly('-8,16 8,16 14,40 -14,40')
def griffinhead(): return fit(eaglehead() + L('-4,-40 0,-50 6,-46', 3, 1), 80, 90)
def betyl(): return R(-18, -30, 18, 30) - X(lens(8, -8, 5, 2.4)) - Z('0,-4 0,8', 2)
def javelins(): return U(*[at(Z('0,44 0,-30', 2) + leaf(0, -28, -90, 14, 4), 0, 0, 1, a) for a in (-20, 0, 20)])
def arch(): return U(*[(C(x, y, 9) - C(x, y, 5.6)) & R(x - 10, y - 10, x + 10, y) for x, y in ((0, -12), (-10, 4), (10, 4), (-20, 20), (0, 20), (20, 20))]) + R(-30, 20, 30, 24) + at(moon(0, 0, 6, 0, .5), 0, -26)
def chakra(): return wheel(0, 0, 40, 24, 3, 6)
def gorgonhead(): return fit(F('gorgon'), 80, 80)
def stag(): return fit(F('stagreal'), 90, 96)
def headstater():
    """Laureate head of the Arvernian staters, after Philip II's Apollo: a big eye, the hair in rows of large curled locks, the wreath a row of leaves across it."""
    head = S('-4,-30 -14,-26 -19,-16 -20,-11* -30,1* -22,4 -24,8 -21,10* -23,14 -20,19 -12,22 -2,19 -2,30* -6,44* 22,44* 18,28 26,12 28,-6 22,-22 10,-30')
    locks = U(*[curl(f'{x},{y} {x + 6 * math.cos(math.radians(a))},{y + 6 * math.sin(math.radians(a))}', 4.4, 1, 1.1, 4.4) for x, y, a in ((20, -24, -60), (27, -10, -20), (29, 6, 10), (25, 20, 40), (17, 30, 80), (6, -32, -90))])
    wreath = U(*[leaf(x, y, a, 11, 4.4) for x, y, a in ((-12, -22, -40), (-3, -22, -30), (6, -20, -20), (14, -16, -10), (21, -10, 0))])
    cuts = U(*[curl(f'{x},{y} {x + 4},{y - 3}', 3, 1, 1.1, 1.1) for x, y in ((0, -8), (10, -4), (6, 6), (16, 8), (12, 18))])
    return head + locks - wreath.fat(1) + wreath - cuts - lens(-17, -9, 3.6, 1.8) + C(-17, -9, 1) - L('-21,-14 -16,-15 -12,-13', 1.2, .8) - L('-23,7 -20,7', 1, .8)
def horseaedui(): return celtic(F('horserun'), (-33, -18), (-16, 0), (17, -6))
def whole(g): return G(max(getattr(g.g, 'geoms', [g.g]), key=lambda p: p.area))      # the body alone, without the bits a rounded edge cuts off
def bull3(): b = whole(plain(F('bullwalk'), 1)) - ring(-42, -15, 2.6, 1.1) - spiral(-20, -2, 6, 1.6, 20, 1, 1.5) - spiral(22, -2, 6, 1.6, 200, 1, 1.5); return b + L('-34,-22 -34,-30 -32,-36', 3.4, 1.2)      # the third horn between the two, on the brow
def ramserpent():
    """The ram-horned serpent of the Gaulish gods: a thick body in an S, a ram's head with a curled horn, a row of pellets along its back."""
    body = L('32,42 36,28 24,16 2,14 -14,4 -14,-10 -22,-22', 3, [5, 7, 8.6, 8.6, 8.6, 8])
    head = S('-22,-30 -30,-30 -42,-24* -44,-20 -40,-16 -26,-14 -16,-18'); horn = spiral(-24, -26, 8, 1.6, 200, -1, 3)
    return body + head - horn.fat(.9) + horn - C(-33, -24, 1.4) - U(*[C(x, y, 1.6) for x, y in ((30, 32), (16, 15), (0, 13), (-12, 2), (-15, -10))])
def stagcernunnos():
    """The stag beside the antlered god of Gundestrup: a plain body, a ring eye, spirals at the joints and great antlers."""
    b = celtic(F('stagstand') - R(-36, -60, 2, -26), (-19, -21), (-8, 4), (18, 2))
    return b + at(antlers(1.3), -14, -27, 1, 15) + at(flip(antlers(1.3)), -23, -27, 1, -15)
def waterloo(): return S('-24,20* -24,0 -18,-14 0,-20 18,-14 24,0 24,20*') + X(L('-14,-14 -22,-30 -26,-44', 7, 3.4) + C(-26, -46, 4)) - X(curl('-6,10 -14,0 -10,-8', 3.4, 1, 1.2, 1.6)) - Z('-24,16 24,16', 1.4)      # the horned helmet from the Thames at Waterloo Bridge
def ravenceltic(): return celtic(F('raven'), (-23, -40), (2, -8))      # the raven of the Celtic coins and of the Ciumesti helmet
def stagrunning(): return celtic(F('stagrun'), (-29, -27), (-16, 8), (16, 6))
def eyehelmet():
    """The silver helmets of Agighiol and Cotofenesti from the front: a tall cap with two great eyes and brows, hatched cheek-pieces."""
    cap = S('-26,14* -28,-10 -20,-30 -6,-42 0,-48* 6,-42 20,-30 28,-10 26,14*'); cheek = X(poly('-26,10 -14,10 -12,40 -24,44')) - U(*[Z(f'-26,{y} -12,{y + 2}', 1.4) for y in (18, 24, 30, 36)])
    eyes = X(lens(-11, -10, 9, 5).edge(2) + C(-11, -10, 2.8) + L('-21,-20 -12,-24 -2,-20', 2.4, 1.4))
    return cap - eyes.fat(.9) + eyes - X(L('-6,-40 -14,-30', 1.4, .8)) + cheek - Z('-26,10 26,10', 1.6)
def getic(g, eye, *bands, r=1.2):
    """Getic silver: a plain body, a ring eye and bands of short hatched lines across it."""
    g = plain(g, r) - ring(*eye, 2.6, 1.1)
    return g - U(*[U(*[at(Z('0,-5 0,5', 1), x0 + i * 2.4, y0, 1, a) for i in range(n)]) for x0, y0, a, n in bands]) if bands else g
def stagagighiol(): return getic(F('staglie'), (-26, -18), (-2, 6, 10, 7), (16, -2, 10, 6))
def rhomphaia(): return L('-3,44 -3,2', 4.4) + R(-7, 2, 1, 5) + R(-6, 30, 0, 33) + C(-3, 46, 3) + S('-6,4* 0,4* 4,-20 10,-36 14,-50* 6,-38 -1,-22')      # straight long handle, the blade curved forward with its edge inside
def phrygianhelmet():
    """The Thracian helmet of Phrygian type in profile: the apex bent forward, a short brow peak, long cheek-pieces shaped as a beard."""
    skull = S('-24,8* -24,-10 -20,-24 -10,-36 -2,-44 -12,-50 -22,-50 -16,-56 -2,-56 10,-48 20,-32 26,-14 28,8 36,16*') + poly('-32,2 -18,2 -18,8 -32,10')
    cheek = S('-18,8* -14,30 -8,44 -2,40* -4,28 4,8*') - U(*[Z(f'{x},14 {x + 2},36', 1.2) for x in (-12, -8, -4)])
    return skull - Z('-24,0 28,0', 1.6) - L('-4,-30 6,-44', 1.3, .7) + cheek
def eaglesnake(): return over(fit(plain(F('eagleclosed'), 1.2), 70, 80, 0, -8), fit(snake('-30,0 -18,-7 -4,0 10,7 24,0 32,-8'), 80, 18, 0, 38), 1.2)      # the eagle with a snake in its claws of the coins of the Odrysian king Sparadokos
def sunchariot():
    """The sun chariot of Trundholm: the horse on its wheels draws the sun disc, spirals on the disc."""
    horse = fit(plain(F('horsestand'), 2) - ring(-38, -26, 2.4, 1), 50, 46, -20, -2); disc = C(28, -6, 21) - C(28, -6, 18.6) + (C(28, -6, 17) - spiral(28, -6, 13, 2.2, 0, 1, 1.8)) - ring(28, -6, 17.8, .8)
    wheels = U(*[ring(x, 28, 6, 2) + Z(f'{x - 4},28 {x + 4},28', 1.4) + Z(f'{x},24 {x},32', 1.4) for x in (-34, -8, 28)])
    return horse + disc + wheels + Z('-34,20 -34,24', 2) + Z('-8,20 -8,24', 2) + Z('-8,18 28,18', 2.4) + Z('28,15 28,22', 2.4)
def wagondejbjerg():
    """The Dejbjerg wagons, found in a Danish bog: a light box with bronze-studded sides, four spoked wheels, a pole."""
    box = R(-40, -18, 40, 2) - R(-36, -14, 36, -2) + U(*[C(x, -8, 2.2) for x in range(-30, 31, 10)]) + R(-26, -30, 26, -26) + R(-24, -26, -20, -18) + R(20, -26, 24, -18)
    return box + U(*[wheel(x, 18, 14, 10, 2.4, 3) for x in (-26, 26)]) + L('40,-4 52,-8', 2.6)
def oaktree():
    """The sacred oak of the groves: a short thick trunk, spreading boughs, lobed oak leaves and acorns at their ends."""
    trunk = L('0,46 1,24 0,10', 12, 7) + L('0,14 -14,2 -30,-6', 5, 2.4) + L('0,12 16,0 30,-8', 5, 2.4) + L('0,8 -4,-12 -10,-26', 4, 2) + L('0,8 6,-16 12,-30', 4, 2)
    tips = [(-32, -10, -120), (32, -12, -60), (-12, -32, -100), (14, -36, -80), (-22, -22, -150), (24, -24, -30), (0, -26, -90)]
    return trunk + U(*[at(oakleaf(), x, y, .5, a + 90) for x, y, a in tips]) + U(*[at(acorn(), x, y, .55) for x, y in ((-18, 0), (20, -2))])
def boaramulet(): return plain(F('boarwild'), 3) - ring(-35, -4, 2.6, 1.2) + crest(*[(x, -21 - 3 * math.sin(math.radians((x + 30) * 3)), 0) for x in range(-28, 14, 5)])      # the boar figures the Aestii wear (Tacitus)
def horsewhite(): return plain(F('horsereal'), 3.4) - ring(-36, -30, 2.6, 1.1)
def wolfnorth(): return plain(F('wolfwalk'), 3) - ring(-32, -16, 2.4, 1.1)
def wolfcrude(): return plain(F('wolfreal'), 2) - ring(-42, -20, 2.4, 1.1)
def aurochscrude(): return whole(plain(F('bull'), .8)) - ring(-41, -18, 2.4, 1.1)
A = lambda name: fit(F(name), 96, 90)      # a real animal or bird as it stands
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
def openrosette(n=8): return rot(petal(0, -3, -90, 17, 8).edge(1.6) + L('0,-5 0,-15', 1.2), n) + ring(0, 0, 3.6, 1.4)
def rosette12(): return rot(petal(0, -5, -90, 17, 6).edge(1.4), 12) + ring(0, 0, 5, 1.6) + C(0, 0, 2.2)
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
  ('Molossian hound', 'silver of the Molossians: the hound standing', lambda: fit(F('houndvase'), 96, 90)),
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
  ('laureate head', 'Arvernian staters after those of Philip II: the head in the Gaulish manner', lambda: fit(headstater(), 90, 96)),
  ('carnyx', 'boar-headed war trumpet of the Gauls; found vector', lambda: fit(F('carnyxgaul'), 60, 98)),
  ('lyre', 'Arvernian staters', lyre),
  ('chariot wheel', 'Gaulish coins', lambda: wheel(0, 0, 40, 8, 5, 8)),
  ('pellet band', 'beaded rims of the Arvernian staters', lambda: band(u_pellet, 30)),
  ('tendril band', 'Waldalgesheim tendril of early La Tene metalwork', lambda: band(u_tendril, 14)),
  ('lyre scroll band', 'lyre scrolls of Gaulish scabbards', lambda: band(u_lyre, 16)),
  ('S-scroll band', 'La Tene metalwork', lambda: band(u_sscroll, 16)),
  ('triskele chain', 'Gaulish metalwork and coins', lambda: band(u_triskchain, 14)),
  ('three pellets', 'Gaulish coins', threedots), ('pellet rosette', 'Gaulish coins', pelletrose), ('triskele', 'Gaulish coins', triskele),
  ('S-sign', 'the S of the Gaulish coins', ssign), ('small wheel', 'Gaulish coins', wheel_)],
'Aedui': [
  ('head with a torc', 'deity of the Gundestrup cauldron; found vector', lambda: fit(F('headtorc'), 90, 96)),
  ('galloping horse', 'Aeduan coins: the horse in the Gaulish manner', lambda: fit(horseaedui(), 96, 80)),
  ('three-horned bull', 'bronze bulls from Autun', lambda: fit(bull3(), 96, 72)),
  ('ram-headed serpent', 'Gaulish gods', lambda: fit(ramserpent(), 90, 96)),
  ('stag of Cernunnos', 'the stag beside the antlered god of Gundestrup', lambda: fit(stagcernunnos(), 90, 96)),
  ('pellet band', 'Aeduan coins', lambda: band(u_pellet, 30)),
  ('S-stamp band', 'stamped La Tene pottery', lambda: band(u_sstamp, 22)),
  ('lozenge band', 'painted pottery of Bibracte', lambda: band(u_lozfill, 18)),
  ('zigzag band', 'painted pottery of Bibracte', lambda: band(u_zig, 18)),
  ('cable band', 'Gaulish torcs', lambda: braidring(16, 44, 3, 1.8)),
  ('small torc', 'twisted Gaulish torc; found vector', lambda: fit(F('torctwisted'), 46, 46)), ('small wheel', 'Aeduan coins', lambda: wheel_(6)), ('crescent', 'Gaulish coins', crescent),
  ('spiral', 'La Tene art', spiral_), ('three pellets', 'Gaulish coins', threedots)],
'Pritanoi': [
  ('horse of Uffington', 'the chalk horse on the hill of Uffington; found vector', lambda: fit(F('uffington'), 98, 80)),
  ('Snettisham torc', 'gold torc of Snettisham', bigtorc),
  ('Celtic boar', 'boar of a Celtic bronze, traced from the original', lambda: fit(F('celticboar'), 96, 96)),
  ('Desborough mirror', 'bronze mirror of Desborough', mirror),
  ('horned helmet', 'the bronze helmet from the Thames at Waterloo Bridge', lambda: fit(waterloo(), 80, 96)),
  ('trumpet scroll band', 'British La Tene metalwork', lambda: band(u_trumpet, 14)),
  ('basketry band', 'hatching of the British mirrors', lambda: band(u_basket, 18)),
  ('broken-backed scroll band', 'the Torrs and Witham bronzes', lambda: band(u_brokenback, 12)),
  ('compass arcs band', 'compass-drawn arcs of the British mirrors', lambda: band(u_arcs, 16)),
  ('lyre loop band', 'British mirrors', lambda: band(u_lyre, 16)),
  ('enamel roundel', 'red enamel studs of British shields', lambda: ring(0, 0, 18, 4) + R(-2, -16, 2, 16) + R(-16, -2, 16, 2)), ('trumpet triskele', 'plaque of Llyn Cerrig Bach', trumpettriskele),
  ('lyre loops', 'British mirrors', lyreloops), ('small triskele', 'British metalwork', triskele), ('three rings', 'British metalwork', lambda: U(*[ring(x, y, 7, 2.4) for x, y in ((0, -9), (-8, 6), (8, 6))]))],
'Getai': [
  ('eye helmet', 'silver helmets of Agighiol and Cotofenesti', lambda: fit(eyehelmet(), 84, 96)),
  ('falx', 'curved blade of the Getai and Dacians', falx),
  ('eagle with a fish', 'Getic helmets: the eagle with a fish in its beak and a hare in its claws; found vector', lambda: fit(F('eaglefish'), 92, 96)),
  ('stag of Agighiol', 'silver of Agighiol, in the Getic manner', lambda: fit(stagagighiol(), 96, 90)),
  ('draco', 'the wolf-headed standard of the Dacians on Trajan\'s Column; found vector', lambda: fit(F('draco'), 98, 40)),
  ('hatched triangles', 'Getic silver', lambda: band(u_hatch, 22)),
  ('zigzag band', 'Getic pottery', lambda: band(u_zig, 18)),
  ('lozenge chain', 'Getic silver', lambda: band(u_lozenge, 18)),
  ('cable band', 'Getic silver', lambda: braidring(16, 44, 3, 1.8)),
  ('eye band', 'apotropaic eyes of the Getic helmets', lambda: band(u_eyes, 14)),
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
  ('war ship', 'crewed ship of the northern rock carvings, the tradition of the Hjortspring boat; found vector', lambda: fit(F('shiprock'), 98, 60)),
  ('aurochs', 'Caesar: the Germans hunt the aurochs for its horns', lambda: fit(aurochscrude(), 96, 80)),
  ('framea', 'Tacitus: the Germans\' short spear', framea),
  ('sun chariot', 'the sun chariot of Trundholm', lambda: fit(sunchariot(), 98, 80)),
  ('wolf', 'the wolf of the northern forests', lambda: fit(wolfcrude(), 96, 80)),
  ('wolf teeth', 'Jastorf pottery', lambda: teeth(30, 49, 7) + teeth(30, 40.5, 6, False) + ring(0, 0, 49.6, 1) + ring(0, 0, 40, 1)),
  ('fingertip band', 'fingertip dimples on the rims of Jastorf pots', lambda: band(u_fingertip, 24)),
  ('zigzag band', 'Jastorf pottery', lambda: band(u_zig, 18)),
  ('hatched triangles', 'Jastorf pottery', lambda: band(u_hatch, 22)),
  ('ring and dot band', 'Germanic bronzes', lambda: band(u_ringdot, 22)),
  ('sun cross', 'Germanic bronzes', wheel_), ('crown neck-ring', 'crown neck-rings of the Jastorf culture', crownring), ('double spiral', 'Nordic bronzes', doublespiral),
  ('ring and dot', 'Germanic bronzes', ringdot), ('crescent', 'Germanic bronzes', crescent)],
'Lusotannan': [
  ('verraco boar', 'stone boars of the Vettones', verraco),
  ('Gallaecian torc', 'gold torcs of the castros', castrotorc),
  ('horse of Lusitania', 'Lusitanian horses', lambda: A('horsereal')),
  ('falcata', 'the curved sword of Iberia, after the swords of Almedinilla', falcata),
  ('wheel of curved rays', 'carved stones of the castros: Citânia de Briteiros, Santa Tegra', roda),
  ('rope band', 'rope mouldings of the castros of Briteiros and Sanfins', lambda: band(u_rope, 30)),
  ('S-scroll band', 'carved lintels of the castros', lambda: band(u_sscroll, 16)),
  ('herringbone band', 'castro pottery and stones: the espiga', lambda: band(u_herring, 24)),
  ('ring and dot band', 'stamped circles of castro pottery', lambda: band(u_ringdot, 22)),
  ('interlace band', 'carved stones of Citânia de Briteiros', lambda: braidring(12, 44, 4, 2.4)),
  ('triskele', 'castro stones', triskele), ('ring and dot', 'castro pottery stamps', ringdot), ('spiral', 'castro stones', spiral_),
  ('double spiral', 'S stamps of castro pottery', castro_sstamp), ('moon earring', 'gold arracadas of the castros (Laias, Recadiña)', arracada)],
'Carthage': [
  ('head of Tanit', 'Carthaginian coins: Tanit with a wreath of grain and an earring', lambda: fit(F('tanithead'), 90, 96)),
  ('sign of Tanit', 'Punic stelai', tanitsign),
  ('disc and crescent', 'Punic stelai', disccrescent),
  ('caduceus', 'stelai of the tophet of Carthage', punic_caduceus),
  ('standing horse', 'gold and electrum staters of Carthage', standinghorse),
  ('lotus and bud', 'Phoenician ivories and bronze bowls', lambda: band(u_lotusbud, 12)),
  ('egg and dart', 'cornices of the Punic stelai', lambda: band(u_eggdart, 20)),
  ('zigzag and dots', 'painted ostrich eggs of the Punic tombs', lambda: band(u_eggzig, 18)),
  ('dot band', 'beaded rims of Punic coins', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('cable band', 'Punic stelai', lambda: braidring(16, 44, 3, 1.8)),
  ('raised hand', 'stelai of the tophet: the open right hand', raisedhand), ('lotus flower', 'Punic stelai', punic_lotus), ('bottle idol', 'stelai of the tophet', bottleidol),
  ('pomegranate', 'Punic stelai', pomegranate_), ('star', 'Punic coins', star8)],
'Rome': [
  ('she-wolf', 'the she-wolf with the twins, the bronze of the Capitol and the denarii', lambda: fit(F('shewolf'), 96, 90)),
  ('eagle of the legion', 'the eagle Marius gave every legion, as on Roman reliefs', lambda: fit(F('aquila'), 90, 96)),
  ('Dioskouroi on horseback', 'early denarii: the twins riding', lambda: D['two riders']),
  ('fasces', 'rods and axe of the magistrates', lambda: fit(F('fasces'), 90, 96)),
  ('head of Janus', 'bronze asses: the two-faced Janus', lambda: fit(F('janus'), 90, 96)),
  ('laurel band', 'laurel wreaths on Roman coins', lambda: leaves(44, 18, 8, 3)),
  ('egg and dart', 'Roman temples', lambda: band(u_eggdart, 20)),
  ('bead and reel', 'Roman temples', lambda: band(u_bead, 20)),
  ('dentil band', 'Roman cornices', lambda: band(u_dentil, 30)),
  ('oak band', 'the civic crown of oak leaves', oakband),
  ('lituus', 'the augur\'s staff on denarii', lituus), ('jug', 'the sacrificial jug on denarii', jug), ('small thunderbolt', 'Jupiter on Roman shields', thunderbolt),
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
  ('triskelion', 'La Tene metalwork', lambda: fit(triskele(), 90, 90)),
  ('wheel of Taranis', 'Celtic wheel god', lambda: wheel(0, 0, 40, 6, 5, 8)),
  ('raven', 'Celtic coins and the raven helmet of Ciumesti', lambda: fit(ravenceltic(), 90, 96)),
  ('boar carnyx', 'boar-headed war trumpet of the Celts; found vector', lambda: fit(F('carnyxboar'), 50, 98)),
  ('stag', 'leaping stag of La Tene art', lambda: fit(stagrunning(), 96, 90)),
  ('S-scroll band', 'La Tene metalwork', lambda: band(u_sscroll, 16)),
  ('running spirals', 'La Tene metalwork', lambda: band(u_spiral, 14)),
  ('pellet band', 'Celtic coins', lambda: band(u_pellet, 30)),
  ('cable band', 'Celtic torcs', lambda: braidring(16, 44, 3, 1.8)),
  ('tendril band', 'Waldalgesheim tendril of La Tene metalwork', lambda: band(u_tendril, 14)),
  ('triskele', 'Celtic metalwork', triskele), ('lyre scroll', 'lyre scrolls of La Tene scabbards', lyrescroll), ('ring and dot', 'Celtic bronzes', ringdot),
  ('three pellets', 'Celtic coins', threedots), ('small torc', 'Celtic buffer torc; found vector', lambda: fit(F('torcbuffer'), 46, 46))],
'thracian': [
  ('Thracian horseman', 'the riding hero of Thrace', lambda: horseman(False)),
  ('rhomphaia', 'long blade of the Thracians', lambda: fit(rhomphaia(), 70, 98)),
  ('rhyton', 'horn rhyton with a beast protome, as the gold rhyta of Panagyurishte; found vector', lambda: fit(F('rhyton'), 96, 90)),
  ('Phrygian helmet', 'Thracian bronze helmets', lambda: fit(phrygianhelmet(), 84, 96)),
  ('eagle with a snake', 'coins of the Odrysian king Sparadokos', lambda: fit(eaglesnake(), 90, 96)),
  ('S-spiral stamps', 'stamped pottery of the Thracian Iron Age', lambda: band(u_sstamp, 22)),
  ('zigzag band', 'Thracian pottery', lambda: band(u_zig, 18)),
  ('hooked spirals', 'Thracian silver', lambda: band(u_hooks, 14)),
  ('lozenge chain', 'Thracian silver', lambda: band(u_lozenge, 18)),
  ('concentric circles band', 'stamped pottery of the Thracian Iron Age', lambda: band(u_stampcircles, 20)),
  ('rosette', 'Thracian silver', rosette), ('stamped circles', 'stamped pottery of the Thracian Iron Age', circles), ('spiral', 'Thracian silver', spiral_),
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
  ('sacred white horse', 'Tacitus: white horses kept in the sacred groves', lambda: fit(horsewhite(), 96, 90)),
  ('sacred oak', 'Tacitus: gods worshipped in groves', lambda: fit(oaktree(), 90, 96)),
  ('boar of the Aestii', 'Tacitus: the Aestii wear boar figures', lambda: fit(boaramulet(), 96, 70)),
  ('wagon of Nerthus', 'Tacitus: the goddess\' wagon; drawn after the Dejbjerg wagons', lambda: fit(wagondejbjerg(), 98, 80)),
  ('northern wolf', 'the wolf of the northern forests', lambda: fit(wolfnorth(), 96, 80)),
  ('wolf teeth', 'Germanic pottery', lambda: teeth(30, 49, 7) + teeth(30, 40.5, 6, False) + ring(0, 0, 49.6, 1) + ring(0, 0, 40, 1)),
  ('ring and dot band', 'Germanic bronzes', lambda: band(u_ringdot, 22)),
  ('zigzag band', 'Germanic pottery', lambda: band(u_zig, 18)),
  ('cable band', 'Germanic bronzes', lambda: braidring(16, 44, 3, 1.8)),
  ('herringbone band', 'Germanic pottery', lambda: band(u_herringpot, 18)),
  ('sun wheel', 'Germanic bronzes', wheel_), ('ring and dot', 'Germanic bronzes', ringdot), ('S-hook', 'S-shaped belt hooks of Germanic graves', shook),
  ('crescent', 'Germanic bronzes', crescent), ('lozenge', 'Germanic pottery', lozenge)],
'iberian': [
  ('votive horse', 'stone horses of the sanctuary of El Cigarralejo', votivehorse),
  ('Iberian bull', 'stone bulls of Porcuna and Osuna', ibericbull),
  ('wolf of Liria', 'painted vases of Liria', liriawolf),
  ('kalathos', 'the top-hat vases of Liria and Elche', kalathos),
  ('soliferreum', 'all-iron javelin of Iberia', soliferreum),
  ('half circles band', 'concentric half circles of Iberian painted pots', lambda: band(u_semicircles, 18)),
  ('circles band', 'concentric circles of Iberian painted pots', lambda: band(u_circles, 22)),
  ('hatched triangles', 'Iberian painted pots', lambda: band(u_hatch, 22)),
  ('wavy lines band', 'bands of wavy lines on Iberian painted pots', lambda: wavering(16, 42.6, 2.2, 1.6) + wavering(16, 47.4, 2.2, 1.6)),
  ('hanging waves band', 'the melenas of Iberian painted pots', lambda: band(u_melena, 14)),
  ('tendril', 'painted vases of Liria', roleo), ('spiral', 'Iberian painted pots', spiral_), ('ivy leaf', 'painted vases of Liria', ivyline),
  ('concentric circles', 'Iberian painted pots', target_), ('hatched lozenge', 'Iberian painted pots', hatchlozenge)],
'carthaginian': [
  ('Phoenician warship', 'Punic and Phoenician coins', ship),
  ('tunny of Gadir', 'coins of Gadir', gadirtuna),
  ('ram\'s head', 'Baal Hammon on Punic stelai and razors', ramhead),
  ('horse\'s head', 'Siculo-Punic coins of Carthage', horsehead_),
  ('date palm', 'Siculo-Punic coins: the phoinix', datepalm),
  ('palmette band', 'Punic stelai', lambda: band(lambda u, h: u_palmette(u, h, False), 14)),
  ('pomegranate band', 'Phoenician bronze bowls and ivories', lambda: band(u_pomegranates, 16)),
  ('running spiral', 'Phoenician ivories', lambda: band(u_runspiral, 16)),
  ('net band', 'painted ostrich eggs of the Punic tombs', lambda: band(u_net, 22)),
  ('chevron band', 'Punic pottery', lambda: band(u_chevron, 26)),
  ('dolphin', 'Siculo-Punic coins', dolphin_), ('murex shell', 'the purple shell on the coins of Tyre', murex), ('three standing stones', 'betyls on Punic stelai', betyls),
  ('palmette', 'Punic stelai', palmette), ('painted ostrich egg', 'ostrich eggs of the Punic tombs', ostrichegg)],
'italic': [
  ('Samnite bull', 'the bull that led the Samnites, on the coins of the Italian war', samnitebull),
  ('woodpecker of the Picentes', 'the sacred woodpecker that led the Picentes', woodpecker),
  ('three-disc cuirass', 'Samnite cuirasses of Alfedena and the Paestum tombs', tripledisc),
  ('Negau helmet', 'Etruscan and Italic helmets', negau),
  ('Taras on a dolphin', 'coins of Taras', taras),
  ('wave band', 'Lucanian tomb paintings of Paestum', lambda: wavering2(18, 42, 7)),
  ('ivy band', 'Lucanian tomb paintings and Apulian vases', lambda: band(u_ivy, 14)),
  ('chequer band', 'Daunian painted pots', lambda: band(u_checker, 26)),
  ('belt band', 'bosses of the Samnite bronze belts', lambda: band(u_belt, 18)),
  ('tongue band', 'terracotta revetments of Italic temples', lambda: band(u_tongue, 24)),
  ('open hand', 'Daunian painted pots', daunianhand), ('little wheel', 'Messapian trozzella jugs', trozzella), ('star', 'Italic coins', star8),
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
  ('Numidian horse', 'coins of Massinissa and the Numidian kings', numidianhorse),
  ('African elephant', 'coins of the Mauretanian and Numidian kings', mauretelephant),
  ('lion of the rock pictures', 'rock pictures of the Atlas', wildlion),
  ('ostrich of the rock pictures', 'Libyan rock pictures of the Sahara', rockostrich),
  ('Numidian javelins', 'the javelins of the Numidian riders', javelins),
  ('zigzag band', 'Libyan pottery', lambda: band(u_zig, 18)),
  ('triangles band', 'Libyan pottery', lambda: teeth(28, 49, 8) + ring(0, 0, 49.6, 1.2)),
  ('lozenge chain', 'Libyan pottery', lambda: band(u_lozenge, 18)),
  ('dot band', 'beaded rims of Numidian coins', lambda: dots(40, 45, 1.6) + ring(0, 0, 41, 1.1)),
  ('chevron band', 'Libyan pottery', lambda: band(u_chevron, 26)),
  ('star', 'Numidian coins', star8), ('crescent', 'Numidian coins', crescent), ('ostrich feather', 'the feathers Libyans wore in their hair', ostrichfeather),
  ('lozenge', 'Libyan pottery', lozenge), ('horn of Ammon', 'the ram god of the Libyans', ammonhorn)],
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

# ---------------- SECTION: KEPT -- pieces no table row uses, kept as extra symbols of their home (symbols.txt)
drawings.d['running hound'] = fit(F('hound'), 96, 80)
drawings.d['Herakles with a club'] = fit(F('hercules'), 80, 96)
drawings.d['Bactrian camel'] = fit(F('camel2'), 96, 90)
drawings.d['flying dove'] = fit(F('doveflying'), 90, 80)
drawings.d['owl from the front'] = fit(F('owlfront'), 80, 96)
drawings.d['cobra'] = fit(F('cobra'), 70, 96)
drawings.d['running wave band'] = band(u_wave, 18)
drawings.d['crescent band'] = band(u_crescent, 22)
drawings.d['small hexafoil'] = hexafoil()
drawings.d["gorgon's head"] = gorgonhead()
