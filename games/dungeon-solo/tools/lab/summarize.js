const j = require(process.argv[2]); const rows = [];
for (const [id, u] of Object.entries(j.units)) {
  const harmed = u.heroes.filter(h => h.dprog > 0 && h.z >= 2).length, helped = u.heroes.filter(h => h.dprog < 0 && h.z <= -2).length;
  const mean = u.heroes.reduce((a, h) => a + h.dprog, 0) / u.heroes.length;
  rows.push({id, fam: u.fam, harmed, helped, mean: +mean.toFixed(3)});
}
rows.sort((a, b) => b.mean - a.mean);
for (const r of rows) console.log(r.fam.padEnd(12), r.id.padEnd(14), 'harmed', r.harmed, 'helped', r.helped, 'mean', r.mean);
