#!/usr/bin/env python3
# Test games for one unit: python3 tools/simulate.py <unit>. Prints the lines a unit record's "Test games" section must contain.
# 1. The game's own rules play: the page's step() and refill run unchanged; nothing is drawn. This measures a unit; it does not test the game, so it is not a flow and may call the engine.
# 2. The player is a plain look-ahead of two steps over the tiles he can see (the refilled tile is never known), pressing the hero's button when that looks better, the same in every run.
# 3. With = the real game. Without = the same games with the unit's tile replaced by a plain monster of the same hearts and fists.
# 4. Pick differs = how often the player's pick on the real board is another than on the board with the unit made plain. Situation = how often its test in units/<unit>.situation.txt (one line, a JS expression of S, near, isMonster) is true when the player picks.
import pathlib, sys
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent
GAME = HERE.parent / 'dungeon-solo.html'
GAMES = 200
# The smart player, as page code: pick() returns {to, arm}: the neighbour to step on, and whether to press the hero's button first.
SMART = '''
  const saved = () => JSON.stringify(S);
  // The dedicated player: what each hero's passive and active are worth to him (added to the value), and how far he looks ahead.
  let DEDICATED = false;
  const PLAN = {
    legion: () => (S.rampage ? 3 : 0),
    bastion: () => S.defence * 2,
    devourers: () => (HERO.life - S.life) * 0.9,
    rotborn: () => S.life * 0.5,
    thieves: () => S.gold * 0.4,
    frostborn: () => (S.used ? 0 : 1.5),
    reedstalkers: () => (S.used ? 0 : 1),
    arcanists: () => (S.used ? 0 : 1),
  };
  const DEPTH = {frostborn: 3, thieves: 3, collision: 3, ascendants: 3, reedstalkers: 3, arcanists: 3, rotborn: 3, menders: 3, legion: 3};
  const shape = () => DEDICATED && PLAN[S.who] ? PLAN[S.who]() : 0;
  const value = () => {
    if (S.state === 'lost') return -1000; if (S.state === 'won') return 1000;
    let v = S.life * 3 + S.armor * 2 + S.kills * 6 + S.gold * 0.1 + (S.used ? 0 : 0.5);
    for (let i = 0; i < 9; i++) if (isMonster(i)) v -= Math.max(1, leftOf(i)) * 1.2 + (S.tiles[i].kind === 'boss' ? 2 : 0);
    return v + shape();
  };
  // a player who wants to win does not walk in circles: after 8 steps without a kill he goes for a monster
  const aimChoices = () => S.who !== 'collision' ? targets() : targets().flatMap(a => near(a).filter(b => S.tiles[b] && a < b).map(b => [a, b]));
  const move = o => {
    const kills = S.kills; let events = [];
    if (o.arm) press();
    if (o.press) events = press();
    if (o.fire !== undefined) { if (!S.aim) press(); for (const t of [].concat(o.fire)) events = events.concat(fire(t)); }
    if (o.to !== undefined) events = events.concat(step(o.to));
    S.idle = S.kills > kills ? 0 : (S.idle || 0) + 1; return events;
  };
  const play = o => { const events = move(o); for (const e of events) if (e.type === 'refill') S.tiles[e.at] = null; return events; };   // the refilled tile is not known
  const options = () => {   // a monster nothing can hit is never worth stepping on, unless there is nothing else
    const all = near(S.hero).filter(i => S.tiles[i]), pool = all;
    const hunting = pool.filter(i => isMonster(i) || S.tiles[i].kind in BLASTS), kind = HEROES[S.who].kind, out = [];
    for (const to of (S.idle >= 8 && hunting.length ? hunting : pool)) { out.push({to}); if (kind === 'arm' && !S.used && isMonster(to)) out.push({to, arm: true}); }
    if (S.rampage) targets().forEach(fire => out.push({fire}));
    else if (!S.used) { if (kind === 'instant') out.push({press: true}); if (kind === 'aim') aimChoices().forEach(fire => out.push({fire})); }
    return out;
  };
  // the value of playing o now, then the best of what follows (looking `depth` plays ahead)
  const outlook = (o, depth) => {
    play(o); let v = value();
    if (depth > 1 && S.state === 'play') { const mid = saved(), inner = []; for (const t of options()) { S = JSON.parse(mid); inner.push(outlook(t, depth - 1)); } if (inner.length) v = v * 0.4 + Math.max(...inner) * 0.6; }
    return v;
  };
  const pick = () => {
    const now = saved(), depth = DEDICATED ? DEPTH[S.who] || 2 : 2; let best = null;
    for (const o of options()) {
      S = JSON.parse(now); const v = outlook(o, depth);
      if (!best || v > best.v) best = {v, o};
    }
    S = JSON.parse(now); return best && best.o;
  };
  // a whole game for the player; returns hearts lost
  const game = () => { let lost = 0; for (let n = 0; n < 400 && S.state === 'play'; n++) { const o = pick(); if (!o) break; for (const e of move(o)) if (e.type === 'strike' || e.type === 'echo') lost += e.hit; } return lost; };
'''
PLAYER = '''([unit, situations, games]) => {''' + SMART + '''
  const tests = Object.entries(situations).map(([id, e]) => [id, new Function('S', 'near', 'isMonster', 'return (' + e + ')')]);
  KINDS.plain = {life: KINDS[unit].life, str: KINDS[unit].str};
  const real = [...MONSTERS];
  const run = without => {
    const out = {lost: 0, won: 0, decisions: 0, differs: 0, seen: Object.fromEntries(tests.map(([id]) => [id, 0]))};
    MONSTERS.splice(0, MONSTERS.length, ...real.map(k => without && k === unit ? 'plain' : k));
    for (let g = 0; g < games; g++) {
      random = seeded(g + 1); start('frostborn');
      for (let n = 0; n < 400 && S.state === 'play'; n++) {
        const o = pick(); if (!o) break;
        if (!without) {
          out.decisions++;
          const now = saved(); S.tiles.forEach(t => { if (t && t.kind === unit) t.kind = 'plain'; });
          const other = pick(); if (!other || JSON.stringify(other) !== JSON.stringify(o)) out.differs++;
          S = JSON.parse(now);
          for (const [id, f] of tests) if (f(S, near, isMonster)) out.seen[id]++;
        }
        for (const e of move(o)) if (e.type === 'strike' || e.type === 'echo') out.lost += e.hit;
      }
      if (S.state === 'won') out.won++;
    }
    return out;
  };
  const w = run(false), wo = run(true);
  return {w, wo, games};
}'''
def main(unit):
    path = HERE.parent / 'units' / (unit + '.situation.txt')
    tests = [l.strip() for l in path.read_text().splitlines() if l.strip() and not l.startswith('#')] if path.exists() else []
    situations = {'situation': tests[0]} if tests else {}
    with sync_playwright() as p:
        b = p.chromium.launch(); q = b.new_page(viewport={'width': 1920, 'height': 980}); q.errors = []; q.on('pageerror', lambda e: q.errors.append(str(e)))
        q.goto(GAME.as_uri() + '?speed=40'); q.wait_for_function('window.look')
        if not q.evaluate('unit => MONSTERS.includes(unit)', unit): sys.exit('%s is not a monster of the game' % unit)
        r = q.evaluate(PLAYER, [unit, situations, GAMES]); b.close()
    w, wo, n = r['w'], r['wo'], r['games']
    pct = lambda a, d: int(100 * a / d + 0.5)
    print('With: hearts lost %.1f, won %d%%' % (w['lost'] / n, pct(w['won'], n)))
    print('Without: hearts lost %.1f, won %d%%' % (wo['lost'] / n, pct(wo['won'], n)))
    print('Pick differs: %d%%' % pct(w['differs'], w['decisions']))
    for v in w['seen'].values(): print('Situation: %d%%' % pct(v, w['decisions']))
if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit('python3 tools/simulate.py <unit>')
    main(sys.argv[1])
