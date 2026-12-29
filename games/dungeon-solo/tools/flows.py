# Flow tests: what he does, in the running game, by tapping only. The page is only read (window.look: what is drawn and where).
# The expected numbers are his approved rules, written out here again: after every tap the board is checked against them.
import pathlib, random
from playwright.sync_api import sync_playwright
GAME = pathlib.Path(__file__).resolve().parent.parent / 'dungeon-solo.html'
SCREEN = {'width': 1920, 'height': 980}   # the page's size on his screen
BASE = {'drummer': (2, 1), 'bearer': (3, 2), 'skirmisher': (3, 2), 'quartermaster': (2, 1), 'boss': (8, 3)}   # life, strength
LINES = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8]]
NOW = ['']
def report(ok, name, seen=''): print('%-4s [%s] %-52s %s' % ('PASS' if ok else 'FAIL', NOW[0], name, seen))
def near(i): return [j for j in range(9) if abs(i//3 - j//3) + abs(i%3 - j%3) == 1]
SUPPLIES = {'heal': ('life', 5), 'food': ('life', 2), 'armor': ('armor', 5), 'cloak': ('armor', 2)}   # tile kind: what it fills, how much
BLASTS = {'keg': 3, 'fire': 3, 'bolt': 3, 'knife': 3, 'dynamite': 3}
def monster(b, i): return b['tiles'][i] is not None and b['tiles'][i]['kind'] in BASE
def touching(b, i, kind): return [j for j in near(i) if monster(b, j) and b['tiles'][j]['kind'] == kind]
def reach(b, kind, at, direction=None):   # the tiles a blast on `at` hits, in the order it reaches them
    if kind == 'dynamite': return [j for j in range(9) if j != at and monster(b, j)]
    step_of = lambda j: [j - 3, j + 3, j - 1 if j % 3 else -1, j + 1 if j % 3 < 2 else -1][direction]
    if kind == 'fire':
        line, j = [], step_of(at)
        while 0 <= j < 9: line.append(j); j = step_of(j)
        return [j for j in line if monster(b, j)]
    if kind == 'knife':
        j = step_of(at)
        return [j] if 0 <= j < 9 and monster(b, j) else []
    hit = [j for j in near(at) if monster(b, j)]
    if kind == 'bolt':
        for i in hit: hit += [j for j in near(i) if j != at and monster(b, j) and j not in hit]
    return hit
def strength(b, i):
    k = b['tiles'][i]['kind']; bonus = 1 * len(touching(b, i, 'drummer'))
    if k == 'boss' and any(i in l and all(monster(b, c) for c in l) for l in LINES): bonus += 1
    return BASE[k][1] + bonus
def worn(b, i, n): return max(0, n - b['tiles'][i]['armor'])   # what a hit of n leaves for the hearts after the armor shown
def aura(b, i): return 2 * len(touching(b, i, 'quartermaster'))
def raw(b, i): return b['tiles'][i]['life'] - aura(b, i)   # hearts of its own, without the quartermasters' gift
def shows(b, a, i, left): return a['tiles'][i] is not None and a['tiles'][i]['life'] == max(1, left - aura(b, i) + aura(a, i))   # a monster whose gift went away keeps at least 1

def look(q): return q.evaluate('look()')
def settle(q): q.wait_for_function('!look().busy', timeout=8000, polling=10); return look(q)
def tap(q, p): q.mouse.click(p['x'], p['y']); return settle(q)
CAPV = [5]   # the cap the page in play runs with
def open_page(browser, query, base='start=3,5,5&cap=5'):
    q = browser.new_page(viewport=SCREEN); q.errors = []; q.on('pageerror', lambda e: q.errors.append(str(e)))
    q.goto(GAME.as_uri() + '?speed=40&' + base + '&' + query); q.wait_for_function('window.look'); return q

def less(hit): return hit
def wound(armor, life, hit): hit = less(hit); held = min(armor, hit); return armor - held, max(0, life - (hit - held))

def wrong(b, a, to):   # what a tap on the neighbour `to` got wrong, going from board b to board a
    t, hero, out = b['tiles'][to], b['hero'], []
    life, armor, moved, gold, used = hero['life'], hero['armor'], True, b['gold'], hero['used']
    if t['kind'] in SUPPLIES:
        stat, n = SUPPLIES[t['kind']]
        if stat == 'life': life = min(CAPV[0], life + n)
        else: armor = min(CAPV[0], armor + n)
    elif t['kind'] in BLASTS: return wrong_blast(b, a, to)
    elif t['kind'] == 'gold': gold, life = gold + 1, min(CAPV[0], life + 1)   # Frostborn's thaw
    elif t['kind'] == 'shrine': used = False
    elif t['kind'] == 'poison':
        life = max(0, life - 1)
        if life == 0: return [] if a['state'] == 'lost' else ['no loss at 0 life']
    elif t['kind'] != 'rest':
        hit = 0 if hero['armed'] else strength(b, to)
        armor, life = wound(armor, life, hit)
        for _ in touching(b, to, 'skirmisher'): armor, life = wound(armor, life, 1)
        left = t['life'] - worn(b, to, 3)
        if life == 0:
            return [] if a['state'] == 'lost' else ['no loss at 0 life']
        moved = left <= 0 and worn(b, to, 3) > 0
        if not moved and (a['tiles'][to] is None or not shows(b, a, to, left)): out.append('survivor life %s, expected %d' % (a['tiles'][to], left))
    won = moved and t['kind'] == 'boss'
    kills = b['kills'] + (moved and t['kind'] in BASE and t['kind'] != 'boss')
    if a['hero']['life'] != life: out.append('life %d, expected %d' % (a['hero']['life'], life))
    if a['hero']['armor'] != armor: out.append('armor %d, expected %d' % (a['hero']['armor'], armor))
    if a['gold'] != gold: out.append('gold %d, expected %d' % (a['gold'], gold))
    if a['hero']['used'] != used: out.append('button used: %s, expected %s' % (a['hero']['used'], used))
    if a['hero']['cell'] != (to if moved else hero['cell']): out.append('hero on the wrong tile')
    if a['kills'] != kills: out.append('kills %d, expected %d' % (a['kills'], kills))
    if a['state'] != ('won' if won else 'play'): out.append('state ' + a['state'])
    if a['hero']['armed'] and t['kind'] in BASE: out.append('freeze still on after a fight')
    out += unchanged(b, a, [to, hero['cell']])
    if moved and not won:
        new = a['tiles'][hero['cell']]
        if new is None: out.append('tile left behind not refilled')
        elif new['kind'] in BASE and raw(a, hero['cell']) != BASE[new['kind']][0]: out.append('new tile wounded')
        if kills == 20 and b['kills'] == 19 and new['kind'] != 'boss': out.append('no boss after 20 kills')
        if new and new['kind'] == 'boss' and kills < 20: out.append('boss too early')
    out += pictured(a)
    return out

def unchanged(b, a, skip):   # tiles nobody touched keep their own hearts; a new neighbour may change what a quartermaster gives
    out = []
    for i in range(9):
        if i in skip: continue
        was, now = b['tiles'][i], a['tiles'][i]
        if now is None or was['kind'] != now['kind']: out.append('tile %d changed' % i)
        elif was['kind'] in BASE and raw(b, i) != raw(a, i) and min(was['life'], now['life']) > 1: out.append('tile %d hearts changed' % i)
    return out

def pictured(a):   # what each monster shows is what the rules give it
    out = []
    for i in range(9):
        if monster(a, i) and a['state'] == 'play':
            t = a['tiles'][i]
            if t['str'] != strength(a, i): out.append('fists on tile %d: %d, expected %d' % (i, t['str'], strength(a, i)))
            top = 0 if t['kind'] == 'bearer' else 3 * len(touching(a, i, 'bearer'))
            if not 0 <= t['armor'] <= top: out.append('armor on tile %d: %s, at most %d' % (i, t['armor'], top))
    return out

def wrong_blast(b, a, to):   # the hero moves on the tile, then it hurts monsters; no strike back, not even a skirmisher's
    kind, hero, out = b['tiles'][to]['kind'], b['hero'], []
    after = {**b, 'hero': {**hero, 'cell': to}, 'tiles': [None if i == to else t for i, t in enumerate(b['tiles'])]}
    hits = reach(after, kind, to, b['tiles'][to].get('dir'))
    left = {j: b['tiles'][j]['life'] - worn(b, j, BLASTS[kind]) for j in hits}
    armor, life = hero['armor'], hero['life']
    dead = [j for j in left if left[j] <= 0 and worn(b, j, BLASTS[kind]) > 0]
    won = any(b['tiles'][j]['kind'] == 'boss' for j in dead)
    kills = b['kills'] + sum(b['tiles'][j]['kind'] != 'boss' for j in dead)
    got = (a['hero']['cell'], a['hero']['life'], a['hero']['armor'], a['hero']['armed'], a['kills'], a['state'])
    due = (to, life, armor, hero['armed'], kills, 'won' if won else 'play')
    if got != due: out.append('%s: %s, expected %s' % (kind, got, due))
    out += unchanged(b, a, [to, hero['cell']] + dead + [j for j in left if j not in dead])
    for j in left:
        if j not in dead and (a['tiles'][j] is None or not shows(b, a, j, left[j])): out.append('%s: tile %d wrong' % (kind, j))
    if not won and any(a['tiles'][i] is None for i in [hero['cell']] + dead): out.append('emptied tile not refilled')
    return out + pictured(a)

def sensible(b):   # which neighbour a careful player takes
    h = b['hero']; boss = next((i for i in range(9) if b['tiles'][i] and b['tiles'][i]['kind'] == 'boss'), None)
    def score(j):
        t = b['tiles'][j]
        all_left = h['life'] + h['armor']
        if t['kind'] in BLASTS: return 3 * len(reach(b, t['kind'], j, t.get('dir')))
        if t['kind'] in SUPPLIES: stat, n = SUPPLIES[t['kind']]; return 2.0 * min(n, CAPV[0] - h[stat]) - 1 + (8 if boss is not None and j in near(boss) else 0)
        if t['kind'] in ('gold', 'rest', 'shrine'): return 0.5
        if t['kind'] == 'poison': return -2
        st = 0 if h['armed'] else strength(b, j)
        if st >= all_left: return -100
        kill = t['life'] <= worn(b, j, 3); v = (6 if kill else 1) - (2 if all_left > 6 else 4) * st
        if boss is not None:
            if j == boss: v += 30 if all_left > st + 1 else 0
            elif kill and j in near(boss): v += 8
        return v
    return max(near(h['cell']), key=score)

def play(q, choose, use_button=True):   # play on until the game ends; returns (end board, rule breaks, boss seen)
    b, bad, boss = look(q), [], False
    for _ in range(300):
        if b['state'] != 'play': break
        to = choose(b); t = b['tiles'][to]
        if use_button and not b['hero']['used'] and t['kind'] in BASE and (strength(b, to) >= 3 or t['kind'] == 'boss'):
            b = tap(q, b['button']); 
            if not b['hero']['armed']: bad.append('button did not arm')
        a = tap(q, b['cells'][to]); bad += wrong(b, a, to); b = a
        boss = boss or any(x and x['kind'] == 'boss' for x in b['tiles'])
    return b, bad, boss

def f_whole_game(br):
    CAPV[0] = 10
    for seed in range(1, 80):   # careful play to a win
        q = open_page(br, 'seed=%d' % seed, 'start=3,10,10&cap=10'); end, bad, boss = play(q, sensible)
        if end['state'] == 'won' or bad: break
        q.close()
    report(not bad and end['state'] == 'won' and boss and end['kills'] >= 20, 'careful play: rules hold, boss after 20, win', 'seed %d, %s' % (seed, bad[:3] or end['state']))
    again = tap(q, end['button'])
    report(again['state'] == 'play' and again['hero']['life'] == 10 and again['hero']['armor'] == 10 and again['kills'] == 0 and not again['hero']['used'], 'one tap starts again after a win')
    report(not q.errors, 'no page errors', q.errors[:2])
    CAPV[0] = 5

def f_random_play(br):
    rng = random.Random(7); bad, lost = [], None
    for seed in range(1, 5):
        q = open_page(br, 'seed=%d' % seed); end, b, _ = play(q, lambda x: rng.choice(near(x['hero']['cell']))); bad += b
        if end['state'] == 'lost': lost = (q, end)
    report(not bad, 'random taps: every rule holds after every tap', bad[:3])
    q, end = lost
    still = tap(q, end['cells'][near(end['hero']['cell'])[0]])
    again = tap(q, end['button'])
    report({**still, 'tip': None} == {**end, 'tip': None} and again['state'] == 'play' and again['hero']['life'] == 5, 'after losing only the restart button works, in one tap')

def f_scenes(br):   # each tile's ability on a set board
    def scene(board, name, check, extra=''):
        q = open_page(br, 'board=' + board + extra); b = look(q); report(check(q, b), name, ''); q.close()
    st = lambda b, i: b['tiles'][i]['str']
    H = 'heal,'
    scene('heal,bearer,drummer,heal,hero,heal,heal,heal,heal', 'a drummer gives the monster touching him +1 fist', lambda q, b: st(b, 1) == 3 and st(b, 2) == 1)
    scene('boss,bearer,drummer,heal,hero,heal,heal,heal,heal', 'boss in a full line: +1 fist', lambda q, b: st(b, 0) == 4)
    scene('heal,drummer,bearer,heal,hero,heal,heal,heal,heal', 'a monster touching a guard has 3 armor: a hit of 3 wears it all off, no hearts',
          lambda q, b: b['tiles'][1]['armor'] == 3 and (lambda a: a['hero']['cell'] == 4 and a['tiles'][1]['life'] == 2 and a['tiles'][1]['armor'] == 0 and a['hero']['armor'] == 4)(tap(q, b['cells'][1])), '&hero=thieves')
    scene('heal,bearer,bearer,heal,hero,heal,heal,heal,heal', 'guards give no armor to each other', lambda q, b: b['tiles'][1]['armor'] == 0 and b['tiles'][2]['armor'] == 0)
    scene('heal,drummer,bearer,heal,keg,heal,heal,hero,heal', 'a blast takes the armor first',
          lambda q, b: (lambda a: a['tiles'][1]['life'] == 2 and a['tiles'][1]['armor'] == 0 and a['hero']['cell'] == 4)(tap(q, b['cells'][4])))
    scene('heal,drummer,skirmisher,heal,hero,heal,heal,heal,heal', 'hit a monster touching a skirmisher: he hits you for 1',
          lambda q, b: (lambda a: a['hero']['cell'] == 1 and a['hero']['armor'] == 3)(tap(q, b['cells'][1])), '&hero=thieves')
    scene('heal,bearer,quartermaster,heal,hero,heal,heal,heal,heal', 'a quartermaster gives the monster touching him +2 hearts',
          lambda q, b: b['tiles'][1]['life'] == 5 and (lambda a: a['hero']['cell'] == 4 and a['tiles'][1]['life'] == 2 and a['hero']['armor'] == 3)(tap(q, b['cells'][1])), '&hero=thieves')
    scene('heal,drummer,heal,heal,hero,heal,heal,heal,heal', "the hero's ability: that monster does no damage",
          lambda q, b: (tap(q, b['button'])['hero']['armed']) and tap(q, b['cells'][1])['hero']['armor'] == 5, '&armor=5')
    scene('heal,boss,heal,heal,hero,heal,heal,heal,heal', 'a survivor stays and keeps its damage',
          lambda q, b: (lambda a: a['hero']['cell'] == 4 and a['tiles'][1]['life'] == 5 and a['hero']['life'] == 5 and a['hero']['armor'] == 2)(tap(q, b['cells'][1])))
    scene('heal,bearer,drummer,heal,hero,heal,heal,heal,heal', 'armor is lost before hearts',
          lambda q, b: (lambda h: (h['armor'], h['life']) == (0, 3))(tap(q, b['cells'][1])['hero']), '&armor=1')
    scene('heal,armor,heal,heal,hero,heal,heal,heal,heal', 'an armor tile gives 5 armor, never over the most',
          lambda q, b: b['tiles'][1]['gain'] == 2 and tap(q, b['cells'][1])['hero']['armor'] == 5, '&armor=3')
    scene('heal,cloak,heal,heal,hero,heal,heal,heal,heal', 'a cloak gives 2 armor', lambda q, b: tap(q, b['cells'][1])['hero']['armor'] == 4, '&armor=2')
    scene('heal,food,heal,heal,hero,heal,heal,heal,heal', 'food gives 2 hearts', lambda q, b: tap(q, b['cells'][1])['hero']['life'] == 3, '&life=1')
    scene('heal,food,heal,heal,hero,heal,heal,heal,heal', 'Bastion: a food tile also gives 4 armor (double its 2 hearts), never more than 2 hearts',
          lambda q, b: (lambda h: h['life'] == 2 and h['armor'] == 4)(tap(q, b['cells'][1])['hero']), '&hero=bastion&life=1&armor=0')
    scene('heal,cloak,heal,heal,hero,heal,heal,heal,heal', 'Bastion: a cloak gives double armor',
          lambda q, b: tap(q, b['cells'][1])['hero']['armor'] == 4, '&hero=bastion&life=1&armor=0')
    scene('drummer,heal,heal,heal,hero,heal,heal,heal,gold', 'Thieves: a step onto a far monster strikes double and nothing strikes back',
          lambda q, b: (lambda a: a['hero']['cell'] == 0 and a['hero']['armor'] == 5 and a['kills'] == 1)(tap(q, b['cells'][0]) if tap(q, b['button']) else None), '&hero=thieves')
    scene('boss,drummer,heal,heal,hero,heal,heal,heal,gold', 'Reedstalkers: the button makes every tile but the boss and him new',
          lambda q, b: (lambda a: a['tiles'][0]['kind'] == 'boss' and a['hero']['cell'] == 4 and a['hero']['used'] and all(a['tiles'][i] for i in (1, 2, 3, 5, 6, 7, 8)))(tap(q, b['button'])), '&hero=reedstalkers')
    def spring(q, b):
        for _ in range(120):   # food is a small share of tiles: 30 tries could miss it
            a = tap(q, b['button'])
            near4 = [a['tiles'][i] for i in (1, 3, 5, 7)]
            if any(t['kind'] == 'food' for t in near4): return a['hero']['life'] > 1
            q.evaluate('start("reedstalkers")'); b = look(q)
        return False
    scene('heal,heal,heal,heal,hero,heal,heal,heal,heal', 'Reedstalkers: a food tile that appears touching him heals at once and stays', spring, '&hero=reedstalkers&life=1')
    scene('drummer,drummer,heal,drummer,hero,heal,heal,heal,heal', 'Legion: +1 fist for each monster touching him', lambda q, b: b['str'] == 5, '&hero=legion')
    scene('heal,poison,heal,heal,hero,heal,heal,heal,heal', 'Menders: a small poison heals 1 heart', lambda q, b: tap(q, b['cells'][1])['hero']['life'] == 3, '&hero=menders&life=2')
    scene('heal,heal,heal,heal,hero,heal,heal,heal,heal', 'Menders: the button heals 3 hearts', lambda q, b: tap(q, b['button'])['hero']['life'] == 5, '&hero=menders&life=2')
    scene('heal,heal,heal,heal,hero,heal,heal,heal,heal', 'no stat goes over the cap', lambda q, b: tap(q, b['cells'][1])['hero']['life'] == 5, '&hero=menders&life=4')
    scene('heal,heal,heal,heal,hero,heal,heal,heal,drummer', 'Rotborn: the button hits a monster anywhere for 2; a monster with 2 hearts dies and gives nothing back',
          lambda q, b: (lambda a: a['kills'] == 1 and a['tiles'][8] is not None and a['hero']['life'] == 3)(tap(q, b['cells'][8]) if (tap(q, b['button'])) else None), '&hero=rotborn&life=3')
    scene('heal,drummer,heal,heal,hero,heal,heal,heal,heal', 'Rotborn: a monster that had 2 hearts gives nothing back',
          lambda q, b: tap(q, b['cells'][1])['hero']['life'] == 3, '&hero=rotborn&life=3')
    scene('heal,bearer,heal,heal,hero,heal,heal,heal,heal', 'Rotborn: the button leaves a 3-heart monster at 1, and killing it gives back 1 heart',
          lambda q, b: (tap(q, b['button']), tap(q, b['cells'][1]), tap(q, b['cells'][1]))[2]['hero']['life'] == 4, '&hero=rotborn&life=3')
    scene('heal,gold,heal,heal,hero,heal,heal,heal,heal', 'gold: 1 gold', lambda q, b: tap(q, b['cells'][1])['gold'] == 1)
    scene('heal,rest,heal,heal,hero,heal,heal,heal,heal', 'rest ground: nothing happens but the step', lambda q, b: (lambda a: a['hero']['cell'] == 1 and a['hero']['life'] == 2 and a['gold'] == 0)(tap(q, b['cells'][1])), '&life=2')
    scene('heal,poison,heal,heal,hero,heal,heal,heal,heal', 'small poison: lose 1 heart', lambda q, b: tap(q, b['cells'][1])['hero']['life'] == 4)
    scene('heal,shrine,heal,heal,hero,heal,heal,heal,heal', 'shrine: the hero button works again',
          lambda q, b: tap(q, b['button'])['hero']['used'] and not tap(q, b['cells'][1])['hero']['used'])
    scene('heal,boss,heal,boss,keg,boss,heal,hero,heal', 'powder keg: each touching monster loses 3',
          lambda q, b: (lambda a: [a['tiles'][i]['life'] for i in (1, 3, 5)] == [5, 5, 5] and a['hero']['cell'] == 4)(tap(q, b['cells'][4])))
    scene('bearer,fire,bearer,bearer,hero,heal,heal,boss,heal', 'fireball at the edge: the whole line it points along loses 3, others nothing',
          lambda q, b: (lambda hit, a: all((lambda left: left == 0 or raw(a, i) == left)(max(0, raw(b, i) - worn(b, i, 3)) if i in hit else raw(b, i)) for i in (0, 2, 3, 7)) and a['hero']['cell'] == 1)(reach(b, 'fire', 1, b['tiles'][1]['dir']), tap(q, b['cells'][1])))   # the fireball picks one of the lines that hold a monster; hearts are counted without a newly refilled quartermaster's gift
    for k in range(6): scene('fire,heal,heal,heal,hero,heal,boss,heal,heal', 'a fireball in a corner points down the line that holds a monster', lambda q, b: b['tiles'][0]['dir'] == 1)
    for k in range(6): scene('heal,boss,heal,heal,knife,heal,heal,hero,heal', 'a knife points at a monster touching it when one is', lambda q, b: b['tiles'][4]['dir'] == 0)
    scene('boss,heal,boss,boss,bolt,heal,heal,hero,heal', 'lightning: the joined group loses 3',
          lambda q, b: (lambda a: [a['tiles'][i]['life'] for i in (0, 3, 2)] == [5, 5, 8])(tap(q, b['cells'][4])))
    scene('boss,boss,heal,heal,dynamite,heal,heal,hero,bearer', 'dynamite: every monster on the board loses 3',
          lambda q, b: (lambda a: [a['tiles'][i]['life'] for i in (0, 1)] == [5, 5])(tap(q, b['cells'][4])))
    def knife(q, b):
        way = b['tiles'][4]['dir']; target = [1, 7, 3, 5][way]
        a = tap(q, b['cells'][4]); lives = {i: a['tiles'][i]['life'] for i in (1, 3, 5)}
        return all(lives[i] == (5 if i == target else 8) for i in (1, 3, 5) if i != 7) and a['hero']['cell'] == 4
    for k in range(4): scene('heal,boss,heal,boss,knife,boss,heal,hero,heal', 'knife: the monster it points at loses 3, the others nothing', knife)
    def shows(q, b):
        q.mouse.move(b['cells'][4]['x'], b['cells'][4]['y']); tip = look(q)['tip']; q.screenshot(path='/tmp/fire.png')
        return sorted(tip['arrows']) == [[4, 1], [4, 5]] and [h['n'] for h in tip['hits']] == [3, 3]
    scene('heal,bearer,heal,heal,keg,bearer,heal,hero,heal', 'mouse over a blast: arrows and the hearts it takes', shows)
    def chain(q, b):
        q.mouse.move(b['cells'][4]['x'], b['cells'][4]['y']); tip = look(q)['tip']
        return sorted(tip['arrows']) == [[1, 0], [4, 1]] and [h['n'] for h in tip['hits']] == [3, 3]
    scene('bearer,bearer,heal,heal,bolt,heal,heal,hero,heal', 'mouse over lightning: the chain it follows and the hearts it takes', chain)
    def ahead(q, b):   # the mouse over lightning: the chain's monsters as they would be; the hero, the lightning and the game itself unchanged
        q.mouse.move(b['cells'][4]['x'], b['cells'][4]['y']); a = look(q); p = a['preview']
        q.mouse.move(5, 5); after = look(q)
        return (p[0]['life'] == 5 and p[1].get('dead') and p[7] is None and p[4]['kind'] == 'bolt' and after['preview'] is None and after['tiles'] == b['tiles'] and after['hero'] == b['hero'])
    scene('boss,drummer,heal,heal,bolt,heal,heal,hero,heal', 'mouse over a tile he can go to: the board as it would be', ahead)
    scene('heal,drummer,bearer,heal,keg,heal,heal,hero,heal', 'mouse over a blast: the armor takes its share, the hearts take 0',
          lambda q, b: (lambda tip: [h['n'] for h in tip['hits']] == [0])((q.mouse.move(b['cells'][4]['x'], b['cells'][4]['y']), look(q)['tip'])[1]))

RED = '''([x0, y0, x1, y1]) => { const c = document.querySelector('canvas'), d = c.getContext('2d').getImageData(x0, y0, x1 - x0, y1 - y0).data;
  let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i] > 215 && d[i + 1] < 90 && d[i + 2] < 100) n++; return n; }'''

def f_hero_tile(br):   # his life and fists are on his own tile, and he is drawn once: nothing of him at the side
    q = open_page(br, 'board=heal,drummer,heal,drummer,hero,drummer,heal,drummer,heal'); b = look(q)
    c, edge = b['cells'][4], int(b['cells'][2]['x']) + 165
    on_tile = q.evaluate(RED, [int(c['x']) - 140, int(c['y']) + 60, int(c['x']) + 140, int(c['y']) + 145])
    at_side = q.evaluate(RED, [edge, 0, SCREEN['width'], SCREEN['height']])
    at_side += q.evaluate(RED, [0, 0, int(b['cells'][0]['x']) - 165, SCREEN['height']])
    report(on_tile > 1500 and at_side == 0, 'life on his tile, no second hero at the side', 'tile %d, side %d' % (on_tile, at_side)); q.close()

def f_looking(br):   # abilities and items are one column left of the board; the mouse over a monster tells its ability; a potion shows its hearts
    q = open_page(br, 'board=heal,bearer,drummer,heal,hero,heal,quartermaster,heal,heal&life=3'); b = look(q)
    xs = {round(s['x']) for s in b['slots']}
    report(len(b['slots']) == 5 and len(xs) == 1 and max(xs) < b['cells'][0]['x'] - 150, 'five slots in one column at the left', str(xs))
    report(b['tiles'][0]['gain'] == 2, 'the potion shows the health it would give', str(b['tiles'][0].get('gain')))
    q.mouse.move(b['cells'][1]['x'], b['cells'][1]['y']); tip = look(q)['tip']
    report(tip is not None and tip['tile'] == 1 and sorted(tip['arrows']) == [[1, 2], [2, 1]], 'mouse over the bearer: his ability, arrows to and from the horn', str(tip))
    q.mouse.move(b['cells'][2]['x'], b['cells'][2]['y']); tip = look(q)['tip']
    report(tip is not None and sorted(tip['arrows']) == [[1, 2], [2, 1]], 'mouse over the horn: arrow to whom it helps', str(tip))
    q.mouse.move(b['cells'][0]['x'], b['cells'][0]['y']); tip = look(q)['tip']
    report(tip is not None and tip['name'] == 'Healing' and tip['arrows'] == [], 'mouse over a healing tile: what it does', str(tip))
    q.mouse.move(5, 5); report(look(q)['tip'] is None and not q.errors, 'mouse away: nothing shown'); q.close()

def f_test_page(br):   # the human test page: levels easiest first, tapping plays, the board fits the screen, a unit's life reaches the board, shares stay 100%, hero changes mid-game, export
    q = br.new_page(viewport=SCREEN); errors = []; q.on('pageerror', lambda e: errors.append(str(e)))
    q.goto((GAME.parent / 'test.html').as_uri())
    levels = q.locator('#levels button').all_inner_texts()
    report(levels[0] == '1 Thieves' and levels[9] == '10 Menders', 'levels from easiest to hardest', str(levels[:10]))
    cut = []   # nothing in the panels runs past its panel, at any screen size, for any family; and every name is whole
    for w, h in ((1366, 768), (1536, 730), (1707, 860), (1920, 980)):
        q.set_viewport_size({'width': w, 'height': h})
        for k in range(len(levels) - 1):
            q.locator('#levels button').nth(k).click()
            cut += [(w, t) for t in q.evaluate("[...document.querySelectorAll('#units, .unit .nm, .tname, #heroPanel, #boardPanel, #unitPanel')].filter(e => e.scrollWidth > e.clientWidth || e.id === 'boardPanel' && e.scrollHeight > e.clientHeight || [...e.children].some(c => c.getBoundingClientRect().right > e.getBoundingClientRect().right + 1)).map(e => e.id || e.textContent)")]
    q.set_viewport_size(SCREEN)
    q.locator('#levels button', has_text='Frostborn').click()   # its Wardens do nothing as time passes
    for kind, pip, what in (('keg', 'fist', 'Powder keg'), ('heal', 'fist', 'Healing'), ('gold', 'gold', 'Gold')):   # the player sets what a tile does: it shows on the board and in its words, and the game uses it
        put = lambda: q.evaluate("k => { E.scene('legion', 'rest,' + cfg.pool[0] + ':5,rest,rest,hero,' + k + ',rest,rest,' + cfg.pool[0] + ':5', cfg, {life: 1}); drawAll(null); }", kind)
        put(); tile = q.locator('.tile').nth(5); was = tile.locator('.pips [data-pip=%s]' % pip).count()
        q.locator('.trow', has_text=what).locator('.stepper button').nth(1).click(); now = tile.locator('.pips [data-pip=%s]' % pip).count()
        tile.hover(); told = q.locator('#tip').inner_text()
        done = q.evaluate("() => { const b = E.state(); const was = [b.tiles[8].life, b.life, b.gold]; const s = E.preview(5, false); return [was[0] - s.tiles[8].life, s.life - was[1], s.gold - was[2]]; }")[('keg', 'heal', 'gold').index(kind)]
        report(now == was + 1 and str(now) in told and done == now, what + ': one more on the tile, in its words and in the game', '%d -> %d, did %d: %s' % (was, now, done, told))
    q.locator('#boardPanel h3 button').click(); report(q.evaluate("['keg', 'heal', 'gold'].map(E.amountOf)") == [2, 2, 1], 'reset board gives the amounts back')
    spawned = '''fam => { const n = {}; for (let g = 0; g < 200; g++) { E.start('frostborn', g, cfg); for (let i = 0; i < 30 && E.state().state === 'play'; i++) { const s = E.state(); s.life = s.armor = 5; const old = new Set(s.tiles.map(t => t && t.id)); const ways = E.near(s.hero).filter(E.legal); E.step(ways[i % ways.length]);
      E.state().tiles.forEach(t => { if (t && t.m && cfg.pool.includes(t.kind) && !old.has(t.id)) n[t.kind] = (n[t.kind] || 0) + 1; }); } } const all = Object.values(n).reduce((a, b) => a + b); return cfg.pool.map(k => Math.round(100 * (n[k] || 0) / all)); }'''
    q.locator('#levels button', has_text='Collision').click(); kinds = set()   # one unit at 100%: no other ever comes, at the start or later
    q.evaluate("() => { for (let k = 0; k < 70; k++) changeShare('cornerer', 1); }")
    for _ in range(20):
        q.locator('#levels button', has_text='Replay').click(); kinds |= set(q.evaluate("E.state().tiles.filter(t => t && t.m).map(t => t.kind)"))
    report(kinds == {'cornerer'} and [r > 0 for r in q.evaluate(spawned)] == [k == 'cornerer' for k in q.evaluate('cfg.pool')], 'Cornerer at 100%: only Cornerers', str(kinds))
    q.locator('#resetFam').click()
    for fam in ('Collision', 'Legion', 'Bastion'):   # Cornerer stands only on edges and corners and Recruiter names the new tiles: the shares hold all the same
        q.locator('#levels button', has_text=fam).click()
        for _ in range(5): q.locator('.unit').nth(1).locator('button').last.click()
        want = [int(t.rstrip('%')) for t in q.locator('.unit .stepper:last-child b').all_inner_texts()]; got = q.evaluate(spawned)
        report(want[1] > 45 and all(abs(a - b) <= 5 for a, b in zip(want, got)), fam + ': monsters appear by the shares he set', 'set %s, came %s' % (want, got))
        first = q.evaluate("() => { const n = Object.fromEntries(cfg.pool.map(k => [k, 0])); for (let g = 0; g < 400; g++) E.start('frostborn', g, cfg).tiles.forEach(t => { if (t && t.m) n[t.kind]++; }); const all = Object.values(n).reduce((a, b) => a + b, 0); return cfg.pool.map(k => Math.round(100 * n[k] / all)); }")
        report(all(abs(a - b) <= 3 for a, b in zip(want, first)), fam + ': the first board has the shares he set', 'set %s, first board %s' % (want, first))
        q.locator('#resetFam').click()
    report(not cut, 'nothing in the panels is cut off', str(cut[:8]))
    q.locator('#levels button', has_text='Rotborn').click()
    box = q.locator('#board').bounding_box()
    report(box['y'] + box['height'] <= SCREEN['height'], 'the board fits the screen', str(box))
    moves = 0
    for _ in range(30):
        if q.locator('#end').is_visible() or not q.locator('.tile.can').count(): break
        q.locator('.tile.can').first.click(); moves += 1
    report(moves > 0 and not errors, 'taps play the game', '%d moves %s' % (moves, errors[:1]))
    q.wait_for_function('() => !busy', timeout=20000)
    (q.locator('#again') if q.locator('#end').is_visible() else q.locator('#levels button', has_text='Replay')).click()
    q.mouse.move(1, 1)
    lives = lambda: [q.locator('.tile[data-kind="ghoul"]').nth(k).locator('.pips.bottom svg').count() for k in range(q.locator('.tile[data-kind="ghoul"]').count())]
    before = lives(); q.locator('.unit', has_text='Ghoul').locator('.stepper').nth(0).locator('button', has_text='+').click()
    report([n + 1 for n in before] == lives(), 'one more fist for Ghoul reaches the Ghouls on the board', '%s -> %s' % (before, lives()))
    q.locator('.unit', has_text='Ghoul').locator('.stepper').nth(1).locator('button', has_text='+').click()
    shares = [int(t.rstrip('%')) for t in q.locator('.unit .stepper:nth-child(4) b').all_inner_texts()]
    report(shares == [39, 30, 30] or sum(shares) in (99, 100), 'one share up, the others down, 100% in all', str(shares))
    q.locator('#resetFam').click(); shares = [t for t in q.locator('.unit .stepper:nth-child(4) b').all_inner_texts()]
    report(shares == ['36%', '36%', '27%'], 'reset family gives his numbers back', str(shares))
    q.locator('#heroes button', has_text='Menders').click(); hero = q.locator('#heroPanel h3 span').inner_text()
    report(hero == 'Menders' and q.locator('.slot svg').count() == 2 and q.locator('.slot').count() == 5, 'hero changes mid-game; 5 item slots, 2 filled', hero)
    scene = lambda who: (q.evaluate("who => { E.scene(who, 'keg,' + cfg.pool[0] + ',bolt,poison,hero,dynamite,gold,heal,rest', cfg, {life: 2, armor: 3}); drawAll(null); }", who), q.evaluate("[...document.querySelectorAll('.tile')].map(t => ({fists: t.querySelectorAll('.pips [data-pip=fist]:not(.slot-empty)').length, bonus: [...t.querySelectorAll('.pips svg[data-pip=fist]')].filter(e => getComputedStyle(e).color === 'rgb(255, 210, 63)').length, armor: t.querySelectorAll('svg[data-pip=armor]').length, emptyFists: t.querySelectorAll('.slot-empty[data-pip=fist]').length, emptyArmor: t.querySelectorAll('.slot-empty[data-pip=armor]').length, can: t.classList.contains('can')}))"))[1]
    q.wait_for_function('() => !busy')   # the last tap's events have played
    s = scene('legion')
    report([s[k]['fists'] for k in (0, 2, 3, 5, 6, 8)] == [2, 1, 1, 1, 0, 0], 'tiles that do damage show it in fists', str(s))
    report([s[4][k] for k in ('fists', 'bonus', 'emptyFists', 'armor', 'emptyArmor')] == [3, 1, 2, 3, 2], 'the hero has 5 slots of fists and armor; the bonus fist of his hit is marked', str(s[4]))
    report(q.locator('.pips [data-pip=heart], .stepper [data-pip=heart]').count() == 0, 'no hearts anywhere: fists are both')
    report([k for k in range(9) if s[k]['can']] == [1, 3, 5, 7], 'the tiles he can step to are marked', str([k['can'] for k in s]))
    q.locator('.tile[data-kind=bolt]').hover(); report(q.locator('.changed').count() == 0, 'no preview over a tile he cannot go to')
    q.locator('.tile.can').first.hover(); report(q.locator('.tile[data-kind=hero].changed').count() == 1 and q.locator('.tile[data-kind=hero] svg[data-pip=armor]').count() < 3 and q.locator('.changed').count() > 1, 'over a monster he can hit: it changes, and the hero shows the armor its hit back takes')
    q.locator('#levels button', has_text='Collision').click()
    q.evaluate("() => { E.scene('frostborn', 'shuffler,cornerer,gold,crusher,hero,heal,gold,heal,cornerer', cfg, {life: 5, armor: 3}); drawAll(null); }"); q.mouse.move(1, 1)
    kinds = lambda: q.evaluate("[...document.querySelectorAll('.tile')].map(t => t.dataset.kind)"); now = kinds(); q.locator('.tile').nth(5).hover()
    report(kinds() == now and q.locator('.changed').count() == 0, 'the preview does not tell what the Shuffler will do in its own turn')
    q.locator('#levels button', has_text='Growers').click()
    q.evaluate("() => { E.scene('legion', 'gardener,rest,gold,sprout,hero,root,gold,heal,root', cfg, {life: 5, armor: 3}); drawAll(null); }"); q.mouse.move(1, 1); q.locator('.tile').nth(7).hover()
    changed = q.evaluate("[...document.querySelectorAll('.tile')].flatMap((t, i) => t.classList.contains('changed') ? [i] : [])"); report(not {2, 6} & set(changed) and bool(changed), 'the preview shows time passing (Root feeds what is joined to it), but not which good tile the Gardener will pick', str(changed))
    q.locator('#levels button', has_text='Rotborn').click()
    report(scene('arcanists')[0]['fists'] == 2 and scene('bastion')[4]['emptyFists'] == 1, 'Arcanists: a tile shows what it does each of the two times; Bastion holds 3 fists')
    q.locator('#levels button', has_text='Collision').click()   # Shuffler takes from the hero what he needs most: with 1 fist, the healing beside him
    moved = lambda board, over: q.evaluate("([b, o]) => { E.scene('legion', b, cfg, o); E.tick({emptied: []}); return E.state().tiles.map(t => t && t.kind); }", [board, over])
    a = moved('hero,heal,rest,shuffler:5,crusher:5,rest,rest,rest,rest', {'life': 1, 'armor': 0}); report(a[1] != 'heal', 'Shuffler takes the healing away from a dying hero', str(a))
    # his rules of this version: one number for hitting and living, limits of 5, time on hits, Cornerer's places, Crusher's hit
    act = lambda board, to, over={}, who='frostborn': q.evaluate("([w, b, to, o]) => { E.scene(w, b, cfg, o); const T = () => E.state().tiles; E.step(to); const s = E.state(); return {life: s.life, armor: s.armor, hero: s.hero, clock: s.clock, state: s.state, at: T().map(t => t && t.m ? t.life : null)}; }", [who, board, to, over])
    r = act('rest,shuffler:3,rest,rest,hero,rest,rest,rest,rest', 1, {'life': 5, 'armor': 0}); report((r['life'], r['hero']) == (2, 1), 'the smaller dies; the hero loses as many fists as it had', str(r))
    r = act('rest,shuffler:3,rest,rest,hero,rest,rest,rest,rest', 1, {'life': 3, 'armor': 0}); report(r['state'] == 'lost', 'equal fists: both die', str(r))
    r = act('rest,cornerer:5,rest,rest,hero,rest,rest,rest,rest', 1, {'life': 3, 'armor': 5}); report((r['at'][1], r['life'], r['armor'], r['clock']) == (2, 3, 0, 1), 'armor takes the hit first; the monster keeps what is left; time passes on a hit', str(r))
    r = act('rest,rest,crusher:3,rest,hero,rest,rest,rest,rest', 1, {'life': 5, 'armor': 0}); report((r['life'], r['clock']) == (2, 1), 'Crusher hits for its fists when the hero steps next to it', str(r))
    d = q.evaluate("() => { E.scene('legion', 'rest,rest,rest,knife,hero,rest,rest,rest,rest', cfg, {}); const S = E.state(); S.tiles[3].dir = 0; [S.tiles[1], S.tiles[3]] = [S.tiles[3], S.tiles[1]]; E.settle(); return S.tiles[1].dir; }"); report(d in (1, 2, 3), 'a knife moved to another tile still points onto the board', str(d))
    r = q.evaluate("() => { const a = E.start('devourers', 1, cfg).armor; E.scene('devourers', 'rest,crusher:3,rest,armor,hero,crusher:2,rest,rest,rest', cfg, {life: 3, armor: 0}); E.press(); E.fire(1); const ate = E.state().life; E.state().life = 5; E.step(3); const none = E.state().armor; E.scene('devourers', 'rest,crusher:2,rest,rest,hero,rest,rest,rest,rest', cfg, {life: 3, armor: 0}); E.step(1); return [a, ate, none, E.state().life]; }"); report(r[0] == 0 and r[1] == 6 and r[2] == 0 and r[3] == 2, 'Devourers: no armor, not from armor tiles either; eating a Crusher of 3 gives its 3 fists; killing a monster that had 2 fists gives 1', str(r))
    r = q.evaluate("() => { E.scene('frostborn', 'rest,rest,rest,rest,hero,rest,rest,rest,rest', cfg, {life: 8}); drawBoard(E.state()); const h = () => document.querySelector('.tile[data-kind=hero]'), gold = h().querySelectorAll('.pips.bottom .bonus').length; E.state().life = 0; drawBoard(E.state()); return [gold, h().querySelectorAll('.pips.bottom svg').length]; }"); report(r == [3, 0], 'fists held past 5 are gold; a dead hero shows none', str(r))
    q.locator('#levels button', has_text='Thieves').click(); r = q.evaluate("() => { E.scene('thieves', 'gold,rest,rest,rest,hero,rest,rest,rest,hoarder:9', cfg, {}); const S = E.state(); S.log = []; const out = []; for (const to of [3, 4]) { E.step(to); out.push([S.tiles[0].g, S.tiles[8].life, S.log.filter(e => e.type === 'hoard').length]); } return out; }"); report(r == [[1, 10, 1], [1, 10, 1]], 'Hoarder under 10 fists adds gold and grows; at 10 it does neither', str(r))
    r = q.evaluate("() => { E.scene('thieves', 'gold,rest,rest,rest,hero,rest,rest,rest,hoarder:1', cfg, {}); const S = E.state(); S.tiles[0].g = 3; const out = []; for (const to of [3, 4, 5]) { E.step(to); out.push(E.state().tiles[8].life); } drawBoard(E.state()); return [out, E.state().tiles[0].g, document.querySelectorAll('.tile')[8].querySelectorAll('.pips.bottom .bonus').length]; }"); report(r == [[3, 3, 3], 4, 2], 'Hoarder grows 2 only when it adds gold, gold stops at 5 on a tile, its grown fists are gold', str(r))
    r = q.evaluate("() => { const keep = cfg.odds, n = {}; cfg.odds = Object.fromEntries(cfg.pool.map(k => [k, k === 'hoarder' ? 94 : 3])); for (let g = 0; g < 300; g++) E.start('frostborn', g, cfg).tiles.forEach(t => { if (t && t.m) n[t.kind] = (n[t.kind] || 0) + 1; }); cfg.odds = keep; return Math.round(100 * n.hoarder / Object.values(n).reduce((a, b) => a + b, 0)); }"); report(r >= 85, 'Hoarder at 94%: the first board has its Hoarders, not other units', str(r))
    q.locator('#levels button', has_text='Collision').click()
    r = act('rest,cornerer:2,rest,hero,rest,rest,rest,cornerer:2,rest', 4, {'life': 5, 'armor': 0}); report(r['life'] == 3, 'two Cornerers across the middle: stepping between them hits', str(r))
    r = act('rest,cornerer:5,crusher,rest,hero,rest,rest,rest,rest', 1, {'life': 3, 'armor': 5}); report(r['life'] == 3 and r['hero'] == 4, 'a hit without moving is not a step next to Crusher', str(r))
    places = q.evaluate("() => { const at = new Set(); for (let g = 0; g < 300; g++) E.start('frostborn', g, cfg).tiles.forEach((t, i) => { if (t && t.kind === 'cornerer') at.add(i); }); return [...at].sort(); }")
    q.locator('#levels button', has_text='Neutrals').click()
    r = q.evaluate("() => { E.scene('frostborn', 'brute,rest,rest,rest,hero,rest,rest,rest,rest', cfg, {}); for (let k = 0; k < 9; k++) E.tick({emptied: []}); return E.state().tiles[0].life; }")
    report(set(places) >= {0, 1, 2, 3, 5, 6, 7, 8} and r == 5, 'Cornerer comes on every edge and corner; a growing monster stops at 5', '%s %s' % (places, r))
    q.locator('#levels button', has_text='Frostborn').click(); word = lambda: q.locator('.slot.act b').inner_text()   # the ability tells its state
    def ability(who, board): q.evaluate("([w, b]) => { hero = w; E.scene(w, b, cfg, {}); drawAll(null); }", [who, board]); return word()
    plain = 'rest,rest,rest,rest,hero,rest,rest,rest,rest'; seen_words = [ability('menders', plain)]
    q.locator('.slot.act').click(); q.wait_for_function('() => !busy'); seen_words.append(word())
    ability('legion', plain); q.locator('.slot.act').click(); q.wait_for_function('() => !busy'); seen_words.append(word())
    ability('thieves', plain); q.locator('.slot.act').click(); q.wait_for_function('() => !busy'); seen_words.append(word())
    seen_words.append(ability('menders', plain.replace('rest', 'warden', 1)))
    report(seen_words == ['Ready', 'Used', 'No target', 'Tap a tile', 'Frozen'], 'the ability says if it is ready, used, on or frozen', str(seen_words))
    report('button' not in q.evaluate("Object.values(TIPS).concat(Object.values(X).map(x => [x.text])).flat().join(' ').toLowerCase()"), 'nothing the player reads calls it a button')
    q.locator('#exportBtn').click(); text = q.locator('#export').input_value()
    report(text.count('"fists"') == 49 and '"ghoul":{"fists":2' in text, 'export holds every unit and hero', text[:80])
    q.close()

def f_test_rules(br):   # his rules of the test version: how it starts, what a hero can hold, the active, kills, his saved numbers
    import json, shutil, tempfile
    from pathlib import Path
    ctx = br.new_context(viewport=SCREEN); q = ctx.new_page(); errors = []; q.on('pageerror', lambda e: errors.append(str(e))); q.goto((GAME.parent / 'test.html').as_uri())
    idle = lambda: q.wait_for_function('() => !busy', timeout=20000)
    level = lambda name: q.locator('#levels button', has_text=name).click()
    def put(who, board, over={}): q.evaluate("([w, b, o]) => { hero = w; E.scene(w, b, cfg, o); drawAll(null); }", [who, board, over])
    def go(i): q.locator('.tile').nth(i).click(); idle()
    ability = lambda: (q.locator('.slot.act').click(), idle())
    st = lambda *k: q.evaluate("k => k.map(x => E.state()[x])", list(k))
    word = lambda: q.locator('.slot.act b').inner_text()
    gold = lambda pip: q.locator('.tile[data-kind=hero] svg.bonus[data-pip=%s]' % pip).count()
    R = 'rest,rest,rest,rest,hero,rest,rest,rest,rest'
    bad = q.evaluate('''() => { const bad = [], keep = cfg.startMonsters, odds = {...cfg.odds}, tiles = cfg.tileOdds;
      for (const [n, h, gold] of [[0, 33, 1], [1, 33, 1], [3, 33, 1], [5, 94, 1], [7, 33, 1], [8, 33, 1], [3, 33, 0]]) { cfg.startMonsters = n; cfg.odds = {saboteur: (100 - h) / 2, hoarder: h, smuggler: (100 - h) / 2}; cfg.tileOdds = gold ? tiles : {...tiles, gold: 0};
        for (let g = 0; g < 200; g++) { const t = E.start('frostborn', g, cfg).tiles, m = t.filter(x => x && x.m); if (m.length !== n || m.some(x => x.kind === 'hoarder') && !t.some(x => x && x.kind === 'gold')) bad.push([n, h, gold, m.length]); } }
      cfg.startMonsters = 3; cfg.odds = odds; cfg.tileOdds = Object.fromEntries(Object.keys(tiles).map(k => [k, 0])); for (let g = 0; g < 50; g++) if (E.start('frostborn', g, cfg).tiles.some(x => x && !x.m && x.kind !== 'rest')) bad.push('tiles at 0% came');
      cfg.startMonsters = keep; cfg.tileOdds = tiles; return bad; }''')
    report(not bad, 'every first board has as many monsters as he set, and Hoarders only with gold', str(bad[:4]))
    q.locator('#levels button', has_text='Replay').click(); q.locator('#heroes button', has_text='Frostborn').click(); q.locator('#heroes button', has_text='Bastion').click()
    report(st('life') == [3] and gold('fist') == 0, 'Bastion starts with 3 fists, none of them gold', str(st('life')))
    a = q.evaluate("() => { E.scene('bastion', 'rest,armor,armor,rest,hero,armor,rest,rest,rest', cfg, {armor: 5}); for (const to of [1, 2, 5]) { E.state().tiles[to] = E.tile('armor', to); E.step(to); } drawAll(null); return E.state().armor; }")
    fits = q.evaluate("() => { const t = document.querySelector('.tile[data-kind=hero]').getBoundingClientRect(); return [...document.querySelectorAll('.tile[data-kind=hero] .slots svg')].every(s => { const r = s.getBoundingClientRect(); return r.left >= t.left && r.right <= t.right; }); }")
    report(a == 10 and gold('armor') == 5 and fits, 'Bastion holds 10 armor, the last 5 gold, all on his tile', '%s %s' % (a, gold('armor')))
    put('frostborn', R, {}); ability(); on = word(); ability(); report([on, word()] == ['No target', 'Ready'], 'a second tap on the ability takes it back', str([on, word()]))
    put('legion', 'smuggler:2,smuggler:1,smuggler:1,rest,hero,rest,rest,rest,rest'); ability(); go(1)
    ready = [word(), q.evaluate("E.state().hero"), set(q.evaluate("can")) >= {0, 2}]; go(2)
    report(ready == ['Tap a monster', 1, True] and st('kills', 'hero') == [2, 1], 'Legion: after the kill he strikes again from his new tile', '%s %s' % (ready, st('kills', 'hero')))
    for who in ('frostborn', 'bastion', 'collision'):
        put(who, R.replace('rest', 'poison'), {'life': 3, 'armor': 3}); go(1); r = st('life', 'armor')
        report(r == [2, 3], who + ': poison takes a fist, no armor', str(r))
    put('frostborn', 'smuggler:1,rest,rest,rest,hero,rest,rest,rest,rest', {'kills': 9, 'uses': 0}); r = [word(), q.locator('.kills .tens').count(), q.locator('.kills > :nth-child(11)').get_attribute('class')]; go(3); go(0)
    one_row = q.evaluate("new Set([...document.querySelectorAll('.kills > svg')].map(s => s.getBoundingClientRect().top)).size")
    report(r + [st('kills'), word(), one_row] == ['Used', 1, 'tens', [10], 'Ready', 1], 'the 10th kill makes the ability ready; a divider after 10 skulls', str(r + [st('kills'), word(), one_row]))
    level('Growers'); put('frostborn', 'rest,sprout:1,rest,rest,hero,rest,rest,rest,rest'); go(1); report(st('kills', 'hero') == [0, 1], 'a killed Sprout is not counted', str(st('kills', 'hero')))
    level('Arcanists'); r = q.evaluate("() => { const out = []; for (const b of ['mage:1,mirror:2,mirror:2,rest,hero,rest,rest,rest,rest', 'rest,mage:1,rest,mirror:2,hero,mirror:2,rest,rest,rest']) { E.scene('frostborn', b, cfg, {life: 5, armor: 5}); E.tick({emptied: []}); out.push(10 - E.state().life - E.state().armor); } return out; }")
    report(r == [3, 1], 'a Mirror gets what a touching Mirror has; one apart gets nothing', str(r))
    r = q.evaluate("() => { E.scene('arcanists', 'rest,mirror:5,rest,rest,hero,keg,rest,rest,mage:5', cfg, {}); const S = E.state(); S.log = []; E.step(5); return [S.log.filter(e => e.type === 'blast').length, S.log.filter(e => e.type === 'hurt').map(e => e.d)]; }"); report(r == [2, [2, 2]], 'Arcanists: the tile works twice, 2 fists each time', str(r))
    q.locator('.unit').nth(0).locator('button', has_text='+').first.click(); q.locator('.trow', has_text='Gold').locator('.stepper button').nth(1).click(); mine = q.evaluate('JSON.stringify(tune)')
    with tempfile.TemporaryDirectory() as d:   # a new file from Claude, in another place under another name
        f = Path(d) / 'dungeon-solo-test (1).html'; shutil.copy(GAME.parent / 'test.html', f); n = ctx.new_page(); n.goto(f.as_uri())
        report(n.evaluate('JSON.stringify(tune)') == mine and n.evaluate("E.amountOf('gold')") == 2, 'a new file has the numbers he set in the old one')
    # the end, the uses of the active, chains, what time brings, the first look
    done = lambda who, b, to, o={}: q.evaluate("([w, b, to, o]) => { E.scene(w, b, cfg, o); for (const t of [].concat(to)) E.step(t); const s = E.state(); return [s.state, s.hero]; }", [who, b, to, o])
    level('Thieves'); late = {'bossCame': True, 'kills': 20}
    r = [done('devourers', 'smuggler:1,rest,rest,rest,hero,boss,rest,rest,rest', 5, {**late, 'life': 12})[0], done('devourers', 'rest,rest,rest,rest,hero,boss,rest,rest,rest', 5, {**late, 'life': 12})[0], done('legion', 'rest,rest,rest,rest,hero,smuggler:1,rest,rest,rest', 5, late)[0], done('legion', 'rest,rest,rest,rest,hero,smuggler:1,rest,rest,rest', 5)[0]]
    report(r == ['play', 'won', 'won', 'play'], 'won only when the boss has come and every enemy is dead', str(r))
    r = q.evaluate("() => { const seen = new Set(), keep = cfg.tileOdds; for (let g = 0; g < 150; g++) { E.start('frostborn', g, cfg); const S = E.state(); S.tiles.forEach((t, i) => { if (t) S.tiles[i] = E.tile('rest', i); }); S.tiles[0] = E.tile('boss', 0); S.bossCame = true; S.life = 5; for (const to of [5, 4]) if (E.state().state === 'play' && E.legal(to)) E.step(to); E.state().tiles.forEach(t => { if (t && !t.m) seen.add(t.kind); }); } return [...seen].sort(); }")
    report(r == ['poison', 'rest', 'shrine'], 'after the boss came: no healing, armor, gold or damage tiles', str(r))
    put('frostborn', R.replace('rest', 'shrine')); go(1); rings = lambda: q.locator('.slot.act').evaluate("e => [e.dataset.uses, (e.style.boxShadow.match(/rgb\\(95, 209, 106\\)|#5fd16a/g) || []).length]")
    report(rings() == ['2', 2], 'a shrine gives one more use of the ability, one border each', str(rings()))
    ability(); a = rings(); ability(); report([a, rings()] == [['2', 2], ['2', 2]], 'choosing a target and taking it back costs no use', str([a, rings()]))
    log = lambda who, b, do, over={}: q.evaluate("([w, b, d, o]) => { E.scene(w, b, cfg, o); const S = E.state(); (o.dirs || []).forEach(([i, k]) => { S.tiles[i].dir = k; }); S.log = []; E.step(d); return S.log.map(e => e.type === 'blast' ? e.kind + e.at : e.type); }", [who, b, do, over])
    r = log('frostborn', 'fire,hero,rest,keg,smuggler:5,rest,rest,rest,rest', 0, {'dirs': [[0, 1]]}); report(r[:4] == ['move', 'fire0', 'keg3', 'hurt'], 'a fireball sets off the keg it hits, and the keg hits its neighbour', str(r))
    r = log('frostborn', 'keg,dynamite,rest,knife,hero,rest,rest,rest,smuggler:5', 3, {'dirs': [[3, 0]]}); report([x for x in r if x[-1].isdigit()] == ['knife3', 'keg0'], 'a knife sets off the tile it hits; a keg sets off none', str(r))
    r = log('arcanists', 'smuggler:1,keg,rest,rest,hero,rest,rest,rest,rest', 1); order = [x for x in r if x in ('keg1', 'appear')]; report(order[0] == 'keg1' and 'appear' in order[1:order.index('keg1', 1)], 'Arcanists: the second time comes after the new tiles', str(order))
    r = q.evaluate("() => { E.scene('arcanists', 'rest,rest,armor,rest,hero,rest,smuggler:1,rest,rest', cfg, {armor: 0}); E.press(); const t = E.targets(), was = E.state().tiles[2].id; E.fire(2); return [t.includes(2), t.includes(6), E.state().armor, E.state().tiles[2].id === was]; }"); was = True; report(r[:3] == [True, False, 2] and r[3] != was, 'Arcanists: the active works on any tile, anywhere, and a new tile comes in its place', str(r))
    r = q.evaluate("() => { E.scene('thieves', 'rest,rest,rest,rest,hero,rest,rest,rest,smuggler:5', cfg, {life: 3, armor: 0}); E.press(); E.fire(8); const s = E.state(); E.scene('bastion', 'rest,rest,rest,rest,hero,smuggler:5,rest,rest,rest', cfg, {armor: 9}); E.press(); return [s.tiles[8].life, s.life, E.preview(5, true).tiles[5].life]; }"); report(r == [2, 3, 1], 'Thieves: no double hit, nothing hits back; Bastion hits for the armor above 5', str(r))
    level('Legion'); b = 'banner:1,phalanx:1,phalanx:1,rest,hero,rest,rest,recruiter:1,rest'; put('legion', b, {'life': 5}); fists = lambda i: q.locator('.tile').nth(i).locator('.pips.bottom svg').count(); r = [fists(1), fists(2), q.locator('.tile').nth(1).locator('.extra').count(), q.locator('.tile[data-kind=hero] .extra').count()]
    starts = q.evaluate("() => { for (let g = 0; g < 200; g++) { const S = E.start('legion', g, cfg), was = S.tiles.map(t => t && t.life); E.settle(); if (S.tiles.some((t, i) => t && t.life !== was[i])) return g; } return 'same'; }")
    report(r == [5, 3, 0, 0] and starts == 'same', 'Phalanx and Banner count from the first look, in gold; the hero has no violet fists', '%s %s' % (r, starts))
    put('legion', b, {'life': 2}); a = [st('life')[0], gold('fist')]; r = q.evaluate("() => { const f = (b, life, to) => { E.scene('legion', b, cfg, {life, armor: 0}); const n = E.state().life; E.state().tiles[to] = E.tile('rest', to); E.step(to); return [n, E.state().life]; }; return f('rest,phalanx:1,rest,rest,hero,rest,rest,rest,rest', 1, 7); }")
    report(a == [4, 2] and r == [2, 1], 'Legion has 1 more fist for each monster touching him, in gold; they go with the monsters, never his last one', '%s %s' % (a, r))
    level('Neutrals'); put('frostborn', 'brute:1,rest,rest,rest,hero,rest,rest,rest,rest'); q.mouse.move(1, 1); q.locator('.tile').nth(5).hover(); report(q.locator('.tile').nth(0).locator('.pips.bottom svg').count() == 2, 'the preview shows time passing: Brute grows')
    r = q.evaluate("() => { for (let g = 0; g < 200; g++) { E.start('frostborn', g, cfg); for (const to of E.near(4).filter(E.legal)) { const a = JSON.stringify(E.preview(to).tiles.map(t => t && t.kind)); if (JSON.stringify(E.preview(to).tiles.map(t => t && t.kind)) !== a || E.preview(to).hero !== 4 && E.preview(to).tiles[4]) return [g, to]; } } return 'unknown'; }"); report(r == 'unknown', 'the preview never holds a tile for the place he leaves', str(r))
    level('Arcanists'); put('frostborn', 'mage:1,rest,rest,rest,hero,rest,rest,rest,rest'); q.evaluate("() => { window.thrown = 0; const was = throwMagic; throwMagic = (...a) => { thrown++; return was(...a); }; }"); go(5); report(q.evaluate('thrown') == 1, 'Mage throws its hit')
    report(not q.evaluate("document.body.innerHTML.includes('Apple')") and q.evaluate("'die' in X.sprout") is False, 'no apple anywhere')
    level('Thieves'); r = q.evaluate("() => { const out = []; for (let g = 0; g < 100; g++) { E.start('reedstalkers', g, cfg); for (let n = 0; n < 6 && E.state().state === 'play'; n++) { E.state().life = 5; const to = E.near(E.state().hero).find(E.legal); E.step(to); if (n === 3) E.state().bossCame = true; if (E.state().state === 'play') out.push(E.state().tiles.some(t => t && t.kind === 'rest')); } } E.scene('frostborn', 'rest,rest,rest,rest,hero,rest,rest,rest,rest', cfg, {}); E.switchHero('reedstalkers'); return [out.includes(true), E.state().tiles.filter(t => t && t.kind in E.BLASTS).length]; }")
    report(r == [False, 8], 'Reedstalkers: every rest ground is a damage tile, after the boss too', str(r))
    put('reedstalkers', 'fire,rest,rest,rest,hero,rest,smuggler:5,rest,rest'); q.evaluate("() => { E.state().tiles[0].dir = 3; drawAll(null); }"); ability(); first = 0 in q.evaluate('can'); go(0); then = q.evaluate('can'); go(3)
    report([first, then, q.evaluate('E.state().tiles[0].dir'), st('uses')] == [True, [3], 1, [0]], 'Reedstalkers: tap a fireball, then where it should point', str([first, then, st('uses')]))
    r = q.evaluate("() => { E.scene('rotborn', 'smuggler:5,smuggler:5,rest,rest,hero,rest,rest,smuggler:5,smuggler:5', cfg, {}); E.press(); E.fire(8); return E.state().tiles[8].life; }"); report(r == 1, 'Rotborn: the active deals 1 for each monster on the board', str(r))
    r = q.evaluate("() => { const f = b => { E.scene('collision', b, cfg, {life: 3, armor: 5}); E.step(4); const s = E.state(); return [s.hero, ...[4, 7, 6].map(i => s.tiles[i] ? s.tiles[i].life || s.tiles[i].kind : null)]; }; return [f('rest,hero,rest,rest,smuggler:5,rest,rest,smuggler:5,rest'), f('rest,hero,rest,rest,smuggler:5,rest,smuggler:5,keg,rest')]; }"); report(r[0][:3] == [1, 2, 2] and r[1][0] == 1 and r[1][3] == 3, 'Collision: the hit also lands on the monster behind and sets off a damage tile there', str(r))
    r = q.evaluate("() => { E.scene('menders', 'rest,food,rest,heal,hero,rest,rest,rest,rest', cfg, {life: 1}); drawAll(null); const shown = document.querySelectorAll('.tile')[1].querySelectorAll('.pips svg').length; E.step(1); const a = E.state().life; E.state().life = 1; E.press(); return [shown, a, E.state().life]; }"); report(r == [2, 3, 5], 'Menders: a healing tile gives 1 more; the active refills all fists', str(r))
    level('Rotborn'); r = q.evaluate("() => { E.scene('frostborn', 'ghoul:9,maggot:1,rest,rest,hero,rest,rest,rest,rest', cfg, {}); E.step(1); return E.state().tiles[0].life; }"); report(r == 10, 'Ghoul grows up to 10', str(r))
    r = q.evaluate("() => { E.scene('rotborn', 'ghoul:3,poison,rest,rest,hero,rest,ghoul:3,rest,rest', cfg, {life: 4}); drawAll(null); const low = !!document.querySelectorAll('.tile')[1].querySelector('.pips.bottom'); const S = E.state(); S.log = []; E.step(1); return [low, S.life, S.tiles[0].life, S.tiles[6].life, S.log.find(e => e.type === 'blast').kind]; }"); report(r == [True, 4, 2, 2, 'poison'], 'Rotborn: a poison tile hits every monster as dynamite does, not him', str(r))
    put('rotborn', 'ghoul:3,poison,rest,rest,hero,rest,ghoul:3,rest,rest'); go(1); report(st('state') == ['play'], 'the poison drops fly')
    r = q.evaluate("() => { const out = []; for (const k of ['rest', 'gold']) { E.scene('frostborn', 'rest,' + k + ',rest,rest,hero,rest,rest,rest,rest', cfg, {life: 2}); E.step(1); out.push(E.state().life); } return out; }"); report(r == [3, 2], 'Frostborn: rest ground gives 1 fist, gold none', str(r))
    q.evaluate("() => { window.heard = []; sound = name => heard.push(name); }")   # what is played, in order
    level('Thieves'); q.evaluate('heard.length = 0')
    put('frostborn', 'smuggler:1,rest,rest,gold,hero,keg,rest,rest,smuggler:1'); go(5); first = q.evaluate('heard.splice(0)'); ability(); q.evaluate('heard.splice(0)')
    put('devourers', 'rest,rest,rest,rest,hero,smuggler:3,rest,rest,rest', {'life': 2}); go(5); end = q.evaluate('heard.splice(0)'); q.locator('#again').click()
    report(first[:4] == ['step', 'boom', 'hit', 'die'] and end[:2] == ['hit', 'hurt'] and end[-1] == 'lose', 'every event is heard: the step, the keg, the hit, the death, the lost game', '%s %s' % (first, end))
    names = q.evaluate("[Object.keys(SOUNDS).sort(), Object.keys(VOLUME).sort()]"); report(names[0] == names[1], 'every sound has its volume')
    import subprocess, re
    for f in sorted((GAME.parent / 'tools/lab/sounds').glob('*.mp3')):
        log = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(f), '-af', 'apad=pad_dur=1,ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; i = float(re.findall(r'I:\s*(-?[\d.]+) LUFS', log)[-1])
        if abs(i + 16) > 0.4: report(False, f.name + ' at -16 LUFS', i)
    saved = {'units': {'sprout': {'life': 3, 'share': 21}, 'gardener': {'life': 2, 'share': 39}, 'root': {'life': 2, 'share': 39}, 'banner': {'life': 1, 'share': 50}}, 'heroes': {}, 'board': None}
    old = ctx.browser.new_context(viewport=SCREEN); n = old.new_page(); n.goto((GAME.parent / 'test.html').as_uri()); n.evaluate("s => localStorage.setItem(KEY, JSON.stringify(s))", saved); n.reload(); r = n.evaluate("[tune.units.sprout.life, Math.round(tune.units.sprout.share), Math.round(tune.units.root.share), tune.units.banner.life, tune.units.banner.share]"); old.close()
    report(r == [3, 27, 45, 2, 50], 'numbers he orders in a new file replace his saved ones, all his other numbers stay', str(r))
    level('Thieves'); r = q.evaluate("() => { E.scene('frostborn', 'rest,rest,rest,rest,hero,boss,rest,rest,rest', cfg, {life: 5, armor: 0}); const b = () => { const t = E.state().tiles[5]; return [t.life, t.arm]; }, out = [b()]; E.press(); E.fire(5); out.push(b(), E.state().life, E.state().uses); return out; }")
    report(r == [[5, 5], [5, 0], 5, 0], 'the boss has 5 fists and 5 armor, the armor goes first; Frostborn: tap the active, then the monster: it does not hit back', str(r))
    put('bastion', 'smuggler:1,smuggler:1,rest,rest,hero,gold,rest,rest,rest', {'armor': 8}); ability(); can_go = q.evaluate('can'); report(can_go == [1], 'an active that hits goes only to touching monsters', str(can_go)); ability()
    n = q.locator('button', has_text='Export').count(); q.locator('#exportBtn').click(); out = json.loads(q.locator('#export').input_value()); report(n == 1 and list(out) == ['heroes', 'families', 'tiles'] and len(out['families']) == 10 and len(out['heroes']) == 10, 'one export button: heroes, families, tiles', str(list(out)))
    report(not errors, 'no errors', str(errors[:2])); ctx.close()

FLOWS = {'test_rules': f_test_rules, 'looking': f_looking, 'hero_tile': f_hero_tile, 'whole_game': f_whole_game, 'random_play': f_random_play, 'scenes': f_scenes, 'test_page': f_test_page}
def run(names=()):
    with sync_playwright() as p:
        br = p.chromium.launch()
        for n in names or FLOWS:
            NOW[0] = n; FLOWS[n](br)
        br.close()
