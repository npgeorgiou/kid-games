"""Flat-shaded z-buffer rasteriser, supersampled: the owner's 3D models are drawn into the game's pictures with it.
Screen space: x right, y down, z towards the camera. Needs numpy and Pillow."""
import math
import numpy as np
from PIL import Image

SS = 4
LIGHT = np.array([-0.4, -0.7, 0.6]) / np.linalg.norm([-0.4, -0.7, 0.6])

def flat(rgb, normal):   # a matte face: brighter the more it turns to the light
    return rgb * (0.62 + 0.5 * max(0, normal @ LIGHT))

def view(vertices, turn, elevation):
    """A model (y up) turned by turn about its upright axis (0: its z looks at the camera, + to the right), seen from
    elevation above the ground, in screen space."""
    c, s = math.cos(turn), math.sin(turn)
    x, z = vertices[:, 0] * c + vertices[:, 2] * s, vertices[:, 2] * c - vertices[:, 0] * s
    y = vertices[:, 1] * math.cos(elevation) - z * math.sin(elevation)
    return np.c_[x, -y, vertices[:, 1] * math.sin(elevation) + z * math.cos(elevation)]

def render(v, triangles, colours, scale, centre, size, shade=flat):
    """colours: one 0..1 linear colour for each triangle, or a function (triangle, wb, wc) giving each pixel's."""
    n = size * SS
    screen = np.c_[(v[:, 0] - centre[0]) * scale + n / 2, (v[:, 1] - centre[1]) * scale + n / 2, v[:, 2]]
    image, depth = np.zeros((n, n, 4), np.uint8), np.full((n, n), -np.inf)
    for tri, colour in zip(triangles, colours):
        a, b, c = screen[tri]
        normal = np.cross(v[tri[1]] - v[tri[0]], v[tri[2]] - v[tri[0]]); normal /= np.linalg.norm(normal) or 1
        if normal[2] < 0: normal = -normal
        x0, y0 = np.floor(np.min([a, b, c], axis=0)[:2]).astype(int); x1, y1 = np.ceil(np.max([a, b, c], axis=0)[:2]).astype(int)
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(area) < 1e-9: continue
        x, y = np.meshgrid(np.arange(max(x0, 0), min(x1 + 1, n)) + 0.5, np.arange(max(y0, 0), min(y1 + 1, n)) + 0.5)
        wb = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / area
        wc = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / area
        z = a[2] + wb * (b[2] - a[2]) + wc * (c[2] - a[2])
        px, py = x.astype(int), y.astype(int)
        hit = (wb >= 0) & (wc >= 0) & (wb + wc <= 1) & (z > depth[py, px])
        paint = colour(wb[hit], wc[hit]) if callable(colour) else np.tile(np.clip(colour, 0, 1) ** (1 / 2.2), (hit.sum(), 1))
        depth[py[hit], px[hit]] = z[hit]
        image[py[hit], px[hit], :3] = np.clip(shade(paint, normal) * 255, 0, 255); image[py[hit], px[hit], 3] = 255
    return Image.fromarray(image).convert('RGBa').resize((size, size), Image.LANCZOS).convert('RGBA')
