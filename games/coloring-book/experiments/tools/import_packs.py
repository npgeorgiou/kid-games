#!/usr/bin/env python3
"""Every brush of the brush packs onto the tools page (owner 1 Dec: import all brush sets, he chooses what to keep).

  python3 import_packs.py read <slug> <pack name> <kpp folder> <asset folder>...   reads every preset of a pack into krita/candidates/<slug>/ (tools/kpp.py)
  python3 import_packs.py sort                                                        sorts every preset in krita/candidates/ into the drawing tools: list.json

A preset goes to the tool it was moved to by hand (moved.txt), else the first tool whose words are in its name (pack name for packs of one kind); the rest by engine. Erasers are left out (they paint
nothing on an empty paper), and so are presets whose tip their pack did not ship; engines our core does not run are left out and counted."""
import json, pathlib, re, subprocess, sys
here = pathlib.Path(__file__).resolve().parent.parent
CAND = here / 'krita' / 'candidates'
ENGINES = {'paintbrush', 'colorsmudge', 'spraybrush', 'hairybrush', 'roundmarker'}  # what src/brush-core.js runs
TOOLS = [  # tool, words in the preset's name or its pack's (lower case, at a word start); the first that matches wins (owner 1 Dec: stamps their own tool, basic split up, every tool only what belongs)
    ('Impasto', ['impasto', 'rgba', 'thick', 'memileo 360light', 'knife', 'heavy']),
    ('Stamps', ['stamp', 'leaf', 'leaves', 'foliage', 'grass', 'tree', 'flower', 'floral', 'vegetal', 'herb', 'sparkle', 'glitter', 'bokeh', 'heart', 'star',
                'chain', 'bubble', 'snow', 'mountain', 'pebble', 'confetti', 'petal', 'butterfl', 'bird', 'fish', 'shoujo', 'floor']),
    ('Screentone', ['screentone', 'halftone']),
    ('Textures', ['texture', 'textur', 'rock', 'skin', 'pores', 'reptil', 'wood', 'fabric', 'crackle', 'spine', 'hair', 'fur', 'scale', 'grunge', 'stone',
                  'pattern', 'cells', 'impression', 'pointill', 'crevace', 'shadow', 'fingerprint']),
    ('Watercolour', ['water', 'wc', 'aquarel', 'wash', 'bleed', 'fringe', 'wet edge', 'gouache', 'pesi', 'jshinn']),
    ('Crayon (oil pastel) and chalk', ['pastel', 'crayon', 'chalk', 'wax', 'conte', 'oil stick']),
    ('Pencil and charcoal', ['pencil', 'graphite', 'sketch', 'charcoal', 'hb', '2b', '4b', '6b', 'lead', 'sk2', 'sk3', 'sk-', 'drawing']),
    ('Marker', ['marker', 'felt', 'highlight', 'copic', 'alcohol', 'frog']),
    ('Ink', ['ink', 'pen', 'liner', 'gpen', 'g-pen', 'sumi', 'nib', 'calligr', 'lineart', 'line', 'brush pen', 'bic', 'ballpoint', 'maru', 'contour']),
    ('Airbrush and spray', ['airbrush', 'spray', 'mist', 'cloud', 'dust', 'splat', 'splatter', 'spatter', 'speckle', 'noise', 'smoke', 'splash', 'drip']),
    ('Acrylic', ['acryl', 'oil', 'bristle', 'paint', 'flat', 'filbert', 'rake', 'blend', 'smudge', 'smear', 'mix', 'wet', 'dry', 'roller', 'rigger', 'glaze',
                 'brush', 'frottis', 'sponge', 'scumble', 'canvas']),
    ('Basic', ['basic', 'round', 'hard', 'soft', 'block', 'circle', 'fill', 'default', 'quick', 'layout', 'oval', 'square', 'shape']),
]
OTHER = 'Effects'  # rainbows, glimmer, sparkle light: what no other tool is
BY_ENGINE = {'colorsmudge': 'Acrylic', 'spraybrush': 'Airbrush and spray', 'hairybrush': 'Ink', 'roundmarker': 'Basic'}
PIXEL = ['pixel', 'dither']  # pixel-art brushes: out (owner 1 Dec), screentones stay
NOT_PAINT = ['adjust', 'dodge', 'burn', 'lighten', 'multiply', 'overlay', 'hsy', 'color adjust', 'fx_color', 'glow']  # tools that change colours already there: not paint
PACK_TOOL = {'memileo impasto': 'Impasto', 'memileo-impasto': 'Impasto', 'pesi': 'Watercolour', 'jshinn': 'Watercolour', 'ultimate pastels': 'Crayon (oil pastel) and chalk'}  # packs of one kind: their brushes are that, whatever they are called
PREFIX_TOOL = {  # packs that name their kinds by a prefix (Rakurri's 'rch) ', ABluSkittles' 'A - '): what each prefix is
    'rch)': 'Crayon (oil pastel) and chalk', 'rcr)': 'Crayon (oil pastel) and chalk', 'rpe)': 'Pencil and charcoal', 'rpc)': 'Pencil and charcoal', 'rwa)': 'Watercolour',
    'rin)': 'Ink', 'rfr)': 'Textures', 'rst)': 'Textures', 'rbt)': 'Textures', 'rfo)': 'Stamps', 'rbr)': 'Acrylic', 'rsm)': 'Acrylic', 'rsc)': 'Acrylic', 'rbl)': 'Acrylic',
    'rai)': 'Airbrush and spray', 'rsp)': 'Airbrush and spray', 'rdi)': 'Basic', 'rsx)': 'Effects', 'rbw)': 'Effects', 'rgu)': None,  # rgu: drawing guides (thirds, Fibonacci), not paint
    'a - ': 'Acrylic', 'b - ': 'Acrylic', 'c - ': 'Acrylic', 'd - ': 'Acrylic', 'f - ': 'Acrylic', 'g - ': 'Stamps', 'theflow_concept_draw': 'Pencil and charcoal',
    'theflow_': 'Acrylic', 'wojtryb6_': 'Acrylic'}
PACK_FALLBACK = {'inkksuna floral': 'Stamps', 'inkksuna': 'Effects'}  # packs whose own name says nothing of their brushes (InkkSUNA is a name, not ink)
COLOUR_STAMP = re.compile(r'<Brush[^>]*(ColorAsMask="0"|brushApplication="1")')  # a picture tip laid with its own colours

def read(slug, pack, kpp_dir, asset_dirs):
    out = CAND / slug / 'presets'; out.mkdir(parents=True, exist_ok=True)
    kpps = sorted(str(p) for p in pathlib.Path(kpp_dir).rglob('*.kpp'))
    for k in range(0, len(kpps), 50):  # kpp.py per batch: the command line stays short
        subprocess.run([sys.executable, str(here / 'tools' / 'kpp.py'), *kpps[k:k + 50], '--out', str(out), '--bundle', *asset_dirs], check=True, stdout=subprocess.DEVNULL)
    (CAND / slug / 'pack.txt').write_text(pack + '\n', encoding='utf-8')
    print(slug, len(kpps), 'presets')

SKIPS = {'pixel art', 'changes colours, not paint', 'not paint (guides)'}  # what tool_of gives for a preset that is no paint
def tool_of(name, pack, text, engine):  # the drawing tool a preset goes to, or why it is left out (one of SKIPS)
    low = (name + ' ' + pack).lower()
    if any(w in name.lower() for w in PIXEL): return 'pixel art'
    if any(re.search(r'(?<![a-z])' + re.escape(w), name.lower()) for w in NOT_PAINT): return 'changes colours, not paint'
    hit = lambda words, text: any(re.search(r'(?<![a-z])' + re.escape(w), text) for w in words)
    pre = next((k for k in PREFIX_TOOL if name.lower().startswith(k)), None)
    if pre and PREFIX_TOOL[pre] is None: return 'not paint (guides)'
    tool = next((t for k, t in PACK_TOOL.items() if k in pack.lower()), None) or (PREFIX_TOOL[pre] if pre else None) or next((t for t, words in TOOLS if hit(words, name.lower())), None)  # a pack of one kind, then the preset's own name, its pack's name only if that says nothing
    if not tool and COLOUR_STAMP.search(text) and engine == 'paintbrush': tool = 'Stamps'
    tool = tool or next((t for k, t in PACK_FALLBACK.items() if pack.lower().startswith(k)), None) or next((t for t, words in TOOLS if hit(words, pack.lower())), None) or BY_ENGINE.get(engine, OTHER)
    return tool

def sort():
    tools, skipped, seen = {t: [] for t, _ in TOOLS + [(OTHER, [])]}, {}, set()
    moved = dict(reversed(l.split(' | ', 1)) for l in (CAND / 'moved.txt').read_text(encoding='utf-8').splitlines() if ' | ' in l and not l.startswith('#'))  # brush -> the tool he moved it to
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
            if name.strip() in left: skipped['left out, see left-out.txt'] = skipped.get('left out, see left-out.txt', 0) + 1; continue
            if name in seen: skipped['same name'] = skipped.get('same name', 0) + 1; continue  # the same Krita preset shipped in two packs
            seen.add(name)
            tool = tool_of(name, pack, text, engine)
            if tool in SKIPS: skipped[tool] = skipped.get(tool, 0) + 1; continue
            tools[moved.get(name, tool)].append([d.name, pack, name])
    order = ['Acrylic', 'Wet paint', 'Dry brush', 'Blenders and smudge', 'Palette knife', 'Impasto', 'Watercolour', 'Crayon (oil pastel) and chalk', 'Pencil and charcoal', 'Marker', 'Ink', 'Airbrush and spray', 'Basic', 'Stamps', 'Textures', 'Shapes and patterns', 'Screentone', OTHER]
    (CAND / 'list.json').write_text(json.dumps([[t, tools[t]] for t in order], ensure_ascii=False, indent=0), encoding='utf-8')
    print(' '.join('%s %d' % (t, len(tools[t])) for t in order), '| left out:', skipped)

if __name__ == '__main__':
    if sys.argv[1] == 'read': read(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:])
    else: sort()
