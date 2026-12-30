'use strict';
// Collision: brawlers who use the shape of the grid. The owner's units: Cornerer, Crusher, Shuffler.
// Shuffler's choice: a minimax search, as in chess programs. It tries every pair of touching tiles, looks at the best the hero could then do in his next 2 moves, and keeps the swap where that best is worst.
// What a board is worth to the hero is what the smart player learned against this family (worth.js); without it a plain count, where badness decides between swaps that come out nearly the same.
const ACROSS = [[0, 2, 1], [3, 5, 4], [6, 8, 7], [0, 6, 3], [1, 7, 4], [2, 8, 5]];   // two tiles across each other in a row or column, and the tile between them
const GOOD = ['heal', 'food', 'cheese', 'bonfire', 'mushroom', 'iron', 'chest', 'execution', 'frost', 'lantern', 'ward', 'overdrive', 'armor', 'cloak', 'gold', 'shrine', 'keg', 'fire', 'bolt', 'knife', 'dynamite'];
module.exports = h => {
  const {S, near, mon, T, ab, E} = h;
  const lines = () => ACROSS.filter(([a, b]) => mon(a) && mon(b) && ab(a) === 'cornerer' && ab(b) === 'cornerer');
  // how bad the board is for the hero: monsters' fists beside him, good tiles beside him, Cornerer lines
  const badness = () => {
    const s = S(); let v = 0;
    for (const j of near(s.hero)) { const t = s.tiles[j]; if (!t) continue; if (t.m) v += E.strengthOf(j); else if (GOOD.includes(t.kind)) v -= 2; }
    return v + 10 * lines().length;
  };
  const swap = (a, b) => { const s = S(); [s.tiles[a], s.tiles[b]] = [s.tiles[b], s.tiles[a]]; };
  return {
    cornerer: {
      name: 'Cornerer', body: {life: 2},
      text: 'Edges and corners only. Two across each other in a row or column: stepping into or out of the tile between them hits you for its fists.',
      note: 'Two across each other make the tile between them dangerous. Kill one to break the line.',
      interacts: [{with: 'shuffler', short: 'moved into a line', reason: 'makes Shuffler build lines that hit the hero'}],
      only: at => at !== 4,
      left: (c, o, from) => {
        for (const [a, b, mid] of lines()) if (a === o && (from === mid || S().hero === mid)) E.strike(c, a, E.strengthOf(a));
      },
    },
    crusher: {
      name: 'Crusher', body: {life: 3},
      text: 'Each time you step next to it: hits you for its fists.',
      note: 'Every step beside it costs you. Go around it or kill it.',
      interacts: [{with: 'shuffler', short: 'moved into his way', reason: 'makes Shuffler put it where the hero must step'}],
      near: (c, k) => E.strike(c, k, E.strengthOf(k)),
    },
    shuffler: {
      name: 'Shuffler', body: {life: 1},
      text: 'Every step or hit: swaps two touching tiles, the worst way for you.',
      note: 'Moves Crusher into your way, joins Cornerers and takes good tiles away from you. Kill it first.',
      interacts: [{with: 'crusher', short: 'into his way', reason: 'makes Crusher hit more often'}, {with: 'cornerer', short: 'line', reason: 'makes Cornerers hit the hero'}],
      tick: (c, i) => {
        if (S().still || S().secret) return;   // secret: his swap depends on the tile that is still to come
        const s = S(), free = j => j !== s.hero && j !== i && s.tiles[j];
        let best = null, worst = -Infinity;
        for (let a = 0; a < 9; a++) for (const b of near(a)) if (a < b && free(a) && free(b)) { swap(a, b); const v = (E.learned() ? 0 : badness() * 0.3) - E.bestFor(2); swap(a, b); if (v > worst) { worst = v; best = [a, b]; } }
        if (best) { swap(...best); E.settle(); E.emit('swap', {a: best[0], b: best[1], by: i}); }
      },
    },
  };
};
