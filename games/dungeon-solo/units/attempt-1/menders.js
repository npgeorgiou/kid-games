'use strict';
// Menders: healers who will not let their own fall. Chip damage is wasted: wounds close and tough ones hold on, so commit to one tile and finish it; the dead may come back.
// Soup: games/dungeon-solo/units/menders-soup.md; each unit names its group (A does -> B reacts). They reach each other by touching.
const FAMILY = ['salve', 'bloom', 'shepherd', 'gravekeeper', 'kin', 'leech', 'matron', 'grudge', 'stitcher', 'mourner'];
const BODY = {life: 5, str: 2};   // healers hold on: they live through the first blow, so healing matters
module.exports = h => {
  const {near, mon, T, touchesHero, E} = h;
  const isFam = k => FAMILY.includes(k);
  const count = (i, k) => { const t = T(i); t[k] = (t[k] || 0) + 1; return t[k]; };
  const U = {
    // heal -> fires when survives_damage
    salve: {
      name: 'Salve',
      text: 'When the hero hits a monster touching Salve and it survives, it heals 2 at once.',
      note: 'Each heal makes Bloom gain a fist; a monster Shepherd kept alive with 1 heart is healed back up. Kill it before chipping at its neighbours.',
      interacts: [
        {with: 'bloom', short: 'heal: Bloom +1 fist', reason: 'its heal makes Bloom hit harder'},
        {with: 'shepherd', short: 'heals the one Shepherd saved', reason: 'heals a monster Shepherd kept at 1 heart, so the hero must kill it twice over'}],
      nearHit: (c, o, to) => { if (T(to) && T(to).life > 0) E.healM(to, 2); },
    },
    // heal -> fires when healed
    bloom: {
      name: 'Bloom',
      text: 'Gains 1 fist each time a monster touching it is healed.',
      note: 'Salve, Kin, Leech and Stitcher heal, so each makes Bloom hit harder. Kill it before the healers work beside it.',
      interacts: [
        {with: 'salve', short: 'heal: +1 fist', reason: 'Salve\'s heal makes Bloom hit harder'},
        {with: 'stitcher', short: 'heal: +1 fist', reason: 'Stitcher\'s heal makes Bloom hit harder'},
        {with: 'leech', short: 'heal: +1 fist', reason: 'Leech healing itself beside Bloom makes Bloom hit harder'}],
      healed: (o, j) => { if (near(o).includes(j)) T(o).sb++; },
    },
    // give_keyword -> fires when keyword_used
    shepherd: {
      name: 'Shepherd',
      text: 'Each monster touching Shepherd survives its first deadly hit with 1 heart.',
      note: 'A saved monster stays wounded, so Grudge hurts more; Salve and Stitcher heal it back up. Kill Shepherd before its flock.',
      interacts: [
        {with: 'grudge', short: 'saved = wounded: Grudge hurts more', reason: 'a monster left at 1 heart is wounded, so it makes Grudge hit harder'},
        {with: 'leech', short: 'keeps Leech alive', reason: 'keeps Leech on the board, so it keeps draining the hero'}],
      nearTake: (o, at, d) => { const t = T(at); if (t.sv || t.life - d > 0) return d; t.sv = 1; return t.life - 1; },
    },
    // revive -> fires when turn_end
    gravekeeper: {
      name: 'Gravekeeper',
      text: 'Every 4th time the hero moves, the last Mender killed comes back onto the tile he just left.',
      note: 'Each comeback is another Mender to die, which gives Mourner one more save; Matron fills the board with Menders to bring back. Kill it early.',
      interacts: [
        {with: 'mourner', short: 'comes back to die again: Mourner +1 save', reason: 'a Mender that comes back dies again, so it gives Mourner one more save'},
        {with: 'matron', short: 'more Menders to bring back', reason: 'Matron\'s refills are Menders, so Gravekeeper always has one to bring back'}],
      any: (c, o, at, t) => { if (isFam(t.kind)) T(o).last = t.kind; },
      left: (c, o, from) => { if (count(o, 'k') % 4 === 0 && T(o).last) E.put(c, from, T(o).last); },
    },
    // mana_gain -> fires when resource_gained
    kin: {
      name: 'Kin',
      text: 'Each time the hero gains hearts, every Mender heals 1.',
      note: 'Each heal makes Bloom gain a fist. Kill it before you drink a potion.',
      interacts: [
        {with: 'bloom', short: 'heal: Bloom +1 fist', reason: 'its heal makes Bloom hit harder'},
        {with: 'shepherd', short: 'heals the one Shepherd saved', reason: 'heals a monster Shepherd kept at 1 heart'}],
      gain: (j, stat) => { if (stat === 'life') for (const i of E.monsters()) if (isFam(T(i).kind)) E.healM(i, 1); },
    },
    // damage -> fires when turn_end
    leech: {
      name: 'Leech',
      text: 'Each time passes while Leech touches the hero, he takes 1 and Leech heals 1.',
      note: 'Its heal makes Bloom gain a fist; Shepherd keeps it alive. Kill it or step away from it.',
      interacts: [
        {with: 'bloom', short: 'heal: Bloom +1 fist', reason: 'its heal beside Bloom makes Bloom hit harder'}],
      tick: (c, i) => { if (touchesHero(i)) { E.direct(1); E.healM(i, 1); } },
    },
    // summon -> counts dies of unit
    matron: {
      name: 'Matron',
      text: 'While Matron stands, the refill after a Mender dies is a Mender.',
      note: 'More Menders mean more for Gravekeeper to bring back and more deaths for Mourner. Kill it before the others.',
      interacts: [
        {with: 'gravekeeper', short: 'more Menders to bring back', reason: 'keeps Menders on the board for Gravekeeper to bring back'},
        {with: 'mourner', short: 'more Mender deaths', reason: 'more Menders on the board give Mourner more deaths to count'}],
      any: (c, o, at, t) => { if (isFam(t.kind) && o !== at) T(o).due = 1; },
      names: i => { if (!T(i).due) return; T(i).due = 0; return E.config().pool.filter(isFam); },
    },
    // damage -> fires when countdown_done
    grudge: {
      name: 'Grudge',
      text: 'Every 3rd time passes, the hero takes 1 for each wounded monster touching Grudge.',
      note: 'Shepherd leaves monsters at 1 heart, so it makes Grudge hurt more. Finish what you start next to it.',
      interacts: [
        {with: 'shepherd', short: 'saved = wounded', reason: 'Shepherd leaves monsters wounded, so Grudge hits harder'}],
      tick: (c, i) => { if (count(i, 'k') % 3 === 0) E.direct(near(i).filter(j => mon(j) && T(j).life < T(j).mx).length); },
    },
    // mana_gain -> counts moves
    stitcher: {
      name: 'Stitcher',
      text: 'Each time the hero steps, the most wounded monster touching Stitcher heals 1.',
      note: 'Its heal makes Bloom gain a fist and heals a monster Shepherd saved. Kill it before a long fight beside it.',
      interacts: [
        {with: 'bloom', short: 'heal: Bloom +1 fist', reason: 'its heal makes Bloom hit harder'},
        {with: 'shepherd', short: 'heals the one Shepherd saved', reason: 'heals a monster Shepherd kept at 1 heart'}],
      step: (c, k) => {
        let w = -1, at = -1;
        for (const j of near(k)) if (mon(j) && T(j).mx - T(j).life > w) { w = T(j).mx - T(j).life; at = j; }
        if (w > 0) E.healM(at, 1);
      },
    },
    // give_keyword -> counts dies of unit
    mourner: {
      name: 'Mourner',
      text: 'For each other Mender that dies while Mourner stands, Mourner survives one more deadly hit with 1 heart.',
      note: 'Gravekeeper and Matron bring Menders back to die again, so each gives it more saves. Kill it first.',
      interacts: [
        {with: 'gravekeeper', short: 'more deaths: more saves', reason: 'a brought-back Mender dies again, so Mourner survives one more deadly hit'}],
      any: (c, o, at, t) => { if (isFam(t.kind) && o !== at) count(o, 'saves'); },
      take: (at, d, src, t) => { if (t.saves > 0 && t.life - d <= 0) { t.saves--; return t.life - 1; } return d; },
    },
  };
  for (const u of Object.values(U)) u.body = u.body || BODY;
  return U;
};
