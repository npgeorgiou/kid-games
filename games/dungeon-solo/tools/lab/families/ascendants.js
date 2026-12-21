'use strict';
// Ascendants: champions who grow. Every hit they land feeds them and a wound left open makes them bigger, so you kill clean or not at all.
// Soup: games/dungeon-solo/units/ascendants-soup.md; each unit names its group (A does -> B reacts).
// Currency (no unit names another unit): hits on the hero: made by Zenith, Scar, Champion and Gladiator; grown from by Patron, Crown, Matriarch, Ascender, Laurel and Victor.
// Zenith is the family's fuse.
const BODY = {life: 4, str: 2};   // a wound must be survivable for Scar to matter
module.exports = h => {
  const {S, near, mon, T, E} = h;
  const count = (t, cap) => { t.n = Math.min(cap, (t.n || 0) + 1); };
  return {
    // give_keyword -> B fires when attacks (maker, fuse)
    zenith: {
      name: 'Zenith', body: BODY,
      text: 'Every 5 steps on the board, Zenith hits the hero for its fists, wherever he is.',
      note: 'Its fuse strikes from afar. Kill it before it runs out.',
      interacts: [
        {with: 'patron', short: 'hit: a neighbour grows', reason: 'makes Patron strengthen a neighbour'},
        {with: 'ascender', short: 'hit: heals', reason: 'makes Ascender heal fully'}],
      tick: (c, i) => { if (T(i).age % 5 === 0) E.strike(c, i, E.strengthOf(i)); },
    },
    // negate_damage -> B fires when survives_damage (maker)
    scar: {
      name: 'Scar', body: BODY,
      text: 'When the hero\'s blow leaves a monster touching Scar alive, that monster hits him once more.',
      note: 'Makes hits from open wounds. Kill clean beside it, or kill it first.',
      interacts: [
        {with: 'crown', short: 'hit: hitter grows', reason: 'makes Crown strengthen the monster that hit'},
        {with: 'matriarch', short: 'hit: neighbours stronger', reason: 'makes Matriarch strengthen its neighbours'}],
      nearHit: (c, o, to) => { if (S().tiles[to] && S().tiles[to].life > 0) E.strike(c, to, E.strengthOf(to)); },
    },
    // swap -> B fires when turn_end (maker)
    champion: {
      name: 'Champion', body: BODY,
      text: 'When the hero kills a monster, the monster with the most fists on the board hits him for 1.',
      note: 'Makes hits at every kill. Kill it first.',
      interacts: [
        {with: 'laurel', short: 'hit: stores fists', reason: 'makes Laurel\'s death strengthen more'},
        {with: 'victor', short: 'hit beside: heart', reason: 'makes Victor harder to kill'}],
      any: (c, o, at, t, by) => {
        if (by !== 'hero') return;
        const top = E.monsters().sort((a, b) => E.strengthOf(b) - E.strengthOf(a))[0];
        if (top !== undefined) E.strike(c, top, 1);
      },
    },
    // stat_change -> B fires when strikes (maker)
    gladiator: {
      name: 'Gladiator', body: BODY,
      text: 'When the hero fights a monster touching Gladiator, the monster with the most fists touching him also hits him for 1.',
      note: 'Makes hits in crowded fights. Kill it before fighting beside it.',
      interacts: [
        {with: 'patron', short: 'hit: a neighbour grows', reason: 'makes Patron strengthen a neighbour'},
        {with: 'crown', short: 'hit: hitter grows', reason: 'makes Crown strengthen the monster that hit'}],
      nearHit: (c, o, to) => {
        const top = near(S().hero).filter(j => mon(j) && j !== to).sort((a, b) => E.strengthOf(b) - E.strengthOf(a))[0];
        if (top !== undefined) E.strike(c, top, 1);
      },
    },
    // copy -> B counts stat_changed of unit (user)
    patron: {
      name: 'Patron', body: BODY,
      text: 'Each time a monster hits the hero, the monster touching Patron with the fewest fists gains 1 fist.',
      note: 'Grows its weakest neighbour from hits. Kill it before a long fight.',
      interacts: [],
      anyHit: (c, j, i, lost) => {
        if (lost <= 0) return;
        const low = near(j).filter(mon).sort((a, b) => E.strengthOf(a) - E.strengthOf(b))[0]; if (low !== undefined) T(low).sb++;
      },
    },
    // remove_keyword -> B counts given_keyword (user)
    crown: {
      name: 'Crown', body: BODY,
      text: 'While Crown stands, each monster that hits the hero gains 1 fist.',
      note: 'Every hit crowns the one who landed it. Kill it before a long fight.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0 && S().tiles[i] && S().tiles[i].m) T(i).sb++; },
    },
    // copy_keywords -> B counts given_keyword of unit (user)
    matriarch: {
      name: 'Matriarch', body: BODY,
      text: 'Each monster touching Matriarch has 1 more fist for every 3 hits on the hero since Matriarch came.',
      note: 'Strengthens its neighbours from hits. Kill it early.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0) count(T(j), 15); },
      aura: (i, o) => Math.floor((T(o).n || 0) / 3),
    },
    // mana_gain -> B fires when resource_gained (user)
    ascender: {
      name: 'Ascender', body: BODY,
      text: 'Each time a monster hits the hero, Ascender heals fully.',
      note: 'Closes its wounds at every hit on you. Kill it in one go.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0) E.healM(j, 99); },
    },
    // summon -> B fires when stat_changed (user)
    laurel: {
      name: 'Laurel', body: BODY,
      text: 'When Laurel dies, each monster touching it gains 1 fist for every 2 hits on the hero since Laurel came.',
      note: 'Its death crowns its neighbours. Kill its neighbours first, or kill it early.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0) count(T(j), 10); },
      die: (c, at, t) => { const n = Math.floor((t.n || 0) / 2); near(at).filter(mon).forEach(j => { T(j).sb += n; }); },
    },
    // move -> B fires when damaged (user)
    victor: {
      name: 'Victor', body: BODY,
      text: 'Gains 1 heart each time a monster touching Victor hits the hero.',
      note: 'Grows from hits beside it. Kill it before fighting its neighbours.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0 && near(j).includes(i)) { T(j).mx++; T(j).life++; } },
    },
  };
};
