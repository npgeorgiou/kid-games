'use strict';
// Solo test: every mob on the board is the unit under test, against each hero; the same boards (same seeds) with the unit and with plain monsters of its body.
// Harm = how much less of the way to victory the hero gets (kills/21, a win counts 1); paired by seed. Usage: node solo.js [games] [life,str] > solo.json
const {Worker, isMainThread, parentPort, workerData} = require('worker_threads');
const E = require('./engine.js'), U = require('./units.js'), rules = require('./rules.json');
const HEROES = Object.keys(E.HEROES);
function run(unit, who, games, body) {
  const b = {...body, ...unit.body}, d = [], w = [0, 0];
  const mk = vanilla => ({pool: [unit.id], bodies: {[unit.id]: b}, body, vanilla});
  const prog = r => r.won ? 1 : Math.min(1, r.kills / 21);
  for (let g = 1; g <= games; g++) {
    const v = E.play(who, g, mk(true)), u = E.play(who, g, mk(false));
    d.push(prog(v) - prog(u)); w[0] += v.won; w[1] += u.won;
  }
  const m = d.reduce((a, x) => a + x, 0) / games, sd = Math.sqrt(d.reduce((a, x) => a + (x - m) ** 2, 0) / (games - 1)) || 1e-9;
  return {hero: who, dprog: +m.toFixed(4), z: +(m / (sd / Math.sqrt(games))).toFixed(1), winV: +(w[0] / games).toFixed(3), winU: +(w[1] / games).toFixed(3)};
}
if (isMainThread) {
  const games = +process.argv[2] || 300, [life, str] = (process.argv[3] || '3,2').split(',').map(Number);
  const only = process.env.ONLY ? process.env.ONLY.split(',') : null, units = (process.env.CAND ? require('./candidates.js') : U.load().filter(u => !rules[u.id])).filter(u => !only || only.includes(u.id)), parts = [0, 1].map(k => units.filter((_, i) => i % 2 === k));
  Promise.all(parts.map(list => new Promise(res => { const wk = new Worker(__filename, {workerData: {list, games, body: {life, str}}}); wk.on('message', res); }))).then(r => {
    console.log(JSON.stringify({body: {life, str}, games, units: Object.assign({}, ...r)}));
  });
} else {
  const {list, games, body} = workerData, out = {};
  for (const u of list) out[u.id] = {fam: u.fam, heroes: HEROES.map(h => run(u, h, games, body))};
  parentPort.postMessage(out);
}
