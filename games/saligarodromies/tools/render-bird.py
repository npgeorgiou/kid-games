#!/usr/bin/env python3
"""Renders the owner's animated bird (art/model/bird.fbx) into art/bird/: bird-idle-NN.webp (facing the coming snail) and
bird-fly-NN.webp (flying off), flat-shaded low poly seen from the track's isometric height. Needs numpy and Pillow.
Standard technique: linear blend skinning, then a z-buffer rasteriser, supersampled."""
import pathlib, struct, zlib, math
import numpy as np
from PIL import Image

here = pathlib.Path(__file__).resolve().parent.parent
SIZE, SS, ELEVATION = 192, 4, math.radians(30)
CLIPS = {'idle': (12, math.radians(-60)), 'fly': (16, math.radians(-70))}   # frames, turn: 0 looks at the camera, - left, + right
SECOND = 46186158000

def parse(path):
    d = path.read_bytes(); big = struct.unpack_from('<I', d, 23)[0] >= 7500
    def node(o):
        end, n, _ = struct.unpack_from('<QQQ' if big else '<III', d, o); o += 24 if big else 12
        length = d[o]; name = d[o+1:o+1+length].decode(); o += 1 + length
        if end == 0: return None, o
        props = []
        for _ in range(n):
            t = chr(d[o]); o += 1
            if t in 'YCIFDL':
                f = '<' + {'Y': 'h', 'C': '?', 'I': 'i', 'F': 'f', 'D': 'd', 'L': 'q'}[t]; props.append(struct.unpack_from(f, d, o)[0]); o += struct.calcsize(f)
            elif t in 'SR':
                k = struct.unpack_from('<I', d, o)[0]; o += 4; b = d[o:o+k]; o += k; props.append(b.decode('latin1') if t == 'S' else b)
            else:
                count, packed, k = struct.unpack_from('<III', d, o); o += 12; b = d[o:o+k]; o += k
                if packed: b = zlib.decompress(b)
                props.append(np.array(struct.unpack('<%d%s' % (count, {'f': 'f', 'd': 'd', 'l': 'q', 'i': 'i', 'b': '?'}[t]), b)))
        kids = []
        while o < end:
            kid, o = node(o)
            if kid: kids.append(kid)
        return (name, props, kids), end
    o, top = 27, {}
    while True:
        k, o = node(o)
        if not k: return top
        top[k[0]] = k[2]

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

def view(vertices, turn):   # screen x right, y down, depth towards the camera
    v = vertices @ matrix(r=(0, math.degrees(turn), 0))[:3, :3].T
    y = v[:, 1] * math.cos(ELEVATION) - v[:, 2] * math.sin(ELEVATION)
    z = v[:, 1] * math.sin(ELEVATION) + v[:, 2] * math.cos(ELEVATION)
    return np.c_[v[:, 0], -y, z]

def render(v, scale, centre):
    n = SIZE * SS
    screen = np.c_[(v[:, 0] - centre[0]) * scale + n / 2, (v[:, 1] - centre[1]) * scale + n / 2, v[:, 2]]
    image, depth = np.zeros((n, n, 4), np.uint8), np.full((n, n), -np.inf)
    light = np.array([-0.4, -0.7, 0.6]); light /= np.linalg.norm(light)
    for tri, colour in zip(triangles, corner_colours):
        a, b, c = screen[tri]
        normal = np.cross(v[tri[1]] - v[tri[0]], v[tri[2]] - v[tri[0]]); normal /= np.linalg.norm(normal) or 1
        if normal[2] < 0: normal = -normal
        shade = 0.62 + 0.5 * max(0, normal @ light)
        rgb = np.clip((np.clip(colour, 0, 1) ** (1 / 2.2)) * shade * 255, 0, 255)   # the model's colours are linear
        x0, y0 = np.floor(np.min([a, b, c], axis=0)[:2]).astype(int); x1, y1 = np.ceil(np.max([a, b, c], axis=0)[:2]).astype(int)
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(area) < 1e-9: continue
        x, y = np.meshgrid(np.arange(max(x0, 0), min(x1 + 1, n)) + 0.5, np.arange(max(y0, 0), min(y1 + 1, n)) + 0.5)
        wb = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / area
        wc = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / area
        z = a[2] + wb * (b[2] - a[2]) + wc * (c[2] - a[2])
        px, py = x.astype(int), y.astype(int)
        hit = (wb >= 0) & (wc >= 0) & (wb + wc <= 1) & (z > depth[py, px])
        depth[py[hit], px[hit]] = z[hit]; image[py[hit], px[hit]] = (*rgb, 255)
    return Image.fromarray(image).convert('RGBa').resize((SIZE, SIZE), Image.LANCZOS).convert('RGBA')

frames = {}
for clip, (count, turn) in CLIPS.items():
    anim, length = curves(clip)
    frames[clip] = [view(skin(pose(anim, length * k / count)), turn) for k in range(count)]
# one scale for every frame; each clip is centred on its own frames, the standing bird's feet at the same height
spans = {clip: (np.min([f.min(0) for f in fs], axis=0), np.max([f.max(0) for f in fs], axis=0)) for clip, fs in frames.items()}
scale = SIZE * SS * 0.96 / max((hi - lo)[:2].max() for lo, hi in spans.values())
for clip, fs in frames.items():
    lo, hi = spans[clip]; centre = (lo + hi) / 2
    for k, f in enumerate(fs):
        render(f, scale, centre).save(here / 'art' / 'bird' / ('bird-%s-%02d.webp' % (clip, k)), quality=90)
    print(clip, len(fs), 'frames; bottom at', round(float((hi[1] - centre[1]) * scale / (SIZE * SS)), 3))
