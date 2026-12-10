#!/usr/bin/env python3
"""Embed into psifides.html: the smalti faces cut from the owner's ruler photos (refs/tesserae/), El Greco's Krita brush core and
its 4B pencil, and the button icons from tools/icons. Run after changing any of these."""
import base64, io, json, pathlib, re, runpy, subprocess
from PIL import Image, ImageFilter, ImageStat, ImageOps
game = pathlib.Path(__file__).resolve().parents[1]; root = game.parents[1]; el = root / 'games' / 'el-greco'
html = (game / 'psifides.html').read_text(encoding='utf-8')

def between(name, body):
    global html
    a, b = f'/*{name}:BEGIN*/', f'/*{name}:END*/'
    i, j = html.index(a) + len(a), html.index(b)
    html = html[:i] + body + html[j:]

# boxes in the photos shrunk to 1000 x 1000: opaque faces first, then the see-through ones
OPAQUE = [('blue', 450, 24, 560, 90), ('blue', 614, 350, 740, 412), ('blue', 524, 414, 654, 476), ('blue', 264, 802, 394, 860),
          ('blue', 548, 630, 674, 690), ('blue', 740, 612, 864, 672), ('blue', 670, 422, 728, 540), ('blue', 500, 558, 610, 620),
          ('green', 274, 466, 394, 526), ('green', 528, 702, 630, 760), ('green', 790, 780, 908, 840), ('green', 6, 606, 118, 656)]
CLEAR = [('blue', 538, 480, 654, 554), ('green', 540, 776, 646, 836), ('green', 117, 192, 168, 283), ('green', 588, 364, 648, 494),
         ('green', 92, 294, 196, 346), ('blue', 44, 440, 180, 500)]
FW, FH = 220, 110
photos = {n: Image.open(game / 'refs' / 'tesserae' / f'smalti-{n}-ruler.webp').convert('L') for n in ('blue', 'green')}
faces, glints = Image.new('L', (FW, FH * len(OPAQUE + CLEAR))), Image.new('L', (FW, FH * len(OPAQUE + CLEAR)))
for i, (n, *box) in enumerate(OPAQUE + CLEAR):
    k = photos[n].width / 1000
    f = photos[n].crop([round(v * k) for v in box])
    if f.height > f.width: f = f.rotate(90, expand=True)
    f = f.resize((FW, FH), Image.LANCZOS)
    mean = ImageStat.Stat(f).mean[0]
    gain = 1.25 if i < len(OPAQUE) else .95
    f = f.point(lambda v: max(0, min(255, round(128 + (v - mean) * gain))))
    faces.paste(f, (0, i * FH))
    glints.paste(f.point(lambda v: max(0, min(255, (v - 162) * 4))), (0, i * FH))
def url(im):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=88, method=6); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
between('FACES', f"const FACES_URL='{url(faces)}',GLINTS_URL='{url(glints)}',OPAQUE_FACES={len(OPAQUE)},CLEAR_FACES={len(CLEAR)},FACE_W={FW},FACE_H={FH};")

kb = runpy.run_path(str(el / 'experiments' / 'build.py'))
subprocess.run(['git', '-C', str(root), 'checkout', '-q', '--', 'games/el-greco'], check=True)  # that script also writes its own pages
p = next(p for t in kb['cands'] for p in t['presets'] if p['id'] == 'c)_Pencil-3_Large_4B')
names = re.findall(r'filename="([^"]+)"', p['text']) + re.findall(r'^Texture/Pattern/Name = (.+)$', p['text'], re.M)
core = (el / 'experiments' / 'src' / 'brush-core.js').read_text(encoding='utf-8')
between('BRUSH', '\n' + core + '\nconst PENCIL=' + json.dumps({'text': p['text'], 'sizeFix': p['sizeFix'], 'full': p['full'],
        'assets': {n: kb['cand_assets'][n] for n in names if n in kb['cand_assets']}}) + ';\n')

AT = 'at-icons/addons/at-icons/control/'
ICONS = {'pen': AT + 'pencil.svg', 'ers': AT + 'eraser.svg', 'pg': AT + 'image.svg', 'fill': AT + 'magic_wand.svg', 'seam': AT + 'magic_wand.svg',
         'undo': AT + 'arrow_counterclockwise.svg', 'clear': AT + 'cross.svg', 'bin': AT + 'trash_can.svg',
         'send': AT + 'arrow_right_to_line.svg', 'hand': AT + 'archive.svg'}
for ident, f in ICONS.items():
    svg = (root / 'tools' / 'icons' / f).read_text().strip().replace('#8eef97', 'currentColor')
    svg = re.sub(r' (width|height)="16"', '', svg)
    tag = 'div' if ident == 'hand' else 'button'
    html, n = re.subn(rf'(<{tag}[^>]*id="{ident}"[^>]*>)(?:<!--[^>]*-->)?<svg.*?</svg>', lambda m: f'{m[1]}<!--tools/icons/{f}-->{svg}', html, flags=re.S)
    assert n == 1, ident
# the look button shows the look in use: long sticks or small squares
def icon(f):
    s = (root / 'tools' / 'icons' / f).read_text().strip().replace('#8eef97', 'currentColor')
    return f'<!--tools/icons/{f}-->' + re.sub(r' (width|height)="16"', '', s)
two = icon(AT + 'brick_wall.svg') + icon(AT + 'grid_coarse.svg').replace('<svg', '<svg style="display:none"', 1)
html, n = re.subn(r'(<button[^>]*id="look"[^>]*>).*?(</button>)', lambda m: m[1] + two + m[2], html, flags=re.S)
assert n == 1, 'look'
(game / 'psifides.html').write_text(html, encoding='utf-8')
print('embedded', len(html))
