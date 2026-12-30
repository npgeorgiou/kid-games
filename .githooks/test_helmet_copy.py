#!/usr/bin/env python3
"""The copy check itself: a plain copy passes; a squarer, a stretched one and a made-up knob do not; an ordered part may differ only where and how it was ordered."""
import base64, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import helmet_copy as H
def dome(first, wide=lambda a, t: 1.):
    """8 rings of 12 points, the head below them too; first: the lowest ring that is taken"""
    P = lambda i, j: (lambda a, t: np.array([.1 * np.cos(t) * np.sin(a) * wide(a, t), .13 * np.cos(t) * np.cos(a) * wide(a, t), 1.65 + .15 * np.sin(t)]))(i * np.pi / 6, -1.2 + .3375 * j)
    return np.array([t for i in range(12) for j in range(first, 8) for t in ((P(i, j), P(i + 1, j), P(i + 1, j + 1)), (P(i, j), P(i + 1, j + 1), P(i, j + 1)))])
pack = lambda T: base64.b64encode((np.asarray(T).reshape(-1) * 8000).round().astype(np.int16).tobytes()).decode()
def helmet(*parts): return dict(op=pack(np.vstack([dome(0), spike])), parts=[dict(p=pack(T), q=q) for T, q in parts])
def tetra(at, w, h): c = np.array(at, float); q = [c + [w, 0, 0], c + [-w / 2, w, 0], c + [-w / 2, -w, 0], c + [0, 0, h]]; return np.array([[q[a], q[b], q[c_]] for a, b, c_ in ((0, 1, 2), (0, 1, 3), (1, 2, 3), (2, 0, 3))])
copy = lambda T, k=1.15: (T - [0, 0, 1.65]) * k + [0, .01, 1.66]
def low(T, back): return (T[..., 2] < 1.66) & ((T[..., 1] < -.02) if back else (T[..., 1] > .02))
def moved(T, where, by): T = T.copy(); T[where] = T[where] * by[0] + by[1]; return T
spike = tetra([0, 0, 1.79], .02, .06); cap = dome(3); square = dome(3, lambda a, t: 1 + .15 * np.sin(2 * a) ** 2)
back, front, deep = moved(cap, low(cap, True), ([1.4, 1.4, 1], 0)), moved(cap, low(cap, False), ([1.4, 1.4, 1], 0)), moved(cap, low(cap, True), (1, [0, 0, -.03]))
big = (spike - [0, 0, 1.79]) * 1.5 + [0, 0, 1.79]; other = tetra([.05, 0, 1.87], .05, .02)
M, C, G, A, K = H.METAL, H.CHEEK, H.NOSE, H.HAIR, H.TOP
cases = [('plain copy', helmet((copy(cap), M), (copy(spike), K)), [], True), ('squarer', helmet((copy(square), M)), [], False), ('stretched', helmet((copy(cap) * [1.15, 1, 1], M)), [], False),
         ('stretched, own width ordered', helmet((copy(cap) * [1.15, 1, 1], M)), ['own width and length'], True), ('made-up knob', helmet((copy(cap), M), (copy(other), K)), ['metal on top'], False),
         ('bigger knob not ordered', helmet((copy(cap), M), (copy(big), K)), [], False), ('bigger knob ordered', helmet((copy(cap), M), (copy(big), K)), ['metal on top'], True),
         ('neck guard not ordered', helmet((copy(back), M)), [], False), ('neck guard ordered', helmet((copy(back), M)), ['neck guard'], True), ('front rim ordered', helmet((copy(front), M)), ['front rim'], True), ('front rim with a neck guard order', helmet((copy(front), M)), ['neck guard'], False),
         ('lower back ordered', helmet((copy(deep), M)), ['lower back'], True), ('squarer cheek guard', helmet((copy(cap), M), (copy(square), C)), ['front rim', 'lower back', 'nose guard', 'plumes', 'metal on top'], False), ('squarer with every general order', helmet((copy(square), M)), ['front rim', 'lower back', 'nose guard', 'plumes', 'metal on top'], False)]
bad = [n for n, h, o, ok in cases if (H.check(h, o) is None) != ok]
print('FAIL ' + ', '.join(bad) if bad else 'PASS the copy check: %d cases' % len(cases)); sys.exit(bool(bad))
