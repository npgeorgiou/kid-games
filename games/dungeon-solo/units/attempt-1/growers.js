'use strict';
// Growers: walls that grow. They are safe together and grow when left: split them apart or hit what stands alone, and feel punished for waiting.
// Soup: games/dungeon-solo/units/growers-soup.md. They reach each other by touching; growth is in hearts.
const FAMILY = ['moss', 'vine', 'sapling', 'strangler', 'spreader', 'rootwall', 'shoot', 'briar', 'sprout', 'graft'];
module.exports = h => {
  const {near, mon, T, E} = h;
  const isFam = k => FAMILY.includes(k);
  const grower = j => mon(j) && isFam(T(j).kind);
  const hearts = (j, n) => { T(j).mx += n; T(j).life += n; for (const o of E.monsters()) if (o !== j) E.hook(o, 'grew', o, j, n); };   // grew(o, j, n): a Grower gained hearts
  return {
    // stat_change -> counts moves of anything
    moss: {
      name: 'Moss',
      text: 'Takes 1 less from each hit for each monster touching it, but at least 1.',
      note: 'Spreader brings it neighbours. Kill its neighbours first, then Moss.',
      interacts: [
        {with: 'spreader', short: 'more neighbours: takes less', reason: 'Spreader fills the tiles around Moss, so Moss takes less from each hit'}],
      take: (at, d) => Math.max(1, d - near(at).filter(mon).length),
    },
    // stat_change -> counts summoned of unit
    vine: {
      name: 'Vine',
      text: 'Every 2nd time passes while a Grower touches Vine, Vine gains 1 heart.',
      note: 'Graft copies what it grows and Shoot starts as big as it. Split it from the others early.',
      interacts: [
        {with: 'graft', short: 'its growth: Graft grows too', reason: 'its hearts make Graft gain hearts'},
        {with: 'shoot', short: 'big hearts: Shoot copies', reason: 'its grown hearts make a new Shoot beside it start big'}],
      tick: (c, i) => { if (T(i).age % 2 === 0 && near(i).some(grower)) hearts(i, 1); },
    },
    // grow -> fires when survives_damage
    sapling: {
      name: 'Sapling',
      text: 'Takes nothing from fists while two or more monsters touch it.',
      note: 'Spreader keeps it surrounded. Kill its neighbours first, or use a tool.',
      interacts: [
        {with: 'spreader', short: 'surrounded: takes nothing', reason: 'Spreader fills the tiles around Sapling, so fists do nothing to it'}],
      take: (at, d, src) => (src === 'fist' && near(at).filter(mon).length >= 2 ? 0 : d),
    },
    // stat_set -> fires when round_end
    strangler: {
      name: 'Strangler',
      text: 'Every 2nd time passes, the hero takes 1 if Strangler and another Grower both touch him.',
      note: 'Spreader brings more Growers around him. Do not stand between them.',
      interacts: [
        {with: 'spreader', short: 'more Growers around the hero', reason: 'Spreader adds Growers beside the hero, so Strangler hurts him'}],
      tick: (c, i) => { const n = near(E.S().hero); if (T(i).age % 2 === 0 && n.includes(i) && n.filter(grower).length >= 2) E.direct(1); },
    },
    // copy_keywords -> fires when summoned (family rule 13)
    spreader: {
      name: 'Spreader',
      text: 'While Spreader stands, a refill on a tile touching two or more Growers is a Vine or a Moss.',
      note: 'It closes the gaps: Moss and Sapling get neighbours, Strangler gets Growers around the hero. Kill it first.',
      interacts: [
        {with: 'moss', short: 'neighbours: Moss takes less', reason: 'fills Moss\'s sides, so Moss takes less from each hit'},
        {with: 'sapling', short: 'neighbours: Sapling safe', reason: 'surrounds Sapling, so fists do nothing to it'},
        {with: 'strangler', short: 'Growers around the hero', reason: 'adds Growers beside the hero, so Strangler hurts him'}],
      names: (i, at) => { const k = E.config().pool.filter(x => x === 'vine' || x === 'moss'); return near(at).filter(grower).length >= 2 && k.length ? k : undefined; },
    },
    // give_ability -> fires when keyword_used (taunt, family rule 15)
    rootwall: {
      name: 'Rootwall',
      text: 'Vine, Sprout and Graft touching Rootwall take only 1 from each fist hit while Rootwall has all its hearts.',
      note: 'Hit Rootwall once to open its neighbours; Vine and Graft keep growing meanwhile.',
      interacts: [
        {with: 'vine', short: 'shields Vine while it grows', reason: 'keeps Vine to 1 lost heart per blow, so it outgrows the hero\'s hits'},
        {with: 'graft', short: 'shields Graft while it grows', reason: 'keeps Graft to 1 lost heart per blow, so it outgrows the hero\'s hits'}],
      nearTake: (o, at, d, src) => (src === 'fist' && ['vine', 'sprout', 'graft'].includes(T(at).kind) && T(o).life >= T(o).mx ? Math.min(1, d) : d),
    },
    // stat_set -> fires when summoned
    shoot: {
      name: 'Shoot',
      text: 'When Shoot is put onto the board, its hearts become those of the toughest Grower touching it, if that is more.',
      note: 'Vine and Sprout grow big hearts for it to start with. Kill the big ones before the board refills beside them.',
      interacts: [
        {with: 'vine', short: 'starts as big as Vine', reason: 'Vine\'s grown hearts make Shoot start tougher'},
        {with: 'sprout', short: 'starts as big as Sprout', reason: 'Sprout\'s grown hearts make Shoot start tougher'}],
      start: (at) => { const best = Math.max(0, ...near(at).filter(grower).map(j => T(j).mx)); if (best > T(at).mx) { T(at).life += best - T(at).mx; T(at).mx = best; } },
    },
    // kill -> fires when leaves_play
    briar: {
      name: 'Briar',
      text: 'When the hero kills a Grower touching Briar, he takes 1 for each Grower still touching the dead one\'s tile.',
      note: 'Spreader packs them close, so every kill costs more. Kill the ones on the outside first.',
      interacts: [
        {with: 'spreader', short: 'packed close: kills cost more', reason: 'Spreader packs Growers together, so each kill beside Briar costs more'}],
      any: (c, o, at, t, by) => { if (by === 'hero' && isFam(t.kind) && near(o).includes(at)) E.direct(near(at).filter(grower).length); },
    },
    // stat_set -> counts given_keyword
    sprout: {
      name: 'Sprout',
      text: 'After 6 steps on the board, Sprout gains 4 hearts and 2 fists, once.',
      note: 'Graft grows with it and Shoot starts as big. Kill it within 6 steps.',
      interacts: [
        {with: 'graft', short: 'its growth: Graft grows too', reason: 'its hearts make Graft gain hearts'},
        {with: 'shoot', short: 'big hearts: Shoot copies', reason: 'its grown hearts make a new Shoot beside it start big'}],
      tick: (c, i) => { if (T(i).age === 6) { hearts(i, 4); T(i).sb += 2; } },
    },
    // copy -> fires when stat_changed
    graft: {
      name: 'Graft',
      text: 'When a Grower touching Graft gains hearts, Graft gains the same.',
      note: 'Vine and Sprout grow beside it. Kill Graft or the growing one first.',
      interacts: [
        {with: 'vine', short: 'copies Vine\'s growth', reason: 'Vine\'s new hearts make Graft tougher'},
        {with: 'sprout', short: 'copies Sprout\'s growth', reason: 'Sprout\'s new hearts make Graft tougher'}],
      grew: (o, j, n) => { if (near(o).includes(j) && isFam(T(j).kind)) { T(o).mx += n; T(o).life += n; } },
    },
  };
};
