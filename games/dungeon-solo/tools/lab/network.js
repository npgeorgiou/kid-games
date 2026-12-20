'use strict';
// Draws ../../units-network.html: dots are the units of families/<family>.js, black arrows their coded `interacts` (reason on the arrow), and the lab's results from families/<family>.lab.json (`node family.js <games> <ids> > families/<family>.lab.json`).
// Usage: node network.js
const fs = require('fs'), path = require('path');
const units = require('./units.js').load(), dir = path.join(__dirname, 'families'), root = path.join(__dirname, '..', '..');
const id = u => u.fam + ':' + u.id, ids = new Set(units.map(id));
const data = {units: [], edges: [], events: {}, lab: {heroes: Object.keys(require('./engine.js').HEROES), bar: 0, units: {}, triads: []}};
for (const u of units) {
  data.units.push({id: id(u), fam: u.fam, name: u.name, ability: u.text, note: u.note});
  for (const x of u.interacts) if (ids.has(u.fam + ':' + x.with)) data.edges.push({s: id(u), t: u.fam + ':' + x.with, k: 'combo', t2: x.reason, short: x.short});
}
for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.lab.json'))) {
  const fam = f.slice(0, -9), r = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'));
  for (const [u, harm] of Object.entries(r.solo)) data.lab.units[fam + ':' + u] = {verdict: harm < -0.01 ? 'help' : 'pass', why: harm < -0.01 ? 'It helps the hero alone.' : '', mean: harm, winU: r.wins[u]};
  data.lab.triads.push(...r.trios.map(t => ({fam, ids: t.ids.map(i => fam + ':' + i), mean: t.harm, synergy: t.synergy, winU: t.win, pass: t.harm > 0})));
}
data.lab.triads.sort((a, b) => b.synergy - a.synergy);
const page = fs.readFileSync(path.join(root, 'units', 'network_page.html.in'), 'utf8').replace('/*DATA*/', JSON.stringify(data));
fs.writeFileSync(path.join(root, 'units-network.html'), page);
console.log('units', data.units.length, 'arrows', data.edges.length, 'trios', data.lab.triads.length);
