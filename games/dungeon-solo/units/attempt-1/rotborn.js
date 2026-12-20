'use strict';
// Rotborn and Devourers: those who live from the dead and feed their own to the furnace. Every kill has a price: death feeds the others and the dead return where the hero just stood.
// Soup: games/dungeon-solo/units/rotborn-soup.md. The family of death and coming back (family rules 11 and 16).
const FAMILY = ['ghoul', 'riser', 'stoker', 'bloater', 'gorger', 'sacrificer', 'husk', 'feaster', 'tollman', 'ossuary'];
module.exports = h => {
  const {near, mon, T, E} = h;
  const isFam = k => FAMILY.includes(k);
  return {
    // kill -> counts dies
    ghoul: {
      name: 'Ghoul',
      text: 'Gains 1 fist each time any monster dies while it stands.',
      note: 'Stoker and Sacrificer kill monsters themselves, and Riser makes the same one die twice, so each feeds Ghoul. Kill it first.',
      interacts: [
        {with: 'stoker', short: 'a kill: +1 fist', reason: 'Stoker\'s kills make Ghoul hit harder'},
        {with: 'riser', short: 'dies twice: +2 fists', reason: 'a risen monster dies again, so Ghoul hits harder'}],
      any: (c, o, at) => { if (o !== at) T(o).sb++; },
    },
    // revive -> fires when turn_end
    riser: {
      name: 'Riser',
      text: 'When the hero kills another Rotborn, it comes back once, with full hearts, onto the tile he just left.',
      note: 'Each return dies again, feeding Ghoul, Feaster and Ossuary, and costs the hero at Tollman. Kill it before the others.',
      interacts: [
        {with: 'ghoul', short: 'dies twice: Ghoul +1', reason: 'a risen monster dies again, so Ghoul hits harder'},
        {with: 'tollman', short: 'dies twice: pay twice', reason: 'a risen monster dies again, so Tollman makes the hero pay again'}],
      any: (c, o, at, t, by) => {
        if (by !== 'hero' || !isFam(t.kind) || t.kind === 'riser' || t.risen || !c.emptied.length) return;
        const back = E.put(c, c.emptied[0], t.kind); if (back) back.risen = 1;
      },
    },
    // sacrifice -> counts dies of unit
    stoker: {
      name: 'Stoker',
      text: 'Each time passes, Stoker kills a monster touching it that has 1 heart, and gains 2 fists.',
      note: 'Each kill feeds Ghoul and Feaster. Leave nothing at 1 heart beside it.',
      interacts: [
        {with: 'ghoul', short: 'a kill: Ghoul +1', reason: 'its kills make Ghoul hit harder'},
        {with: 'feaster', short: 'a kill: Feaster gains hearts', reason: 'its kills beside Feaster make Feaster gain hearts'},
        {with: 'tollman', short: 'its kills cost the hero', reason: 'its kills beside Tollman make the hero pay'}],
      tick: (c, i) => { const v = near(i).find(j => mon(j) && T(j).life === 1); if (v !== undefined) { E.kill(c, v, 'other'); T(i).sb += 2; } },
    },
    // kill -> fires when activated
    bloater: {
      name: 'Bloater',
      text: 'When Bloater dies, the hero takes 1 for each monster touching it.',
      note: 'Its death feeds Ghoul and Feaster too. Kill it when it stands alone.',
      interacts: [
        {with: 'ghoul', short: 'its death: Ghoul +1', reason: 'its death makes Ghoul hit harder'},
        {with: 'feaster', short: 'its death: Feaster gains hearts', reason: 'its death beside Feaster makes Feaster gain hearts'}],
      die: (c, at) => { E.direct(near(at).filter(mon).length); },
    },
    // give_keyword -> counts dies of unit
    gorger: {
      name: 'Gorger',
      text: 'When a Rotborn dies, each monster touching it gains 1 fist.',
      note: 'Riser and Stoker make more Rotborn die. Kill it before killing near it.',
      interacts: [
        {with: 'riser', short: 'dies twice: feeds twice', reason: 'a risen Rotborn dies again, so its neighbours gain fists twice'},
        {with: 'stoker', short: 'a kill: neighbours +1', reason: 'Stoker\'s kills make their neighbours hit harder'}],
      any: (c, o, at, t) => { if (isFam(t.kind)) for (const j of near(at)) if (mon(j)) T(j).sb++; },
    },
    // sacrifice -> counts moves
    sacrificer: {
      name: 'Sacrificer',
      text: 'Every 4th time passes, Sacrificer kills the monster touching it with the fewest hearts, and the hero takes that monster\'s fists.',
      note: 'Each kill feeds Ghoul and Feaster; Gorger makes the victims hit harder first. Kill it early.',
      interacts: [
        {with: 'ghoul', short: 'a kill: Ghoul +1', reason: 'its kills make Ghoul hit harder'},
        {with: 'gorger', short: 'grown victim: more damage', reason: 'Gorger grows its neighbours, so the hero takes more when one is given up'}],
      tick: (c, i) => {
        if (T(i).age % 4 !== 0) return;
        let low = Infinity, v = -1;
        for (const j of near(i)) if (mon(j) && T(j).life < low) { low = T(j).life; v = j; }
        if (v >= 0) { const n = E.strengthOf(v); E.kill(c, v, 'other'); E.direct(n); }
      },
    },
    // give_keyword -> counts dies of unit
    husk: {
      name: 'Husk',
      text: 'Takes only 1 from each of the hero\'s fist hits until a monster touching it has died.',
      note: 'Kill a neighbour first; Stoker or Sacrificer beside it may do it for you.',
      interacts: [
        {with: 'stoker', short: 'a kill beside it opens it', reason: 'Stoker killing a neighbour lets the hero hit Husk at full strength'},
        {with: 'sacrificer', short: 'a kill beside it opens it', reason: 'Sacrificer killing a neighbour lets the hero hit Husk at full strength'}],
      any: (c, o, at) => { if (near(o).includes(at)) T(o).open = 1; },
      take: (at, d, src, t) => (src === 'fist' && !t.open ? Math.min(1, d) : d),
    },
    // stat_change -> counts created of unit
    feaster: {
      name: 'Feaster',
      text: 'When a monster touching Feaster dies, Feaster gains as many hearts as that monster had at most.',
      note: 'Stoker, Sacrificer and Bloater die or kill beside it. Kill it before its neighbours.',
      interacts: [
        {with: 'stoker', short: 'a kill: +hearts', reason: 'Stoker\'s kills beside Feaster make it harder to kill'},
        {with: 'sacrificer', short: 'a kill: +hearts', reason: 'Sacrificer\'s kills beside Feaster make it harder to kill'}],
      any: (c, o, at, t) => { if (near(o).includes(at)) { T(o).mx += t.mx; T(o).life += t.mx; } },
    },
    // kill -> fires when turn_end
    tollman: {
      name: 'Tollman',
      text: 'Each time a monster touching Tollman dies, the hero takes 1.',
      note: 'Riser makes the dead die twice; Stoker and Sacrificer kill on their own. Kill it first.',
      interacts: [
        {with: 'riser', short: 'dies twice: pay twice', reason: 'a risen monster dies again, so the hero pays again'},
        {with: 'stoker', short: 'its kills cost the hero', reason: 'Stoker\'s kills make the hero pay'}],
      any: (c, o, at) => { if (near(o).includes(at)) E.direct(1); },
    },
    // stat_change -> counts moves of anything
    ossuary: {
      name: 'Ossuary',
      text: 'Has 1 more heart for every 2 monsters killed this level.',
      note: 'Every death the others cause makes it tougher. Kill it early, or with a tool.',
      interacts: [
        {with: 'stoker', short: 'kills: +hearts', reason: 'Stoker\'s kills add to the level\'s kills, so Ossuary has more hearts'},
        {with: 'riser', short: 'dies twice: +hearts', reason: 'a risen monster dies twice, so Ossuary has more hearts'}],
      any: (c, o, at) => { const t = T(o), want = Math.floor(E.S().kills / 2), have = t.mx - (t.base ?? (t.base = t.mx)); if (want > have) { t.mx += want - have; t.life += want - have; } },
    },
  };
};
