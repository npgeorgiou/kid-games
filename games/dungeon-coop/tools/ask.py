#!/usr/bin/env python3
"""Every question of the design, to the eight rank games and the Three Bases card library. Which one when: corpus/asking.md. Answers are short; open what looks good with "show".

FIND
  find <word ...> [--kind --side --game --from 4 --on enemy:1 --who --group]   things that do all of these (kinds: ability passive effect item room town run character)
  show "<name>" ["<name>" ...]     everything about a character, ability, item ... (dd:Hellion = only in that game)
  like "<ability>"                 abilities most like this one, in the other games
  sql "select ..."                 any other question (tables: thing, tag; see tools/lists.py)
HEROES AND ENEMIES
  kits <word> <word> [...]         characters that have all of these, each by another ability
  twins "<character>"              characters most like this one
  together <word>                  what characters that do this also do, more than others
  ranks "<character>"              what it can do from each rank, whom it reaches, where it is at home
  beat "<character>"               its weak places: ranks, resistances, what undoes its defences
GROUPS
  groups <word>                    enemy groups where this is common
  group <game> ["<group>"]         one group: members, jobs, what makes it unlike the others; no name: all groups of the game
  fights ["<enemy>"]               real fights of Darkest Dungeon II: who stands beside it and in which rank; no name: the usual shapes
  jobs [<game>]                    which mixes of jobs enemy groups are made of
WHAT WORKS WITH AND AGAINST WHAT
  feeds <word> <word>              in one group or side: who does the first, who profits by the second
  profits <state>                  abilities that do more when somebody is stunned, marked, bleeding, hurt ...
  combo <word> <word>              both at once: characters of the rank games, and proven card pairs
  counters <word>                  what works against this, with examples
STRENGTH AND IDEAS
  price <word>                     how much damage an ability gives up for this; how often it has to wait or runs out
  stats [<game>] [--side enemy]    life, speed, damage: usual, low and high
  whens [<word>] [--kind item]     things that happen when hit, on a kill, when hurt, by rank, first or last
  rare [--side player]             things few characters do, and pairs nobody has: fresh ground
  counts                           from which ranks, on whom, how many move or stun, game by game
OUR FACTIONS AND THE CARDS
  faction <name>                   for one of our 12 factions: characters, groups, items, cards
  cards | pairs | threes | around | same_decks | ideas ...     the card library's own questions (corpus/asking-the-library.md)
Options: --side player|enemy, --game dd (dd dd2 br ir lok ce wa va), --more longer lists, --text with what each does.
Words: python3 tools/ask.py words. After changing this file or a list: python3 tools/ask.py test"""
import collections, difflib, itertools, os, re, signal, statistics as st, subprocess, sys
import lists
from lists import LIBRARY, SHORT, TAGGED

C = lists.db(); TAGS = set(lists.known_tags()); HERE = lists.HERE
SMALL = {'hit', 'strong_hit', 'many', 'luck', 'cost', 'cooldown', 'limited_uses', 'travel', 'light', 'loot', 'resist'}  # too common to say anything about a character
FIGHT = "kind='ability' and grp not in ('camp','path') and does!='?'"
JOBS = [('healer', 'heal heal_over_time revive', 'ally'), ('helper', 'strengthen cure remove_bad calm move_ally extra_action', 'ally'), ('guard', 'guard taunt', ''), ('marker', 'mark', 'enemy'), ('stunner', 'stun sleep hold', 'enemy'),
        ('poisoner', 'bleed blight burn frost', 'enemy'), ('mover', 'push pull shuffle swap', 'enemy'), ('weakener', 'weaken vulnerable blind later remove_good', 'enemy'), ('scarer', 'fear', 'enemy'), ('sweeper', 'many', 'enemy'),
        ('summoner', 'summon', ''), ('thief', 'steal copy control', ''), ('finisher', 'strong_hit execute', 'enemy'), ('avenger', 'riposte thorns', '')]
AGAINST = {  # by what the tags mean (corpus/games/FORMAT.md): what undoes or gets round it
    'guard': 'ignore_defence break_defence stun many push pull', 'taunt': 'many stun remove_good', 'block': 'ignore_defence break_defence remove_good bleed blight burn', 'armour': 'ignore_defence break_defence bleed blight burn', 'dodge': 'ignore_defence remove_good stun', 'hide': 'reveal many',
    'heal': 'execute stun', 'survive': 'execute', 'summon': 'many body', 'revive': 'body', 'body': 'body', 'riposte': 'stun bleed blight burn remove_good', 'thorns': 'bleed blight burn', 'strengthen': 'remove_good steal weaken', 'windup': 'stun push pull shuffle', 'stance': 'push pull stun',
    'rank_condition': 'push pull shuffle swap hold', 'bleed': 'cure remove_bad heal', 'blight': 'cure remove_bad heal', 'burn': 'cure remove_bad heal', 'mark': 'cure remove_bad guard hide', 'stun': 'cure remove_bad resist', 'push': 'hold resist step_forward', 'pull': 'hold resist step_back',
    'shuffle': 'hold resist step_forward step_back', 'fear': 'calm', 'many': 'guard block armour', 'strong_hit': 'block dodge guard weaken blind', 'weaken': 'remove_bad cure strengthen', 'vulnerable': 'remove_bad cure block guard', 'steal': 'resist', 'step_forward': 'push', 'step_back': 'pull hold', 'control': 'cure remove_bad resist'}
STATES = {'stun': 'stunn', 'mark': 'mark|combo', 'bleed': 'bleed', 'blight': 'blight|poison', 'burn': 'burn', 'hurt': r'hurt|below|low life|half life|wounded', 'weaken': 'weaken', 'guard': 'guard', 'hide': 'hidden|hiding', 'strengthen': 'strengthen|stronger one', 'push': r'moved|other rank', 'frost': 'frozen|chill|frost',
          'block': 'block|armou?r', 'body': r'\bbod(y|ies)|corpse', 'fear': 'frighten|afraid|stress|terrif', 'dodge': 'dodg'}

def q(sql, *a): return [dict(r) for r in C.execute(sql, a)]
def tagset(r): return set(r['tags'].split()) - {'-'}
def need(w): return set(TAGGED.get(w, w).split())
def cut(s, n): return s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + ' ..'
def ranks(r): return f"{r['froms']}>{r['reach'].replace('enemy:', 'e').replace('ally:', 'a').replace('anyone:', 'x')}{'*' if r['targets'] == 'all' else ''}" if r['kind'] == 'ability' else r['kind']
def brief(r):  # one short line: who / name, ranks (* = all at once), its tags; with --text what it does
    what = r['does'] if TEXT else ' '.join(t for t in r['tags'].split() if t != '-') if r['kind'] in ('ability', 'passive', 'effect') else cut(r['does'], 90)
    who = '' if r['who'] == '-' else r['who'] + ' / '
    return f"{r['game']} {who}{r['name']} {ranks(r)}: {what}"

def spread(rows, n, key=lambda r: r['game']):  # some of each game
    by = collections.OrderedDict()
    for r in rows: by.setdefault(key(r), []).append(r)
    return [r for t in itertools.zip_longest(*by.values()) for r in t if r][:n]
def tell(rows, n, title=None, show=brief):
    n = n * 5 if MORE else n
    if title: print(f"{title}: {len(rows)}" + (f', {n} shown' if len(rows) > n else ''))
    for r in spread(rows, n): print('  ' + show(r))

def where(sql, args):
    for k, col in (('side', 'side'), ('game', 'game'), ('kind', 'kind')):
        if k in OPT: sql += f' and {col}=?'; args.append(OPT[k])
    return sql, args
def abilities(extra='1'):
    sql, a = where(f'select * from thing where {FIGHT} and {extra}', []); return q(sql, *a)
def people(rows=None):  # (game, side, who): abilities
    out = collections.OrderedDict()
    for r in rows if rows is not None else abilities(): out.setdefault((r['game'], r['side'], r['who']), []).append(r)
    return out
CHAR = {(r['game'], r['side'], r['name']): r for r in q("select * from thing where kind='character'")}
def group(k): return CHAR[k]['grp'] if k in CHAR else '-'
def name(k): return f'{k[0]} {k[2]}'
def kit(k, rs):  # one line for a whole character
    j = jobs_of(rs); return f"{name(k)} ({k[1]}): {', '.join(j) or 'plain hitter'}" + (f" | {cut(CHAR[k]['does'], 90)}" if k in CHAR and CHAR[k]['does'] != '?' else '')
def jobs_of(rs):
    n = collections.Counter(j for r in rs for j, tags, on in JOBS if set(tags.split()) & tagset(r) and (not on or on in r['reach'] or r['reach'] in '-?')); return [j for j, _ in n.most_common(4)]

def person(text):
    g, _, n = text.partition(':') if text.split(':')[0] in SHORT.values() else (OPT.get('game', ''), '', text); all_ = people(q(f'select * from thing where {FIGHT}'))
    hit = [k for k in all_ if (not g or k[0] == g) and OPT.get('side', k[1]) == k[1]]
    found = [k for k in hit if k[2].lower() == n.lower()] or [k for k in hit if n.lower() in k[2].lower()]
    if not found: sys.exit(f'no character "{text}"; near: ' + ', '.join(difflib.get_close_matches(n, {k[2] for k in hit}, 5, .5)))
    found.sort(key=lambda k: -sum(r['froms'] not in '-?' for r in all_[k]))  # the best known one first
    if len(found) > 1: print('(also ' + ', '.join(f'{k[0]}:{k[2]}' for k in found[1:6]) + ')')
    return found[0], all_[found[0]]

def find(words):
    sql, a = where('select * from thing where 1', []); rows = q(sql, *a)
    if not words and not set(OPT) & {'kind', 'who', 'group', 'from', 'on'}: sys.exit('find what?')
    def fits(w, r): return bool(need(w) & tagset(r)) if w in TAGS or w in TAGGED else re.search(re.escape(w), ' '.join((r['name'], r['who'], r['grp'], r['does'])), re.I)
    def reach(r):
        side, _, rank = OPT['on'].partition(':'); return any(p.split(':')[0] in (side, 'anyone' if side != 'self' else side) and rank in p.partition(':')[2] for p in r['reach'].split('+'))
    rows = [r for r in rows if all(fits(w, r) for w in words) and OPT.get('from', '') in r['froms'] and ('on' not in OPT or reach(r)) and OPT.get('group', '').lower() in r['grp'].lower() and OPT.get('who', '').lower() in r['who'].lower()]
    tell(rows, 12, ' + '.join(words) or 'found')

def show(names):
    for n in names:
        g, _, x = n.partition(':') if n.split(':')[0] in SHORT.values() else (OPT.get('game', ''), '', n); rows = q('select * from thing where (lower(name)=? or (lower(who)=? and kind in ("ability","passive"))) and (?="" or game=?) order by game, kind!="character", id', x.lower(), x.lower(), g, g)
        if not rows: print(f'nothing called "{x}"; near: ' + ', '.join(difflib.get_close_matches(x, {r['name'] for r in q('select name from thing')}, 5, .6)))
        games = list(dict.fromkeys(r['game'] for r in rows))
        for r in rows[:60 if MORE else 24]: print(f"{r['game']} {r['who'] + ' / ' if r['kind'] not in ('character', 'item') and r['who'] != '-' else ''}{r['name']} {ranks(r)}: {r['does']}" + (f" | {r['numbers']}" if r['numbers'] not in '-?' else ''))
        if len(rows) > 24 and not MORE: print(f'({len(rows)} in all, games {" ".join(games)}: name one, as {games[0]}:{x})')

def like(args):
    rows = [r for r in q(f'select * from thing where {FIGHT}')]; me = [r for r in rows if r['name'].lower() == args[0].split(':')[-1].lower() and (':' not in args[0] or r['game'] == args[0].split(':')[0])]
    if not me: sys.exit(f'no ability "{args[0]}"')
    me = me[0]; df = collections.Counter(t for r in rows for t in tagset(r)); w = lambda ts: sum((len(rows) / df[t]) ** .5 for t in ts); mine = tagset(me); print(brief(me))
    def score(r): return w(mine & tagset(r)) / (w(mine | tagset(r)) or 1) + .15 * (r['froms'] == me['froms']) + .15 * (r['reach'] == me['reach'])
    out = sorted((r for r in rows if r is not me and r['who'] != me['who'] and mine & tagset(r) and OPT.get('side', r['side']) == r['side']), key=score, reverse=True)[:60]
    tell(sorted(out[:30], key=score, reverse=True), 10, 'Most like it')

def covers(rs, ns): return len(ns) <= len(rs) < 40 and any(all(n & tagset(r) for n, r in zip(ns, p)) for p in itertools.permutations([r for r in rs if any(n & tagset(r) for n in ns)], len(ns)))
def kits(words):
    ns = [need(w) for w in words]; got = [(k, rs) for k, rs in people().items() if covers(rs, ns)]; print(f"{' + '.join(words)}, each by another ability: {len(got)} characters")
    for k, rs in spread(got, 30 if MORE else 7, lambda x: x[0][0]):
        print('  ' + kit(k, rs)); print('     ' + '; '.join(f"{r['name']} {ranks(r)} {' '.join(sorted(tagset(r)))}" for r in rs if set().union(*ns) & tagset(r)))

def profile(rs): return set().union(*map(tagset, rs)) - SMALL
def twins(args):
    k, rs = person(' '.join(args)); every = people(q(f'select * from thing where {FIGHT}')); prof = {x: profile(v) for x, v in every.items()}; df = collections.Counter(t for p in prof.values() for t in p)
    w = lambda ts: sum((len(prof) / df[t]) ** .5 for t in ts); print(kit(k, rs)); mine = prof[k]
    best = sorted((x for x in prof if x[2] != k[2] and mine & prof[x] and OPT.get('side', x[1]) == x[1]), key=lambda x: -w(mine & prof[x]) / w(mine | prof[x]))[:40]
    for x in spread(best, 40 if MORE else 6, lambda x: x[0]): print(f"  {kit(x, every[x])}\n     shares: {' '.join(sorted(mine & prof[x], key=lambda t: df[t])[:9])}")

def together(args):
    every = {k: profile(v) for k, v in people().items()}; n0 = need(args[0]); mine = [k for k in every if every[k] & n0]; allc, here = collections.Counter(t for v in every.values() for t in v), collections.Counter(t for k in mine for t in every[k] - n0)
    print(f'{len(mine)} of {len(every)} characters: {args[0]}. More often than others they also:'); rate = {}
    for t in here:
        if here[t] >= max(3, len(mine) // 25) and len({k[0] for k in mine if t in every[k]}) >= 3: rate[t] = here[t] / len(mine) / (allc[t] / len(every))
    for t, x in sorted(rate.items(), key=lambda i: -i[1])[:40 if MORE else 10]:
        if x > 1.1: print(f"  {t} x{x:.1f} ({here[t]}): " + ', '.join(name(k) for k in spread([k for k in mine if t in every[k]], 4, lambda k: k[0])))

def reaches(rs, rank): return [r for r in rs for p in r['reach'].split('+') if p.split(':')[0] in ('enemy', 'anyone') and rank in p.partition(':')[2] and tagset(r) & {'hit', 'strong_hit'}]
def ranks_of(args):
    k, rs = person(' '.join(args)); known = [r for r in rs if r['froms'] not in '-?']; print(kit(k, rs))
    if not known: print('  its ranks are not known'); return
    for p in '1234': print(f"  from {p}: {len([r for r in known if p in r['froms']])} of {len(known)}: {', '.join(r['name'] for r in known if p in r['froms']) or 'nothing'}")
    print('  hits rank ' + ', '.join(f"{p}: {len(set(r['name'] for r in reaches(known, p)))}" for p in '1234') + '; moves itself: ' + (', '.join(r['name'] for r in rs if tagset(r) & {'step_forward', 'step_back'}) or 'never'))

def beat(args):
    k, rs = person(' '.join(args)); print(kit(k, rs)); c = CHAR.get(k); known = [r for r in rs if r['froms'] not in '-?']
    if known:
        n = {p: [r for r in known if p in r['froms']] for p in '1234'}; print('  can do nothing from rank: ' + (', '.join(p for p in n if not n[p]) or 'never stuck') + '; does least from: ' + min(n, key=lambda p: len(n[p])))
    if c:
        res = {}
        for m in re.finditer(r'(stun|poison|blight|bleed(?:ing)?|burn|fire|disease|mov(?:e|ing)|debuff|weakening|ice|nature|air)(?: resist)? (-?\d+|immune)', c['numbers'].lower()): res[m.group(1)] = 999 if m.group(2) == 'immune' else int(m.group(2))
        if res: print('  resists least: ' + ', '.join(f'{a} {b}' for a, b in sorted(res.items(), key=lambda x: x[1])[:3]) + '; most: ' + ', '.join(f"{a} {'immune' if b == 999 else b}" for a, b in sorted(res.items(), key=lambda x: -x[1])[:2]))
    ps = q("select * from thing where kind='passive' and game=? and who=?", k[0], k[2])
    for t in sorted(set().union(*map(tagset, rs + ps)) & set(AGAINST) - {'many', 'strong_hit', 'mark', 'stun', 'bleed', 'blight', 'burn', 'fear', 'weaken', 'vulnerable', 'push', 'pull'}): print(f'  has {t}: try {AGAINST[t]}')

def pools():
    out = collections.OrderedDict()
    for k, rs in people(q(f"select * from thing where {FIGHT} and side='enemy'")).items():
        if group(k) != '-' and OPT.get('game', k[0]) == k[0]: out.setdefault((k[0], group(k)), {})[k] = rs
    return out
def signature(ks, base, total):  # what a group does more than other enemies of its game
    c = collections.Counter(t for rs in ks.values() for t in profile(rs)); return [t for t, n in sorted(c.items(), key=lambda i: -(i[1] / len(ks)) ** 2 / (base[i[0]] / total)) if n > 1 or len(ks) < 3][:5]
def base_of(ps, game): b = [profile(rs) for (g, _), ks in ps.items() if g == game for rs in ks.values()]; return collections.Counter(t for s in b for t in s), len(b)
def groups(args):
    n0, found = need(args[0]), []; ps = pools(); base = {g: base_of(ps, g) for g in {g for g, _ in ps}}
    for (g, n), ks in ps.items():
        do = [k for k, rs in ks.items() if any(n0 & tagset(r) for r in rs)]
        if len(ks) >= 3 and (len(do) >= 2 or do and len(ks) <= 4): found.append((len(do) / len(ks), g, n, ks, do))
    print(f'groups where {args[0]} is common: {len(found)}')
    for _, g, n, ks, do in spread(sorted(found, key=lambda f: -f[0]), 40 if MORE else 8, lambda f: f[1]): print(f"  {g} {n}: {len(do)} of {len(ks)} ({', '.join(k[2] for k in do[:4])}). Most its own: {' '.join(signature(ks, *base[g]))}")
def one_group(args):
    g = SHORT.get(args[0], args[0]); OPT.pop('game', 0); ps = {k: v for k, v in pools().items() if k[0] == g}
    if not ps: sys.exit('games: ' + ' '.join(SHORT.values()))
    base = base_of(ps, g)
    for (_, n), ks in ps.items():
        if len(args) == 1:
            if len(ks) > 1: print(f"{n} ({len(ks)}): {' '.join(signature(ks, *base))}")
        elif args[1].lower() in n.lower():
            print(f"{n}: most its own: {' '.join(signature(ks, *base))}")
            for k, rs in ks.items(): print(f"  {k[2]}: {', '.join(jobs_of(rs)) or 'plain hitter'}: " + '; '.join(f"{r['name']} {ranks(r)}" + (f": {r['does']}" if TEXT else '') for r in rs))
def fights(args):
    rows = [(l.split('\t')[0].split(' | '), int(l.split('\t')[1])) for l in open(os.path.join(HERE, '..', 'corpus', 'fights-darkest-dungeon-2.tsv'), encoding='utf-8') if l[0] != '#' and '\t' in l and not l.startswith('members')]
    every = {k[2]: rs for k, rs in people(q(f"select * from thing where {FIGHT} and side='enemy' and game='dd2'")).items()}; job = {n: (jobs_of(rs) or ['hitter'])[0] for n, rs in every.items()}
    if args:
        low, known = args[0].split(':')[-1].lower(), sorted({m for r, _ in rows for m in r}); rows = [r for r in rows if any(m.lower() == low for m in r[0])]
        if not rows: sys.exit(f'no fight with "{args[0]}"; known: ' + ', '.join(known))
        print(f"{args[0]}: {len(rows)} different fights; in rank " + ', '.join(f'{p + 1}: {n}' for p, n in sorted(collections.Counter(p for r, _ in rows for p, m in enumerate(r) if m.lower() == low).items())))
        print('  beside: ' + ', '.join(f"{m} ({', '.join(jobs_of(every.get(m, [])))}) {n}" for m, n in collections.Counter(m for r, _ in rows for m in set(r) if m.lower() != low).most_common(30 if MORE else 8)))
    else:
        print(f"{len(rows)} different fights; size " + ', '.join(f'{k}: {v}' for k, v in sorted(collections.Counter(len(r) for r, _ in rows).items())) + f"; with two or more of the same enemy: {100 * sum(len(set(r)) < len(r) for r, _ in rows) // len(rows)}%; different kinds of enemy: " + ', '.join(f'{k}: {v}' for k, v in sorted(collections.Counter(len(set(r)) for r, _ in rows).items())))
        print('  main job by rank: ' + '; '.join(f"{p + 1}: " + ', '.join(f'{j} {n}' for j, n in collections.Counter(job.get(r[p], '?') for r, _ in rows if len(r) > p).most_common(4)) for p in range(4)))
    for r, _ in sorted(rows, key=lambda r: (-len(set(r[0])), -r[1]))[:30 if MORE else 6]: print('  ' + ' | '.join(r))
def jobs(args):
    if args: OPT['game'] = SHORT.get(args[0], args[0])
    ps = pools(); tot, per = collections.Counter(), collections.Counter(); print('jobs in enemy groups of 3 to 14, bosses left out (share of groups that have it, and of its members)')
    ps = {k: v for k, v in ps.items() if 3 <= len(v) <= 14 and 'boss' not in k[1].lower()}; size = sum(map(len, ps.values()))
    for ks in ps.values():
        js = [set(jobs_of(rs)) for rs in ks.values()]; tot.update(set().union(*js)); per.update(j for s in js for j in s)
    for j, n in tot.most_common(): print(f'  {j}: {100 * n // len(ps)}% of groups, {100 * per[j] // size}% of members')
    pair = collections.Counter(p for ks in ps.values() for p in itertools.combinations(sorted({j for rs in ks.values() for j in jobs_of(rs)}), 2)); print('  together more than chance: ' + ', '.join(f'{a}+{b}' for (a, b), n in sorted(pair.items(), key=lambda i: -i[1] * len(ps) / tot[i[0][0]] / tot[i[0][1]]) if n >= 4)[:400])

GAIN = r'(?:harder|stronger|more|surer|only|always|also|if|when|while|against|on an?|onto|for each|per|spends|uses up|bigger|extra|better|cannot miss)'
def gains(r, pat): return re.search(rf'{GAIN}\b[^;.:]{{0,45}}(?:{pat})|(?:{pat})[^;.:]{{0,25}}(?:take|takes|hit harder|is hit harder)', re.sub(r'(?i)better: ', '', r['does']), re.I) and not re.search(rf'chance (?:that|to|of)[^;.]{{0,20}}(?:{pat})|resist|(?:ends|not|cannot be|has not been|be) (?:when |been )?moved', r['does'], re.I)
def feeds(args):
    a, b = need(args[0]), need(args[1]); n = 6 if MORE else 2; ps = {} if OPT.get('side') == 'player' else pools()
    if OPT.get('side') != 'enemy':
        for k, rs in people(q(f"select * from thing where {FIGHT} and side='player'")).items():
            if OPT.get('game', k[0]) == k[0]: ps.setdefault((k[0], "player's side"), {})[k] = rs
    got = []
    for key, ks in ps.items():
        do = [r for rs in ks.values() for r in rs if a & tagset(r)]; use = [r for rs in ks.values() for r in rs if b & tagset(r) and r not in do]
        if do and use and {r['who'] for r in do} | {r['who'] for r in use} != {do[0]['who']}: got.append((key, do, use))
    print(f'groups where one does {args[0]} and another {args[1]}: {len(got)}'); short = lambda rs: ', '.join(f"{r['who']} / {r['name']}" for r in rs[:n]) + (f' +{len(rs) - n}' if len(rs) > n else '')
    for (g, nm), do, use in spread(got, 40 if MORE else 8, lambda x: x[0][0]): print(f'  {g} {nm}: {short(do)} > {short(use)}')
def profits(args):
    pat = STATES.get(args[0], re.escape(args[0])); global TEXT; TEXT = True
    sql, a = where("select * from thing where kind in ('ability','passive','item')" if 'kind' not in OPT else 'select * from thing where 1', []); tell([r for r in q(sql, *a) if gains(r, pat)], 12, f'gains by {args[0]}', lambda r: cut(brief(r), 170))
def combo(args):
    kits(args[:2]); print()
    for ask in (['pairs'] + args[:2], ['pairs'] + args[1::-1], ['cards'] + args[:2]):  # the other way round, or both on one card, when no pair is proven
        if library(ask): return
def counters(args):
    ts = [t for t in need(args[0]) if t in AGAINST]
    if not ts: sys.exit('no counters written for this word; known: ' + ' '.join(AGAINST))
    for t in dict.fromkeys(x for t in ts for x in AGAINST[t].split()):
        rows = [r for r in abilities() if t in tagset(r)]; pat = STATES.get(args[0]); sharp = [r for r in rows if pat and re.search(pat, r['does'])] or rows
        print(f"{t} ({len(rows)}): " + '; '.join(brief(r).split(':')[0] for r in spread(sharp, 4)))

def price(args):
    n0 = need(args[0]); print(f'{args[0]}: damage against the same character\'s usual hit, one target, in the middle (abilities)')
    for side in ('player', 'enemy'):
        for g in SHORT.values():
            rs = [r for r in q(f"select * from thing where {FIGHT} and side=? and game=? and rel is not null and targets in ('one','-','?')" if 'many' not in n0 else f'select * from thing where {FIGHT} and side=? and game=? and rel is not null', side, g)]
            w, o = [r['rel'] for r in rs if n0 & tagset(r)], [r['rel'] for r in rs if not n0 & tagset(r)]
            if len(w) >= 4 and len(o) >= 4: print(f'  {g} {side}: {100 * st.median(w) / st.median(o):.0f}% of a hit without it ({len(w)})')
    rows = [r for r in abilities() if n0 & tagset(r)]; rest = [r for r in abilities() if not n0 & tagset(r)]; lim = lambda rs: 100 * sum(bool(tagset(r) & {'cooldown', 'limited_uses', 'cost'} or r['cooldown'] or r['uses']) for r in rs) // max(1, len(rs))
    print(f'  has to wait, runs out or is paid for: {lim(rows)}% of them, {lim(rest)}% of others')
def stats(args):
    if args: OPT['game'] = SHORT.get(args[0], args[0])
    for g in [OPT['game']] if 'game' in OPT else SHORT.values():
        for side in [OPT['side']] if 'side' in OPT else ('player', 'enemy'):
            line = []
            for col, kind in (('life', 'character'), ('speed', 'character'), ('damage', 'ability')):
                rs = q(f"select {col}, damage, rel from thing where kind=? and game=? and side=? and {col} is not null and {col}<900", kind, g, side); share = col == 'damage' and 2 * sum(r['rel'] == r['damage'] for r in rs) > len(rs)
                v = sorted(r[col] for r in rs if col != 'damage' or (r['rel'] == r['damage']) == share)
                if len(v) >= 5: line.append(f'{col}{" (share)" if share else ""} {v[len(v) // 10]:g} / {st.median(v):g} / {v[-len(v) // 10]:g} ({len(v)})')
            if line: print(f"{g} {side}: {'; '.join(line)}")
    print('low / usual / high (how many known); share = times the character\'s own strength')
def whens(args):
    for t in ('hurt_condition', 'kill_condition', 'ally_condition', 'rank_condition', 'first_last', 'riposte', 'windup'):
        sql, a = where('select * from thing where 1', []); rows = [r for r in q(sql, *a) if t in tagset(r) and r['kind'] in ('ability', 'passive', 'item') and (not args or need(args[0]) & tagset(r))]
        if rows: print(f'{t}: {len(rows)}'); [print('  ' + cut(f"{r['game']} {r['who'] + ' / ' if r['who'] != '-' else ''}{r['name']}: {r['does']}", 150)) for r in spread(rows, 20 if MORE else 3)]
def rare(args):
    every = {k: profile(v) for k, v in people().items()}; c = collections.Counter(t for v in every.values() for t in v); print('done by few: ' + ', '.join(f"{t} {n} ({name(next(k for k in every if t in every[k]))})" for t, n in sorted(c.items(), key=lambda i: i[1])[:25 if MORE else 10]))
    pc = collections.Counter(p for v in every.values() for p in itertools.combinations(sorted(v), 2)); common = [t for t, n in c.most_common(40) if t in AGAINST or t in {x for _, ts, _ in JOBS for x in ts.split()}]
    none = [(c[a] * c[b] / len(every), a, b, pc[a, b]) for a, b in itertools.combinations(sorted(common), 2) if pc[a, b] <= c[a] * c[b] / len(every) / 3]
    print('hardly ever on one character (expected by chance, found): ' + ', '.join(f'{a}+{b} ({e:.0f}, {n})' for e, a, b, n in sorted(none, reverse=True)[:40 if MORE else 14]))
def counts(args):
    for side in ('player', 'enemy'):
        print(f'{side}: known | from 4,3,2,1 ranks % | several, moves user, moves others, own side, stuns %')
        for g in SHORT.values():
            mine = q("select * from thing where kind='ability' and grp not in ('camp','path') and name!='?' and side=? and game=?", side, g); a = [r for r in mine if r['froms'] not in '-?']
            if len(a) < 20: print(f'  {g} {len(a)}/{len(mine)} too few'); continue
            p = lambda f: round(100 * sum(map(bool, map(f, a))) / len(a)); n = collections.Counter(len(r['froms']) for r in a)
            print(f"  {g} {len(a)}/{len(mine)} | {' '.join(str(round(100 * n[k] / len(a))) for k in (4, 3, 2, 1))} | {p(lambda r: r['targets'] in ('all', '2', '3', '4'))} {p(lambda r: tagset(r) & {'step_forward', 'step_back'})} {p(lambda r: tagset(r) & {'push', 'pull', 'shuffle', 'swap', 'move_ally'})} {p(lambda r: r['reach'].startswith(('ally', 'self')))} {p(lambda r: 'stun' in tagset(r))}")

def faction(args):
    for l in open(os.path.join(HERE, '..', 'corpus', 'factions-in-tags.tsv'), encoding='utf-8'):
        c = l.rstrip('\n').split('\t')
        if c[0].lower() == args[0].lower(): heart, also, lib = (x.split() for x in c[1:4]); break
    else: sys.exit('factions: ' + ', '.join(l.split('\t')[0] for l in open(os.path.join(HERE, '..', 'corpus', 'factions-in-tags.tsv')) if l[0] not in '#f'))
    core, more = set(heart), set(heart + also); print(f"{args[0]}: {' '.join(heart)}; and {' '.join(also)}"); every = people(q(f'select * from thing where {FIGHT}'))
    for side in ('player', 'enemy'):
        rank = sorted((k for k in every if k[1] == side and core & profile(every[k]) | core & set().union(*map(tagset, every[k]))), key=lambda k: -sum(2 * len(core & tagset(r)) + len(more & tagset(r)) for r in every[k]) / (len(every[k]) + 1) - len(more & set().union(*map(tagset, every[k]))) / 2)
        print({'player': 'heroes most like it', 'enemy': 'enemies most like it'}[side])
        for k in spread(rank[:40], 15 if MORE else 5, lambda k: k[0]): print(f"  {name(k)}: " + '; '.join(f"{r['name']} {ranks(r)} {' '.join(sorted(more & tagset(r)))}" for r in every[k] if more & tagset(r)))
    for w in heart[:2]: groups([w])
    items = [r for r in q("select * from thing where kind='item'") if core & tagset(r)]; tell([r for r in items if len(more & tagset(r)) > 1] or items, 6, 'items')
    for w in lib[:2]: library(['threes', w], 2)

def library(args, n=6):
    """the card library's answer, cut short: each card's first words, the first few answers"""
    words = [LIBRARY.get(a, a) if args[0] in ('pairs', 'threes', 'cards') else a for a in args[1:]]; out = subprocess.run([sys.executable, os.path.join(HERE, 'library.py'), args[0]] + words + (['--all'] if MORE else []), capture_output=True, text=True); lines = out.stdout.splitlines() or [out.stderr.strip()[-300:]]
    print('cards, ' + ' '.join([args[0]] + words) + ': ' + lines[0]); blocks = '\n'.join(lines[1:]).split('\n\n')
    if args[0] in ('cards', 'ideas'): blocks = lines[1:]
    else: blocks = [b for b in blocks if b.strip() and not b.startswith('(')]
    n = n * 5 if MORE else n * 2 if args[0] in ('cards', 'ideas') else n
    for b in blocks[:n]:
        for l in b.splitlines()[:20]:
            if l.strip(): print(l if TEXT else '  ' + cut(l.strip(), 110))
    if len(blocks) > n: print(f'  ({n} of {len(blocks)}; --more, --text for whole cards)')
    return not re.match(r'0 ', lines[0])

def test():  # every question named in corpus/asking.md answers, and shortly
    import shlex; bad = 0; seen = set()
    for l in open(os.path.join(HERE, '..', 'corpus', 'asking.md'), encoding='utf-8'):
        for c in re.findall(r'`((?:' + '|'.join(re.findall(r'^  (\w+)', __doc__, re.M)) + r'|cards|pairs|threes|around|same_decks|ideas) [^`<]+|stats|counts|jobs|fights|rare)`', l):
            r = subprocess.run([sys.executable, os.path.abspath(__file__)] + shlex.split(c), capture_output=True, text=True); seen.add(c.split()[0]); n = len(r.stdout)
            if r.returncode or n < 25 or n > 6000: bad += 1; print(f'BAD {c}: exit {r.returncode}, {n} characters {r.stderr[-200:]}')
    left = set(re.findall(r'^  (\w+)', __doc__, re.M)) - seen - {'cards'}; print(f"{'FAIL' if bad or left else 'PASS'} {len(seen)} questions tried" + (f"; not in corpus/asking.md: {', '.join(left)}" if left else '')); sys.exit(bool(bad or left))

def main(a):
    global TEXT, MORE, OPT; TEXT, MORE, OPT = '--text' in a, '--more' in a, {}; a = [x for x in a if x not in ('--text', '--more')]
    for k in ('kind', 'side', 'from', 'on', 'game', 'who', 'group'):
        if '--' + k in a: i = a.index('--' + k); OPT[k] = a[i + 1]; del a[i:i + 2]
    if 'game' in OPT: OPT['game'] = SHORT.get(OPT['game'], OPT['game'])
    ask = {'find': (find, 0), 'show': (show, 1), 'like': (like, 1), 'kits': (kits, 2), 'twins': (twins, 1), 'together': (together, 1), 'ranks': (ranks_of, 1), 'fights': (fights, 0), 'beat': (beat, 1), 'groups': (groups, 1), 'group': (one_group, 1), 'jobs': (jobs, 0), 'feeds': (feeds, 2),
           'profits': (profits, 1), 'combo': (combo, 2), 'counters': (counters, 1), 'price': (price, 1), 'stats': (stats, 0), 'whens': (whens, 0), 'rare': (rare, 0), 'counts': (counts, 0), 'faction': (faction, 1)}
    if not a: sys.exit(__doc__)
    if a[0] == 'words': print(open(os.path.join(lists.LISTS, 'FORMAT.md'), encoding='utf-8').read().split('## Tags')[1].strip()); print('plain words too: ' + ' '.join(TAGGED)); return
    if a[0] == 'test': return test()
    if a[0] == 'sql': [print(' | '.join(map(str, tuple(r)))) for r in C.execute(a[1]).fetchmany(200 if MORE else 40)]; return
    if a[0] in ('cards', 'pairs', 'threes', 'around', 'same_decks', 'ideas', 'proven'): library(a); return
    if a[0] not in ask or len(a) - 1 < ask[a[0]][1]: sys.exit(__doc__)
    if a[0] in ('kits', 'together', 'groups', 'feeds', 'combo', 'price', 'counters'):
        bad = [w for w in a[1:] if w not in TAGS and w not in TAGGED]
        if bad: sys.exit(f"not a word of the lists: {' '.join(bad)}; near: {', '.join(difflib.get_close_matches(bad[0], TAGS | set(TAGGED), 4, .4))}; all: ask.py words")
    ask[a[0]][0](a[1:])

if __name__ == '__main__': signal.signal(signal.SIGPIPE, signal.SIG_DFL); main(sys.argv[1:])
