#!/usr/bin/env python3
"""One search over everything: the similar games (corpus/games/*.tsv) and the Three Bases card library, always both.

  python3 tools/search.py pull                         everything that pulls
  python3 tools/search.py push stun                    both in one thing
  python3 tools/search.py mark --side enemy            hero, enemy, trinket ...
  python3 tools/search.py heal --from 4 --on ally      usable from rank 4, on a friend (similar games only: cards have no ranks)
  python3 tools/search.py treasure --kind room         kinds: ability passive character effect item room town run
  python3 tools/search.py --kind town                  no word: all of a kind
  python3 tools/search.py --games                      what is in the lists, and what is missing
  --game iratus asks one game; --all shows every answer, not a few of each game
"""
import csv, glob, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LISTS = os.path.join(HERE, '..', 'corpus', 'games')
WORDS = {  # plain word: how the games say it
    'push': r'\bpush|knockback|knock back', 'pull': r'\bpull|\bdrags?\b', 'move': r'\bmoves?\b|forward|\bback \d|swap|dash|leap|shuffle|push|pull|knockback',
    'swap': r'swap|changes? places|switch', 'shuffle': r'shuffle|random rank|random position', 'stun': r'stun|loses (the|its) next|skip|freez|snow', 'burn': r'burn|fire|flame|overburn',
    'poison': r'poison|blight|shroom', 'bleed': r'bleed', 'mark': r'\bmark|combo|expose|curse|takes more|demonize|vulnerable', 'guard': r'guard|protects?|takes (the|its) hits', 'taunt': r'taunt|must hit|attacked more',
    'shield': r'shield|block|\bward|shell|barrier', 'heal': r'heal|restor|cure', 'strength': r'strength|stronger|harder|\+\d+%? (dmg|attack)|spice', 'weaken': r'weak|-\d+%? dmg|hits? .*less|frost', 'hide': r'stealth|hid(e|es|den)\b',
    'riposte': r'riposte|hits? back|teeth|thorns|counter-?attack', 'summon': r'summon|calls? |helper', 'revive': r'revive|brings? .*back|resurrect', 'eat': r'\beat|consume|devour|sacrifice', 'drain': r'drain|drinks? life|steals? (life|hp)|leech', 'steal': r'steal',
    'fear': r'stress|frighten|terrif|demorali|calm', 'everyone': r'\ball\b|everyone|barrage|1234', 'shoot': r'ranged|shot|shoot', 'charge': r'charge|leap|dash|lunge|runs? ', 'trap': r'\btrap', 'body': r'corpse|\bbod(y|ies)', 'again': r'twice|again|once more|extra action|frenzy',
}
LIBRARY = {'burn': 'burn', 'bleed': 'poison', 'shield': 'armor', 'riposte': 'thorns', 'hide': 'hide', 'shoot': None, 'body': None, 'trap': None, 'steal': None, 'taunt': 'guard', 'fear': None, 'charge': 'move', 'shuffle': 'move', 'swap': 'move'}

def rows():
    for f in sorted(glob.glob(os.path.join(LISTS, '*.tsv'))):
        lines = [l for l in open(f, encoding='utf-8') if not l.startswith('#')]
        for r in csv.DictReader(lines, delimiter='\t', quoting=csv.QUOTE_NONE): yield os.path.basename(f)[:-4], r

def main(args):
    opt = {}
    for k in ('kind', 'side', 'from', 'on', 'game'):
        if '--' + k in args: i = args.index('--' + k); opt[k] = args[i + 1]; del args[i:i + 2]
    every = '--all' in args; words = [a.lower() for a in args if not a.startswith('--')]
    if '--games' in args:
        for f in sorted(glob.glob(os.path.join(LISTS, '*.tsv'))):
            text = open(f, encoding='utf-8').read(); print(f"{os.path.basename(f)[:-4]}: {sum(1 for l in text.splitlines()[1:] if l[:1] != '#') - 1} things;", ' '.join(re.findall(r'# Missing: (.*)', text)) or 'nothing known to be missing')
        return
    if not words and 'kind' not in opt: sys.exit(__doc__)
    tests = [re.compile(WORDS.get(w, re.escape(w)), re.I) for w in words]
    found = {}
    for g, r in rows():
        if opt.get('game', g) != g or opt.get('kind', r['kind']) != r['kind'] or opt.get('side', r['side']) != r['side']: continue
        if 'from' in opt and opt['from'] not in r['from'] or 'on' in opt and opt['on'] not in r['on']: continue
        text = ' '.join((r['name'], r['on'], r['does']))
        if all(t.search(text) for t in tests): found.setdefault(g, []).append(r)
    print(f"SIMILAR GAMES: {sum(map(len, found.values()))} in {len(found)} games")
    for g, rs in found.items():
        print(f'[{g}, {len(rs)}]')
        step = 1 if every else max(1, len(rs) // 6)
        for r in rs[::step][:None if every else 6]:
            ranks = f" {r['from'] or '-'} > {r['on'] or '-'}" if r['from'] or r['on'] else ''
            print(f"  {r['who'] or r['side'] or r['kind']} / {r['name']}{ranks}: {r['does'][:200]}")
    if 'game' in opt or 'kind' in opt and opt['kind'] not in ('ability', 'item', 'passive'): return
    asked = [LIBRARY.get(w, w) for w in words]
    print('\nCARD LIBRARY' + (f" (no word there for: {', '.join(w for w, a in zip(words, asked) if not a)})" if not all(asked) else ''))
    asked = list(dict.fromkeys(a for a in asked if a))
    if asked: sys.stdout.flush(); subprocess.run([sys.executable, os.path.join(HERE, 'library.py'), 'cards'] + asked + (['--all'] if every else []))

if __name__ == '__main__': main(sys.argv[1:])
