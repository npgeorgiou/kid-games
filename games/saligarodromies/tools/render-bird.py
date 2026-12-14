#!/usr/bin/env python3
"""Renders the owner's animated bird (art/model/bird.fbx) into art/bird/: bird-idle-up-NN.webp and bird-idle-down-NN.webp
(facing the coming snail on a straight that climbs or comes down) and bird-fly-NN.webp (flying off), flat-shaded low poly seen from the track's isometric height. Needs numpy and Pillow.
Standard technique: linear blend skinning, then a z-buffer rasteriser, supersampled."""
import pathlib, sys, math
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from raster import SS, render, view
from fbx import parse

here = pathlib.Path(__file__).resolve().parent.parent
SIZE, ELEVATION = 192, math.radians(30)
# the bird faces +z; turn 0 looks at the camera, -45 down-left and -135 up-left along the isometric track (owner: animals
# look straight along the track): it stands facing the coming snail, down-left on a straight that climbs, up-left on one
# that comes down, and flies off up-left, looking where it goes
CLIPS = {'idle-up': ('idle', 12, math.radians(-45)), 'idle-down': ('idle', 12, math.radians(-135)), 'fly': ('fly', 16, math.radians(-135))}   # picture: clip, frames, turn
SECOND = 46186158000

top = parse(here / 'art' / 'model' / 'bird.fbx')
objects = {p[0]: (name, p, {k[0]: k for k in kids}, kids) for name, p, kids in top['Objects']}
links = [p for _, p, _ in top['Connections']]
into = {}
for link in links: into.setdefault(link[2], []).append((link[1], link[3] if len(link) > 3 else None))
parent = {c: p for _, c, p, *_ in links if objects.get(c, ('',))[0] == 'Model' and objects.get(p, ('',))[0] == 'Model'}
def properties(obj):
    return {p[0]: p[4:] for _, p, _ in obj[2]['Properties70'][2]} if 'Properties70' in obj[2] else {}

def matrix(t=(0, 0, 0), r=(0, 0, 0), s=(1, 1, 1)):
    x, y, z = np.radians(r)
    rx = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]])
    ry = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])
    rz = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]])
    m = np.eye(4); m[:3, :3] = rz @ ry @ rx @ np.diag(s); m[:3, 3] = t
    return m

def curves(clip):   # (model, property, axis) -> (times, values) of one animation
    stack = next(i for i, o in objects.items() if o[0] == 'AnimationStack' and o[1][1].split('|')[-1].startswith(clip))
    out = {}
    for layer, _ in into[stack]:
        for node, _ in into.get(layer, []):
            model, prop = next((l[2], l[3]) for l in links if l[1] == node and len(l) > 3)
            for curve, axis in into.get(node, []):
                kids = objects[curve][2]
                out[model, prop, 'XYZ'.index(axis[-1])] = (kids['KeyTime'][1][0], kids['KeyValueFloat'][1][0])
    return out, properties(objects[stack])['LocalStop'][0]

def pose(anim, time):
    done = {}
    def world(i):
        if i not in done:
            p = properties(objects[i])
            def value(name, default):
                v = list(p.get(name, default))
                for axis in range(3):
                    if (i, name, axis) in anim: v[axis] = np.interp(time, *anim[i, name, axis])
                return v
            turn = matrix(r=p.get('PreRotation', (0, 0, 0))) @ matrix(r=value('Lcl Rotation', (0, 0, 0)))
            local = matrix(t=value('Lcl Translation', (0, 0, 0))) @ turn @ matrix(s=value('Lcl Scaling', (1, 1, 1)))
            done[i] = world(parent[i]) @ local if i in parent else local
        return done[i]
    return world

mesh = next(o for o in objects.values() if o[0] == 'Geometry')[2]
points = mesh['Vertices'][1][0].reshape(-1, 3)
points = np.c_[points, np.ones(len(points))]
colour_layer = {k[0]: k for k in mesh['LayerElementColor'][2]}
colours = colour_layer['Colors'][1][0].reshape(-1, 4)[colour_layer['ColorIndex'][1][0], :3]
triangles, corner_colours, polygon = [], [], []
for corner, index in enumerate(mesh['PolygonVertexIndex'][1][0]):
    polygon.append((int(~index if index < 0 else index), corner))
    if index < 0:
        for k in range(1, len(polygon) - 1):
            tri = (polygon[0], polygon[k], polygon[k + 1])
            triangles.append([v for v, _ in tri]); corner_colours.append(np.mean([colours[c] for _, c in tri], axis=0))
        polygon = []
clusters = []
for i, o in objects.items():
    if o[0] == 'Deformer' and o[1][2] == 'Cluster' and 'Indexes' in o[2]:
        bone = next(c for c, _ in into[i] if objects[c][0] == 'Model')
        clusters.append((bone, o[2]['Indexes'][1][0], o[2]['Weights'][1][0], o[2]['Transform'][1][0].reshape(4, 4).T))

def skin(world):
    out, total = np.zeros_like(points), np.zeros(len(points))
    for bone, index, weight, bind in clusters:
        out[index] += weight[:, None] * (points[index] @ (world(bone) @ bind).T); total[index] += weight
    return out[:, :3] / total[:, None]

frames = {}
for name, (clip, count, turn) in CLIPS.items():
    anim, length = curves(clip)
    frames[name] = [view(skin(pose(anim, length * k / count)), turn, ELEVATION) for k in range(count)]
# one scale for every frame; each clip is centred on its own frames, the standing bird's feet at the same height
spans = {clip: (np.min([f.min(0) for f in fs], axis=0), np.max([f.max(0) for f in fs], axis=0)) for clip, fs in frames.items()}
scale = SIZE * SS * 0.96 / max((hi - lo)[:2].max() for lo, hi in spans.values())
for clip, fs in frames.items():
    lo, hi = spans[clip]; centre = (lo + hi) / 2
    for k, f in enumerate(fs):
        render(f, triangles, corner_colours, scale, centre, SIZE).save(here / 'art' / 'bird' / ('bird-%s-%02d.webp' % (clip, k)), quality=90)
    print(clip, len(fs), 'frames; bottom at', round(float((hi[1] - centre[1]) * scale / (SIZE * SS)), 3))
