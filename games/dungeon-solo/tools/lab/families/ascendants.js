'use strict';
// Ascendants: champions who grow. Time and wounds feed them: a tile left alone or hit but not killed becomes a bigger problem, so you kill clean or not at all.
// Soup: games/dungeon-solo/units/ascendants-soup.md; each unit names its group (A does -> B reacts).
// Currency (no unit names another unit): time passing (a monster's age is the time it has stood): made by Hourglass, Sundial and Vesper; grown from by Ripener, Elder, Zenith, Patron, Crown, Matriarch and Scar.
const BODY = {life: 4, str: 2};   // a wound must be survivable for a wounded monster to grow
module.exports = h => {
  const {S, near, mon, T, E} = h;
  const steps = (t, every) => Math.floor(t.age / every);
  return {
    // swap -> B fires when turn_end (maker)
    hourglass: {
      name: 'Hourglass', body: BODY,
      text: 'While Hourglass stands, each kill makes time pass once more.',
      note: 'Makes time at every kill. Kill it first, or kill little while it stands.',
      interacts: [
        {with: 'ripener', short: 'more time: fists', reason: 'makes Ripener hit harder sooner'},
        {with: 'zenith', short: 'more time: blasts sooner', reason: 'makes Zenith hit sooner'},
        {with: 'scar', short: 'more time: fists', reason: 'makes Scar hit harder'},
        {with: 'crown', short: 'more time: weaker fists', reason: 'makes Crown lower the hero\'s fists sooner'}],
      any: (c) => E.tick(c),
    },
    // give_keyword -> B fires when moves (maker)
    sundial: {
      name: 'Sundial', body: BODY,
      text: 'While Sundial stands, taking a potion, food, armor or cloak makes time pass once more.',
      note: 'Makes time when you heal. Kill it before you heal.',
      interacts: [
        {with: 'elder', short: 'more time: takes less', reason: 'makes Elder take less from blows'},
        {with: 'matriarch', short: 'more time: neighbours hit harder', reason: 'makes Matriarch strengthen its neighbours sooner'}],
      step: (c, k, to) => { const t = S().tiles[to]; if (t && !t.m && ['heal', 'food', 'armor', 'cloak'].includes(t.kind)) E.tick(c); },
    },
    // give_keyword -> B counts stat_changed of unit (maker)
    vesper: {
      name: 'Vesper', body: BODY,
      text: 'While Vesper stands, each hit on the hero makes time pass once more.',
      note: 'Makes time when you are hit. Kill it before a hard fight.',
      interacts: [
        {with: 'ripener', short: 'more time: fists', reason: 'makes Ripener hit harder sooner'},
        {with: 'patron', short: 'more time: gives fists', reason: 'makes Patron strengthen sooner'},
        {with: 'scar', short: 'more time: fists', reason: 'makes Scar hit harder'}],
      anyHit: (c, j, i, lost) => { if (lost > 0) E.tick(c); },
    },
    // negate_damage -> B fires when survives_damage (user)
    scar: {
      name: 'Scar', body: BODY,
      text: 'Each time passes while Scar is wounded, it gains 1 fist.',
      note: 'Grows once wounded. Kill it in one go or leave it whole.',
      interacts: [],
      tick: (c, i) => { if (T(i).life < T(i).mx) T(i).sb++; },
    },
    // stat_change -> B counts created of unit (user)
    ripener: {
      name: 'Ripener', body: BODY,
      text: 'Has 1 more fist for every 2 of its age.',
      note: 'Grows with age. Kill it young.',
      interacts: [],
      str: (i, s, t) => s + steps(t, 2),
    },
    // move -> B fires when damaged (user)
    elder: {
      name: 'Elder', body: BODY,
      text: 'Takes 1 less from each blow for every 3 of its age, up to 2 less; a blow takes at least 1.',
      note: 'Grows tough with age. Kill it young.',
      interacts: [],
      take: (at, d, src, t) => Math.max(1, d - Math.min(2, steps(t, 3))),
    },
    // give_keyword -> B fires when attacks (user)
    zenith: {
      name: 'Zenith', body: BODY,
      text: 'Each time its age reaches another 5, Zenith hits the hero for its fists.',
      note: 'Strikes with age wherever you are. Kill it before it comes of age.',
      interacts: [],
      tick: (c, i) => { const t = T(i), n = steps(t, 5); if (n > (t.z || 0)) { t.z = n; E.strike(c, i, E.strengthOf(i)); } },
    },
    // copy -> B counts stat_changed of unit (user)
    patron: {
      name: 'Patron', body: BODY,
      text: 'Each time its age reaches another 3, the monster touching Patron with the fewest fists gains 1 fist.',
      note: 'Grows its neighbours with age. Kill it young.',
      interacts: [],
      tick: (c, i) => {
        const t = T(i), n = steps(t, 3); if (n <= (t.z || 0)) return; t.z = n;
        const low = near(i).filter(mon).sort((a, b) => E.strengthOf(a) - E.strengthOf(b))[0]; if (low !== undefined) T(low).sb++;
      },
    },
    // remove_keyword -> B counts given_keyword (user)
    crown: {
      name: 'Crown', body: BODY,
      text: 'While Crown stands, the hero has 1 fist less for every 4 of its age, up to 2 less, but at least 1.',
      note: 'Weakens you with age. Kill it young.',
      interacts: [],
      fists: (f, j) => Math.max(1, f - Math.min(2, steps(T(j), 4))),
    },
    // copy_keywords -> B counts given_keyword of unit (user)
    matriarch: {
      name: 'Matriarch', body: BODY,
      text: 'Each monster touching Matriarch has 1 more fist for every 4 of Matriarch\'s age.',
      note: 'Strengthens its neighbours with age. Kill it young.',
      interacts: [],
      aura: (i, o) => steps(T(o), 4),
    },
  };
};
