"""The shields of Europa Barbarorum 2 as symbols (eb2_shields.json, written by tools/eb2_shields/9_draw.py): drawn by hand over the mod's own 2048-pixel paint, one colour, the shield
100 high with its middle at 0,0 (outlines in hundredths); free = its symbols and fields without the borders and lines; half = half the shield's width; each with its factions and cultures, its units and its tags (the words of shield_tags.txt)."""
import json, os
import numpy as np
from shapely.geometry import Polygon
from pen import G

SHIELDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'eb2_shields.json'), encoding='utf-8'))
def shape(rings):
    """Even-odd: an outline inside another is a hole."""
    g = Polygon()
    for p in sorted((Polygon(np.array(r) / 100).buffer(0) for r in rings), key=lambda p: -p.area): g = g.symmetric_difference(p)
    return G(g)
for s in SHIELDS: s['shape'], s['free'] = shape(s.pop('rings')), shape(s.pop('free')); s['tags'] = [p.split() for p in s['tags'].split(';')]
D = {s['name']: s['shape'] for s in SHIELDS}
