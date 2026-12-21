'use strict';
// Arcanists: scholars who copy and repeat. The owner's units: Mirror, Mage, Imp.
// Mirror has every ability of the monsters touching it: each hook of a touching unit is called with Mirror as itself.
// HOOKS: hook name -> [position of the monster itself in the arguments, how results join, position of the value passed along]
const HOOKS = {
  str: [0, 'chain', 1], take: [0, 'chain', 1], fists: [1, 'chain', 0], supply: [0, 'chain', 3], blowOn: [0, 'chain', 2], nearTake: [0, 'chain', 2],
  aura: [1, 'sum'], boost: [0, 'sum'], extra: [0, 'sum'], lifeAura: [1, 'sum'], lifeBoost: [0, 'sum'], hits: [0, 'sum'],
  muteA: [0, 'any'], muteP: [0, 'any'], taunt: [0, 'any'], backfire: [0, 'any'], poisonFood: [0, 'any'], pierce: [0, 'any'], pierceAll: [0, 'any'],
  names: [0, 'first'],
  tick: [1, 'do'], die: [1, 'do'], any: [1, 'do'], anyHit: [1, 'do'], hit: [1, 'do'], hitby: [1, 'do'], nearHit: [1, 'do'], near: [1, 'do'], step: [1, 'do'],
  leave: [1, 'do'], struck: [0, 'do'], left: [1, 'do'], made: [1, 'do'], used: [1, 'do'], healed: [0, 'do'], gain: [0, 'do'], start: [0, 'do'],
};
module.exports = h => {
  const {S, near, mon, T, ab, E} = h;
  const copied = i => near(i).filter(j => mon(j) && ab(j) !== 'mirror').map(j => E.X()[ab(j)]).filter(Boolean);
  const mirror = {
    name: 'Mirror',
    text: 'Has the abilities of all monsters touching it.',
    note: 'Repeats what stands beside it. Kill it before it doubles a strong trick.',
    interacts: [{with: 'mage', short: 'copies: hits', reason: 'makes Mage\'s hits come twice'}, {with: 'imp', short: 'copies: fists', reason: 'makes Imp\'s growth come twice'}],
  };
  for (const [name, [self, join, val]] of Object.entries(HOOKS)) mirror[name] = (...a) => {
    const us = copied(a[self]).filter(u => u[name]);
    if (join === 'chain') { for (const u of us) a[val] = u[name](...a) ?? a[val]; return a[val]; }
    if (join === 'sum') return us.reduce((n, u) => n + (u[name](...a) || 0), 0);
    if (join === 'any') return us.some(u => u[name](...a));
    if (join === 'first') return us.map(u => u[name](...a)).find(k => k && k.length);
    us.forEach(u => u[name](...a));
  };
  return {
    mirror,
    mage: {
      name: 'Mage',
      text: 'Each time time passes, it hits the hero for 1 from anywhere.',
      note: 'Hits every step. Kill it early; it feeds Imp.',
      interacts: [{with: 'imp', short: 'hit: fist', reason: 'makes Imp hit harder'}],
      tick: (c, i) => E.strike(c, i, 1),
    },
    imp: {
      name: 'Imp',
      text: 'Gains 1 fist each time the hero is hit.',
      note: 'Grows from every hit on the hero. Kill it before a long fight.',
      interacts: [{with: 'mage', short: 'grows from hits', reason: 'makes Mage\'s hits make Imp hit harder'}],
      anyHit: (c, j, i, lost) => { if (lost > 0) T(j).sb += 1; },
    },
  };
};
