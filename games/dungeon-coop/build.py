#!/usr/bin/env python3
"""Builds fryktories: src/index.html with everything it includes into one self-contained dungeon-coop.html.
  // @include <file>   a script of src/ or a shared tool goes in there
  /*DATA*/{}          heroes, enemies and items of tools/units.txt, with the icons of src/icons.txt
  /*ICONS*/{} /*FX*/{} /*WASM*/''   the icons that are used, the effect strips of art/fx, the fight (src/fight.wasm.txt)
python3 build.py data   prints only the data, for tools/campaign.js"""
import base64, hashlib, json, pathlib, re, struct, sys
here = pathlib.Path(__file__).resolve().parent; root = here.parent.parent; sys.path.insert(0, str(here / 'tools'))
import playtest, design
ICONS = root / 'tools/icons/game-icon-pack/no-padding'

def icons():
    return {a.strip(): b.split() for a, b in (l.split('|') for l in (here / 'src/icons.txt').read_text(encoding='utf-8').splitlines() if l.strip() and not l.startswith('#'))}

def data():
    pics = icons(); units, items = playtest.read((here / 'tools/units.txt').read_text(encoding='utf-8')); us = []
    for u in units:
        mine = pics.get(u.name, [])
        if u.side == 'hero' and len(mine) != len(u.abilities): sys.exit(f'src/icons.txt: {u.name} has {len(mine)} icons')
        us.append(dict(name=u.name, side=u.side, faction=u.faction, life=u.life, alert=u.alert, abilities=[dict(
            **{'from': playtest.mask(a['start'])}, name=a['name'], on=playtest.ON[a['on'][0]], reach=playtest.mask(a['on'][1]) if len(a['on']) > 1 else 15, all=int('all' in a['on']),
            effects=a['eff'], icon=mine[i] if mine else '') for i, a in enumerate(u.abilities)]))
    groups = {}; ids = [u.name for u in units]
    for f, names in re.findall(r'^group (\w+): (.+)$', (here / 'tools/units.txt').read_text(encoding='utf-8'), re.M): groups.setdefault(f, []).append([ids.index(n) for n in names.split(', ')])
    return dict(groups=groups, units=us, items=[dict(name=k, icon=pics[k][0], stats=v[0], hooks=v[1]) for k, v in items.items()])

def icon(name):
    s = (ICONS / (name + '.svg')).read_text(encoding='utf-8'); return re.sub(r' width="24" height="24"', '', s)

def wasm():
    want, code = (here / 'src/fight.wasm.txt').read_text().split()
    if want != hashlib.sha256((here / 'tools/fight.c').read_bytes()).hexdigest(): sys.exit('tools/fight.c changed: run python3 tools/make_wasm.py')
    return code

if __name__ == '__main__':
    try: design.check()   # nothing gets into the game around the design process (unit-design.md)
    except design.No as e: sys.exit(f'the game is not built: {e}')
    d = data()
    if sys.argv[1:] == ['data']: print(json.dumps(dict(data=d, wasm=wasm()), ensure_ascii=False)); sys.exit()
    src = (here / 'src/index.html').read_text(encoding='utf-8')
    src = re.sub(r'^ *// @include (\S+)$', lambda m: ((here / 'src' / m[1]).read_text(encoding='utf-8')).replace("'use strict';\n", '', 1), src, flags=re.M)
    used = {a['icon'] for u in d['units'] for a in u['abilities'] if a['icon']} | {i['icon'] for i in d['items']} | set(re.findall(r"icon\('([\w-]+/[\w-]+)'", src)) | set(re.findall(r"'(\d+-\w+/[\w-]+)'", src))
    fx = {}
    for p in sorted((here / 'art/fx').glob('*.png')):
        b = p.read_bytes(); w, h = struct.unpack('>II', b[16:24]); fx[p.stem] = ['data:image/png;base64,' + base64.b64encode(b).decode(), w // h]
    dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':'))
    for mark, x in (('/*DATA*/{}', dump(d)), ('/*ICONS*/{}', dump({k: icon(k) for k in sorted(used)})), ('/*FX*/{}', dump(fx)), ("/*WASM*/''", "'" + wasm() + "'")):
        if mark not in src: sys.exit('src/index.html has no ' + mark)
        src = src.replace(mark, x)
    (here / 'dungeon-coop.html').write_text(src, encoding='utf-8'); print('wrote dungeon-coop.html', len(src))
