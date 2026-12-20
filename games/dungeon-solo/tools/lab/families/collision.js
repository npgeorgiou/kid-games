'use strict';
// Collision: brawlers who use the edges of the grid. The shape of the board is the enemy: where you step decides what hits you.
// Soup: games/dungeon-solo/units/collision-soup.md; each unit names its group (A does -> B reacts).
// Currencies (no unit names another unit):
// 1. Hits on the hero: made by Cornerer, Crusher, Railer and Ambusher; grown from by Pitfighter, Hemmer and Railguard.
// 2. Time passing: made by Mire and Drift; grown from by Ambusher and Pinner.
const CORNERS = [0, 2, 6, 8];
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
    // give_keyword -> B fires when turn_start (maker and user)
    ambusher: {
      name: 'Ambusher',
      text: 'Each time passes while the hero stands on an edge tile touching Ambusher, it hits him for 1.',
      note: 'Grows from time on the edges and makes hits. Do not wait beside it.',
      interacts: [{with: 'railguard', short: 'edge hit: armor off', reason: 'makes Railguard take the hero\'s armor'}],
      tick: (c, i) => { const h0 = S().hero; if (edge(h0) && near(i).includes(h0)) E.strike(c, i, 1); },
    },
    // cant -> B counts moves (maker)
    mire: {
      name: 'Mire',
      text: 'While Mire stands, stepping onto a corner tile makes time pass once more.',
      note: 'Makes time in the corners. Kill it, or keep out of the corners.',
      interacts: [
        {with: 'pinner', short: 'corner time: armor lost', reason: 'makes Pinner take armor'},
        {with: 'ambusher', short: 'more time: hits', reason: 'makes Ambusher hit more often'}],
      step: (c, k, to) => { if (corner(to)) E.tick(c); },
    },
    // repeat -> B counts moves of unit (maker)
    drift: {
      name: 'Drift',
      text: 'While Drift stands, a step from one outer tile to another makes time pass once more.',
      note: 'Makes time as you walk around the rim. Kill it, or cut through the middle.',
      interacts: [
        {with: 'ambusher', short: 'more time: hits', reason: 'makes Ambusher hit more often'},
        {with: 'pinner', short: 'more time: armor lost', reason: 'makes Pinner take armor'}],
      step: (c, k, to) => { if (rim(S().hero) && rim(to)) E.tick(c); },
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
    // swap -> B fires when turn_end (user)
    pinner: {
      name: 'Pinner',
      text: 'Each time passes while the hero stands in a corner, he loses 1 armor.',
      note: 'Grows from time in the corners. Kill it, or leave the corners.',
      interacts: [],
      tick: () => { if (corner(S().hero)) S().armor = Math.max(0, S().armor - 1); },
    },
  };
};
