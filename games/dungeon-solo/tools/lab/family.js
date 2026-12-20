'use strict';
// Family test: every unit alone, then every trio, on all heroes against plain monsters of the same bodies.
// Usage: node family.js games id1,id2,... > family.json   (bodies: shared body in config.json unless candidates.js gives one)
const {Worker, isMainThread, parentPort, workerData} = require('worker_threads');
const E = require('./engine.js');
const HEROES = Object.keys(E.HEROES);
const BODY = require('./units.js').BODY;
function harm(ids, who, games) {
  const bodies = Object.fromEntries(ids.map(i => [i, {life: 3, str: 2, ...(BODY[i] || {})}]));
  const mk = vanilla => ({pool: ids, bodies, body: {life: 3, str: 2}, vanilla});
  const prog = r => r.won ? 1 : Math.min(1, r.kills / 21); let s = 0, wu = 0;
  for (let g = 1; g <= games; g++) { const v = E.play(who, g, mk(true)), u = E.play(who, g, mk(false)); s += prog(v) - prog(u); wu += u.won; }
  return {d: s / games, win: wu / games};
}
const mean = a => a.reduce((x, y) => x + y, 0) / a.length;
function job(ids, games) { const r = HEROES.map(h => harm(ids, h, games)); return {ids, harm: +mean(r.map(x => x.d)).toFixed(4), win: +mean(r.map(x => x.win)).toFixed(3)}; }
if (isMainThread) {
  const games = +process.argv[2], ids = process.argv[3].split(','), jobs = ids.map(i => [i]);
  for (let a = 0; a < ids.length; a++) for (let b = a + 1; b < ids.length; b++) for (let c = b + 1; c < ids.length; c++) jobs.push([ids[a], ids[b], ids[c]]);
  const parts = [0, 1].map(k => jobs.filter((_, i) => i % 2 === k));
  Promise.all(parts.map(list => new Promise(res => { const w = new Worker(__filename, {workerData: {list, games}}); w.on('message', res); }))).then(r => {
    const all = r.flat(), solo = Object.fromEntries(all.filter(x => x.ids.length === 1).map(x => [x.ids[0], x.harm]));
    const trios = all.filter(x => x.ids.length === 3).map(x => ({...x, synergy: +(x.harm - mean(x.ids.map(i => solo[i]))).toFixed(4)}));
    const wins = Object.fromEntries(all.filter(x => x.ids.length === 1).map(x => [x.ids[0], x.win]));
    console.log(JSON.stringify({solo, wins, trios}));
  });
} else parentPort.postMessage(workerData.list.map(l => job(l, workerData.games)));
