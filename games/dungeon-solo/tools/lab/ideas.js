'use strict';
// The units of the families: one file per family in families/<family>.js, exporting h => ({<unit id>: {name, text, body, interacts, ...hooks}}). Each key is a unit id; the engine calls the hook that fits the moment (see engine.js: hook sites).
// Hook signatures: str(i, s, t) strength; aura(i, o) strength bonus to tile i from touching o; hit(c, i, lost, hit) it hit the hero; anyHit(c, j, i, lost) any monster hit him;
// take(at, d, src, t) damage it takes; die(c, at, t, by) it died; any(c, o, at, t, by) any monster died; tick(c, i) time passed; near(c, k, to) the hero stepped onto `to` touching k;
// step(c, k, to) the hero stepped anywhere; leave(c, p, from) he stepped away from a tile touching p; hitby(c, to, dealt) his fist hit it; nearHit(c, o, to, dealt) his fist hit a monster touching o;
// gain(j, stat, n) the hero gained life or armor; used(c, j) he used his active; fists(f, j) his fists; pierce(i) its hit ignores armor;
// made(c, o, at) a monster was put onto the board at `at`; names(i, at, t) the kinds the refill at `at` must be (t: the random tile it would have been) (family rule 13); copy(i) the trick it uses instead of its own (rule 17); hits(o, to) extra hits of the monster at `to` touching o;
// healed(o, j, n) monster j was healed n; nearTake(o, at, d, src) damage a monster touching o takes (return the new amount); left(c, o, from) the hero left `from` (any monster hears it); blowOn(o, to, b) the hero's fists on the monster at `to` (return the new amount);
// boost(o, i) strength bonus to monster i from o anywhere on the board; pierceAll(o) every monster's hit ignores the hero's armor; jam(o, at, kind) the tool tile at `at` touching o hurts the hero instead;
// armorOff(o) armor of the hero that does not count against hits; supply(o, at, stat, n) what the supply tile at `at` gives (return the new amount); ticks: extra times time passes when the hero steps onto a tile touching it; start(at) it was just put onto the board.
// A family file's unit has: name, text (what it does), note (the units it interacts with and why, and when to kill it), body ({life, str}, optional), interacts ([{with, short, reason}]: A's effect changes what B reads; short is a few words for the arrow, reason is "makes B hit harder"), and the hooks above.
// h = {S, near, mon, T, ab, up, touchesHero, E}.
const fs = require('fs'), path = require('path');
module.exports = E => {
  // memory.js sets E.watch to see which tile fields a unit reads and writes; units reach tiles only through T
  const S = E.S, near = E.near, mon = E.isMonster, ab = E.ab, T = i => E.watch && S().tiles[i] ? E.watch(S().tiles[i]) : S().tiles[i], up = (t, n, cap) => { t.sb = Math.min(cap, t.sb + n); };
  const touchesHero = i => near(i).includes(S().hero);
  const dir = path.join(__dirname, 'families'), out = {};
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.js')).sort()) {
    const units = require(path.join(dir, f))({S, near, mon, T, ab, up, touchesHero, E});
    for (const [id, u] of Object.entries(units)) out[id] = {...u, fam: f.slice(0, -3)};
  }
  return out;
};
