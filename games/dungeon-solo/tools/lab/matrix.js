'use strict';
// Wins of every hero against every family with the smart player (player.js) and the owner's numbers (numbers.json), written into families/matrix.json; the order of each hero's battles comes from it.
// Usage: node matrix.js   measures only what changed since (measured.js); node matrix.js all: everything (after a change of the rules).
// Fast by the owner's wish: 1. a hero learns once, from games against all families together, not once for each family; 2. what he learned is kept (families/brains.json), so a changed family is only played; 3. 100 counted games a pair, looking 2 moves ahead.
const {Worker, isMainThread, parentPort} = require('worker_threads');
const E = require('./engine.js'), P = require('./player.js'), X = E.X(), NUM = require('./numbers.json');
for (const [k, n] of Object.entries(NUM.tiles.amounts)) E.setAmount(k, n);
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
// what a hero learns: LESSONS lessons of games spread over all families. It knows no unit by name (pool: none), only what it sees on any board
const LESSONS = 10, LESSON = 135, COUNTED = 100, NOBODY = [], fams = require('./measured.js').FAMILIES;
function learn(hero) {
  const cfgs = fams.map(f => ({...config(f), known: NOBODY})), n = P.size(NOBODY), sums = () => Array.from({length: P.PHASES}, () => ({A: new Float64Array(n * n), b: new Float64Array(n)}));
  let brain = null, seed = 1e6; const tried = [], past = sums();
  for (let l = 0; l < LESSONS; l++) {
    for (const p of past) { for (let i = 0; i < p.A.length; i++) p.A[i] *= KEEP; for (let i = 0; i < n; i++) p.b[i] *= KEEP; }   // old lessons count less
    for (let g = 0; g < LESSON; g++) {
      const seen = [], r = P.game(hero, seed++, cfgs[g % cfgs.length], brain, {wander: 0.02, depth: 2, learn: (ph, f) => seen.push([ph, f.slice(0, n)])});
      let goal = r.score; for (let k = seen.length - 1; k >= 0; k--) { seen[k].push(goal); if (brain) goal = LAMBDA * goal + (1 - LAMBDA) * P.dot(brain[seen[k][0]], seen[k][1], n); }
      for (const [ph, f, goal] of seen) { const {A, b} = past[ph]; for (let i = 0; i < n; i++) if (f[i]) { b[i] += f[i] * goal; for (let j = 0; j <= i; j++) A[i * n + j] += f[i] * f[j]; } }
    }
    const all = {A: new Float64Array(n * n), b: new Float64Array(n)}; for (const p of past) { p.A.forEach((v, i) => { all.A[i] += v; }); p.b.forEach((v, i) => { all.b[i] += v; }); }
    const base = fit(all.A, all.b, n, 5, new Float64Array(n)); brain = past.map(p => fit(p.A, p.b, n, 60, base)); tried.push(brain);
  }
  return P.mean(tried.slice(-LESSONS / 2)).map(w => [...w].map(v => +v.toPrecision(4)));
}
function count(family, hero, brain) {
  const cfg = {...config(family), known: NOBODY}, out = {family, hero, games: COUNTED, won: 0, boss: 0, score: 0};
  for (let g = 1; g <= COUNTED; g++) { const r = P.game(hero, g, cfg, brain, {depth: 2}); out.won += r.won; out.boss += r.boss; out.score += r.score; }
  return out;
}
if (isMainThread) {
  const M = require('./measured.js'), fs = require('fs'), all = process.argv[2] === 'all', brains = all ? {} : M.brains(), out = [];
  const todo = all ? M.pairs() : M.old(), heroes = [...new Set(todo.map(p => p[1]))], jobs = heroes.map(h => ({hero: h, families: todo.filter(p => p[1] === h).map(p => p[0]), brain: M.learned(h, brains) ? brains[h].brain : null}));
  const save = () => {
    const done = new Map(out.map(r => [r.family + '/' + r.hero, {print: M.print(r.family, r.hero), ...r}])), kept = new Map(M.results().map(r => [r.family + '/' + r.hero, r]));
    fs.writeFileSync(M.FILE, '[' + M.pairs().map(p => done.get(p.join('/')) || kept.get(p.join('/'))).filter(Boolean).map(r => JSON.stringify(r)).join(',\n') + ']\n');
    fs.writeFileSync(M.BRAINS, '{' + Object.entries(brains).map(([h, b]) => JSON.stringify(h) + ':' + JSON.stringify(b)).join(',\n') + '}\n'); console.log(out.length + ' pairs measured; now: node build-test.js');
  };
  let left = jobs.length; if (!left) console.log('nothing changed');
  for (let k = 0; k < Math.min(require('os').cpus().length, left); k++) { const w = new Worker(__filename), next = () => jobs.length ? w.postMessage(jobs.shift()) : w.terminate(); w.on('message', r => { out.push(...r.rows); brains[r.hero] = {print: M.heroPrint(r.hero), brain: r.brain}; process.stderr.write(r.hero + ': ' + r.rows.map(x => x.family + ' ' + x.won).join(', ') + '\n'); if (!--left) save(); next(); }); next(); }
} else parentPort.on('message', job => { const brain = job.brain || learn(job.hero); parentPort.postMessage({hero: job.hero, brain, rows: job.families.map(f => count(f, job.hero, brain))}); });
