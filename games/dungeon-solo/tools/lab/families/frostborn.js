'use strict';
// Frostborn: huge, slow monsters that freeze the hero. The owner's units: Frost Warden, Chill, Glacier.
module.exports = h => {
  const {E} = h;
  return {
    warden: {
      name: 'Frost Warden', body: {life: 2},
      text: 'Your ability is frozen.',
      note: 'Freezes your ability. Kill it when you need the ability.',
      interacts: [{with: 'glacier', short: 'no ability', reason: 'makes Glacier hard to burst down'}],
      muteA: () => true,
    },
    chill: {
      name: 'Chill', body: {life: 2},
      text: 'You hit for 1 less, but at least 1.',
      note: 'Weakens every blow. Kill it before Glacier.',
      interacts: [{with: 'glacier', short: 'fist less', reason: 'makes Glacier heal faster than he hits'}],
      fists: f => f - 1,
    },
    glacier: {
      name: 'Glacier', body: {life: 3},
      text: 'Every step or hit: gets 1 lost fist back.',
      note: 'Heals each step. Finish it in one go.',
      interacts: [{with: 'chill', short: 'heals', reason: 'makes Chill\'s weaker blows not enough'}],
      tick: (c, i) => E.healM(i, 1),
    },
  };
};
