'use strict';
// Thieves: spies who disrupt. The owner's units: Saboteur, Hoarder, Smuggler.
const HEALTH_ARMOR = ['heal', 'food', 'cheese', 'bonfire', 'armor', 'cloak', 'iron'];   // small and big healing, small and big armor
module.exports = h => {
  const {S, T, E} = h;
  const golds = () => [...Array(9).keys()].filter(j => S().tiles[j] && S().tiles[j].kind === 'gold');
  const FULL = 10, GOLD_CAP = 5, roomy = () => golds().filter(j => E.amountOf('gold') + (T(j).g || 0) < GOLD_CAP);   // a gold tile holds at most 5 gold
  return {
    saboteur: {
      name: 'Saboteur', body: {life: 2},
      text: 'Your blast tiles hurt you too.',
      note: 'Turns your blasts against you. Kill it before using them.',
      interacts: [{with: 'smuggler', short: 'fists', reason: 'makes the missing healing tiles hurt more'}],
      backfire: () => true,
    },
    hoarder: {
      name: 'Hoarder', body: {life: 1}, cap: FULL,
      text: 'Only with gold on the board. Every step or hit, if it has less than 10 fists: +1 gold on a gold tile with less than 5, and then +2 fists.',
      note: 'Grows while gold lies on the board. Pick up the gold or kill it.',
      interacts: [{with: 'smuggler', short: 'grows', reason: 'makes Smuggler\'s board harder'}],
      only: () => golds().length > 0,
      tick: (c, i) => {
        const g = roomy(); if (!g.length || T(i).life >= FULL) return;   // no gold tile with room, or it is full: no gold added, no growth
        const at = E.chance(g); if (at >= 0) { T(at).g = (T(at).g || 0) + 1; E.emit('hoard', {at}); }   // seen at once, before its growth
        E.grow(i, 2);
      },
    },
    smuggler: {
      name: 'Smuggler', body: {life: 2},
      text: 'No new healing or armor tiles.',
      note: 'Stops healing and armor coming. Kill it when you need them.',
      interacts: [{with: 'saboteur', short: 'no healing', reason: 'makes Saboteur\'s backfire stay'}],
      names: (i, at, t) => {
        if (!HEALTH_ARMOR.includes(t.kind)) return null;
        const other = E.tileOdds().filter(([k]) => !HEALTH_ARMOR.includes(k) && !(k === 'fire' && at === 4)), pool = E.config().pool, rest = 1 - E.tileOdds().reduce((n, [, o]) => n + o, 0);
        let r = E.rnd2() * (other.reduce((n, [, o]) => n + o, 0) + rest);
        for (const [k, o] of other) if ((r -= o) < 0) return [k];
        return pool.filter(k => !E.X()[k].only || E.X()[k].only(at));
      },
    },
  };
};
