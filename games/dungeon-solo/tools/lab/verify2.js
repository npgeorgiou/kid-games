'use strict';
// One scene per replacement idea (candidates.js): its text on a small board, and what must come out. Usage: node verify2.js
const E = require('./engine.js'), C = require('./candidates.js');
const cfg = {pool: ['plain', ...C.map(u => u.id)], bodies: Object.fromEntries(C.map(u => [u.id, {life: 3, str: 2, ...u.body}])), body: {life: 3, str: 2}, vanilla: false};
const results = {}, fails = [];
const board = (m, hero = 4) => Array.from({length: 9}, (_, i) => i === hero ? 'hero' : m[i] || 'rest').join(',');
const S = () => E.state(), tile = i => S().tiles[i];
function T(unit, who, m, over, run, check) {
  try { E.scene(who, board(m, over.hero ?? 4), cfg, over); run && run(); const r = check(); if (r !== true) throw new Error('got ' + JSON.stringify(r)); results[unit] = (results[unit] || 0) + 1; }
  catch (e) { fails.push(unit + ': ' + e.message); }
}
const set = (i, o) => Object.assign(tile(i), o), step = to => () => E.step(to), big = i => () => set(i, {life: 9, mx: 9}), then = (...f) => () => f.forEach(g => g());
const F = 'frostborn', NA = {armor: 0};
// Arcanists
T('gagger', F, {5: 'gagger'}, {}, then(big(5), step(5)), () => S().muteP === 2);
T('reciter', F, {5: 'reciter'}, NA, step(5), () => S().life === 3);
T('stage_whisper', F, {2: 'stage_whisper', 5: 'plain'}, NA, step(5), () => S().life === 3);
T('annotator', F, {2: 'annotator'}, {}, step(5), () => S().armor === 4);
T('redactor', F, {1: 'redactor'}, {}, null, () => E.fists() === 2);
T('margin_note', F, {5: 'margin_note'}, {}, () => E.press(), () => tile(5).sb === 1);
T('hexer', F, {5: 'hexer'}, {}, step(5), () => S().muteA === 1);
T('chorus', F, {5: 'chorus'}, {}, () => set(5, {age: 4}), () => E.strengthOf(5) === 4);
// Ascendants
T('giago', F, {5: 'giago'}, {}, then(big(5), step(5)), () => tile(5).sb === 2);
T('siege', F, {5: 'siege'}, {}, then(big(5), step(5)), () => tile(5).sb === 1);
T('redsteel', F, {5: 'redsteel', 2: 'redsteel'}, {}, then(big(5), step(5)), () => tile(2).sb === 1);
T('lightchaser', F, {1: 'heal', 0: 'lightchaser'}, {life: 3}, step(1), () => tile(0).sb === 1);
T('slayer', F, {5: 'plain:1', 2: 'slayer'}, {}, step(5), () => tile(2).sb === 3);
// Bastion
T('breaker', F, {5: 'breaker'}, {}, step(5), () => S().armor === 2);
T('tower_shield', F, {5: 'tower_shield'}, {}, null, () => E.strengthOf(5) === 5);
T('spiked_collar', F, {5: 'spiked_collar'}, {}, then(big(5), step(5)), () => S().armor === 2);
T('shell', F, {5: 'shell'}, {}, then(big(5), step(5)), () => tile(5).life === 7);
T('barrier', F, {5: 'barrier'}, {}, then(big(5), step(5)), () => tile(5).life === 9);
T('iron_maiden', F, {5: 'iron_maiden'}, {life: 2}, null, () => E.strengthOf(5) === 4);
T('iron_maiden', F, {5: 'iron_maiden'}, {}, null, () => E.strengthOf(5) === 2);
// Collision
T('medusa', F, {5: 'medusa'}, {}, null, () => E.strengthOf(5) === 5);
T('corner_boss', F, {1: 'corner_boss'}, {hero: 0}, null, () => E.strengthOf(1) === 4);
T('edge_rider', F, {2: 'edge_rider'}, {hero: 1}, step(2), () => S().armor === 2);
T('pit', F, {8: 'pit'}, {hero: 1, armor: 0}, step(2), () => S().life === 5);
T('wedge', F, {8: 'wedge'}, {hero: 0}, null, () => E.fists() === 2);
T('boulder', F, {8: 'boulder'}, {hero: 0}, step(1), () => tile(8).sb === 1);
T('gauntlet', F, {8: 'gauntlet'}, {hero: 1}, step(4), () => S().armor === 4);
// Frostborn
T('drowser', F, {5: 'drowser'}, {}, null, () => E.strengthOf(5) === 0);
T('drowser', F, {5: 'drowser'}, {}, () => set(5, {age: 3}), () => E.strengthOf(5) === 6);
T('stun', F, {5: 'stun'}, {}, then(big(5), step(5)), () => S().muteA === 1);
T('hunger', F, {5: 'hunger', 7: 'rest'}, NA, step(7), () => S().life === 5);
T('mammoth', F, {5: 'mammoth'}, {}, null, () => tile(5).life === 7 && tile(5).str === 2);
T('juggernaut', F, {5: 'juggernaut'}, {}, null, () => tile(5).life === 2 && E.strengthOf(5) === 6);
// Growers
T('seedling', F, {5: 'seedling', 7: 'rest'}, {}, step(7), () => tile(5).life === 4 && tile(5).mx === 4);
T('bramble', F, {2: 'bramble'}, NA, step(5), () => S().life === 5);
T('pavise', F, {0: 'pavise', 3: 'plain'}, {}, null, () => E.strengthOf(3) === 4);
T('hothouse', F, {5: 'hothouse'}, {}, null, () => E.strengthOf(5) === 4);
T('hothouse', F, {5: 'hothouse'}, {life: 3}, null, () => E.strengthOf(5) === 2);
// Legion
T('horn', F, {1: 'horn', 2: 'plain'}, {}, null, () => E.strengthOf(2) === 4 && E.strengthOf(1) === 2);
T('lone_wolf', F, {5: 'lone_wolf'}, {}, null, () => E.strengthOf(5) === 5);
T('lone_wolf', F, {5: 'lone_wolf', 2: 'plain'}, {}, null, () => E.strengthOf(5) === 2);
T('heymaey', F, {5: 'plain', 2: 'heymaey'}, {}, step(5), () => tile(2).sb === 1);
T('remembrance', F, {5: 'plain:1', 0: 'remembrance'}, {}, step(5), () => tile(0).sb === 1);
T('snowmasons', F, {5: 'snowmasons', 2: 'plain'}, {}, step(5), () => E.strengthOf(2) === 4);
// Menders
T('suntide', F, {5: 'suntide:1', 7: 'rest'}, {}, step(7), () => tile(5).life === 3);
T('burrower', F, {5: 'burrower'}, {}, then(big(5), step(5)), () => tile(5).life === 9);
T('pall_bearer', F, {5: 'plain:1', 2: 'pall_bearer:1'}, {}, step(5), () => tile(2).life === 3);
T('salt_sister', F, {5: 'salt_sister'}, {}, step(5), () => S().noHeal === 2);
T('stitch', F, {2: 'stitch:1', 5: 'plain'}, {}, step(5), () => tile(2).life === 3);
// Reedstalkers
T('fangs', F, {2: 'fangs', 5: 'rest'}, NA, step(5), () => S().dot === 1 && S().life === 5);
T('weakness', F, {5: 'weakness'}, {}, step(5), () => E.fists() === 2);
T('chiggers', F, {5: 'chiggers'}, {}, step(5), () => E.fists() === 2);
// Rotborn
T('eater', 'rotborn', {5: 'plain:1', 2: 'eater'}, {}, step(5), () => tile(2).sb === 1);
T('ursus', 'rotborn', {5: 'ursus'}, {}, then(big(5), step(5)), () => E.strengthOf(5) === 4);
T('scavenger', 'rotborn', {5: 'scavenger'}, {life: 2}, null, () => E.strengthOf(5) === 3);
T('scavenger', 'rotborn', {5: 'scavenger'}, {}, null, () => E.strengthOf(5) === 1);
// Thieves
T('mugger', F, {5: 'mugger'}, {}, step(5), () => S().used === true);
T('impostor', F, {5: 'impostor'}, {}, null, () => E.strengthOf(5) === 6);
T('shoplifter', F, {2: 'shoplifter', 5: 'rest'}, {}, step(5), () => E.fists() === 2);
T('spellbinder', F, {5: 'spellbinder'}, {}, () => E.press(), () => S().armor === 4);
T('loaded_dice', F, {5: 'loaded_dice'}, {armor: 7}, step(5), () => S().life === 4 && S().armor === 7);
// Second round
T('ghost', 'legion', {1: 'ghost'}, {}, null, () => E.fists() === 3);
T('hoarfrost', F, {5: 'hoarfrost'}, {used: true}, null, () => E.strengthOf(5) === 5);
T('glacier_giant', F, {5: 'glacier_giant'}, {}, then(big(5), step(5)), () => tile(5).cd === 1 && E.strengthOf(5) === 0);
T('glacier_giant', F, {5: 'glacier_giant'}, {}, null, () => E.strengthOf(5) === 5);
T('whiteout', F, {5: 'whiteout'}, {clock: 12}, null, () => E.strengthOf(5) === 4);
T('numbing', F, {5: 'numbing'}, {}, step(5), () => S().noArm === 1);
T('ice_crown', F, {5: 'ice_crown'}, {}, null, () => E.strengthOf(5) === 4);
T('ice_crown', F, {5: 'ice_crown'}, {armor: 3}, null, () => E.strengthOf(5) === 2);
T('bitter_herb', F, {1: 'heal', 0: 'bitter_herb'}, {life: 3, armor: 0}, step(1), () => { const a = S().life; E.scene(F, board({1: 'heal'}), cfg, {life: 3, armor: 0}); E.step(1); return S().life - a === 1; });
T('lucent_beam', F, {5: 'lucent_beam'}, {healedAt: 0, clock: 0}, null, () => E.strengthOf(5) === 4);
T('lucent_beam', F, {5: 'lucent_beam'}, {healedAt: 0, clock: 2}, null, () => E.strengthOf(5) === 2);
T('stargazer', F, {5: 'stargazer'}, {}, then(big(5), () => set(5, {elu: 0}), step(5)), () => tile(5).life === 9);
T('chaos', F, {5: 'chaos'}, {}, then(big(5), step(5)), () => S().hero !== 4);
T('slingshot', F, {8: 'slingshot'}, {hero: 0, armor: 0}, step(1), () => S().life === 5);
T('bandit', F, {5: 'bandit'}, {}, step(5), () => S().fl === 1 && E.fists() === 2);
T('quiet_fingers', F, {1: 'quiet_fingers'}, {}, () => E.press(), () => S().used && !S().armed);
T('informant', F, {2: 'informant', 5: 'rest'}, {}, step(5), () => tile(2).sb === 1);
for (const c of C) if (!results[c.id]) fails.push('no scene for: ' + c.id);
console.log(Object.keys(results).length, 'ideas,', Object.values(results).reduce((a, b) => a + b, 0), 'scenes passed,', fails.length, 'failed');
fails.forEach(f => console.log(' FAIL', f)); process.exit(fails.length ? 1 : 0);
