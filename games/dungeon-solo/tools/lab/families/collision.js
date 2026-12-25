'use strict';
// Collision: brawlers who use the shape of the grid. The owner's units: Cornerer, Crusher, Shuffler.
// Shuffler's choice: a minimax search, as in chess programs. It tries every pair of touching tiles, looks at the best the hero could then do in his next 2 moves, and keeps the swap where that best is worst;
// how bad the board looks (badness) decides between swaps that come out nearly the same.
const EDGES = [[0, 2, 1], [0, 6, 3], [2, 8, 5], [6, 8, 7]];   // two corners and the tile between them
const GOOD = ['heal', 'food', 'armor', 'cloak', 'gold', 'shrine', 'apple', 'keg', 'fire', 'bolt', 'knife', 'dynamite'];
const CRUSH = 1;
module.exports = h => {
  const {S, near, mon, T, ab, E} = h;
  const lines = () => EDGES.filter(([a, b]) => mon(a) && mon(b) && ab(a) === 'cornerer' && ab(b) === 'cornerer');
  // how bad the board is for the hero: monsters' fists beside him, good tiles beside him, Cornerers on corners, Cornerer lines
  const badness = () => {
    const s = S(); let v = 0;
    for (const j of near(s.hero)) { const t = s.tiles[j]; if (!t) continue; if (t.m) v += E.strengthOf(j); else if (GOOD.includes(t.kind)) v -= 2; }
    v += 5 * [0, 2, 6, 8].filter(j => mon(j) && ab(j) === 'cornerer').length;   // a Cornerer is strong only on a corner
    return v + 10 * lines().length;
  };
  const swap = (a, b) => { const s = S(); [s.tiles[a], s.tiles[b]] = [s.tiles[b], s.tiles[a]]; };
  return {
    cornerer: {
      name: 'Cornerer', body: {life: 2},
      text: 'Edges and corners only. Two in the corners of one edge: stepping into or out of the tile between them hits you for its fists.',
      note: 'Two in the corners of one edge make that edge\'s middle tile dangerous. Kill one to break the line.',
      interacts: [{with: 'shuffler', short: 'moved into a line', reason: 'makes Shuffler build lines that hit the hero'}],
      only: at => at !== 4,
      left: (c, o, from) => {
        for (const [a, b, mid] of lines()) if (a === o && (from === mid || S().hero === mid)) E.strike(c, a, E.strengthOf(a));
      },
    },
    crusher: {
      name: 'Crusher', body: {life: 3},
      text: 'Each time you step next to it: hits you for 1.',
      note: 'Every step beside it costs you. Go around it or kill it.',
      interacts: [{with: 'shuffler', short: 'moved into his way', reason: 'makes Shuffler put it where the hero must step'}],
      near: (c, k) => E.strike(c, k, CRUSH),
    },
    shuffler: {
      name: 'Shuffler', body: {life: 1},
      text: 'Every step or hit: swaps two touching tiles, the worst way for you.',
      note: 'Moves Crusher into your way, joins Cornerers and takes good tiles away from you. Kill it first.',
      interacts: [{with: 'crusher', short: 'into his way', reason: 'makes Crusher hit more often'}, {with: 'cornerer', short: 'line', reason: 'makes Cornerers hit the hero'}],
      tick: (c, i) => {
        if (S().still) return;
        const s = S(), free = j => j !== s.hero && j !== i && s.tiles[j];
        let best = null, worst = -Infinity;
        for (let a = 0; a < 9; a++) for (const b of near(a)) if (a < b && free(a) && free(b)) { swap(a, b); const v = badness() * 0.3 - E.bestFor(2); swap(a, b); if (v > worst) { worst = v; best = [a, b]; } }
        if (best) { swap(...best); E.settle(); E.emit('swap', {a: best[0], b: best[1], by: i}); }
      },
    },
  };
};
