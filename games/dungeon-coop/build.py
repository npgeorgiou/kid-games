#!/usr/bin/env python3
"""Builds fryktories: src/index.html with everything it includes into one self-contained dungeon-coop.html.
  // @include <file>   a script of src/ or a shared tool goes in there
  /*DATA*/{}          heroes, enemies and items of tools/units.txt, with the Greek names of src/names.txt
  /*ICONS*/{} /*FX*/{} /*WASM*/''   the icons that are used, the effect strips of art/fx, the fight (src/fight.wasm.txt)
python3 build.py data   prints only the data, for tools/campaign.js"""
import base64, hashlib, json, pathlib, re, struct, sys
here = pathlib.Path(__file__).resolve().parent; root = here.parent.parent; sys.path.insert(0, str(here / 'tools'))
import playtest
ICONS = root / 'tools/icons/game-icon-pack/no-padding'

def names():
    out = {}
    for l in (here / 'src/names.txt').read_text(encoding='utf-8').splitlines():
        if not l.strip() or l.startswith('#'): continue
        p = [x.strip() for x in l.split('|')]; out[p[0]] = (p[1], [x.strip() for x in p[2].split(',')] if p[2] else [], p[3].split() if len(p) > 3 else [])
    return out

def data():
    n = names(); units, items = playtest.read((here / 'tools/units.txt').read_text(encoding='utf-8')); us = []
    for u in units:
        greek, abilities, icons = n[u.name]
        if len(abilities) != len(u.abilities): sys.exit(f'src/names.txt: {u.name} has {len(u.abilities)} abilities')
        us.append(dict(name=u.name, side=u.side, faction=u.faction, greek=greek, life=u.life, alert=u.alert, abilities=[dict(
            **{'from': playtest.mask(a['start'])}, on=playtest.ON[a['on'][0]], reach=playtest.mask(a['on'][1]) if len(a['on']) > 1 else 15, all=int('all' in a['on']),
            effects=a['eff'], greek=abilities[i], icon=icons[i] if icons else '') for i, a in enumerate(u.abilities)]))
    return dict(units=us, items=[dict(name=k, greek=n[k][0], icon=n[k][2][0], stats=v[0], hooks=v[1]) for k, v in items.items()])

def icon(name):
    s = (ICONS / (name + '.svg')).read_text(encoding='utf-8'); return re.sub(r' width="24" height="24"', '', s)

def wasm():
    want, code = (here / 'src/fight.wasm.txt').read_text().split()
    if want != hashlib.sha256((here / 'tools/fight.c').read_bytes()).hexdigest(): sys.exit('tools/fight.c changed: run python3 tools/make_wasm.py')
    return code

if __name__ == '__main__':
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
