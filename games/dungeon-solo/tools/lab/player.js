'use strict';
// The smart player: it learns from its own games what a board is worth to the hero, against one family.
// 1. A board is a list of numbers (features): his fists and armor, uses, kills, what stands beside him, what each damage tile would hit now, the food and armor in reach, each unit of the family.
// 2. Its worth is a weighted sum of them, with other weights before the boss, close to him, and while he stands; fitted by ridge regression to how the games ended (Monte Carlo value fitting, as in Sutton and Barto, on the boards right after a move).
// 3. A move is chosen by looking 2 moves ahead with that worth. New tiles and the monsters' random picks are unknown to it, as to a person.
const E = require('./engine.js');
const {dot, features, phase, score, worth, size, PHASES, SUP} = require('./worth.js');
const look = () => { const s = E.snap(); s.sim = s.secret = true; E.set(s); return s; };
const all = () => { E.state().idle = 0; const o = E.options(); if (E.state().rampage) o.push({press: true}); return o; };
function outlook(brain, pool, o, depth) {
  const was = E.state(); look(); E.move(o); let v = worth(brain, pool);
  if (depth > 1 && E.state().state === 'play') { let best = -Infinity; for (const t of all()) best = Math.max(best, outlook(brain, pool, t, depth - 1)); if (best > -Infinity) v = 0.3 * v + 0.7 * best; }
  E.set(was); return v;
}
function choose(brain, pool, depth = 2) {
  let best = null; for (const o of all()) { const v = outlook(brain, pool, o, depth); if (!best || v > best.v) best = {o, v}; } return best && best.o;
}
// Rollouts (Tesauro and Galperin 1996): the few best moves by the look ahead are each played on `tries` times for `far` moves with real new tiles, and the best average counts
let dealt = 1; const CLEAR = +(process.env.CLEAR || 0.04);
function tryouts(brain, pool, {tries, far, few}) {
  const list = all().map(o => ({o, v: outlook(brain, pool, o, 3), sum: 0})).sort((a, b) => b.v - a.v).slice(0, few); if (list.length < 2) return list[0] && list[0].o;
  if (list[0].v - list[1].v > CLEAR) return list[0].o; while (list[list.length - 1].v < list[0].v - CLEAR) list.pop();   // a move clearly better by the look ahead needs no try-out
  for (let n = 0; n < tries; n++) { const seed = 7e8 + dealt++ * 17; for (const m of list) m.sum += E.tryOut(seed, () => { E.move(m.o); for (let k = 0; k < far && E.state().state === 'play'; k++) { const o = choose(brain, pool, 1); if (!o) break; E.move(o); } return worth(brain, pool); }); }
  return list.reduce((a, b) => b.sum > a.sum ? b : a).o;
}
// one game; brain null: the plain player's choices (the first lessons). learn(phase, features): told of each board right after a move
function game(who, seed, cfg, brain, {depth = 2, wander = 0, learn, roll} = {}) {
  const known = cfg.known || cfg.pool;   // the units it has a feeling for
  E.setJudge(brain && (() => worth(brain, known)));   // a monster that chooses knows what he knows
  E.start(who, seed, cfg); const dice = E.seeded(seed + 99); let met = null;   // met: what he had when the boss came
  for (let n = 0; n < 400 && E.state().state === 'play'; n++) {
    let o; if (wander && dice() < wander) { const a = all(); o = a[dice() * a.length | 0]; } else o = roll ? tryouts(brain, known, roll) : brain ? choose(brain, known, depth) : (all(), E.pick(2)); if (!o) break;
    if (learn) { const was = E.state(); look(); E.move(o); const s = E.state(); if (s.state === 'play') learn(phase(s), features(s, known)); E.set(was); }
    E.move(o); const b = E.state(); if (!met && b.bossCame) met = {health: b.life + b.armor, blasts: b.tiles.filter(t => t && E.blastOf(t.kind)).length, food: b.tiles.filter(t => t && t.kind in SUP && E.supplied(t.kind)).length};
  }
  const s = E.state(); return {won: s.state === 'won', boss: s.bossCame, endless: s.state === 'play', kills: s.kills, score: score(s), met};
}
const mean = brains => brains[0].map((w, ph) => w.map((_, i) => brains.reduce((v, b) => v + b[ph][i], 0) / brains.length));   // the mean of several sets of weights
module.exports = {dot, game, mean, size, PHASES};
