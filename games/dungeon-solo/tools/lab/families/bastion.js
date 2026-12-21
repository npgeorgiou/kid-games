'use strict';
// Bastion: a wall that hurts to break. The owner's units: Retort, Rampart, Guard.
module.exports = h => {
  const {S, near, mon, T, E} = h;
  return {
    retort: {
      name: 'Retort',
      text: 'When the hero\'s blow leaves Retort alive, it hits him once more.',
      note: 'Hits again when you do not finish it. Kill it in one go.',
      interacts: [{with: 'rampart', short: 'more life: survives', reason: 'makes Retort survive blows and hit again'}],
      hitby: (c, to) => { if (S().tiles[to] && S().tiles[to].life > 0) E.strike(c, to, E.strengthOf(to)); },
    },
    rampart: {
      name: 'Rampart',
      text: 'Each time time passes, every monster gains 1 life.',
      note: 'Makes every monster harder to kill each step. Kill it first.',
      interacts: [{with: 'retort', short: 'life', reason: 'makes Retort survive the hero\'s blow'}, {with: 'guard', short: 'life', reason: 'makes Guard hold longer'}],
      tick: () => E.monsters().forEach(j => { T(j).life += 1; T(j).mx += 1; }),
    },
    guard: {
      name: 'Guard',
      text: 'A hero touching a Guard must hit a Guard first.',
      note: 'Shields the monsters beside the hero. Kill it to reach them.',
      interacts: [{with: 'rampart', short: 'shields', reason: 'makes Rampart harder to reach'}],
      taunt: () => true,
    },
  };
};
