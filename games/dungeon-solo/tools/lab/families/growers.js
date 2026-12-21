'use strict';
// Growers: walls that grow. The owner's units: Sprout, Gardener, Root.
const SPROUT = {life: 2, str: 2};
const GOOD = ['heal', 'food', 'armor', 'cloak', 'gold', 'shrine', 'apple', 'keg', 'fire', 'bolt', 'knife', 'dynamite'];
module.exports = h => {
  const {S, near, mon, T, E} = h;
  const sprout = () => Object.assign(E.unit('sprout'), {life: SPROUT.life, mx: SPROUT.life, str: SPROUT.str});
  return {
    sprout: {
      name: 'Sprout', body: SPROUT,
      text: 'When it dies it leaves an apple, which gives the hero 1 heart; killed by the hero\'s blow, the apple appears on the tile he just left.',
      note: 'Small and gives an apple back. Kill it for the heart.',
      interacts: [{with: 'root', short: 'grown', reason: 'makes Root\'s chain longer'}],
      die: (c, at) => {
        const s = S();
        const spot = at === c.to ? c.from : at;   // killed by his blow: the apple appears on the tile he just left
        const k = c.emptied.indexOf(spot); if (k >= 0) c.emptied.splice(k, 1);
        s.tiles[spot] = E.tile('apple', spot);
      },
    },
    gardener: {
      name: 'Gardener',
      text: 'Each time time passes, one tile that is good for the hero becomes a Sprout.',
      note: 'Eats your good tiles. Kill it first.',
      interacts: [{with: 'sprout', short: 'makes', reason: 'makes more Sprouts on the board'}, {with: 'root', short: 'makes chain', reason: 'makes Root grow more monsters'}],
      tick: (c, i) => {
        const s = S(), good = [...Array(9).keys()].filter(j => s.tiles[j] && !s.tiles[j].m && GOOD.includes(s.tiles[j].kind));
        if (!good.length) return;
        const at = good[E.rnd2() * good.length | 0]; s.tiles[at] = sprout(); E.made(c, at);
      },
    },
    root: {
      name: 'Root',
      text: 'Each time time passes, the monsters touching it, and all monsters joined to them, gain +1 fist and +1 life.',
      note: 'Grows every joined monster. Break the chain or kill it first.',
      interacts: [{with: 'sprout', short: '+1/+1', reason: 'makes Sprouts hit harder'}],
      tick: (c, i) => {
        const seen = new Set([i]), todo = near(i).filter(mon), grow = [];
        while (todo.length) { const j = todo.pop(); if (seen.has(j)) continue; seen.add(j); grow.push(j); todo.push(...near(j).filter(mon)); }
        grow.forEach(j => { T(j).sb += 1; T(j).life += 1; T(j).mx += 1; });
      },
    },
  };
};
