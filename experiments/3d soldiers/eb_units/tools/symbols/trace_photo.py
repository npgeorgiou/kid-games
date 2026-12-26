#!/usr/bin/env python3
"""Turns a finished vector of a symbol, found online, into a reference for trace_figures.py: the symbol cut out of the picture, its dark ink as black on transparent, nothing erased or changed.

Usage: trace_photo.py [name ...]     (no name: all; needs opencv, numpy)
references/sources/<name>.json says how, references/sources/<name>.jpg (or .png) is the picture as found; writes references/<name>.png.
1. "crop" [x0, y0, x1, y1] cuts the symbol out of a bigger picture; a list of such boxes cuts along their joined outline (for a symbol that a neighbour reaches into).
2. The figure is every pixel darker ("keep": "dark") or lighter ("light") than "level", or ("keep": "between") between the two levels of "level" [low, high]: a coloured fill whose darker drawn lines stay out as incised lines.
3. "part" (optional, 0..1) keeps only the pieces at least that share of the biggest one: cuts the symbol free of a frame that the crop box cannot leave out.
4. "drop" [[x0, y0, x1, y1], ...] blanks boxes of the crop that hold only pieces of neighbouring figures of the picture.
5. "from" says where the picture comes from (link or picture number).
"""
import glob, json, os, sys
import cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); REF = os.path.join(HERE, 'references'); K = 4      # written K times larger than the picture

def make(name):
    how = json.load(open(f'{REF}/sources/{name}.json')); g = cv2.imread(glob.glob(f'{REF}/sources/{name}.[jp][pn]g')[0], cv2.IMREAD_GRAYSCALE)
    boxes = how.get('crop', [0, 0, g.shape[1], g.shape[0]]); boxes = boxes if isinstance(boxes[0], list) else [boxes]
    inside = np.zeros(g.shape, bool)
    for a, b, c, d in boxes: inside[b:d, a:c] = True
    lv = how['level']; m = {'dark': lambda: g < lv, 'light': lambda: g > lv, 'between': lambda: (g > lv[0]) & (g < lv[1])}[how['keep']]() & inside
    ys, xs = np.where(inside); m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8)
    if 'part' in how:
        n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8); big = st[1:, 4].max(); m = np.isin(lab, [i for i in range(1, n) if st[i, 4] >= how['part'] * big]).astype(np.uint8)
    for a, b, c, d in how.get('drop', []): m[b:d, a:c] = 0
    out = np.zeros((m.shape[0] * K, m.shape[1] * K, 4), np.uint8); out[..., 3] = cv2.resize(m * 255, None, fx=K, fy=K, interpolation=cv2.INTER_LINEAR)
    cv2.imwrite(f'{REF}/{name}.png', out)
for n in sys.argv[1:] or [os.path.basename(f)[:-5] for f in glob.glob(f'{REF}/sources/*.json')]: make(n); print(n)
