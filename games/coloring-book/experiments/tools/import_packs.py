#!/usr/bin/env python3
"""Every brush of the brush packs onto the tools page (owner 1 Dec: import all brush sets, he chooses what to keep).

  python3 import_packs.py read <slug> <pack name> <kpp folder> <asset folder>...   reads every preset of a pack into krita/candidates/<slug>/ (tools/kpp.py)
  python3 import_packs.py sort                                                        sorts every preset in krita/candidates/ into the drawing tools: list.json

A preset goes to the first tool whose words are in its name (pack name for packs of one kind); the rest by engine. Erasers are left out (they paint
nothing on an empty paper), and so are presets whose tip their pack did not ship; engines our core does not run are left out and counted."""
import json, pathlib, re, subprocess, sys
here = pathlib.Path(__file__).resolve().parent.parent
CAND = here / 'krita' / 'candidates'
ENGINES = {'paintbrush', 'colorsmudge', 'spraybrush', 'hairybrush', 'roundmarker'}  # what src/brush-core.js runs
TOOLS = [  # tool, words in the preset's name (lower case); the first that matches wins
    ('Impasto', ['impasto', 'rgba', 'thick', 'memileo 360light', 'knife', 'palette knife', 'heavy']),
    ('Watercolour', ['water', 'wc', 'aquarel', 'wash', 'bleed', 'fringe', 'wet edge', 'gouache']),
    ('Acrylic', ['acryl', 'oil', 'bristle', 'wet', 'blend', 'smudge', 'mix', 'paint', 'flat', 'filbert', 'smear', 'dry brush', 'roller']),
    ('Crayon (oil pastel)', ['pastel', 'crayon', 'chalk', 'wax', 'conte', 'oil stick']),
    ('Pencil', ['pencil', 'graphite', 'sketch', 'charcoal', 'hb', '2b', '4b', 'lead', 'sk2', 'sk3', 'sk-']),
    ('Marker', ['marker', 'felt', 'highlight', 'copic', 'alcohol', 'frog']),
    ('Ink', ['ink', 'pen', 'liner', 'gpen', 'g-pen', 'sumi', 'nib', 'calligr', 'line', 'brush pen', 'bic', 'ballpoint', 'maru']),
    ('Spray', ['airbrush', 'spray', 'mist', 'cloud', 'dust', 'splat', 'splatter', 'speckle', 'noise']),
    ('Simple', ['basic', 'round', 'hard', 'soft', 'block', 'fill', 'default', 'circle']),
]
OTHER = 'Shapes, patterns, odd'
BY_ENGINE = {'colorsmudge': 'Acrylic', 'spraybrush': 'Spray', 'hairybrush': 'Ink', 'roundmarker': 'Simple'}

def read(slug, pack, kpp_dir, asset_dirs):
    out = CAND / slug / 'presets'; out.mkdir(parents=True, exist_ok=True)
    kpps = sorted(str(p) for p in pathlib.Path(kpp_dir).rglob('*.kpp'))
    for k in range(0, len(kpps), 50):  # kpp.py per batch: the command line stays short
        subprocess.run([sys.executable, str(here / 'tools' / 'kpp.py'), *kpps[k:k + 50], '--out', str(out), '--bundle', *asset_dirs], check=True, stdout=subprocess.DEVNULL)
    (CAND / slug / 'pack.txt').write_text(pack + '\n', encoding='utf-8')
    print(slug, len(kpps), 'presets')

def sort():
    tools, skipped, seen = {t: [] for t, _ in TOOLS + [(OTHER, [])]}, {}, set()
    left = {l.strip() for l in (CAND / 'left-out.txt').read_text(encoding='utf-8').splitlines() if l.strip() and not l.startswith('#')}  # brushes that do not paint here yet, with why
    for d in sorted(p for p in CAND.iterdir() if p.is_dir()):
        pack = (d / 'pack.txt').read_text(encoding='utf-8').strip() if (d / 'pack.txt').exists() else d.name.replace('-', ' ')
        for f in sorted((d / 'presets').glob('*.txt')):
            text, name = f.read_text(encoding='utf-8'), f.stem
            engine = (re.search(r'^engine = (.+)$', text, re.M) or [None, '?'])[1]
            if engine not in ENGINES: skipped[engine] = skipped.get(engine, 0) + 1; continue
            if re.search(r'^CompositeOp = erase$', text, re.M) or 'eraser' in name.lower(): skipped['eraser'] = skipped.get('eraser', 0) + 1; continue
            if any(not (d / 'tips' / t).exists() for t in re.findall(r'filename="([^"]+)"', text)): skipped['tip missing'] = skipped.get('tip missing', 0) + 1; continue  # its pack did not ship it
            if not (d / 'icons' / (name + '.webp')).exists(): skipped['no picture'] = skipped.get('no picture', 0) + 1; continue
            if name in left: skipped['left out, see left-out.txt'] = skipped.get('left out, see left-out.txt', 0) + 1; continue
            if name in seen: skipped['same name'] = skipped.get('same name', 0) + 1; continue  # the same Krita preset shipped in two packs
            seen.add(name)
            low = (name + ' ' + pack).lower()
            tool = next((t for t, words in TOOLS if any(re.search(r'(?<![a-z])' + re.escape(w), low) for w in words)), None) or BY_ENGINE.get(engine, OTHER)
            tools[tool].append([d.name, pack, name])
    order = ['Acrylic', 'Impasto', 'Watercolour', 'Crayon (oil pastel)', 'Pencil', 'Marker', 'Simple', 'Ink', 'Spray', OTHER]
    (CAND / 'list.json').write_text(json.dumps([[t, tools[t]] for t in order], ensure_ascii=False, indent=0), encoding='utf-8')
    print(' '.join('%s %d' % (t, len(tools[t])) for t in order), '| left out:', skipped)

if __name__ == '__main__':
    if sys.argv[1] == 'read': read(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:])
    else: sort()
