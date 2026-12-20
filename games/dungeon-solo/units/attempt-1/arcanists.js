'use strict';
// Arcanists: scholars who copy and repeat. A trick left alive spreads: it is copied and repeated, and every kill or new tile sets something off.
// Soup: games/dungeon-solo/units/arcanists-soup.md; each unit names its group (A does -> B reacts).
const FAMILY = ['caller', 'herald', 'mirror', 'echo', 'tome', 'archivist', 'doubler', 'smudge', 'tally', 'rote'];
const SUPPLY = ['heal', 'food', 'armor', 'cloak'];
module.exports = h => {
  const {near, mon, T, ab, E} = h;
  const isFam = k => FAMILY.includes(k);
  return {
    // create -> fires when created
    caller: {
      name: 'Caller',
      text: 'While Caller stands, every refill is an Arcanist other than Caller.',
      note: 'Each new monster makes Herald gain a heart, gives Mirror a trick to copy, and makes Echo copy fists. Kill it first.',
      interacts: [
        {with: 'herald', short: '+1 heart per refill', reason: 'makes Herald gain a heart at every refill'},
        {with: 'mirror', short: 'new monster to copy', reason: 'gives Mirror a new monster to copy'},
        {with: 'echo', short: 'new monsters: Echo copies', reason: 'makes Echo copy fists at every refill'},
        {with: 'smudge', short: 'wiped tile becomes an Arcanist', reason: 'makes the tile Smudge wipes come back as an Arcanist'},
        {with: 'archivist', short: 'more Arcanists die', reason: 'fills the board with Arcanists, so more die and Archivist takes less'}],
      names: () => E.config().pool.filter(k => isFam(k) && k !== 'caller'),
    },
    // create -> fires when created
    herald: {
      name: 'Herald',
      text: 'Gains 1 heart each time a monster is put onto the board.',
      note: 'Caller makes every refill a monster and Smudge makes more refills, so each makes Herald harder to kill. Kill it before the board fills.',
      interacts: [
        {with: 'caller', short: '+1 heart per refill', reason: 'Caller makes every refill a monster, so Herald gains a heart each step'},
        {with: 'smudge', short: '+1 heart per wiped tile refilled by a monster', reason: 'a wiped tile refilled by a monster makes Herald gain a heart'}],
      made: (c, o) => { const t = T(o); t.mx++; t.life++; },
    },
    // copy -> fires when created
    mirror: {
      name: 'Mirror',
      text: 'The first monster put onto a tile touching Mirror gives Mirror its trick for good.',
      note: 'A copied Doubler or Caller works twice over. Kill it before a strong trick arrives beside it.',
      interacts: [
                {with: 'doubler', short: 'second Doubler', reason: 'copying Doubler makes more of its neighbours hit twice'},
        {with: 'caller', short: 'gets a trick sooner', reason: 'Caller brings new monsters beside it, so Mirror gets a trick sooner'}],
      copy: i => T(i).cp,
      made: (c, o, at) => { const k = ab(at); if (!T(o).cp && near(o).includes(at) && isFam(k) && k !== 'mirror') T(o).cp = k; },
    },
    // copy -> fires when drawn
    echo: {
      name: 'Echo',
      text: 'When a monster is put onto a tile touching Echo, Echo\'s fists become those of the strongest monster touching it, if that is more.',
      note: 'Caller brings new monsters, so Echo copies more often; Tally and Rote grow big fists for it to copy; Doubler makes its copied hit land twice. Kill it before Tally or Rote grows beside it.',
      interacts: [
        {with: 'caller', short: 'new monsters: Echo copies', reason: 'Caller makes every refill a monster, so Echo copies fists at every step'},
        {with: 'tally', short: 'copies Tally\'s fists', reason: 'Tally\'s grown fists make Echo hit harder when it copies them'},
        {with: 'rote', short: 'copies Rote\'s fists', reason: 'Rote\'s grown fists make Echo hit harder when it copies them'}],
      made: (c, o, at) => {
        if (!near(o).includes(at)) return;
        const t = T(o), best = Math.max(...near(o).filter(mon).map(j => T(j).str + T(j).sb));
        if (best > t.str + t.sb) t.sb = best - t.str;
      },
    },
    // draw -> counts drawn
    tome: {
      name: 'Tome',
      text: 'Gains 1 fist each time a monster is put onto a tile touching it.',
      note: 'Caller makes every refill a monster and Smudge makes more refills, so both make Tome hit harder; Echo copies its fists. Kill it before the board refills around it.',
      interacts: [
        {with: 'caller', short: 'new monster beside it: +1 fist', reason: 'Caller makes every refill a monster, so Tome hits harder'},
        {with: 'smudge', short: 'more refills: +1 fist', reason: 'a tile Smudge wipes is refilled beside Tome, so Tome hits harder'},
        {with: 'echo', short: 'Echo copies its fists', reason: 'its grown fists make Echo hit harder when it copies them'}],
      made: (c, o, at) => { if (near(o).includes(at)) T(o).sb++; },
    },
    // keyword_action -> counts dies of unit
    archivist: {
      name: 'Archivist',
      text: 'Takes 1 less from each hit for each Arcanist that died while it stood, but at least 1.',
      note: 'Caller keeps the board full of Arcanists, so every fight around it makes Archivist harder to hurt. Kill it early, before the others.',
      interacts: [
        {with: 'caller', short: 'more Arcanists die: takes less', reason: 'Caller fills the board with Arcanists, so more die and Archivist takes less from each hit'}],
      any: (c, o, at, t) => { if (isFam(t.kind)) T(o).n = (T(o).n || 0) + 1; },
      take: (at, d, src, t) => Math.max(1, d - (t.n || 0)),
    },
    // repeat -> fires when played
    doubler: {
      name: 'Doubler',
      text: 'When the hero steps onto a monster touching Doubler, that monster hits him twice.',
      note: 'Each double hit makes Tally gain 2 fists and makes Echo\'s copied hit land twice. Kill it before fighting its neighbours.',
      interacts: [
        {with: 'tally', short: 'double hit: +2 fists', reason: 'a double hit makes Tally gain 2 fists'},
        {with: 'echo', short: 'Echo hits twice', reason: 'makes Echo\'s copied hit land twice'}],
      hits: () => 1,
    },
    // obliterate -> fires when leaves_play
    smudge: {
      name: 'Smudge',
      text: 'Each time passes, one potion, food, armor or cloak tile touching Smudge is wiped away and refilled.',
      note: 'While Caller stands the refill is an Arcanist, which makes Herald gain a heart. Kill it to keep your healing.',
      interacts: [
        {with: 'caller', short: 'wiped tile becomes an Arcanist', reason: 'the wiped tile comes back as an Arcanist while Caller stands'},
        {with: 'herald', short: '+1 heart per refill', reason: 'the monster that refills the wiped tile makes Herald gain a heart'}],
      tick: (c, i) => {
        const j = near(i).find(k => T(k) && !mon(k) && SUPPLY.includes(T(k).kind));
        if (j !== undefined) { E.S().tiles[j] = null; c.emptied.push(j); }
      },
    },
    // damage -> counts nexus_damaged
    tally: {
      name: 'Tally',
      text: 'Gains 1 fist each time any monster hits the hero.',
      note: 'Doubler makes its neighbours hit twice, so it makes Tally grow twice as fast. Kill it before a long fight.',
      interacts: [
        {with: 'doubler', short: 'double hit: +2 fists', reason: 'a double hit makes Tally gain 2 fists'},
        {with: 'echo', short: 'Echo copies Tally', reason: 'makes Echo hit harder when it copies Tally\'s fists'}],
      anyHit: (c, j, i, lost) => { if (lost > 0) T(j).sb++; },
    },
    // play_card -> counts played
    rote: {
      name: 'Rote',
      text: 'Gains 1 fist each time the hero steps onto a tile touching it.',
      note: 'Doubler makes that grown hit land twice; Echo copies its grown fists. Kill it before walking around it.',
      interacts: [
        {with: 'doubler', short: 'Rote hits twice', reason: 'makes Rote hit twice'},
        {with: 'echo', short: 'Echo copies Rote', reason: 'makes Echo hit harder when it copies Rote\'s fists'}],
      near: (c, k) => { T(k).sb++; },
    },
  };
};
