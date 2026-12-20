'use strict';
// Reads the solo runs (one per body) and judges every unit: the body where its ability shows best, the heroes it harms (paired z >= 2), its mean harm, and how often the hero still wins.
// A real adversary: harms at least 6 of the 10 heroes, harms by at least a quarter of the median harm of those that do, and leaves the board winnable (the hero wins more than 10% of the time on average).
const fs = require('fs'); const runs = process.argv.slice(2).map(f => JSON.parse(fs.readFileSync(f, 'utf8')));
const rules = require('./rules.json');
const rows = [], WINNABLE = 0.15;
const ids = [...new Set(runs.flatMap(r => Object.keys(r.units)))];
for (const id of ids) {
  const mine = runs.filter(r => r.units[id]);
  const per = mine.map(r => { const hs = r.units[id].heroes, n = hs.length;
    return {body: r.body, harmed: hs.filter(h => h.dprog > 0 && h.z >= 2).length, helped: hs.filter(h => h.dprog < 0 && h.z <= -2).length, mean: hs.reduce((a, h) => a + h.dprog, 0) / n, winU: hs.reduce((a, h) => a + h.winU, 0) / n, winV: hs.reduce((a, h) => a + h.winV, 0) / n, heroes: hs}; });
  const ok = per.filter(p => p.harmed >= 6 && p.winU >= WINNABLE);   // a body where it harms most heroes and the board can still be won
  const best = (ok.length ? ok : per).reduce((a, b) => b.mean > a.mean ? b : a);
  rows.push({id, fam: mine[0].units[id].fam, best, per, hasBody: ok.length > 0});
}
const strong = rows.filter(r => r.hasBody).map(r => r.best.mean).sort((a, b) => a - b), median = strong[strong.length >> 1], bar = median / 4;
for (const r of rows) {
  const b = r.best; let verdict = 'pass', why = '';
  if (!r.hasBody) {
    verdict = 'fail';
    const wall = r.per.some(p => p.harmed >= 6);
    why = wall ? 'too strong alone: the hero wins ' + Math.round(100 * Math.max(...r.per.filter(p => p.harmed >= 6).map(p => p.winU))) + '% at best' : b.helped >= 3 ? 'helps the hero' : 'harms at most ' + Math.max(...r.per.map(p => p.harmed)) + ' of 10 heroes';
  } else if (b.mean < bar) { verdict = 'fail'; why = 'harm ' + b.mean.toFixed(3) + ' is under the bar ' + bar.toFixed(3); }
  r.verdict = verdict; r.why = why;
}
module.exports = {rows, bar, median};
if (require.main === module) {
  console.log('median harm of the harmful', median.toFixed(3), 'bar', bar.toFixed(3));
  for (const r of rows.sort((a, b) => a.fam.localeCompare(b.fam) || b.best.mean - a.best.mean)) console.log(r.verdict.padEnd(5), r.fam.padEnd(12), r.id.padEnd(14), 'body', r.best.body.life + ',' + r.best.body.str, 'harmed', r.best.harmed, 'mean', r.best.mean.toFixed(3), 'hero wins', Math.round(100 * r.best.winU) + '%', r.why);
  console.log(rows.filter(r => r.verdict === 'pass').length, 'pass,', rows.filter(r => r.verdict === 'fail').length, 'fail of', rows.length, '(+', Object.keys(rules).length, 'failed the rules)');
}
