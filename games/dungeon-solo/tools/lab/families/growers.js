'use strict';
// Growers: walls that grow. The owner's units: Sprout, Gardener, Root.
const GOOD = ['heal', 'food', 'armor', 'cloak', 'gold', 'shrine', 'apple', 'keg', 'fire', 'bolt', 'knife', 'dynamite'];
module.exports = h => {
  const {S, near, mon, T, E} = h;
  return {
    sprout: {
      name: 'Sprout', body: {life: 1}, uncounted: true,   // no skull for the boss or the active
      text: 'Dies: leaves an apple (+1 fist); killed by your blow, on the tile you left. Its death is not counted.',
      note: 'Small and gives an apple back. Kill it for the fist.',
      interacts: [{with: 'root', short: 'grown', reason: 'makes Root\'s chain longer'}],
      die: (c, at) => {
        const s = S();
        const spot = at === c.to ? c.from : at;   // killed by his blow: the apple appears on the tile he just left
        const k = c.emptied.indexOf(spot); if (k >= 0) c.emptied.splice(k, 1);
        s.tiles[spot] = E.tile('apple', spot);
      },
    },
    gardener: {
      name: 'Gardener', body: {life: 1},
      text: 'Every step or hit: a good tile becomes a Sprout.',
      note: 'Eats your good tiles. Kill it first.',
      interacts: [{with: 'sprout', short: 'makes', reason: 'makes more Sprouts on the board'}, {with: 'root', short: 'makes chain', reason: 'makes Root grow more monsters'}],
      tick: (c, i) => {
        const s = S(), good = [...Array(9).keys()].filter(j => s.tiles[j] && !s.tiles[j].m && GOOD.includes(s.tiles[j].kind));
        if (!good.length) return;
        const at = good[E.rnd2() * good.length | 0]; s.tiles[at] = E.unit('sprout'); E.made(c, at);
      },
    },
    root: {
      name: 'Root', body: {life: 1},
      text: 'Every step or hit: monsters joined to it +1 fist.',
      note: 'Grows every joined monster. Break the chain or kill it first.',
      interacts: [{with: 'sprout', short: '+1 fist', reason: 'makes Sprouts hit harder'}],
      tick: (c, i) => {
        const seen = new Set([i]), todo = near(i).filter(mon), grow = [];
        while (todo.length) { const j = todo.pop(); if (seen.has(j)) continue; seen.add(j); grow.push(j); todo.push(...near(j).filter(mon)); }
        grow.forEach(j => E.grow(j, 1));
      },
    },
  };
};
