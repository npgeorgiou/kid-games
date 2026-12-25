#!/usr/bin/env python3
"""What an extra costs in the real games: how much damage a hero's ability keeps when it also does something else.
  python3 tools/prices.py          the whole list, game by game; the design tool reads it with table()
In each game: the median damage of the abilities with the extra, against the median plain hit (one target, no extra) of that game. Then the median over the games.
Over 100% is no gift: these abilities are paid for in another way (they hurt or weaken their user)."""
import collections, os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lists
NO_EXTRA = set('hit strong_hit fear calm cost cooldown limited_uses luck resist loot light travel disease reveal ignore_defence uses_mark rank_condition ally_condition hurt_condition kill_condition body flee transform trap rank_effect copy execute first_last stance'.split())
LEAST = 3   # abilities with the extra, or plain hits: a game with fewer says nothing
def table():   # {extra: (share kept, {game: (share kept, abilities)})}
    games = collections.defaultdict(list); out = collections.defaultdict(dict)
    for r in lists.db().execute("select game, rel, tags from thing where kind = 'ability' and side = 'player' and rel > 0 and reach like 'enemy%'"): games[r['game']].append((r['rel'], set(r['tags'].split()) - NO_EXTRA))
    for g, rows in sorted(games.items()):
        plain = [d for d, tags in rows if not tags]
        if len(plain) < LEAST: continue
        for x in sorted({t for _, tags in rows for t in tags}):
            v = [d / statistics.median(plain) for d, tags in rows if x in tags]
            if len(v) >= LEAST: out[x][g] = (statistics.median(v), len(v))
    return {x: (statistics.median(s for s, _ in v.values()), v) for x, v in out.items()}
if __name__ == '__main__':
    t = table(); games = sorted({g for _, v in t.values() for g in v}); print(f'{"extra":15}{"keeps":>6} ' + ''.join(f'{g:>6}' for g in games) + '   abilities')
    for x, (m, v) in sorted(t.items(), key=lambda k: k[1][0]): print(f'{x:15}{100 * m:5.0f}% ' + ''.join(f'{100 * v[g][0]:5.0f}%' if g in v else '     -' for g in games) + f'{sum(n for _, n in v.values()):9}')
