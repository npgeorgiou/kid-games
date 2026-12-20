'use strict';
// Plays the page's own engine and the lab engine side by side, on the same boards and the same random actions, with plain monsters only; any difference in the state is a miscoded rule.
// Usage: node pagediff.js [games per hero]
const fs = require('fs'), vm = require('vm'), path = require('path');
const E = require('./engine.js');
const PAGE = fs.readFileSync(path.join(__dirname, '..', '..', 'dungeon-solo.html'), 'utf8');
const code = PAGE.slice(PAGE.indexOf('// SECTION: NUMBERS'), PAGE.indexOf('// SECTION: PICTURES'));
const body = {life: 4, str: 2}, cfg = {pool: ['plain'], bodies: {}, body, vanilla: false};
function pageEngine() {
  const ctx = vm.createContext({Path2D: class {}, URLSearchParams});
  return vm.runInContext('const params = new URLSearchParams("");' + code + `;
    MONSTERS.splice(0, MONSTERS.length, 'plain'); KINDS.plain = {life: ${body.life}, str: ${body.str}};
    ({start, step, press, fire, seed: a => { random = seeded(a); }, S: () => S})`, ctx);
}
const snap = S => JSON.stringify([S.hero, S.life, S.armor, S.gold, S.kills, S.state, S.used, S.armed, S.aim, S.rampage, S.swapFrom, !!S.sneak, S.tiles.map(t => t && [t.kind, t.kind === 'plain' || t.kind === 'boss' ? t.life : null, t.dir === -1 ? undefined : t.dir])]);
const heroes = Object.keys(E.HEROES), games = +process.argv[2] || 30; let bad = 0, moves = 0;
for (const who of heroes) for (let g = 1; g <= games; g++) {
  const P = pageEngine(); P.seed(g); P.start(who);
  E.start(who, g, cfg);
  const pick = E.seeded(g * 31 + 5);
  for (let n = 0; n < 400 && E.state().state === 'play'; n++) {
    const opts = E.options(); if (!opts.length) break;
    const o = opts[pick() * opts.length | 0]; moves++;
    if (o.arm || o.press) P.press();
    if (o.fire !== undefined) { if (!P.S().aim) P.press(); for (const t of [].concat(o.fire)) P.fire(t); }
    if (o.to !== undefined) P.step(o.to);
    E.move(o);
    const a = snap(P.S()), b = snap(E.state());
    if (a !== b) { console.log('DIFF', who, 'game', g, 'move', n, JSON.stringify(o), '\n page', a, '\n lab ', b); bad++; break; }
  }
}
console.log(moves, 'moves compared,', bad, 'differences');
process.exit(bad ? 1 : 0);
