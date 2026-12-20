'use strict';
// The units of the families: one file per family in families/<family>.js, exporting h => ({<unit id>: {name, text, body, interacts, ...hooks}}). Each key is a unit id; the engine calls the hook that fits the moment (see engine.js: hook sites).
// Hook signatures: str(i, s, t) strength; aura(i, o) strength bonus to tile i from touching o; hit(c, i, lost, hit) it hit the hero; anyHit(c, j, i, lost) any monster hit him;
// take(at, d, src, t) damage it takes; die(c, at, t, by) it died; any(c, o, at, t, by) any monster died; tick(c, i) time passed; near(c, k, to) the hero stepped onto `to` touching k;
// step(c, k, to) the hero stepped anywhere; leave(c, p, from) he stepped away from a tile touching p; hitby(c, to, dealt) his fist hit it; nearHit(c, o, to, dealt) his fist hit a monster touching o;
// gain(j, stat, n) the hero gained life or armor; used(c, j) he used his active; fists(f, j) his fists; pierce(i) its hit ignores armor.
// A family file's unit has: name, text (what it does, naming the units it interacts with), body ({life, str}, optional), interacts ([{with, reason}]: A's effect changes what B reads, with the reason "makes B hit harder"), and the hooks above.
// h = {S, near, mon, T, up, touchesHero, E}.
const fs = require('fs'), path = require('path');
module.exports = E => {
  const S = E.S, near = E.near, mon = E.isMonster, T = i => S().tiles[i], up = (t, n, cap) => { t.sb = Math.min(cap, t.sb + n); };
  const touchesHero = i => near(i).includes(S().hero);
  const dir = path.join(__dirname, 'families'), out = {};
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.js')).sort()) {
    const units = require(path.join(dir, f))({S, near, mon, T, up, touchesHero, E});
    for (const [id, u] of Object.entries(units)) out[id] = {...u, fam: f.slice(0, -3)};
  }
  return out;
};
