#!/usr/bin/env python3
"""The copy check itself: a plain copy passes; a squarer, a stretched, a bent one and a made-up knob do not; an ordered part may differ only where it was ordered."""
import base64, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import helmet_copy as H
def dome(first, wide=lambda a, t: 1.):
    """8 rings of 12 points, the head below them too; first: the lowest ring that is taken"""
    P = lambda i, j: (lambda a, t: np.array([.1 * np.cos(t) * np.sin(a) * wide(a, t), .13 * np.cos(t) * np.cos(a) * wide(a, t), 1.65 + .15 * np.sin(t)]))(i * np.pi / 6, -1.2 + .3375 * j)
    return np.array([t for i in range(12) for j in range(first, 8) for t in ((P(i, j), P(i + 1, j), P(i + 1, j + 1)), (P(i, j), P(i + 1, j + 1), P(i, j + 1)))])
pack = lambda T: base64.b64encode((np.asarray(T).reshape(-1) * 8000).round().astype(np.int16).tobytes()).decode()
def helmet(*parts): return dict(op=pack(dome(0)), parts=[dict(p=pack(T), c=c) for T, c in parts])
copy = lambda T, k=1.15: (T - [0, 0, 1.65]) * k + [0, .01, 1.66]
cap = dome(3); square = dome(3, lambda a, t: 1 + .15 * np.sin(2 * a) ** 2); back = cap.copy(); low = (back[..., 1] < -.02) & (back[..., 2] < 1.64); back[low] *= [1.5, 1.5, 1]
knob = np.array([[[0, 0, 1.84], [.03, 0, 1.92], [-.03, 0, 1.92]]])
cases = [('plain copy', helmet((copy(cap), 0)), [], True), ('squarer', helmet((copy(square), 0)), [], False), ('stretched', helmet((copy(cap) * [1.15, 1, 1], 0)), [], False),
         ('made-up knob', helmet((copy(cap), 0), (knob, 0)), [], False), ('neck guard not ordered', helmet((copy(back), 0)), [], False), ('neck guard ordered', helmet((copy(back), 0)), ['neck guard'], True), ('squarer with a neck guard order', helmet((copy(square), 0)), ['neck guard'], False)]
bad = [n for n, h, o, ok in cases if (H.check(h, o) is None) != ok]
print('FAIL ' + ', '.join(bad) if bad else 'PASS the copy check: %d cases' % len(cases)); sys.exit(bool(bad))
