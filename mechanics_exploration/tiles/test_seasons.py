"""Short look test of the seasonal tiles (owner 3 Dec: "at summer the grass is also a bit yellow").
Checks: in spring and summer the grass of every forest tile is green, not yellow: its mean hue is at least 100 degrees
(pure yellow is 60, pure green 120; the drawn grass is 94). Run: python3 -I test_seasons.py"""
import sys, glob, os
import numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from make_seasons import rgb2hsv
GREEN_ENOUGH=100
fails=0
for season in ['spring','summer']:
    for f in sorted(glob.glob(os.path.join(HERE,season,'forest','*.webp'))):
        a=np.asarray(Image.open(f).convert('RGBA')).astype(float)/255; h,s,v=rgb2hsv(a[...,:3])
        grass=(h>.15)&(h<.36)&(v>.28)&(s>.1)&(a[...,3]>.5)
        hue=h[grass].mean()*360 if grass.any() else GREEN_ENOUGH
        ok=hue>=GREEN_ENOUGH; fails+=not ok
        if not ok: print(f'FAIL {season} {os.path.basename(f)} grass hue {hue:.0f}')
print('PASS spring and summer grass is green' if not fails else f'FAIL {fails} tiles with yellow grass')
sys.exit(1 if fails else 0)
