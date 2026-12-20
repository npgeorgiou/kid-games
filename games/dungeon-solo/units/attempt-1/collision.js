'use strict';
// Collision: brawlers who use the edges of the grid. The shape of the board is the enemy: where the hero steps decides what hits him, so every step is chosen for where he lands.
// Soup: games/dungeon-solo/units/collision-soup.md. They read the hero's place (corner, edge, middle) and their own rows and columns.
const FAMILY = ['rail', 'cornerpin', 'clamp', 'hub', 'ram', 'bumper', 'ricochet', 'wedge', 'brace', 'shutter'];
const BODY = {life: 4, str: 2}   // brawlers: they live through one blow;
module.exports = h => {
  const {near, mon, T, touchesHero, E} = h;
  const hero = () => E.S().hero, CORNERS = [0, 2, 6, 8];
  const corner = j => CORNERS.includes(j), middle = j => j === 4, edge = j => !corner(j) && !middle(j);
  const lines = i => [...new Set(E.ROWS(i).concat(E.COLS(i)))];
  const hits = (c, i) => E.strike(c, i, E.strengthOf(i));
  const U = {
    // strike -> counts moves
    rail: {
      name: 'Rail',
      text: 'When the hero steps onto an edge tile touching Rail, Rail hits him for its fists.',
      note: 'Ram makes it hit harder when he is in its row. Kill it before walking the edges beside it.',
      interacts: [
        {with: 'ram', short: 'in Ram\'s row: harder hit', reason: 'Ram makes Rail hit harder when the hero is in Rail\'s row'}],
      step: (c, k, to) => { if (k !== to && edge(to) && near(k).includes(to)) hits(c, k); },
    },
    // cant -> counts moves
    cornerpin: {
      name: 'Pinner',
      text: 'While the hero stands in a corner, every monster\'s hit ignores his armor.',
      note: 'Clamp and Brace hit him in corners, so Pinner makes their hits go straight to his hearts. Kill it before going into a corner.',
      interacts: [
        {with: 'clamp', short: 'corner hits ignore armor', reason: 'makes Clamp\'s corner hits take hearts'},
        {with: 'brace', short: 'corner hits ignore armor', reason: 'makes Brace\'s corner hit take hearts'}],
      pierceAll: () => corner(hero()),
    },
    // move -> fires when moves_onto
    clamp: {
      name: 'Clamp',
      text: 'When the hero steps onto a corner tile, each monster touching it hits him for 1.',
      note: 'Pinner makes those hits ignore armor; Shutter hits him again when he leaves. Stay out of corners near it.',
      interacts: [
        {with: 'cornerpin', short: 'hits ignore armor', reason: 'Pinner makes Clamp\'s hits take hearts'},
        {with: 'shutter', short: 'corner in, corner out', reason: 'the corner Clamp punishes is the one Shutter punishes him for leaving'}],
      step: (c, k, to) => { if (corner(to)) for (const j of near(to)) if (mon(j)) E.strike(c, j, 1); },
    },
    // repeat -> counts moves
    hub: {
      name: 'Hub',
      text: 'Hits twice as hard while the hero stands in the middle.',
      note: 'Ram adds to its fists before they are doubled. Fight it from an edge or a corner.',
      interacts: [
        {with: 'ram', short: 'Ram\'s fist doubled', reason: 'Ram\'s extra fist is doubled too, so Hub hits harder'}],
      str: (i, s) => (middle(hero()) ? s * 2 : s),
    },
    // give_keyword -> fires when moves
    ram: {
      name: 'Ram',
      text: 'Every monster in the hero\'s row hits 1 harder.',
      note: 'Rail, Ricochet and Bumper hit for their fists, so Ram makes them hit harder. Kill it or leave its row.',
      interacts: [
        {with: 'rail', short: '+1 fist', reason: 'makes Rail hit harder'},
        {with: 'ricochet', short: '+1 fist', reason: 'makes Ricochet hit harder'},
        {with: 'hub', short: '+1 fist, doubled', reason: 'makes Hub hit harder in the middle row'}],
      boost: (o, i) => (E.ROWS(hero()).includes(i) ? 1 : 0),
    },
    // damage -> counts dies
    bumper: {
      name: 'Bumper',
      text: 'When a monster in Bumper\'s row or column dies, Bumper hits the hero for its fists if he is in Bumper\'s row or column.',
      note: 'Ram makes it hit harder. Kill it before killing anything in its lines.',
      interacts: [
        {with: 'ram', short: '+1 fist', reason: 'Ram makes Bumper hit harder'}],
      any: (c, o, at) => { if (at !== o && lines(o).includes(at) && lines(o).includes(hero())) hits(c, o); },
    },
    // damage -> fires when countdown_done
    ricochet: {
      name: 'Ricochet',
      text: 'Every 3rd time passes, Ricochet hits the hero for its fists if he is in its row or column.',
      note: 'Ram makes it hit harder. Keep out of its lines or kill it.',
      interacts: [
        {with: 'ram', short: '+1 fist', reason: 'Ram makes Ricochet hit harder'}],
      tick: (c, i) => { if (T(i).age % 3 === 0 && lines(i).includes(hero())) hits(c, i); },
    },
    // cant -> fires when damaged
    wedge: {
      name: 'Wedge',
      text: 'Takes only 1 from each of the hero\'s fist hits while he stands on an edge.',
      note: 'He must fight it from a corner or the middle, where Pinner, Clamp and Hub wait. Bring a tool.',
      interacts: [
        {with: 'cornerpin', short: 'must fight from a corner', reason: 'Wedge is hurt properly only from a corner or the middle, where Pinner takes his armor away'},
        {with: 'hub', short: 'must fight from the middle', reason: 'Wedge is hurt properly only from a corner or the middle, where Hub hits double'}],
      take: (at, d, src) => (src === 'fist' && edge(hero()) ? Math.min(1, d) : d),
    },
    // start_attack -> fires when damaged
    brace: {
      name: 'Brace',
      text: 'When the hero hits Brace from a corner and it survives, Brace hits him again.',
      note: 'Pinner makes that hit ignore armor. Fight it from an edge or the middle.',
      interacts: [
        {with: 'cornerpin', short: 'hit ignores armor', reason: 'Pinner makes Brace\'s extra hit take hearts'}],
      hitby: (c, to) => { if (corner(hero()) && T(to).life > 0) hits(c, to); },
    },
    // swap -> fires when turn_end
    shutter: {
      name: 'Shutter',
      text: 'When the hero steps out of a corner, he takes 1 for each monster touching that corner.',
      note: 'Clamp already hits him going in. Corners near it cost twice.',
      interacts: [
        {with: 'clamp', short: 'corner in, corner out', reason: 'the corner Clamp punishes going in costs again going out'}],
      left: (c, o, from) => { if (corner(from)) E.direct(near(from).filter(mon).length); },
    },
  };
  for (const u of Object.values(U)) u.body = u.body || BODY;
  return U;
};
