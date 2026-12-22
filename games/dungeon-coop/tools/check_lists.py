#!/usr/bin/env python3
"""Checks the game lists against corpus/games/FORMAT.md and says how full each one is.
  python3 tools/check_lists.py [file.tsv ...]     no file: all of corpus/games. --short: only totals and faults"""
import collections, glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); FOLDER = os.path.normpath(os.path.join(HERE, '..', 'corpus', 'games'))
COLUMNS = 'kind side group who name from on targets does numbers tags source'.split()
KINDS = 'character ability passive effect item room town run'.split()
TAGS = {t for l in open(os.path.join(FOLDER, 'FORMAT.md'), encoding='utf-8').read().split('## Tags')[1].splitlines() if re.match(r'\| [a-z]', l) for t in l.split('|')[1].split()}
ON = r'(self|(enemy|ally|anyone|rank):(\?|[1-4]+))'

def faults(path):
    out, rows, seen = [], [], set()
    lines = open(path, encoding='utf-8').read().split('\n')
    head = [l for l in lines if l.startswith('#')]
    for need in ('# source: ', '# have: '):
        if not any(l.startswith(need) for l in head): out.append(f'no line "{need.strip()}" at the top')
    body = [(i + 1, l) for i, l in enumerate(lines) if l and not l.startswith('#')]
    if not body or body[0][1] != '\t'.join(COLUMNS): return out + ['the first line without # must be the header: ' + ' '.join(COLUMNS)], rows
    for i, l in body[1:]:
        cells = l.split('\t')
        if len(cells) != 12: out.append(f'line {i}: {len(cells)} cells, not 12'); continue
        r = dict(zip(COLUMNS, cells)); rows.append(r); bad = lambda t: out.append(f'line {i} ({r["who"]} / {r["name"]}): {t}')
        for c in COLUMNS:
            if not r[c].strip() or r[c] != r[c].strip(): bad(f'{c} is empty or has spaces around it')
        if r['kind'] not in KINDS: bad(f'kind {r["kind"]}')
        if r['side'] not in ('player', 'enemy', 'any'): bad(f'side {r["side"]}')
        if not re.fullmatch(r'-|\?|[1-4]+', r['from']) or r['from'] != ''.join(sorted(set(r['from']))): bad(f'from {r["from"]}')
        if not re.fullmatch(rf'-|\?|{ON}(\+{ON})*', r['on']): bad(f'on {r["on"]}')
        if r['targets'] not in ('one', 'all', '2', '3', '4', 'random', '-', '?'): bad(f'targets {r["targets"]}')
        if len(r['does'].split()) > 45: bad(f'does has {len(r["does"].split())} words')
        if re.search(r'\{\{|\[\[|<br|&nbsp;|\]\]', l): bad('web page code left in')
        tags = [] if r['tags'] == '-' else r['tags'].split()
        if tags and r['does'] == '?': bad('tags for a thing nobody knows')
        if set(tags) - TAGS: bad(f'unknown tags {" ".join(sorted(set(tags) - TAGS))}')
        if not tags and r['kind'] in ('ability', 'passive', 'effect', 'item') and r['does'] != '?': bad('no tag')
        if r['kind'] == 'ability' and r['who'] == '-': bad('an ability without its character')
        key = (r['kind'], r['who'].lower(), r['name'].lower(), r['does'].lower())
        if key in seen: bad('twice')
        seen.add(key)
    people = {(r['side'], r['who'].lower() if r['who'] != '-' else r['name'].lower()) for r in rows if r['kind'] == 'character'} | {(r['side'], r['name'].lower()) for r in rows if r['kind'] == 'character'}
    acting = {(r['side'], r['who'].lower()) for r in rows if r['kind'] == 'ability'}
    for s, w in sorted(acting - people): out.append(f'{w} ({s}) has abilities but no character row')
    idle = sorted(r['name'] for r in rows if r['kind'] == 'character' and (r['side'], r['name'].lower()) not in acting)
    if idle: out.append(f'{len(idle)} characters without any ability: ' + ', '.join(idle[:12]))
    return out, rows

if __name__ == '__main__':
    short = '--short' in sys.argv; files = [a for a in sys.argv[1:] if a[0] != '-'] or sorted(glob.glob(os.path.join(FOLDER, '*.tsv'))); wrong = 0
    for f in files:
        out, rows = faults(f); wrong += len(out)
        n = collections.Counter(r['kind'] for r in rows); ab = [r for r in rows if r['kind'] == 'ability']
        unknown = sum(r['from'] == '?' or '?' in r['on'] for r in ab)
        print(f'{os.path.basename(f)}: {len(rows)} things: ' + ', '.join(f'{n[k]} {k}' for k in KINDS if n[k]) + f'; ranks unknown for {unknown} of {len(ab)} abilities; "does" unknown for {sum(r["does"] == "?" for r in rows)}')
        if not short: print(''.join('  ' + l[2:] + '\n' for l in open(f, encoding='utf-8') if l.startswith(('# have', '# missing')) for l in [l.rstrip()]), end='')
        for o in out[:15 if short else 60]: print('  FAULT', o)
        if len(out) > (15 if short else 60): print(f'  ... {len(out)} faults in all')
    print('PASS' if not wrong else f'FAIL {wrong} faults'); sys.exit(bool(wrong))
