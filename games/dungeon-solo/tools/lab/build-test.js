'use strict';
// Builds ../../dungeon-solo.html, the game: the engine and the families in one offline file.
// 1. The files are packed the CommonJS-bundle way (each file a function of module, exports, require); fs and path get small stand-ins.
// 2. The levels are the families, easiest first: by the smart player's wins over all heroes (families/matrix.json); the neutrals, which only the Test tab has, in the middle. ORDERS: each hero's own order for his journey, the same way (measured.js).
// 3. Each unit's picture is an SVG from tools/icons/game-icon-pack; the other icons are in icons.json, the tiles' words in tips.json; effects are strips from tools/particle-effects.
const fs = require('fs'), path = require('path');
const LAB = __dirname, GAME = path.join(LAB, '..', '..'), ICONS = path.join(GAME, '..', '..', 'tools', 'icons', 'game-icon-pack', 'no-padding');
const PICTURES = {   // unit or item -> icon of the game icon pack; tiles, stats and hero items: icons.json
  mirror: 'mirror', mage: 'wand', imp: 'demon', retort: 'hit-effect', rampart: 'tower', guard: 'shield', cornerer: 'corner', crusher: 'hammer', shuffler: 'change',
  warden: 'snowflake', chill: 'temperature-down', glacier: 'mountain', sprout: 'bamboo-shoots', gardener: 'shovel', root: 'branch', recruiter: 'bullhorn', phalanx: 'spear', banner: 'flag',
  sticker: 'medical-kit', leech: 'heart-break', poisoner: 'potion-02', ghoul: 'ghost', bloat: 'bomb', maggot: 'bug', saboteur: 'dagger', hoarder: 'ingot', smuggler: 'backpack',
  swarm: 'user-group', wrecker: 'pickaxe', stoneskin: 'stone', spoiler: 'trash', vulture: 'bone', brood: 'jellyfish', herald: 'horn', thorn: 'cactus', brute: 'mace', hexer: 'crystal-ball',
  devourer: 'wolf', spite: 'fire', broodling: 'rabbit',
  'random-dice': 'random-dice', axe: 'axe', trade: 'cursor-horizontal-resize', 'bulletproof-vest': 'bulletproof-vest', dumbbell: 'Dumbbell', doctor: 'medical-kit', wrench: 'wrench', coin: 'coin', 'hammer-02': 'hammer-02', pill: 'pill', shirt: 'shirt', trophy: 'trophy', sickle: 'sickle', mute: 'mute', scissors: 'scissors', clock: 'clock', 'star-coin': 'star-coin', done: 'crown', cheese: 'onigiri', bonfire: 'torch', mushroom: 'umbrella', iron: 'anvil', chest: 'chest', execution: 'gravestone', acid: 'rain', swap: 'refresh', frost: 'snowy', lantern: 'lantern', altar: 'crystal-ball', missile: 'missile', ruler: 'ruler', 'audio-waves': 'audio-waves', 'shield-03': 'shield-03', cactus: 'cactus', 'warrior-chestplate-lv1': 'warrior-chestplate-lv1', 'warrior-chestplate-lv4': 'warrior-chestplate-lv4', 'hit-effect': 'hit-effect', ward: 'protect', gem: 'Diamond-02', overdrive: 'battery-positive',
};
const find = (dir, name) => { for (const e of fs.readdirSync(dir, {withFileTypes: true})) { const p = path.join(dir, e.name); if (e.isDirectory()) { const r = find(p, name); if (r) return r; } else if (e.name === name + '.svg') return p; } };
const svg = Object.fromEntries(Object.entries(PICTURES).map(([k, n]) => [k, fs.readFileSync(find(ICONS, n), 'utf8').trim().replace(/ width="24" height="24"/, '')]));
Object.assign(svg, require('./icons.json'));
const TIPS = require('./tips.json');
// effect strips (made by tools/particle-effects/strip.py into fx/): name -> {src: data URI, frames}; the PNG's width is at bytes 16-19
const FX = Object.fromEntries(fs.readdirSync(path.join(LAB, 'fx')).map(f => { const b = fs.readFileSync(path.join(LAB, 'fx', f)); return [f.slice(0, -4), {src: 'data:image/png;base64,' + b.toString('base64'), frames: b.readUInt32BE(16) / b.readUInt32BE(20)}]; }));
const FXJS = fs.readFileSync(path.join(GAME, '..', '..', 'tools', 'particle-effects', 'fx.js'), 'utf8');
const families = fs.readdirSync(path.join(LAB, 'families')).filter(f => f.endsWith('.js')).sort();
const files = {'engine.js': 'engine.js', 'ideas.js': 'ideas.js', 'worth.js': 'worth.js'};
for (const f of families) files['families/' + f] = 'families/' + f;
const M = require('./measured.js'), matrix = M.results(), stale = M.old();
if (stale.length) console.log('OLD RESULTS, the battles may be in the wrong order: run `node matrix.js`, then build again (' + stale.map(p => p.join('/')).join(' ') + ')');
const winsOf = id => matrix.filter(p => p.family === id).reduce((n, p) => n + p.won / p.games, 0);
const levels = families.map(f => f.slice(0, -3)).filter(f => f !== 'neutrals').sort((a, b) => winsOf(b) - winsOf(a)), heroes = [...new Set(matrix.map(p => p.hero))]; levels.splice(levels.length / 2, 0, 'neutrals');
const mods = Object.entries(files).map(([k, f]) => JSON.stringify(k) + ': function (module, exports, require, __dirname) {\n' + fs.readFileSync(path.join(LAB, f), 'utf8') + '\n}').join(',\n');
const bundle = `const MODS = {${mods}};
const FAMILY_FILES = ${JSON.stringify(families)};
const SHIMS = {
  fs: {readdirSync: () => FAMILY_FILES},
  path: {join: (...p) => p.filter(x => x !== '.' && x !== '..' && x !== '').join('/'), dirname: p => p},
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
  .replace('/*LEVELS*/', () => JSON.stringify(levels))
  .replace('/*ORDERS*/', () => JSON.stringify(Object.fromEntries(heroes.map(h => [h, M.order(h)]))))
  .replace('/*PICTURES*/', () => JSON.stringify(svg))
  .replace('/*FX*/', () => JSON.stringify(FX)).replace('/*FXJS*/', () => FXJS).replace('/*EFFECTS*/', () => fs.readFileSync(path.join(LAB, 'effects.js'), 'utf8'))
  .replace('/*SOUNDS*/', () => JSON.stringify(Object.fromEntries(fs.readdirSync(path.join(LAB, 'sounds')).map(f => [f.replace('.mp3', ''), 'data:audio/mpeg;base64,' + fs.readFileSync(path.join(LAB, 'sounds', f)).toString('base64')]))))
  .replace('/*NUMBERS*/', () => JSON.stringify(JSON.parse(fs.readFileSync(path.join(LAB, 'numbers.json'), 'utf8'))))   // the owner's numbers, as his Export all gives them
  .replace('/*MINDS*/', () => JSON.stringify(Object.fromEntries(Object.entries(M.brains()).map(([h, b]) => [h, b.brain]))))   // what the smart player learned with each hero
  .replace('/*TIPS*/', () => JSON.stringify(TIPS));
fs.writeFileSync(path.join(GAME, 'dungeon-solo.html'), html);
console.log('dungeon-solo.html:', levels.join(', '));
