'use strict';
// Menders: healers who will not let their own fall. The owner's units: Sticker, Leech, Poisoner.
module.exports = h => {
  const {S, touchesHero, E} = h;
  return {
    sticker: {
      name: 'Sticker', body: {life: 1},
      text: 'Every step or hit: the monster with fewest fists +1 fist.',
      note: 'Makes the weakest monster tougher each step. Kill it early.',
      interacts: [{with: 'leech', short: 'heals', reason: 'makes Leech stay on the board longer'}],
      tick: () => { const m = E.monsters(); if (!m.length) return; E.grow(m.reduce((a, b) => S().tiles[b].life < S().tiles[a].life ? b : a), 1); },
    },
    leech: {
      name: 'Leech', body: {life: 1},
      text: 'Every step or hit while it touches you: you lose 1 fist.',
      note: 'Drains you while you stand beside it. Kill it or step away.',
      interacts: [{with: 'poisoner', short: 'fists', reason: 'makes healing from food matter more'}],
      tick: (c, i) => { if (touchesHero(i)) E.wound1(1); },
    },
    poisoner: {
      name: 'Poisoner', body: {life: 2},
      text: 'Healing tiles are poison.',
      note: 'Turns food against you. Kill it before you need food.',
      interacts: [{with: 'leech', short: 'no healing', reason: 'makes Leech\'s drain stay'}],
      poisonFood: () => true,
    },
  };
};
