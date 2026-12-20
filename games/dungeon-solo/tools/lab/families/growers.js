'use strict';
// Growers: walls that grow. They are safe together and grow when left: you must split them apart or hit what stands alone, and you feel punished for waiting.
// Soup: games/dungeon-solo/units/growers-soup.md; each unit names its group (A does -> B reacts).
// Currencies (no unit names another unit):
// 1. Growers touching each other: made by Seeder and Spreader; grown from by Rootwall, Canopy, Thornbush and Sapling.
// 2. Time passing: made by Overgrowth and Bloomtime; grown from by Sapling, Ivy and Strangleweed.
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
        {with: 'bloomtime', short: 'new Grower: time', reason: 'makes Bloomtime make time pass'}],
      names: (i, at) => near(i).includes(at) ? FAMILY().filter(k => k !== 'seeder') : null,
    },
    // copy_keywords -> B fires when summoned (maker)
    spreader: {
      name: 'Spreader', body: BODY,
      text: 'While Spreader stands, a refill on a tile touching both the hero and Spreader is a Grower.',
      note: 'Grows the wall toward you. Kill it before you stand beside it long.',
      interacts: [
        {with: 'thornbush', short: 'more neighbours: hits back', reason: 'makes Thornbush hit back harder'},
        {with: 'sapling', short: 'more neighbours: hearts', reason: 'makes Sapling grow faster'}],
      names: (i, at) => near(i).includes(at) && near(S().hero).includes(at) ? FAMILY().filter(k => k !== 'spreader') : null,
    },
    // kill -> B fires when leaves_play (maker)
    overgrowth: {
      name: 'Overgrowth', body: BODY,
      text: 'When the hero steps away from a tile touching Overgrowth, time passes once more.',
      note: 'Makes time when you walk away from it. Fight it, or never stand beside it.',
      interacts: [
        {with: 'ivy', short: 'more time: fists', reason: 'makes Ivy hit harder'},
        {with: 'strangleweed', short: 'more time: hurts sooner', reason: 'makes Strangleweed hurt the hero sooner'}],
      leave: (c) => E.tick(c),
    },
    // give_keyword -> B fires when summoned (maker)
    bloomtime: {
      name: 'Bloomtime', body: BODY,
      text: 'While Bloomtime stands, each Grower put onto the board makes time pass once more.',
      note: 'Makes time as the wall grows. Kill it before more Growers come.',
      interacts: [
        {with: 'sapling', short: 'more time: hearts', reason: 'makes Sapling grow sooner'},
        {with: 'strangleweed', short: 'more time: hurts sooner', reason: 'makes Strangleweed hurt the hero sooner'}],
      made: (c, o, at) => { if (isGrower(at)) E.tick(c); },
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
    // stat_change -> B counts summoned of unit (user)
    sapling: {
      name: 'Sapling', body: BODY,
      text: 'Every 2nd time passes, Sapling gains 1 heart for each Grower touching it.',
      note: 'Grows with time inside the wall. Split it from the others or kill it early.',
      interacts: [],
      tick: (c, i) => { if (T(i).age % 2 === 0) { const n = touching(i); T(i).mx += n; T(i).life += n; } },
    },
    // kill -> B fires when turn_end (user)
    ivy: {
      name: 'Ivy', body: BODY,
      text: 'Has 1 more fist for every 2 times passed since the hero last stepped beside it, up to 3.',
      note: 'Grows when left. Visit it or kill it.',
      interacts: [],
      tick: (c, i) => { T(i).n = Math.min(6, (T(i).n || 0) + 1); },
      near: (c, k) => { T(k).n = 0; },
      str: (i, s, t) => s + Math.floor((t.n || 0) / 2),
    },
    // revive -> B counts stat_changed of unit (user)
    strangleweed: {
      name: 'Strangleweed', body: BODY,
      text: 'Every 3rd time passes, the hero takes 1 for each Grower on the board, up to 3.',
      note: 'Punishes waiting while the wall stands. Kill it early.',
      interacts: [],
      tick: (c, i) => { if (T(i).age % 3 === 0) E.direct(Math.min(3, E.monsters().filter(isGrower).length)); },
    },
  };
};
