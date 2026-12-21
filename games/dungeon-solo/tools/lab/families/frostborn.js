'use strict';
// Frostborn: huge, slow monsters that freeze the hero. The owner's units: Frost Warden, Chill, Glacier.
module.exports = h => {
  const {E} = h;
  return {
    warden: {
      name: 'Frost Warden',
      text: 'While it stands, the hero\'s active item cannot be used.',
      note: 'Freezes your button. Kill it when you need the button.',
      interacts: [{with: 'glacier', short: 'no button', reason: 'makes Glacier hard to burst down'}],
      muteA: () => true,
    },
    chill: {
      name: 'Chill',
      text: 'While it stands, the hero has 1 fist less.',
      note: 'Weakens every blow. Kill it before Glacier.',
      interacts: [{with: 'glacier', short: 'fist less', reason: 'makes Glacier heal faster than he hits'}],
      fists: f => f - 1,
    },
    glacier: {
      name: 'Glacier',
      text: 'Heals 1 life each time time passes.',
      note: 'Heals each step. Finish it in one go.',
      interacts: [{with: 'chill', short: 'heals', reason: 'makes Chill\'s weaker blows not enough'}],
      tick: (c, i) => E.healM(i, 1),
    },
  };
};
