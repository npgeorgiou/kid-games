'use strict';
// Collision: brawlers who use the edges of the grid. The shape of the board is the enemy: where you step decides what hits you.
// Soup: games/dungeon-solo/units/collision-soup.md; each unit names its group (A does -> B reacts).
// Currency (no unit names another unit):
// Hits on the hero: made by Cornerer, Crusher, Railer, Rimrunner, Wallbanger and Ricochet; grown from by Pitfighter, Hemmer, Railguard, Pinner and Ricochet.
const CORNERS = [0, 2, 6, 8];
let bouncing = false;   // a hit Ricochet makes does not bounce again
module.exports = h => {
  const {S, near, mon, T, E} = h;
  const corner = i => CORNERS.includes(i), middle = i => i === 4, edge = i => !corner(i) && !middle(i), rim = i => !middle(i);
  return {
    // strike -> B counts moves (maker)
    cornerer: {
      name: 'Cornerer',
      text: 'When the hero steps onto a corner tile, Cornerer hits him for 1.',
      note: 'Makes hits in the corners. Kill it, or keep out of the corners.',
      interacts: [
        {with: 'hemmer', short: 'corner hit: fists', reason: 'makes Hemmer hit harder'}],
      step: (c, k, to) => { if (corner(to)) E.strike(c, k, 1); },
    },
    // damage -> B counts dies (maker)
    crusher: {
      name: 'Crusher',
      text: 'When the hero steps onto the middle tile, Crusher hits him for 1 for each monster touching it.',
      note: 'Makes hits in the middle. Kill it, or step to the middle only when it is open.',
      interacts: [{with: 'pitfighter', short: 'middle hit: heart', reason: 'makes Pitfighter harder to kill'}],
      step: (c, k, to) => { if (middle(to)) { const n = near(4).filter(mon).length; if (n) E.strike(c, k, n); } },
    },
    // move -> B fires when moves_onto (maker)
    railer: {
      name: 'Railer',
      text: 'When the hero steps onto an edge tile touching Railer, Railer hits him for its fists.',
      note: 'Makes hits on the edges beside it. Kill it before walking past it.',
      interacts: [{with: 'railguard', short: 'edge hit: armor off', reason: 'makes Railguard take the hero\'s armor'}],
      near: (c, k, to) => { if (edge(to)) E.strike(c, k, E.strengthOf(k)); },
    },
    // move -> B fires when moves (maker)
    rimrunner: {
      name: 'Rimrunner',
      text: 'When the hero steps from one outer tile to another, Rimrunner hits him for 1.',
      note: 'Makes hits as you walk around the rim. Kill it, or cut through the middle.',
      interacts: [
        {with: 'railguard', short: 'edge hit: armor off', reason: 'makes Railguard take the hero\'s armor'},
        {with: 'hemmer', short: 'corner hit: fists', reason: 'makes Hemmer hit harder'}],
      step: (c, k, to) => { if (rim(S().hero) && rim(to)) E.strike(c, k, 1); },
    },
    // kill -> B fires when leaves_play (maker)
    wallbanger: {
      name: 'Wallbanger',
      text: 'When the hero kills a monster on an outer tile, Wallbanger hits him for 1.',
      note: 'Makes hits at every kill on the rim. Kill it, or fight in the middle.',
      interacts: [
        {with: 'pitfighter', short: 'hit: heart', reason: 'makes Pitfighter harder to kill when the hero stands in the middle'},
        {with: 'pinner', short: 'corner hit: armor lost', reason: 'makes Pinner take armor'}],
      any: (c, o, at, t, by) => { if (by === 'hero' && rim(at)) E.strike(c, o, 1); },
    },
    // copy -> B fires when strikes (maker and user)
    ricochet: {
      name: 'Ricochet',
      text: 'While Ricochet stands, when a monster touching the hero hits him, the monster on the opposite side of him hits him for 1.',
      note: 'Hits bounce across you. Never stand between two monsters.',
      interacts: [{with: 'hemmer', short: 'hit: fists', reason: 'makes Hemmer hit harder'}],
      anyHit: (c, j, i, lost) => {
        const h0 = S().hero, o = 2 * h0 - i;
        if (bouncing || lost <= 0 || !near(h0).includes(i) || o < 0 || o > 8 || !near(h0).includes(o) || !mon(o)) return;
        bouncing = true; try { E.strike(c, o, 1); } finally { bouncing = false; }
      },
    },
    // summon -> B fires when damaged (user)
    pitfighter: {
      name: 'Pitfighter',
      text: 'Gains 1 heart each time a monster hits the hero while he stands in the middle.',
      note: 'Grows from hits in the middle. Kill it before fighting from the middle.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0 && middle(S().hero)) { T(j).mx++; T(j).life++; } },
    },
    // start_attack -> B fires when damaged (user)
    hemmer: {
      name: 'Hemmer',
      text: 'Gains 1 fist each time a monster hits the hero while he stands in a corner.',
      note: 'Grows from hits in the corners. Kill it before fighting from a corner.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0 && corner(S().hero)) T(j).sb++; },
    },
    // strike -> B counts damaged of unit (user)
    railguard: {
      name: 'Railguard',
      text: 'While Railguard stands, 1 armor of the hero does not count for each hit he took on an edge tile since it came, up to 2.',
      note: 'Grows from hits on the edges. Kill it before fighting from an edge.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0 && edge(S().hero)) T(j).n = Math.min(2, (T(j).n || 0) + 1); },
      armorOff: o => T(o).n || 0,
    },
    // swap -> B fires when damaged (user)
    pinner: {
      name: 'Pinner',
      text: 'While Pinner stands, each hit on the hero while he stands in a corner takes 1 more armor.',
      note: 'Grows from hits in the corners. Kill it, or leave the corners.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0 && corner(S().hero)) S().armor = Math.max(0, S().armor - 1); },
    },
  };
};
