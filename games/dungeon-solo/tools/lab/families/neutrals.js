'use strict';
// Neutral units of the owner's list: they belong to no family.
const HEALTH_ARMOR = ['heal', 'food', 'cheese', 'bonfire', 'armor', 'cloak', 'iron'],   // small and big healing, small and big armor
  THORN = 2, BROODLING = 1;
module.exports = h => {
  const {S, near, mon, T, ab, E} = h;
  const others = i => E.monsters().filter(j => j !== i).length;
  return {
    swarm: {
      name: 'Swarm', body: {life: 1},
      text: '+1 fist per other monster.',
      note: 'Strong on a full board. Kill others first or catch it early.',
      interacts: [{with: 'brood', short: 'more monsters', reason: 'makes Swarm stronger'}],
      extra: i => others(i),
    },
    wrecker: {
      name: 'Wrecker', body: {life: 2},
      text: 'Every step or hit: touching healing and armor tiles become rest ground.',
      note: 'Spoils the good tiles beside it. Take them first or kill it.',
      interacts: [{with: 'brood', short: 'rest ground', reason: 'makes room for Brood\'s units'}],
      tick: (c, i) => near(i).forEach(j => { const t = S().tiles[j]; if (t && !t.m && HEALTH_ARMOR.includes(t.kind)) S().tiles[j] = E.tile('rest', j); }),
    },
    stoneskin: {
      name: 'Stoneskin', body: {life: 3},
      text: 'Tiles do not hurt it.',
      note: 'Only your fists hurt it.',
      interacts: [{with: 'vulture', short: 'stays', reason: 'makes Vulture\'s food last'}],
      take: (at, d, src) => src === 'tool' ? 0 : d,
    },
    spoiler: {
      name: 'Spoiler', body: {life: 2},
      text: 'Healing and armor tiles give 1 less.',
      note: 'Makes your supplies weaker. Kill it before you need them.',
      interacts: [{with: 'brute', short: 'less healing', reason: 'makes Brute\'s growth outpace you'}],
      supply: (o, at, stat, n, kind) => HEALTH_ARMOR.includes(kind) ? Math.max(0, n - 1) : n,
    },
    vulture: {
      name: 'Vulture', body: {life: 1},
      text: 'Another monster dies: +1 fist.',
      note: 'Grows from every death. Kill it before the others.',
      interacts: [{with: 'brood', short: 'deaths', reason: 'makes Vulture hit harder'}],
      any: (c, o) => { E.grow(o, 1); },
    },
    brood: {
      name: 'Brood', body: {life: 1},
      text: 'Every step or hit: a unit with 1 fist on a rest ground tile.',
      note: 'Fills the empty ground. Kill it first.',
      interacts: [{with: 'herald', short: 'new units', reason: 'makes Herald grow'}, {with: 'swarm', short: 'more monsters', reason: 'makes Swarm stronger'}],
      tick: (c, i) => {
        const s = S(), rest = [...Array(9).keys()].filter(j => s.tiles[j] && s.tiles[j].kind === 'rest');
        if (!rest.length) return;
        const at = E.chance(rest); if (at < 0) return;
        s.tiles[at] = E.unit('broodling', BROODLING); E.made(c, at);
      },
    },
    herald: {
      name: 'Herald', body: {life: 1},
      text: 'A unit appears: +1 fist.',
      note: 'Grows with every new monster. Kill it early.',
      interacts: [{with: 'brood', short: 'grows', reason: 'makes Herald hit harder'}],
      made: (c, o) => E.grow(o, 1),
    },
    thorn: {
      name: 'Thorn', body: {life: 2},
      text: 'You step next to it: hits you for 2.',
      note: 'Hurts you when you come near. Kill it from afar or go around.',
      interacts: [{with: 'stoneskin', short: 'hits', reason: 'makes walking around Stoneskin costly'}],
      near: (c, k) => E.strike(c, k, THORN),
    },
    brute: {
      name: 'Brute', body: {life: 1},
      text: 'Every step or hit: +1 fist.',
      note: 'Grows every step. Kill it early.',
      interacts: [{with: 'spoiler', short: 'grows', reason: 'makes Spoiler\'s weaker supplies hurt more'}],
      tick: (c, i) => E.grow(i, 1),
    },
    hexer: {
      name: 'Hexer', body: {life: 2},
      text: 'Your passive is off.',
      note: 'Silences your passive. Kill it when you need it.',
      interacts: [{with: 'brute', short: 'no passive', reason: 'makes Brute harder to catch'}],
      muteP: () => true,
    },
    devourer: {
      name: 'Devourer', body: {life: 1},
      text: 'Every step or hit: eats the touching unit with most fists, gains its fists.',
      note: 'Grows by eating its neighbours. Kill it before it eats.',
      interacts: [{with: 'brood', short: 'eats', reason: 'makes Devourer grow on Brood\'s units'}],
      tick: (c, i) => {
        const prey = near(i).filter(j => mon(j) && S().tiles[j].kind !== 'boss'); if (!prey.length) return;
        const j = prey.reduce((a, b) => S().tiles[b].life > S().tiles[a].life ? b : a), n = S().tiles[j].life;
        E.kill(c, j, 'other'); if (mon(i)) { E.grow(i, n); }
      },
    },
    spite: {
      name: 'Spite', body: {life: 3},
      text: 'Survives a hit: +2 fists.',
      note: 'Hits harder after every hit that does not kill it. Kill it in one go.',
      interacts: [{with: 'thorn', short: 'hard to finish', reason: 'makes the hero stay near Thorn longer'}],
      struck: at => { E.grow(at, 2); },
    },
  };
};
