#!/usr/bin/env python3
"""Every ability and item in heroes.md, enemies.md and items.md names what it comes from, and what it names exists.

Under each line that starts with "- " (an ability or an item) stands a line like
  from: three bases: Daemonic Lure (duelyst), Gnasher (duelyst); rank games: iratus: Hammerer / Ability 1, darkest_dungeon: Bounty Hunter / Come Hither
At least one thing of the Three Bases library (mostly cards, some units) and abilities or items of at least two rank games. Find them with tools/ask.py.
What one character takes from Three Bases (the lines under one heading) must really be played together: each with another of them in at least 3 real decks,
as the library's own question same_decks says. One without a partner is allowed only with a reason, at the end of the line: "; guess: <why it fits>". Items stand alone.
Run by the commit check when one of the three files changes. No argument: checks the files here.
"""
import collections, itertools, os, re, sqlite3, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lists

GAME = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
FILES = ('heroes.md', 'enemies.md', 'items.md')

def known_things():
    long = {v: k for k, v in lists.SHORT.items()}
    return {(long[g], (who if who != '-' else grp if grp != '-' else kind).lower(), name.lower()) for g, who, grp, kind, name in lists.db().execute('select game, who, grp, kind, name from thing')}

def known_cards():
    db = os.path.join(os.environ.get('THREE_BASES', os.path.join(GAME, '..', '..', '..', 'three-bases')), 'library', 'cards_db', 'cards.sqlite')
    if not os.path.exists(db): sys.exit('the Three Bases library is not here: run python3 tools/library.py proven once, it fetches it')
    return {(g, n.lower()) for g, n in sqlite3.connect(db).execute('select game, name from card')}

def problems(name, text, things, cards):
    out, lines = [], text.splitlines()
    for i, l in enumerate(lines):
        if not l.startswith('- '): continue
        what, src = f'{name} line {i + 1}, {l[2:50]}', lines[i + 1].strip() if i + 1 < len(lines) else ''
        m = re.match(r'from: three bases: (.+?); rank games: (.+?)(?:; guess: (.+))?$', src)
        if not m: out.append(f'{what}: no line "from: three bases: ...; rank games: ..." under it'); continue
        for n, g in re.findall(r'\s*(.+?) \((\w+)\)(?:,|$)', m.group(1)) or [(m.group(1), '?')]:
            if (g, n.lower()) not in cards: out.append(f'{what}: no "{n}" of {g} in the Three Bases library')
        used = set()
        for part in re.split(r', (?=\w+: )', m.group(2)):
            p = re.match(r'(\w+): (.+?) / (.+)$', part)
            if not p or (p.group(1), p.group(2).lower(), p.group(3).strip().lower()) not in things: out.append(f'{what}: "{part}" is not in corpus/games')
            else: used.add(p.group(1))
        if len(used) < 2: out.append(f'{what}: names things of {len(used)} rank games; at least 2')
    return out

def lonely(name, text):  # cards that no other card of the same character is played with
    who, cards = '', collections.defaultdict(dict)
    for l in text.splitlines():
        if l.startswith('#'): who = l.strip('# ')
        m = re.match(r'\s*from: three bases: (.+?); rank games: .+?(; guess: .+)?$', l)
        if m:
            for n, g in re.findall(r'\s*(.+?) \((\w+)\)(?:,|$)', m.group(1)): cards[who][n, g] = bool(m.group(2)) or cards[who].get((n, g), False)
    out = []
    for who, cs in cards.items():
        if len(cs) < 2: continue
        for g in {g for _, g in cs}:
            mine = [n for n, x in cs if x == g]; ok = set()
            for a, b in itertools.combinations(mine, 2):
                m = re.search(r'all 2 in (\d+) decks', subprocess.run([sys.executable, os.path.join(lists.HERE, 'library.py'), 'same_decks', a, b, '--game', g], capture_output=True, text=True).stdout)
                if m and int(m.group(1)) >= 3: ok |= {a, b}
            out += [f'{name}, {who}: "{n}" ({g}) is in no 3 decks with anything else this character takes from Three Bases; choose with ask.py threes or around, or end the line with "; guess: <why>"' for n in mine if n not in ok and not cs[n, g]]
    return out

def check(texts):  # {file name: text}
    if not any(re.search(r'^- ', t, re.M) for t in texts.values()): return []
    things, cards = known_things(), known_cards()
    bad = [p for n, t in texts.items() for p in problems(n, t, things, cards)]
    return bad or [p for n, t in texts.items() if n != 'items.md' for p in lonely(n, t)]

if __name__ == '__main__':
    bad = check({n: open(os.path.join(GAME, n), encoding='utf-8').read() for n in FILES if os.path.exists(os.path.join(GAME, n))})
    print('\n'.join(bad) if bad else 'PASS every ability and item names real sources'); sys.exit(bool(bad))
