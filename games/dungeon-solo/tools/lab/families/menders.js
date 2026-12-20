'use strict';
// Menders: healers who will not let their own fall. Chip damage is wasted: wounds close and tough ones hold on, so you commit to one tile and finish it.
// Soup: games/dungeon-solo/units/menders-soup.md; each unit names its group (A does -> B reacts).
// Currencies (no unit names another unit):
// 1. Time passing: made by Vigil and Lull; grown from by Stitcher, Leech, Grudge, Vine.
// 2. Menders on the board: made by Matron and Shepherd; grown from by Kin and Ward.
const BODY = {life: 5, str: 2};   // a plain 3-heart monster dies in one blow, so no wound would ever close
module.exports = h => {
  const {S, near, mon, T, ab, E} = h;
  const FAMILY = () => E.config().pool;
  const isMender = j => mon(j) && FAMILY().includes(ab(j));
  const others = i => E.monsters().filter(j => j !== i && isMender(j)).length;
  const heal = (j, n) => E.healM(j, n);
  return {
    // mana_gain -> B counts moves (maker: time passing)
    vigil: {
      name: 'Vigil', body: BODY,
      text: 'Each time the hero steps onto a tile touching Vigil, time passes once more.',
      note: 'Makes time pass. Kill it before walking around its neighbours.',
      interacts: [
        {with: 'stitcher', short: 'more time: heals', reason: 'makes Stitcher heal more often'},
        {with: 'leech', short: 'more time: drains', reason: 'makes Leech drain more often'},
        {with: 'grudge', short: 'more time: hits sooner', reason: 'makes Grudge hit sooner'},
        {with: 'vine', short: 'more time: hearts', reason: 'makes Vine gain hearts sooner'}],
      ticks: 1,
    },
    // damage -> B counts damaged (maker: time passing)
    lull: {
      name: 'Lull', body: BODY,
      text: 'When the hero\'s blow leaves a monster touching Lull alive, time passes once more.',
      note: 'Makes time pass on every blow that does not kill. Finish what you hit beside it.',
      interacts: [
        {with: 'stitcher', short: 'more time: heals', reason: 'makes Stitcher heal more often'},
        {with: 'kin', short: 'more time: heals', reason: 'makes Kin heal more often'},
        {with: 'vine', short: 'more time: hearts', reason: 'makes Vine gain hearts sooner'}],
      nearHit: (c, o, to) => { if (S().tiles[to] && S().tiles[to].life > 0) E.tick(c); },
    },
    // heal -> B fires when survives_damage (user: time passing)
    stitcher: {
      name: 'Stitcher', body: BODY,
      text: 'Each time passes, the most wounded monster touching Stitcher heals 1.',
      note: 'Grows from time. Kill it before hitting its wounded neighbours.',
      interacts: [{with: 'ward', short: 'healed neighbours stand', reason: 'keeps more Menders standing for Ward'}],
      tick: (c, i) => { let best = 0, at = -1; for (const j of near(i)) if (mon(j) && T(j).mx - T(j).life > best) { best = T(j).mx - T(j).life; at = j; } if (at >= 0) heal(at, 1); },
    },
    // damage -> B fires when turn_end (user: time passing)
    leech: {
      name: 'Leech', body: BODY,
      text: 'Each time passes while Leech is wounded and touches the hero, he takes 1 and Leech heals 1.',
      note: 'Grows from time once wounded. Finish it in one go, or leave it whole.',
      interacts: [],
      tick: (c, i) => { if (T(i).life < T(i).mx && near(i).includes(S().hero)) { E.direct(1); heal(i, 1); } },
    },
    // damage -> B fires when countdown_done (user: time passing)
    grudge: {
      name: 'Grudge', body: BODY,
      text: 'Every 3rd time passes, the hero takes 1 for each wounded monster touching Grudge.',
      note: 'Grows from time and from wounds you leave. Finish what you hit beside it.',
      interacts: [],
      tick: (c, i) => { if (T(i).age % 3 === 0) E.direct(near(i).filter(j => mon(j) && T(j).life < T(j).mx).length); },
    },
    // draw -> B fires when round_start (user: time passing)
    vine: {
      name: 'Vine', body: BODY,
      text: 'Every 2nd time passes, Vine gains 1 heart.',
      note: 'Grows from time. Kill it early.',
      interacts: [],
      tick: (c, i) => { if (T(i).age % 2 === 0) { T(i).mx++; T(i).life++; } },
    },
    // summon -> B counts created of unit (maker: Menders on the board)
    matron: {
      name: 'Matron', body: BODY,
      text: 'While Matron stands, a refill that would be a potion or food is a Mender instead.',
      note: 'Makes Menders and takes your healing. Kill it first when you are hurt.',
      interacts: [
        {with: 'kin', short: 'more Menders: heals more', reason: 'makes Kin heal more'},
        {with: 'ward', short: 'more Menders: blows take less', reason: 'makes blows beside Ward take less'}],
      names: (i, at, t) => t && (t.kind === 'heal' || t.kind === 'food') ? FAMILY().filter(k => k !== 'matron') : null,
    },
    // give_keyword -> B fires when keyword_used (maker: Menders on the board)
    shepherd: {
      name: 'Shepherd', body: BODY,
      text: 'Each monster touching Shepherd survives its first deadly hit with 1 heart.',
      note: 'Keeps Menders standing. Kill it before its neighbours.',
      interacts: [
        {with: 'kin', short: 'more Menders stand: heals more', reason: 'makes Kin heal more'},
        {with: 'ward', short: 'more Menders stand: blows take less', reason: 'makes blows beside Ward take less'},
        {with: 'grudge', short: 'survivor stays wounded', reason: 'leaves a wounded monster for Grudge to count'}],
      nearTake: (o, at, d) => { const t = T(at); if (d >= t.life && !t.sv) { t.sv = 1; return t.life - 1; } return d; },
    },
    // summon -> B counts summoned of unit (user: Menders on the board)
    kin: {
      name: 'Kin', body: BODY,
      text: 'Each time passes, Kin heals 1 for each Mender touching it.',
      note: 'Grows from Menders standing and from time. Kill it with one big blow, or thin the Menders first.',
      interacts: [],
      tick: (c, i) => heal(i, near(i).filter(isMender).length),
    },
    // give_ability -> B counts given_keyword (user: Menders on the board)
    ward: {
      name: 'Ward', body: BODY,
      text: 'A blow on a monster touching Ward takes 1 less for every 2 other Menders on the board, up to 2 less.',
      note: 'Grows from Menders standing. Kill it first, or thin the Menders.',
      interacts: [],
      nearTake: (o, at, d) => Math.max(1, d - Math.min(2, Math.floor(others(o) / 2))),
    },
  };
};
