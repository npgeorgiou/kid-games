#!/usr/bin/env python3
"""Plays whole fights by the rules of ../design.md, a thinking player against a random one.

  python3 tools/playtest.py            everything
  python3 tools/playtest.py quick      wins and hearts only
  python3 tools/playtest.py watch N    one fight of the thinking player, move by move

1. A side is a list of characters, front first; whoever falls leaves the list, so those behind step forward.
2. An ability says from which ranks it works, on which ranks, and what it does (functions in ABILITIES).
3. An enemy takes the action that leaves its side best off at once; the thinking player tries his next
   LOOK actions with every enemy answer between them (plain look-ahead search).
"""
import sys, random, itertools
from collections import Counter
from multiprocessing import Pool

LOOK = 3
MAX_ROUNDS = 25
KIND, LIFE, FLAMES, FIRED, ACTED, LEAPS = range(6)   # LEAPS: its flames jump to its neighbours when it falls

# SECTION: EFFECTS -- what an ability does
def hurt(side, c, n):
    c[LIFE] -= n
    if c[LIFE] <= 0:
        i = side.index(c); side.remove(c)
        if c[LEAPS] and c[FLAMES]:
            for near in side[max(0, i - 1):i + 1]: near[FLAMES] += c[FLAMES]

def swap(side, a, b):
    if a < len(side) and b < len(side): side[a], side[b] = side[b], side[a]

def strike(me, foes, targets, n):
    n += me[FIRED]; me[FIRED] = 0
    for c in targets: hurt(foes, c, n)

def club(me, own, foes, t, _):
    c = foes[t]; swap(foes, t, t + 1); strike(me, foes, [c], 3)
def throw(me, own, foes, t, to):
    c = foes[t]; swap(foes, t, to); strike(me, foes, [c], 1)
def rock(me, own, foes, t, _):
    c = foes[t]
    if t > 0: swap(foes, t - 1, t + 1)
    strike(me, foes, [c], 3)
def pot(me, own, foes, t, _): foes[t][FLAMES] += 2
def bellows(me, own, foes, t, _):
    for c in foes: c[FLAMES] *= 2
def siphon(me, own, foes, t, _):
    for c in foes[:2]: c[FLAMES] += 1; c[LEAPS] = 1

def drum(me, own, foes, t, _):
    for c in own:
        if c is not me: c[FIRED] += 1
def order(me, own, foes, t, to):
    a, b = own[t], own[to]; swap(own, t, to); a[FIRED] += 1; b[FIRED] += 1
def sabre(me, own, foes, t, _): strike(me, foes, foes[:2] if me[FIRED] else foes[:1], 2)
def arrow(me, own, foes, t, _):
    strike(me, foes, [foes[t]], 1 + min(2, sum(c[FIRED] > 0 for c in own if c is not me)))
def fill(me, own, foes, t, _): own.insert(0, new('porter'))
def kick(me, own, foes, t, _): strike(me, foes, foes[:1], 2)
def poke(me, own, foes, t, _): strike(me, foes, foes[:1], 1)

# SECTION: CHARACTERS -- ranks count from 0 here, from 1 in the docs
EACH, NONE = 'each', 'none'
# ability: (name, does, from ranks, on ranks of the other side, where to: None / 'theirs' = any other rank there / 'pair' = two of its own)
def kinds():
    return {
    'Digenes':    dict(life=12, alert=5, abilities=[('club', club, (0,), (0,), None), ('throw', throw, (0,), (0, 1), 'theirs'), ('rock', rock, (1,), (1, 2, 3), None)]),
    'Kallinikos': dict(life=9, alert=7, abilities=[('fire pot', pot, (1,), (1, 2, 3), None), ('bellows', bellows, (0, 1), NONE, None), ('fire pipe', siphon, (0,), NONE, None)]),
    'drummer':    dict(life=4, alert=8, abilities=[('drum', drum, (2, 3), NONE, None), ('poke', poke, (0,), NONE, None)]),
    'emir':       dict(life=6, alert=6, abilities=[('order', order, (0, 1, 2, 3), NONE, 'pair'), ('poke', poke, (0, 1), NONE, None)]),
    'archer':     dict(life=4, alert=4, abilities=[('arrow', arrow, (2, 3), (0, 1), None), ('poke', poke, (0,), NONE, None)]),
    'ghulam':     dict(life=7, alert=3, abilities=[('sabre', sabre, (0, 1), NONE, None)]),
    'cameleer':   dict(life=5, alert=2, abilities=[('fill', fill, (0, 1, 2, 3), 'free', None), ('kick', kick, (0, 1), NONE, None)]),
    'porter':     dict(life=1, alert=1, abilities=[('poke', poke, (0, 1), NONE, None)]),
    }
KINDS = kinds()
HEROES = ['Digenes', 'Kallinikos']
FAMILY = ['drummer', 'emir', 'archer', 'ghulam', 'cameleer']
def new(kind): return [kind, KINDS[kind]['life'], 0, 0, 0, 0]

# SECTION: RULES -- the round
def options(me, own, foes):
    r, out = own.index(me), []
    for i, (_, does, frm, on, where) in enumerate(KINDS[me[KIND]]['abilities']):
        if r not in frm: continue
        if on == 'free':
            if len(own) < 4: out.append((i, 0, 0))
        elif where == 'pair': out += [(i, a, b) for a, b in itertools.combinations(range(len(own)), 2) if own[a] is not me and own[b] is not me]
        elif on == NONE: out.append((i, 0, 0))
        elif where == 'theirs': out += [(i, t, to) for t in on if t < len(foes) for to in range(len(foes)) if to != t]
        else: out += [(i, t, 0) for t in on if t < len(foes)]
    return out + [('move', to, 0) for to in range(len(own)) if to != r]

def act(state, me, own, foes, o):
    me[ACTED] = 1
    if o is None: return
    if o[0] == 'move': swap(own, own.index(me), o[1])
    else: KINDS[me[KIND]]['abilities'][o[0]][1](me, own, foes, o[1], o[2])

def next_up(state):
    """Whose turn it is: highest Alert, heroes before enemies, front before back. Ends the round when all acted."""
    while state[0] and state[1] and state[2] < MAX_ROUNDS:
        best = None
        for s in (0, 1):
            for c in state[s]:
                if not c[ACTED] and (best is None or KINDS[c[KIND]]['alert'] > KINDS[best[1][KIND]]['alert']): best = (s, c)
        if best: return best
        for s in (0, 1):
            for c in list(state[s]):
                if c[FLAMES]: n = c[FLAMES]; c[FLAMES] -= 1; hurt(state[s], c, n)
            for c in state[s]: c[ACTED] = 0
        state[2] += 1
    return None

def copy(state): return [[c[:] for c in state[0]], [c[:] for c in state[1]], state[2]]

def useful(c, r): return any(r in a[2] for a in KINDS[c[KIND]]['abilities'][:1])
def worth(side):
    """How well off a side is: bodies, life, hits made stronger, standing where the first ability works; flames count against it."""
    return sum(3 + c[LIFE] + c[FIRED] * .9 + useful(c, r) * .8 - min(c[LIFE] + 1, c[FLAMES] * (c[FLAMES] + 1) / 2) * .8 for r, c in enumerate(side))
def score(state):
    if not state[0]: return -1000 + state[2]
    if not state[1]: return 1000 + sum(c[LIFE] for c in state[0]) + 4 * len(state[0]) - state[2]
    return 1.6 * worth(state[0]) - worth(state[1])

def enemy_turn(state, me):
    i, best, pick = state[1].index(me), None, None
    for o in options(me, state[1], state[0]):
        t = copy(state); act(t, t[1][i], t[1], t[0], o)
        v = -1000 if not t[0] else 1.6 * worth(t[0]) - worth(t[1])
        if best is None or v < best: best, pick = v, o
    act(state, me, state[1], state[0], pick)
    return pick

def to_hero(state):
    while (up := next_up(state)) and up[0] == 1: enemy_turn(state, up[1])
    return up and up[1]

def think(state, me, look):
    i, best, pick = state[0].index(me), None, None
    for o in options(me, state[0], state[1]):
        t = copy(state); act(t, t[0][i], t[0], t[1], o)
        up = to_hero(t)
        v = think(t, up, look - 1)[0] if up and look > 1 else score(t)
        if best is None or v > best: best, pick = v, o
    return (score(state) if best is None else best), pick

# SECTION: FIGHTS
def fight(group, heroes, player, seed=0, tell=None):
    rnd = random.Random(seed)
    state, used = [[new(h) for h in heroes], [new(e) for e in group], 1], Counter()
    def show(): return ' '.join(f'{c[KIND]}{c[LIFE]}' + '*' * c[FIRED] + '^' * c[FLAMES] for c in reversed(state[0])) + '  |  ' + ' '.join(f'{c[KIND]}{c[LIFE]}' + '*' * c[FIRED] + '^' * c[FLAMES] for c in state[1])
    while up := next_up(state):
        s, me = up; rank = state[s].index(me) + 1
        if s: o = enemy_turn(state, me)
        else:
            o = rnd.choice(options(me, *state[:2]) or [None]) if player == 'random' else think(state, me, LOOK)[1]
            act(state, me, state[0], state[1], o)
        name = 'nothing' if o is None else 'move' if o[0] == 'move' else KINDS[me[KIND]]['abilities'][o[0]][0]
        used[me[KIND], name, rank] += 1
        if tell: tell(f'{state[2]:2} {me[KIND]:10} {name:9} {"" if o is None else (o[1] + 1, o[2] + 1)}   {show()}')
    return bool(state[0]) and not state[1], sum(c[LIFE] for c in state[0]), len(state[0]), state[2], used

GROUPS = [p for g in itertools.combinations(FAMILY, 4) for p in itertools.permutations(g)]
def sensible(p): return sum(useful(new(k), r) for r, k in enumerate(p)) >= 3
STARTS = [p for p in GROUPS if sensible(p)]

def job(a):
    group, heroes, player, seed, change = a
    global KINDS
    KINDS = kinds()
    if change:
        who, what = change
        if what == 'plain': KINDS[who]['abilities'] = [('poke', poke, (0, 1, 2, 3), NONE, None)]
        else: KINDS[who]['abilities'] = [x for x in KINDS[who]['abilities'] if x[0] != what]
    return fight(group, heroes, player, seed)

def play(pool, starts, player='think', heroes=HEROES, change=None, times=1):
    r = pool.map(job, [(g, heroes, player, s, change) for g in starts for s in range(times)], chunksize=2)
    used = sum((x[4] for x in r), Counter()); n = len(r)
    return dict(won=100 * sum(x[0] for x in r) / n, life=sum(x[1] for x in r) / n, both=100 * sum(x[2] == 2 for x in r) / n, rounds=sum(x[3] for x in r) / n, used=used, n=n)
def line(name, r): print(f'{name:44} won {r["won"]:3.0f}%  both standing {r["both"]:3.0f}%  hearts left {r["life"]:4.1f} of 21  rounds {r["rounds"]:4.1f}  ({r["n"]} fights)', flush=True)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if mode == 'watch':
        fight(STARTS[int(sys.argv[2])], HEROES, 'think', tell=print); sys.exit()
    with Pool() as pool:
        base = play(pool, STARTS); line('thinking player', base)
        line('random player', play(pool, STARTS, 'random', times=20))
        line('thinking, Kallinikos starts in front', play(pool, STARTS, heroes=HEROES[::-1]))
        by = Counter()
        for (who, what, rank), n in base['used'].items(): by[who, what] += n
        for who in HEROES + FAMILY:
            total = sum(n for (w, _), n in by.items() if w == who)
            ranks = Counter()
            for (w, _, r), n in base['used'].items():
                if w == who: ranks[r] += n
            print(f'  {who:11}', ', '.join(f'{a} {100 * n / total:.0f}%' for (w, a), n in by.most_common() if w == who), '| rank', ', '.join(f'{r}: {100 * n / total:.0f}%' for r, n in sorted(ranks.items())))
        if mode == 'quick': sys.exit()
        for h in HEROES:
            for a in KINDS[h]['abilities']: line(f'without {h}: {a[0]}', play(pool, STARTS, change=(h, a[0])))
        for e in FAMILY:
            with_e = [g for g in STARTS if e in g]
            line(f'groups with {e}', play(pool, with_e)); line(f'  the same, {e} only pokes', play(pool, with_e, change=(e, 'plain')))
