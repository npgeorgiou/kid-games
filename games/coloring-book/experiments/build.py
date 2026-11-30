#!/usr/bin/env python3
"""Build src/brushes.html into one self-contained brushes.html (the brushes page): inlines src/brush-core.js,
each family's Krita presets (krita/presets/), its Krita reference picture (references/krita/) and Mixbox's table (../lib/mixbox, CC BY-NC 4.0)."""
import base64, gzip, json, pathlib, re, struct, zlib
here = pathlib.Path(__file__).resolve().parent
FAMILIES = [  # every family ported, in Krita's own order (the letter of its presets): name, Krita's picture (None: the manual has none; Thick paint is
    # Krita's RGBA bundle), its zoom to Krita's scale, the presets in the picture's order, where the first preset's strip starts (x, y) and the step down
    # to the next one, all in the picture's own pixels
    ('Eraser', 'a-erasers.png', 1, ['a)_Eraser_Circle', 'a)_Eraser_Small', 'a)_Eraser_Soft'], (10, 10), 170),
    ('Basic', None, 1, ['b)_Airbrush_Soft', 'b)_Basic-1', 'b)_Basic-2_Opacity', 'b)_Basic-3_Flow', 'b)_Basic-4_Flow_Opacity', 'b)_Basic-5_Size_default', 'b)_Basic-5_Size_Opacity', 'b)_Basic-6_Details'], None, None),
    ('Pencils', 'c-pencils.png', 1, ['c)_Pencil-1_Hard', 'c)_Pencil-2', 'c)_Pencil-3_Large_4B', 'c)_Pencil-4_Soft', 'c)_Pencil-5_Tilted', 'c)_Pencil-6_Quick_Shade'], (10, 10), 165),
    ('Ink', None, 1, ['d)_Ink-1_Precision', 'd)_Ink-2_Fineliner', 'd)_Ink-3_Gpen', 'd)_Ink-4_Pen_Rough', 'd)_Ink-7_Brush_Rough', 'd)_Ink-8_Sumi-e'], None, None),
    ('Markers', 'e-markers.png', 1, ['e)_Marker_Chisel_Smooth', 'e)_Marker_Details', 'e)_Marker_Dry'], (10, 10), 170),
    ('Dry Painting', 'f-dry-painting.png', 1, ['f)_Bristles-1_Details', 'f)_Bristles-2_Flat_Rough', 'f)_Bristles-3_Large_Smooth', 'f)_Bristles-4_Glaze', 'f)_Bristles-5_Flat', 'f)_Charcoal_Rock_Soft', 'f)_Dry_Roller'], (8, 6), 141.5),
    ('Dry Textured', 'g-dry-painting-textured.png', 1, ['g)_Dry_Bristles_Eroded', 'g)_Dry_Bristles', 'g)_Dry_Brushing', 'g)_Dry_Textured_Creases'], (10, 10), 170),
    ('Chalk, Pastel, Charcoal', 'h-chalk-pastel-charcoal.png', 1, ['h)_Chalk_Details', 'h)_Chalk_Grainy', 'h)_Chalk_Soft', 'h)_Charcoal_pencil_large', 'h)_Charcoal_Pencil_Medium', 'h)_Charcoal_Pencil_Thin'], (10, 10), 165),
    ('Wet painting', 'i-wet-painting.png', 1, ['i)_Wet_Bristles', 'i)_Wet_Bristles_Rough', 'i)_Wet_Circle', 'i)_Wet_Knife', 'i)_Wet_Paint_Details', 'i)_Wet_Paint', 'i)_Wet_Smear', 'i)_Wet_Textured_Soft'], (8, 6), 1264 / 8),
    ('Watercolors', 'j-watercolors.png', 1, ['j)_Watercolor_Fringe', 'j)_Watercolor_Texture', 'j)_Waterpaint_Hard_Edges', 'j)_Waterpaint_Soft_Edges'], (10, 10), 170),
    ('Thick paint', None, 1, ['m)_RGBA_01_Thick-dry', 'm)_RGBA_02_Thickpaint', 'm)_RGBA_03_Rake', 'm)_RGBA_04_Impasto', 'm)_RGBA_05_Impasto-details', 'm)_RGBA_06_Rock'], None, None),
    ('Stamps', 'z-stamps.png', 900 / 403, ['z)_Stamp_Bokeh', 'z)_Stamp_Floor', 'z)_Stamp_Grass', 'z)_Stamp_Grass_Patch', 'z)_Stamp_Hearts', 'z)_Stamp_Herbals', 'z)_Stamp_Leaves',
        'z)_Stamp_Mountains_Distant', 'z)_Stamp_Shoujo_Bubbles', 'z)_Stamp_Sparkles', 'z)_Stamp_Stylised_Tree', 'z)_Stamp_Vegetal', 'z)_Stamp_Water'], (4, 4), 992 / 13),
]
MIME = {'.png': 'image/png', '.svg': 'image/svg+xml'}
def data_url(f):  # GIMP brushes are raw pixels: gzipped (the page unzips them)
    raw = f.read_bytes() if f.suffix in MIME else gzip.compress(f.read_bytes(), 9)
    return 'data:%s;base64,%s' % (MIME.get(f.suffix, 'application/gzip'), base64.b64encode(raw).decode())
STRENGTH = dict(l.split(' = ') for l in (here / 'krita' / 'picture-strength.txt').read_text(encoding='utf-8').splitlines() if ' = ' in l and not l.startswith('#'))  # the pen pressure each preset's picture shows
PALETTES = {fn: cs.split() for fn, cs in (l.split(' = ') for l in (here / 'krita' / 'picture-palettes.txt').read_text(encoding='utf-8').splitlines() if ' = ' in l and not l.startswith('#'))}  # each preset's colours in its picture
NO_PICTURE_PALETTE = ['#ffffff', '#202020', '#1e88e5', '#e53935', '#fdd835', '#43a047']  # a family with no picture: white paper, black and the mixing colours
fams = [{'name': name, 'zoom': zoom, 'width': pic and struct.unpack('>I', (here / 'references' / 'krita' / pic).read_bytes()[16:20])[0], 'picture': pic and 'data:image/png;base64,' + base64.b64encode((here / 'references' / 'krita' / pic).read_bytes()).decode(),
         'presets': [{'id': fn[3:], 'file': fn, 'text': (here / 'krita' / 'presets' / (fn + '.txt')).read_text(encoding='utf-8'), 'row': pic and [x0 * zoom, (y0 + k * step) * zoom], 'strength': float(STRENGTH[fn]), 'palette': PALETTES.get(fn, NO_PICTURE_PALETTE),
                     'icon': 'data:image/webp;base64,' + base64.b64encode((here / 'krita' / 'icons' / (fn + '.webp')).read_bytes()).decode()} for k, fn in enumerate(files)]}
        for name, pic, zoom, files, (x0, y0), step in [(n, p, z, f, o or (0, 0), st) for n, p, z, f, o, st in FAMILIES]]
assets = {}  # every tip and texture the presets name
for fam in fams:
    for p in fam['presets']:
        for name in re.findall(r'filename="([^"]+)"', p['text']) + re.findall(r'^Texture/Pattern/Name = (.+)$', p['text'], re.M):
            f = here / 'krita' / ('patterns' if name in re.findall(r'^Texture/Pattern/Name = (.+)$', p['text'], re.M) else 'tips') / name
            assets[name] = data_url(f)
def png_rgb(f):  # an 8-bit RGB or RGBA png's RGB bytes, read raw (through a canvas the colours spoil where alpha is low)
    b = f.read_bytes(); w, h, depth, kind = struct.unpack('>IIBB', b[16:26]); n = {2: 3, 6: 4}[kind]; assert depth == 8
    data, i = b'', 8
    while i < len(b):
        size, tag = struct.unpack('>I4s', b[i:i + 8]); data += b[i + 8:i + 8 + size] if tag == b'IDAT' else b''; i += 12 + size
    raw, out, prev, stride = zlib.decompress(data), bytearray(), bytearray(w * n), w * n
    for y in range(h):
        ft, row = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for x in range(stride):  # PNG's row filters
            a, c, up = row[x - n] if x >= n else 0, prev[x - n] if x >= n else 0, prev[x]
            if ft == 1: row[x] = (row[x] + a) & 255
            elif ft == 2: row[x] = (row[x] + up) & 255
            elif ft == 3: row[x] = (row[x] + (a + up) // 2) & 255
            elif ft == 4: pa, pb, pc = abs(up - c), abs(a - c), abs(a + up - 2 * c); row[x] = (row[x] + (a if pa <= pb and pa <= pc else up if pb <= pc else c)) & 255
        out += bytes(v for x in range(w) for v in row[x * n:x * n + 3]); prev = row
    return bytes(out)
lut = base64.b64encode(gzip.compress(png_rgb(here.parent / 'lib' / 'mixbox' / 'mixbox_lut.png'), 9, mtime=0)).decode()  # Mixbox's table for the wet brushes' mixing
out = (here / 'src' / 'brushes.html').read_text(encoding='utf-8')
out = out.replace('/*%BRUSH_CORE%*/', (here / 'src' / 'brush-core.js').read_text(encoding='utf-8')).replace('/*%FAMILIES%*/[]', json.dumps(fams)).replace('/*%ASSETS%*/{}', json.dumps(assets)).replace("/*%MIXBOX_LUT%*/''", json.dumps(lut))
(here / 'brushes.html').write_text(out, encoding='utf-8')
print('wrote brushes.html', len(out), 'bytes')
