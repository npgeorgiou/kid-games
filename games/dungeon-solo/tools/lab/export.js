'use strict';
// Writes units/lab-results.json for units/network.py: each idea's verdicts (rules, solo test), and every tested triad with its harm per hero and how much more it harms than its three units alone.
// Usage: node export.js triads.json solo1.json solo2.json ...
const fs = require('fs'), path = require('path');
const [triadsFile, ...soloFiles] = process.argv.slice(2);
process.argv = [process.argv[0], process.argv[1], ...soloFiles];
const {rows, bar, median} = require('./judge.js'), rules = require('./rules.json'), U = require('./units.js'), E = require('./engine.js');
const units = {}, all = {};
for (const r of rows) all[r.id] = {fam: r.fam, verdict: r.verdict, why: r.why, mean: +r.best.mean.toFixed(4), body: r.best.body, harmed: r.best.harmed};
for (const u of U.load()) if (rules[u.id]) all[u.id] = {fam: u.fam, verdict: 'rule', why: rules[u.id].why, mean: 0};
fs.writeFileSync(process.env.VERDICTS || '/tmp/verdicts.json', JSON.stringify(all));
for (const u of U.load()) {
  if (!rows.find(x => x.id === u.id) && !rules[u.id]) continue;
  if (rules[u.id]) { units[u.fam + ':' + u.id] = {verdict: 'rule', rule: rules[u.id].rule, why: rules[u.id].why}; continue; }
  const r = rows.find(x => x.id === u.id), b = r.best;
  units[u.fam + ':' + u.id] = {verdict: r.verdict, why: r.why, body: b.body, harmed: b.harmed, mean: +b.mean.toFixed(3), winV: +b.winV.toFixed(2), winU: +b.winU.toFixed(2), heroes: b.heroes.map(h => +h.dprog.toFixed(3))};
}
const solo = id => rows.find(x => x.id === id).best.mean;
const triads = JSON.parse(fs.readFileSync(triadsFile, 'utf8')).map(t => {
  const harmed = t.heroes.filter(h => h.dprog > 0 && h.z >= 2).length, mean = t.heroes.reduce((a, h) => a + h.dprog, 0) / t.heroes.length, winU = t.heroes.reduce((a, h) => a + h.winU, 0) / t.heroes.length;
  const alone = t.ids.reduce((a, id) => a + solo(id), 0) / 3;
  return {fam: t.fam, ids: t.ids.map(id => t.fam + ':' + id), mean: +mean.toFixed(3), synergy: +(mean - alone).toFixed(3), harmed, winU: +winU.toFixed(2), pass: harmed >= 6 && winU >= 0.15, heroes: t.heroes.map(h => +h.dprog.toFixed(3))};
}).sort((a, b) => b.mean - a.mean);
fs.writeFileSync(path.join(__dirname, '..', '..', 'units', 'lab-results.json'), JSON.stringify({heroes: Object.keys(E.HEROES), bar: +bar.toFixed(3), median: +median.toFixed(3), units, triads}));
console.log(Object.keys(units).length, 'ideas,', triads.length, 'triads,', triads.filter(t => t.pass).length, 'passable');
