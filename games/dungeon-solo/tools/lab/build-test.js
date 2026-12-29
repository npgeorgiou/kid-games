'use strict';
// Builds ../../test.html, the human test page: the lab engine and the families in one offline file.
// 1. The files are packed the CommonJS-bundle way (each file a function of module, exports, require); fs, path and vm get small stand-ins.
// 2. The levels are the families, easiest first by their lab team harm (families/<family>.lab.json).
// 3. Each unit's picture is an SVG from tools/icons/game-icon-pack; tiles use the page's icons; effects are strips from tools/particle-effects.
const fs = require('fs'), path = require('path');
const LAB = __dirname, GAME = path.join(LAB, '..', '..'), ICONS = path.join(GAME, '..', '..', 'tools', 'icons', 'game-icon-pack', 'no-padding');
const PICTURES = {   // unit -> icon of the game icon pack; tiles, stats and hero items use the page's own icons (ICONS)
  mirror: 'mirror', mage: 'wand', imp: 'demon', retort: 'hit-effect', rampart: 'tower', guard: 'shield', cornerer: 'corner', crusher: 'hammer', shuffler: 'change',
  warden: 'snowflake', chill: 'temperature-down', glacier: 'mountain', sprout: 'bamboo-shoots', gardener: 'shovel', root: 'branch', recruiter: 'bullhorn', phalanx: 'spear', banner: 'flag',
  sticker: 'medical-kit', leech: 'heart-break', poisoner: 'potion-02', ghoul: 'ghost', bloat: 'bomb', maggot: 'bug', saboteur: 'dagger', hoarder: 'ingot', smuggler: 'backpack',
  swarm: 'user-group', wrecker: 'pickaxe', stoneskin: 'stone', spoiler: 'trash', vulture: 'bone', brood: 'jellyfish', herald: 'horn', thorn: 'cactus', brute: 'mace', hexer: 'crystal-ball',
  devourer: 'wolf', spite: 'fire', broodling: 'rabbit',
};
const find = (dir, name) => { for (const e of fs.readdirSync(dir, {withFileTypes: true})) { const p = path.join(dir, e.name); if (e.isDirectory()) { const r = find(p, name); if (r) return r; } else if (e.name === name + '.svg') return p; } };
const svg = Object.fromEntries(Object.entries(PICTURES).map(([k, n]) => [k, fs.readFileSync(find(ICONS, n), 'utf8').trim().replace(/ width="24" height="24"/, '')]));
const pageText = fs.readFileSync(path.join(GAME, 'dungeon-solo.html'), 'utf8');
for (const m of pageText.matchAll(/^  (\w+): \{box: \[([^\]]+)\], path: new Path2D\('([^']+)'\)/gm)) {   // the page's icons: box is x, y, width, height
  const [x, y, w, h] = m[2].split(',').map(Number); svg[m[1]] = `<svg xmlns="http://www.w3.org/2000/svg" fill="currentColor" viewBox="${x} ${y} ${w} ${h}"><path d="${m[3]}"/></svg>`;
}
svg.snow = `<svg xmlns="http://www.w3.org/2000/svg" fill="currentColor" viewBox="0 0 16 16"><path d="${pageText.match(/^const SNOW = new Path2D\('([^']+)'\)/m)[1]}"/></svg>`;
const objectAt = name => {   // the object literal after `const name =`, found by matching braces
  const i = pageText.indexOf('{', pageText.indexOf('const ' + name + ' = {')); let d = 0, j = i;
  do { d += pageText[j] === '{' ? 1 : pageText[j] === '}' ? -1 : 0; j++; } while (d);
  return eval('(' + pageText.slice(i, j) + ')');
};
const TIPS = Object.fromEntries(Object.entries(objectAt('ABILITIES')).map(([k, t]) => [k, t.map(x => x.replace(/heart/g, 'fist'))]));   // this version has fists only
TIPS.boss[1] = '+1 fist while it stands in a full line.'; TIPS.heal[1] = 'Gives you 2 fists.'; TIPS.food[1] = 'Gives you 1 fist.'; TIPS.armor[1] = 'Gives you 2 armor.'; TIPS.cloak[1] = 'Gives you 1 armor.';
// effect strips (made by tools/particle-effects/strip.py into fx/): name -> {src: data URI, frames}; the PNG's width is at bytes 16-19
const FX = Object.fromEntries(fs.readdirSync(path.join(LAB, 'fx')).map(f => { const b = fs.readFileSync(path.join(LAB, 'fx', f)); return [f.slice(0, -4), {src: 'data:image/png;base64,' + b.toString('base64'), frames: b.readUInt32BE(16) / b.readUInt32BE(20)}]; }));
const FXJS = fs.readFileSync(path.join(GAME, '..', '..', 'tools', 'particle-effects', 'fx.js'), 'utf8');
const families = fs.readdirSync(path.join(LAB, 'families')).filter(f => f.endsWith('.js')).sort();
const files = {'engine.js': 'engine.js', 'ideas.js': 'ideas.js', 'worth.js': 'worth.js'};
for (const f of families) files['families/' + f] = 'families/' + f;
const page = fs.readFileSync(path.join(GAME, 'dungeon-solo.html'), 'utf8');
const numbers = page.slice(page.indexOf('// SECTION: NUMBERS'), page.indexOf('// SECTION: RULES')) + '// SECTION: RULES';
const levels = families.map(f => f.slice(0, -3)).map(id => {
  const lab = JSON.parse(fs.readFileSync(path.join(LAB, 'families', id + '.lab.json'), 'utf8'));
  return {id, harm: lab.trios.reduce((n, t) => n + t.harm, 0) / lab.trios.length};
}).sort((a, b) => a.harm - b.harm);
const mods = Object.entries(files).map(([k, f]) => JSON.stringify(k) + ': function (module, exports, require, __dirname) {\n' + fs.readFileSync(path.join(LAB, f), 'utf8') + '\n}').join(',\n');
const bundle = `const MODS = {${mods}};
const PAGE_NUMBERS = ${JSON.stringify(numbers)}, FAMILY_FILES = ${JSON.stringify(families)};
const SHIMS = {
  fs: {readFileSync: () => PAGE_NUMBERS, readdirSync: () => FAMILY_FILES},
  path: {join: (...p) => p.filter(x => x !== '.' && x !== '..' && x !== '').join('/'), dirname: p => p},
  vm: {createContext: o => o, runInContext: (code, ctx) => new Function(...Object.keys(ctx), 'return eval(arguments[arguments.length - 1])')(...Object.values(ctx), code)},
};
const CACHE = {};
function load(name, dir) {
  if (SHIMS[name]) return SHIMS[name];
  let key = name.replace(/^\\.\\//, '').replace(/^\\//, ''); if (!key.endsWith('.js')) key += '.js';
  key = key.replace(/^.*?(families\\/)/, '$1'); if (!MODS[key]) key = key.split('/').pop();
  if (CACHE[key]) return CACHE[key].exports;
  const module = CACHE[key] = {exports: {}};
  MODS[key](module, module.exports, n => load(n), '');
  return module.exports;
}
const E = load('engine.js');`;
let html = fs.readFileSync(path.join(LAB, 'test-page.html'), 'utf8');
html = html.replace('/*BUNDLE*/', () => bundle.replace(/<\/script/gi, '<\\/script'))
  .replace('/*LEVELS*/', () => JSON.stringify(levels.map(l => l.id)))
  .replace('/*PICTURES*/', () => JSON.stringify(svg))
  .replace('/*FX*/', () => JSON.stringify(FX)).replace('/*FXJS*/', () => FXJS).replace('/*EFFECTS*/', () => page.slice(page.indexOf('// SECTION: EFFECTS'), page.indexOf('// SECTION: PICTURES')))
  .replace('/*SOUNDS*/', () => JSON.stringify(Object.fromEntries(fs.readdirSync(path.join(LAB, 'sounds')).map(f => [f.replace('.mp3', ''), 'data:audio/mpeg;base64,' + fs.readFileSync(path.join(LAB, 'sounds', f)).toString('base64')]))))
  .replace('/*NUMBERS*/', () => JSON.stringify(JSON.parse(fs.readFileSync(path.join(LAB, 'numbers.json'), 'utf8'))))   // the owner's numbers, as his Export all gives them
  .replace('/*MINDS*/', () => JSON.stringify({collision: Object.fromEntries(JSON.parse(fs.readFileSync(path.join(LAB, 'families', 'matrix.json'), 'utf8')).filter(p => p.brain).map(p => [p.hero, p.brain]))}))   // what the smart player learned against the family of Shuffler
  .replace('/*TIPS*/', () => JSON.stringify(TIPS));
fs.writeFileSync(path.join(GAME, 'test.html'), html);
console.log('test.html:', levels.map(l => l.id + ' ' + Math.round(l.harm * 100)).join(', '));
