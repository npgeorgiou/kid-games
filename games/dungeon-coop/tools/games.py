#!/usr/bin/env python3
"""Questions about how the rank games are built, over corpus/games/*.tsv. For single things use search.py. When to ask what: corpus/asking-the-games.md

  python3 tools/games.py faction Collision       everything for one of our 12 factions: characters, sets, enemy groups, items, and the card library
  python3 tools/games.py kits push stun          characters that have all of these, spread over different abilities, with all they can do
  python3 tools/games.py together mark           what characters that mark also do, more often than others; with examples
  python3 tools/games.py groups summon           enemy groups in which this is common, and what else they do
  python3 tools/games.py group iratus "Dwarves"  one enemy group, every member and ability   (group darkest_dungeon   lists the names)
  python3 tools/games.py feeds mark uses_mark    in one enemy group or game: who does the first, who profits by the second
  python3 tools/games.py counts                  where abilities work from, whom they reach, how many move or stun, game by game
  --side player|enemy   --all"""
import collections, itertools, os, signal, subprocess, sys
import search

SMALL = {'hit', 'strong_hit', 'many', 'luck', 'cost', 'cooldown', 'limited_uses', 'travel', 'light', 'loot', 'resist'}  # too common to say anything about a character
def real(r): return r['kind'] == 'ability' and r['group'] not in ('camp', 'path') and r['does'] != '?'
def tagset(r): return set(r['tags'].split()) - {'-'}
def wanted(words): return [set(search.TAGGED.get(w, w).split()) for w in words]

def load(side=None):
    rows = [dict(r, game=g) for g, r in search.rows()]
    who, group = collections.OrderedDict(), {}
    for r in rows:
        if r['kind'] == 'character': group[r['game'], r['side'], r['name']] = r
    for r in rows:
        if real(r) and side in (None, r['side']): who.setdefault((r['game'], r['side'], r['who']), []).append(r)
    return rows, who, group

def line(r): return f"    {r['name']} ({r['from']} > {r['on']}{', all' if r['targets'] == 'all' else ''}): {r['does']}"
def head(k, group):
    c = group.get(k); return f"  {k[2]}, {k[1]}, {k[0]}" + (f", {c['group']}" if c and c['group'] != '-' else '') + (f": {c['does']}" if c and c['does'] != '?' else '')

def spread(keys, n):  # some of each game, not many of one
    by = collections.OrderedDict()
    for k in keys: by.setdefault(k[0], []).append(k)
    return [k for row in itertools.zip_longest(*by.values()) for k in row if k][:n]

def covers(rs, need):  # each wanted thing by an ability of its own, when there are enough abilities
    return any(all(n & tagset(r) for n, r in zip(need, p)) for p in itertools.permutations(rs, len(need))) if len(rs) >= len(need) and len(rs) < 40 else False

def kits(words, side, n):
    _, who, group = load(side); need = wanted(words); hits = [k for k, rs in who.items() if covers(rs, need)]
    print(f"CHARACTERS with {' + '.join(words)}, each by another ability: {len(hits)} in {len({k[0] for k in hits})} games")
    for k in spread(hits, n):
        print(head(k, group)); print('\n'.join(line(r) for r in who[k]))

def together(word, side, n):
    _, who, group = load(side); need = wanted([word])[0]
    has = {k: set().union(*map(tagset, rs)) - SMALL for k, rs in who.items()}; mine = [k for k in has if has[k] & need]
    if not mine: print('nobody'); return
    every, here = collections.Counter(t for v in has.values() for t in v), collections.Counter(t for k in mine for t in has[k] - need)
    rate = {t: (here[t] / len(mine)) / (every[t] / len(has)) for t in here if here[t] >= max(3, len(mine) // 25) and len({k[0] for k in mine if t in has[k]}) >= 3}
    print(f'{len(mine)} of {len(has)} characters {word}. They also, more often than the others:')
    for t, x in sorted(rate.items(), key=lambda i: -i[1])[:n]:
        if x > 1.1: print(f"  {t}: {here[t]} of them, {x:.1f} times as often; " + ', '.join(f'{k[2]} ({k[0]})' for k in spread([k for k in mine if t in has[k]], 4)))

def groups_of(who, group):
    out = collections.OrderedDict()
    for k, rs in who.items():
        g = group.get(k); g = g['group'] if g else '-'
        if k[1] == 'enemy' and g != '-': out.setdefault((k[0], g), []).append(k)
    return out

def groups(word, n):
    _, who, group = load('enemy'); need = wanted([word])[0]; found = []
    for g, ks in groups_of(who, group).items():
        if len(ks) < 3: continue
        do = [k for k in ks if any(need & tagset(r) for r in who[k])]
        if len(do) >= 2 or do and len(ks) <= 4: found.append((len(do) / len(ks), g, ks, do))
    print(f'ENEMY GROUPS where {word} is common: {len(found)}')
    for share, g, ks, do in sorted(found, key=lambda f: -f[0])[:n]:
        c = collections.Counter(t for k in ks for t in set().union(*map(tagset, who[k])) - SMALL)
        print(f"  {g[1]} ({g[0]}): {len(do)} of {len(ks)}: {', '.join(k[2] for k in do[:6])}. The group also: {', '.join(f'{t} {m}' for t, m in c.most_common(7))}")

def group_of(game, name):
    _, who, group = load('enemy'); gs = groups_of(who, group)
    if not name: print(f'{game}: ' + ', '.join(f'{g} ({len(ks)})' for (a, g), ks in gs.items() if a == game)); return
    for (a, g), ks in gs.items():
        if a == game and name.lower() in g.lower():
            print(f'{g} ({a}), {len(ks)}')
            for k in ks: print(head(k, group)); print('\n'.join(line(r) for r in who[k]))

def feeds(first, second, side, n):
    _, who, group = load(side); a, b = wanted([first]), wanted([second]); print(f'WHO DOES {first}, AND WHO PROFITS BY {second}')
    pools = groups_of(who, group) if side != 'player' else {}
    if side != 'enemy':
        for k in who:
            if k[1] == 'player': pools.setdefault((k[0], "the player's side"), []).append(k)
    for (game, g), ks in sorted(pools.items(), key=lambda p: p[0]):
        do = [(k, r) for k in ks for r in who[k] if a[0] & tagset(r)]; get = [(k, r) for k in ks for r in who[k] if b[0] & tagset(r)]
        if not do or not get or {k for k, _ in do} == {k for k, _ in get} and len({k for k, _ in do}) == 1: continue
        print(f'  {g} ({game})'); 
        for mark, part in (('does', do), ('profits', get)):
            for k, r in part[:n]: print(f"    {mark}: {k[2]} / {r['name']}: {r['does']}")

def counts():
    rows, _, _ = load()
    for side in ('player', 'enemy'):
        print({'player': "THE PLAYER'S SIDE", 'enemy': 'ENEMIES'}[side] + ', fight abilities whose ranks are known, in percent')
        print(f"  {'':20}{'known':>9} | from 4,3,2,1 ranks | usual pairs          | several | moves user | moves others | own side | stuns")
        for g in sorted({r['game'] for r in rows}):
            mine = [r for r in rows if r['game'] == g and r['side'] == side and r['kind'] == 'ability' and r['group'] not in ('camp', 'path') and r['name'] != '?']; a = [r for r in mine if r['from'] not in '-?']
            if len(a) < 20: print(f'  {g:20}{len(a)}/{len(mine)}: too few'); continue
            p = lambda f: round(100 * sum(map(bool, map(f, a))) / len(a)); long = collections.Counter(len(r['from']) for r in a)
            pairs = ' '.join(f'{f}:{c}' for f, c in collections.Counter(r['from'] for r in a if len(r['from']) == 2).most_common(3))
            print(f"  {g:20}{f'{len(a)}/{len(mine)}':>9} | {', '.join(str(round(100 * long[k] / len(a))) for k in (4, 3, 2, 1)):18} | {pairs:20} | {p(lambda r: r['targets'] in ('all', '2', '3')):7} | {p(lambda r: tagset(r) & {'step_forward', 'step_back'}):10} | "
                  f"{p(lambda r: tagset(r) & {'push', 'pull', 'shuffle', 'swap', 'move_ally'}):12} | {p(lambda r: r['on'].startswith(('ally', 'self'))):8} | {p(lambda r: 'stun' in tagset(r)):5}")

def faction(name):
    for l in open(os.path.join(search.HERE, '..', 'corpus', 'factions-in-tags.tsv'), encoding='utf-8'):
        c = l.rstrip('\n').split('\t')
        if c[0].lower() == name.lower(): heart, also, lib = (x.split() for x in c[1:4]); break
    else: sys.exit('no such faction in corpus/factions-in-tags.tsv')
    rows, who, group = load(); core = set(heart); more = core | set(also)
    print(f"{name.upper()}: {' '.join(heart)}; and {' '.join(also)}\n\nCHARACTERS most like it")
    for side, n in (('player', 6), ('enemy', 6)):
        rank = sorted((k for k in who if k[1] == side and core & set().union(*map(tagset, who[k]))), key=lambda k: -sum((2 * len(core & tagset(r)) + len(more & tagset(r))) for r in who[k]) / (len(who[k]) + 1) - len(more & set().union(*map(tagset, who[k]))) / 2)
        for k in spread(rank[:40], n): print(head(k, group)); print('\n'.join(line(r) for r in who[k] if more & tagset(r)))
    print(); [groups(w, 4) for w in heart]
    print('\nITEMS'); items = [r for r in rows if r['kind'] == 'item' and core & tagset(r) and len(more & tagset(r)) > 1 and r['group'] != 'camp'] or [r for r in rows if r['kind'] == 'item' and core & tagset(r)]
    for k in spread([(r['game'], r) for r in items], 12): print(f"  {k[1]['name']} ({k[0]}): {k[1]['does']}")
    print('\nCARD LIBRARY'); sys.stdout.flush()
    for w in lib: subprocess.run([sys.executable, os.path.join(search.HERE, 'library.py'), 'cards', w])
    print('\nThen: tools/library.py threes', ' '.join(lib[:2]), 'and pairs', ' '.join(lib[:2]))

def main(a):
    side = a[a.index('--side') + 1] if '--side' in a else None
    if side: i = a.index('--side'); del a[i:i + 2]
    n = 10 ** 6 if '--all' in a else 8; a = [x for x in a if x != '--all']
    bad = [w for w in a[1:] if a[0] in ('kits', 'together', 'groups', 'feeds') and w not in search.TAGGED and w not in search.known_tags()]
    if bad: sys.exit(f'not a word of the lists: {" ".join(bad)}; see python3 tools/search.py --tags')
    if a[:1] == ['kits'] and len(a) > 1: kits(a[1:], side, n)
    elif a[:1] == ['together'] and len(a) == 2: together(a[1], side, 12 if n == 8 else n)
    elif a[:1] == ['groups'] and len(a) == 2: groups(a[1], 12 if n == 8 else n)
    elif a[:1] == ['group'] and len(a) in (2, 3): group_of(a[1], a[2] if len(a) == 3 else None)
    elif a[:1] == ['feeds'] and len(a) == 3: feeds(a[1], a[2], side, 3 if n == 8 else n)
    elif a == ['counts']: counts()
    elif a[:1] == ['faction'] and len(a) == 2: faction(a[1])
    else: sys.exit(__doc__)

if __name__ == '__main__':
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    main(sys.argv[1:])
