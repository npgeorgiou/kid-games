#!/usr/bin/env python3
"""Plays whole fights by the rules of ../design.md with the heroes, enemies and items of units.txt. The fights run in fight.c (needs gcc).

  python3 tools/playtest.py                      every pair of heroes against every family: who wins how often
  python3 tools/playtest.py family <faction>     one family: does it play as a team, what does each enemy and each missing enemy change
  python3 tools/playtest.py hero <name>          one hero: which abilities matter, with which friends, stuck when alone?
  python3 tools/playtest.py item <name>          what an item changes, hero by hero
  python3 tools/playtest.py same                 abilities that do the same thing (whole game), jobs that repeat (one family), too many plain hits (one faction)
  python3 tools/playtest.py watch <faction> [N]  one fight, move by move
  python3 tools/playtest.py words                how to write units.txt
  python3 tools/playtest.py test                 the rules of the fight still hold
  --heroes A,B   only this pair      --wear "A: item, item"   what a hero has in his slots (repeat for the other)

Players: "team" plans 3 moves of its side ahead, with the answers of the other; "alone" takes what is best for this one action; "random".
"""
import builtins, collections, itertools, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); UNITS, SOURCE = os.path.join(HERE, 'units.txt'), os.path.join(HERE, 'fight.c')
CRIT = 8   # critical hits in a hundred
TEAM, ALONE, RANDOM = 3, 1, 0   # how many moves of his own side ahead a player plans, with the other side's answers between

WORDS = '''hero <name>: <faction>, life N, alert N            enemy <name>: <faction>, <its job in the family>, life N, alert N
  <ability>: <from ranks> > <on whom>: <effect>, <effect>
item <name>: <numbers>; <moment>: <effect>, <effect>; ...      never an ability

On whom   foe 12 (one of ranks 1-2)  foe 12 all  foes  own 12 (one of its side, itself too)  friend 12 (not itself)  friends  team  me
Before an effect, when it is not for the one chosen: me, friends, foes, front (the enemy in rank 1), other (in an item: who did it, or whom it was done to)
Effects, n = how much, t = rounds
  hit n   hit n marked m (m on a marked one; also: burning, held, stunned, weakened, softened, slowed)   hit n drain m (heals the hitter m)   heal n   burn n t   regen n t
  strong n t (hits harder)   next n (only its next hit)   weak n t   hard n t (every hit on it smaller)   soft n t   block n (until used up)
  mark t   stun   guard t (takes the hits of the friend)   taunt t   answer n t (whoever hits it is hurt)   root t   hide t   late t   soon t   save (survives one deadly hit)
  cure (bad states off)   strip (good states off)   steal (good states taken over)   share (gives its own good states)
  push n   pull n   shuffle   forward n   back n   trade (changes places with the friend)
  summon <enemy>   eat n t (a friend falls; its life, and strong n t)   raise n (the last fallen friend, with n life)   pay n (hurts itself, never deadly)
  pierce n (a hit no armour or block stops)   bash n (a hit, as much harder as I have block)   doom n t (n falls on it at the end of round t)   infight n (it hits its own neighbour)   ward n (the next n hits do nothing)
  watch n t (whoever of the others changes place is hurt)   wide t (its next hit reaches all it could choose)   burst (all the burning left on it, now)
Item numbers   life n   alert n   damage n   armour n   burning n   healing n
Item moments   start (of the fight)   round   moved   hit   hurt   kill   healed   help (used an ability on a friend)   friend hurt   friend falls   stunned'''
VERBS = 'hit heal burn regen strong next weak hard soft mark stun guard taunt answer root hide block late soon save cure strip steal share push pull shuffle forward back trade summon eat raise pay pierce bash doom infight ward watch wide burst'.split()
SUFFERS = ['marked', 'burning', 'held', 'stunned', 'weakened', 'softened', 'slowed']   # hit n <one of these> m
WHO = {'': 0, 'me': 1, 'friends': 2, 'foes': 3, 'front': 4, 'other': 5}
ON = {'foe': 0, 'own': 1, 'friend': 2, 'me': 3, 'foes': 4, 'friends': 5, 'team': 6}
MOMENTS = ['start', 'round', 'moved', 'hit', 'hurt', 'kill', 'healed', 'help', 'friend hurt', 'friend falls', 'stunned', '-']
NUMBERS = ['life', 'alert', 'damage', 'armour', 'burning', 'healing']

# SECTION: UNITS -- units.txt read, checked and handed to fight.c
class Unit:
    def __init__(self, side, name, faction, job, life, alert): self.side, self.name, self.faction, self.job, self.life, self.alert, self.abilities = side, name, faction, job, life, alert, []

def mask(ranks): return sum(1 << int(r) - 1 for r in ranks)
def effect(text, kinds, item=False):
    w = text.split(); who = w.pop(0) if w[0] in WHO else ''; verb = w.pop(0) if w else ''
    if verb not in VERBS: raise ValueError(f'no effect "{text}"')
    if verb in ('summon',): return [WHO[who or 'me'], VERBS.index(verb), kinds.index(' '.join(w)), 0, 0]
    extra = {}
    for k in (*SUFFERS, 'drain'):
        if k in w: i = w.index(k); extra[k] = int(w[i + 1]); del w[i:i + 2]
    need = {'burn': 2, 'regen': 2, 'strong': 2, 'weak': 2, 'hard': 2, 'soft': 2, 'answer': 2, 'watch': 2, 'burst': 0, 'eat': 2, 'doom': 2, 'stun': 0, 'save': 0, 'cure': 0, 'strip': 0, 'steal': 0, 'share': 0, 'shuffle': 0, 'trade': 0}.get(verb, 1)
    if len(w) != need: raise ValueError(f'"{text}": {verb} takes {need} numbers')
    n = [int(x) for x in w] + [0, 0]
    when = next((k for k in SUFFERS if k in extra), None)
    if when: n[1] = extra[when]
    if verb == 'raise' or item and not who: who = 'me'
    return [WHO[who], VERBS.index(verb), n[0], n[1], extra.get('drain', 0) + 16 * (SUFFERS.index(when) if when else 0)]

def read(text):
    units, items, lines = [], {}, [(i + 1, l) for i, l in enumerate(text.splitlines()) if l.strip() and not l.lstrip().startswith('#')]
    for i, l in lines:
        m = re.match(r'(hero|enemy) (.+?): (.+)$', l)
        if m:
            p = [x.strip() for x in m[3].split(',')]; num = {x.split()[0]: int(x.split()[1]) for x in p if re.match(r'(life|alert) \d+$', x)}; rest = [x for x in p if not re.match(r'(life|alert) \d+$', x)]
            if len(num) != 2 or len(rest) != (1 if m[1] == 'hero' else 2): sys.exit(f'units.txt line {i}: {l}')
            units.append(Unit(m[1], m[2], rest[0], rest[1] if m[1] == 'enemy' else '', num['life'], num['alert']))
        elif l.startswith('  '): units[-1].abilities.append((i, l.strip()))
    kinds = [u.name for u in units]
    if len(set(kinds)) < len(kinds): sys.exit('units.txt: two units with one name')
    for u in units:
        out = []
        for i, l in u.abilities:
            m = re.match(r'(.+?): ([1-4]+) > (foes|friends|team|me|(?:foe|own|friend) [1-4]+(?: all)?): (.+)$', l)
            if not m: sys.exit(f'units.txt line {i}: {l}')
            on = m[3].split()
            try: eff = [effect(e.strip(), kinds) for e in m[4].split(',')]
            except ValueError as e: sys.exit(f'units.txt line {i}: {e}')
            if len(eff) > 6: sys.exit(f'units.txt line {i}: more than 6 effects')
            out.append(dict(name=m[1], start=m[2], on=on, text=m[4], eff=eff))
        most = 3
        if not 1 <= len(out) <= most or u.side == 'hero' and len(out) != 3: sys.exit(f'units.txt: {u.name} has {len(out)} abilities')
        u.abilities = out
    for i, l in lines:
        m = re.match(r'item (.+?): (.+)$', l)
        if not m: continue
        stats, hooks = [0] * len(NUMBERS), [[] for _ in MOMENTS]
        for part in m[2].split(';'):
            part = part.strip(); h = re.match(r'(' + '|'.join(MOMENTS[:-1]) + r'): (.+)$', part)
            try:
                if h: hooks[MOMENTS.index(h[1])] += [effect(e.strip(), kinds, True) for e in h[2].split(',')]
                else:
                    for x in part.split(','): k, n = x.split(); stats[NUMBERS.index(k)] += int(n)
            except ValueError as e: sys.exit(f'units.txt line {i}: {e}')
        if max(map(len, hooks)) > 3: sys.exit(f'units.txt line {i}: more than 3 effects at one moment')
        items[m[1]] = (stats, hooks, m[2])
    return units, items

# SECTION: FIGHTS -- jobs for fight.c and what comes back
class Table:
    def __init__(self, text, crit=CRIT):
        self.units, self.items = read(text); self.id = {u.name: i for i, u in enumerate(self.units)}; self.item = {n: i for i, n in enumerate(self.items)}
        o = []
        for i, u in enumerate(self.units):
            o.append(f'U {i} {u.life} {u.alert} {len(u.abilities)} ' + u.name.replace(' ', '_'))
            for a in u.abilities: o.append(' '.join(map(str, [mask(a['start']), ON[a['on'][0]], mask(a['on'][1]) if len(a['on']) > 1 else 15, int('all' in a['on']), len(a['eff'])] + [x for e in a['eff'] for x in e])))
        for n, (stats, hooks, _) in self.items.items():
            o.append(f'I {self.item[n]} ' + ' '.join(map(str, stats)) + ' ' + ' '.join(' '.join(map(str, [len(h)] + [x for e in h for x in e])) for h in hooks))
        self.head = f'C {crit}\n' + '\n'.join(o) + '\n'
        self.exe = os.path.join(tempfile.gettempdir(), 'dungeon-coop-fight')
        if not os.path.exists(self.exe) or os.path.getmtime(self.exe) < os.path.getmtime(SOURCE): subprocess.run(['gcc', '-O3', '-march=native', '-w', '-o', self.exe, SOURCE], check=True)
    def heroes(self): return [u for u in self.units if u.side == 'hero']
    def family(self, f): return [u for u in self.units if u.side == 'enemy' and u.faction == f]
    def families(self): return list(dict.fromkeys(u.faction for u in self.units if u.side == 'enemy'))
    def job(self, heroes, group, hero=TEAM, enemy=TEAM, wear={}, seed=0, without=None, plain=None, tell=0, script=()):
        ban = (self.id[without[0]], [a['name'] for a in self.units[self.id[without[0]]].abilities].index(without[1])) if without else (-1, -1)
        h = ' '.join(f'{self.id[n]} {len(wear.get(n, []))} ' + ' '.join(str(self.item[i]) for i in wear.get(n, [])) for n in heroes)
        return f'F {tell} {hero} {enemy} {seed} {ban[0]} {ban[1]} {self.id[plain] if plain else -1} {len(heroes)} {h} {len(group)} ' + ' '.join(str(self.id[g]) for g in group) + f' {len(script)} ' + ' '.join(f'{a} {b}' for a, b in script)
    def run(self, jobs):
        cut = [jobs[i::os.cpu_count() or 1] for i in range(os.cpu_count() or 1)]; n = len(cut)
        def go(js): return subprocess.run([self.exe], input=self.head + '\n'.join(js), capture_output=True, text=True, check=True).stdout.splitlines() if js else []
        with ThreadPoolExecutor(n) as pool: parts = list(pool.map(go, cut))
        return [parts[i % n][i // n] for i in range(len(jobs))]
    def groups(self, f, orders=6):
        """Fights of a family: every 4 of its kinds, each in the orders where most of their abilities work."""
        fam = [u.name for u in self.family(f)]; able = lambda n, r: sum(str(r) in a['start'] for a in self.units[self.id[n]].abilities) / len(self.units[self.id[n]].abilities)
        out = []
        for g in itertools.combinations(fam, 4) if len(fam) >= 4 else [tuple((fam * 4)[:4])]:
            out += sorted(set(itertools.permutations(g)), key=lambda p: (-sum(able(n, r + 1) for r, n in enumerate(p)), p))[:orders]
        return out
    def sum(self, jobs): return Sum(self, self.run(jobs))

class Sum:
    def __init__(self, t, lines):
        rows = [l.split() for l in lines]; n = self.n = max(1, len(rows)); col = lambda i: sum(int(r[i]) for r in rows)
        self.won, self.life, self.both, self.rounds = 100 * col(1) / n, col(2) / n, 100 * sum(r[3] == '2' for r in rows) / n, col(4) / n
        self.idle, self.stunned = 100 * col(6) / max(1, col(5)), 100 * col(7) / max(1, col(5) + col(7)); self.used = collections.Counter()
        for r in rows:
            for x in r[8:]: k, a, q, c = map(int, x.split('.')); u = t.units[k]; self.used[u.name, u.abilities[a]['name'] if a < 4 and a < len(u.abilities) else {4: 'move', 5: 'nothing'}.get(a, 'plain hit'), q + 1] += c
    def line(self, name): print(f'{name:44} heroes win {self.won:3.0f}%, both standing {self.both:3.0f}%, life left {self.life:4.1f}, rounds {self.rounds:4.1f}, turns lost to stun {self.stunned:2.0f}%, nothing to do {self.idle:2.0f}%  ({self.n} fights)', flush=True)
    def habits(self, names):
        for who in names:
            by, ranks = collections.Counter(), collections.Counter()
            for (w, a, r), n in self.used.items():
                if w == who: by[a] += n; ranks[r] += n
            s = sum(by.values())
            if s: print(f'  {who:14}', ', '.join(f'{a} {100 * n / s:.0f}%' for a, n in by.most_common()), '| rank', ', '.join(f'{r}: {100 * n / s:.0f}%' for r, n in sorted(ranks.items())))

# SECTION: QUESTIONS -- what is asked on the command line
def pairs(t, only): return [only] if only else [p for p in itertools.combinations([u.name for u in t.heroes()], 2)]
def both_ways(p): return [p, p[::-1]]
def best_order(t, ps, gs, **k):
    """A pair starts in the order that suits it."""
    out = []
    for p in ps: a = [t.job(o, g, **k) for o in both_ways(p) for g in gs]; out.append(a)
    return out
def fights(t, ps, gs, **k): return t.sum([t.job(o, g, **k) for p in ps for o in both_ways(p) for g in gs])

def table(t, only, wear):
    print('Heroes win, in percent, each side planning as a team:'); fs = t.families(); print(' ' * 30 + ' '.join(f'{f[:9]:>9}' for f in fs))
    for p in pairs(t, only): print(f'{" + ".join(p):30}' + ' '.join(f'{fights(t, [p], t.groups(f, 2), wear=wear).won:9.0f}' for f in fs), flush=True)

def family(t, f, only, wear):
    ps, gs, names = pairs(t, only), t.groups(f), [u.name for u in t.family(f)]
    if len(ps) > 6: ps = ps[::len(ps) // 6][:6]
    a = fights(t, ps, gs, wear=wear); a.line('the family plays as a team'); fights(t, ps, gs, enemy=ALONE, wear=wear).line('each enemy for itself'); fights(t, ps, gs, hero=RANDOM, wear=wear).line('heroes play at random'); a.habits(names)
    for x in names:
        w = [g for g in gs if x in g]; fights(t, ps, w, wear=wear).line(f'fights with {x}'); fights(t, ps, w, plain=x, wear=wear).line(f'  the same, {x} has only a plain hit')
        o = [g for g in gs if x not in g]
        if o: fights(t, ps, o, wear=wear).line(f'fights without {x}')

def hero(t, h, wear):
    gs = [g for f in t.families() for g in t.groups(f, 1)]; ps = [p for p in pairs(t, None) if h in p]; a = fights(t, ps, gs, wear=wear); a.line(h); a.habits([h])
    for x in t.units[t.id[h]].abilities: fights(t, ps, gs, without=(h, x['name']), wear=wear).line(f'  without {x["name"]}')
    for p in ps: fights(t, [p], gs, wear=wear).line('  ' + ' + '.join(p))
    if not any('1' in x['start'] for x in t.units[t.id[h]].abilities): print(f'  ALONE: when the friend falls {h} stands in rank 1 and can do nothing')

def item(t, i, wear):
    gs = [g for f in t.families() for g in t.groups(f, 1)]; print(f'{i}: {t.items[i][2]}')
    for h in [u.name for u in t.heroes()]:
        ps = [p for p in pairs(t, None) if h in p][:4]; a, b = fights(t, ps, gs, wear=wear), fights(t, ps, gs, wear={**wear, h: wear.get(h, []) + [i]})
        x, y = (collections.Counter() for _ in 'ab')
        for s, c in ((a, x), (b, y)):
            for (w, n, r), k in s.used.items():
                if w == h: c[n] += k
        change = sum(abs(x[n] / max(1, sum(x.values())) - y[n] / max(1, sum(y.values()))) for n in x | y) * 50
        print(f'  {h:14} heroes win {a.won:3.0f}% -> {b.won:3.0f}%, life left {a.life:4.1f} -> {b.life:4.1f}, plays differently in {change:.0f}% of the turns')

def same(t, quiet=False):
    print = (lambda *a: None) if quiet else builtins.print
    """In essence the same: the same things done to the same side, however strong and from whatever ranks. A plain hit is only a hit: at most 2 in a faction."""
    by, plain, found = collections.defaultdict(list), collections.defaultdict(list), 0
    for u in t.units:
        for a in u.abilities:
            if all(VERBS[e[1]] == 'hit' and not e[0] and not e[3] and not e[4] for e in a['eff']): plain[u.faction].append(f'{u.name} / {a["name"]}'); continue
            side = {'foe': 'foe', 'foes': 'foe', 'me': 'me'}.get(a['on'][0], 'own'); many = 'all' in a['on'] or a['on'][0] in ('foes', 'friends', 'team')
            by[side, many, tuple(sorted({(e[0], e[1], bool(e[3]) and VERBS[e[1]] == 'hit', bool(e[4])) for e in a['eff']}))].append(f'{u.name} / {a["name"]} ({a["text"]})')
    for v in by.values():
        if len(v) > 1: found += 1; print('SAME ABILITY  ' + '  =  '.join(v))
    for f, v in plain.items():
        if len(v) > 2: found += 1; print(f'{len(v)} PLAIN HITS in {f}, 2 at most: ' + ', '.join(v))
    for f in t.families():
        jobs = collections.defaultdict(list)
        for u in t.family(f): jobs[u.job].append(u.name)
        for j, v in jobs.items():
            if len(v) > 1: found += 1; print(f'SAME JOB in {f}, {j}: ' + ', '.join(v))
    print('PASS nothing repeats' if not found else f'{found} repeats'); return found

def watch(t, f, n, only, wear):
    p = pairs(t, only)[0]; gs = t.groups(f); print(subprocess.run([t.exe], input=t.head + t.job(p, gs[n % len(gs)], wear=wear, tell=1), capture_output=True, text=True).stdout.rsplit('\nR ', 1)[0])

# SECTION: TEST -- one small fight per rule: what is written, what is done, how the fight stands afterwards
def test():
    T = '''hero A: X, life 9, alert 9
  a: 1234 > foe 1234: %s
  b: 1234 > %s
  c: 1234 > me: %s
hero B: X, life 9, alert 1
  a: 1234 > foe 1234: hit 1
  b: 2 > foe 1: hit 1
  c: 1 > me: block 1
enemy e1: X, one, life 5, alert 5
  x: 1234 > foe 12: hit 2
enemy e2: X, two, life 5, alert 4
  x: 1234 > foe 12: hit 1
enemy e3: X, three, life 5, alert 3
  x: 1234 > friends: strong 1 1
enemy e4: X, four, life 5, alert 2
  x: 1234 > foe 12: hit 1
item I: %s
'''
    C = [  # what it checks, ability a, ability b, ability c, item, actions (ability or -1 move, rank from 0), expected end
        ('hit, and the others step forward', 'hit 5', 'me: block 1', 'block 1', 'life 0', [(0, 0)], 'B:9 A:9 | e2:5 e3:5 e4:5'),
        ('a push sends one through the line, the others keep their order', 'push 3, hit 1', 'me: block 1', 'block 1', 'life 0', [(0, 0)], 'B:9 A:9 | e2:5 e3:5 e4:5 e1:4'),
        ('one who is held stays where he is', 'root 1, push 2', 'me: block 1', 'block 1', 'life 0', [(0, 0)], 'B:9 A:9 | e1:5,root1/1 e2:5 e3:5 e4:5'),
        ('a hit that feeds on burning', 'hit 1 burning 4', 'me: block 1', 'block 1', 'life 0', [(0, 0)], 'B:9 A:9 | e1:4 e2:5 e3:5 e4:5'),
        ('and on one who burns', 'burn 1 2, hit 1 burning 4', 'me: block 1', 'block 1', 'life 0', [(0, 0)], 'B:9 A:9 | e1:1,burn1/2 e2:5 e3:5 e4:5'),
        ('all the burning at once', 'burn 2 2, burst', 'me: block 1', 'block 1', 'life 0', [(0, 0)], 'B:9 A:9 | e1:1 e2:5 e3:5 e4:5'),
        ('who watches hurts whoever changes place', 'hit 1', 'me: block 1', 'watch 2 2', 'life 0', [(2, 0), (-1, 1)], 'B:9 A:9,watch2/2 | e2:5 e1:3 e3:5 e4:5'),
        ('an ordered hit reaches all it could choose', 'hit 1', 'me: block 1', 'wide 2', 'life 0', [(2, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0)], 'B:9 A:4 | e1:3 e2:4 e3:4 e4:4'),
        ('moving swaps', 'hit 1', 'me: block 1', 'block 1', 'life 0', [(-1, 1)], 'A:9 B:9 | e1:5 e2:5 e3:5 e4:5'),
        ('mark, then more on a marked one', 'mark 2, hit 1 marked 4', 'me: block 1', 'block 1', 'life 0', [(0, 0)], 'B:9 A:9 | e1:1,mark1/2 e2:5 e3:5 e4:5'),
        ('a stunned enemy loses its turn', 'stun', 'me: block 1', 'block 1', 'life 0', [(0, 0), (0, 0)], 'B:9 A:8 | e1:5 e2:5 e3:5 e4:5'),
        ('block takes the hit first', 'hit 1', 'me: block 1', 'block 3', 'life 0', [(2, 0), (0, 0)], 'B:9 A:9,block1 | e1:5 e2:5 e3:5 e4:5'),
        ('the guard takes the hit of his friend', 'hit 1', 'friend 12: guard 1', 'block 1', 'life 0', [(1, 1), (0, 1)], 'B:9,guard1/1 A:7 | e1:5 e2:5 e3:5 e4:5'),
        ('who hits an answering one is hurt', 'hit 1', 'me: block 1', 'answer 2 1', 'life 0', [(2, 0), (0, 0)], 'B:9 A:7,answer2/1 | e1:3 e2:5 e3:5 e4:5'),
        ('strong enemies hit harder this round', 'hit 1', 'me: block 1', 'block 1', 'life 0', [(0, 3), (0, 0), (0, 0), (0, 0), (0, 0)], 'B:9 A:4 | e1:5,strong1/1 e2:5,strong1/1 e3:5 e4:4,strong1/1'),
        ('burning hurts at the end of the round', 'burn 2 2', 'me: block 1', 'block 1', 'life 0', [(0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (2, 0)], 'B:9 A:4,block1 | e1:2,burn2/1 e2:5 e3:5 e4:5'),
        ('an item: being moved hits the front enemy', 'hit 1', 'me: block 1', 'block 1', 'moved: front hit 1', [(-1, 1)], 'A:9 B:9 | e1:4 e2:5 e3:5 e4:5'),
        ('an item: numbers', 'hit 1', 'me: block 1', 'block 1', 'life 2, damage 1', [(0, 0)], 'B:9 A:11 | e1:3 e2:5 e3:5 e4:5'),
        ('an item: whoever hurts me is hurt', 'hit 1', 'me: block 1', 'block 1', 'hurt: other hit 1', [(2, 0), (0, 0)], 'B:9 A:8 | e1:4 e2:5 e3:5 e4:5'),
        ('eating a friend is for enemies and heroes alike', 'hit 1', 'friend 2: eat 1 2', 'block 1', 'life 0', [(1, 1)], 'A:9,strong1/2 | e1:5 e2:5 e3:5 e4:5'),
    ]
    bad = 0
    for what, a, b, c, it, script, want in C:
        t = Table(T % (a, b, c, it), crit=0); out = subprocess.run([t.exe], input=t.head + t.job(('A', 'B'), ('e1', 'e2', 'e3', 'e4'), wear={'A': ['I']}, tell=1, script=script), capture_output=True, text=True).stdout
        got = out.strip().splitlines()[-2]; got = ' '.join(got[got.index('B:') if got.find('B:') >= 0 and got.find('B:') < (got.find('A:') if got.find('A:') >= 0 else 999) else got.index('A:'):].split())
        if got != want: bad += 1; print(f'FAIL {what}\n  should be {want}\n  is        {got}')
    # a team sees what one alone does not: marking pays only through the friend's later shot
    t = Table('hero A: X, life 12, alert 1\n  a: 12 > foe 1: hit 1\n  b: 12 > me: block 1\n  c: 1 > foe 1: hit 1\nhero B: X, life 12, alert 1\n  a: 12 > foe 1: hit 1\n  b: 12 > me: block 1\n  c: 1 > foe 1: hit 1\n'
              'enemy marker: X, marker, life 6, alert 9\n  mark: 1234 > foe 12: mark 1\n  poke: 1234 > foe 12: hit 2\nenemy shooter: X, shooter, life 6, alert 8\n  shot: 1234 > foe 12: hit 1 marked 6\n')
    s = {e: t.sum([t.job(('A', 'B'), ('marker', 'shooter'), enemy=e)]).used for e in (TEAM, ALONE)}
    n = {e: sum(v for (w, a, r), v in s[e].items() if a == 'mark') for e in s}
    if n[TEAM] < 1: bad += 1; print('FAIL a team marks for its shooter')
    n = same(Table(T % ('hit 1', 'me: block 1', 'block 1', 'life 0')), quiet=True)   # 5 plain hits in one faction, and block three times
    if n != 2: bad += 1; print(f'FAIL repeats: should be 2, is {n}')
    print('PASS the fight keeps its rules' if not bad else f'FAIL {bad}'); return bad

def main(a):
    only, wear = None, {}
    while '--heroes' in a: i = a.index('--heroes'); only = tuple(x.strip() for x in a[i + 1].split(',')); del a[i:i + 2]
    while '--wear' in a: i = a.index('--wear'); h, x = a[i + 1].split(':'); wear[h.strip()] = [y.strip() for y in x.split(',')]; del a[i:i + 2]
    q = a[0] if a else 'all'
    if q == 'words': return print(WORDS)
    if q == 'test': return sys.exit(bool(test()))
    if q not in ('all', 'family', 'hero', 'item', 'same', 'watch'): sys.exit(__doc__)
    t = Table(open(UNITS, encoding='utf-8').read()); name = ' '.join(a[1:])
    if q == 'all': table(t, only, wear); same(t)
    elif q == 'same': same(t)
    elif q == 'family': family(t, name, only, wear)
    elif q == 'hero': hero(t, name, wear)
    elif q == 'item': item(t, name, wear)
    else: n = int(a.pop()) if a[-1].isdigit() else 0; watch(t, ' '.join(a[1:]), n, only, wear)

if __name__ == '__main__': main(sys.argv[1:])
