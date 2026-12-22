#!/usr/bin/env python3
"""The only way a hero, an enemy or their abilities get into the game. The steps and the owner's rules: ../unit-design.md, ../design.md.

  python3 tools/design.py status                    where each faction stands and what is missing
  python3 tools/design.py look <Faction> [question] step 1: asks every question of the step and keeps the answers in design/<Faction>/look.txt; more questions one by one: look Collision find push --kind ability
  python3 tools/design.py cards <Faction>           step 2: puts under each ability of draft.txt a card of real decks; refuses when players never play such things together
  python3 tools/design.py draft <Faction>           step 2: checks draft.txt line by line against the real abilities it is made of
  python3 tools/design.py test <Faction>            step 3: plays the fights; keeps the results only when every sign is good
  python3 tools/design.py name <Faction>            step 4: gives the names of names.txt, writes sheet.md for the owner
  python3 tools/design.py ok <Faction> "<words>"    step 5: the owner's yes, in his words, to the sheet he was sent; the faction enters the game
  python3 tools/design.py check [--deep [commit]]   everything again: rules, order in git, the game's list; deep also asks the questions and plays the fights again for what changed since that commit

draft.txt, only with the names H, E1..E5 and A, B, C (names come after the tests):
  hero H: life 28, alert 9
    A: 12 > foe 12: stun, hit 2
      from: br Crusader / Stunning Blow
      card: Arachnoid Sentry (runeterra)                    written by "cards"
      left out: weaken = we have it in B                    at most one thing of the real ability, with the reason
  enemy E1: stunner, life 12, alert 9
"""
import collections, hashlib, itertools, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lists, playtest as P
from playtest import VERBS, ON
HERE = os.path.dirname(os.path.abspath(__file__)); GAME = os.path.dirname(HERE); DESIGN = os.path.join(GAME, 'design')
FACTIONS = 'Arcanists Menders Legion Bastion Ascendants Collision Thieves Rotborn Reedstalkers Frostborn Devourers Growers'.split()
STEPS = ['look.txt', 'draft.txt', 'tests.json', 'sheet.md', 'ok.txt']; BENCH = 'a0f411348a294097e4115466f96b7d78536bf23237dcfa5e9e0d6844683066d2'

class No(Exception): pass
def need(ok, text):
    if not ok: raise No(text)
def path(f, name): return os.path.join(DESIGN, f, name)
def text(p, empty=''): return open(p, encoding='utf-8').read() if os.path.exists(p) else empty
def write(p, s): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(s)
def sha(*s): return hashlib.sha256('\0'.join(s).encode()).hexdigest()
def git(*a, ok=True):
    r = subprocess.run(['git', *a], cwd=GAME, capture_output=True, text=True, env={k: v for k, v in os.environ.items() if not k.startswith('GIT_')}); need(r.returncode == 0 or not ok, 'git ' + ' '.join(a[:3]) + ': ' + (r.stderr or r.stdout).strip()[:600]); return r.stdout if r.returncode == 0 else None
def bench():
    s = text(os.path.join(HERE, 'bench.txt')); need(sha(s) == BENCH, 'tools/bench.txt was changed: it is the fixed measure, and no way into the game'); return s
def blocks(s):   # {faction: its lines of units.txt}
    out, f = collections.OrderedDict(), None
    for l in s.splitlines():
        m = re.match(r'(hero|enemy) .+?: (\w+)', l)
        if m: f = m[2]
        if f and l.strip() and not l.startswith('#'): out[f] = out.get(f, '') + l + '\n'
    return out

# SECTION: LOOK -- step 1
def questions(f):   # what the step always asks; the words of the faction are those of corpus/factions-in-tags.tsv
    row = next(l.split('\t') for l in text(os.path.join(GAME, 'corpus/factions-in-tags.tsv')).splitlines() if l.startswith(f + '\t')); heart, also, cards = (x.split() for x in row[1:4]); a, b = heart[0], (heart + also)[1]
    q = [['faction', f], ['kits', a, b, '--side', 'player'], ['together', a], ['counters', a], ['price', a], ['groups', a], ['groups', b], ['feeds', a, b], ['jobs'], ['beat', '@top']]
    q += [['find', w, '--kind', 'ability', '--side', s, '--more'] for w in dict.fromkeys(heart + also[:4]) for s in ('player', 'enemy')] + [['threes', w] for w in cards[:2]] + [['pairs', cards[0], cards[1]]]
    return q
def ask(q): return subprocess.run([sys.executable, os.path.join(HERE, 'ask.py'), *q], capture_output=True, text=True, env={**os.environ, 'PYTHONHASHSEED': '0'}).stdout.rstrip()   # the same answer every time
def look(f, more):
    p = path(f, 'look.txt'); s = text(p)
    if more: need(s, f'first: design.py look {f}'); s += entry(more)
    else:
        need(not s, f'{f} was asked already; one more question: design.py look {f} <question>'); s = ''
        for q in questions(f):
            if q == ['beat', '@top']: m = re.search(r'^heroes most like it\n +(\w+) (.+?): ', s, re.M); q = ['beat', f'{m[1]}:{m[2]}']
            s += entry(q)
    write(p, s); save(f, 'look.txt', 'the libraries were asked'); print(entry(more) if more else f'asked {s.count(chr(10) + "$ ") + 1} questions: design/{f}/look.txt')
def entry(q):
    import shlex; a = ask(q) or '(the libraries have nothing)'; need(not a.startswith('Every question'), 'no such question: ' + ' '.join(q)); return '$ ' + shlex.join(q) + '\n' + a + '\n\n'
def look_ok(f, s, deep):
    asked = re.findall(r'^\$ (.+)$', s, re.M); import shlex
    for q in questions(f): need(q[0] == 'beat' and any(a.startswith('beat ') for a in asked) or shlex.join(q) in asked, f'{f}: step 1 was not done whole; not asked: {" ".join(q)}')
    if deep:
        for a in asked: need(entry(shlex.split(a)) in s, f'{f}: look.txt does not hold the real answer to: {a}')

# SECTION: DRAFT -- step 2: an ability is a real ability of a rank game, brought into our ranks and effects; nothing may be added to it
BECOMES = {'hit': 'hit pierce', 'strong_hit': 'hit pierce', 'drain': 'drain', 'bleed': 'burn', 'blight': 'burn', 'burn': 'burn', 'stun': 'stun', 'sleep': 'stun', 'push': 'push', 'pull': 'pull', 'step_forward': 'forward', 'step_back': 'back',
  'mark': 'mark', 'uses_mark': 'marked', 'guard': 'guard', 'taunt': 'taunt', 'riposte': 'answer', 'thorns': 'answer', 'hide': 'hide', 'block': 'block', 'armour': 'hard block', 'dodge': 'ward', 'heal': 'heal drain', 'heal_over_time': 'regen', 'survive': 'save',
  'strengthen': 'strong next', 'weaken': 'weak', 'blind': 'weak', 'vulnerable': 'soft', 'break_defence': 'soft', 'remove_good': 'strip', 'cure': 'cure', 'remove_bad': 'cure', 'steal': 'steal', 'self_harm': 'pay', 'windup': 'doom next', 'hold': 'root', 'later': 'late', 'sooner': 'soon',
  'ignore_defence': 'pierce', 'summon': 'summon', 'eat_ally': 'eat', 'swap': 'trade', 'move_ally': 'trade', 'control': 'infight'}
NOT_OURS = set('fear calm cost cooldown limited_uses luck resist loot light travel disease stance reveal body trap rank_effect flee transform copy extra_action frost revive shuffle rank_condition ally_condition hurt_condition kill_condition first_last execute'.split())
KINDS = {'strikes': 'hit pierce burn doom infight', 'upsets': 'push pull stun root late weak soft mark strip steal', 'moves': 'forward back trade', 'helps': 'heal regen strong next hard guard taunt answer hide block soon save cure ward summon eat pay'}
NOTHING_ALONE = {'strip', 'steal', 'cure'}   # do nothing when there is nothing to take: never the whole of an ability (rule 4)

def parse(f, s):
    units = []; u = a = None
    for n, l in enumerate(s.splitlines(), 1):
        if not l.strip() or l.startswith('#'): continue
        where = f'{f} draft.txt line {n}'
        m = re.match(r'(hero (H)|enemy (E[1-5])): (?:([a-z ]+), )?life (\d+), alert (\d+)$', l)
        if m: need(bool(m[2]) != bool(m[4]), f'{where}: a hero has no job, an enemy has one'); u = dict(id=m[2] or m[3], job=m[4] or '', life=int(m[5]), alert=int(m[6]), abilities=[]); units.append(u); continue
        m = re.match(r'  ([ABC]): ([1-4]+) > (.+?): (.+)$', l)
        if m: need(u, where); a = dict(id=m[1], start=m[2], on=m[3], text=m[4], left={}); u['abilities'].append(a); continue
        m = re.match(r'    (from|card|left out): (.+)$', l); need(m and a, f'{where}: not a line of a draft (names, remarks and the like do not belong here): {l.strip()[:60]}')
        if m[1] == 'left out': k = re.match(r'(\w+) = (.{8,})$', m[2]); need(k, f'{where}: left out: <tag> = <reason>'); a['left'][k[1]] = k[2]
        else: need(m[1] not in a, f'{where}: twice'); a[m[1]] = m[2]
    need([u['id'] for u in units] == ['H', 'E1', 'E2', 'E3', 'E4', 'E5'], f'{f}: a draft holds the hero H and the 5 enemies E1 to E5, all of them at once'); return units
def lines(f, units, name=lambda u, a=None: None):   # as units.txt has them
    o = ''
    for u in units:
        n = name(u['id']) or f'{f} {u["id"]}'; o += (f'hero {n}: {f}' if u['id'] == 'H' else f'enemy {n}: {f}, {u["job"]}') + f', life {u["life"]}, alert {u["alert"]}\n'
        for a in u['abilities']: o += f'  {name(u["id"], a["id"]) or a["id"]}: {a["start"]} > {a["on"]}: ' + re.sub(r'summon (E\d)', lambda m: 'summon ' + (name(m[1]) or f'{f} {m[1]}'), a['text']) + '\n'
    return o
def source(ref):
    m = re.match(r'(\w+) (.+?) / (.+)$', ref); need(m, f'from: <game> <who> / <ability>, not "{ref}"')
    r = [x for x in lists.db().execute("select who, name, froms, reach, targets, does, numbers, tags, side from thing where kind = 'ability' and game = ? and who = ? and name = ?", (m[1], m[2], m[3]))]; need(r, f'"{ref}" is no ability of the rank games'); return r[0]
def halves(d): return ''.join(sorted({'1' if x in '12' else '2' for x in d}))
def ours(d): return {x for x in (halves(d), ''.join(x for x in d if x in '12')) if x}   # four real ranks in our two: front half and back half, or ranks 1 and 2 as they are
def effects(a):
    t = P.read('hero H: X, life 1, alert 1\n' + ''.join(f'  {c}: {a["start"]} > {a["on"]}: {re.sub("summon E[0-9]", "summon H", a["text"])}\n' for c in 'ABC'))[0][0].abilities[0]; out = []
    for w, v, n, m, d in t['eff']: out += [(w, VERBS[v])] + ([(w, 'marked')] if m and VERBS[v] == 'hit' else []) + ([(w, 'drain')] if d else [])
    return out, t
def many(on): return ' all' in on or on in ('foes', 'friends', 'team')
def ability_ok(f, u, a, looked):
    what = f'{f} {u["id"]}.{a["id"]}'; hero = u['id'] == 'H'; need('from' in a, f'{what}: no "from:"; an ability is made of a real one'); s = source(a['from']); g, rest = a['from'].split(' ', 1); who, name = s['who'], s['name']
    need(re.search(r'(?:^| )' + re.escape(who) + r'(?: \(\w+\))? ?[/:].*?' + re.escape(name) + r'(?!\w)', looked, re.M), f'{what}: "{a["from"]}" is in none of the answers of step 1; ask first (design.py look {f} ...)')
    tags = set(s['tags'].split()); need('-' not in tags and s['froms'] not in ('?', '-') and s['reach'][:1] not in ('?', '-'), f'{what}: the ranks or effects of "{a["from"]}" are not known; take another')
    eff, t = effects(a); verbs = [v for _, v in eff]; ours_ = {x for x in tags if x in BECOMES}
    for v in verbs: need(any(v in BECOMES[x].split() for x in ours_), f'{what}: "{v}" is not in the real ability ({a["from"]}: {s["does"]}); nothing is added to what it does')
    gone = [x for x in sorted(ours_) if not set(BECOMES[x].split()) & set(verbs) and not (x == 'strong_hit' and 'hit' in tags)]
    if ('many' in tags) != many(a['on']): need('many' in tags, f'{what}: the real ability reaches one, not several'); gone.append('many')
    for x in a['left']: need(x in gone, f'{what}: "left out: {x}", but it is there or was never there')
    for x in gone: need(x in a['left'], f'{what}: the real ability also does "{x}"; do it too, or say why not with "left out: {x} = <reason>"')
    need(len(gone) <= 1, f'{what}: {len(gone)} things of the real ability are left out ({", ".join(gone)}); at most 1, or it is another ability')
    # ranks
    start = ours(s['froms']) if hero else {s['froms']}; need(a['start'] in start, f'{what}: works from {a["start"]}, the real one from {s["froms"]}: allowed {" or ".join(sorted(start))}')
    side, _, digits = s['reach'].partition(':'); digits = digits.split('+')[0].rstrip('*'); on = a['on'].split()
    if side == 'self': need(on[0] == 'me', f'{what}: the real one is for its user: "me"')
    elif side in ('ally', 'self+ally'): need(on[0] in ('own', 'friend', 'friends', 'team'), f'{what}: the real one is for its own side'); reach = ours(digits) if hero else {digits}; need(len(on) == 1 or not digits or on[1] in reach, f'{what}: reaches {on[1:]}, the real one {digits}')
    elif side == 'enemy': reach = {digits} if hero else ours(digits); need(on[0] == 'foes' and (digits == '1234' or not hero and len(halves(digits)) == 2) or on[0] == 'foe' and on[1] in reach, f'{what}: reaches {a["on"]}, the real one enemy ranks {digits}: allowed {" or ".join(sorted(reach))}')
    else: need(False, f'{what}: "{a["from"]}" works on places, not on somebody; take another')
    need(set(verbs) - NOTHING_ALONE - {'marked'}, f'{what}: does nothing when there is nothing to take away (rule 4: an ability stands alone)')
    return verbs, s
def essence(a):
    eff, t = effects(a); side = {'foe': 'foe', 'foes': 'foe', 'me': 'me'}.get(a['on'].split()[0], 'own'); return side, many(a['on']), tuple(sorted(set(eff)))
def draft_ok(f, everything, deep=False):
    s = text(path(f, 'draft.txt')); need(s, f'{f}: no draft'); units, looked = parse(f, s), text(path(f, 'look.txt')); need(looked, f'{f}: step 1 (look) comes before the draft'); games = collections.defaultdict(set)
    for u in units:
        n = len(u['abilities']); hero = u['id'] == 'H'; need(n == 3 if hero else 1 <= n <= 3, f'{f} {u["id"]}: {n} abilities'); need([a['id'] for a in u['abilities']] == list('ABC'[:n]), f'{f} {u["id"]}: abilities are A, B, C')
        kinds = []
        for a in u['abilities']:
            v, src = ability_ok(f, u, a, looked); games[u['id']].add(a['from'].split()[0]); main = [k for k, w in KINDS.items() if set(v) & set(w.split())]; kinds.append(frozenset(main))
        if n > 1: need(len(set(kinds)) > 1, f'{f} {u["id"]}: all its abilities do the same kind of thing (rule 1)')
        if hero: need(len(games['H']) >= 2, f'{f} H: all three abilities come from one game; at least 2'); need(any('1' in a['start'] and a['on'].split()[0] in ('foe', 'foes') for a in u['abilities']), f'{f} H: left alone in rank 1 he can do nothing to an enemy')
    need(len(set.union(*games.values()) - {'dd', 'dd2'}) >= 2, f'{f}: almost everything comes from Darkest Dungeon'); need(len({u['job'] for u in units[1:]}) == 5, f'{f}: two enemies with one job (rule 9)')
    for g, us in everything.items():
        for u in us:
            for a in u['abilities']:
                for v in units:
                    for b in v['abilities']:
                        if (g, u['id'], a['id']) == (f, v['id'], b['id']): continue
                        e = essence(b); plain = {x for x in e[2]} <= {(0, 'hit')}
                        need(a['from'] != b['from'], f'{f} {v["id"]}.{b["id"]} and {g} {u["id"]}.{a["id"]} are the same real ability'); need(plain or essence(a) != e, f'{f} {v["id"]}.{b["id"]} does the same as {g} {u["id"]}.{a["id"]} (rule 8)')
    need(sum(set(essence(a)[2]) <= {(0, 'hit')} for u in units for a in u['abilities']) <= 2, f'{f}: more than 2 plain hits (rule 8)')
    if deep: cards_ok(f, units)
    return units
def verbs_of(a): return [v for v in dict.fromkeys({'marked': 'mark', 'drain': 'heal'}.get(v, v) for _, v in effects(a)[0])]
def cards_ok(f, units):
    import design_cards as D
    for u in units:
        ids = []
        for a in u['abilities']:
            m = re.match(r'(.+) \((\w+)\)$', a.get('card', '')); need(m, f'{f} {u["id"]}.{a["id"]}: no card; design.py cards {f}'); i = D.library()[2].get((m[1].lower(), m[2])); need(i is not None, f'{f} {u["id"]}.{a["id"]}: no card "{a["card"]}" in the library'); need(D.fits(i, verbs_of(a)) >= .6, f'{f} {u["id"]}.{a["id"]}: the card "{a["card"]}" does something else'); ids.append(i)
        if len(ids) > 1:
            for i in ids: need(any(j != i and D.together(i, j) >= 3 for j in ids), f'{f} {u["id"]}: the card of one of its abilities is played with none of the others in 3 real decks: these things are not proven together')
def cards(f):
    import design_cards as D
    s = '\n'.join(l for l in text(path(f, 'draft.txt')).splitlines() if not l.startswith('    card: ')) + '\n'; units, used = parse(f, s), []; out, bad = {}, []
    for u in units:
        g = D.group([verbs_of(a) for a in u['abilities']], used)
        if not g: bad.append(f'{f} {u["id"]}: in no 3 real decks do players put these things together ({" + ".join("/".join(verbs_of(a)) for a in u["abilities"])}); take other abilities'); continue
        used += g
        for a, i in zip(u['abilities'], g): out[a['from']] = f'    card: {D.library()[0].name(i)} ({D.library()[0].game[i]})'
    need(not bad, '\n'.join(bad)); write(path(f, 'draft.txt'), re.sub(r'^    from: (.+)$', lambda m: m[0] + '\n' + out[m[1]], s, flags=re.M)); print('cards found for all')

# SECTION: TEST -- step 3, always against the fixed bench, so that a result means the same for every faction
SIGNS = dict(matters=4, used=8, team=5, plain=3, burden=10, random=45)   # in points of a hundred fights, or of a character's turns
def body(units): return json.dumps([[u['id'], u['job'], u['life'], u['alert'], [[a['id'], a['start'], a['on'], a['text']] for a in u['abilities']]] for u in units])
def stamp(f, units): return sha(f, body(units), text(P.SOURCE), text(os.path.join(HERE, 'playtest.py')), bench(), json.dumps(SIGNS))
def trial(f, units):
    old = blocks(bench()); old[f] = lines(f, units); t = P.Table(''.join(old.values()) ); H = f'{f} H'; r = {'hero': {}, 'family': {}}
    others = [u.name for u in t.heroes() if u.name != H]; gs = [g for x in t.families() for g in t.groups(x, 1)]; ps = [(H, o) for o in others]; a = P.fights(t, ps, gs); mine = sum(n for (w, _, _), n in a.used.items() if w == H)
    r['hero'] = dict(wins=round(a.won, 1), abilities={x['name']: dict(used=round(100 * sum(n for (w, y, _), n in a.used.items() if w == H and y == x['name']) / max(1, mine), 1), without=round(P.fights(t, ps, gs, without=(H, x['name'])).won, 1)) for x in t.units[t.id[H]].abilities})
    ps = [p for p in itertools.combinations(others, 2)][::5]; gs = t.groups(f, 2); F = r['family']; a = P.fights(t, ps, gs); F['together'] = round(a.won, 1); F['each for itself'] = round(P.fights(t, ps, gs, enemy=P.ALONE).won, 1); F['heroes at random'] = round(P.fights(t, ps, gs, hero=P.RANDOM).won, 1); F['enemies'] = {}
    for u in t.family(f):
        w, o = [g for g in gs if u.name in g], [g for g in gs if u.name not in g]; n = sum(k for (x, _, _), k in a.used.items() if x == u.name)
        F['enemies'][u.name.split()[-1]] = {'with': round(P.fights(t, ps, w).won, 1), 'only a plain hit': round(P.fights(t, ps, w, plain=u.name).won, 1), 'without': round(P.fights(t, ps, o).won, 1), 'used': {x['name']: round(100 * sum(k for (y, z, _), k in a.used.items() if y == u.name and z == x['name']) / max(1, n), 1) for x in u.abilities}}
    return r
def judge(f, r):
    h, F, S, bad = r['hero'], r['family'], SIGNS, []
    for a, x in h['abilities'].items():
        if h['wins'] - x['without'] < S['matters']: bad.append(f'H.{a} does not matter: heroes win {h["wins"]}% with it, {x["without"]}% without')
        if x['used'] < S['used']: bad.append(f'H.{a} is used in {x["used"]}% of his turns')
    if not 60 <= h['wins'] <= 96: bad.append(f'H wins {h["wins"]}%: outside 60 to 96')
    if not 55 <= F['together'] <= 93: bad.append(f'heroes win {F["together"]}% against the family: outside 55 to 93')
    if F['each for itself'] - F['together'] < S['team']: bad.append(f'no team: heroes win {F["together"]}% against it together, {F["each for itself"]}% when each fights for itself')
    if F['heroes at random'] > S['random']: bad.append('thinking does not pay')
    for e, x in F['enemies'].items():
        if x['only a plain hit'] - x['with'] < S['plain']: bad.append(f'{e} adds nothing: {x["with"]}% with its abilities, {x["only a plain hit"]}% with a plain hit')
        if x['with'] - x['without'] > S['burden']: bad.append(f'{e} weakens its own family: heroes win {x["with"]}% with it, {x["without"]}% without')
        for a, k in x['used'].items():
            if k < S['used']: bad.append(f'{e}.{a} is used in {k}% of its turns')
    return bad
def test(f):
    units = draft_ok(f, everything(), deep=True); need(git('show', f'HEAD:./design/{f}/draft.txt', ok=False) == text(path(f, 'draft.txt')), 'first: design.py draft ' + f); r = trial(f, units); bad = judge(f, r); print(json.dumps(r)); need(not bad, 'not good yet:\n  ' + '\n  '.join(bad))
    write(path(f, 'tests.json'), json.dumps(dict(of=stamp(f, units), results=r), indent=1) + '\n'); save(f, 'tests.json', 'the tests are good')
def tests_ok(f, units, deep):
    s = text(path(f, 'tests.json')); need(s, f'{f}: not tested'); j = json.loads(s); need(j['of'] == stamp(f, units), f'{f}: the draft, the fight or the bench changed after the tests; test again'); need(not judge(f, j['results']), f'{f}: the tests are not good')
    if deep: need(trial(f, units) == j['results'], f'{f}: tests.json does not hold the real results')
    return j['results']

# SECTION: NAMES AND SHEET -- step 4
def names(f, units):
    n = dict(re.match(r'(\S+) = (.+)$', l).groups() for l in text(path(f, 'names.txt')).splitlines() if l.strip()); want = [x for u in units for x in [u['id']] + [f'{u["id"]}.{a["id"]}' for a in u['abilities']]]; need(sorted(n) == sorted(want), f'{f} names.txt: a name for each of {", ".join(want)}'); return n
def namer(n): return lambda u, a=None: n[f'{u}.{a}' if a else u]
def words(f, units, n):   # what each ability does, in the words of the game's page
    t = P.read(lines(f, units, namer(n)))[0]; js = "const R=require('%s/src/rules.js');Object.assign(globalThis,{VERBS:R.VERBS,ON:R.ON});const [u,k]=JSON.parse(process.argv[1]);globalThis.DATA={units:k.map(name=>({name}))};const W=require('%s/src/words.js');console.log(JSON.stringify(u.map(a=>W.does(a))))" % (GAME, GAME)
    return iter(json.loads(subprocess.run(['node', '-e', js, json.dumps([[dict(on=ON[a['on'][0]], all=int('all' in a['on']), effects=a['eff']) for u in t for a in u.abilities], [u.name for u in t]])], capture_output=True, text=True, check=True).stdout))
def picture(a, hero):
    f = lambda r, k: ''.join('*' if str(i) in r else '_' for i in range(1, k + 1)); on = a['on'].split(); foe = on[0] in ('foe', 'foes'); r = on[1] if len(on) > 1 else '1234'; mine = f(a['start'], 2 if hero else 4); other = f(r, 4 if hero else 2) if foe else '_' * (4 if hero else 2); return (mine[::-1] + ' | ' + other) if hero else (other[::-1] + ' | ' + mine)
def sheet(f, units, r):
    n, long = names(f, units), {v: k.replace('_', ' ').title() for k, v in lists.SHORT.items()}; w = words(f, units, n); o = [f'# {f}: {n["H"]} and his enemies', '', f'Heroes win {r["family"]["together"]}% against this family, {r["family"]["each for itself"]}% when its enemies do not work together. Ranks: heroes left, enemies right, fronts at the bar.', '']
    for u in units:
        hero = u['id'] == 'H'; x = r['hero'] if hero else r['family']['enemies'][u['id']]; o += [f'## {n[u["id"]]}' + (f': hero, life {u["life"]}, alert {u["alert"]}' if hero else f': {u["job"]}, life {u["life"]}, alert {u["alert"]}'), '', (f'Any friend, any enemies: wins {x["wins"]}%.' if hero else f'Heroes win {x["with"]}% with it in the group, {x["only a plain hit"]}% if it could only hit.'), '']
        for a in u['abilities']:
            s = source(a['from']); g, rest = a['from'].split(' ', 1); o.append(f'- **{n[u["id"] + "." + a["id"]]}** `{picture(a, hero)}` {next(w)}' + (f' Without it he wins {x["abilities"][a["id"]]["without"]}%.' if hero else '')); o.append(f'  - Made of: {rest} ({long.get(g, g)}), {s["froms"]} > {s["reach"]}: {s["does"]}' + ''.join(f'. Left out, {k}: {v}' for k, v in a['left'].items())); o.append(f'  - Card: {a["card"]}')
        o.append('')
    return '\n'.join(o).rstrip() + '\n'
def name(f):
    units = draft_ok(f, everything()); r = tests_ok(f, units, False); need(git('show', f'HEAD:./design/{f}/tests.json', ok=False) == text(path(f, 'tests.json')), 'the tests are not saved'); write(path(f, 'sheet.md'), sheet(f, units, r)); save(f, 'names.txt sheet.md', 'ready for the owner'); print(f'send the owner design/{f}/sheet.md; push it')

# SECTION: OK -- step 5, and the game's list
def okay(f, said):
    units = draft_ok(f, everything()); s = text(path(f, 'sheet.md')); need(s == sheet(f, units, tests_ok(f, units, False)), f'{f}: the sheet is not what the draft and the tests say'); need(len(said.split()) >= 2 or said, 'his words'); git('fetch', '-q', 'origin', ok=False)
    need(git('show', f'origin/main:./design/{f}/sheet.md', ok=False) == s, f'{f}: this sheet was never pushed, so the owner cannot have seen it'); write(path(f, 'ok.txt'), agreed(s) + '\n' + said.strip() + '\n'); save(f, 'ok.txt', 'the owner said yes')
def agreed(s): return sha(re.sub(r'[\d.]+%', '%', s))   # what he agreed to: names, abilities, numbers and sources, not the win percentages
def approved(f): return os.path.exists(path(f, 'ok.txt'))
def game_list():
    old, o = blocks(bench()), '# Made by tools/design.py from the approved factions (design/), the stand-ins of the others (bench.txt) and items.txt. Never written by hand: the build refuses it.\n\n'
    for f in FACTIONS:
        if approved(f): need(text(path(f, 'ok.txt')).split('\n')[0] == agreed(text(path(f, 'sheet.md'))), f'{f}: the owner approved another sheet'); u = parse(f, text(path(f, 'draft.txt'))); o += lines(f, u, namer(names(f, u))) + '\n'
        else: o += old[f] + '\n'
    return o + text(os.path.join(HERE, 'items.txt'))

# SECTION: CHECK
def everything():
    out = {}
    for f in FACTIONS:
        if os.path.exists(path(f, 'draft.txt')):
            try: out[f] = parse(f, text(path(f, 'draft.txt')))
            except No: pass
    return out
def save(f, what, why):   # each step is its own commit, which proves the order; what came after it in an earlier round falls away
    was = approved(f); ps = [f'design/{f}/{w}' for w in what.split()]
    for later in STEPS[max(STEPS.index(w) for w in what.split() if w in STEPS) + 1:]:
        if os.path.exists(path(f, later)): os.remove(path(f, later)); ps += [f'design/{f}/{later}'] * bool(git('ls-files', '--', f'design/{f}/{later}').strip())
    if was or 'ok.txt' in what: write(P.UNITS, game_list()); ps.append('tools/units.txt')
    git('add', '-A', '--', *ps)
    if git('diff', '--cached', '--name-only', '--', *ps).strip(): git('commit', '-q', '-m', f'dungeon-coop design, {f}: {why}', '--', *ps)
def first(p): return (git('log', '--format=%H', '--diff-filter=A', '--reverse', '--', p) or '').split()[:1]
def last(p): return (git('log', '--format=%H', '-1', '--', p) or '').split()[:1]
def before(commit, p): return git('show', f'{commit}~1:./{p}', ok=False)
def order_ok(f):   # in git: asked before drafted, tested before named
    d = f'design/{f}/'; c = first(d + 'draft.txt')
    if c: need(before(c[0], d + 'look.txt'), f'{f}: drafted before or together with step 1')
    c = last(d + 'draft.txt')
    if c:
        looked = before(c[0], d + 'look.txt') or ''
        for u in parse(f, text(path(f, 'draft.txt'))):
            for a in u['abilities']: ability_ok(f, u, a, looked)
    c = first(d + 'names.txt')
    if c: need(before(c[0], d + 'tests.json'), f'{f}: named before it was tested (rule 7: the theme is never the source of a mechanic)')
def check(deep=False, since=None):
    need(text(P.UNITS) == game_list(), 'tools/units.txt is not what the design process made: a hero, enemy or item was written into it by hand'); us = everything()
    for f in sorted(os.listdir(DESIGN)) if os.path.isdir(DESIGN) else []:
        need(f in FACTIONS, f'design/{f}: no faction'); have = [os.path.exists(path(f, s)) for s in STEPS]; need(have == sorted(have, reverse=True), f'{f}: a step was skipped: {", ".join(s for s, h in zip(STEPS, have) if not h)} is missing'); need(set(os.listdir(os.path.join(DESIGN, f))) <= set(STEPS + ['names.txt']), f'design/{f}: a file that is no step')
        changed = deep and (since is None or bool((git('diff', '--name-only', since, '--', f'design/{f}', 'tools/design.py', 'tools/design_cards.py', ok=False) or 'x').strip())); look_ok(f, text(path(f, 'look.txt')), changed)
        if have[1]: units = draft_ok(f, us, deep=changed)
        if have[2]: r = tests_ok(f, units, changed)
        if have[3]: need(text(path(f, 'sheet.md')) == sheet(f, units, r), f'{f}: the sheet is not what the draft and the tests say')
        if deep: order_ok(f)
        if deep and since and have[4] and git('show', f'{since}:./design/{f}/ok.txt', ok=False) != text(path(f, 'ok.txt')): need(git('show', f'{since}:./design/{f}/sheet.md', ok=False) == text(path(f, 'sheet.md')), f'{f}: approved in the same push as its sheet: the owner cannot have seen it')
    return us
def status():
    for f in FACTIONS: have = [s for s in STEPS if os.path.exists(path(f, s))]; print(f'{f:14}', 'in the game' if len(have) == 5 else 'waits for the owner' if len(have) == 4 else 'next: ' + dict(zip(STEPS, ['look', 'draft', 'test', 'name', 'ok']))[STEPS[len(have)]])

def staged(files):   # the commit check: files of this game in one commit
    d = [x for x in files if x.startswith('design/')]
    if not d: return
    need(not any(x in RULES for x in files), 'a commit that changes the design tool or its rules may not bring heroes or enemies'); need(len({x.split('/')[1] for x in d}) == 1, 'one faction in a commit'); f = d[0].split('/')[1]; new = {x.split('/')[2] for x in d if os.path.exists(os.path.join(GAME, x))}
    need(new in ({'look.txt'}, {'draft.txt'}, {'tests.json'}, {'names.txt', 'sheet.md'}, {'sheet.md'}, {'ok.txt'}, set()), f'{f}: one step in a commit, made by tools/design.py; not {", ".join(sorted(new))} together'); need(set(files) <= set(d) | {'tools/units.txt'}, 'a step of the design is a commit of its own')
RULES = ['tools/design.py', 'tools/design_cards.py', 'tools/test_design.py', 'tools/bench.txt', 'unit-design.md']

def main(a):
    q, f = (a + [''])[0], (a + ['', ''])[1]
    try:
        if q == 'status': return status()
        if q == 'staged': staged(a[1:]); check(); return
        if q == 'check': deep = '--deep' in a; check(deep, a[2] if len(a) > 2 else None); return print(f'PASS nothing came into the game around the design process; {sum(map(approved, FACTIONS))} of 12 factions are through it, stand-ins play for the others')
        need(q in ('look', 'cards', 'draft', 'test', 'name', 'ok') and f in FACTIONS, __doc__); need(git('config', 'core.hooksPath', ok=False) and git('config', 'core.hooksPath').strip() == '.githooks', 'the commit checks are off: git config core.hooksPath .githooks'); bench()
        if q == 'look': look(f, a[2:])
        elif q == 'cards': cards(f)
        elif q == 'draft': draft_ok(f, everything(), deep=True); save(f, 'draft.txt', 'drafted from real abilities'); print('PASS the draft keeps the rules')
        elif q == 'test': test(f)
        elif q == 'name': name(f)
        else: okay(f, ' '.join(a[2:]))
    except No as e: sys.exit('refused: ' + str(e))
if __name__ == '__main__': main(sys.argv[1:])
