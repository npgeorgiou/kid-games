#!/usr/bin/env python3
"""Renders the owner's low poly chicken (art/model/chicken.blend) walking and pecking into art/chicken/chicken-H-NN.webp and
chicken-H-peckNN.webp (H: its heading, NN: the frame): the chaser of the chase levels, walking along the track, flat-shaded and seen from the track's isometric
height. The model has no colours or animation, so both are made here. Needs numpy and Pillow.
Standard technique: a procedural walk cycle (legs swing about the hips, body bobs, head thrusts), then the z-buffer
rasteriser, supersampled."""
import pathlib, sys, math
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from raster import SS, render, view
from blend import mesh

here = pathlib.Path(__file__).resolve().parent.parent
SIZE, ELEVATION, FRAMES, HEADINGS = 192, math.radians(30), 12, 5
# owner: it looks straight where it goes. It faces +z; turn 135 looks up-right and 45 down-right along the isometric
# track: HEADINGS pictures from up-right (0) through right to down-right (HEADINGS - 1), as the snails have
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

PECK_FRAMES, PITCH, NOD = 8, math.radians(58), math.radians(30)   # a peck: the body tips forward over the hips and the head nods on

def bend(q, on, angle, y0, z0):   # turns the points in `on` (0..1 each, blended) forward about the axis through (y0, z0)
    a = angle * on; dy, dz = q[:, 1] - y0, q[:, 2] - z0
    q[:, 1], q[:, 2] = y0 + dy * np.cos(a) - dz * np.sin(a), z0 + dy * np.sin(a) + dz * np.cos(a)

def peck(k):   # the pose at k (0..1) of one peck: down and back up
    a = math.sin(math.pi * k); q = p.copy()
    bend(q, np.clip((p[:, 1] - NECK) / 1.0, 0, 1) * np.clip((p[:, 2] - 1.0) / 1.5, 0, 1), NOD * a, NECK, 1.5)
    bend(q, np.clip((p[:, 1] - HIP) / 1.5, 0, 1), PITCH * a, HIP, 0.0)
    return q

poses = [walk(k / FRAMES) for k in range(FRAMES)]
pecks = {h: [view(peck(k / PECK_FRAMES), math.radians(135 - 90 * h / (HEADINGS - 1)), ELEVATION) for k in range(PECK_FRAMES)] for h in range(HEADINGS)}
frames = {h: [view(q, math.radians(135 - 90 * h / (HEADINGS - 1)), ELEVATION) for q in poses] for h in range(HEADINGS)}
every = [f for fs in frames.values() for f in fs]
lo, hi = np.min([f.min(0) for f in every], axis=0), np.max([f.max(0) for f in every], axis=0)
scale = SIZE * SS * 0.96 / (hi - lo)[:2].max(); centre = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0)   # one frame for all: its feet always at the same place
(here / 'art' / 'chicken').mkdir(exist_ok=True)
for h, fs in frames.items():
    for k, f in enumerate(fs): render(f, triangles, colours, scale, centre, SIZE).save(here / 'art' / 'chicken' / ('chicken-%d-%02d.webp' % (h, k)), quality=90)
for h, fs in pecks.items():   # a picture twice as wide round the walk's frame, for the head; the feet stay where they were
    for k, f in enumerate(fs): render(f, triangles, colours, scale, centre, 2 * SIZE).save(here / 'art' / 'chicken' / ('chicken-%d-peck%02d.webp' % (h, k)), quality=90)
print(HEADINGS * (FRAMES + PECK_FRAMES), 'frames; bottom at', round(float((hi[1] - centre[1]) * scale / (SIZE * SS)), 3))
