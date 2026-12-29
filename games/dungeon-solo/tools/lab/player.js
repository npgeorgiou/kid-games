'use strict';
// The smart player: it learns from its own games what a board is worth to the hero, against one family.
// 1. A board is a list of numbers (features): his fists and armor, uses, kills, what stands beside him, what each damage tile would hit now, the food and armor in reach, each unit of the family.
// 2. Its worth is a weighted sum of them, with other weights before the boss, close to him, and while he stands; fitted by ridge regression to how the games ended (Monte Carlo value fitting, as in Sutton and Barto, on the boards right after a move).
// 3. A move is chosen by looking 2 moves ahead with that worth. New tiles and the monsters' random picks are unknown to it, as to a person.
const E = require('./engine.js'), X = E.X();
const PHASES = 4, SUP = {heal: 'life', food: 'life', armor: 'armor', cloak: 'armor'};
const phase = s => !s.bossCame ? (s.kills < 14 ? 0 : 1) : s.tiles.some(t => t && t.kind === 'boss') ? 2 : 3;
const GENERIC = 57, size = pool => GENERIC + 3 * pool.length;

const F = new Float64Array(128);
function features(s, pool) {
  F.fill(0); const near = E.near(s.hero), hit = E.fists(), life = s.life, arm = s.armor; let k = 0;
  F[0] = 1; F[1 + Math.min(6, life)] = 1; F[8 + Math.min(8, arm)] = 1; F[17] = life; F[18] = arm; F[19] = Math.min(3, s.uses); F[20] = s.uses ? 1 : 0;
  F[21] = s.kills / 20; F[22] = (s.kills % 10) / 10; F[23] = s.hero === 4 ? 1 : 0; F[24] = s.hero !== 4 && s.hero % 2 === 0 ? 1 : 0; F[25] = s.rampage ? 1 : 0;
  let boss = null, hits = 0, free = 0, worst = 0;
  for (let i = 0; i < 9; i++) {
    const t = s.tiles[i], by = near.includes(i); if (!t) { if (i !== s.hero) F[26]++; continue; }
    if (t.m) {
      F[27]++; F[28] += t.life; F[29] = Math.max(F[29], t.life); if (by) { F[30]++; F[31] += t.life; worst = Math.max(worst, t.life); if (hit >= t.life + t.arm) { hits++; if (t.life <= arm) free++; } }
      if (t.kind === 'boss') { boss = t; F[32] = t.life; F[33] = t.arm; F[34] = by ? 1 : 0; F[35] = Math.max(0, life + arm - t.life); }
      const u = pool.indexOf(t.kind); if (u >= 0) { const at = GENERIC + 3 * u; F[at]++; F[at + 1] += t.life; if (by) F[at + 2]++; }
      continue;
    }
    if (t.kind in E.BLASTS) {   // what it would do if he used it now
      let does = 0, kills = 0, onBoss = 0; const n = E.damageOf(t.kind) * (s.who === 'arcanists' ? 2 : 1);
      for (const h of E.reach(t.kind, i, t.dir)) { const m = s.tiles[h.at], full = m.life + m.arm; does += Math.min(n, full); if (n >= full) kills++; if (m.kind === 'boss') onBoss = Math.min(n, full); }
      F[36]++; F[37] += does; F[38] += kills; F[39] += onBoss; if (by) { F[40]++; F[41] = Math.max(F[41], does); F[42] = Math.max(F[42], kills); F[43] = Math.max(F[43], onBoss); }
    } else if (t.kind in SUP) { const n = Math.min(E.amountOf(t.kind), Math.max(0, E.capOf(SUP[t.kind]) - s[SUP[t.kind]])), a = SUP[t.kind] === 'life' ? 44 : 47; F[a] += E.amountOf(t.kind); if (by) { F[a + 1] += E.amountOf(t.kind); F[a + 2] = Math.max(F[a + 2], n); } }
    else if (t.kind === 'shrine') { F[50]++; if (by) F[51]++; }
    else if (t.kind === 'poison') { if (by) F[52]++; } else if (t.kind === 'gold') F[53] += 1 + (t.g || 0) / 4;
  }
  F[54] = hits; F[55] = free; F[56] = Math.max(0, worst - arm - life + 1) > 0 ? 1 : 0;
  return F;
}
// how well a game ended: 1 for a win; else up to 0.6 for the kills and the damage to the boss
function score(s) {
  if (s.state === 'won') return 1; const boss = s.tiles.find(t => t && t.kind === 'boss');
  return 0.3 * Math.min(20, s.kills) / 20 + (s.bossCame ? 0.1 + 0.2 * (boss ? Math.max(0, 1 - (boss.life + boss.arm) / 10) : 1) : 0);
}
const dot = (w, f, n) => { let v = 0; for (let i = 0; i < n; i++) v += w[i] * f[i]; return v; };
function worth(brain, pool) {
  const s = E.state(); if (s.state === 'won') return 1.2; if (s.state === 'lost') return score(s) - 0.15;
  return dot(brain[phase(s)], features(s, pool), size(pool));
}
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
// one game; brain null: the plain player's choices (the first lessons). learn(phase, features): told of each board right after a move
function game(who, seed, cfg, brain, {depth = 2, wander = 0, learn} = {}) {
  E.start(who, seed, cfg); const dice = E.seeded(seed + 99); let met = null;   // met: what he had when the boss came
  for (let n = 0; n < 400 && E.state().state === 'play'; n++) {
    let o; if (wander && dice() < wander) { const a = all(); o = a[dice() * a.length | 0]; } else o = brain ? choose(brain, cfg.pool, depth) : (all(), E.pick(2)); if (!o) break;
    if (learn) { const was = E.state(); look(); E.move(o); const s = E.state(); if (s.state === 'play') learn(phase(s), features(s, cfg.pool)); E.set(was); }
    E.move(o); const b = E.state(); if (!met && b.bossCame) met = {health: b.life + b.armor, blasts: b.tiles.filter(t => t && t.kind in E.BLASTS).length, food: b.tiles.filter(t => t && t.kind in SUP).length};
  }
  const s = E.state(); return {won: s.state === 'won', boss: s.bossCame, endless: s.state === 'play', kills: s.kills, score: score(s), met};
}
const mean = brains => brains[0].map((w, ph) => w.map((_, i) => brains.reduce((v, b) => v + b[ph][i], 0) / brains.length));   // the mean of several sets of weights
module.exports = {game, mean, size, PHASES, GENERIC};
