#!/usr/bin/env python3
"""Renders the owner's low poly chicken (art/model/chicken.blend) walking into art/chicken/chicken-walk-NN.webp: the
chaser of the chase levels, walking along the track to the right, flat-shaded and seen from the track's isometric
height. The model has no colours or animation, so both are made here. Needs numpy and Pillow.
Standard technique: a procedural walk cycle (legs swing about the hips, body bobs, head thrusts), then the z-buffer
rasteriser, supersampled."""
import pathlib, sys, math
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from raster import SS, render, view
from blend import mesh

here = pathlib.Path(__file__).resolve().parent.parent
SIZE, ELEVATION, TURN, FRAMES = 192, math.radians(30), math.radians(65), 12   # TURN: its front turned to the right
HIP, NECK = 4.6, 10.6   # model heights: below HIP are the legs, above NECK and forward is the head
SWING, LIFT, BOB, THRUST = math.radians(28), 0.45, 0.18, 0.45   # leg swing, foot lift, body bob, head thrust

points, faces = mesh(here / 'art' / 'model' / 'chicken.blend')
p = np.array(points)
triangles = np.array([(f[0], f[i], f[i + 1]) for f in faces for i in range(1, len(f) - 1)])

def colour(t):   # a white hen: red comb and wattles, yellow beak and legs, black eyes (by where the face is)
    x, y, z = p[t].mean(0)
    v = p[t]
    if ((v[:, 1] > 11.94) & (v[:, 1] < 12.38) & (v[:, 2] > 3.78) & (v[:, 2] < 4.14) & (abs(v[:, 0]) > 0.53) & (abs(v[:, 0]) < 0.83)).all(): return np.array([0.05, 0.05, 0.05])   # the eyes: small separate pieces
    if y < HIP: return np.array([0.95, 0.62, 0.12])
    if y > 12.7 and z < 4.6: return np.array([0.85, 0.1, 0.08])
    if z > 4.4 and 11.2 < y < 12.6: return np.array([0.98, 0.72, 0.15])
    if 10.4 < y < 11.5 and z > 3.0 and abs(x) < 0.7: return np.array([0.85, 0.1, 0.08])
    return np.array([0.93, 0.91, 0.86])
colours = [colour(t) for t in triangles]

def walk(k):   # the pose at k (0..1) of one walk cycle: two steps
    a = 2 * math.pi * k; q = p.copy()
    legs = p[:, 1] < HIP
    for side, phase in ((-1, 0), (1, math.pi)):
        on = legs & (np.sign(p[:, 0]) == side)
        swing = math.sin(a + phase) * SWING; lift = max(0, math.cos(a + phase)) * LIFT   # the foot coming forward is lifted
        dy, dz = p[on, 1] - HIP, p[on, 2]
        q[on, 1] = HIP + dy * math.cos(swing) - dz * math.sin(swing) + lift * (HIP - p[on, 1]) / (HIP - p[:, 1].min())
        q[on, 2] = dy * math.sin(swing) + dz * math.cos(swing)
    up = ~legs
    q[up, 1] += BOB * abs(math.cos(a))   # highest as each leg passes under the body
    head = np.clip((p[:, 1] - NECK) / 1.0, 0, 1) * np.clip((p[:, 2] - 1.0) / 1.5, 0, 1)   # the head and neck, blended in
    q[:, 2] += head * THRUST * math.sin(2 * a)   # the head thrusts forward once a step
    return q

frames = [view(walk(k / FRAMES), TURN, ELEVATION) for k in range(FRAMES)]
lo, hi = np.min([f.min(0) for f in frames], axis=0), np.max([f.max(0) for f in frames], axis=0)
scale, centre = SIZE * SS * 0.96 / (hi - lo)[:2].max(), (lo + hi) / 2
(here / 'art' / 'chicken').mkdir(exist_ok=True)
for k, f in enumerate(frames):
    render(f, triangles, colours, scale, centre, SIZE).save(here / 'art' / 'chicken' / ('chicken-walk-%02d.webp' % k), quality=90)
print(FRAMES, 'frames; bottom at', round(float((hi[1] - centre[1]) * scale / (SIZE * SS)), 3))
