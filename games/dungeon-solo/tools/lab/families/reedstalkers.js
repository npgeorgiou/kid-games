'use strict';
// Reedstalkers: hunters who weaken before they strike. A slow bleed: every step you take while they stand costs you something, so you hurry to clear them.
// Soup: games/dungeon-solo/units/reedstalkers-soup.md; each unit names its group (A does -> B reacts).
// Currency (no unit names another unit): time passing: made by Thicket and Stalk; grown from by Sapper, Bleeder, Strangler, Wither, Venom, Hunter, Fog and Wade.
module.exports = h => {
  const {S, near, mon, T, E} = h;
  const touchesHero = i => near(i).includes(S().hero);
  const count = (t, cap) => { t.n = Math.min(cap, (t.n || 0) + 1); };
  return {
    // draw -> B fires when drawn (maker)
    thicket: {
      name: 'Thicket',
      text: 'While Thicket stands, a monster put onto a tile touching the hero makes time pass once more.',
      note: 'Makes time when monsters close in. Kill it before the board fills around you.',
      interacts: [
        {with: 'sapper', short: 'more time: bleeds', reason: 'makes Sapper hurt the hero sooner'},
        {with: 'strangler', short: 'more time: fists', reason: 'makes Strangler hit harder'},
        {with: 'bleeder', short: 'more time: armor lost', reason: 'makes Bleeder take armor'}],
      made: (c, o, at) => { if (near(S().hero).includes(at)) E.tick(c); },
    },
    // move -> B fires when activated (maker)
    stalk: {
      name: 'Stalk',
      text: 'While Stalk stands, stepping onto a tile that touches no monster makes time pass once more.',
      note: 'Makes time on open ground. Kill it, or move from fight to fight.',
      interacts: [
        {with: 'wither', short: 'more time: healing weaker', reason: 'makes Wither weaken healing sooner'},
        {with: 'fog', short: 'more time: armor off', reason: 'makes Fog take armor sooner'},
        {with: 'venom', short: 'more time: poison', reason: 'makes Venom hurt the hero more often'}],
      step: (c, k, to) => { if (!near(to).some(mon)) E.tick(c); },
    },
    // damage -> B counts damaged of unit (user)
    sapper: {
      name: 'Sapper',
      text: 'Every 2nd time passes, the hero takes 1.',
      note: 'Bleeds you with time. Kill it first.',
      interacts: [],
      tick: (c, i) => { if (T(i).age % 2 === 0) E.direct(1); },
    },
    // give_keyword -> B fires when turn_end (user)
    bleeder: {
      name: 'Bleeder',
      text: 'Each time passes while Bleeder touches the hero, he loses 1 armor.',
      note: 'Bleeds your armor beside it. Kill it or step away.',
      interacts: [{with: 'venom', short: 'armor gone: poison', reason: 'makes Venom hurt the hero'}, {with: 'hunter', short: 'armor gone: fists', reason: 'makes Hunter hit harder'}],
      tick: (c, i) => { if (touchesHero(i)) S().armor = Math.max(0, S().armor - 1); },
    },
    // move -> B fires when attacks (user)
    strangler: {
      name: 'Strangler',
      text: 'Each time passes while Strangler touches the hero, it gains 1 fist.',
      note: 'Grows while you stay beside it. Kill it or step away.',
      interacts: [],
      tick: (c, i) => { if (touchesHero(i)) T(i).sb++; },
    },
    // discard -> B fires when discarded (user)
    wither: {
      name: 'Wither',
      text: 'While Wither stands, potions and food heal 1 less for every 3 times passed since it came.',
      note: 'Spoils healing with time. Kill it before you need to heal.',
      interacts: [],
      tick: (c, i) => count(T(i), 15),
      supply: (o, at, stat, n) => stat === 'life' ? Math.max(0, n - Math.floor((T(o).n || 0) / 3)) : n,
    },
    // increase_effect -> B fires when played (user)
    venom: {
      name: 'Venom',
      text: 'Each time passes while the hero has no armor, he takes 1.',
      note: 'Bleeds you once your armor is gone. Kill it while you still have armor.',
      interacts: [],
      tick: () => { if (S().armor === 0) E.direct(1); },
    },
    // first_strike -> B fires when strikes (user)
    hunter: {
      name: 'Hunter',
      text: 'Each time passes while the hero has no armor, Hunter gains 1 fist.',
      note: 'Grows once your armor is gone. Kill it while you still have armor.',
      interacts: [],
      tick: (c, i) => { if (S().armor === 0) T(i).sb++; },
    },
    // remove_keyword -> B fires when played (user)
    fog: {
      name: 'Fog',
      text: 'While Fog stands, 1 armor of the hero does not count for every 3 times passed since it came, up to 3.',
      note: 'Thins your armor with time. Kill it early.',
      interacts: [],
      tick: (c, i) => count(T(i), 9),
      armorOff: o => Math.floor((T(o).n || 0) / 3),
    },
    // excess_damage -> B counts damaged of unit (user)
    wade: {
      name: 'Wade',
      text: 'Every 3rd time passes, the monster touching the hero with the fewest hearts gains 1 heart.',
      note: 'Toughens what stands beside you with time. Kill it before you are surrounded.',
      interacts: [],
      tick: (c, i) => { if (T(i).age % 3) return; const v = near(S().hero).filter(mon).sort((a, b) => T(a).life - T(b).life)[0]; if (v !== undefined) { T(v).mx++; T(v).life++; } },
    },
  };
};
