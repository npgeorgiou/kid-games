'use strict';
// One scene per unit: its text, put on a small board, and what must come out. A miscoded ability fails here, before any simulation uses it.
// Cells: 0 1 2 / 3 4 5 / 6 7 8; the hero stands on 4 unless a scene says otherwise; "rest" is a tile that does nothing. Hero hits: fists 3 for Frostborn, 4 for Rotborn.
// Usage: node verify.js
const E = require('./engine.js'), U = require('./units.js'), rules = require('./rules.json');
const units = U.load();
const cfg = {pool: ['plain', ...units.map(u => u.id)], bodies: Object.fromEntries(units.map(u => [u.id, {life: 3, str: 2, ...u.body}])), body: {life: 3, str: 2}, vanilla: false};
const results = {}, fails = [];
const board = (m, hero = 4) => Array.from({length: 9}, (_, i) => i === hero ? 'hero' : m[i] || 'rest').join(',');
const S = () => E.state(), tile = i => S().tiles[i];
function T(unit, who, m, over, run, check) {
  if (!cfg.bodies[unit]) return;   // an idea that failed the lab tests and was taken out of the soup files
  try {
    E.scene(who, board(m, over.hero ?? 4), cfg, over); run && run(); const r = check();
    if (r !== true) throw new Error('got ' + JSON.stringify(r));
    results[unit] = (results[unit] || 0) + 1;
  } catch (e) { fails.push(unit + ': ' + e.message); }
}
const set = (i, o) => Object.assign(tile(i), o);
const step = to => () => E.step(to);
const NA = {armor: 0};   // hero with no armor, so hearts show every hit

// ---- Arcanists
T('lector', 'frostborn', {5: 'lector'}, {}, () => E.press(), () => S().used && !S().armed);
T('scribe', 'frostborn', {2: 'hive', 8: 'plain', 5: 'scribe'}, {}, null, () => E.ab(5) === 'hive');
T('apprentice', 'frostborn', {1: 'apprentice', 2: 'sister', 5: 'plain:1'}, {}, step(7), () => tile(5).life === 3);
T('bellringer', 'frostborn', {1: 'bellringer', 2: 'sister', 5: 'plain:1'}, {}, step(7), () => tile(5).life === 3);
T('siphon', 'frostborn', {1: 'siphon', 0: 'plain:1', 2: 'plain', 5: 'knife'}, {}, () => { set(5, {dir: 0}); E.step(5); }, () => tile(0).life === 3);
T('backlash', 'frostborn', {0: 'backlash', 2: 'plain', 5: 'knife'}, NA, () => { set(5, {dir: 0}); E.step(5); }, () => S().life === 5);
T('drought', 'frostborn', {0: 'drought', 5: 'shrine'}, {used: true}, step(5), () => S().used === true);
// ---- Menders
T('sister', 'frostborn', {1: 'sister', 0: 'plain:1'}, {}, step(7), () => tile(0).life === 2);
T('unyielding', 'frostborn', {5: 'unyielding:2'}, NA, step(5), () => tile(5) && tile(5).life === 1 && S().life === 4);
T('drinker', 'frostborn', {5: 'drinker'}, NA, () => { set(5, {life: 6, mx: 6}); E.step(5); }, () => tile(5).life === 5 && S().life === 4);
T('brightheart', 'frostborn', {0: 'brightheart', 1: 'sister', 2: 'plain:1'}, {}, step(7), () => E.strengthOf(0) === 3);
T('salt', 'frostborn', {0: 'salt', 1: 'sister', 2: 'plain:1'}, NA, step(7), () => S().life === 5);
T('tidewatcher', 'frostborn', {0: 'tidewatcher:1'}, {}, step(7), () => tile(0).life === 3);
T('warder', 'frostborn', {2: 'warder', 5: 'plain:1'}, NA, step(5), () => tile(5) && tile(5).life === 1 && S().kills === 1 && S().life === 4);
T('pilgrim', 'frostborn', {0: 'pilgrim', 2: 'plain:1', 5: 'gold'}, {}, step(5), () => tile(2).life === 2);
T('midwife', 'frostborn', {5: 'midwife', 2: 'plain:1', 8: 'plain:1'}, {}, step(5), () => tile(2).life === 3 && tile(8).life === 3);
T('shared_meal', 'menders', {5: 'shared_meal:1'}, {}, () => E.press(), () => tile(5).life === 3);
// ---- Legion
T('gang_up', 'frostborn', {2: 'gang_up', 8: 'plain', 5: 'rest'}, NA, step(5), () => S().life === 5);
T('quick', 'frostborn', {5: 'quick'}, {life: 2, armor: 0}, step(5), () => S().state === 'lost');
T('mass', 'frostborn', {5: 'mass', 2: 'plain', 8: 'plain'}, {}, null, () => E.strengthOf(5) === 2 && E.strengthOf(2) === 2);
T('pincer', 'frostborn', {5: 'pincer', 2: 'plain', 8: 'plain'}, NA, step(5), () => S().life === 3);
T('opportunist', 'frostborn', {6: 'opportunist'}, NA, step(7), () => S().life === 4);
T('sentry', 'frostborn', {3: 'sentry'}, NA, step(5), () => S().life === 4);
T('sentry', 'frostborn', {3: 'sentry'}, NA, step(1), () => S().life === 6);
T('skirmisher', 'frostborn', {5: 'plain:6', 2: 'skirmisher'}, NA, () => { set(5, {mx: 6}); E.step(5); }, () => S().life === 3);
T('rank', 'frostborn', {0: 'rank', 1: 'plain', 3: 'plain'}, {}, null, () => E.strengthOf(0) === 4);
T('pursuit', 'frostborn', {1: 'pursuit'}, NA, step(7), () => S().life === 5);
// ---- Bastion
T('thorn', 'frostborn', {5: 'thorn'}, NA, () => { set(5, {life: 6, mx: 6}); E.step(5); }, () => S().life === 3);
T('shield_pusher', 'frostborn', {5: 'shield_pusher:2'}, {}, null, () => E.strengthOf(5) === 2);
T('spikes', 'frostborn', {5: 'plain', 2: 'spikes'}, NA, () => { set(5, {life: 6, mx: 6}); E.step(5); }, () => S().life === 3);
T('guard', 'frostborn', {1: 'guard', 0: 'plain'}, {}, () => { E.step(7); }, () => tile(0).arm === 1);
T('guard', 'frostborn', {1: 'guard', 0: 'plain'}, {}, () => { set(0, {arm: 2}); E.step(7); }, () => tile(0).arm === 2);
T('anchor', 'collision', {1: 'anchor', 5: 'plain', 7: 'plain'}, {}, null, () => !E.targets().includes(1) && !E.targets().includes(0) && E.targets().includes(5));
T('aegis', 'frostborn', {5: 'aegis', 2: 'plain'}, {}, () => { set(2, {arm: 2}); }, () => E.strengthOf(5) === 2);
T('pillar', 'frostborn', {5: 'pillar'}, NA, step(5), () => tile(5).life === 2 && S().life === 6);
T('gatekeeper', 'thieves', {0: 'gatekeeper', 5: 'plain'}, {}, null, () => E.targets().every(i => E.near(4).includes(i)));
T('hammer', 'frostborn', {5: 'hammer'}, {}, () => { set(5, {str: 1}); E.step(5); }, () => S().armor === 3 && S().life === 6);
// ---- Ascendants
T('penance', 'frostborn', {0: 'penance', 5: 'plain', 2: 'plain', 8: 'plain'}, NA, step(5), () => S().life === 2);
T('fumes', 'frostborn', {0: 'fumes', 5: 'poison'}, NA, step(5), () => S().life === 4);
T('veil', 'frostborn', {2: 'veil', 5: 'knife'}, {}, () => { set(5, {dir: 0}); E.step(5); }, () => tile(2).life === 3);
T('ripen', 'frostborn', {5: 'ripen'}, {}, step(7), () => E.strengthOf(5) === 3);
T('mantle', 'rotborn', {5: 'mantle'}, {}, () => { set(5, {life: 9, mx: 9}); E.step(5); }, () => tile(5).life === 6);
T('tithe', 'frostborn', {2: 'tithe', 5: 'heal'}, {}, step(5), () => E.strengthOf(2) === 3);
T('aerial', 'frostborn', {5: 'aerial'}, NA, step(5), () => tile(5).life === 3 && S().life === 4);
T('tempered', 'rotborn', {5: 'tempered'}, {}, () => { set(5, {life: 9, mx: 9}); E.step(5); E.step(5); }, () => tile(5).life === 2);
T('shrine', 'frostborn', {5: 'gold'}, {}, () => { E.step(5); }, () => S().gold === 1);
T('shrine', 'frostborn', {0: 'shrine', 5: 'gold'}, {}, step(5), () => S().gold === 0);
T('cloister', 'rotborn', {0: 'cloister', 1: 'plain'}, {}, () => { set(1, {life: 9, mx: 9}); E.step(1); }, () => tile(1).life === 6);
// ---- Collision
T('knockback', 'frostborn', {5: 'knockback', 3: 'plain'}, {}, () => { set(5, {life: 6, mx: 6}); E.step(5); }, () => S().hero === 3 && tile(4).kind === 'plain');
T('pinner', 'frostborn', {1: 'pinner'}, {hero: 0}, () => { set(1, {life: 9, mx: 9}); E.step(1); }, () => S().life === 4 && S().armor === 5);
T('crusher', 'frostborn', {5: 'crusher'}, {}, () => { set(5, {life: 9, mx: 9}); E.step(5); }, () => tile(5).life === 7);
T('anvil', 'frostborn', {1: 'anvil', 5: 'plain'}, NA, () => { set(5, {life: 9, mx: 9}); E.step(5); }, () => S().life === 3);
T('squeeze', 'frostborn', {1: 'squeeze', 3: 'plain', 5: 'plain', 7: 'plain'}, {life: 10, armor: 0}, () => { set(5, {life: 9, mx: 9}); E.step(5); }, () => S().life === 7);
T('substitution', 'frostborn', {4: 'substitution', 5: 'plain'}, {hero: 3}, () => { set(4, {life: 9, mx: 9}); E.step(4); }, () => tile(5).kind === 'substitution' && tile(4).kind === 'plain');
T('cornerstone', 'frostborn', {8: 'cornerstone', 1: 'plain'}, {hero: 0, armor: 0}, () => { set(1, {life: 9, mx: 9}); E.step(1); }, () => S().life === 3);
T('ambusher', 'frostborn', {0: 'ambusher', 4: 'plain'}, {hero: 1, armor: 0}, () => { set(4, {life: 9, mx: 9}); E.step(4); }, () => S().life === 3);
T('eddy', 'frostborn', {0: 'eddy'}, {}, step(5), () => S().hero === 4);
T('crossfire', 'collision', {0: 'crossfire', 1: 'plain', 2: 'plain'}, NA, () => { E.press(); E.fire(1); E.fire(2); }, () => S().life === 7);
// ---- Thieves
T('pickpocket', 'thieves', {0: 'pickpocket', 5: 'gold'}, {}, step(5), () => S().gold === 1);
T('pickpocket', 'thieves', {5: 'gold'}, {}, step(5), () => S().gold === 2);
T('cutpurse', 'frostborn', {5: 'cutpurse'}, {gold: 3}, step(5), () => S().gold === 2);
T('mimic', 'frostborn', {5: 'mimic'}, {}, null, () => E.strengthOf(5) === 3);
T('tollkeeper', 'frostborn', {6: 'tollkeeper'}, {gold: 0}, null, () => !E.options().some(o => o.to === 7));
T('tollkeeper', 'frostborn', {6: 'tollkeeper'}, {gold: 1}, step(7), () => S().gold === 0 && S().hero === 7);
T('hoarder', 'frostborn', {0: 'hoarder', 5: 'gold'}, {gold: 3}, step(5), () => S().gold === 3);
T('skim', 'frostborn', {2: 'skim', 5: 'gold'}, {}, step(5), () => S().gold === 0 && E.strengthOf(2) === 3);
T('sneak', 'frostborn', {5: 'sneak'}, NA, () => { set(5, {life: 9, mx: 9}); E.step(5); }, () => S().life === 2);
T('looter', 'frostborn', {5: 'looter'}, {gold: 2}, step(5), () => S().gold === 1);
T('embezzler', 'frostborn', {5: 'embezzler'}, {}, step(5), () => S().kills === 1);
// ---- Rotborn
T('primordium', 'frostborn', {5: 'primordium', 2: 'plain'}, {}, step(5), () => E.strengthOf(2) === 4 && tile(2).life === 6);
T('furnace', 'frostborn', {1: 'furnace', 0: 'plain:1'}, {}, step(7), () => E.strengthOf(1) === 4 && S().kills === 1);
T('avenger', 'frostborn', {2: 'avenger', 5: 'plain'}, NA, step(5), () => S().life === 2);
T('scab', 'frostborn', {5: 'scab:1'}, {}, null, () => E.strengthOf(5) === 2);
T('frenzy', 'frostborn', {5: 'frenzy:1'}, {}, null, () => E.strengthOf(5) === 4);
T('blight', 'frostborn', {0: 'blight', 5: 'plain', 2: 'heal'}, {life: 3, armor: 0}, () => { E.step(5); E.step(2); }, () => S().life === 1 || S().life === 3);
T('finisher', 'frostborn', {5: 'finisher'}, {life: 2}, () => { set(5, {str: 3}); E.step(5); }, () => S().armor === 0);
T('wake', 'frostborn', {0: 'wake', 5: 'plain'}, {}, step(5), () => S().armor === 2);
T('fuse', 'frostborn', {2: 'fuse', 5: 'plain'}, {}, step(5), () => S().kills === 2);
T('fuse', 'frostborn', {2: 'fuse'}, {}, null, () => E.strengthOf(2) === 5);
T('bonecrier', 'frostborn', {0: 'bonecrier', 5: 'plain'}, NA, step(5), () => S().life === 3);
// ---- Reedstalkers
T('stinger', 'frostborn', {0: 'stinger'}, {}, null, () => E.fists() === 2);
T('rust', 'frostborn', {0: 'rust', 5: 'plain'}, {armor: 1}, step(5), () => S().life === 4);
T('poisoner', 'frostborn', {5: 'poisoner'}, NA, () => { set(5, {life: 9, mx: 9}); E.step(5); }, () => S().life === 3 && S().dot === 2);
T('spore', 'frostborn', {5: 'spore', 2: 'plain'}, NA, () => { E.step(5); E.step(2); }, () => S().life === 1);
T('envy', 'frostborn', {5: 'envy'}, {}, null, () => E.strengthOf(5) === 2);
T('censor', 'collision', {0: 'hero', 1: 'censor'}, {}, null, () => E.fists() === 3);
T('frail', 'frostborn', {0: 'frail', 5: 'armor'}, {armor: 3}, step(5), () => S().armor === 7);
T('tangle', 'frostborn', {6: 'tangle'}, {}, step(7), () => S().clock === 2);
T('twin', 'frostborn', {5: 'twin'}, NA, () => { set(5, {life: 9, mx: 9}); E.step(5); }, () => S().life === 2);
T('burr', 'frostborn', {6: 'burr'}, {}, step(7), () => S().armor === 4);
// ---- Frostborn family
T('thaw', 'frostborn', {0: 'thaw:1'}, {}, step(7), () => tile(0).life === 2);
T('sleeper', 'frostborn', {2: 'sleeper'}, {}, null, () => E.strengthOf(2) === 0);
T('sleeper', 'frostborn', {2: 'sleeper'}, {}, step(1), () => E.strengthOf(2) === 6);
T('slow_giant', 'frostborn', {5: 'slow_giant'}, NA, () => { set(5, {life: 9, mx: 9}); E.step(5); }, () => E.strengthOf(5) === 7);
T('shatter', 'frostborn', {5: 'shatter'}, NA, step(5), () => S().life === 2);
T('floe', 'frostborn', {5: 'floe'}, {}, step(5), () => tile(5).life === 7);
T('aloof', 'frostborn', {5: 'aloof'}, {}, step(5), () => tile(5).life === 3);
T('frostbound', 'frostborn', {0: 'frostbound', 5: 'sleeper'}, {}, step(5), () => tile(5).life === 3);
T('titan', 'legion', {1: 'plain', 3: 'plain', 5: 'titan'}, {}, null, () => E.strengthOf(5) === 0);
T('titan', 'frostborn', {5: 'titan'}, {}, null, () => E.strengthOf(5) === 9);
T('rime', 'frostborn', {5: 'rime'}, {}, () => { set(5, {life: 9, mx: 9}); E.step(5); }, () => S().rime === 1);
// ---- Growers
T('rooted', 'rotborn', {5: 'rooted', 2: 'plain', 8: 'plain'}, {}, () => { set(5, {life: 9, mx: 9}); E.step(5); }, () => tile(5).life === 7);
T('snare', 'collision', {0: 'snare', 5: 'plain'}, {}, null, () => E.targets().length === 0);
T('zealot', 'frostborn', {5: 'zealot', 0: 'zealot'}, {}, null, () => E.strengthOf(5) === 4 && E.strengthOf(0) === 2);
T('gall', 'frostborn', {5: 'gall', 2: 'plain:1'}, {}, () => { set(5, {life: 9, mx: 9}); E.step(5); }, () => tile(2).life === 2);
T('kudzu', 'frostborn', {5: 'kudzu'}, {armor: 0}, null, () => E.strengthOf(5) === 4);
T('kudzu', 'frostborn', {5: 'kudzu'}, {}, null, () => E.strengthOf(5) === 2);
T('mulch', 'frostborn', {0: 'mulch', 5: 'plain', 2: 'plain:1'}, {}, step(5), () => tile(2).life === 2);
T('hive', 'frostborn', {5: 'hive', 0: 'plain', 1: 'plain'}, {}, null, () => E.strengthOf(5) === 3);
T('provoke', 'frostborn', {2: 'provoke', 5: 'plain'}, {}, null, () => !E.legal(5) && E.legal(2) && E.legal(1));
T('thicket', 'frostborn', {1: 'thicket', 2: 'plain', 5: 'knife'}, {}, () => { set(5, {dir: 0}); E.step(5); }, () => tile(2).life === 3);
T('pollen', 'frostborn', {1: 'pollen', 0: 'plain', 2: 'plain:2'}, {}, null, () => E.strengthOf(0) === 4 && E.strengthOf(2) === 2);
const tested = new Set(Object.keys(results)), want = units.filter(u => !rules[u.id]).map(u => u.id);
const newer = new Set(require('./candidates.js').map(c => c.id)), missing = want.filter(id => !tested.has(id) && !newer.has(id));   // the newer ideas have their scenes in verify2.js
if (missing.length) fails.push('no scene for: ' + missing.join(', '));
console.log(Object.values(results).reduce((a, b) => a + b, 0), 'scenes passed,', fails.length, 'failed');
fails.forEach(f => console.log(' FAIL', f));
process.exit(fails.length ? 1 : 0);
