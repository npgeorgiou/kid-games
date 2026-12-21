'use strict';
// Growers: walls that grow. They are safe together and grow when left: you must split them apart or hit what stands alone, and you feel punished for waiting.
// Soup: games/dungeon-solo/units/growers-soup.md; each unit names its group (A does -> B reacts).
// Currencies (no unit names another unit):
// 1. Growers on the board and touching each other: made by Seeder and Spreader; grown from by Rootwall, Canopy, Thornbush, Ivy and Snarlroot.
// 2. New monsters: made by Seeder and Spreader; grown from by Overgrowth and Strangleweed.
// Bloomtime is the family's fuse.
const BODY = {life: 4, str: 2};   // a wall: it must survive a blow for being safe together to matter
module.exports = h => {
  const {S, near, mon, T, ab, E} = h;
  const FAMILY = () => E.config().pool;
  const isGrower = j => mon(j) && FAMILY().includes(ab(j));
  const touching = i => near(i).filter(isGrower).length;
  return {
    // stat_change -> B counts created of unit (maker)
    seeder: {
      name: 'Seeder', body: BODY,
      text: 'While Seeder stands, every refill on a tile touching it is a Grower.',
      note: 'Makes Growers around itself. Kill it before the wall closes.',
      interacts: [
        {with: 'rootwall', short: 'more neighbours: takes less', reason: 'makes Rootwall take less from blows'},
        {with: 'canopy', short: 'more neighbours: fists', reason: 'makes Canopy\'s neighbours hit harder'},
        {with: 'overgrowth', short: 'new Grower: hearts', reason: 'makes Overgrowth thicken the wall'}],
      names: (i, at) => near(i).includes(at) ? FAMILY().filter(k => k !== 'seeder') : null,
    },
    // copy_keywords -> B fires when summoned (maker)
    spreader: {
      name: 'Spreader', body: BODY,
      text: 'While Spreader stands, a refill on a tile touching both the hero and Spreader is a Grower.',
      note: 'Grows the wall toward you. Kill it before you stand beside it long.',
      interacts: [
        {with: 'thornbush', short: 'more neighbours: hits back', reason: 'makes Thornbush hit back harder'},
        {with: 'strangleweed', short: 'new Grower by the hero: hit', reason: 'makes Strangleweed hit the hero'}],
      names: (i, at) => near(i).includes(at) && near(S().hero).includes(at) ? FAMILY().filter(k => k !== 'spreader') : null,
    },
    // grow -> B fires when summoned (user)
    overgrowth: {
      name: 'Overgrowth', body: BODY,
      text: 'When a Grower is put onto the board, each Grower touching it gains 1 heart.',
      note: 'The wall thickens as it grows. Kill it before more Growers come.',
      interacts: [],
      made: (c, o, at) => { if (isGrower(at)) near(at).filter(isGrower).forEach(j => { T(j).mx++; T(j).life++; }); },
    },
    // give_keyword -> B fires when summoned (fuse)
    bloomtime: {
      name: 'Bloomtime', body: BODY,
      text: 'Every 4 steps on the board, each Grower touching Bloomtime gains 1 fist.',
      note: 'Its fuse strengthens the wall around it. Kill it, or its neighbours, before it runs out.',
      interacts: [],
      tick: (c, i) => { if (T(i).age % 4 === 0) near(i).filter(isGrower).forEach(j => { T(j).sb++; }); },
    },
    // give_ability -> B fires when given_keyword (user)
    rootwall: {
      name: 'Rootwall', body: BODY,
      text: 'Takes 1 less from each blow for each Grower touching it, up to 2 less; a blow takes at least 1.',
      note: 'Safe beside other Growers. Kill its neighbours first.',
      interacts: [],
      take: (at, d) => Math.max(1, d - Math.min(2, touching(at))),
    },
    // stat_set -> B fires when summoned (user)
    canopy: {
      name: 'Canopy', body: BODY,
      text: 'Each monster touching Canopy has 1 more fist for each Grower touching Canopy.',
      note: 'Strengthens a closed wall. Kill it, or open the wall around it.',
      interacts: [],
      aura: (i, o) => touching(o),
    },
    // grow -> B fires when survives_damage (user)
    thornbush: {
      name: 'Thornbush', body: BODY,
      text: 'When the hero\'s blow lands on Thornbush, it hits him for 1 for each Grower touching it.',
      note: 'Hurts to hit inside the wall. Kill its neighbours first.',
      interacts: [],
      hitby: (c, to, dealt) => { const n = touching(to); if (dealt > 0 && n) E.strike(c, to, n); },
    },
    // kill -> B fires when turn_end (user)
    ivy: {
      name: 'Ivy', body: BODY,
      text: 'Has 1 more fist for each other Grower on the board, up to 3.',
      note: 'Grows with the wall. Kill it, or thin the Growers first.',
      interacts: [],
      str: (i, s) => s + Math.min(3, E.monsters().filter(j => j !== i && isGrower(j)).length),
    },
    // create -> B fires when created (user)
    strangleweed: {
      name: 'Strangleweed', body: BODY,
      text: 'While Strangleweed stands, a Grower put onto a tile touching the hero hits him for 1.',
      note: 'New Growers lash out beside you. Kill it before the wall grows toward you.',
      interacts: [],
      made: (c, o, at) => { if (isGrower(at) && near(S().hero).includes(at)) E.strike(c, at, 1); },
    },
    // kill -> B fires when leaves_play (user)
    snarlroot: {
      name: 'Snarlroot', body: BODY,
      text: 'While Snarlroot stands, when the hero kills a Grower, each Grower touching it hits him for 1.',
      note: 'Every kill inside the wall costs you. Kill it, or kill what stands alone.',
      interacts: [],
      any: (c, o, at, t, by) => { if (by === 'hero' && FAMILY().includes(t.kind)) near(at).filter(isGrower).forEach(j => E.strike(c, j, 1)); },
    },
  };
};
