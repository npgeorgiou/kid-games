#!/usr/bin/env python3
# Test games for one unit: python3 tools/simulate.py <unit>. Prints the lines a unit record's "Test games" section must contain.
# 1. The game's own rules play: the page's step() and refill run unchanged; nothing is drawn. This measures a unit; it does not test the game, so it is not a flow and may call the engine.
# 2. The player is a plain look-ahead of two steps over the tiles he can see (the refilled tile is never known), the same in every run.
# 3. With = the real game. Without = the same games with the unit's tile replaced by a plain monster of the same hearts and fists.
# 4. Pick differs = how often the player's pick on the real board is another than on the board with the unit made plain. Situation Sn = how often its test in units/<unit>.situations.txt (lines "Sn | JS expression of S, near, isMonster") is true when the player picks.
import pathlib, sys
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent
GAME = HERE.parent / 'dungeon-solo.html'
GAMES = 200
PLAYER = '''([unit, situations, games]) => {
  const saved = () => JSON.stringify(S);
  const value = () => {
    if (S.state === 'lost') return -1000; if (S.state === 'won') return 1000;
    let v = S.life * 3 + S.armor * 2 + S.kills * 2;
    for (let i = 0; i < 9; i++) if (isMonster(i)) v -= S.tiles[i].life * 0.4 + (S.tiles[i].kind === 'boss' ? 2 : 0);
    return v;
  };
  const play = to => { const events = step(to); for (const e of events) if (e.type === 'refill') S.tiles[e.at] = null; return events; };   // the refilled tile is not known
  const options = () => near(S.hero).filter(i => S.tiles[i]);
  const pick = () => {
    const now = saved(); let best = null;
    for (const to of options()) {
      S = JSON.parse(now); play(to); let v = value();
      if (S.state === 'play') { const mid = saved(), inner = []; for (const t of options()) { S = JSON.parse(mid); play(t); inner.push(value()); } if (inner.length) v = v * 0.4 + Math.max(...inner) * 0.6; }
      if (!best || v > best.v) best = {v, to};
    }
    S = JSON.parse(now); return best && best.to;
  };
  const tests = Object.entries(situations).map(([id, e]) => [id, new Function('S', 'near', 'isMonster', 'return (' + e + ')')]);
  KINDS.plain = {life: KINDS[unit].life, str: KINDS[unit].str};
  const real = [...MONSTERS];
  const run = without => {
    const out = {lost: 0, won: 0, decisions: 0, differs: 0, seen: Object.fromEntries(tests.map(([id]) => [id, 0]))};
    MONSTERS.splice(0, MONSTERS.length, ...real.map(k => without && k === unit ? 'plain' : k));
    for (let g = 0; g < games; g++) {
      random = seeded(g + 1); start();
      for (let n = 0; n < 400 && S.state === 'play'; n++) {
        const to = pick(); if (to === null) break;
        if (!without) {
          out.decisions++;
          const now = saved(); S.tiles.forEach(t => { if (t && t.kind === unit) t.kind = 'plain'; });
          if (pick() !== to) out.differs++;
          S = JSON.parse(now);
          for (const [id, f] of tests) if (f(S, near, isMonster)) out.seen[id]++;
        }
        for (const e of step(to)) if (e.type === 'strike') out.lost += e.hit;
      }
      if (S.state === 'won') out.won++;
    }
    return out;
  };
  const w = run(false), wo = run(true);
  return {w, wo, games};
}'''
def main(unit):
    path = HERE.parent / 'units' / (unit + '.situations.txt')
    situations = dict(l.split('|', 1) for l in path.read_text().splitlines() if l.strip() and not l.startswith('#')) if path.exists() else {}
    situations = {k.strip(): v.strip() for k, v in situations.items()}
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
    for k, v in w['seen'].items(): print('Situation %s: %d%%' % (k, pct(v, w['decisions'])))
if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit('python3 tools/simulate.py <unit>')
    main(sys.argv[1])
