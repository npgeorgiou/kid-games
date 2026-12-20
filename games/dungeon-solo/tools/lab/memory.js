'use strict';
// What the player must keep count of in his head: a tile field a unit writes that is not drawn on the tile (drawn: kind, hearts, fists, armor) is that unit's memory.
// A unit that reads another unit's memory makes the player count what was copied or gathered by someone else (docs/design-rules.md, "Units, heroes and items").
// Usage: node memory.js <games> <id1,id2,...>   prints per unit: the memory it keeps, and the memory of other units it reads
const E = require('./engine.js');
const DRAWN = new Set(['kind', 'm', 'life', 'mx', 'str', 'sb', 'arm']);
const games = +process.argv[2], ids = process.argv[3].split(','), X = E.X(), owner = new WeakMap(), keeps = {}, reads = {};
let now = null;
const add = (map, id, v) => (map[id] = map[id] || new Set()).add(v);
const watch = t => new Proxy(t, {
  get: (o, p) => { if (now && typeof p === 'string' && !DRAWN.has(p) && p in o) { const w = (owner.get(o) || {})[p]; if (w && w !== now) add(reads, now, w + "'s " + p); } return o[p]; },
  set: (o, p, v) => { if (now && !DRAWN.has(p)) { const m = owner.get(o) || {}; m[p] = m[p] || now; owner.set(o, m); add(keeps, now, p); } o[p] = v; return true; }});
E.watch = watch;
// a monster's fists, the hero's fists and whether his items are on are drawn, so what they are built from is not counted by the player
for (const f of ['strengthOf', 'fists', 'passiveOn', 'activeOn']) { const g = E[f]; E[f] = (...a) => { const was = now; now = null; try { return g(...a); } finally { now = was; } }; }
// a hit a unit deals sets off every monster's hit hooks, each read for that monster
for (const f of ['strike']) { const g = E[f]; E[f] = (...a) => { const was = now; now = null; try { return g(...a); } finally { now = was; } }; }
const put = E.put; E.put = (...a) => { const t = put(...a); return t && watch(t); };
// a copied trick is looked up for whoever asks for it, so its reads count for the asker
for (const id of ids) for (const [name, f] of Object.entries(X[id])) {
  if (typeof f !== 'function') continue;
  X[id][name] = (...a) => { const was = now; now = name === 'copy' && now ? now : id; try { return f(...a.map(x => x && typeof x === 'object' && 'kind' in x && 'm' in x ? watch(x) : x)); } finally { now = was; } };
}
const bodies = Object.fromEntries(ids.map(i => [i, {life: 3, str: 2}]));
for (const who of Object.keys(E.HEROES)) for (let g = 1; g <= games; g++) E.play(who, g, {pool: ids, bodies, body: {life: 3, str: 2}, vanilla: false});
const list = s => s ? [...s].join(', ') : '-';
for (const id of ids) console.log(id.padEnd(10), 'keeps:', list(keeps[id]).padEnd(8), 'reads others:', list(reads[id]));
