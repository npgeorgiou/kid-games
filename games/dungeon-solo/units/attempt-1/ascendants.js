'use strict';
// Ascendants: champions who grow. Time and wounds feed them: a tile left alone, or hit but not killed, becomes a bigger problem, so kill clean or not at all.
// Soup: games/dungeon-solo/units/ascendants-soup.md. Growth shows as extra fists on the tile; they reach each other by touching.
const FAMILY = ['veteran', 'rival', 'squire', 'mentor', 'patient', 'stalwart', 'heir', 'breaker', 'trainer', 'glory'];
const BODY = {life: 5, str: 2}   // champions: they live through the first blow, so their growth shows;
module.exports = h => {
  const {near, mon, T, E} = h;
  const isFam = k => FAMILY.includes(k);
  const grown = j => (mon(j) ? T(j).sb : 0);
  const U = {
    // negate_damage -> fires when survives_damage
    veteran: {
      name: 'Veteran',
      text: 'Gains 1 fist each time it survives a hit from the hero.',
      note: 'Rival copies its growth and Breaker beside it hits harder. Kill it in one blow.',
      interacts: [
        {with: 'rival', short: 'Rival copies its growth', reason: 'its extra fists make Rival hit harder'},
        {with: 'breaker', short: 'grown: Breaker +1', reason: 'its extra fists beside Breaker make Breaker hit harder'}],
      hitby: (c, to) => { if (T(to).life > 0) T(to).sb++; },
    },
    // copy -> counts stat_changed of unit
    rival: {
      name: 'Rival',
      text: 'Has the extra fists of the most-grown monster touching it, on top of its own.',
      note: 'Veteran, Patient and Trainer grow beside it, so they make Rival hit harder. Kill the grown one first, or Rival.',
      interacts: [
        {with: 'veteran', short: 'copies its growth', reason: 'Veteran\'s growth makes Rival hit harder'},
        {with: 'trainer', short: 'copies the growth', reason: 'Trainer grows Rival\'s neighbours, so Rival hits harder'}],
      str: (i, s) => s + Math.max(0, ...near(i).map(grown)),
    },
    // give_keyword -> fires when attacks
    squire: {
      name: 'Squire',
      text: 'When the hero hits Squire, each monster touching it gains 1 fist.',
      note: 'Its neighbours\' growth feeds Rival and Breaker. Kill it in one blow or leave it.',
      interacts: [
        {with: 'rival', short: 'neighbours grow: Rival copies', reason: 'grows Rival or its neighbours, so Rival hits harder'},
        {with: 'breaker', short: 'grown: Breaker +1', reason: 'grows Breaker\'s neighbours, so Breaker hits harder'}],
      hitby: (c, to) => { for (const j of near(to)) if (mon(j)) T(j).sb++; },
    },
    // stat_set -> fires when summoned
    mentor: {
      name: 'Mentor',
      text: 'A monster put onto a tile touching Mentor starts with Mentor\'s extra fists.',
      note: 'Veteran-style growth on Mentor spreads to newcomers; Heir takes them in. Kill it once it has grown.',
      interacts: [
        {with: 'heir', short: 'newcomer\'s fists: Heir takes them', reason: 'gives newcomers extra fists, which Heir then gains'},
        {with: 'trainer', short: 'Trainer grows it: it passes on', reason: 'Trainer\'s growth on Mentor is passed to every newcomer'}],
      made: (c, o, at) => { if (near(o).includes(at)) T(at).sb += T(o).sb; },
    },
    // stat_set -> counts moves of unit
    patient: {
      name: 'Patient',
      text: 'Gains 1 fist for every 2 steps it has stood on the board.',
      note: 'Its growth feeds Rival and Breaker. Kill it early; it only gets worse.',
      interacts: [
        {with: 'rival', short: 'Rival copies its growth', reason: 'its growing fists make Rival hit harder'},
        {with: 'breaker', short: 'grown: Breaker +1', reason: 'its extra fists beside Breaker make Breaker hit harder'}],
      tick: (c, i) => { if (T(i).age % 2 === 0) T(i).sb++; },
    },
    // negate_damage -> fires when survives_damage
    stalwart: {
      name: 'Stalwart',
      text: 'Each hit it survives makes it take 1 less from every later hit, but at least 1.',
      note: 'Squire and Veteran beside it grow while it holds. Kill it with a big blow first.',
      interacts: [
        {with: 'squire', short: 'holds the fight beside Squire', reason: 'lasting longer keeps the hero hitting beside Squire'}],
      take: (at, d, src, t) => Math.max(1, d - t.surv),
    },
    // copy_keywords -> fires when summoned
    heir: {
      name: 'Heir',
      text: 'When a monster is put onto a tile touching Heir, Heir gains that monster\'s extra fists.',
      note: 'Mentor gives newcomers extra fists, so it makes Heir grow. Kill Mentor first.',
      interacts: [
        {with: 'mentor', short: 'newcomer\'s fists: +fists', reason: 'Mentor\'s newcomers carry extra fists, which make Heir hit harder'}],
      made: (c, o, at) => { if (near(o).includes(at)) T(o).sb += T(at).sb; },
    },
    // remove_keyword -> counts given_keyword
    breaker: {
      name: 'Breaker',
      text: 'Hits 1 harder for each monster touching it that has extra fists.',
      note: 'Veteran, Squire, Patient, Trainer and Glory grow its neighbours. Kill it, or kill clean beside it.',
      interacts: [
        {with: 'trainer', short: 'grown neighbour: +1', reason: 'Trainer grows its neighbours, so Breaker hits harder'},
        {with: 'squire', short: 'grown neighbours: +1 each', reason: 'Squire grows its neighbours, so Breaker hits harder'}],
      str: (i, s) => s + near(i).filter(k => grown(k) > 0).length,
    },
    // give_keyword -> counts stat_changed of unit
    trainer: {
      name: 'Trainer',
      text: 'Each time passes, the monster touching Trainer with the fewest fists gains 1 fist.',
      note: 'Its growth feeds Rival, Breaker and Mentor. Kill it before waiting beside it.',
      interacts: [
        {with: 'rival', short: 'neighbours grow: Rival copies', reason: 'grows Rival\'s neighbours, so Rival hits harder'},
        {with: 'mentor', short: 'grows Mentor', reason: 'grows Mentor, which passes the fists to newcomers'}],
      tick: (c, i) => {
        let low = Infinity, at = -1;
        for (const j of near(i)) if (mon(j) && E.strengthOf(j) < low) { low = E.strengthOf(j); at = j; }
        if (at >= 0) T(at).sb++;
      },
    },
    // copy -> fires when activated
    glory: {
      name: 'Glory',
      text: 'When the hero uses his active item, every Ascendant gains 2 fists.',
      note: 'The growth feeds Rival and Breaker. Kill it before you use your active.',
      interacts: [
        {with: 'rival', short: '+2 fists: Rival copies', reason: 'grows Rival\'s neighbours, so Rival hits harder'},
        {with: 'breaker', short: 'grown: Breaker +1', reason: 'grows Breaker\'s neighbours, so Breaker hits harder'}],
      used: () => { for (const j of E.monsters()) if (isFam(T(j).kind)) T(j).sb += 2; },
    },
  };
  for (const u of Object.values(U)) u.body = u.body || BODY;
  return U;
};
