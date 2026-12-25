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
      for: E3.B eats who is stunned                     whom or what it serves: a teammate, or another ability of its own
      as one: he steps in and knocks him down            only for three effects or more: which single move they are
      from: br Crusader / Stunning Blow
      card: Arachnoid Sentry (runeterra)                    written by "cards"
      left out: weaken = we have it in B                    at most one thing of the real ability, with the reason
  enemy E1: stunner, life 12, alert 9
  group: E1 E1 E3 E2                                   front first; at least 4 of them, most with a double
"""
import collections, hashlib, itertools, json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lists, playtest as P, prices
from playtest import VERBS, ON
HERE = os.path.dirname(os.path.abspath(__file__)); GAME = os.path.dirname(HERE); DESIGN = os.path.join(GAME, 'design')
FACTIONS = 'Arcanists Menders Legion Bastion Ascendants Collision Thieves Rotborn Reedstalkers Frostborn Devourers Growers'.split()
STEPS = ['look.txt', 'draft.txt', 'tests.json', 'sheet.md', 'ok.txt']; OLD_LIST = '2e0c45f75606591c38fce4bee3abd070d7b4a3915dcc8719c069171669080afc'
# The families approved before the rules of FAMILY stood: they play on as they are (tools/old.txt) until a new one is approved in their place. Any other draft must keep the rules.
OLD = {
  'Arcanists': '7ef11387c67d7e87e1f0074c8d5ca8b8904e7f9fb5389304841bce2f12e19533',
  'Menders': 'a78420f8b960d583b18cbd570ff8d0defc8f24aea15e17936c626b6011f8151e',
  'Legion': 'a557b7103f1d50885dab166dc4c0e88b0095188f6a45615f21fb27e25528cc34',
  'Bastion': 'b93d9981c4d8147bea7b911ebbeb75f8c390381cfcca4889bc93e9a64fcad681',
  'Ascendants': 'c95d0b00dd3fd8d78e686b8f191203a7cf5cd5a7d0c8daacb08ebbe582f57503',
  'Collision': '78a9f4b63b6b65067fdeee7049208dfe19ad208cee8f7e74b32536d6b94d398a',
  'Thieves': '79cfd4af398d67997016a325049ef68cc22196b1ae3e5fc7cfee8807ef03209f',
  'Rotborn': 'fc23eb2c7f1e82436806b964e3fd3910f42af5f7da105a2aab1a27d551bd63f0',
  'Reedstalkers': '20e582c1ccc47027f08fca55ad2fe6cc6326e6d492f10ce5e0d2ff5d07433fee',
  'Frostborn': 'e6b1130a66109f21c6d7121498d6afea82179b9da7a6365ab603bdad23e6d945',
  'Devourers': 'a6cfd63bc9c63199e3479ca587fd3b8d7158b0de5eec9222b0b4f198437712ea',
  'Growers': 'f62deef9cc8e8fa5066959539bd7bfd139fc34eb116ce049297810bc8c2a5722'
}
BENCH = 'a0f411348a294097e4115466f96b7d78536bf23237dcfa5e9e0d6844683066d2'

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
def old_list():
    s = text(os.path.join(HERE, 'old.txt')); need(sha(s) == OLD_LIST, 'tools/old.txt was changed: it holds what the owner approved before, and is no way into the game'); return s
def is_old(f): return f in OLD and sha(text(path(f, 'draft.txt'))) == OLD[f]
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
BECOMES = {'hit': 'hit pierce watch', 'strong_hit': 'hit pierce watch', 'drain': 'drain', 'bleed': 'burn burning burst', 'blight': 'burn burning burst', 'burn': 'burn burning burst', 'stun': 'stun stunned', 'sleep': 'stun', 'push': 'push', 'pull': 'pull', 'step_forward': 'forward', 'step_back': 'back',
  'mark': 'mark', 'uses_mark': 'marked', 'guard': 'guard', 'taunt': 'taunt', 'riposte': 'answer', 'thorns': 'answer', 'hide': 'hide', 'block': 'block', 'armour': 'hard block', 'dodge': 'ward', 'heal': 'heal drain', 'heal_over_time': 'regen', 'survive': 'save',
  'strengthen': 'strong next', 'weaken': 'weak weakened', 'blind': 'weak weakened', 'vulnerable': 'soft softened', 'break_defence': 'soft softened', 'remove_good': 'strip', 'cure': 'cure', 'remove_bad': 'cure', 'steal': 'steal', 'self_harm': 'pay', 'windup': 'doom next', 'hold': 'root held', 'later': 'late slowed', 'sooner': 'soon',
  'ignore_defence': 'pierce', 'summon': 'summon', 'eat_ally': 'eat', 'swap': 'trade', 'move_ally': 'trade', 'control': 'infight'}
_MORE = r'(harder|stronger|more|double|critical|only)[^.;:]{0,30}\b(on|against|to|for each|the more)\b[^.;:]{0,30}'
IN_WORDS = {'burning': _MORE + r'(burn|bleed|blight|poison|fire|harmful state|bad state)|hits (burning|bleeding|poisoned|blighted) [a-z]+ harder|on (burning|bleeding|poisoned) targets', 'held': _MORE + r'(pinned|held|rooted|cannot move)', 'stunned': _MORE + 'stun', 'weakened': _MORE + '(weak|blind)', 'softened': _MORE + r'(vulnerable|takes more|harmful state|bad state)', 'slowed': _MORE + '(slow|later)',
  'watch': r'(who|whoever|that|every enemy that|each minion that) (moves|changes)', 'wide': r'\border', 'burst': r'(uses? up|turns) (all )?(the |its )?(poison|bleeding|blight|burning|fire|frostbite)'}   # what no tag of the lists says: read in the words of the real ability
NOT_OURS = set('fear calm cost cooldown limited_uses luck resist loot light travel disease stance reveal body trap rank_effect flee transform copy extra_action frost revive shuffle rank_condition ally_condition hurt_condition kill_condition first_last execute'.split())
KINDS = {'strikes': 'hit pierce burn doom infight burst', 'upsets': 'push pull stun root late weak soft mark strip steal watch', 'moves': 'forward back trade', 'helps': 'heal regen strong next hard guard taunt answer hide block soon save cure ward summon eat pay wide'}
NOTHING_ALONE = {'strip', 'steal', 'cure', 'burst'}   # do nothing when there is nothing to take: never the whole of an ability (rule 4)

class Draft(list): groups = ()   # the units of a draft, and the groups they fight in
def parse(f, s):
    units, groups = Draft(), []; u = a = None
    for n, l in enumerate(s.splitlines(), 1):
        if not l.strip() or l.startswith('#'): continue
        where = f'{f} draft.txt line {n}'
        m = re.match(r'(hero (H)|enemy (E[1-5])): (?:([a-z ]+), )?life (\d+), alert (\d+)$', l)
        if m: need(bool(m[2]) != bool(m[4]), f'{where}: a hero has no job, an enemy has one'); u = dict(id=m[2] or m[3], job=m[4] or '', life=int(m[5]), alert=int(m[6]), abilities=[]); units.append(u); continue
        m = re.match(r'  ([ABC]): ([1-4]+) > (.+?): (.+)$', l)
        if m: need(u, where); a = dict(id=m[1], start=m[2], on=m[3], text=m[4], left={}); u['abilities'].append(a); continue
        m = re.match(r'group: ((?:E[1-5] ){3}E[1-5])$', l)
        if m: groups.append(m[1].split()); continue
        m = re.match(r'    (from|card|left out|for|as one): (.+)$', l); need(m and a, f'{where}: not a line of a draft (names, remarks and the like do not belong here): {l.strip()[:60]}')
        if m[1] == 'left out': k = re.match(r'(\w+) = (.{8,})$', m[2]); need(k, f'{where}: left out: <tag> = <reason>'); a['left'][k[1]] = k[2]
        else: need(m[1] not in a, f'{where}: twice'); a[m[1]] = m[2]
    need([u['id'] for u in units] == ['H', 'E1', 'E2', 'E3', 'E4', 'E5'], f'{f}: a draft holds the hero H and the 5 enemies E1 to E5, all of them at once'); units.groups = groups; return units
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
    for w, v, n, m, d in t['eff']: out += [(w, VERBS[v])] + ([(w, P.SUFFERS[d >> 4])] if m and VERBS[v] == 'hit' else []) + ([(w, 'drain')] if d & 15 else [])
    return out, t
def many(on): return ' all' in on or on in ('foes', 'friends', 'team')
def ability_ok(f, u, a, looked):
    what = f'{f} {u["id"]}.{a["id"]}'; hero = u['id'] == 'H'; need('from' in a, f'{what}: no "from:"; an ability is made of a real one'); s = source(a['from']); g, rest = a['from'].split(' ', 1); who, name = s['who'], s['name']
    need(re.search(r'(?:^| )' + re.escape(who) + r'(?: \(\w+\))? ?[/:].*?' + re.escape(name) + r'(?!\w)', looked, re.M), f'{what}: "{a["from"]}" is in none of the answers of step 1; ask first (design.py look {f} ...)')
    tags = set(s['tags'].split()); need('-' not in tags and s['froms'] not in ('?', '-') and s['reach'][:1] not in ('?', '-'), f'{what}: the ranks or effects of "{a["from"]}" are not known; take another')
    eff, t = effects(a); verbs = [v for _, v in eff]; ours_ = {x for x in tags if x in BECOMES}
    for v in verbs: need(v not in IN_WORDS and any(v in BECOMES[x].split() for x in ours_) or v in IN_WORDS and re.search(IN_WORDS[v], s['does'], re.I), f'{what}: "{v}" is not in the real ability ({a["from"]}: {s["does"]}); nothing is added to what it does')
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
    need(set(verbs) - NOTHING_ALONE - set(P.SUFFERS), f'{what}: does nothing when there is nothing to take away (rule 4: an ability stands alone)')
    return verbs, s
def essence(a):
    eff, t = effects(a); side = {'foe': 'foe', 'foes': 'foe', 'me': 'me'}.get(a['on'].split()[0], 'own'); return side, many(a['on']), tuple(sorted(set(eff)))
def draft_ok(f, everything, deep=False):
    s = text(path(f, 'draft.txt')); need(s, f'{f}: no draft')
    if is_old(f): return parse(f, s)
    units, looked = parse(f, s), text(path(f, 'look.txt')); need(looked, f'{f}: step 1 (look) comes before the draft'); games = collections.defaultdict(set)
    for u in units:
        n = len(u['abilities']); hero = u['id'] == 'H'; need(n == 3 if hero else 1 <= n <= 3, f'{f} {u["id"]}: {n} abilities'); need([a['id'] for a in u['abilities']] == list('ABC'[:n]), f'{f} {u["id"]}: abilities are A, B, C')
        kinds = []
        for a in u['abilities']:
            v, src = ability_ok(f, u, a, looked); games[u['id']].add(a['from'].split()[0]); main = [k for k, w in KINDS.items() if set(v) & set(w.split())]; kinds.append(frozenset(main))
        if n > 1: need(len(set(kinds)) > 1, f'{f} {u["id"]}: all its abilities do the same kind of thing (rule 1)')
        if hero: need(len(games['H']) >= 2, f'{f} H: all three abilities come from one game; at least 2'); need(any('1' in a['start'] and a['on'].split()[0] in ('foe', 'foes') for a in u['abilities']), f'{f} H: left alone in rank 1 he can do nothing to an enemy')
    need(len(set.union(*games.values()) - {'dd', 'dd2'}) >= 2, f'{f}: almost everything comes from Darkest Dungeon'); need(len({u['job'] for u in units[1:]}) == 5, f'{f}: two enemies with one job (rule 9)')
    for g, us in everything.items():
        if is_old(g): continue   # it will be replaced
        for u in us:
            for a in u['abilities']:
                for v in units:
                    for b in v['abilities']:
                        if (g, u['id'], a['id']) == (f, v['id'], b['id']): continue
                        e = essence(b); plain = {x for x in e[2]} <= {(0, 'hit')}
                        need(a['from'] != b['from'], f'{f} {v["id"]}.{b["id"]} and {g} {u["id"]}.{a["id"]} are the same real ability'); need(plain or walks_home(b) or essence(a) != e, f'{f} {v["id"]}.{b["id"]} does the same as {g} {u["id"]}.{a["id"]} (rule 8)')
    need(sum(set(essence(a)[2]) <= {(0, 'hit')} for u in units for a in u['abilities']) <= 2, f'{f}: more than 2 plain hits (rule 8)')
    if deep: cards_ok(f, units)
    family_ok(f, units, {g: x for g, x in everything.items() if g != f and not is_old(g)}); return units
def verbs_of(a): return [v for v in dict.fromkeys({**CAUSE, 'drain': 'heal', 'watch': 'answer', 'wide': 'next'}.get(v, v) for _, v in effects(a)[0])]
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

# SECTION: FAMILY -- what makes five enemies a family and three abilities a hero (../unit-design.md, "What every unit keeps")
CAUSE = {'marked': 'mark', 'burning': 'burn', 'burst': 'burn', 'held': 'root', 'stunned': 'stun', 'weakened': 'weak', 'softened': 'soft', 'slowed': 'late'}   # who feeds on it: what must be caused before
IDEAS = {'spend': 'one spends what the others built up (burst)', 'warning': 'a blow that can be seen coming (doom; or a turn spent to make the next hit stronger)', 'stance': 'a stance that punishes (watch, answer, guard with it)', 'pin': 'one holds, another hits the held one', 'order': "one makes a friend's next hit reach everyone or hit harder, or lets him act first"}
PLAIN = {'hero': 6, 'enemy': 5}; NEAREST = ('dd', 'dd2', 'br')   # a plain hit; the games whose lines and rounds are ours, asked first for a price
PAID = 2   # what a real price (losing life or strength, one place only) buys back, in damage
def kept(verb):   # the share of its damage that an ability keeps beside this extra, from the real games
    t = prices.table(); v = [x for tag, vs in BECOMES.items() if verb in vs.split() and tag in t and tag not in ('hit', 'strong_hit') for g, (x, _) in t[tag][1].items() if g in NEAREST] or [m for tag, (m, _) in t.items() if verb in BECOMES.get(tag, '').split()] or [m for m, _ in t.values()]
    v.sort(); return min(1, v[len(v) // 2])
def most(u, a):   # how hard it may hit
    eff, _ = effects(a); hero = u['id'] == 'H'; extra = {v for w, v in eff if v not in {'hit', 'pierce', 'pay', *CAUSE} and not (w == 1 and v in ('late', 'weak', 'soft', 'root'))}; n = PLAIN['hero' if hero else 'enemy']
    for k in sorted(kept(v) for v in extra)[:2]: n *= k   # the two dearest
    if many(a['on']): n *= kept_many()
    pays = any(w == 1 and v in ('pay', 'late', 'weak', 'soft', 'root') for w, v in eff) or len(a['start']) == 1
    return max(1, round(n)) + PAID * pays
def kept_many(): t = prices.table()['many'][1]; v = sorted(t[g][0] for g in NEAREST if g in t); return v[len(v) // 2]
def hits(a): return max([e[2] for e in effects(a)[1]['eff'] if VERBS[e[1]] in ('hit', 'pierce') and e[0] == 0] or [0])
def walks_home(a): eff = effects(a)[0]; return set(eff) in ({(0, 'hit'), (1, 'forward')}, {(0, 'hit'), (1, 'back')}) and hits(a) <= 3   # the weak hit from the wrong place that brings its user one step home
def lands(u, a, size):   # the places it brings its user to
    out = set()
    for w, v, n, *_ in effects(a)[1]['eff']:
        if w == 1 and VERBS[v] in ('forward', 'back'): out |= {to for r in map(int, a['start']) for to in [max(1, min(size, r + (n if VERBS[v] == 'back' else -n)))] if to != r}
    return out
def ideas(units):
    es = [(u, a, effects(a)) for u in units[1:] for a in u['abilities']]; out = set(); has = lambda f: any(f(u, a, e) for u, a, (e, _) in es)
    if has(lambda u, a, e: 'burst' in dict((v, 1) for _, v in e)): out.add('spend')
    if has(lambda u, a, e: any(v == 'doom' for _, v in e) or any(v == 'next' and (w == 1 or a['on'] == 'me') for w, v in e) and not hits(a)): out.add('warning')
    if has(lambda u, a, e: any(v in ('watch', 'answer') for _, v in e)): out.add('stance')
    if has(lambda u, a, e: any(v == 'root' and w != 1 and a['on'].startswith('foe') for w, v in e)) and has(lambda u, a, e: any(v == 'held' for _, v in e)): out.add('pin')
    if has(lambda u, a, e: a['on'].split()[0] in ('friend', 'friends') and any(v in ('wide', 'next', 'soon') for _, v in e)): out.add('order')
    return out
def shared(units):   # {state: (who causes it, who feeds on it)}
    out = {}
    for s in dict.fromkeys(CAUSE.values()):
        on_foe = lambda a: a['on'].startswith('foe'); c = {u['id'] for u in units if any(v == s and w != 1 and on_foe(a) for a in u['abilities'] for w, v in effects(a)[0])}; f = {u['id'] for u in units if any(CAUSE.get(v) == s for a in u['abilities'] for _, v in effects(a)[0])}
        if c or f: out[s] = (c, f)
    return out
def fed_on(units): return {k for k, (c, e) in shared(units[1:]).items() if len(c) >= 2 and len(e) >= 2 and len(c | e) >= 3}   # the states a family lives on
def family_ok(f, units, others):
    H, es = units[0], units[1:]; ids = {u['id'] for u in units} | {f'{u["id"]}.{a["id"]}' for u in units for a in u['abilities']}
    for u in units:
        hero = u['id'] == 'H'; size = 2 if hero else 4; me = f'{f} {u["id"]}'; starts = set().union(*[set(map(int, a['start'])) for a in u['abilities']])
        need(hero or len(u['abilities']) >= 2, f'{me}: one ability only; every enemy has 2 or 3'); need(starts >= set(range(1, size + 1)), f'{me}: can do nothing from place {", ".join(str(x) for x in range(1, size + 1) if x not in starts)}')
        for a in u['abilities']:
            what = f'{me}.{a["id"]}'; to = lands(u, a, size); need(to <= starts, f'{what}: brings its user to a place where he can do nothing'); n = len(effects(a)[1]['eff'])
            why = a.get('for', ''); named = set(re.findall(r'\b(?:H|E[1-5])(?:\.[ABC])?\b', why)); need(len(why.split()) >= 3 and named - {u['id'], what.split()[-1]} and named <= ids, f'{what}: "for:" names the teammate or the other ability that it serves, and how'); need(n < 3 or len(a.get('as one', '').split()) >= 3, f'{what}: {n} effects; "as one:" says which single move they are, or it does too much'); need(n <= 4, f'{what}: {n} effects; 4 at most')
            need(hits(a) <= most(u, a), f'{what}: hits for {hits(a)}, but with what else it does it may hit for {most(u, a)} (tools/prices.py)')
    own = [effects(a)[0] for a in H['abilities']]; mine = {v for e in own for w, v in e if w != 1}; fed = {v for e in own for _, v in e if v in CAUSE}
    link = any(CAUSE[v] in mine for v in fed) or any(v == 'next' and w == 1 or v == 'next' and H['abilities'][i]['on'] == 'me' for i, e in enumerate(own) for w, v in e) or any(any(str(p) in b['start'] for p in lands(H, a, 2)) for a in H['abilities'] for b in H['abilities'] if b is not a and len(b['start']) == 1); need(link, f'{f} H: no ability of his prepares another one: none feeds on what another causes, none makes the next hit stronger, none brings him where another works best')
    s = shared(es); need(any(len(c) >= 2 and len(e) >= 2 and len(c | e) >= 3 for c, e in s.values()), f'{f}: no state that two enemies cause and two feed on: ' + ('; '.join(f'{k}: {len(c)} cause it, {len(e)} feed on it' for k, (c, e) in s.items()) or 'none at all'))
    for k, (c, e) in s.items(): need(c or not e, f'{f}: {", ".join(sorted(e))} feeds on "{k}", which nobody in the family causes')
    have = ideas(units); need(len(have) >= 2, f'{f}: uses {len(have)} of the ideas of the other games ({", ".join(sorted(have)) or "none"}); at least 2 of: ' + '; '.join(f'{k} = {v}' for k, v in IDEAS.items()))
    for g, x in others.items(): need(not (fed_on(units) & fed_on(x) and have == ideas(x)), f'{f}: the same family as {g}: both feed on {", ".join(sorted(fed_on(units) & fed_on(x)))} and use the same ideas ({", ".join(sorted(have))}); each family is distinct')
    g = units.groups; need(len(g) >= 4 and len({tuple(sorted(x)) for x in g}) == len(g), f'{f}: at least 4 different groups'); need(sum(len(set(x)) < 4 for x in g) * 4 >= 3 * len(g), f'{f}: three of four groups have the same enemy twice or more, as in the real games')
    for u in es: n = sum(u['id'] in x for x in g); need(0 < n < len(g), f'{f} {u["id"]}: is in {"every" if n else "no"} group')
    best = max((k for k, (c, e) in s.items() if len(c) >= 2 and len(e) >= 2), key=lambda k: len(s[k][0] | s[k][1]))
    for x in g:
        for r, i in enumerate(x, 1): need(any(str(r) in a['start'] for a in next(u for u in es if u['id'] == i)['abilities']), f'{f} group {" ".join(x)}: {i} can do nothing in place {r}')
        need(any(set(x) & c and set(x) & e for c, e in s.values()), f'{f} group {" ".join(x)}: nobody in it feeds on what another causes')

# SECTION: TEST -- step 3, always against the fixed bench, so that a result means the same for every faction
SIGNS = dict(matters=4, used=8, team=5, plain=3, burden=10, random=45)   # in points of a hundred fights, or of a character's turns
def body(units): return json.dumps([[u['id'], u['job'], u['life'], u['alert'], [[a['id'], a['start'], a['on'], a['text']] for a in u['abilities']]] for u in units])
def stamp(f, units): return sha(f, body(units), json.dumps(units.groups), text(P.SOURCE), text(os.path.join(HERE, 'playtest.py')), bench(), json.dumps(SIGNS))
def trial(f, units):
    old = blocks(bench()); old[f] = lines(f, units); t = P.Table(''.join(old.values()) ); H = f'{f} H'; r = {'hero': {}, 'family': {}}
    others = [u.name for u in t.heroes() if u.name != H]; gs = [g for x in t.families() for g in t.groups(x, 1)]; ps = [(H, o) for o in others]; a = P.fights(t, ps, gs); mine = sum(n for (w, _, _), n in a.used.items() if w == H)
    r['hero'] = dict(wins=round(a.won, 1), abilities={x['name']: dict(used=round(100 * sum(n for (w, y, _), n in a.used.items() if w == H and y == x['name']) / max(1, mine), 1), without=round(P.fights(t, ps, gs, without=(H, x['name'])).won, 1)) for x in t.units[t.id[H]].abilities})
    ps = [p for p in itertools.combinations(others, 2)][::5]; gs = [tuple(f'{f} {e}' for e in g) for g in units.groups]; F = r['family']; F['groups'] = {' '.join(g): round(P.fights(t, ps, [x]).won, 1) for g, x in zip(units.groups, gs)}; a = P.fights(t, ps, gs); F['together'] = round(a.won, 1); F['each for itself'] = round(P.fights(t, ps, gs, enemy=P.ALONE).won, 1); F['heroes at random'] = round(P.fights(t, ps, gs, hero=P.RANDOM).won, 1); F['enemies'] = {}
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
    for g, x in F['groups'].items():
        if not 35 <= x <= 97: bad.append(f'group {g}: heroes win {x}%: outside 35 to 97')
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
    s = text(path(f, 'tests.json')); need(s, f'{f}: not tested'); j = json.loads(s)
    if is_old(f): return j['results']
    need(j['of'] == stamp(f, units), f'{f}: the draft, the fight or the bench changed after the tests; test again'); need(not judge(f, j['results']), f'{f}: the tests are not good')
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
    n, long = names(f, units), {v: k.replace('_', ' ').title() for k, v in lists.SHORT.items()}; w = words(f, units, n); o = [f'# {f}: {n["H"]} and the enemies', '', f'Heroes win {r["family"]["together"]}% against this family, {r["family"]["each for itself"]}% when its enemies do not work together. Ranks: heroes left, enemies right, fronts at the bar.', '']
    for u in units:
        hero = u['id'] == 'H'; x = r['hero'] if hero else r['family']['enemies'][u['id']]; o += [f'## {n[u["id"]]}' + (f': hero, life {u["life"]}, alert {u["alert"]}' if hero else f': {u["job"]}, life {u["life"]}, alert {u["alert"]}'), '', (f'Any friend, any enemies: wins {x["wins"]}%.' if hero else f'Heroes win {x["with"]}% with it in the group, {x["only a plain hit"]}% if it could only hit.'), '']
        for a in u['abilities']:
            if 'for' in a: o_for = '  - For: ' + re.sub(r'\b(H|E[1-5])(?:\.([ABC]))?\b', lambda m: n[m[1]] + (', ' + n[f'{m[1]}.{m[2]}'] if m[2] else ''), a['for'])
            s = source(a['from']); g, rest = a['from'].split(' ', 1); o.append(f'- **{n[u["id"] + "." + a["id"]]}** `{picture(a, hero)}` {next(w)}' + (f' Without it: {x["abilities"][a["id"]]["without"]}%.' if hero else '')); o.append(f'  - Made of: {rest} ({long.get(g, g)}), {s["froms"]} > {s["reach"]}: {s["does"]}' + ''.join(f'. Left out, {k}: {v}' for k, v in a['left'].items())); o.append(f'  - Card: {a["card"]}'); 'for' in a and o.append(o_for)
        o.append('')
    if units.groups:
        o += ['## Together', '', 'Ideas of the other games: ' + '; '.join(IDEAS[i] for i in sorted(ideas(units))) + '.', ''] + [f'- {k}: caused by {", ".join(n[x] for x in sorted(c)) or "nobody"}; used by {", ".join(n[x] for x in sorted(e))}.' for k, (c, e) in shared(units[1:]).items() if e] + ['', '## Groups, front first', ''] + [f'- {", ".join(n[x] for x in g)}: heroes win {r["family"]["groups"][" ".join(g)]}%.' for g in units.groups]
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
    old, o = {**blocks(bench()), **blocks(old_list())}, '# Made by tools/design.py from the approved factions (design/), those approved before (old.txt) for the others, and items.txt. Never written by hand: the build refuses it.\n\n'
    for f in FACTIONS:
        if approved(f) and not is_old(f): need(text(path(f, 'ok.txt')).split('\n')[0] == agreed(text(path(f, 'sheet.md'))), f'{f}: the owner approved another sheet'); u = parse(f, text(path(f, 'draft.txt'))); n = namer(names(f, u)); o += lines(f, u, n) + ''.join(f'group {f}: ' + ', '.join(n(x) for x in g) + '\n' for g in u.groups) + '\n'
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
    for f in FACTIONS: have = [s for s in STEPS if os.path.exists(path(f, s))]; print(f'{f:14}', 'to be made anew; the old one plays' if is_old(f) else 'in the game' if len(have) == 5 else 'waits for the owner' if len(have) == 4 else 'next: ' + dict(zip(STEPS, ['look', 'draft', 'test', 'name', 'ok']))[STEPS[len(have)]])

def staged(files):   # the commit check: files of this game in one commit
    d = [x for x in files if x.startswith('design/')]
    if not d: return
    need(not any(x in RULES for x in files), 'a commit that changes the design tool or its rules may not bring heroes or enemies'); need(len({x.split('/')[1] for x in d}) == 1, 'one faction in a commit'); f = d[0].split('/')[1]; new = {x.split('/')[2] for x in d if os.path.exists(os.path.join(GAME, x))}
    need(new in ({'look.txt'}, {'draft.txt'}, {'tests.json'}, {'names.txt', 'sheet.md'}, {'sheet.md'}, {'ok.txt'}, set()), f'{f}: one step in a commit, made by tools/design.py; not {", ".join(sorted(new))} together'); need(set(files) <= set(d) | {'tools/units.txt'}, 'a step of the design is a commit of its own')
RULES = ['tools/design.py', 'tools/prices.py', 'tools/old.txt', 'tools/design_cards.py', 'tools/test_design.py', 'tools/bench.txt', 'unit-design.md']

def main(a):
    q, f = (a + [''])[0], (a + ['', ''])[1]
    try:
        if q == 'status': return status()
        if q == 'staged': staged(a[1:]); check(); return
        if q == 'check': deep = '--deep' in a; check(deep, a[2] if len(a) > 2 else None); return print(f'PASS nothing came into the game around the design process; {sum(approved(f) and not is_old(f) for f in FACTIONS)} of 12 factions keep the new rules, the ones approved before play for the others')
        need(q in ('look', 'cards', 'draft', 'test', 'name', 'ok') and f in FACTIONS, __doc__); need(git('config', 'core.hooksPath', ok=False) and git('config', 'core.hooksPath').strip() == '.githooks', 'the commit checks are off: git config core.hooksPath .githooks'); bench()
        if q == 'look': look(f, a[2:])
        elif q == 'cards': cards(f)
        elif q == 'draft': draft_ok(f, everything(), deep=True); save(f, 'draft.txt', 'drafted from real abilities'); print('PASS the draft keeps the rules')
        elif q == 'test': test(f)
        elif q == 'name': name(f)
        else: okay(f, ' '.join(a[2:]))
    except No as e: sys.exit('refused: ' + str(e))
if __name__ == '__main__': main(sys.argv[1:])
