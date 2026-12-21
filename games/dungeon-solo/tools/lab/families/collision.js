'use strict';
// Collision: brawlers who use the shape of the grid. The owner's units: Cornerer, Crusher, Shuffler.
// Shuffler's choice: a one-step search (the standard greedy choice): it tries every pair of touching tiles and keeps the swap that leaves the board worst for the hero.
const EDGES = [[0, 2, 1], [0, 6, 3], [2, 8, 5], [6, 8, 7]];   // two corners and the tile between them
const GOOD = ['heal', 'food', 'armor', 'cloak', 'gold', 'shrine', 'apple', 'keg', 'fire', 'bolt', 'knife', 'dynamite'];
const CRUSH = 3;
module.exports = h => {
  const {S, near, mon, T, ab, E} = h;
  const lines = () => EDGES.filter(([a, b]) => mon(a) && mon(b) && ab(a) === 'cornerer' && ab(b) === 'cornerer');
  // how bad the board is for the hero: monsters' fists beside him, good tiles beside him, Crusher in the middle, Cornerer lines
  const badness = () => {
    const s = S(); let v = 0;
    for (const j of near(s.hero)) { const t = s.tiles[j]; if (!t) continue; if (t.m) v += E.strengthOf(j); else if (GOOD.includes(t.kind)) v -= 2; }
    if (mon(4) && ab(4) === 'crusher') v += 10;
    return v + 10 * lines().length;
  };
  const swap = (a, b) => { const s = S(); [s.tiles[a], s.tiles[b]] = [s.tiles[b], s.tiles[a]]; };
  return {
    cornerer: {
      name: 'Cornerer',
      text: 'Appears only on corners. While two Cornerers make a line along an edge, each step of the hero into or out of the tile between them hits him for the fists of one of them.',
      note: 'Two on one edge make that edge\'s middle tile dangerous. Kill one to break the line.',
      interacts: [{with: 'shuffler', short: 'moved into a line', reason: 'makes Shuffler build lines that hit the hero'}],
      only: at => [0, 2, 6, 8].includes(at),
      left: (c, o, from) => {
        for (const [a, b, mid] of lines()) if (a === o && (from === mid || S().hero === mid)) E.strike(c, a, E.strengthOf(a));
      },
    },
    crusher: {
      name: 'Crusher',
      text: '+3 fists and +3 life while it stands on the middle tile.',
      note: 'Strong in the middle. Kill it before it gets there, or pull it out.',
      interacts: [{with: 'shuffler', short: 'moved to the middle', reason: 'makes Shuffler make Crusher stronger'}],
      str: (i, s) => i === 4 ? s + CRUSH : s,
      extra: i => i === 4 ? CRUSH : 0,
    },
    shuffler: {
      name: 'Shuffler',
      text: 'Each time time passes, it swaps two touching tiles (not the hero, not itself) in the way that is worst for the hero.',
      note: 'Moves Crusher to the middle, joins Cornerers and takes good tiles away from you. Kill it first.',
      interacts: [{with: 'crusher', short: 'middle', reason: 'makes Crusher hit harder'}, {with: 'cornerer', short: 'line', reason: 'makes Cornerers hit the hero'}],
      tick: (c, i) => {
        const s = S(), free = j => j !== s.hero && j !== i && s.tiles[j];
        let best = null, worst = -Infinity;
        for (let a = 0; a < 9; a++) for (const b of near(a)) if (a < b && free(a) && free(b)) { swap(a, b); const v = badness(); swap(a, b); if (v > worst) { worst = v; best = [a, b]; } }
        if (best) { swap(...best); E.settle(); }
      },
    },
  };
};
