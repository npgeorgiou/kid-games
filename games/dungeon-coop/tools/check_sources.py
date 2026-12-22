#!/usr/bin/env python3
"""Every ability and item in heroes.md, enemies.md and items.md names what it comes from, and what it names exists.

Under each line that starts with "- " (an ability or an item) stands a line like
  from: cards: Daemonic Lure (duelyst), Gnasher (duelyst); games: iratus: Hammerer / Ability 1, darkest_dungeon: Bounty Hunter / Come Hither
At least one card of the library and abilities or items of at least two rank games. Find them with tools/search.py.
Run by the commit check when one of the three files changes. No argument: checks the files here.
"""
import csv, glob, os, re, sqlite3, sys

GAME = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
FILES = ('heroes.md', 'enemies.md', 'items.md')

def known_things():
    out = set()
    for f in glob.glob(os.path.join(GAME, 'corpus', 'games', '*.tsv')):
        for r in csv.DictReader([l for l in open(f, encoding='utf-8') if l.strip() and l[0] != '#'], delimiter='\t', quoting=csv.QUOTE_NONE):
            out.add((os.path.basename(f)[:-4], (r['who'] if r['who'] != '-' else r['group'] if r['group'] != '-' else r['kind']).lower(), r['name'].lower()))
    return out

def known_cards():
    db = os.path.join(os.environ.get('THREE_BASES', os.path.join(GAME, '..', '..', '..', 'three-bases')), 'library', 'cards_db', 'cards.sqlite')
    if not os.path.exists(db): sys.exit('the card library is not here: run python3 tools/library.py proven once, it fetches it')
    return {(g, n.lower()) for g, n in sqlite3.connect(db).execute('select game, name from card')}

def problems(name, text, things, cards):
    out, lines = [], text.splitlines()
    for i, l in enumerate(lines):
        if not l.startswith('- '): continue
        what, src = f'{name} line {i + 1}, {l[2:50]}', lines[i + 1].strip() if i + 1 < len(lines) else ''
        m = re.match(r'from: cards: (.+?); games: (.+)$', src)
        if not m: out.append(f'{what}: no line "from: cards: ...; games: ..." under it'); continue
        for n, g in re.findall(r'\s*(.+?) \((\w+)\)(?:,|$)', m.group(1)) or [(m.group(1), '?')]:
            if (g, n.lower()) not in cards: out.append(f'{what}: no card "{n}" of {g} in the library')
        used = set()
        for part in re.split(r', (?=\w+: )', m.group(2)):
            p = re.match(r'(\w+): (.+?) / (.+)$', part)
            if not p or (p.group(1), p.group(2).lower(), p.group(3).strip().lower()) not in things: out.append(f'{what}: "{part}" is not in corpus/games')
            else: used.add(p.group(1))
        if len(used) < 2: out.append(f'{what}: names things of {len(used)} rank games; at least 2')
    return out

def check(texts):  # {file name: text}
    if not any(re.search(r'^- ', t, re.M) for t in texts.values()): return []
    things, cards = known_things(), known_cards()
    return [p for n, t in texts.items() for p in problems(n, t, things, cards)]

if __name__ == '__main__':
    bad = check({n: open(os.path.join(GAME, n), encoding='utf-8').read() for n in FILES if os.path.exists(os.path.join(GAME, n))})
    print('\n'.join(bad) if bad else 'PASS every ability and item names real sources'); sys.exit(bool(bad))
