'use strict';
// Thieves: spies who disrupt. The owner's units: Saboteur, Hoarder, Smuggler.
const HEALTH_ARMOR = ['heal', 'food', 'armor', 'cloak'];   // small and big healing, small and big armor
module.exports = h => {
  const {S, T, E} = h;
  const golds = () => [...Array(9).keys()].filter(j => S().tiles[j] && S().tiles[j].kind === 'gold');
  return {
    saboteur: {
      name: 'Saboteur',
      text: 'While it stands, a tile that hurts monsters hurts the hero too, by its own damage.',
      note: 'Turns your blasts against you. Kill it before using them.',
      interacts: [{with: 'smuggler', short: 'hearts', reason: 'makes the missing healing tiles hurt more'}],
      backfire: () => true,
    },
    hoarder: {
      name: 'Hoarder',
      text: 'Appears only while a gold tile is on the board. Each time time passes while one is, it adds 1 gold to a gold tile and gains +1 fist and +1 life.',
      note: 'Grows while gold lies on the board. Pick up the gold or kill it.',
      interacts: [{with: 'smuggler', short: 'grows', reason: 'makes Smuggler\'s board harder'}],
      only: () => golds().length > 0,
      tick: (c, i) => {
        const g = golds(); if (!g.length) return;
        const at = g[E.rnd2() * g.length | 0]; T(at).g = (T(at).g || 0) + 1;
        T(i).sb += 1; T(i).life += 1; T(i).mx += 1;
      },
    },
    smuggler: {
      name: 'Smuggler',
      text: 'While it stands, no refilled tile is a healing or armor tile.',
      note: 'Stops healing and armor coming. Kill it when you need them.',
      interacts: [{with: 'saboteur', short: 'no healing', reason: 'makes Saboteur\'s backfire stay'}],
      names: (i, at, t) => {
        if (!HEALTH_ARMOR.includes(t.kind)) return null;
        const other = E.ODDS.filter(([k]) => !HEALTH_ARMOR.includes(k) && !(k === 'fire' && at === 4)), pool = E.config().pool, rest = 1 - E.ODDS.reduce((n, [, o]) => n + o, 0);
        let r = E.rnd2() * (other.reduce((n, [, o]) => n + o, 0) + rest);
        for (const [k, o] of other) if ((r -= o) < 0) return [k];
        return [pool[E.rnd2() * pool.length | 0]];
      },
    },
  };
};
