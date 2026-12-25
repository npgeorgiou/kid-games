'use strict';
// Bastion: a wall that hurts to break. The owner's units: Retort, Rampart, Guard.
module.exports = h => {
  const {S, near, mon, T, E} = h;
  return {
    retort: {
      name: 'Retort', body: {life: 3},
      text: 'Survives your blow: hits you back.',
      note: 'Hits again when you do not finish it. Kill it in one go.',
      interacts: [{with: 'rampart', short: 'more fists: survives', reason: 'makes Retort survive blows and hit again'}],
      hitby: (c, to) => { if (S().tiles[to] && S().tiles[to].life > 0) E.strike(c, to, E.strengthOf(to)); },
    },
    rampart: {
      name: 'Rampart', body: {life: 1},
      text: 'Every step or hit: every monster +1 fist.',
      note: 'Makes every monster harder to kill each step. Kill it first.',
      interacts: [{with: 'retort', short: 'fists', reason: 'makes Retort survive the hero\'s blow'}, {with: 'guard', short: 'fists', reason: 'makes Guard hold longer'}],
      tick: () => E.monsters().forEach(j => E.grow(j, 1)),
    },
    guard: {
      name: 'Guard', body: {life: 2},
      text: 'While you touch it, you must hit it first.',
      note: 'Shields the monsters beside the hero. Kill it to reach them.',
      interacts: [{with: 'rampart', short: 'shields', reason: 'makes Rampart harder to reach'}],
      taunt: () => true,
    },
  };
};
