'use strict';
// Frostborn: huge, slow monsters that store up. A few enormous problems you cannot ignore: each is costly to fight and the board starves your recovery.
// Soup: games/dungeon-solo/units/frostborn-soup.md; each unit names its group (A does -> B reacts).
// Currency (no unit names another unit): time passing: made by Blizzard and Hail; grown from by Avalanche, Icewall, Rime, Frostbite, Shiver, Mammoth, Rimeward and Floe.
const BODY = {life: 6, str: 3};   // huge: each one costs several blows
module.exports = h => {
  const {S, near, mon, T, E} = h;
  const store = (t, cap) => { t.n = Math.min(cap, (t.n || 0) + 1); };
  const lines = i => [...new Set(E.ROWS(i).concat(E.COLS(i)))];
  return {
    // mana_gain -> B fires when resource_gained (maker)
    blizzard: {
      name: 'Blizzard', body: BODY,
      text: 'While Blizzard stands, each time the hero gains hearts, time passes once more.',
      note: 'Makes healing cost time. Kill it before you heal.',
      interacts: [
        {with: 'avalanche', short: 'more time: stores', reason: 'makes Avalanche hit harder'},
        {with: 'frostbite', short: 'more time: stores', reason: 'makes Frostbite\'s death hurt more'},
        {with: 'mammoth', short: 'more time: grows', reason: 'makes Mammoth grow sooner'}],
      gain: (j, stat, n) => { if (stat === 'life' && n > 0 && S().state === 'play') E.tick({emptied: [], to: -1, hit: false}); },
    },
    // cant -> B fires when played (maker)
    hail: {
      name: 'Hail', body: BODY,
      text: 'While Hail stands, stepping onto gold or a rest tile makes time pass once more.',
      note: 'Makes taking gold and resting cost time. Kill it before you take them.',
      interacts: [
        {with: 'icewall', short: 'more time: takes less', reason: 'makes Icewall take less from blows'},
        {with: 'shiver', short: 'more time: weaker fists', reason: 'makes Shiver lower the hero\'s fists'},
        {with: 'rimeward', short: 'more time: neighbours stronger', reason: 'makes Rimeward strengthen its neighbours'}],
      step: (c, k, to) => { const t = S().tiles[to]; if (t && (t.kind === 'gold' || t.kind === 'rest')) E.tick(c); },
    },
    // play_card -> B fires when turn_end (user)
    avalanche: {
      name: 'Avalanche', body: BODY,
      text: 'Stores 1 fist each time passes, up to 6; its hit uses them all, and the store empties.',
      note: 'Grows with time and spends it in one hit. Fight it soon after it last hit, or kill it in one go.',
      interacts: [],
      tick: (c, i) => store(T(i), 6),
      str: (i, s, t) => s + (t.n || 0),
      hit: (c, i) => { T(i).n = 0; },
    },
    // damage -> B counts damaged (user)
    icewall: {
      name: 'Icewall', body: BODY,
      text: 'Takes 1 less from each blow for every 2 times passed since it was last hit, up to 3; a blow takes at least 1.',
      note: 'Hardens while left alone. Keep hitting it once you start.',
      interacts: [],
      tick: (c, i) => store(T(i), 6),
      take: (at, d, src, t) => { const out = Math.max(1, d - Math.floor((t.n || 0) / 2)); t.n = 0; return out; },
    },
    // first_strike -> B fires when strikes (user)
    rime: {
      name: 'Rime', body: BODY,
      text: 'Every 4th time passes, the hero\'s armor does not count until time passes again.',
      note: 'Strips your armor with time. Fight just after it has struck.',
      interacts: [],
      tick: (c, i) => { if (T(i).age % 4 === 0) S().rime = Math.max(S().rime || 0, 2); },
    },
    // keyword_action -> B counts dies of unit (user)
    frostbite: {
      name: 'Frostbite', body: BODY,
      text: 'Stores 1 each time passes, up to 5; when it dies, the hero takes what it stored.',
      note: 'Grows with time and hurts when it dies. Kill it early.',
      interacts: [],
      tick: (c, i) => store(T(i), 5),
      die: (c, at, t) => E.direct(t.n || 0),
    },
    // give_keyword -> B counts killed of unit (user)
    shiver: {
      name: 'Shiver', body: BODY,
      text: 'While Shiver stands, the hero has 1 fist less for every 3 times passed since his last kill, up to 2, but at least 1.',
      note: 'Weakens you while you do not kill. Keep killing, or kill it.',
      interacts: [],
      tick: (c, i) => store(T(i), 6),
      any: (c, o, at, t, by) => { if (by === 'hero') T(o).n = 0; },
      fists: (f, j) => Math.max(1, f - Math.floor((T(j).n || 0) / 3)),
    },
    // summon -> B counts damaged of unit (user)
    mammoth: {
      name: 'Mammoth', body: BODY,
      text: 'Every 3rd time passes, Mammoth gains 1 fist and 1 heart.',
      note: 'Grows slowly but on both sides. Kill it early.',
      interacts: [],
      tick: (c, i) => { if (T(i).age % 3 === 0) { const t = T(i); t.sb++; t.mx++; t.life++; } },
    },
    // create -> B counts stat_changed of unit (user)
    rimeward: {
      name: 'Rimeward', body: BODY,
      text: 'Each monster touching Rimeward has 1 more fist for every 2 times passed since the hero last hit one of them, up to 3.',
      note: 'Strengthens its neighbours while you leave them. Fight beside it or kill it.',
      interacts: [],
      tick: (c, i) => store(T(i), 6),
      nearHit: (c, o) => { T(o).n = 0; },
      aura: (i, o) => Math.floor((T(o).n || 0) / 2),
    },
    // excess_damage -> B counts damaged of unit (user)
    floe: {
      name: 'Floe', body: BODY,
      text: 'Every 2nd time passes while the hero stands in Floe\'s row or column, Floe gains 1 fist.',
      note: 'Grows while you stay in its lines. Kill it or leave its row and column.',
      interacts: [],
      tick: (c, i) => { if (T(i).age % 2 === 0 && lines(i).includes(S().hero)) T(i).sb++; },
    },
  };
};
