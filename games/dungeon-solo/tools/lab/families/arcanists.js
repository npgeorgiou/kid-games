'use strict';
// Arcanists: scholars who copy and repeat. The owner's units: Mirror, Mage, Imp.
// Mirror has every ability of the monsters touching it, and what a touching Mirror has (so Mirrors in a chain share all of it, each unit once): each hook of a touching unit is called with Mirror as itself.
// HOOKS: hook name -> [position of the monster itself in the arguments, how results join, position of the value passed along]
const HOOKS = {
  take: [0, 'chain', 1], fists: [1, 'chain', 0], supply: [0, 'chain', 3], blowOn: [0, 'chain', 2], nearTake: [0, 'chain', 2],
  extra: [0, 'sum'], lifeAura: [1, 'sum'], lifeBoost: [0, 'sum'], hits: [0, 'sum'],
  muteA: [0, 'any'], muteP: [0, 'any'], taunt: [0, 'any'], backfire: [0, 'any'], poisonFood: [0, 'any'], pierce: [0, 'any'], pierceAll: [0, 'any'],
  names: [0, 'first'],
  tick: [1, 'do'], die: [1, 'do'], any: [1, 'do'], anyHit: [1, 'do'], hit: [1, 'do'], hitby: [1, 'do'], nearHit: [1, 'do'], near: [1, 'do'], step: [1, 'do'],
  leave: [1, 'do'], struck: [0, 'do'], left: [1, 'do'], made: [1, 'do'], used: [1, 'do'], healed: [0, 'do'], gain: [0, 'do'], start: [0, 'do'],
};
module.exports = h => {
  const {S, near, mon, T, ab, E} = h;
  const copied = i => {   // a flood fill over touching Mirrors
    const seen = new Set([i]), todo = [i], out = [];
    while (todo.length) for (const j of near(todo.pop())) if (mon(j) && !seen.has(j)) { seen.add(j); if (ab(j) === 'mirror') todo.push(j); else if (E.X()[ab(j)]) out.push(E.X()[ab(j)]); }
    return out;
  };
  const mirror = {
    name: 'Mirror', body: {life: 2},
    text: 'Has the abilities of all monsters touching it, and those a touching Mirror has.',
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
      name: 'Mage', body: {life: 1},
      text: 'Every step or hit: hits you for 1.',
      note: 'Hits every step. Kill it early; it feeds Imp.',
      interacts: [{with: 'imp', short: 'hit: fist', reason: 'makes Imp hit harder'}],
      tick: (c, i) => E.strike(c, i, 1, 'magic'),
    },
    imp: {
      name: 'Imp', body: {life: 1},
      text: '+1 fist each time you are hit.',
      note: 'Grows from every hit on the hero. Kill it before a long fight.',
      interacts: [{with: 'mage', short: 'grows from hits', reason: 'makes Mage\'s hits make Imp hit harder'}],
      anyHit: (c, j, i, lost) => { if (lost > 0) E.grow(j, 1); },
    },
  };
};
