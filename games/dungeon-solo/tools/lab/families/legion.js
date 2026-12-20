'use strict';
// Legion: soldiers who are strong only in ranks. The more of them stand together, the worse each hit is, so you break the group up before it is whole.
// Soup: games/dungeon-solo/units/legion-soup.md; each unit names its group (A does -> B reacts). They reach each other through rows and columns.
// Currency (no unit names another unit): Legion monsters on the board: made by Recruiter and Vanguard; grown from by the other eight.
module.exports = h => {
  const {S, mon, T, ab, E} = h;
  const FAMILY = () => E.config().pool;
  const isLegion = j => mon(j) && FAMILY().includes(ab(j));
  const lines = i => [...new Set(E.ROWS(i).concat(E.COLS(i)))].filter(j => j !== i);
  const count = list => list.filter(isLegion).length;
  const others = () => FAMILY().filter(k => k !== 'recruiter' && k !== 'vanguard');
  return {
    // summon -> B counts played of card (maker)
    recruiter: {
      name: 'Recruiter',
      text: 'While Recruiter stands, every refill in its row or column is a Legion monster.',
      note: 'Makes Legion monsters in its lines. Kill it first.',
      interacts: [
        {with: 'spearman', short: 'more in lines: fists', reason: 'makes Spearman hit harder'},
        {with: 'banner', short: 'more Legion: fists', reason: 'makes every Legion monster hit harder through Banner'},
        {with: 'lockstep', short: 'more Legion: pincers', reason: 'makes Lockstep\'s pincers more likely'}],
      names: (i, at) => E.ROWS(i).concat(E.COLS(i)).includes(at) ? FAMILY().filter(k => k !== 'recruiter') : null,
    },
    // summon -> B counts given_keyword (maker)
    vanguard: {
      name: 'Vanguard',
      text: 'While Vanguard stands, the tile the hero leaves after a kill is refilled with a Legion monster.',
      note: 'Puts a Legion monster behind you at every kill. Kill it early.',
      interacts: [
        {with: 'signifer', short: 'Legion behind you: weaker fists', reason: 'makes Signifer lower the hero\'s fists'},
        {with: 'banner', short: 'more Legion: fists', reason: 'makes every Legion monster hit harder through Banner'},
        {with: 'centurion', short: 'more Legion in lines', reason: 'gives Centurion more monsters to strengthen'}],
      any: (c, o, at, t, by) => { if (by === 'hero') T(o).k = S().clock + 1; },
      names: (i) => T(i).k === S().clock + 1 ? others() : null,
    },
    // stat_change -> B counts created of unit
    spearman: {
      name: 'Spearman',
      text: 'Gains 1 fist for each other Legion monster in its row or column.',
      note: 'Grows with its lines. Kill it, or thin its row and column.',
      interacts: [],
      str: (i, s) => s + count(lines(i)),
    },
    // give_ability -> B fires when given_keyword
    centurion: {
      name: 'Centurion',
      text: 'Every other Legion monster in Centurion\'s row or column has 1 more fist.',
      note: 'Strengthens its lines. Kill it before fighting in its row or column.',
      interacts: [{with: 'lockstep', short: 'pincers hit harder', reason: 'makes Lockstep\'s pincers hit harder'}],
      boost: (o, i) => i !== o && isLegion(i) && lines(o).includes(i) ? 1 : 0,
    },
    // strike -> B fires when strikes
    lockstep: {
      name: 'Lockstep',
      text: 'While Lockstep stands, when the hero steps between two Legion monsters in a line, each of them hits him for 1.',
      note: 'Grows with crowds. Never step between two of them.',
      interacts: [],
      step: (c, k, to) => { for (const [a, b] of [[to - 3, to + 3], to % 3 === 1 ? [to - 1, to + 1] : [-1, -1]]) if (a >= 0 && b < 9 && isLegion(a) && isLegion(b)) { E.strike(c, a, 1); E.strike(c, b, 1); } },
    },
    // copy_keywords -> B counts given_keyword of unit
    banner: {
      name: 'Banner',
      text: 'While Banner stands, every Legion monster has 1 more fist for every 3 Legion monsters on the board.',
      note: 'Grows with the whole board. Kill it when the crowd is big.',
      interacts: [],
      boost: (o, i) => isLegion(i) ? Math.floor(count(E.monsters()) / 3) : 0,
    },
    // give_keyword -> B counts stat_changed of unit
    signifer: {
      name: 'Signifer',
      text: 'While Signifer stands, the hero has 1 fist less for each Legion monster touching his tile, but at least 1.',
      note: 'Grows with the monsters around you. Kill it, or fight from an open tile.',
      interacts: [],
      fists: (f) => Math.max(1, f - count(E.near(S().hero))),
    },
    // excess_damage -> B counts damaged of unit
    aquilifer: {
      name: 'Aquilifer',
      text: 'While Aquilifer stands, 1 armor of the hero does not count for each Legion monster in his row or column.',
      note: 'Grows with the monsters in your lines. Kill it before fighting in a crowd.',
      interacts: [],
      armorOff: () => count(lines(S().hero)),
    },
    // strike -> B counts damaged
    volley: {
      name: 'Volley',
      text: 'When the hero steps onto a tile in Volley\'s row or column, Volley hits him for 1 for each other Legion monster in that line.',
      note: 'Grows with its lines. Kill it, or keep out of its row and column.',
      interacts: [],
      step: (c, k, to) => { for (const ln of [E.ROWS(k), E.COLS(k)]) if (to !== k && ln.includes(to)) { const n = count(ln.filter(j => j !== k)); if (n) E.strike(c, k, n); } },
    },
    // stat_change -> B fires when given_keyword
    tribune: {
      name: 'Tribune',
      text: 'When the hero steps onto a tile in Tribune\'s row or column, each Legion monster in that line gains 1 fist.',
      note: 'Grows with its lines and your steps. Kill it before walking its row or column.',
      interacts: [{with: 'spearman', short: 'fists in lines', reason: 'makes Spearman hit harder'}],
      step: (c, k, to) => { for (const ln of [E.ROWS(k), E.COLS(k)]) if (to !== k && ln.includes(to)) for (const j of ln) if (isLegion(j)) T(j).sb++; },
    },
  };
};
