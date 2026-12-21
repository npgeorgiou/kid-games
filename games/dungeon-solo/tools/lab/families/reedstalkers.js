'use strict';
// Reedstalkers: hunters who weaken before they strike. Every hit you take while they stand costs you something more, and once your armor is gone they close in.
// Soup: games/dungeon-solo/units/reedstalkers-soup.md; each unit names its group (A does -> B reacts).
// Currency (no unit names another unit): hits on the hero: made by Spearreed, Hunter, Thicket and Sapper; grown from by Hamstring, Venom, Wither, Fog, Strangler and Wade.
// Thicket is the family's fuse.
module.exports = h => {
  const {S, near, mon, T, E} = h;
  const count = (t, cap) => { t.n = Math.min(cap, (t.n || 0) + 1); };
  const bare = () => S().armor === 0;
  return {
    // move -> B fires when activated (maker)
    spearreed: {
      name: 'Spearreed',
      text: 'When the hero has no armor and steps onto a tile touching Spearreed, it hits him for 1.',
      note: 'Makes hits once your armor is gone. Kill it while you have armor.',
      interacts: [
        {with: 'hamstring', short: 'hit: weaker fists', reason: 'makes Hamstring lower the hero\'s fists'},
        {with: 'strangler', short: 'hit beside: fists', reason: 'makes Strangler hit harder'}],
      near: (c, k) => { if (bare()) E.strike(c, k, 1); },
    },
    // first_strike -> B fires when strikes (maker)
    hunter: {
      name: 'Hunter',
      text: 'When the hero, with no armor, fights a monster touching Hunter, Hunter hits him for its fists too.',
      note: 'Makes hits once your armor is gone. Kill it before its neighbours.',
      interacts: [
        {with: 'venom', short: 'hit: poison', reason: 'makes Venom hurt the hero'},
        {with: 'wade', short: 'hit: a neighbour toughens', reason: 'makes Wade toughen a monster beside the hero'}],
      nearHit: (c, o) => { if (bare()) E.strike(c, o, E.strengthOf(o)); },
    },
    // draw -> B fires when drawn (maker, fuse)
    thicket: {
      name: 'Thicket',
      text: 'Every 4 steps on the board, Thicket hits the hero for 2, wherever he is.',
      note: 'Its fuse strikes from afar. Kill it before it runs out.',
      interacts: [
        {with: 'wither', short: 'hit: healing weaker', reason: 'makes Wither weaken healing'},
        {with: 'fog', short: 'hit: armor off', reason: 'makes Fog take armor'}],
      tick: (c, i) => { if (T(i).age % 4 === 0) E.strike(c, i, 2); },
    },
    // damage -> B counts damaged of unit (maker)
    sapper: {
      name: 'Sapper',
      text: 'When the hero kills a monster while he has no armor, Sapper hits him for 1.',
      note: 'Makes hits at every kill once your armor is gone. Kill it while you have armor.',
      interacts: [
        {with: 'hamstring', short: 'hit: weaker fists', reason: 'makes Hamstring lower the hero\'s fists'},
        {with: 'fog', short: 'hit: armor off', reason: 'makes Fog take armor'}],
      any: (c, o, at, t, by) => { if (by === 'hero' && bare()) E.strike(c, o, 1); },
    },
    // give_keyword -> B fires when turn_end (user)
    hamstring: {
      name: 'Hamstring',
      text: 'While Hamstring stands, the hero has 1 fist less for every 2 hits he took since it came, up to 2 less, but at least 1.',
      note: 'Weakens you from hits. Kill it before the hits pile up.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0) count(T(j), 4); },
      fists: (f, j) => Math.max(1, f - Math.floor((T(j).n || 0) / 2)),
    },
    // increase_effect -> B fires when played (user)
    venom: {
      name: 'Venom',
      text: 'While Venom stands, each hit on the hero while he has no armor takes 1 heart more.',
      note: 'Worsens every hit once your armor is gone. Kill it while you have armor.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0 && bare()) E.direct(1); },
    },
    // discard -> B fires when discarded (user)
    wither: {
      name: 'Wither',
      text: 'While Wither stands, potions and food heal 1 less for each hit on the hero since it came.',
      note: 'Spoils healing from hits. Kill it before you need to heal.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0) count(T(j), 10); },
      supply: (o, at, stat, n) => stat === 'life' ? Math.max(0, n - (T(o).n || 0)) : n,
    },
    // remove_keyword -> B fires when played (user)
    fog: {
      name: 'Fog',
      text: 'While Fog stands, 1 armor of the hero does not count for every 2 hits he took since it came, up to 3.',
      note: 'Thins your armor from hits. Kill it early.',
      interacts: [{with: 'spearreed', short: 'no armor: hits', reason: 'makes Spearreed hit the hero'}],
      anyHit: (c, j, i, lost) => { if (lost > 0) count(T(j), 6); },
      armorOff: o => Math.floor((T(o).n || 0) / 2),
    },
    // move -> B fires when attacks (user)
    strangler: {
      name: 'Strangler',
      text: 'Gains 1 fist each time a monster touching Strangler hits the hero.',
      note: 'Grows from hits beside it. Kill it before fighting its neighbours.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0 && near(j).includes(i)) T(j).sb++; },
    },
    // excess_damage -> B counts damaged of unit (user)
    wade: {
      name: 'Wade',
      text: 'Each time a monster hits the hero, the monster touching him with the fewest hearts gains 1 heart.',
      note: 'Toughens what stands beside you from hits. Kill it before you are surrounded.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost <= 0) return; const v = near(S().hero).filter(mon).sort((a, b) => T(a).life - T(b).life)[0]; if (v !== undefined) { T(v).mx++; T(v).life++; } },
    },
  };
};
