'use strict';
// Frostborn: huge, slow monsters that store up. A few enormous problems you cannot ignore: each is costly to fight and the board starves your recovery.
// Soup: games/dungeon-solo/units/frostborn-soup.md; each unit names its group (A does -> B reacts).
// Currencies (no unit names another unit):
// 1. New monsters: made by Hail and Calving; grown from by Icewall, Frostbite, Mammoth and Rimeward.
// 2. Hits on the hero: made by Tusk and Rime; grown from by Avalanche and Shiver.
// Rime is the family's fuse.
const BODY = {life: 6, str: 3};   // huge: each one costs several blows
const SUPPLY = ['heal', 'food', 'armor', 'cloak'];
module.exports = h => {
  const {S, near, mon, T, E} = h;
  const store = (t, cap) => { t.n = Math.min(cap, (t.n || 0) + 1); };
  return {
    // cant -> B fires when played (maker)
    hail: {
      name: 'Hail', body: BODY,
      text: 'While Hail stands, a refill that would be gold is a Frostborn instead.',
      note: 'Makes Frostborn in place of gold. Kill it early.',
      interacts: [
        {with: 'mammoth', short: 'new monster: grows', reason: 'makes Mammoth grow'},
        {with: 'frostbite', short: 'new monster: stores', reason: 'makes Frostbite\'s death hurt more'}],
      names: (i, at, t) => t && t.kind === 'gold' ? E.config().pool.filter(k => k !== 'hail') : null,
    },
    // obliterate -> B fires when damaged (maker)
    calving: {
      name: 'Calving', body: BODY,
      text: 'When the hero\'s blow lands on Calving, each potion or food touching it is wiped away and refilled.',
      note: 'Breaks off new tiles and takes your healing when hit. Kill it with as few blows as you can.',
      interacts: [
        {with: 'icewall', short: 'new tiles: takes less', reason: 'makes Icewall take less from blows'},
        {with: 'rimeward', short: 'new tiles beside: fists', reason: 'makes Rimeward strengthen its neighbours'}],
      hitby: (c, to, dealt) => { if (dealt > 0) near(to).filter(k => T(k) && !mon(k) && (T(k).kind === 'heal' || T(k).kind === 'food')).forEach(k => { S().tiles[k] = null; c.emptied.push(k); }); },
    },
    // first_strike -> B fires when strikes (maker)
    tusk: {
      name: 'Tusk', body: BODY,
      text: 'When the hero fights a monster with more hearts than his fists, that monster hits him once more.',
      note: 'Makes hits in long fights. Kill it before fighting the big ones.',
      interacts: [
        {with: 'avalanche', short: 'hit: stores', reason: 'makes Avalanche hit harder'},
        {with: 'shiver', short: 'hit: weaker fists', reason: 'makes Shiver lower the hero\'s fists'}],
      step: (c, k, to) => { const t = S().tiles[to]; if (t && t.m && to !== k && t.life > E.fists()) E.strike(c, to, E.strengthOf(to)); },
    },
    // play_card -> B fires when turn_end (maker, fuse)
    rime: {
      name: 'Rime', body: BODY,
      text: 'Every 4 steps on the board, Rime hits the hero for its fists, and his armor does not count for that hit.',
      note: 'Its fuse strikes through armor. Kill it before it runs out.',
      interacts: [
        {with: 'avalanche', short: 'hit: stores', reason: 'makes Avalanche hit harder'},
        {with: 'shiver', short: 'hit: weaker fists', reason: 'makes Shiver lower the hero\'s fists'}],
      tick: (c, i) => { if (T(i).age % 4 === 0) { const r = S().rime; S().rime = 1; E.strike(c, i, E.strengthOf(i)); S().rime = r; } },
    },
    // damage -> B counts damaged (user)
    avalanche: {
      name: 'Avalanche', body: BODY,
      text: 'Stores 1 fist each time any monster hits the hero, up to 6; its own hit uses them all, and the store empties.',
      note: 'Grows from hits and spends it in one blow. Fight it soon after it last hit.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0 && i !== j) store(T(j), 6); },
      str: (i, s, t) => s + (t.n || 0),
      hit: (c, i) => { T(i).n = 0; },
    },
    // give_keyword -> B counts killed of unit (user)
    shiver: {
      name: 'Shiver', body: BODY,
      text: 'While Shiver stands, the hero has 1 fist less for every 3 hits he took since his last kill, up to 2 less, but at least 1.',
      note: 'Weakens you while you are hit and do not kill. Keep killing, or kill it.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0) store(T(j), 6); },
      any: (c, o, at, t, by) => { if (by === 'hero') T(o).n = 0; },
      fists: (f, j) => Math.max(1, f - Math.floor((T(j).n || 0) / 3)),
    },
    // damage -> B counts damaged of unit (user)
    icewall: {
      name: 'Icewall', body: BODY,
      text: 'Takes 1 less from a blow for every 2 monsters put onto the board since it was last hit, up to 3 less; a blow takes at least 1.',
      note: 'Hardens while the board refills. Keep hitting it once you start.',
      interacts: [],
      made: (c, o) => store(T(o), 6),
      take: (at, d, src, t) => { const out = Math.max(1, d - Math.floor((t.n || 0) / 2)); t.n = 0; return out; },
    },
    // keyword_action -> B counts dies of unit (user)
    frostbite: {
      name: 'Frostbite', body: BODY,
      text: 'Stores 1 each time a monster is put onto the board, up to 5; when it dies, the hero takes what it stored.',
      note: 'Grows as the board refills and hurts when it dies. Kill it early.',
      interacts: [],
      made: (c, o) => store(T(o), 5),
      die: (c, at, t) => E.direct(t.n || 0),
    },
    // summon -> B counts damaged of unit (user)
    mammoth: {
      name: 'Mammoth', body: BODY,
      text: 'For every 3 monsters put onto the board, Mammoth gains 1 fist and 1 heart.',
      note: 'Grows slowly but on both sides. Kill it early.',
      interacts: [],
      made: (c, o) => { const t = T(o); t.n = (t.n || 0) + 1; if (t.n % 3 === 0) { t.sb++; t.mx++; t.life++; } },
    },
    // create -> B counts stat_changed of unit (user)
    rimeward: {
      name: 'Rimeward', body: BODY,
      text: 'Each monster touching Rimeward has 1 more fist for every monster put onto a tile touching Rimeward since the hero last hit one of them, up to 3.',
      note: 'Strengthens its neighbours while you leave them. Fight beside it or kill it.',
      interacts: [],
      made: (c, o, at) => { if (near(o).includes(at)) store(T(o), 3); },
      nearHit: (c, o) => { T(o).n = 0; },
      aura: (i, o) => T(o).n || 0,
    },
  };
};
