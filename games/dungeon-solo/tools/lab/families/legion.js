'use strict';
// Legion: soldiers who are strong only in ranks. The owner's units: Recruiter, Phalanx, Banner.
const LEGION = ['recruiter', 'phalanx', 'banner'];
module.exports = h => {
  const {S, mon, E} = h;
  const ranks = i => [...new Set(E.ROWS(i).concat(E.COLS(i)))].filter(j => j !== i && mon(j)).length;
  return {
    recruiter: {
      name: 'Recruiter',
      text: 'New tiles are Legion units.',
      note: 'Fills the board with soldiers. Kill it first.',
      interacts: [{with: 'phalanx', short: 'more monsters', reason: 'makes Phalanx stronger'}],
      names: () => LEGION.filter(k => E.config().pool.includes(k)),
    },
    phalanx: {
      name: 'Phalanx',
      text: '+1 fist, +1 life per monster in its row and column.',
      note: 'Strong in a full row. Thin its row first.',
      interacts: [{with: 'banner', short: 'more life', reason: 'makes Banner\'s gift add up'}],
      str: (i, s) => s + ranks(i),
      extra: i => ranks(i),
    },
    banner: {
      name: 'Banner',
      text: 'Touching monsters +1 life.',
      note: 'Makes its neighbours tougher. Kill it before them.',
      interacts: [{with: 'phalanx', short: '+1 life', reason: 'makes Phalanx harder to kill'}],
      lifeAura: () => 1,
    },
  };
};
