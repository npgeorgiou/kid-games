#!/usr/bin/env python3
"""Build src/brushes.html into two self-contained pages, inlining src/brush-core.js and Mixbox's table (../lib/mixbox, CC BY-NC 4.0):
brushes.html (the brushes page: each family's Krita presets, krita/presets/, beside its Krita reference picture, references/krita/) and
candidates.html (brushes from Krita's own sets and Krita brush packs offered for each drawing tool, krita/candidates/list.json, each named with its pack)."""
import base64, hashlib, gzip, io, json, pathlib, re, struct, zlib
from PIL import Image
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
MIME = {'.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg'}
def gimp_pattern_png(b):  # a GIMP pattern (.pat: header, then 8-bit grey, grey+alpha, RGB or RGBA rows) as a PNG, so the page reads it as a picture
    head, _, w, h, n = struct.unpack('>5I', b[:20]); px = b[head:head + w * h * n]
    mode = {1: 'L', 2: 'LA', 3: 'RGB', 4: 'RGBA'}[n]; buf = io.BytesIO(); Image.frombytes(mode, (w, h), px).save(buf, 'PNG'); return buf.getvalue()
def webp_lossless(png):  # the same picture, lossless, in less room (owner 5 Dec: the game must fit in GitHub's 100 MB); the page reads it through a canvas as before
    im = Image.open(io.BytesIO(png)); im.load()
    if im.mode not in ('L', 'LA', 'RGB', 'RGBA'): return None  # 16-bit, palette and other kinds stay PNG
    buf = io.BytesIO(); im.save(buf, 'WEBP', lossless=True, quality=100, method=4, exact=True); back = Image.open(io.BytesIO(buf.getvalue())).convert('RGBA')
    return buf.getvalue() if back.tobytes() == im.convert('RGBA').tobytes() else None  # only when it gives back the same pixels
def gimp_atlas(raw, hose):  # a GIMP brush (gbr) or hose (gih, many brushes) as its headers and one lossless opaque picture of all its pixels, side by side
    # (the page puts the file back together and reads it as before): [4 bytes: length of the JSON] JSON {head, frames: [[header base64, w, h, bpp]], cols, cw, ch} [WebP]
    p = 0; head = b''
    if hose: i = raw.index(b'\n'); p = raw.index(b'\n', i + 1) + 1; head = raw[:p]
    frames = []
    while p < len(raw):
        hs, _, w, h, bpp = struct.unpack('>5I', raw[p:p + 20]); frames.append((raw[p:p + hs], w, h, bpp, raw[p + hs:p + hs + w * h * bpp])); p += hs + w * h * bpp
    cw, ch = max(f[1] for f in frames), max(f[2] for f in frames); cols = max(1, min(len(frames), 16000 // cw)); rows = -(-len(frames) // cols)
    img = Image.new('RGB', (cw * cols, 2 * ch * rows))  # all opaque, so a canvas gives every value back exactly: colour (or grey) on top, a colour frame's alpha as grey in the bottom half
    for k, (_, w, h, bpp, px) in enumerate(frames):
        at = ((k % cols) * cw, (k // cols) * ch)
        if bpp == 1: img.paste(Image.frombytes('L', (w, h), px).convert('RGB'), at)
        else: f4 = Image.frombytes('RGBA', (w, h), px); img.paste(f4.convert('RGB'), at); img.paste(f4.getchannel('A').convert('RGB'), (at[0], at[1] + ch * rows))
    buf = io.BytesIO(); img.save(buf, 'WEBP', lossless=True, quality=100, method=4, exact=True)
    meta = json.dumps({'head': head.decode('latin-1'), 'frames': [[base64.b64encode(hd).decode(), w, h, bpp] for hd, w, h, bpp, _ in frames], 'cols': cols, 'cw': cw, 'ch': ch, 'rows': rows}).encode()
    return struct.pack('>I', len(meta)) + meta + buf.getvalue()
def data_url(f):  # pictures as they are (a GIMP pattern made a PNG); GIMP brushes are raw pixels: gzipped (the page unzips them)
    raw, suffix = f.read_bytes(), f.suffix.lower()
    if raw[:8] == b'\x89PNG\r\n\x1a\n': suffix = '.png'  # a picture saved without its ending, or with another
    elif suffix == '.pat': raw, suffix = gimp_pattern_png(raw), '.png'
    if suffix in ('.gih', '.gbr'): return 'data:application/x-gimp-atlas;base64,' + base64.b64encode(gimp_atlas(raw, suffix == '.gih')).decode()
    if suffix == '.png' and (w := webp_lossless(raw)): raw, suffix = w, '.webp'
    if suffix not in MIME: raw = gzip.compress(raw, 9)
    return 'data:%s;base64,%s' % (MIME.get(suffix, 'application/gzip'), base64.b64encode(raw).decode())
STRENGTH = dict(l.split(' = ') for l in (here / 'krita' / 'picture-strength.txt').read_text(encoding='utf-8').splitlines() if ' = ' in l and not l.startswith('#'))  # the pen pressure each preset's picture shows
PALETTES = {fn: cs.split() for fn, cs in (l.split(' = ') for l in (here / 'krita' / 'picture-palettes.txt').read_text(encoding='utf-8').splitlines() if ' = ' in l and not l.startswith('#'))}  # each preset's colours in its picture
NO_PICTURE_PALETTE = ['#ffffff', '#202020', '#1e88e5', '#e53935', '#fdd835', '#43a047']  # a family with no picture: white paper, black and the mixing colours
fams = [{'name': name, 'zoom': zoom, 'width': pic and struct.unpack('>I', (here / 'references' / 'krita' / pic).read_bytes()[16:20])[0], 'picture': pic and 'data:image/png;base64,' + base64.b64encode((here / 'references' / 'krita' / pic).read_bytes()).decode(),
         'presets': [{'id': fn[3:], 'file': fn, 'text': (here / 'krita' / 'presets' / (fn + '.txt')).read_text(encoding='utf-8'), 'row': pic and [x0 * zoom, (y0 + k * step) * zoom], 'strength': float(STRENGTH[fn]), 'palette': PALETTES.get(fn, NO_PICTURE_PALETTE),
                     'icon': 'data:image/webp;base64,' + base64.b64encode((here / 'krita' / 'icons' / (fn + '.webp')).read_bytes()).decode()} for k, fn in enumerate(files)]}
        for name, pic, zoom, files, (x0, y0), step in [(n, p, z, f, o or (0, 0), st) for n, p, z, f, o, st in FAMILIES]]
def named_assets(fams, folder):  # every tip and texture the presets name; folder(p) is where the preset's tips/ and patterns/ are
    assets = {}
    for fam in fams:
        for p in fam['presets']:
            patterns = re.findall(r'^Texture/Pattern/Name = (.+)$', p['text'], re.M)
            for name in re.findall(r'filename="([^"]+)"', p['text']) + patterns:
                f = folder(p) / ('patterns' if name in patterns else 'tips') / name
                if f.exists(): assets.setdefault(name, data_url(f))
    return assets
assets = named_assets(fams, lambda p: here / 'krita')
CAND = here / 'krita' / 'candidates'
cands = [{'name': tool, 'zoom': 1, 'width': None, 'picture': None,
          'presets': [{'id': name, 'file': name, 'pack': pack, 'dir': slug, 'text': (CAND / slug / 'presets' / (name + '.txt')).read_text(encoding='utf-8'), 'row': None, 'strength': 1.0, 'palette': NO_PICTURE_PALETTE,
                       'sizeFix': fix[0] if fix else 1, 'alike': fix[1] if len(fix) > 1 else [], 'full': fix[2] if len(fix) > 2 else 100, 'colour': fix[3] if len(fix) > 3 else 100,  # his colour rate per wet brush in % (owner 5 Dec, the wet-brushes page's COLOUR lines)
                        # its look-alikes, marked when it is tapped (tools/lookalikes.py); his full-bucket strength in % (his export)
                       'icon': 'data:image/webp;base64,' + base64.b64encode((CAND / slug / 'icons' / (name + '.webp')).read_bytes()).decode()} for slug, pack, name, *fix in presets]}
         for tool, presets in json.loads((CAND / 'list.json').read_text(encoding='utf-8'))]  # strength 1: a full bucket
cand_assets = {}  # packs reuse tip and texture names for different pictures: each pack's are named <folder>/<name>
for fam in cands:
    for p in fam['presets']:
        one = {'name': '', 'presets': [p]}; own = named_assets([one], lambda p: CAND / p['dir'])
        for name in own: p['text'] = p['text'].replace('filename="%s"' % name, 'filename="%s/%s"' % (p['dir'], name)).replace('Texture/Pattern/Name = %s\n' % name, 'Texture/Pattern/Name = %s/%s\n' % (p['dir'], name))
        cand_assets.update({p['dir'] + '/' + k: v for k, v in own.items()})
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
src = (here / 'src' / 'brushes.html').read_text(encoding='utf-8').replace('/*%BRUSH_CORE%*/', (here / 'src' / 'brush-core.js').read_text(encoding='utf-8')).replace("/*%MIXBOX_LUT%*/''", json.dumps(lut))
for page, families, page_assets, candidates in [('brushes.html', fams, assets, False), ('candidates.html', cands, cand_assets, True)]:
    list_id = hashlib.sha1((CAND / 'list.json').read_bytes()).hexdigest()[:8] if candidates else ''  # names the brush list an export of his choice refers to
    out = src.replace("/*%LIST_ID%*/''", json.dumps(list_id)).replace('/*%FAMILIES%*/[]', json.dumps(families)).replace('/*%ASSETS%*/{}', json.dumps(page_assets)).replace('/*%CANDIDATES%*/false', json.dumps(candidates))
    (here / page).write_text(out, encoding='utf-8')
    print('wrote', page, len(out), 'bytes')
