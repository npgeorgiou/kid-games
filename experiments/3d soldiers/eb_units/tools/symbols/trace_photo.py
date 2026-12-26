#!/usr/bin/env python3
"""Turns a finished vector or drawing of real ancient art, found online, into a reference for trace_figures.py: its black on transparent, nothing drawn.

Usage: trace_photo.py [name ...]     (no name: all; needs opencv, numpy)
references/sources/<name>.json says how, references/sources/<name>.jpg (or .png) is the picture; writes references/<name>.png.
1. "crop" [x0, y0, x1, y1] cuts the picture; "erase" polygons [x, y, ...] (in the cropped picture) cut away other things in it, such as letters or a coin's rim.
2. The figure is every pixel darker ("keep": "dark") or lighter ("light") than "level"; "pieces" keeps that many of the largest pieces.
3. "from" says where the picture comes from (link or picture number).
"""
import glob, json, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, 'references'); K = 4      # written K times larger than the picture

def make(name):
    how = json.load(open(f'{REF}/sources/{name}.json')); im = cv2.imread(glob.glob(f'{REF}/sources/{name}.[jp][pn]g')[0])
    x0, y0, x1, y1 = how.get('crop', (0, 0, im.shape[1], im.shape[0])); g = cv2.cvtColor(im[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
    m = (g < how['level'] if how['keep'] == 'dark' else g > how['level']).astype(np.uint8)
    for e in how.get('erase', []): cv2.fillPoly(m, [np.array(e, np.int32).reshape(-1, 2)], 0)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8); m = np.isin(lab, 1 + np.argsort(-st[1:, 4])[:how.get('pieces', 1)]).astype(np.uint8)
    out = np.zeros((m.shape[0] * K, m.shape[1] * K, 4), np.uint8); out[..., 3] = cv2.resize(m * 255, None, fx=K, fy=K, interpolation=cv2.INTER_LINEAR)
    cv2.imwrite(f'{REF}/{name}.png', out)
for n in sys.argv[1:] or [os.path.basename(f)[:-5] for f in glob.glob(f'{REF}/sources/*.json')]: make(n); print(n)
