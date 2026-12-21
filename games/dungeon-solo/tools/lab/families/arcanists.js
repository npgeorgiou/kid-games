'use strict';
// Arcanists: scholars who copy and repeat. A trick left alive spreads: it is copied and repeated, and every kill or new tile sets something off.
// Soup: games/dungeon-solo/units/arcanists-soup.md; each unit names its group (A does -> B reacts).
// Currencies (no unit names another unit):
// 1. New monsters: made by Caller and Smudge; grown from by Mirror, Tome, Herald, Echo.
// 2. Hits on the hero: made by Doubler and Proctor; grown from by Tally and Archivist.
const SUPPLY = ['heal', 'food', 'armor', 'cloak'];
module.exports = h => {
  const {S, near, mon, T, ab, E} = h;
  const FAMILY = () => E.config().pool;
  return {
    // create -> B fires when created (maker: new monsters)
    caller: {
      name: 'Caller',
      text: 'While Caller stands, every refill is an Arcanist other than Caller.',
      note: 'Makes new monsters. Kill it first when grown monsters stand near it.',
      interacts: [
        {with: 'tome', short: 'new monster beside: +1 fist', reason: 'makes Tome hit harder'},
        {with: 'herald', short: 'new monster: +1 heart', reason: 'makes Herald harder to kill'},
        {with: 'mirror', short: 'new monster: new trick', reason: 'gives Mirror a trick to copy'},
        {with: 'echo', short: 'new monster: copies fists', reason: 'makes Echo copy fists'},
        {with: 'proctor', short: 'new monster beside: hit', reason: 'makes Proctor hit the hero'}],
      names: () => FAMILY().filter(k => k !== 'caller'),
    },
    // obliterate -> B fires when leaves_play (maker: new monsters)
    smudge: {
      name: 'Smudge',
      text: 'When the hero kills a monster touching Smudge, one potion, food, armor or cloak tile touching Smudge is wiped away and refilled.',
      note: 'Makes refills, so more new monsters, and takes healing away. Kill it to keep your healing.',
      interacts: [
        {with: 'herald', short: 'more refills: hearts', reason: 'makes Herald harder to kill'},
        {with: 'tome', short: 'refill beside: +1 fist', reason: 'makes Tome hit harder'},
        {with: 'proctor', short: 'refill beside: hit', reason: 'makes Proctor hit the hero'}],
      any: (c, o, at, t, by) => {
        if (by !== 'hero' || !near(o).includes(at)) return;
        const j = near(o).find(k => T(k) && !mon(k) && SUPPLY.includes(T(k).kind));
        if (j !== undefined) { S().tiles[j] = null; c.emptied.push(j); }
      },
    },
    // copy -> B fires when created (user: new monsters)
    mirror: {
      name: 'Mirror',
      text: 'Each monster put onto a tile touching Mirror gives Mirror its trick while that kind still touches Mirror, until the next one comes.',
      note: 'The more new monsters, the sooner it holds a strong trick. Kill the original beside it, or Mirror, before the copy builds.',
      interacts: [
        {with: 'doubler', short: 'copies: second Doubler', reason: 'makes more monsters hit twice'},
        {with: 'tally', short: 'copies: second Tally', reason: 'makes a second monster grow from hits'}],
      copy: i => { const k = T(i).cp; return k && near(i).some(j => mon(j) && S().tiles[j].kind === k) ? k : null; },
      made: (c, o, at) => { if (near(o).includes(at)) { const k = ab(at); if (k !== 'mirror' && FAMILY().includes(k)) T(o).cp = k; } },
    },
    // draw -> B counts drawn (user: new monsters)
    tome: {
      name: 'Tome',
      text: 'Gains 1 fist each time a monster is put onto a tile touching it.',
      note: 'Grows from new monsters beside it. Kill it before the board refills around it.',
      interacts: [{with: 'echo', short: 'big fists to copy', reason: 'makes Echo hit harder'}],
      made: (c, o, at) => { if (near(o).includes(at)) T(o).sb++; },
    },
    // create -> B fires when created (user: new monsters)
    herald: {
      name: 'Herald',
      text: 'Gains 1 heart each time a monster is put onto the board.',
      note: 'Grows from every new monster. Kill it early, before it is too tough for one blow.',
      interacts: [],
      made: (c, o) => { const t = T(o); t.mx++; t.life++; },
    },
    // copy -> B fires when drawn (user: new monsters)
    echo: {
      name: 'Echo',
      text: 'When a monster is put onto a tile touching Echo, Echo\'s fists become those of the strongest monster touching it, if that is more.',
      note: 'Grows from new monsters beside grown ones. Kill it before a grown monster stands beside it.',
      interacts: [],
      made: (c, o, at) => {
        if (!near(o).includes(at)) return;
        const t = T(o), best = Math.max(...near(o).filter(mon).map(j => E.strengthOf(j)));
        if (best > t.str + t.sb) t.sb = best - t.str;
      },
    },
    // repeat -> B fires when played (maker: hits on the hero)
    doubler: {
      name: 'Doubler',
      text: 'A monster touching Doubler hits the hero twice when he fights it.',
      note: 'Makes hits on the hero. Kill it before fighting its neighbours.',
      interacts: [
        {with: 'tally', short: 'double hit: +2 fists', reason: 'makes Tally hit harder'},
        {with: 'archivist', short: 'double hit: takes less', reason: 'makes Archivist take less from blows'}],
      hits: () => 1,
    },
    // create -> B fires when created (maker: hits on the hero)
    proctor: {
      name: 'Proctor',
      text: 'Hits the hero for 1 each time a monster is put onto a tile touching Proctor.',
      note: 'Makes hits on the hero from new monsters. Kill it when the board refills fast.',
      interacts: [
        {with: 'tally', short: 'extra hit: +1 fist', reason: 'makes Tally hit harder'},
        {with: 'archivist', short: 'extra hit: takes less', reason: 'makes Archivist take less from blows'}],
      made: (c, o, at) => { if (near(o).includes(at)) E.strike(c, o, 1); },
    },
    // damage -> B counts nexus_damaged (user: hits on the hero)
    tally: {
      name: 'Tally',
      text: 'Gains 1 fist each time any monster hits the hero.',
      note: 'Grows from hits on the hero. Kill it before a long fight.',
      interacts: [{with: 'echo', short: 'big fists to copy', reason: 'makes Echo hit harder'}],
      anyHit: (c, j, i, lost) => { if (lost > 0) T(j).sb++; },
    },
    // damage -> B counts nexus_damaged (user: hits on the hero)
    archivist: {
      name: 'Archivist',
      text: 'Takes 1 less from each blow for each time a monster hit the hero while it stood, up to 2 less; a blow takes at least 1.',
      note: 'Grows tough from hits on the hero. Kill it before the hits pile up.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (lost > 0) T(j).n = Math.min(2, (T(j).n || 0) + 1); },
      take: (at, d, src, t) => Math.max(1, d - (t.n || 0)),
    },
  };
};
