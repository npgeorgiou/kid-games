'use strict';
// The smart player: it learns from its own games what a board is worth to the hero, against one family.
// 1. A board is a list of numbers (features): his fists and armor, uses, kills, what stands beside him, what each damage tile would hit now, the food and armor in reach, each unit of the family.
// 2. Its worth is a weighted sum of them, with other weights before the boss, close to him, and while he stands; fitted by ridge regression to how the games ended (Monte Carlo value fitting, as in Sutton and Barto, on the boards right after a move).
// 3. A move is chosen by looking 2 moves ahead with that worth. New tiles and the monsters' random picks are unknown to it, as to a person.
const E = require('./engine.js');
const {features, phase, score, worth, size, PHASES, SUP} = require('./worth.js');
const look = () => { const s = E.snap(); s.sim = s.secret = true; E.set(s); return s; };
const all = () => { E.state().idle = 0; let o = E.options(); if (E.state().rampage) o.push({press: true}); if (E.state().who === 'arcanists') o = o.filter(m => m.fire === undefined || E.state().tiles[m.fire].kind !== 'shrine'); return o; };   // a shrine tapped with the active only gives the use back
function outlook(brain, pool, o, depth) {
  const was = E.state(); look(); E.move(o); let v = worth(brain, pool);
  if (depth > 1 && E.state().state === 'play') { let best = -Infinity; for (const t of all()) best = Math.max(best, outlook(brain, pool, t, depth - 1)); if (best > -Infinity) v = 0.3 * v + 0.7 * best; }
  E.set(was); return v;
}
function choose(brain, pool, depth = 2) {
  let best = null; for (const o of all()) { const v = outlook(brain, pool, o, depth); if (!best || v > best.v) best = {o, v}; } return best && best.o;
}
// one game; brain null: the plain player's choices (the first lessons). learn(phase, features): told of each board right after a move
function game(who, seed, cfg, brain, {depth = 2, wander = 0, learn} = {}) {
  E.setJudge(brain && (() => worth(brain, cfg.pool)));   // a monster that chooses knows what he knows
  E.start(who, seed, cfg); const dice = E.seeded(seed + 99); let met = null;   // met: what he had when the boss came
  for (let n = 0; n < 400 && E.state().state === 'play'; n++) {
    let o; if (wander && dice() < wander) { const a = all(); o = a[dice() * a.length | 0]; } else o = brain ? choose(brain, cfg.pool, depth) : (all(), E.pick(2)); if (!o) break;
    if (learn) { const was = E.state(); look(); E.move(o); const s = E.state(); if (s.state === 'play') learn(phase(s), features(s, cfg.pool)); E.set(was); }
    E.move(o); const b = E.state(); if (!met && b.bossCame) met = {health: b.life + b.armor, blasts: b.tiles.filter(t => t && t.kind in E.BLASTS).length, food: b.tiles.filter(t => t && t.kind in SUP).length};
  }
  const s = E.state(); return {won: s.state === 'won', boss: s.bossCame, endless: s.state === 'play', kills: s.kills, score: score(s), met};
}
const mean = brains => brains[0].map((w, ph) => w.map((_, i) => brains.reduce((v, b) => v + b[ph][i], 0) / brains.length));   // the mean of several sets of weights
module.exports = {game, mean, size, PHASES};
