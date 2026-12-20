'use strict';
// Thieves: spies who disrupt. You cannot trust your tools: things you rely on go quiet after every hit you take.
// Soup: games/dungeon-solo/units/thieves-soup.md; each unit names its group (A does -> B reacts).
// Currency (no unit names another unit): hits on the hero: made by Cutthroat, Fence and Backstab; grown from by Hush, Gag, Jammer, Ringleader, Ghost, Informant and Snoop.
const TOOLS = ['keg', 'fire', 'bolt', 'knife', 'dynamite'];
module.exports = h => {
  const {S, near, mon, T, ab, E} = h;
  const FAMILY = () => E.config().pool;
  const hitNow = (c, j, i, lost) => lost > 0;
  return {
    // play_card -> B fires when played (maker)
    cutthroat: {
      name: 'Cutthroat',
      text: 'When the hero steps onto a keg, fireball, lightning, knife or dynamite touching Cutthroat, it hits him for 1.',
      note: 'Makes hits when you take tools beside it. Kill it before using what lies next to it.',
      interacts: [
        {with: 'hush', short: 'hit: passive quiet', reason: 'makes Hush silence the hero\'s passive item'},
        {with: 'jammer', short: 'hit: tools turn', reason: 'makes Jammer turn tools against the hero'}],
      near: (c, k, to) => { const t = S().tiles[to]; if (t && TOOLS.includes(t.kind)) E.strike(c, k, 1); },
    },
    // kill -> B fires when played (maker)
    fence: {
      name: 'Fence',
      text: 'When the hero picks up gold or rests anywhere, Fence hits him for 1.',
      note: 'Makes hits when you take gold or rest. Kill it before you need them.',
      interacts: [
        {with: 'gag', short: 'hit: active quiet', reason: 'makes Gag silence the hero\'s active item'},
        {with: 'ghost', short: 'hit: cannot be hit', reason: 'makes Ghost untouchable for a while'}],
      step: (c, k, to) => { const t = S().tiles[to]; if (t && (t.kind === 'gold' || t.kind === 'rest')) E.strike(c, k, 1); },
    },
    // give_keyword -> B fires when activated (maker)
    backstab: {
      name: 'Backstab',
      text: 'When the hero steps away from a tile touching Backstab, it hits him for 1.',
      note: 'Makes hits when you walk away from it. Kill it rather than pass it.',
      interacts: [
        {with: 'informant', short: 'hit: weaker fists', reason: 'makes Informant lower the hero\'s fists'},
        {with: 'ringleader', short: 'hit: Thieves grow', reason: 'makes Ringleader strengthen the Thieves around the hero'},
        {with: 'snoop', short: 'hit: healing weaker', reason: 'makes Snoop weaken healing'}],
      leave: (c, p) => E.strike(c, p, 1),
    },
    // remove_keyword -> B fires when played (user)
    hush: {
      name: 'Hush',
      text: 'Each time a monster hits the hero, his passive item is off until time passes 4 times.',
      note: 'Grows from hits. Kill it when you lean on your passive item.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (hitNow(c, j, i, lost)) S().muteP = Math.max(S().muteP || 0, 4); },
    },
    // give_ability -> B fires when played (user)
    gag: {
      name: 'Gag',
      text: 'Each time a monster hits the hero, his active item is off until time passes 4 times.',
      note: 'Grows from hits. Kill it before you need your button.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (hitNow(c, j, i, lost)) S().muteA = Math.max(S().muteA || 0, 4); },
    },
    // copy -> B fires when activated (user)
    jammer: {
      name: 'Jammer',
      text: 'After each hit on the hero, until time passes 4 times, a keg, fireball, lightning, knife or dynamite touching Jammer hurts him instead.',
      note: 'Grows from hits. Kill it before using the tools beside it.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (hitNow(c, j, i, lost)) T(j).w = S().clock + 4; },
      jam: (o, at) => S().clock < (T(o).w || 0),
    },
    // summon -> B counts created of unit (user)
    ringleader: {
      name: 'Ringleader',
      text: 'Each time a monster hits the hero, each Thief touching him gains 1 fist.',
      note: 'Grows the gang around you from hits. Kill it before a long fight.',
      interacts: [],
      anyHit: (c, j, i, lost) => {
        if (!hitNow(c, j, i, lost)) return;
        near(S().hero).filter(k => mon(k) && FAMILY().includes(ab(k))).forEach(k => { T(k).sb++; });
      },
    },
    // give_keyword -> B fires when damaged (user)
    ghost: {
      name: 'Ghost',
      text: 'After each hit on the hero, Ghost takes no damage until time passes 3 times.',
      note: 'Grows untouchable from hits. Hit it when you have not been hit.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (hitNow(c, j, i, lost)) T(j).w = S().clock + 3; },
      take: (at, d, src, t) => S().clock < (t.w || 0) ? 0 : d,
    },
    // create -> B fires when activated (user)
    informant: {
      name: 'Informant',
      text: 'After each hit on the hero, he has 1 fist less until time passes 4 times, but at least 1.',
      note: 'Grows from hits. Kill it before a hard fight.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (hitNow(c, j, i, lost)) T(j).w = S().clock + 4; },
      fists: (f, j) => S().clock < (T(j).w || 0) ? Math.max(1, f - 1) : f,
    },
    // obliterate -> B fires when leaves_play (user)
    snoop: {
      name: 'Snoop',
      text: 'After each hit on the hero, until time passes 4 times, potions and food heal him 2 less.',
      note: 'Grows from hits. Kill it before you heal.',
      interacts: [],
      anyHit: (c, j, i, lost) => { if (hitNow(c, j, i, lost)) T(j).w = S().clock + 4; },
      supply: (o, at, stat, n) => stat === 'life' && S().clock < (T(o).w || 0) ? Math.max(0, n - 2) : n,
    },
  };
};
