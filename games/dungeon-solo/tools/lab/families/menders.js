'use strict';
// Menders: healers who will not let their own fall. The owner's units: Sticker, Leech, Poisoner.
module.exports = h => {
  const {S, touchesHero, E} = h;
  return {
    sticker: {
      name: 'Sticker',
      text: 'Each time time passes, the monster with the least life gains 1 life.',
      note: 'Makes the weakest monster tougher each step. Kill it early.',
      interacts: [{with: 'leech', short: 'heals', reason: 'makes Leech stay on the board longer'}],
      tick: () => { const m = E.monsters(); if (!m.length) return; const t = S().tiles[m.reduce((a, b) => S().tiles[b].life < S().tiles[a].life ? b : a)]; t.life += 1; t.mx += 1; },
    },
    leech: {
      name: 'Leech',
      text: 'Once each step while it touches the hero, he loses 1 heart.',
      note: 'Drains you while you stand beside it. Kill it or step away.',
      interacts: [{with: 'poisoner', short: 'hearts', reason: 'makes healing from food matter more'}],
      tick: (c, i) => { if (touchesHero(i)) E.wound1(1); },
    },
    poisoner: {
      name: 'Poisoner',
      text: 'While it stands, small and big healing tiles are poison.',
      note: 'Turns food against you. Kill it before you need food.',
      interacts: [{with: 'leech', short: 'no healing', reason: 'makes Leech\'s drain stay'}],
      poisonFood: () => true,
    },
  };
};
