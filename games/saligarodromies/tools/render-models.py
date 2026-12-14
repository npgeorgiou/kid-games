#!/usr/bin/env python3
"""Renders the owner's still models (art/model/) into the game's pictures: art/frog/frog-{up,down}-sit.webp (on a straight that climbs or comes down, facing the coming
snail) and frog-{up,down}-leap-N.webp (leaping off, legs from sitting to stretched),
art/bridge/planks.webp (lying along a lane that climbs) and art/gem/gem-NN.webp (one turn of the gem, in green).
Needs numpy and Pillow."""
import math, pathlib, re, sys
import numpy as np
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fbx import parse
from raster import LIGHT, SS, render, view

here = pathlib.Path(__file__).resolve().parent.parent
model = here / 'art' / 'model'
GEM_FRAMES = 144   # a tenth of a second each in the game: a slow turn

def fan(corners): return [(corners[0], corners[k], corners[k + 1]) for k in range(1, len(corners) - 1)]

def fit(views, size):   # one scale and centre for all the frames of a picture
    lo, hi = np.min([v.min(0) for v in views], axis=0), np.max([v.max(0) for v in views], axis=0)
    return size * SS * 0.94 / (hi - lo)[:2].max(), (lo + hi) / 2

def save(image, folder, name):
    (here / 'art' / folder).mkdir(exist_ok=True); image.save(here / 'art' / folder / (name + '.webp'), quality=90)

def frog():
    materials, points, triangles, colours = {}, [], [], []
    for words in map(str.split, (model / 'frog.mtl').read_text().splitlines()):
        if words[:1] == ['newmtl']: name = words[1]
        if words[:1] == ['Kd']: materials[name] = np.array(words[1:4], float)
    for words in map(str.split, (model / 'frog.obj').read_text().splitlines()):
        if words[:1] == ['v']: points.append(words[1:4])
        if words[:1] == ['usemtl']: colour = materials[words[1]]
        if words[:1] == ['f']:
            for tri in fan([int(w.split('/')[0]) - 1 for w in words[1:]]): triangles.append(list(tri)); colours.append(colour)
    sitting = np.array(points, float)   # it faces +x, its sides are +-z
    x, y, z = sitting.T
    side = np.clip((np.abs(z) - 3) / 2, 0, 1) * np.clip((7 - y) / 3, 0, 1)
    hind, fore = side * np.clip((2 - x) / 3, 0, 1), side * np.clip((x - 2) / 2, 0, 1)
    def leaping(k):   # k 0 sitting .. 1: hind legs stretched back, fore legs reaching forward
        return sitting + k * (hind[:, None] * np.array([-7.0, -2.5, 0]) + fore[:, None] * np.array([2.5, 1.0, 0]))
    # owner: animals look straight along the isometric track. Facing +x, turn -135 looks down-left, 135 up-left and 45
    # up-right. It sits facing the coming snail (down-left on a straight that climbs, up-left on one that comes down)
    # and leaps off the path at a right angle to the track, away from the screen's bottom, looking where it goes.
    for straight, sit, leap in (('up', -135, 135), ('down', 135, 45)):
        views = [view(sitting, math.radians(sit), math.radians(30))] + [view(leaping(k / 5), math.radians(leap), math.radians(30)) for k in range(6)]
        scale, centre = fit(views, 224)
        save(render(views[0], triangles, colours, scale, centre, 224), 'frog', 'frog-%s-sit' % straight)
        for k, v in enumerate(views[1:]): save(render(v, triangles, colours, scale, centre, 224), 'frog', 'frog-%s-leap-%d' % (straight, k))

def planks():
    objects = parse(model / 'planks.fbx')['Objects']
    of = lambda kind: [{k[0]: k for k in kids} for name, _, kids in objects if name == kind]
    mesh = of('Geometry')[0]
    materials = [next(p[4:] for _, p, _ in m['Properties70'][2] if p[0] == 'DiffuseColor') for m in of('Material')]
    used = {k[0]: k for k in mesh['LayerElementMaterial'][2]}['Materials'][1][0]
    p = mesh['Vertices'][1][0].reshape(-1, 3)
    points = np.c_[p[:, 0], p[:, 2], -p[:, 1]]   # the file has z up
    triangles, colours, polygon, n = [], [], [], 0
    for index in mesh['PolygonVertexIndex'][1][0]:
        polygon.append(int(~index if index < 0 else index))
        if index < 0:
            for tri in fan(polygon): triangles.append(list(tri)); colours.append(np.array(materials[used[n]]))
            polygon, n = [], n + 1
    v = view(points, math.radians(135), math.radians(30))   # their length runs up to the right, as the lane climbs
    save(render(v, triangles, colours, *fit([v], 256), 256), 'bridge', 'planks')

def gem():
    text = (model / 'gem.dae').read_text()
    def numbers(pattern, kind=float): return np.array(re.search(pattern, text, re.S).group(1).split(), kind)
    points = numbers(r'positions-array"[^>]*>([^<]*)<').reshape(-1, 3)
    points -= points.mean(axis=0)
    up = np.linalg.svd(points)[2][0]; up *= np.sign(up[1])   # roughly its long way
    for _ in range(20):   # stood up so its tip is straight above the middle of its foot; it turns about that line
        side = np.cross(up, [0, 0, 1]); side /= np.linalg.norm(side)
        points = points @ np.array([side, up, np.cross(side, up)]).T
        low, high = points[:, 1].min(), points[:, 1].max()
        foot = points[points[:, 1] < low + 0.12 * (high - low)].mean(axis=0)
        points -= [foot[0], 0, foot[2]]
        up = points[points[:, 1].argmax()] - [0, foot[1], 0]; up /= np.linalg.norm(up)
    uv = numbers(r'tex0-array"[^>]*>([^<]*)<').reshape(-1, 2)
    list_ = re.search(r'<polylist.*?</polylist>', text, re.S).group(0)
    offsets = {name: int(at) for at, name in re.findall(r'<input offset="(\d+)" semantic="(\w+)"', list_)}
    stride = max(offsets.values()) + 1
    if stride == 1: offsets = dict.fromkeys(offsets, 0)
    corners = np.array(re.search(r'<p>([^<]*)<', list_).group(1).split(), int).reshape(-1, stride)
    triangles, mapped, at = [], [], 0
    for count in map(int, re.search(r'<vcount>([^<]*)<', list_).group(1).split()):
        for tri in fan(range(at, at + count)):
            triangles.append([corners[c, offsets['VERTEX']] for c in tri]); mapped.append(uv[[corners[c, offsets['TEXCOORD']] for c in tri]])
        at += count
    texture = np.asarray(Image.open(model / 'gem.jpg').convert('L'), float)
    texture = texture / np.median(texture)   # the model's own facet edges and grain, without its colour
    def painted(t):
        def paint(wb, wc):
            p = t[0] + wb[:, None] * (t[1] - t[0]) + wc[:, None] * (t[2] - t[0])
            x = (p[:, 0] % 1 * (texture.shape[1] - 1)).astype(int); y = ((1 - p[:, 1] % 1) * (texture.shape[0] - 1)).astype(int)
            k = texture[y, x][:, None]
            return np.clip(k, 0, 1) * np.array([0.08, 0.72, 0.3]) + np.clip((k - 1) * 0.8, 0, 1) * np.array([0.8, 1, 0.85])
        return paint
    half = LIGHT + [0, 0, 1]; half /= np.linalg.norm(half)
    def glassy(rgb, normal):   # a hard shine on the faces that turn towards the light, darker in the others
        return rgb * (0.45 + 0.95 * max(0, normal @ LIGHT)) + max(0, normal @ half) ** 14 * 0.75
    views = [view(points, math.tau * k / GEM_FRAMES, math.radians(22)) for k in range(GEM_FRAMES)]
    scale, centre = fit(views, 128)
    for k, v in enumerate(views): save(render(v, triangles, [painted(t) for t in mapped], scale, centre, 128, glassy), 'gem', 'gem-%02d' % k)

frog(); planks(); gem()
