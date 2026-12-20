'use strict';
// Bastion: a wall that hurts to break. Fighting head-on costs you: they hold armor and hit back, so you plan what to hit and what to leave.
// Soup: games/dungeon-solo/units/bastion-soup.md; each unit names its group (A does -> B reacts).
// Currency (no unit names another unit): hits on the hero: made by Spiker, Retort, Crossguard, Sallyport and Ballista; grown from by Mason, Rampart, Spite, Grind, Embrasure and Ballista.
const BODY = {life: 5, str: 2};   // a wall: tricks that fire on a survived blow need hearts to survive it
module.exports = h => {
  const {S, near, mon, T, ab, E} = h;
  const lines = i => [...new Set(E.ROWS(i).concat(E.COLS(i)))].filter(j => j !== i);
  return {
    // give_keyword -> B fires when strikes_nexus (maker)
    spiker: {
      name: 'Spiker', body: BODY,
      text: 'When the hero\'s blow lands on a monster touching Spiker, Spiker hits him for 1.',
      note: 'Makes hits. Kill it before fighting its neighbours.',
      interacts: [
        {with: 'mason', short: 'hit: armor', reason: 'makes Mason give armor'},
        {with: 'rampart', short: 'hit: heart', reason: 'makes Rampart harder to kill'}],
      nearHit: (c, o, to, dealt) => { if (dealt > 0) E.strike(c, o, 1); },
    },
    // negate_damage -> B fires when survives_damage (maker)
    retort: {
      name: 'Retort', body: BODY,
      text: 'When the hero\'s blow leaves Retort alive, it hits him once more.',
      note: 'Makes hits when you do not finish it. Kill it in one go or leave it.',
      interacts: [
        {with: 'spite', short: 'hit: stores', reason: 'makes Spite\'s death hurt more'},
        {with: 'grind', short: 'hit: armor lost', reason: 'makes Grind take armor'}],
      hitby: (c, to) => { if (S().tiles[to] && S().tiles[to].life > 0) E.strike(c, to, E.strengthOf(to)); },
    },
    // move -> B fires when activated (maker)
    crossguard: {
      name: 'Crossguard', body: BODY,
      text: 'When the hero steps onto a tile touching Crossguard that is not a monster, Crossguard hits him for 1.',
      note: 'Makes hits when you pick up tiles beside it. Kill it before taking what lies next to it.',
      interacts: [
        {with: 'embrasure', short: 'hit: armor tiles weaker', reason: 'makes armor tiles give less through Embrasure'},
        {with: 'rampart', short: 'hit: heart', reason: 'makes Rampart harder to kill'}],
      near: (c, k, to) => { if (!mon(to)) E.strike(c, k, 1); },
    },
    // kill -> B fires when leaves_play (maker)
    sallyport: {
      name: 'Sallyport', body: BODY,
      text: 'When the hero kills a monster touching Sallyport, Sallyport hits him for its fists.',
      note: 'Makes hits at every kill beside it. Kill it before its neighbours.',
      interacts: [
        {with: 'mason', short: 'hit: armor', reason: 'makes Mason give armor'},
        {with: 'spite', short: 'hit: stores', reason: 'makes Spite\'s death hurt more'}],
      any: (c, o, at, t, by) => { if (by === 'hero' && near(o).includes(at)) E.strike(c, o, E.strengthOf(o)); },
    },
    // stat_change -> B counts healed of unit (user)
    mason: {
      name: 'Mason', body: BODY,
      text: 'Each time any monster hits the hero, each monster touching Mason gains 1 armor, up to 2.',
      note: 'Grows from hits. Kill it before a long fight beside it.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0) near(j).filter(mon).forEach(k => { T(k).arm = Math.min(2, T(k).arm + 1); }); },
    },
    // summon -> B fires when damaged (user)
    rampart: {
      name: 'Rampart', body: BODY,
      text: 'Gains 1 heart each time any monster hits the hero.',
      note: 'Grows from hits. Kill it early.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0) { T(j).mx++; T(j).life++; } },
    },
    // kill -> B fires when countdown_done (user)
    spite: {
      name: 'Spite', body: BODY,
      text: 'When Spite dies, the hero takes 1 for each time a monster hit him while it stood, up to 3.',
      note: 'Grows from hits. Kill it before the hits pile up.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0) T(j).n = Math.min(3, (T(j).n || 0) + 1); },
      die: (c, at, t) => E.direct(t.n || 0),
    },
    // stat_set -> B counts damaged of unit (user)
    grind: {
      name: 'Grind', body: BODY,
      text: 'While Grind stands, each hit on the hero takes 1 more armor.',
      note: 'Grows from hits. Kill it while you have armor to keep.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0) S().armor = Math.max(0, S().armor - 1); },
    },
    // move -> B fires when damaged (maker and user)
    ballista: {
      name: 'Ballista', body: BODY,
      text: 'Each time another monster hits the hero while he stands in Ballista\'s row or column, Ballista hits him for 1.',
      note: 'Grows from hits in its lines. Keep out of its row and column, or kill it.',
      interacts: [{with: 'rampart', short: 'hit: heart', reason: 'makes Rampart harder to kill'}],
      anyHit: (c, j, i, lost) => { if (lost > 0 && ab(i) !== 'ballista' && lines(j).includes(S().hero)) E.strike(c, j, 1); },
    },
    // stat_change -> B counts created of unit (user)
    embrasure: {
      name: 'Embrasure', body: BODY,
      text: 'While Embrasure stands, armor tiles give 1 less for every 2 hits on the hero since it came.',
      note: 'Grows from hits. Kill it before you need armor.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0) T(j).n = Math.min(10, (T(j).n || 0) + 1); },
      supply: (o, at, stat, n) => stat === 'armor' ? Math.max(0, n - Math.floor((T(o).n || 0) / 2)) : n,
    },
  };
};
