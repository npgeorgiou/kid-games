"""Ties the drawn shields of the first mod to the mod's own pictures of them.

1. python3 eb_symbols.py <EB Data folder> <pictures>             the mod's pictures, and units.json: which units carry each
2. python3 eb1_originals.py <pictures> <sheet.png>               every shield without its original beside the pictures its units carry, numbered
3. python3 eb1_originals.py <pictures> "<shield>=<number or picture file>" ...   after looking at the sheet (a banner, emblem, armour: the file in <pictures>): writes symbols/originals/eb1/<shield>.webp and symbols/eb1_shields.json
Then unit_maker/add_shields.py and unit_maker/build.py. A shield none of whose pictures shows the drawing stays without one.
"""
import json, os, re, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); LIST = HERE + '/symbols/eb1_shields.json'; OUT = HERE + '/symbols/originals/eb1/'
shields = json.load(open(LIST, encoding='utf-8')); folder = sys.argv[1]; worn = json.load(open(folder + '/units.json', encoding='utf-8')); pictures = list(worn)
short = lambda u: re.sub(r'\s*\(.*', '', u).strip()
def drawing(t, s):
    """The drawn shield, s pixels high and wide."""
    im = np.full((s, s), 255, np.uint8); k = s / max(2000, t['w']); rings = []
    for q in t['d'].split('M'):
        v = [float(x) for x in re.findall(r'-?\d+\.?\d*', q)]
        if len(v) > 5: rings.append(np.cumsum(np.array(v[:len(v) // 2 * 2]).reshape(-1, 2), 0))
    cv2.fillPoly(im, [((r * k + ((s - t['w'] * k) / 2, (s - 2000 * k) / 2)) * 16).astype(np.int32) for r in rings], 0, 8, 4); return Image.fromarray(im)
def picture(i, s):
    a = Image.open(f'{folder}/{pictures[int(i)] if str(i).isdigit() else i}').convert('RGBA'); a.thumbnail((s, s)); im = Image.new('RGB', a.size, (247, 245, 240)); im.paste(a, (0, 0), a); return im
if '=' in sys.argv[2]:
    for pair in sys.argv[2:]:
        name, i = pair.rsplit('=', 1); f = name.replace(':', ' -') + '.webp'; shields[name]['original'] = f; picture(i, 320).save(OUT + f, quality=80)
    json.dump(shields, open(LIST, 'w', encoding='utf-8'), ensure_ascii=False, indent=0); sys.exit()
rows = []
for t in json.load(open(HERE + '/../source/symbols/symbols.json', encoding='utf-8')):
    e = shields.get(t['name']) if t['set'] == 'eb1' else None
    if e and e['what'] == 'shield' and not e['original']:
        units = {short(u) for u in t['units']}; c = [i for i, p in enumerate(pictures) if units & {short(u) for u in worn[p]}]; rows += [(t, c[j:j + 8], j) for j in range(0, len(c) or 1, 8)]
z = 130; W = 9 * z; sheet = Image.new('RGB', (2 * W, -(-len(rows) // 2) * (z + 14)), 'white'); d = ImageDraw.Draw(sheet)
for n, (t, c, j) in enumerate(rows):
    x, y = n % 2 * W, n // 2 * (z + 14); d.text((x, y), t['name'] + ' | ' + ', '.join(t['homes'][:2]) + (' (more)' if j else '' if c else ' | no picture of its units'), 'black'); sheet.paste(drawing(t, z), (x, y + 14))
    for k, i in enumerate(c): sheet.paste(picture(i, z - 4), (x + (k + 1) * z, y + 14)); d.text((x + (k + 1) * z, y), str(i), 'red')
sheet.save(sys.argv[2]); print(len({t['name'] for t, _, _ in rows}), 'shields without their original', sheet.size)
