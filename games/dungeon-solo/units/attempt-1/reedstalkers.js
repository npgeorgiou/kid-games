'use strict';
// Reedstalkers: hunters who weaken before they strike. A slow bleed: every step taken while they stand costs something, so the hero is always in a hurry to clear them.
// Soup: games/dungeon-solo/units/reedstalkers-soup.md. What they take from the hero's numbers they take as an aura, only while they stand (family rule 8).
const FAMILY = ['thornreed', 'rustreed', 'bleeder', 'stalker', 'hamstring', 'waylayer', 'marsh', 'harrier', 'drainer', 'snare'];
module.exports = h => {
  const {near, mon, T, touchesHero, E} = h;
  const S = () => E.S(), start = () => E.HEROES[S().who].start;
  return {
    // remove_keyword -> fires when played
    thornreed: {
      name: 'Thornreed',
      text: 'While Stalker is on the board and the hero touches Thornreed, his fists are 1 lower.',
      note: 'It works for Stalker: lower fists make Stalker hit harder. Kill Stalker and it does nothing.',
      interacts: [
        {with: 'stalker', short: '1 fist lower: Stalker +3', reason: 'lowers the hero\'s fists, so Stalker hits harder'}],
      fists: (f, j) => (touchesHero(j) && E.monsters().some(k => T(k).kind === 'stalker') ? f - 1 : f),
    },
    // damage -> counts given_keyword of unit
    rustreed: {
      name: 'Rustreed',
      text: 'While Rustreed stands, 1 of the hero\'s armor does not stop hits.',
      note: 'Ambusher\'s and Bleeder\'s hits reach his hearts sooner. Kill it before a long fight.',
      interacts: [
        {with: 'waylayer', short: 'hits pass armor', reason: 'makes Ambusher\'s hits take hearts sooner'},
        {with: 'bleeder', short: 'while it stands: bleeds', reason: 'while Rustreed stands, Bleeder\'s hit starts the bleeding'}],
      armorOff: () => 1,
    },
    // damage -> counts damaged of unit
    bleeder: {
      name: 'Bleeder',
      text: 'While Rustreed or Drainer is on the board, Bleeder\'s hit makes the hero take 1 each time passes for the next 3 times.',
      note: 'It bleeds the hero only while Rustreed or Drainer stands; Snare makes the bleeding hurt at once. Kill those first and it is ordinary.',
      interacts: [
        {with: 'snare', short: 'time passes faster', reason: 'Snare makes time pass three times, so the bleeding hurts at once'}],
      hit: () => { if (E.monsters().some(k => ['rustreed', 'drainer'].includes(T(k).kind))) S().dot = Math.max(S().dot, 3); },
    },
    // damage -> fires when activated
    stalker: {
      name: 'Stalker',
      text: 'Hits 3 harder for each fist the hero has below his own.',
      note: 'Thornreed and Hamstring lower his fists, so they make Stalker hit harder. Kill them first, or Stalker.',
      interacts: [
        {with: 'thornreed', short: 'lower fists: +3', reason: 'Thornreed lowers the hero\'s fists, so Stalker hits harder'},
        {with: 'hamstring', short: 'lower fists: +3', reason: 'Hamstring lowers the hero\'s fists, so Stalker hits harder'}],
      str: (i, s) => s + 3 * Math.max(0, start().str - E.fists()),
    },
    // increase_effect -> fires when played
    hamstring: {
      name: 'Hamstring',
      text: 'When the hero steps onto a tile touching Hamstring, his fists are 1 lower for the next 3 times time passes.',
      note: 'Lower fists make Stalker hit harder. Do not walk past it.',
      interacts: [
        {with: 'stalker', short: '1 fist lower: Stalker +3', reason: 'lowers the hero\'s fists, so Stalker hits harder'},
        {with: 'waylayer', short: 'fists lowered: Ambusher strikes', reason: 'lowers the hero\'s fists, so Ambusher hits him'}],
      near: () => { S().chill = Math.max(S().chill, 3); },
    },
    // move -> fires when attacks
    waylayer: {
      name: 'Ambusher',
      text: 'When the hero, with his fists lowered, steps onto a tile touching Ambusher without fighting, Ambusher hits him for its fists.',
      note: 'Thornreed and Hamstring lower his fists, which wakes it; Rustreed lets the hit reach his hearts.',
      interacts: [
        {with: 'rustreed', short: 'hit passes armor', reason: 'Rustreed lets Ambusher\'s hit reach his hearts'},
        {with: 'hamstring', short: 'fists lowered: it strikes', reason: 'Hamstring lowers the hero\'s fists, so Ambusher hits him'}],
      near: (c, k, to) => { if (!mon(to) && E.fists() < start().str) E.strike(c, k, E.strengthOf(k)); },
    },
    // discard -> fires when played
    marsh: {
      name: 'Marsh',
      text: 'Armor and cloak tiles touching Marsh give no armor.',
      note: 'His armor stays low, and Harrier hits harder while it stands. Take armor far from it.',
      interacts: [
        {with: 'harrier', short: 'Harrier +2', reason: 'while it stands, Harrier hits harder'}],
      supply: (o, at, stat, n) => (stat === 'armor' && near(o).includes(at) ? 0 : n),
    },
    // excess_damage -> counts damaged of unit
    harrier: {
      name: 'Harrier',
      text: 'Hits 2 harder for each Drainer and Marsh on the board.',
      note: 'Drainer and Marsh make it hit harder while they stand. Kill them first, or Harrier.',
      interacts: [
        {with: 'drainer', short: 'each Drainer: +2', reason: 'each Drainer on the board makes Harrier hit harder'},
        {with: 'marsh', short: 'each Marsh: +2', reason: 'each Marsh on the board makes Harrier hit harder'}],
      str: (i, s) => s + 2 * E.monsters().filter(k => ['drainer', 'marsh'].includes(T(k).kind)).length,
    },
    // give_keyword -> fires when turn_end
    drainer: {
      name: 'Drainer',
      text: 'Each time passes while Drainer touches the hero, he loses 1 armor.',
      note: 'Harrier hits harder while it stands; Snare makes time pass faster beside it. Step away or kill it.',
      interacts: [
        {with: 'harrier', short: 'Harrier +2', reason: 'while it stands, Harrier hits harder'},
        {with: 'snare', short: 'time passes faster', reason: 'Snare makes time pass three times, so Drainer takes armor three times'}],
      tick: (c, i) => { if (touchesHero(i)) S().armor = Math.max(0, S().armor - 1); },
    },
    // shuffle_into_deck -> fires when shuffled
    snare: {
      name: 'Snare',
      text: 'A step onto a tile touching Snare counts as time passing three times.',
      note: 'Drainer and Bleeder work each time passes, so Snare makes them work three times. Kill it or step around it.',
      interacts: [
        {with: 'drainer', short: 'time three times: armor three times', reason: 'makes Drainer take armor three times'},
        {with: 'bleeder', short: 'time three times: bleeds at once', reason: 'makes Bleeder\'s bleeding hurt all at once'}],
      ticks: 2,
    },
  };
};
