'use strict';
// Legion: soldiers who are strong only in ranks. The more of them stand together, the worse each hit, so break the group up before it is whole.
// Soup: games/dungeon-solo/units/legion-soup.md. Their kinds of effect: strength, counting the family, what is present; they reach each other by touching, rows and columns.
const FAMILY = ['spearman', 'banner', 'recruiter', 'phalanx', 'mob', 'sergeant', 'flanker', 'conscript', 'rearguard', 'pincer'];
module.exports = h => {
  const {near, mon, T, E} = h;
  const isFam = k => FAMILY.includes(k);
  const legion = j => mon(j) && isFam(T(j).kind);
  const lines = i => [...new Set(E.ROWS(i).concat(E.COLS(i)))].filter(j => j !== i);
  return {
    // stat_change -> counts created of unit
    spearman: {
      name: 'Spearman',
      text: 'Hits 1 harder for each other Legion monster in its row or column.',
      note: 'Recruiter fills its row and column with Legion. Break its lines first.',
      interacts: [
        {with: 'recruiter', short: 'more Legion in line: harder hits', reason: 'Recruiter puts Legion beside itself, in Spearman\'s lines, so Spearman hits harder'},
        {with: 'sergeant', short: 'hits twice', reason: 'Sergeant beside it makes Spearman hit twice'}],
      str: (i, s) => s + lines(i).filter(legion).length,
    },
    // give_keyword -> counts stat_changed of unit
    banner: {
      name: 'Banner',
      text: 'Spearman, Phalanx and Conscript hit 2 harder while they touch Banner.',
      note: 'Spearman, Phalanx and Conscript beside it hit much harder. Kill it before them.',
      interacts: [
        {with: 'spearman', short: '+2 fists', reason: 'makes Spearman hit harder'},
        {with: 'conscript', short: '+2 fists', reason: 'is a neighbour that makes Conscript hit 3 harder, plus 2'},
        {with: 'phalanx', short: '+2 fists', reason: 'makes Phalanx hit harder in a fight'}],
      aura: (i, o) => (['spearman', 'phalanx', 'conscript'].includes(T(i).kind) ? 2 : 0),
    },
    // summon -> counts played of card
    recruiter: {
      name: 'Recruiter',
      text: 'While Recruiter stands, every 2nd refill on a tile touching it is a Conscript or a Spearman.',
      note: 'Its Conscripts and Spearmen raise Mob, Flanker and Pincer. Kill it first.',
      interacts: [
        {with: 'spearman', short: 'more Legion in line', reason: 'puts Legion in lines, so Spearman hits harder'},
        {with: 'mob', short: 'Spearmen and Conscripts: Mob +2 each', reason: 'brings Spearmen and Conscripts, so Mob hits harder'},
        {with: 'conscript', short: 'Spearmen beside Conscript: +3', reason: 'brings Spearmen beside Conscript, so it hits harder'}],
      names: (i, at) => { if (!near(i).includes(at)) return; const t = T(i); t.k = (t.k || 0) + 1; const k = E.config().pool.filter(x => x === 'conscript' || x === 'spearman'); return t.k % 2 === 0 && k.length ? k : undefined; },
    },
    // strike -> fires when strikes
    phalanx: {
      name: 'Phalanx',
      text: 'When Spearman or Mob touching Phalanx hits the hero, Phalanx hits him too, for 1.',
      note: 'Sergeant\'s double hits on Spearman and Mob set it off twice. Kill it before fighting beside it.',
      interacts: [
        {with: 'spearman', short: 'joins Spearman\'s hit', reason: 'each Spearman hit makes Phalanx hit too'},
        {with: 'mob', short: 'joins Mob\'s hit', reason: 'each Mob hit makes Phalanx hit too'}],
      anyHit: (c, j, i, lost) => { if (j !== i && near(j).includes(i) && ['spearman', 'mob'].includes(T(i).kind) && lost > 0) E.strike(c, j, 1); },
    },
    // stat_change -> fires when given_keyword
    mob: {
      name: 'Mob',
      text: 'Hits 2 harder for each Spearman and Conscript on the board.',
      note: 'Recruiter brings Spearmen and Conscripts, so it makes Mob hit harder. Kill those first, or Mob.',
      interacts: [
        {with: 'recruiter', short: 'more Spearmen and Conscripts: +2 each', reason: 'Recruiter brings Spearmen and Conscripts, so Mob hits harder'},
        {with: 'spearman', short: 'each Spearman: +2', reason: 'each Spearman on the board makes Mob hit harder'}],
      str: (i, s) => s + 2 * E.monsters().filter(j => ['spearman', 'conscript'].includes(T(j).kind)).length,
    },
    // copy_keywords -> counts given_keyword of unit
    sergeant: {
      name: 'Sergeant',
      text: 'Spearman and Mob hit twice while they touch Sergeant.',
      note: 'Spearman and Mob already hit hard; beside it they hit twice, and Phalanx joins each hit. Kill it first.',
      interacts: [
        {with: 'spearman', short: 'Spearman hits twice', reason: 'makes Spearman\'s big hit land twice'},
        {with: 'mob', short: 'Mob hits twice', reason: 'makes Mob\'s hit land twice'}],
      hits: (o, to) => (['spearman', 'mob'].includes(T(to).kind) ? 1 : 0),
    },
    // strike -> counts damaged
    flanker: {
      name: 'Flanker',
      text: 'Hits 2 harder for each Spearman or Conscript touching the hero.',
      note: 'Recruiter brings Spearmen and Conscripts around him. Fight it where none touch you.',
      interacts: [
        {with: 'recruiter', short: 'Spearmen and Conscripts around the hero', reason: 'Recruiter brings Spearmen and Conscripts, so Flanker hits harder'},
        {with: 'spearman', short: 'Spearman beside the hero: +2', reason: 'a Spearman beside the hero makes Flanker hit harder'},
        ],
      str: (i, s) => s + 2 * near(E.S().hero).filter(j => mon(j) && ['spearman', 'conscript'].includes(T(j).kind)).length,
    },
    // stat_change -> counts created of unit
    conscript: {
      name: 'Conscript',
      text: 'Hits 3 harder for each Banner or Spearman touching it.',
      note: 'Banner and Spearman beside it make it dangerous; Recruiter brings Spearmen. Kill them and it is ordinary.',
      interacts: [
        {with: 'spearman', short: 'Spearman beside it: +3', reason: 'a Spearman beside it makes Conscript hit harder'},
        {with: 'banner', short: '+1 fist', reason: 'Banner beside it makes it hit 2 harder, plus 1'}],
      str: (i, s) => s + 3 * near(i).filter(j => mon(j) && ['banner', 'spearman'].includes(T(j).kind)).length,
    },
    // strike -> fires when survives_damage
    rearguard: {
      name: 'Rearguard',
      text: 'When the hero hits a Spearman or Mob in Rearguard\'s row or column and it survives, he takes 2.',
      note: 'Spearman and Mob in its lines cost 2 to chip. Kill it first, or kill them in one blow.',
      interacts: [
        {with: 'mob', short: 'guards Mob', reason: 'hitting Mob in its lines costs the hero 2'},
        {with: 'spearman', short: 'guards Spearman\'s line', reason: 'hitting Spearman in its lines costs the hero 2'}],
      step: (c, k, to) => { T(k).aim = mon(to) && ['spearman', 'mob'].includes(T(to).kind) && lines(k).includes(to) ? to : -1; },
      tick: (c, i) => { const a = T(i).aim; if (a >= 0 && a !== undefined && mon(a) && T(a).life > 0 && T(a).life < T(a).mx) E.direct(2); T(i).aim = -1; },
    },
    // kill -> counts dies
    pincer: {
      name: 'Pincer',
      text: 'When the hero steps onto a tile with Pincer on one side and a Spearman or Conscript on the opposite side, he takes 3.',
      note: 'A Spearman or Conscript opposite it closes the trap. Watch both sides before you step.',
      interacts: [
        {with: 'recruiter', short: 'fills the opposite side', reason: 'Recruiter brings Spearmen and Conscripts, so the trap closes more often'},
        {with: 'spearman', short: 'Spearman closes the trap', reason: 'a Spearman opposite Pincer makes the step cost 3'}],
      near: (c, k, to) => { const opp = 2 * to - k; if (opp >= 0 && opp < 9 && near(to).includes(opp) && mon(opp) && ['spearman', 'conscript'].includes(T(opp).kind)) E.direct(3); },
    },
  };
};
