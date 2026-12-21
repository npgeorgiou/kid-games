'use strict';
// Menders: healers who will not let their own fall. Chip damage is wasted: wounds close and tough ones hold on, so you commit to one tile and finish it.
// Soup: games/dungeon-solo/units/menders-soup.md; each unit names its group (A does -> B reacts).
// Currencies (no unit names another unit):
// 1. Hits on the hero: made by Lancet and Poultice; grown from by Stitcher and Leech.
// 2. Menders on the board: made by Matron and Shepherd; grown from by Kin, Abbess and Ward.
// Cocoon is the family's fuse.
const BODY = {life: 5, str: 2};   // a plain 3-heart monster dies in one blow, so no wound would ever close
module.exports = h => {
  const {S, near, mon, T, ab, E} = h;
  const FAMILY = () => E.config().pool;
  const isMender = j => mon(j) && FAMILY().includes(ab(j));
  const others = i => E.monsters().filter(j => j !== i && isMender(j)).length;
  const heal = (j, n) => E.healM(j, n);
  return {
    // damage -> B fires when survives_damage (maker: hits on the hero)
    lancet: {
      name: 'Lancet', body: BODY,
      text: 'When the hero\'s blow leaves a monster touching Lancet alive, Lancet hits him for 1.',
      note: 'Makes hits when you do not finish what you hit beside it. Finish it, or kill Lancet first.',
      interacts: [
        {with: 'stitcher', short: 'hit: heals', reason: 'makes Stitcher heal'},
        {with: 'leech', short: 'hit beside: heals', reason: 'makes Leech heal'}],
      nearHit: (c, o, to) => { if (S().tiles[to] && S().tiles[to].life > 0) E.strike(c, o, 1); },
    },
    // heal -> B fires when healed (maker: hits on the hero)
    poultice: {
      name: 'Poultice', body: BODY,
      text: 'When a monster touching Poultice heals, Poultice hits the hero for 1.',
      note: 'Makes hits from healing beside it. Kill it before the healers.',
      interacts: [
        {with: 'stitcher', short: 'hit: heals', reason: 'makes Stitcher heal'},
        {with: 'leech', short: 'hit: heals', reason: 'makes Leech heal'}],
      healed: (o, j, n) => { if (n > 0 && near(o).includes(j)) E.strike({emptied: [], to: -1, hit: false}, o, 1); },
    },
    // heal -> B fires when survives_damage (user: hits on the hero)
    stitcher: {
      name: 'Stitcher', body: BODY,
      text: 'Each time any monster hits the hero, the most wounded monster touching Stitcher heals 1.',
      note: 'Heals from hits. Kill it before hitting its wounded neighbours.',
      interacts: [{with: 'poultice', short: 'heal beside: hit', reason: 'makes Poultice hit the hero'}],
      anyHit: (c, j, i, lost) => { if (lost <= 0) return; let best = 0, at = -1; for (const k of near(j)) if (mon(k) && T(k).mx - T(k).life > best) { best = T(k).mx - T(k).life; at = k; } if (at >= 0) heal(at, 1); },
    },
    // damage -> B counts nexus_damaged (user: hits on the hero)
    leech: {
      name: 'Leech', body: BODY,
      text: 'Leech heals as many hearts as the hero loses to monsters touching it.',
      note: 'Heals from hits beside it. Kill it in one go.',
      interacts: [{with: 'poultice', short: 'heal beside: hit', reason: 'makes Poultice hit the hero'}],
      anyHit: (c, j, i, lost) => { if (lost > 0 && (i === j || near(j).includes(i))) heal(j, lost); },
    },
    // revive -> B fires when countdown_done (fuse)
    cocoon: {
      name: 'Cocoon', body: BODY,
      text: 'After 4 steps on the board, each Mender heals fully, once.',
      note: 'Heals the whole family when its fuse runs out. Kill it within 4 steps.',
      interacts: [],
      tick: (c, i) => { if (T(i).age === 4) E.monsters().filter(isMender).forEach(j => heal(j, 99)); },
    },
    // summon -> B counts created of unit (maker: Menders on the board)
    matron: {
      name: 'Matron', body: BODY,
      text: 'While Matron stands, a refill that would be a potion or food is a Mender instead.',
      note: 'Makes Menders and takes your healing. Kill it first when you are hurt.',
      interacts: [
        {with: 'kin', short: 'more Menders: heals more', reason: 'makes Kin heal more'},
        {with: 'abbess', short: 'new Mender: all heal', reason: 'makes Abbess heal the family'},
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
        {with: 'ward', short: 'more Menders stand: blows take less', reason: 'makes blows beside Ward take less'}],
      nearTake: (o, at, d) => { const t = T(at); if (d >= t.life && !t.sv) { t.sv = 1; return t.life - 1; } return d; },
    },
    // summon -> B counts dies of unit (user: Menders on the board)
    kin: {
      name: 'Kin', body: BODY,
      text: 'When another Mender dies, Kin heals 1 for each Mender still on the board.',
      note: 'Grows from Menders standing. Kill it first, or with one blow.',
      interacts: [],
      any: (c, o, at, t) => { if (FAMILY().includes(t.kind)) heal(o, others(o)); },
    },
    // create -> B fires when created (user: Menders on the board)
    abbess: {
      name: 'Abbess', body: BODY,
      text: 'When a Mender is put onto the board, each Mender heals 1.',
      note: 'Heals the family whenever it grows. Kill it before more Menders come.',
      interacts: [],
      made: (c, o, at) => { if (isMender(at)) E.monsters().filter(isMender).forEach(j => heal(j, 1)); },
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
