#!/usr/bin/env python3
"""One search over everything: the rank games (corpus/games/*.tsv, form in corpus/games/FORMAT.md) and the Three Bases card library, always both.

  python3 tools/search.py pull                         everything that pulls
  python3 tools/search.py push stun                    both in one thing
  python3 tools/search.py mark --side enemy            player or enemy
  python3 tools/search.py heal --from 4 --on ally      works from rank 4, on a friend; --on enemy:1, --on self, --on rank
  python3 tools/search.py treasure --kind room         character ability passive effect item room town run
  python3 tools/search.py --kind town --game iratus    no word: all of a kind
  python3 tools/search.py --who "Bounty Hunter"        one character, everything it has
  python3 tools/search.py --tags                       the words that find things by meaning
  python3 tools/search.py --games                      how full each list is
  --all shows every answer, not a few of each game; --full adds numbers and source
A word that is a tag finds what has the tag; plain words (push, steal ...) and any other word are looked for in the text."""
import collections, csv, glob, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); LISTS = os.path.join(HERE, '..', 'corpus', 'games')
TAGGED = {  # plain word: the tags it stands for, any of them
    'poison': 'blight', 'move': 'push pull swap shuffle move_ally step_forward step_back', 'step': 'step_forward step_back', 'charge': 'step_forward', 'retreat': 'step_back', 'hurt': 'hurt_condition', 'shield': 'block armour',
    'strength': 'strengthen', 'grow': 'strengthen', 'weak': 'weaken', 'everyone': 'many', 'freeze': 'frost stun', 'root': 'hold', 'combo': 'uses_mark', 'again': 'extra_action', 'helper': 'summon', 'eat': 'eat_ally', 'survive': 'survive', 'faster': 'sooner', 'slower': 'later', 'ground': 'rank_effect', 'defence': 'block armour dodge',
}
LIBRARY = {'disease': 'weaken', 'control': 'steal', 'flee': 'move', 'blight': 'poison', 'bleed': 'poison', 'block': 'armor', 'armour': 'armor', 'shield': 'armor', 'riposte': 'thorns', 'charge': 'move', 'retreat': 'move', 'shuffle': 'move', 'swap': 'move', 'step_forward': 'move', 'step_back': 'move', 'move_ally': 'move', 'hold': 'root',
           'strengthen': 'grow', 'summon': 'helper', 'taunt': 'guard', 'eat_ally': 'eat', 'many': 'everyone', 'extra_action': 'again', 'rank_effect': 'ground', 'frost': 'freeze', 'uses_mark': 'mark'}  # a tag: the library's word

def known_tags():
    return [t for l in open(os.path.join(LISTS, 'FORMAT.md'), encoding='utf-8').read().split('## Tags')[1].splitlines() if re.match(r'\| [a-z]', l) for t in l.split('|')[1].split()]

def rows():
    for f in sorted(glob.glob(os.path.join(LISTS, '*.tsv'))):
        for r in csv.DictReader([l for l in open(f, encoding='utf-8') if l.strip() and l[0] != '#'], delimiter='\t', quoting=csv.QUOTE_NONE): yield os.path.basename(f)[:-4], r

def fits(word, r, tags):
    mine = set(r['tags'].split())
    if word in tags or word in TAGGED: return bool(mine & set(TAGGED.get(word, word).split()))
    return re.search(re.escape(word), ' '.join((r['name'], r['who'], r['group'], r['does'])), re.I) is not None

def main(args):
    opt = {}
    for k in ('kind', 'side', 'from', 'on', 'game', 'who'):
        if '--' + k in args: i = args.index('--' + k); opt[k] = args[i + 1]; del args[i:i + 2]
    every, full = '--all' in args, '--full' in args; words = [a.lower() for a in args if not a.startswith('--')]
    if '--tags' in args: print(open(os.path.join(LISTS, 'FORMAT.md'), encoding='utf-8').read().split('## Tags')[1].strip()); return
    if '--games' in args: subprocess.run([sys.executable, os.path.join(HERE, 'check_lists.py')]); return
    if not words and not opt: sys.exit(__doc__)
    tags, found = set(known_tags()), collections.OrderedDict()
    for g, r in rows():
        if opt.get('game', g) != g or opt.get('kind', r['kind']) != r['kind'] or opt.get('side', r['side']) != r['side']: continue
        if 'who' in opt and opt['who'].lower() not in (r['who'].lower(), r['name'].lower() if r['kind'] == 'character' else ''): continue
        if 'from' in opt and opt['from'] not in r['from']: continue
        if 'on' in opt:
            side, _, rank = opt['on'].partition(':')
            if not any(p.split(':')[0] in (side, 'anyone' if side != 'self' else side) and rank in p.partition(':')[2] for p in r['on'].split('+')): continue
        if all(fits(w, r, tags) for w in words): found.setdefault(g, []).append(r)
    print(f"RANK GAMES: {sum(map(len, found.values()))} in {len(found)} games")
    for g, rs in found.items():
        print(f'[{g}, {len(rs)}]')
        show = rs if every or 'who' in opt else rs[::max(1, len(rs) // 6)][:6]
        for r in show:
            ranks = f" ({r['from']} > {r['on']}{', all' if r['targets'] == 'all' else ''})" if r['kind'] == 'ability' else ''
            if r['group'] == 'camp': ranks = ' (at camp)'
            who = r['who'] if r['who'] != '-' else r['group'] if r['group'] != '-' else r['kind']
            print(f"  {who} / {r['name']}{ranks}: {r['does']}" + (f"  | {r['numbers']} | {r['source']}" if full else ''))
    if 'game' in opt or 'who' in opt or not words or opt.get('kind', 'ability') not in ('ability', 'item', 'passive', 'effect'): return
    asked = list(dict.fromkeys(LIBRARY.get(w, w) for w in words)); print('\nCARD LIBRARY, ' + ' '.join(asked)); sys.stdout.flush()
    subprocess.run([sys.executable, os.path.join(HERE, 'library.py'), 'cards'] + asked + (['--all'] if every else []))

if __name__ == '__main__': main(sys.argv[1:])
