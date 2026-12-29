'use strict';
// Wins of every hero against every family with the smart player (player.js) and the owner's numbers (numbers.json), written into families/matrix.json; the order of each hero's battles comes from it.
// Usage: node matrix.js   measures only the pairs whose family or hero changed since (measured.js); node matrix.js all: every pair (after a change of the tiles' numbers or of the rules).
// Cheap by the owner's wish: 100 counted games a pair, after 14 lessons of 100 games each to learn from; the counted games are new ones.
const {Worker, isMainThread, parentPort} = require('worker_threads');
const E = require('./engine.js'), P = require('./player.js'), X = E.X(), NUM = require('./numbers.json');
for (const [k, n] of Object.entries(NUM.tiles.amounts)) E.setAmount(k, n);
const DEPTH = +process.env.DEPTH || 3;
const LAMBDA = +(process.env.LAMBDA || 0.85), KEEP = +(process.env.KEEP || 0.6);
const shares = NUM.tiles.shares, total = Object.values(shares).reduce((a, b) => a + b, 0);
const tileOdds = Object.fromEntries(Object.entries(shares).filter(([k]) => k !== 'monster').map(([k, v]) => [k, v / total]));
const config = f => { const u = NUM.families[f], pool = Object.keys(u), of = what => Object.fromEntries(pool.map(k => [k, what(u[k])])); return {pool, bodies: of(x => ({life: x.fists})), odds: of(x => x.share), startMonsters: NUM.tiles.monstersAtStart, tileOdds}; };
// ridge regression: solves (A + ridge) w = b by Cholesky; pull: the weights it leans to where there are few games
function fit(A, b, n, ridge, pull) {
  const L = new Float64Array(n * n), w = new Float64Array(n), g = i => b[i] + ridge * pull[i];
  for (let i = 0; i < n; i++) { for (let j = 0; j <= i; j++) { let v = A[i * n + j] + (i === j ? ridge : 0); for (let k = 0; k < j; k++) v -= L[i * n + k] * L[j * n + k]; L[i * n + j] = i === j ? Math.sqrt(Math.max(v, 1e-9)) : v / L[j * n + j]; } }
  for (let i = 0; i < n; i++) { let v = g(i); for (let k = 0; k < i; k++) v -= L[i * n + k] * w[k]; w[i] = v / L[i * n + i]; }
  for (let i = n - 1; i >= 0; i--) { let v = w[i]; for (let k = i + 1; k < n; k++) v -= L[k * n + i] * w[k]; w[i] = v / L[i * n + i]; }
  return w;
}
function pair([family, hero], [lessons, games, counted]) {
  const cfg = config(family), n = P.size(cfg.pool), sums = () => Array.from({length: P.PHASES}, () => ({A: new Float64Array(n * n), b: new Float64Array(n)}));
  let brain = null, best = null, seed = 1e6; const tried = [], curve = [], past = sums();
  for (let l = 0; l <= lessons; l++) {
    for (const p of past) { for (let i = 0; i < p.A.length; i++) p.A[i] *= KEEP; for (let i = 0; i < n; i++) p.b[i] *= KEEP; }   // old lessons count less
    let sum = 0, won = 0;
    for (let g = 0; g < games; g++) {
      const seen = [], r = P.game(hero, seed++, cfg, brain, {wander: 0.02, learn: (ph, f) => seen.push([ph, f.slice(0, n)])});
      let goal = r.score; for (let k = seen.length - 1; k >= 0; k--) { seen[k].push(goal); if (brain) goal = LAMBDA * goal + (1 - LAMBDA) * P.dot(brain[seen[k][0]], seen[k][1], n); } sum += r.score; won += r.won;
      for (const [ph, f, goal] of seen) { const {A, b} = past[ph]; for (let i = 0; i < n; i++) if (f[i]) { b[i] += f[i] * goal; for (let j = 0; j <= i; j++) A[i * n + j] += f[i] * f[j]; } }
    }
    curve.push([+(sum / games).toFixed(3), +(100 * won / games).toFixed(1)]); if (brain) tried.push({sum, brain});
    if (l < lessons) { const all = {A: new Float64Array(n * n), b: new Float64Array(n)}; for (const p of past) { p.A.forEach((v, i) => { all.A[i] += v; }); p.b.forEach((v, i) => { all.b[i] += v; }); }
      const base = fit(all.A, all.b, n, 5, new Float64Array(n)); brain = past.map(p => fit(p.A, p.b, n, 60, base)); }
  }
  // the last exam: the mean of the later lessons' weights against the 3 best lessons, on games none has seen
  const late = tried.slice(-Math.ceil(lessons / 2)), mean = () => P.mean(late.map(t => t.brain));
  if (tried.length) for (const brain of [mean(), ...tried.sort((a, b) => b.sum - a.sum).slice(0, 3).map(t => t.brain)]) { let sum = 0; for (let g = 0; g < games; g++) { const r = P.game(hero, 5e6 + g, cfg, brain); sum += r.score + r.won; } if (!best || sum > best.sum) best = {sum, brain}; }
  const out = {family, hero, games: counted, won: 0, boss: 0, endless: 0, kills: 0, score: 0, met: {health: 0, blasts: 0, food: 0}, curve, brain: (family === 'collision' || process.env.BRAINS) && best ? best.brain.map(w => [...w].map(v => +v.toPrecision(4))) : undefined};   // Shuffler chooses with it on the test page
  for (let g = 1; g <= counted; g++) { const r = P.game(hero, g, cfg, best ? best.brain : null, {depth: DEPTH}); out.won += r.won; out.boss += r.boss; out.endless += r.endless; out.kills += r.kills; out.score += r.score; if (r.met) for (const k in out.met) out.met[k] += r.met[k]; }
  return out;
}
const LESSONS = 14, LESSON = 100, COUNTED = 100;
if (isMainThread) {
  const M = require('./measured.js'), jobs = process.argv[2] === 'all' ? M.pairs() : M.old(), out = [], all = jobs.length;
  const save = () => {
    const done = new Map(out.map(r => [r.family + '/' + r.hero, {print: M.print(r.family, r.hero), ...r}])), kept = new Map(M.results().map(r => [r.family + '/' + r.hero, r]));
    require('fs').writeFileSync(M.FILE, '[' + M.pairs().map(p => done.get(p.join('/')) || kept.get(p.join('/'))).filter(Boolean).map(r => JSON.stringify(r)).join(',\n') + ']\n'); console.log(out.length + ' pairs measured; now: node build-test.js');
  };
  for (let k = 0; k < Math.min(2, all); k++) { const w = new Worker(__filename); const next = () => jobs.length ? w.postMessage(jobs.shift()) : w.terminate(); w.on('message', r => { out.push(r); process.stderr.write(`${r.family}/${r.hero} ${r.won}/${r.games}\n`); if (out.length === all) save(); next(); }); next(); }
  if (!all) console.log('nothing changed');
} else parentPort.on('message', job => parentPort.postMessage(pair(job, [LESSONS, LESSON, COUNTED])));
