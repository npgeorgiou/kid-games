'use strict';
// Which results of families/matrix.json still hold: each keeps a print (hash) of its family's file and numbers and of its hero's words; a changed family or hero has another print, so its results are old.
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const E = require('./engine.js'), NUM = require('./numbers.json'), FILE = path.join(__dirname, 'families', 'matrix.json');
const print = (f, h) => crypto.createHash('md5').update(fs.readFileSync(path.join(__dirname, 'families', f + '.js'), 'utf8') + JSON.stringify([NUM.families[f], E.HEROES[h]])).digest('hex').slice(0, 8);
// the neutrals are no battle of a journey, so they are not measured
const results = () => JSON.parse(fs.readFileSync(FILE, 'utf8'));
const pairs = () => Object.keys(NUM.families).filter(f => f !== 'neutrals').flatMap(f => Object.keys(E.HEROES).map(h => [f, h]));
const old = () => { const held = new Set(results().filter(r => r.print === print(r.family, r.hero)).map(r => r.family + '/' + r.hero)); return pairs().filter(p => !held.has(p.join('/'))); };
// a hero's battles, easiest first: by his wins against each family; as many wins: by how far he gets
const order = hero => results().filter(r => r.hero === hero).sort((a, b) => b.won / b.games - a.won / a.games || b.score - a.score).map(r => r.family);
module.exports = {FILE, print, results, pairs, old, order};
if (require.main === module) { const o = old(); console.log(o.length ? 'OLD: ' + o.map(p => p.join('/')).join(' ') : 'all results hold'); }
