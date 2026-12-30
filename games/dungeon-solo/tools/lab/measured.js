'use strict';
// Which results of families/matrix.json still hold: each keeps a print (hash) of what it was measured with: its family's file and numbers, its hero's words, the tiles' numbers. What changed has another print, so its results are old.
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const E = require('./engine.js'), NUM = require('./numbers.json'), FILE = path.join(__dirname, 'families', 'matrix.json'), BRAINS = path.join(__dirname, 'families', 'brains.json');
const hash = x => crypto.createHash('md5').update(JSON.stringify(x)).digest('hex').slice(0, 8);
const FAMILIES = Object.keys(NUM.families).filter(f => f !== 'neutrals');   // the neutrals are no battle of a journey, so they are not measured
const heroPrint = h => hash([E.HEROES[h], NUM.tiles]);   // what a hero learned holds until he or the tiles change
const print = (f, h) => hash([fs.readFileSync(path.join(__dirname, 'families', f + '.js'), 'utf8'), NUM.families[f], heroPrint(h)]);
const results = () => JSON.parse(fs.readFileSync(FILE, 'utf8')), brains = () => fs.existsSync(BRAINS) ? JSON.parse(fs.readFileSync(BRAINS, 'utf8')) : {};
const learned = (h, all) => !!all[h] && all[h].print === heroPrint(h);
const pairs = () => FAMILIES.flatMap(f => Object.keys(E.HEROES).map(h => [f, h]));
const old = () => { const held = new Set(results().filter(r => r.print === print(r.family, r.hero)).map(r => r.family + '/' + r.hero)); return pairs().filter(p => !held.has(p.join('/'))); };
// a hero's battles, easiest first: by his wins against each family; as many wins: by how far he gets
const order = hero => results().filter(r => r.hero === hero).sort((a, b) => b.won / b.games - a.won / a.games || b.score - a.score).map(r => r.family);
module.exports = {FILE, BRAINS, FAMILIES, print, heroPrint, results, brains, learned, pairs, old, order};
if (require.main === module) { const o = old(); console.log(o.length ? 'OLD: ' + o.map(p => p.join('/')).join(' ') : 'all results hold'); }
