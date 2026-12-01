"""Krita preset (.kpp) reader: a .kpp is a PNG whose 'preset' text chunk holds the brush settings as XML.

  python3 kpp.py <preset.kpp>... --out <dir>
writes <dir>/<name>.txt (one setting per line: name = value, sensor curves on one line)
and copies every brush tip / pattern the preset names from the bundle folder (--bundle) into <dir>/../tips, ../patterns,
and the preset's own picture (the .kpp image: Krita's picture of its stroke) into <dir>/../icons/<name>.webp, 96 pixels wide.
"""
import argparse, base64, os, re, shutil, html
from PIL import Image, PngImagePlugin
PngImagePlugin.MAX_TEXT_CHUNK = PngImagePlugin.MAX_TEXT_MEMORY = 1 << 30  # Memileo presets carry their tips inside: tens of MB of text

def settings(path):
    xml = Image.open(path).info['preset']
    engine = re.search(r'paintopid="([^"]+)"', xml).group(1)
    rows = []
    for name, val in re.findall(r'<param[^>]*name="([^"]+)"[^>]*>(.*?)</param>', xml, re.S):
        val = re.sub(r'^<!\[CDATA\[(.*)\]\]>$', r'\1', val.strip(), flags=re.S)
        val = re.sub(r'\s+', ' ', html.unescape(val)).strip()
        rows.append((name, val))
    return engine, rows

def save_embedded_pattern(rows, folder):
    """Krita embeds the texture pattern in the preset as base64 of the PNG (base64 of that since Krita 4): write the PNG under its own name."""
    d = dict(rows)
    data, name = d.get('Texture/Pattern/Pattern'), d.get('Texture/Pattern/Name')
    if not data or not name: return None
    name = re.split(r'[/:]', name)[-1]  # newer presets name it by its place in the bundle (bundle://...:patterns/<file>)
    os.makedirs(folder, exist_ok=True)
    raw = base64.b64decode(data + '=' * (-len(data) % 4))
    if not raw.startswith(b'\x89PNG'): raw = base64.b64decode(raw)  # Krita 4 and later wrap it twice, Krita 2 and 3 once
    with open(os.path.join(folder, name), 'wb') as f: f.write(raw)
    return name

def named_files(rows):
    files = set()
    for _, v in rows:
        files.update(re.findall(r'filename="([^"]+)"', v))
    for n, v in rows:
        if n.endswith('PatternFileName') and v: files.add(v)
    return files

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('kpp', nargs='+'); ap.add_argument('--out', required=True); ap.add_argument('--bundle', required=True, nargs='+')  # bundle folders, searched in order (the RGBA bundle's tips are in Krita 4's)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    missing = set()
    for p in a.kpp:
        engine, rows = settings(p)
        name = os.path.basename(p)[:-4]
        embedded = save_embedded_pattern(rows, os.path.join(a.out, '..', 'patterns'))
        icons = os.path.join(a.out, '..', 'icons'); os.makedirs(icons, exist_ok=True)
        Image.open(p).convert('RGB').resize((96, 96), Image.LANCZOS).save(os.path.join(icons, name + '.webp'), quality=82)
        with open(os.path.join(a.out, name + '.txt'), 'w') as f:
            f.write('engine = %s\n' % engine)
            f.writelines('%s = %s\n' % (n, '<embedded: patterns/%s>' % embedded if n == 'Texture/Pattern/Pattern' else embedded if n == 'Texture/Pattern/Name' and embedded else v) for n, v in rows)
        for fn in named_files(rows):
            base = os.path.basename(fn)
            if embedded and base in (embedded, embedded + '.pat'): continue
            for sub, bundle in [(sub, b) for b in a.bundle for sub in ('brushes', 'patterns')]:
                src = os.path.join(bundle, sub, base)
                if os.path.exists(src):
                    dst = os.path.join(a.out, '..', 'tips' if sub == 'brushes' else 'patterns')
                    os.makedirs(dst, exist_ok=True); shutil.copy(src, dst); break
            else: missing.add(base)
    print('presets', len(a.kpp), 'missing files', sorted(missing))
