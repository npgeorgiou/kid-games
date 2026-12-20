'use strict';
// Triad test: inside a family, every combination of 3 units that passed the solo test, each with the body it passed with. Every mob on the board is one of the three (as likely as each other);
// the same boards with plain monsters of the same bodies are the baseline. Usage: node triad.js games solo1.json solo2.json ... > triads.json
const {Worker, isMainThread, parentPort, workerData} = require('worker_threads');
const E = require('./engine.js');
const HEROES = Object.keys(E.HEROES);
function run(ids, bodies, who, games) {
  const mk = vanilla => ({pool: ids, bodies, body: {life: 3, str: 2}, vanilla});
  const prog = r => r.won ? 1 : Math.min(1, r.kills / 21), d = []; let wv = 0, wu = 0;
  for (let g = 1; g <= games; g++) { const v = E.play(who, g, mk(true)), u = E.play(who, g, mk(false)); d.push(prog(v) - prog(u)); wv += v.won; wu += u.won; }
  const m = d.reduce((a, x) => a + x, 0) / games, sd = Math.sqrt(d.reduce((a, x) => a + (x - m) ** 2, 0) / (games - 1)) || 1e-9;
  return {hero: who, dprog: +m.toFixed(4), z: +(m / (sd / Math.sqrt(games))).toFixed(1), winV: +(wv / games).toFixed(3), winU: +(wu / games).toFixed(3)};
}
if (isMainThread) {
  const games = +process.argv[2], files = process.argv.slice(3);
  process.argv = [process.argv[0], process.argv[1], ...files];
  const {rows} = require('./judge.js');
  const byFam = {};
  const present = new Set(require('./units.js').load().map(u => u.id));
  for (const r of rows.filter(r => r.verdict === 'pass' && present.has(r.id))) (byFam[r.fam] = byFam[r.fam] || []).push(r);
  const jobs = [];
  for (const [fam, list] of Object.entries(byFam)) for (let a = 0; a < list.length; a++) for (let b = a + 1; b < list.length; b++) for (let c = b + 1; c < list.length; c++) {
    const t = [list[a], list[b], list[c]]; jobs.push({fam, ids: t.map(x => x.id), bodies: Object.fromEntries(t.map(x => [x.id, {...x.best.body, ...require('./units.js').load().find(u => u.id === x.id).body}]))});
  }
  const parts = [0, 1].map(k => jobs.filter((_, i) => i % 2 === k));
  Promise.all(parts.map(list => new Promise(res => { const w = new Worker(__filename, {workerData: {list, games}}); w.on('message', res); }))).then(r => console.log(JSON.stringify(r.flat())));
} else {
  const {list, games} = workerData;
  parentPort.postMessage(list.map(j => ({...j, heroes: HEROES.map(h => run(j.ids, j.bodies, h, games))})));
}
