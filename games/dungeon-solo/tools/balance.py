#!/usr/bin/env python3
# Balance runs: python3 tools/balance.py [games] ['{"KINDS": {"bearer": {"life": 4}}, "TILE_ODDS": {"gold": 0.03}}'] [hero]   (every hero when none is named)
# The smart player of tools/simulate.py plays whole games of the real rules; numbers given as JSON replace the page's numbers for the run (KINDS, TILE_ODDS, HERO).
# Prints per hero how often he wins and loses, and what a game was like.
import json, pathlib, sys
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import simulate
RUN = '''([numbers, games, who, dedicated]) => {''' + simulate.SMART + '''
  DEDICATED = dedicated;
  for (const [table, rows] of Object.entries(numbers)) {
    const target = {KINDS, TILE_ODDS, HERO, HEROES, SUPPLIES}[table];
    for (const [k, v] of Object.entries(rows)) target[k] = typeof v === 'object' ? Object.assign(target[k], v) : v;
  }
  const out = {won: 0, lost: 0, hearts: 0, kills: 0, games};
  for (let g = 0; g < games; g++) {
    random = seeded(1000 + g); start(who);
    out.hearts += game(); out.kills += S.kills;
    if (S.state === 'won') out.won++; else if (S.state === 'lost') out.lost++;
  }
  return out;
}'''
DEDICATED = '--shared' not in sys.argv   # --shared: every hero is played by the same player, without his plan
def main(games, numbers, only):
    with sync_playwright() as p:
        b = p.chromium.launch(); q = b.new_page(viewport={'width': 1920, 'height': 980}); q.goto(simulate.GAME.as_uri() + '?speed=40'); q.wait_for_function('window.look')
        heroes = [only] if only else q.evaluate('Object.keys(HEROES)'); total = 0
        for who in heroes:
            r = q.evaluate(RUN, [numbers, games, who, DEDICATED]); n = r['games']; total += r['lost'] / n
            print('%-12s won %3d%%, lost %3d%%, stuck %3d%%; per game: %.1f hearts lost, %.1f kills' % (who, 100 * r['won'] / n, 100 * r['lost'] / n, 100 * (n - r['won'] - r['lost']) / n, r['hearts'] / n, r['kills'] / n))
        b.close()
    if len(heroes) > 1: print('%-12s lost %3d%%' % ('all heroes', 100 * total / len(heroes)))
if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    main(int(args[0]) if args else 100, json.loads(args[1]) if len(args) > 1 else {}, args[2] if len(args) > 2 else None)
