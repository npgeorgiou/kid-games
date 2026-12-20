'use strict';
// Rotborn and Devourers: those who live from the dead and feed their own to the furnace. Every kill has a price: death feeds the others and the dead return where you just stood.
// Soup: games/dungeon-solo/units/rotborn-soup.md; each unit names its group (A does -> B reacts).
// Currency (no unit names another unit): deaths: made by Broodpit and Gravecaller; grown from by Sexton, Ghoul, Bloat, Wail, Carrion, Pyre, Glutton and Mourner.
const BODY = {life: 4, str: 2};   // a wounded monster must stand for Glutton and Mourner to matter
module.exports = h => {
  const {S, near, mon, T, ab, E} = h;
  const FAMILY = () => E.config().pool;
  return {
    // summon -> B fires when turn_start (maker)
    broodpit: {
      name: 'Broodpit', body: BODY,
      text: 'When the hero kills a monster touching Broodpit, the tile he leaves is refilled with one of the same kind.',
      note: 'Makes every death beside it come round again. Kill it before its neighbours.',
      interacts: [
        {with: 'ghoul', short: 'more to kill: fists', reason: 'makes Ghoul hit harder'},
        {with: 'wail', short: 'more to kill: hurts', reason: 'makes Wail hurt the hero more often'},
        {with: 'sexton', short: 'more deaths beside', reason: 'makes Sexton hit the hero more often'}],
      any: (c, o, at, t, by) => { if (by === 'hero' && near(o).includes(at)) { T(o).k = t.kind; T(o).kt = S().clock; } },
      names: i => T(i).kt === S().clock && T(i).k && T(i).k !== 'plain' ? [T(i).k] : null,
    },
    // kill -> B fires when activated (user)
    sexton: {
      name: 'Sexton', body: BODY,
      text: 'When a monster touching Sexton dies, Sexton hits the hero for 2.',
      note: 'Grows from deaths beside it. Kill it before its neighbours.',
      interacts: [],
      any: (c, o, at) => { if (near(o).includes(at)) E.strike(c, o, 2); },
    },
    // revive -> B fires when turn_end (maker)
    gravecaller: {
      name: 'Gravecaller', body: BODY,
      text: 'When the hero kills a Rotborn monster that has not come back before, it comes back onto the tile he just left.',
      note: 'Brings the dead back once each. Kill it before the others.',
      interacts: [
        {with: 'wail', short: 'more to kill: more deaths', reason: 'makes Wail hurt the hero more often'},
        {with: 'pyre', short: 'Pyre returns', reason: 'makes Pyre die twice'}],
      any: (c, o, at, t, by) => {
        if (by !== 'hero' || at !== c.to || t.back || !FAMILY().includes(t.kind)) return;
        const back = E.put(c, S().hero, t.kind); if (back) back.back = 1;
      },
    },
    // kill -> B counts dies (user)
    ghoul: {
      name: 'Ghoul', body: BODY,
      text: 'Gains 1 fist each time any monster dies.',
      note: 'Grows from every death. Kill it early.',
      interacts: [],
      any: (c, o) => { T(o).sb++; },
    },
    // give_keyword -> B counts dies of unit (user)
    bloat: {
      name: 'Bloat', body: BODY,
      text: 'Gains 2 hearts each time a monster touching it dies.',
      note: 'Grows from deaths beside it. Kill it before its neighbours.',
      interacts: [],
      any: (c, o, at) => { if (near(o).includes(at)) { T(o).mx += 2; T(o).life += 2; } },
    },
    // kill -> B fires when turn_end (user)
    wail: {
      name: 'Wail', body: BODY,
      text: 'Each time a monster dies, the hero takes 1.',
      note: 'Grows from every death. Kill it first.',
      interacts: [],
      any: () => E.direct(1),
    },
    // stat_change -> B counts created of unit (user)
    carrion: {
      name: 'Carrion', body: BODY,
      text: 'When a monster touching Carrion dies, Carrion gains its fists.',
      note: 'Grows from deaths beside it. Kill it before its strong neighbours.',
      interacts: [],
      any: (c, o, at, t) => { if (near(o).includes(at)) T(o).sb += t.str + t.sb; },
    },
    // summon -> B fires when stat_changed (user)
    pyre: {
      name: 'Pyre', body: BODY,
      text: 'When Pyre dies, each monster touching it gains 2 fists.',
      note: 'Its own death feeds its neighbours. Kill its neighbours first.',
      interacts: [],
      die: (c, at) => near(at).filter(mon).forEach(j => { T(j).sb += 2; }),
    },
    // mana_gain -> B fires when resource_gained (user)
    glutton: {
      name: 'Glutton', body: BODY,
      text: 'Each time a monster dies, Glutton heals fully.',
      note: 'Closes its wounds at every death. Kill it in one go.',
      interacts: [],
      any: (c, o) => { E.healM(o, 99); },
    },
    // sacrifice -> B counts moves (user)
    mourner: {
      name: 'Mourner', body: BODY,
      text: 'While Mourner stands, the hero has 1 armor less for each 2 monsters that died since it came, up to 3.',
      note: 'Grows from deaths. Kill it before the dead pile up.',
      interacts: [],
      any: (c, o) => { T(o).n = Math.min(6, (T(o).n || 0) + 1); },
      armorOff: o => Math.floor((T(o).n || 0) / 2),
    },
  };
};
