'use strict';
// Frostborn: huge, slow monsters that store up. A few enormous problems you cannot ignore: each is costly to fight and the board starves recovery, so choose which one to pay for.
// Soup: games/dungeon-solo/units/frostborn-soup.md. Big bodies; healing is cut while they stand.
const FAMILY = ['glacier', 'colossus', 'avalanche', 'permafrost', 'hoarfrost', 'frostbite', 'mammoth', 'hailstorm', 'snowdrift', 'frostmaw'];
const HEALS = ['heal', 'food'];
module.exports = h => {
  const {near, mon, T, E} = h;
  const S = () => E.S();
  const isFam = k => FAMILY.includes(k);
  return {
    // mana_gain -> fires when resource_gained
    glacier: {
      name: 'Glacier',
      text: 'While Glacier stands, potion and food tiles heal 1 less.',
      note: 'Hearts lost to Colossus and Avalanche come back slower. Kill it before you need to heal.',
      body: {life: 5, str: 2},
      interacts: [
        {with: 'frostbite', short: 'both cut healing', reason: 'with Frostbite\'s pause on top, the hero heals almost nothing'},
        {with: 'hailstorm', short: 'slow healing: Hailstorm bites longer', reason: 'the hero stays low longer, so Hailstorm\'s bites cost more'}],
      supply: (o, at, stat, n) => (stat === 'life' ? Math.max(0, n - 1) : n),
    },
    // cant -> fires when round_end
    colossus: {
      name: 'Colossus',
      text: 'Hits twice as hard, but after it hits the hero it has no fists until time has passed twice.',
      note: 'Its huge hit strips his armor, which wakes Hailstorm; Hoarfrost sends it to his hearts. Fight it right after it hits.',
      body: {life: 7, str: 3},
      interacts: [
        {with: 'hailstorm', short: 'strips armor: Hailstorm bites', reason: 'its hit takes the hero\'s armor, so Hailstorm hurts him'},
        {with: 'frostmaw', short: 'armor gone: Frostmaw bites', reason: 'its hit takes the hero\'s armor, so Frostmaw breaks through'}],
      hit: (c, i) => { T(i).rest = 2; },
      tick: (c, i) => { if (T(i).rest > 0) T(i).rest--; },
      str: (i, s, t) => (t.rest > 0 ? 0 : s * 2),
    },
    // play_card -> fires when turn_end
    avalanche: {
      name: 'Avalanche',
      text: 'Gains 1 fist each time passes; after it hits the hero, its fists go back to its start.',
      note: 'The longer it waits, the bigger the one hit; Hoarfrost sends that hit to his hearts and it strips armor for Hailstorm. Fight it early, or right after it hits.',
      body: {life: 5, str: 1},
      interacts: [
        {with: 'hailstorm', short: 'strips armor: Hailstorm bites', reason: 'its stored hit takes the hero\'s armor, so Hailstorm hurts him'},
        {with: 'hoarfrost', short: 'armor stops nothing', reason: 'Hoarfrost makes its stored hit take hearts'}],
      tick: (c, i) => { T(i).sb++; },
      hit: (c, i) => { T(i).sb = 0; },
    },
    // damage -> fires when targeted
    permafrost: {
      name: 'Permafrost',
      text: 'Monsters touching Permafrost take 1 less from each fist hit, but at least 1.',
      note: 'It keeps Colossus and Mammoth standing longer. Kill it first or bring tools.',
      body: {life: 5, str: 2},
      interacts: [
        {with: 'colossus', short: '1 less: Colossus lasts', reason: 'makes Colossus take more blows, so it hits again'},
        {with: 'mammoth', short: '1 less: Mammoth keeps its fists', reason: 'Mammoth loses fewer hearts, so its fists stay high'}],
      nearTake: (o, at, d, src) => (src === 'fist' ? Math.max(1, d - 1) : d),
    },
    // give_keyword -> fires when strikes_nexus
    hoarfrost: {
      name: 'Hoarfrost',
      text: 'When Hoarfrost hits the hero, his armor stops nothing until time has passed twice.',
      note: 'Colossus, Avalanche and Mammoth then hit his hearts. Kill it before fighting the big ones.',
      body: {life: 4, str: 2},
      interacts: [
        {with: 'avalanche', short: 'armor stops nothing', reason: 'makes Avalanche\'s hit take hearts'},
        {with: 'colossus', short: 'armor stops nothing', reason: 'makes Colossus\'s hit take hearts'},
        {with: 'frostmaw', short: 'always breaks through', reason: 'every hit reaches his hearts, so Frostmaw always bites'}],
      hit: () => { S().rime = 2; },
    },
    // mana_gain -> fires when activated
    frostbite: {
      name: 'Frostbite',
      text: 'When the hero uses his active item, he heals nothing until time has passed 5 times.',
      note: 'With Glacier out, the hero barely heals at all. Kill it before you use your active.',
      body: {life: 4, str: 2},
      interacts: [
        {with: 'glacier', short: 'both cut healing', reason: 'with Glacier, the hero heals almost nothing'},
        {with: 'hailstorm', short: 'no healing: Hailstorm bites longer', reason: 'the hero stays low, so Hailstorm\'s bites cost more'}],
      used: () => { S().noHeal = Math.max(S().noHeal, 5); },
    },
    // damage -> counts damaged of unit
    mammoth: {
      name: 'Mammoth',
      text: 'Its fists are its hearts.',
      note: 'Permafrost keeps its hearts up. Wound it with tools before the fight.',
      body: {life: 8, str: 0},
      interacts: [
        {with: 'permafrost', short: 'keeps its hearts', reason: 'Permafrost keeps its hearts up, so it hits harder'}],
      str: (i, s, t) => s - t.str + t.life,
    },
    // damage -> counts damaged
    hailstorm: {
      name: 'Hailstorm',
      text: 'Each time passes while the hero has no armor, he takes 1.',
      note: 'Colossus and Avalanche strip his armor; Glacier and Frostbite keep him from healing back. Kill it or keep your armor.',
      body: {life: 4, str: 2},
      interacts: [
        {with: 'colossus', short: 'armor gone: bites', reason: 'Colossus strips the armor, so Hailstorm hurts him'},
        {with: 'avalanche', short: 'armor gone: bites', reason: 'Avalanche strips the armor, so Hailstorm hurts him'}],
      tick: () => { if (S().armor === 0) E.direct(1); },
    },
    // create -> counts stat_changed of unit (family rule 13)
    snowdrift: {
      name: 'Snowdrift',
      text: 'While Snowdrift stands, a refill that would be a potion or food tile is a Frostborn.',
      note: 'He cannot heal back what Colossus and Avalanche take. Kill it early.',
      body: {life: 5, str: 2},
      interacts: [
        {with: 'hailstorm', short: 'no healing: Hailstorm bites longer', reason: 'the hero stays low, so Hailstorm\'s bites cost more'},
        {with: 'colossus', short: 'no healing after its hit', reason: 'the hearts Colossus takes do not come back'}],
      names: (i, at, t) => (HEALS.includes(t.kind) ? E.config().pool.filter(isFam) : undefined),
    },
    // excess_damage -> counts damaged
    frostmaw: {
      name: 'Frostmaw',
      text: 'When Frostmaw\'s hit gets past the hero\'s armor to his hearts, he loses 1 more heart.',
      note: 'Hoarfrost and Colossus take his armor away, so its hits always bite. Keep your armor up against it.',
      body: {life: 5, str: 3},
      interacts: [
        {with: 'hoarfrost', short: 'armor stops nothing: bites', reason: 'Hoarfrost makes Frostmaw\'s hit reach his hearts, so he loses one more'}],
      hit: (c, i, lost) => { if (lost > 0 && S().armor === 0) E.direct(1); },
    },
  };
};
