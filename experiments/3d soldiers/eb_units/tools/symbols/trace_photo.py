#!/usr/bin/env python3
"""Turns a finished vector of a symbol, found online, into a reference for trace_figures.py: the symbol cut out of the picture, its dark ink as black on transparent, nothing erased or changed.

Usage: trace_photo.py [name ...]     (no name: all; needs opencv, numpy)
references/sources/<name>.json says how, references/sources/<name>.jpg (or .png) is the picture as found; writes references/<name>.png.
1. "crop" [x0, y0, x1, y1] cuts the symbol out of a bigger picture.
2. The figure is every pixel darker ("keep": "dark") or lighter ("light") than "level".
3. "drop" [[x0, y0, x1, y1], ...] blanks boxes of the crop that hold only pieces of neighbouring figures of the picture.
4. "from" says where the picture comes from (link or picture number).
"""
import glob, json, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, 'references'); K = 4      # written K times larger than the picture

def make(name):
    how = json.load(open(f'{REF}/sources/{name}.json')); g = cv2.imread(glob.glob(f'{REF}/sources/{name}.[jp][pn]g')[0], cv2.IMREAD_GRAYSCALE)
    x0, y0, x1, y1 = how.get('crop', (0, 0, g.shape[1], g.shape[0])); g = g[y0:y1, x0:x1]
    m = (g < how['level'] if how['keep'] == 'dark' else g > how['level']).astype(np.uint8)
    for a, b, c, d in how.get('drop', []): m[b:d, a:c] = 0
    out = np.zeros((m.shape[0] * K, m.shape[1] * K, 4), np.uint8); out[..., 3] = cv2.resize(m * 255, None, fx=K, fy=K, interpolation=cv2.INTER_LINEAR)
    cv2.imwrite(f'{REF}/{name}.png', out)
for n in sys.argv[1:] or [os.path.basename(f)[:-5] for f in glob.glob(f'{REF}/sources/*.json')]: make(n); print(n)
