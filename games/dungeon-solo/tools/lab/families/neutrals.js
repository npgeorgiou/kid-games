'use strict';
// Neutral units of the owner's list: they belong to no family.
const HEALTH_ARMOR = ['heal', 'food', 'armor', 'cloak'],   // small and big healing, small and big armor
  THORN = 2, BROODLING = {life: 1, str: 1};
module.exports = h => {
  const {S, near, mon, T, ab, E} = h;
  const others = i => E.monsters().filter(j => j !== i).length;
  const grow = t => { t.sb += 1; t.life += 1; t.mx += 1; };
  return {
    swarm: {
      name: 'Swarm', body: {life: 1, str: 0},
      text: '0 fists, 1 life; +1 fist and +1 life for each other monster on the board.',
      note: 'Strong on a full board. Kill others first or catch it early.',
      interacts: [{with: 'brood', short: 'more monsters', reason: 'makes Swarm stronger'}],
      str: (i, s) => s + others(i),
      extra: i => others(i),
    },
    wrecker: {
      name: 'Wrecker',
      text: 'Each time time passes, the healing and armor tiles touching it become rest ground.',
      note: 'Spoils the good tiles beside it. Take them first or kill it.',
      interacts: [{with: 'brood', short: 'rest ground', reason: 'makes room for Brood\'s units'}],
      tick: (c, i) => near(i).forEach(j => { const t = S().tiles[j]; if (t && !t.m && HEALTH_ARMOR.includes(t.kind)) S().tiles[j] = E.tile('rest', j); }),
    },
    stoneskin: {
      name: 'Stoneskin',
      text: 'Takes no damage from tiles.',
      note: 'Only your fists hurt it.',
      interacts: [{with: 'vulture', short: 'stays', reason: 'makes Vulture\'s food last'}],
      take: (at, d, src) => src === 'tool' ? 0 : d,
    },
    spoiler: {
      name: 'Spoiler',
      text: 'Small and big healing and armor tiles give 1 less.',
      note: 'Makes your supplies weaker. Kill it before you need them.',
      interacts: [{with: 'brute', short: 'less healing', reason: 'makes Brute\'s growth outpace you'}],
      supply: (o, at, stat, n, kind) => HEALTH_ARMOR.includes(kind) ? Math.max(0, n - 1) : n,
    },
    vulture: {
      name: 'Vulture',
      text: 'Gains 1 fist each time another monster dies.',
      note: 'Grows from every death. Kill it before the others.',
      interacts: [{with: 'brood', short: 'deaths', reason: 'makes Vulture hit harder'}],
      any: (c, o) => { T(o).sb += 1; },
    },
    brood: {
      name: 'Brood',
      text: 'Each time time passes, puts a unit of 1 fist and 1 life on a rest ground tile.',
      note: 'Fills the empty ground. Kill it first.',
      interacts: [{with: 'herald', short: 'new units', reason: 'makes Herald grow'}, {with: 'swarm', short: 'more monsters', reason: 'makes Swarm stronger'}],
      tick: (c, i) => {
        const s = S(), rest = [...Array(9).keys()].filter(j => s.tiles[j] && s.tiles[j].kind === 'rest');
        if (!rest.length) return;
        const at = rest[E.rnd2() * rest.length | 0];
        s.tiles[at] = Object.assign(E.unit('broodling'), {life: BROODLING.life, mx: BROODLING.life, str: BROODLING.str}); E.made(c, at);
      },
    },
    herald: {
      name: 'Herald',
      text: 'Gains +1 fist and +1 life each time a unit appears on the board.',
      note: 'Grows with every new monster. Kill it early.',
      interacts: [{with: 'brood', short: 'grows', reason: 'makes Herald hit harder'}],
      made: (c, o) => grow(T(o)),
    },
    thorn: {
      name: 'Thorn',
      text: 'Hits the hero for 2 when he steps onto a tile touching it.',
      note: 'Hurts you when you come near. Kill it from afar or go around.',
      interacts: [{with: 'stoneskin', short: 'hits', reason: 'makes walking around Stoneskin costly'}],
      near: (c, k) => E.strike(c, k, THORN),
    },
    brute: {
      name: 'Brute',
      text: 'Gains +1 fist and +1 life each time time passes.',
      note: 'Grows every step. Kill it early.',
      interacts: [{with: 'spoiler', short: 'grows', reason: 'makes Spoiler\'s weaker supplies hurt more'}],
      tick: (c, i) => grow(T(i)),
    },
    hexer: {
      name: 'Hexer',
      text: 'While it stands, the hero\'s passive item does nothing.',
      note: 'Silences your passive. Kill it when you need it.',
      interacts: [{with: 'brute', short: 'no passive', reason: 'makes Brute harder to catch'}],
      muteP: () => true,
    },
    devourer: {
      name: 'Devourer',
      text: 'Each time time passes, it eats the touching unit with the most life and gains its life.',
      note: 'Grows by eating its neighbours. Kill it before it eats.',
      interacts: [{with: 'brood', short: 'eats', reason: 'makes Devourer grow on Brood\'s units'}],
      tick: (c, i) => {
        const prey = near(i).filter(j => mon(j) && S().tiles[j].kind !== 'boss'); if (!prey.length) return;
        const j = prey.reduce((a, b) => S().tiles[b].life > S().tiles[a].life ? b : a), n = S().tiles[j].life;
        E.kill(c, j, 'other'); if (mon(i)) { T(i).life += n; T(i).mx += n; }
      },
    },
    spite: {
      name: 'Spite',
      text: 'Gains 2 life each time it is hit and lives.',
      note: 'Grows from every hit that does not kill it. Kill it in one go.',
      interacts: [{with: 'thorn', short: 'hard to finish', reason: 'makes the hero stay near Thorn longer'}],
      struck: at => { T(at).life += 2; T(at).mx += 2; },
    },
  };
};
