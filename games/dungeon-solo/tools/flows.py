# Flow tests: what he does, in the running game, by tapping only. The page is only read (window.look: what is drawn and where).
# The expected numbers are his approved rules, written out here again: after every tap the board is checked against them.
import pathlib, random
from playwright.sync_api import sync_playwright
GAME = pathlib.Path(__file__).resolve().parent.parent / 'dungeon-solo.html'
SCREEN = {'width': 1920, 'height': 980}   # the page's size on his screen
BASE = {'spearman': (3, 1), 'bearer': (3, 1), 'rank': (3, 1), 'captain': (3, 1), 'drummer': (2, 0), 'boss': (8, 2)}   # life, strength
LINES = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8]]
NOW = ['']
def report(ok, name, seen=''): print('%-4s [%s] %-52s %s' % ('PASS' if ok else 'FAIL', NOW[0], name, seen))
def near(i): return [j for j in range(9) if abs(i//3 - j//3) + abs(i%3 - j%3) == 1]
SUPPLIES = {'heal': 'life', 'armor': 'armor'}   # tile kind: what it fills
BLASTS = {'keg': 2, 'fire': 1, 'bolt': 1}
def reach(b, kind, at):
    if kind == 'fire': return [j for j in range(9) if j != at and (j//3 == at//3 or j%3 == at%3) and monster(b, j)]
    hit = [j for j in near(at) if monster(b, j)]
    if kind == 'bolt':
        for i in hit: hit += [j for j in near(i) if j != at and monster(b, j) and j not in hit]
    return hit
def monster(b, i): return b['tiles'][i] is not None and b['tiles'][i]['kind'] in BASE
def strength(b, i):
    k = b['tiles'][i]['kind']; bonus = sum(monster(b, j) and b['tiles'][j]['kind'] == 'drummer' for j in near(i))
    if k == 'spearman': bonus += min(2, sum(monster(b, j) for j in near(i)))
    if k == 'captain' and all(monster(b, j) for j in near(i) if j != b['hero']['cell']): bonus += 2
    if k in ('rank', 'boss') and any(i in l and all(monster(b, c) for c in l) for l in LINES): bonus += 1
    return BASE[k][1] + min(2, bonus)
def hurt(b, i): return max(1, 3 - (b['tiles'][i]['kind'] in ('bearer', 'boss') and any(monster(b, j) for j in near(i))))

def look(q): return q.evaluate('look()')
def settle(q): q.wait_for_function('!look().busy', timeout=8000, polling=10); return look(q)
def tap(q, p): q.mouse.click(p['x'], p['y']); return settle(q)
def open_page(browser, query):
    q = browser.new_page(viewport=SCREEN); q.errors = []; q.on('pageerror', lambda e: q.errors.append(str(e)))
    q.goto(GAME.as_uri() + '?speed=40&' + query); q.wait_for_function('window.look'); return q

def wrong(b, a, to):   # what a tap on the neighbour `to` got wrong, going from board b to board a
    t, hero, out = b['tiles'][to], b['hero'], []
    life, armor, moved = hero['life'], hero['armor'], True
    if t['kind'] == 'heal': life = min(5, life + 3)
    elif t['kind'] == 'armor': armor = min(5, armor + 3)
    elif t['kind'] in BLASTS: return wrong_blast(b, a, to)
    else:
        hit = 0 if hero['armed'] else strength(b, to)
        armor, life = max(0, armor - hit), max(0, life - max(0, hit - armor))
        left = max(0, t['life'] - hurt(b, to))
        if life == 0:
            return [] if a['state'] == 'lost' else ['no loss at 0 life']
        moved = left == 0
        if not moved and (a['tiles'][to] is None or a['tiles'][to]['life'] != left): out.append('survivor life %s, expected %d' % (a['tiles'][to], left))
    won = moved and t['kind'] == 'boss'
    kills = b['kills'] + (moved and t['kind'] in BASE and t['kind'] != 'boss')
    if not won: life = min(5, life + 1)
    if a['hero']['life'] != life: out.append('life %d, expected %d' % (a['hero']['life'], life))
    if a['hero']['armor'] != armor: out.append('armor %d, expected %d' % (a['hero']['armor'], armor))
    if a['hero']['cell'] != (to if moved else hero['cell']): out.append('hero on the wrong tile')
    if a['kills'] != kills: out.append('kills %d, expected %d' % (a['kills'], kills))
    if a['state'] != ('won' if won else 'play'): out.append('state ' + a['state'])
    if a['hero']['armed'] and t['kind'] in BASE: out.append('freeze still on after a fight')
    for i in range(9):
        if i in (to, hero['cell']): continue
        was, now = b['tiles'][i], a['tiles'][i]
        if (was['kind'], was.get('life')) != (now['kind'], now.get('life')): out.append('tile %d changed' % i)
    if moved and not won:
        new = a['tiles'][hero['cell']]
        if new is None: out.append('tile left behind not refilled')
        elif new['kind'] in BASE and new['life'] != BASE[new['kind']][0]: out.append('new tile wounded')
        if kills == 20 and b['kills'] == 19 and new['kind'] != 'boss': out.append('no boss after 20 kills')
        if new and new['kind'] == 'boss' and kills < 20: out.append('boss too early')
    for i in range(9):
        if monster(a, i) and a['state'] == 'play' and a['tiles'][i]['str'] != strength(a, i): out.append('fists on tile %d: %d, expected %d' % (i, a['tiles'][i]['str'], strength(a, i)))
    return out

def wrong_blast(b, a, to):   # the hero moves on the tile, then it hurts monsters; no strike back
    kind, hero, out = b['tiles'][to]['kind'], b['hero'], []
    after = {**b, 'hero': {**hero, 'cell': to}, 'tiles': [None if i == to else t for i, t in enumerate(b['tiles'])]}
    left = {j: b['tiles'][j]['life'] - max(1, BLASTS[kind] - (hurt(after, j) < 3)) for j in reach(after, kind, to)}
    dead = [j for j in left if left[j] <= 0]
    won = any(b['tiles'][j]['kind'] == 'boss' for j in dead)
    kills = b['kills'] + sum(b['tiles'][j]['kind'] != 'boss' for j in dead)
    life = hero['life'] if won else min(5, hero['life'] + 1)
    got = (a['hero']['cell'], a['hero']['life'], a['hero']['armor'], a['hero']['armed'], a['kills'], a['state'])
    due = (to, life, hero['armor'], hero['armed'], kills, 'won' if won else 'play')
    if got != due: out.append('%s: %s, expected %s' % (kind, got, due))
    for i in range(9):
        if i in (to, hero['cell']) or i in dead: continue
        was, now = b['tiles'][i], a['tiles'][i]
        if now is None or (was['kind'], left.get(i, was.get('life'))) != (now['kind'], now.get('life')): out.append('%s: tile %d wrong' % (kind, i))
    if not won and any(a['tiles'][i] is None for i in [hero['cell']] + dead): out.append('emptied tile not refilled')
    return out

def sensible(b):   # which neighbour a careful player takes
    h = b['hero']; boss = next((i for i in range(9) if b['tiles'][i] and b['tiles'][i]['kind'] == 'boss'), None)
    def score(j):
        t = b['tiles'][j]
        all_left = h['life'] + h['armor']
        if t['kind'] in BLASTS: return 3 * len(reach(b, t['kind'], j))
        if t['kind'] in SUPPLIES: return 2.0 * min(3, 5 - h[SUPPLIES[t['kind']]]) - 1 + (8 if boss is not None and j in near(boss) else 0)
        st = 0 if h['armed'] else strength(b, j)
        if st >= all_left: return -100
        kill = t['life'] <= hurt(b, j); v = (6 if kill else 1) - (2 if all_left > 6 else 4) * st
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
    for seed in range(1, 30):   # careful play to a win
        q = open_page(br, 'seed=%d' % seed); end, bad, boss = play(q, sensible)
        if end['state'] == 'won' or bad: break
        q.close()
    report(not bad and end['state'] == 'won' and boss and end['kills'] >= 20, 'careful play: rules hold, boss after 20, win', 'seed %d, %s' % (seed, bad[:3] or end['state']))
    again = tap(q, end['button'])
    report(again['state'] == 'play' and again['hero']['life'] == 5 and again['hero']['armor'] == 5 and again['kills'] == 0 and not again['hero']['used'], 'one tap starts again after a win')
    report(not q.errors, 'no page errors', q.errors[:2])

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

def f_scenes(br):   # each monster's ability on a set board
    def scene(board, name, check, extra=''):
        q = open_page(br, 'board=' + board + extra); b = look(q); report(check(q, b), name, ''); q.close()
    st = lambda b, i: b['tiles'][i]['str']
    scene('spearman,drummer,heal,heal,hero,heal,heal,heal,heal', 'spearman and drummer together give at most 2 more', lambda q, b: st(b, 0) == 3 and st(b, 1) == 0)
    scene('rank,drummer,bearer,heal,hero,heal,heal,heal,heal', 'full row: rank captain +1, plus the drummer', lambda q, b: st(b, 0) == 3)
    scene('captain,drummer,heal,spearman,hero,heal,heal,heal,heal', 'captain with monsters all round: at most +2', lambda q, b: st(b, 0) == 3)
    scene('heal,bearer,drummer,heal,hero,heal,heal,heal,heal', 'shield bearer beside its family takes 1 less',
          lambda q, b: b['tiles'][1]['guard'] and tap(q, b['cells'][1])['tiles'][1]['life'] == 1)
    scene('heal,bearer,heal,heal,hero,heal,heal,heal,heal', 'shield bearer alone takes it all',
          lambda q, b: not b['tiles'][1]['guard'] and tap(q, b['cells'][1])['hero']['cell'] == 1 and look(q)['kills'] == 1)
    scene('heal,spearman,drummer,heal,hero,heal,heal,heal,heal', "the hero's ability: that monster does no damage",
          lambda q, b: (tap(q, b['button'])['hero']['armed']) and tap(q, b['cells'][1])['hero']['life'] == 4, '&life=3')
    scene('heal,boss,heal,heal,hero,heal,heal,heal,heal', 'a survivor stays and keeps its damage',
          lambda q, b: (lambda a: a['hero']['cell'] == 4 and a['tiles'][1]['life'] == 5 and a['hero']['life'] == 5 and a['hero']['armor'] == 3)(tap(q, b['cells'][1])))
    scene('heal,spearman,drummer,heal,hero,heal,heal,heal,heal', 'armor is lost before hearts',
          lambda q, b: (lambda h: (h['armor'], h['life']) == (0, 4))(tap(q, b['cells'][1])['hero']), '&armor=1')
    scene('heal,armor,heal,heal,hero,heal,heal,heal,heal', 'an armor tile gives 3 armor, never over 5',
          lambda q, b: b['tiles'][1]['gain'] == 2 and tap(q, b['cells'][1])['hero']['armor'] == 5, '&armor=3')
    scene('heal,spearman,heal,spearman,keg,spearman,heal,hero,heal', 'powder keg: each touching monster loses 2',
          lambda q, b: (lambda a: [a['tiles'][i]['life'] for i in (1, 3, 5)] == [1, 1, 1] and a['hero']['cell'] == 4)(tap(q, b['cells'][4])))
    scene('heal,spearman,heal,spearman,fire,spearman,heal,hero,spearman', 'fireball: its row and column lose 1, others nothing',
          lambda q, b: (lambda a: [a['tiles'][i]['life'] for i in (1, 3, 5, 8)] == [2, 2, 2, 3])(tap(q, b['cells'][4])))
    scene('spearman,spearman,heal,heal,bolt,heal,spearman,hero,heal', 'lightning: the joined group loses 1',
          lambda q, b: (lambda a: [a['tiles'][i]['life'] for i in (0, 1, 6)] == [2, 2, 3])(tap(q, b['cells'][4])))
    def shows(q, b):
        q.mouse.move(b['cells'][4]['x'], b['cells'][4]['y']); tip = look(q)['tip']; q.screenshot(path='/tmp/fire.png')
        return sorted(tip['arrows']) == [[4, 1], [4, 5]] and [h['n'] for h in tip['hits']] == [1, 1]
    scene('keg,spearman,bolt,heal,fire,spearman,heal,hero,heal', 'mouse over a blast: arrows and the hearts it takes', shows)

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
    q = open_page(br, 'board=heal,spearman,drummer,heal,hero,heal,rank,heal,heal&life=3'); b = look(q)
    xs = {round(s['x']) for s in b['slots']}
    report(len(b['slots']) == 5 and len(xs) == 1 and max(xs) < b['cells'][0]['x'] - 150, 'five slots in one column at the left', str(xs))
    report(b['tiles'][0]['gain'] == 2, 'the potion shows the health it would give', str(b['tiles'][0].get('gain')))
    q.mouse.move(b['cells'][1]['x'], b['cells'][1]['y']); tip = look(q)['tip']
    report(tip is not None and tip['tile'] == 1 and sorted(tip['arrows']) == [[2, 1]], 'mouse over the spearman: his ability, arrow from the horn', str(tip))
    q.mouse.move(b['cells'][2]['x'], b['cells'][2]['y']); tip = look(q)['tip']
    report(tip is not None and tip['arrows'] == [[2, 1]], 'mouse over the horn: arrow to whom it helps', str(tip))
    q.mouse.move(5, 5); report(look(q)['tip'] is None and not q.errors, 'mouse away: nothing shown'); q.close()

FLOWS = {'looking': f_looking, 'hero_tile': f_hero_tile, 'whole_game': f_whole_game, 'random_play': f_random_play, 'scenes': f_scenes}
def run(names=()):
    with sync_playwright() as p:
        br = p.chromium.launch()
        for n in names or FLOWS:
            NOW[0] = n; FLOWS[n](br)
        br.close()
