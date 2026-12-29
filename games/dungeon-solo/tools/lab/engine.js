'use strict';
// The lab: the page's rules without pictures, so thousands of games run in seconds, plus the abilities of the monster ideas.
// 1. One number: a hero or a monster has only fists (field life): what he hits with and what he can lose; drawn as fists. The hero has armor on top, lost first.
// 2. Limits: the hero's fists and armor (limitOf: Bastion has his own) and every monster's fists stop at CAP, the boss at BOSS_CAP. Heroes' names, icons and kinds, and lines are read from the page; sizes, tile odds and texts of this version are here.
// 3. An ability hangs on one hook: harm, strike, tick, step hooks, death hooks, heal hooks; each unit's text is quoted at its code. A hero's bonus fists only hit; they are never lost and never keep him alive.
// Time: every hero action that is a step or a hit counts as one time passing; a step onto a tile touching a Tangle counts as one more per Tangle.
// SECTION: NUMBERS -- this version's sizes, and what is read from the page
const fs = require('fs'), vm = require('vm'), path = require('path');
const PAGE = fs.readFileSync(path.join(__dirname, '..', '..', 'dungeon-solo.html'), 'utf8');
const between = (a, b) => PAGE.slice(PAGE.indexOf('// SECTION: ' + a), PAGE.indexOf('// SECTION: ' + b));
const ctx = vm.createContext({Path2D: class {}, URLSearchParams});
const P = vm.runInContext('const params = new URLSearchParams("");' + between('NUMBERS', 'RULES') + ';({HEROES, POISON, KILLS_FOR_BOSS, LINES})', ctx);
const {HEROES, POISON, KILLS_FOR_BOSS, LINES} = P;
const CAP = 5, BOSS = 5, BOSS_ARMOR = 5, BOSS_CAP = 7, BASTION = {life: 3, armor: 10}, ACTIVE_KILLS = 10;   // BASTION: his own limits; ACTIVE_KILLS: the active is ready again after every so many counted kills
// the chance a refilled tile is each of these; the rest of the chance is a monster
const TILE_ODDS = {heal: 0.08, armor: 0.08, food: 0.08, cloak: 0.08, keg: 0.03, fire: 0.03, bolt: 0.03, knife: 0.04, dynamite: 0.02, gold: 0.08, shrine: 0.02, rest: 0.05, poison: 0.04};
const BLASTS = {keg: 2, fire: 2, bolt: 2, knife: 2, dynamite: 2}, SUPPLIES = {heal: ['life', 2], food: ['life', 1], armor: ['armor', 2], cloak: ['armor', 1]};
// each hero's fists and armor at the start, and his texts where the page's do not fit this version
const START = {
  frostborn: {life: 5, armor: 5, kind: 'aim', passive: 'Rest ground gives you 1 fist.', active: 'Tap a touching monster: you hit it, and it does not hit back.'},
  arcanists: {life: 5, armor: 5, passive: 'Powder kegs, fireballs, lightning, knives and dynamite you use work twice: the second time after the new tiles have come.', active: 'Tap any tile that is not a monster, anywhere: you get its effect, and a new tile comes in its place.'},
  menders: {life: 4, armor: 4, passive: 'Healing tiles give you 1 more fist.', active: 'You refill your fists.'},
  legion: {life: 5, armor: 5, kind: 'aim', passive: 'You have 1 more fist for each monster touching you.', active: 'Tap a touching monster: you hit it. If it dies, tap one touching you: you hit again.'},
  bastion: {life: 3, armor: 4, kind: 'aim', passive: 'You never have more than 3 fists, but can have 10 armor. Armor tiles give you double armor, and anything that gives you fists also gives you double that much armor.', active: 'Tap a touching monster: you hit it with the armor you have above 5 instead of your fists.'},
  collision: {life: 5, armor: 5, passive: 'You also hit the tile behind your target. Damage tiles are triggered this way.'},
  thieves: {life: 5, armor: 5, active: 'Step onto any tile, not only a touching one. On a monster nothing hits back.'},
  rotborn: {life: 5, armor: 5, passive: 'A poison tile works like dynamite.', active: 'Tap any monster but the boss: it takes 1 damage for each monster on the board.'},
  reedstalkers: {life: 5, armor: 5, kind: 'aim', passive: 'No rest ground: every rest ground is a damage tile instead.', active: 'Tap a fireball or knife, then the tile it should point at.'},
  devourers: {life: 5, armor: 0, kind: 'aim', passive: 'You have no armor. Killing a monster that had 2 fists gives you 1 fist.', active: 'Eat a monster touching you, not the boss: you get its fists, and can hold more than 5.'},
};
for (const [k, {life, armor, ...texts}] of Object.entries(START)) Object.assign(HEROES[k], {start: {life, armor}}, texts);
const CORNERS = [0, 2, 6, 8];
const ODDS = Object.entries(TILE_ODDS);
const ROWS = i => [(i / 3 | 0) * 3, (i / 3 | 0) * 3 + 1, (i / 3 | 0) * 3 + 2], COLS = i => [i % 3, i % 3 + 3, i % 3 + 6];

// SECTION: STATE -- the board and what is on it
let S, HERO, cfg, rnd, rnd2, X = {};   // X: the hooks of the newer ideas (ideas.js), by unit id
// answered: the hooks some unit of this game's families has; no other is asked for (Mirror has every hook, but only passes on what others have)
let answered = new Set();
function configure(config) { cfg = config; const fams = new Set(cfg.pool.map(k => X[k] && X[k].fam)); answered = new Set(Object.keys(X).filter(k => fams.has(X[k].fam) && k !== 'mirror').flatMap(k => Object.keys(X[k]))); }
const hook = (i, name, ...a) => { if (!answered.has(name)) return undefined; const x = X[ab(i)]; return x && x[name] ? x[name](...a) : undefined; };   // rnd: the board's dice (refills); rnd2: the abilities' dice, apart so that boards stay the same with and without a unit
function seeded(a) {   // fork: dice that will roll the same from here on, for a look ahead
  const roll = () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  roll.fork = () => seeded(a); return roll;
}
const NONE = Object.freeze([]);
const NEAR = [...Array(9)].map((_, i) => Object.freeze([i - 3, i + 3, i % 3 ? i - 1 : -1, i % 3 < 2 ? i + 1 : -1].filter(j => j >= 0 && j < 9))), near = i => NEAR[i] || NONE;
const toward = (at, dir) => [at - 3, at + 3, at % 3 ? at - 1 : -1, at % 3 < 2 ? at + 1 : -1][dir] ?? -1;
const exists = j => j >= 0 && j < 9;
const lineFrom = (at, dir) => { const out = []; for (let j = toward(at, dir); exists(j); j = toward(j, dir)) out.push(j); return out; };
const aims = (kind, at) => [0, 1, 2, 3].filter(d => kind === 'knife' ? exists(toward(at, d)) : lineFrom(at, d).length === 2);
const pickOf = list => list[rnd() * list.length | 0];
// one shape for every tile; m: a monster. kind is the unit's id ('plain' in a without-run); ab() says whose ability it has
let UID = 0;   // each tile and monster gets its own id, so a page can tell a new tile from one it has seen
// a monster: mx is the most fists it has now (healing stops there), raw the same before the limit
const blank = kind => ({id: ++UID, kind, m: false, life: 0, mx: 0, raw: 0, arm: 0, was: 0, dir: -1, age: 0, f: 0, surv: 0});
function body(kind, life = (cfg.bodies[kind] || cfg.body).life) {
  return {...blank(cfg.vanilla ? 'plain' : kind), m: true, life, mx: life, raw: life, birth: life};   // birth: its fists when it came
}
function tile(kind, at) {
  if (kind === 'boss') return {...blank(kind), m: true, life: BOSS, mx: BOSS, raw: BOSS, arm: BOSS_ARMOR, armMax: BOSS_ARMOR};
  if (cfg.pool.includes(kind)) return body(kind);
  const t = blank(kind);
  if (kind === 'knife' || kind === 'fire') aim(t, at);
  return t;
}
// a knife or fireball points from its own tile onto the board, at a monster if it can
function aim(t, at) { const all = aims(t.kind, at), hits = all.filter(d => lineFrom(at, d).slice(0, t.kind === 'knife' ? 1 : 2).some(j => isMonster(j))); t.dir = pickOf(hits.length ? hits : all); }
// the chance of each kind of tile (cfg.tileOdds, else TILE_ODDS); the rest of the chance is a monster
const tileOdds = () => cfg.tileOdds ? Object.entries(cfg.tileOdds) : ODDS;
function fresh(at) {
  if (cfg.odds) return freshByShare(at);
  let r = rnd();
  for (const [kind, odds] of tileOdds()) if ((r -= odds) < 0) return kind === 'fire' && !aims('fire', at).length ? fresh(at) : tile(kind, at);
  const kind = pickMonster(rnd());
  return X[kind] && X[kind].only && !X[kind].only(at) ? fresh(at) : tile(kind);   // a unit that appears only in some places (only(at)) is drawn again elsewhere
}
// The human test page's refill, pure chance: 1. a monster by the monsters' chance. 2. Which one: by the shares. 3. When the drawn unit may not stand here, the tile is not a monster: the shares are never bent by what fits.
function freshByShare(at) {
  const chance = 1 - tileOdds().reduce((n, [, o]) => n + o, 0);
  let kind = chance > 1e-6 && rnd() < chance ? pickMonster(rnd()) : null;
  if (kind && !fits(at).includes(kind)) kind = chance > 1 - 1e-6 && fits(at).length ? pickMonster(rnd(), fits(at)) : null;   // only monsters may come: another unit takes its place
  return kind ? tile(kind) : freshTile(at);
}
const fits = at => cfg.pool.filter(k => !(X[k] && X[k].only) || X[k].only(at));   // the units that may stand on this tile
// a unit by its share (cfg.odds, else the unit's odds, else equal); kinds: the ones allowed
function pickMonster(u, kinds = cfg.pool) {
  const w = kinds.map(k => cfg.odds ? cfg.odds[k] : (X[k] && X[k].odds) || 1);
  let r2 = u * w.reduce((a, b) => a + b, 0); for (let k = 0; k < w.length; k++) if ((r2 -= w[k]) < 0) return kinds[k]; return kinds[kinds.length - 1];
}
function freshTile(at) {   // a tile that is not a monster, by the tile chances
  const odds = tileOdds().filter(([kind]) => kind !== 'fire' || aims('fire', at).length); let all = odds.reduce((a, [, o]) => a + o, 0), r = rnd() * all;
  if (all < 1e-6) return tile('rest', at);   // every tile set to 0%
  for (const [kind, o] of odds) if ((r -= o) < 0) return tile(kind, at);
  return tile(odds[odds.length - 1][0], at);
}
// the first board: cfg.startMonsters monsters on random tiles (each where it may stand), the other tiles not monsters; without it every tile is a refill
function firstBoard() {
  if (cfg.startMonsters === undefined) { for (let i = 0; i < 9; i++) S.tiles[i] = i === S.hero ? null : fresh(i); return; }
  const spots = [...Array(9).keys()].filter(i => i !== S.hero); let left = cfg.startMonsters;
  for (let k = spots.length - 1; k > 0; k--) { const j = rnd() * (k + 1) | 0; [spots[k], spots[j]] = [spots[j], spots[k]]; }   // Fisher-Yates shuffle
  if (cfg.odds) {   // by share, always as many as asked: the monsters are drawn first, then the other tiles are laid again and again until every drawn unit may stand (Hoarder: some gold), as in rejection sampling
    const mine = spots.slice(0, left), rest = spots.slice(left), drawn = mine.map(() => pickMonster(rnd()));
    const place = kind => {   // on the free tile fewest units may stand on: the rest stay for the others
      const at = mine.filter(j => !S.tiles[j] && fits(j).includes(kind)).sort((a, b) => fits(a).length - fits(b).length)[0];
      if (at !== undefined) S.tiles[at] = tile(kind); return at !== undefined;
    };
    for (let k = 0, all = false; !all && k < (rest.length ? 300 : 1); k++) {
      for (const at of mine) S.tiles[at] = null; for (const at of rest) S.tiles[at] = freshTile(at);
      all = drawn.map(place).every(Boolean);
    }
    for (const at of mine) if (!S.tiles[at] && fits(at).length) S.tiles[at] = tile(pickMonster(rnd(), fits(at)));   // a drawn unit that can never stand here (no room for gold, gold at 0%): another takes its place
  }
  else for (const at of spots) {
    const kinds = fits(at);
    S.tiles[at] = left > 0 && kinds.length ? (left--, tile(pickMonster(rnd(), kinds))) : null;
  }
  for (const at of spots) if (!S.tiles[at]) S.tiles[at] = freshTile(at);
}
const isMonster = i => { const t = S.tiles[i]; return !!t && t.m; };
const monsters = () => { const out = []; for (let i = 0; i < 9; i++) if (S.tiles[i] && S.tiles[i].m) out.push(i); return out; };
// whose ability a monster has: its own kind
function ab(i) {
  const t = S.tiles[i], cp = X[t.kind] && X[t.kind].copy && X[t.kind].copy(i); if (cp) return cp;   // a copier (family rule 17) uses the trick it copied
  return t.kind;
}
const absent = name => !cfg.pool.includes(name);   // a unit that is not in this game: nothing to look for
const owners = name => absent(name) ? NONE : monsters().filter(i => ab(i) === name);
const has = name => { if (absent(name)) return false; for (let i = 0; i < 9; i++) if (S.tiles[i] && S.tiles[i].m && ab(i) === name) return true; return false; };
const touching = (i, name) => absent(name) ? NONE : near(i).filter(j => isMonster(j) && ab(j) === name);
// Arcanists, Apprentice: every number in the ability of a touching monster is 1 higher; Bellringer: a trigger of a touching monster fires twice
const N = (i, n) => n + touching(i, 'apprentice').length;
const reps = i => 1 + touching(i, 'bellringer').length;
const clone = s => ({...s, tiles: s.tiles.map(t => t && {...t})});
// the hero's passive and active are his two items (always held); three more slots are empty on level 1
const passiveOn = () => !has('pickpocket') && !has('censor') && !(S.muteP > 0) && !monsters().some(j => hook(j, 'muteP', j)), activeOn = () => !has('lector') && !has('censor') && !(S.muteA > 0) && !monsters().some(j => hook(j, 'muteA', j));
const newTurn = (to = -1, from = -1) => ({emptied: [], to, from, hit: false});

const freshState = who => ({tiles: [], hero: 4, who, life: Math.min(HERO.life, limitOf(who, 'life')), armor: Math.min(HERO.armor, limitOf(who, 'armor')), gold: 0, armed: false, aim: false, rampage: false, firstTap: null, uses: 1, kills: 0, deaths: 0, bossCame: false,
  state: 'play', sneak: false, idle: 0, sim: false, clock: 0, dot: 0, noHeal: 0, rime: 0, vuln: 0, taken: 0, lifeLost: 0, moves: 0, muteP: 0, muteA: 0, chill: 0, band: 0});   // band: the fists he has from monsters touching him (Legion)
function start(who, seed, config) {
  configure(config); rnd = seeded(seed); rnd2 = seeded(seed + 7777);
  HERO = HEROES[who].start;
  S = freshState(who);
  firstBoard(); settle();   // settle: what the monsters give each other counts from the first look
  return S;
}
// a scene for tests: codes like the page's ?board=; "hero" for the hero's cell, "kind:life" for a wounded monster
function scene(who, codes, config, over = {}) {
  configure(config); rnd = seeded(1); rnd2 = seeded(2); HERO = HEROES[who].start;
  S = freshState(who);
  codes.split(',').forEach((code, i) => {
    const [kind, life] = code.split(':');
    if (kind === 'hero') { S.hero = i; S.tiles[i] = null; return; }
    S.tiles[i] = tile(kind, i); if (life) { const t = S.tiles[i]; t.life = t.birth = +life; t.mx = Math.max(t.mx, t.life); t.raw = Math.max(t.raw, t.life); }
  });
  S.tiles.forEach((t, i) => { if (t && (t.kind === 'knife' || t.kind === 'fire')) S.tiles[i] = tile(t.kind, i); });
  Object.assign(S, over); settle(); return S;
}

// the event log for the human test page: each event with the board right after it (event sourcing: the page replays them one by one); off in look-aheads
const snap = () => ({...S, log: undefined, tiles: S.tiles.map(t => t && {...t})});
let actor = -1;   // the monster whose turn of time is running (-1: the hero is acting)
function log(type, data) { if (S.log && !S.sim) S.log.push(Object.assign({type, by: actor < 0 ? S.hero : actor, turn: actor >= 0}, data, {board: snap()})); }   // turn: it comes from a monster's own turn of time

// SECTION: HERO -- hits on the hero, healing, gold
function wound(n, opts) {
  const eff = opts && opts.pierce || S.rime > 0 ? 0 : Math.max(0, S.armor - owners('rust').length - monsters().reduce((n, j) => n + (hook(j, 'armorOff', j) || 0), 0));
  const removed = Math.min(eff, opts && opts.hammer ? Math.max(n, 2) : n), left = Math.max(0, n - removed);
  S.armor -= removed; S.life = Math.max(0, S.life - left); S.taken += removed + left; S.lifeLost += left;
  if (!S.life) S.state = 'lost';
  return removed + left;
}
const direct = n => { if (!(n > 0 && S.state === 'play')) return 0; const lost = wound(n); log('hurtHero', {n: lost}); return lost; };   // a price or an effect on the hero: armor first, no monster's hit
const limitOf = (who, stat) => who === 'bastion' ? BASTION[stat] : who === 'devourers' && stat === 'armor' ? 0 : CAP;   // the most fists or armor a hero can hold
const capOf = stat => (passiveOn() || S.who === 'devourers' ? limitOf(S.who, stat) : CAP) + (stat === 'life' ? S.band : 0);   // the same now: a passive that is off sets no limit but Devourers' never having armor; Legion's extra fists come on top
// Legion's passive: a fist for each monster touching him, for as long as it does. As with Phalanx, losing them never takes his last fist
function band() {
  if (S.state !== 'play') return; const n = S.who === 'legion' && passiveOn() ? near(S.hero).filter(isMonster).length : 0;
  if (n !== S.band) { S.life = Math.max(1, S.life + n - S.band); S.band = n; }
}
function gain(stat, amount) {
  if (stat === 'gold') { S.gold += amount; if (amount > 0) log('gain', {stat, n: amount}); for (const i of owners('pilgrim')) for (let r = 0; r < reps(i); r++) wounded().forEach(j => healM(j, N(i, 1))); return amount; }
  if (stat === 'life' && S.noHeal > 0) return 0;
  if (stat === 'armor') amount = Math.max(0, amount - (amount > 0 ? owners('frail').length : 0));
  if (stat === 'armor' && S.noArm > 0) return 0;
  const n = Math.max(0, Math.min(capOf(stat), S[stat] + amount) - S[stat]); S[stat] += n; if (n > 0) log('gain', {stat, n}); if (n > 0 && (stat === 'life' || stat === 'armor')) for (const j of monsters()) hook(j, 'gain', j, stat, n);
  if (stat === 'life' && S.who === 'bastion' && passiveOn()) gain('armor', amount * 2);
  if (stat === 'life' && n) for (const i of owners('shared_meal')) for (let r = 0; r < reps(i); r++) healM(i, n);
  return n;
}
// fists a monster has from where it stands (extra), from a touching monster (lifeAura) or from one anywhere (lifeBoost); the boss has 1 more in a full line. Losing them never kills, the monster keeps 1
const extraLife = i => (hook(i, 'extra', i) || 0) + (S.tiles[i].kind === 'boss' && LINES.some(l => l.includes(i) && l.every(isMonster)) ? 1 : 0) + near(i).filter(isMonster).reduce((n, o) => n + (hook(o, 'lifeAura', i, o) || 0), 0) + monsters().reduce((n, o) => n + (hook(o, 'lifeBoost', o, i) || 0), 0);
const mostOf = t => t.kind === 'boss' ? BOSS_CAP : (X[t.kind] && X[t.kind].cap) || CAP;   // the most fists a monster can have: its own cap if it has one
function settle() {
  S.tiles.forEach((t, i) => { if (t && (t.kind === 'knife' || t.kind === 'fire') && aims(t.kind, i).length && !aims(t.kind, i).includes(t.dir)) aim(t, i); if (t) dress(i); });   // a swap moved it: it points onto the board from where it stands
  for (const i of monsters()) {
    const t = S.tiles[i], d = extraLife(i) - (t.xl || 0); if (!d) continue;
    t.xl = (t.xl || 0) + d; t.raw += d; const mx = Math.min(mostOf(t), t.raw); t.life = Math.max(1, t.life + mx - t.mx); t.mx = mx;
  }
  band(); cleared();
}
// the level is won when the boss has come and no monster is left, the boss included
function cleared() { if (S.state === 'play' && S.bossCame && !monsters().length) S.state = 'won'; }
// a monster gains n fists for good, up to the limit; one at the limit but hurt gets lost ones back
function grow(i, n) { const t = S.tiles[i]; for (let k = 0; k < n; k++) { if (t.raw < mostOf(t)) { t.raw++; t.mx++; } t.life = Math.min(t.mx, t.life + 1); } }
const wounded = () => monsters().filter(j => S.tiles[j].life < S.tiles[j].mx);
const corner = () => CORNERS.includes(S.hero), middle = () => S.hero === 4, edge = () => !corner() && !middle();
// what the hero hits for: his fists and his passive's bonus, less Chill, at least 1; an armed active changes it, with no limit
function fists() {
  let f = S.life;
  for (const j of monsters()) f = hook(j, 'fists', f, j) ?? f;
  return Math.max(1, f);
}
function power() { const f = fists(); return (S.armed || S.aim) && S.who === 'bastion' ? Math.max(1, S.armor - CAP) : f; }

// SECTION: MONSTERS -- hits, damage taken, healing
const strengthOf = i => S.tiles[i].life;   // a monster hits with the fists it has

// a monster's hit on the hero, the numbers after what stands on the board; returns what the hero lost
function strike(c, i, n, how) {   // how: 'magic' when it is thrown (the page draws it)
  if (S.state !== 'play') return 0;
  const a = ab(i); let hit = n;
  if (a === 'finisher' && S.life < strengthOf(i)) hit *= 2;                                                            // double while the hero has fewer fists than its strength
  if (a === 'sneak' && !S.tiles[i].f && hit > 0) { hit += N(i, 2); S.tiles[i].f = 1; }                                  // Sneak: its first hit deals 2 more
  if (hit > 0) hit += touching(S.hero, 'anvil').length + S.vuln;                                                 // Anvil: 1 more from every hit; Spore: 1 more until the level ends
  let lost = wound(hit, {pierce: a === 'pinner' && corner() || !!hook(i, 'pierce', i) || monsters().some(j => hook(j, 'pierceAll', j)), hammer: a === 'hammer'});
  if (hit > 0) log('struck', {from: i, n: lost, how});
  if (hit > 0) {
    if (S.state === 'play') {
      if (a === 'rime') S.rime = 2;                                                                                    // armor is 0 until time has passed twice
      if (a === 'cutpurse') S.gold = Math.max(0, S.gold - 1);
      if (a === 'drinker') healM(i, lost);                                                                             // the damage it deals heals it by the same amount
      if (a === 'slow_giant') S.tiles[i].f = 1;
      hook(i, 'hit', c, i, lost, hit);
      for (const j of monsters()) hook(j, 'anyHit', c, j, i, lost);
    }
  }
  return lost;
}
// healing of a monster: up to its fists; returns the fists healed
function healM(i, n) {
  const t = S.tiles[i]; if (!t || !t.m || n <= 0 || t.life <= 0) return 0;
  const h = Math.min(n, t.mx - t.life); if (!h) return 0; t.life += h; S.healedAt = S.clock; t.elu = S.clock; log('mheal', {at: i, h});
  for (const o of monsters()) hook(o, 'healed', o, i, h);
  for (const s of owners('salt')) for (let r = 0; r < reps(s); r++) direct(N(s, 1));                                      // each time a monster is healed the hero takes 1
  return h;
}
// damage to a monster tile: what each defence takes off; returns the fists it lost. src: fist | tool | active
function harm(c, at, n, src) {
  const t = S.tiles[at]; if (!t || !t.m) return 0;
  const a = ab(at); t.was = t.life; let d = n;
  if (d <= 0) return 0;
  if (src === 'tool' && (a === 'veil' || touching(at, 'thicket').length)) return 0;                                    // Veil, Thicket: tools do nothing
  if (src !== 'tool' && a === 'aerial') return 0;                                                                      // only tools can kill it
  if (a === 'aloof' && S.deaths === 0) return 0;                                                                       // it cannot be hit until another monster has died
  if (has('frostbound') && strengthOf(at) === 0) return 0;                                                             // a monster with strength 0 takes no damage
  if (a === 'pillar') d = 1;
  if (X[a] && X[a].take) d = X[a].take(at, d, src, t);
  for (const o of near(at)) if (isMonster(o) && d > 0) d = hook(o, 'nearTake', o, at, d, src) ?? d;
  if (d <= 0) return 0;
  if (src === 'fist' && a === 'mantle') d = Math.min(d, 3);
  let less = 0;
  if (src === 'fist') for (const cl of owners('cloister')) if (cl !== at && (ROWS(cl).includes(at) || COLS(cl).includes(at))) less += N(cl, 1);   // Cloister: monsters in its row or column take 1 less
  if (a === 'rooted') less += Math.min(N(at, 2), near(at).filter(isMonster).length);                                   // Rooted: 1 less for each monster touching it, up to 2
  if (a === 'tempered') less += Math.min(3, t.surv);                                                                    // Tempered: each survived hit makes it take 1 less, up to 3
  d = Math.max(1, d - less);                                                                                            // a hit that lands takes at least 1
  const taken = Math.min(t.arm, d); t.arm -= taken; d -= taken;                                                         // its armor goes first (the boss)
  if (d > 0 && t.life - d <= 0) {
    const w = near(at).find(j => isMonster(j) && ab(j) === 'warder' && j !== at);
    if (w !== undefined) { kill(c, w, 'other'); return 0; }                                                             // Warder: the hit is cancelled and it dies instead
    if (a === 'unyielding' && !t.f) { t.f = 1; d = t.life - 1; }                                                        // Unyielding: survives its first deadly hit with 1 fist
  }
  t.life -= d; if (d + taken > 0) log('hurt', {at, d, src}); if (d > 0 && t.life > 0) { t.surv++; hook(at, 'struck', at); }   // struck: a unit that survives a hit
  return d;
}
function hurt(c, list, n, src) {
  if (!list.length) return;
  c.hit = true;
  const hits = list.map(h => ({at: h.at, d: harm(c, h.at, n, src)}));
  hits.filter(h => h.d && S.tiles[h.at] && S.tiles[h.at].life <= 0).forEach(h => kill(c, h.at, 'hero'));
}

const gainUse = () => { S.uses++; log('gain', {stat: 'active', n: 1}); };   // one more use of the hero's active

// SECTION: DEATHS -- what a death sets off
function kill(c, at, by) {
  const t = S.tiles[at]; if (!t || !t.m) return;
  S.tiles[at] = null; if (at !== c.to) c.emptied.push(at); log('die', {at, kind: t.kind});
  S.deaths++; if (t.kind !== 'boss' && by === 'hero' && !(X[t.kind] && X[t.kind].uncounted)) { S.kills++; if (S.kills % ACTIVE_KILLS === 0) gainUse(); }   // only the hero's own kills count, toward the boss and the active
  if (S.who === 'devourers' && passiveOn() && by === 'hero' && t.was === 2) gain('life', 1);                           // Devourers: a monster that had 2 fists before the blow that kills it gives 1 fist
  if (S.state !== 'play') return;
  const a = t.kind;
  for (const v of owners('avenger')) if (near(v).includes(at)) for (let r = 0; r < reps(v); r++) strike(c, v, strengthOf(v));    // Avenger: a touching monster dies, it hits the hero at once for its strength
  for (const b of owners('bonecrier')) for (let r = 0; r < reps(b); r++) direct(N(b, 1));                               // Bonecrier: each time a monster dies, the hero takes 1
  for (const w of owners('wake')) for (let r = 0; r < reps(w); r++) S.armor = Math.max(0, S.armor - N(w, 1));            // Wake: the hero loses 1 armor
  if (has('blight')) S.noHeal = 2;                                                                                      // Blight: no healing until time has passed twice
  if (by === 'hero') for (const p of owners('penance')) for (let r = 0; r < reps(p); r++) direct(near(at).filter(isMonster).length);   // Penance: 1 for each monster still touching the dead one's tile
  if (a === 'shatter') direct(N(at, 2));                                                                        // Shatter: the hero takes 2
  if (a === 'spore') S.vuln += 1;                                                                                       // Spore: 1 more from every monster hit until the level ends
  if (a === 'looter') S.gold = Math.max(0, S.gold - 1);
  for (const m of owners('mulch')) for (let r = 0; r < reps(m); r++) near(at).filter(isMonster).forEach(j => healM(j, N(m, 1)));   // Mulch: when a monster dies, each monster touching it is healed 1
  if (a === 'midwife') near(at).filter(isMonster).forEach(j => healM(j, 99));            // Midwife: each touching monster is healed to full
  if (X[a] && X[a].die) X[a].die(c, at, t, by);
  for (const o of monsters()) hook(o, 'any', c, o, at, t, by);
  for (const f of owners('fuse')) if (near(f).includes(at)) kill(c, f, 'other');                                         // Fuse: it dies at once when a touching monster dies
  cleared();
}

// SECTION: TIME -- what happens each time passes
function tick(c, present = new Set(S.tiles.filter(t => t && t.m))) {   // present: the monsters on the board when time began to pass; only they act
  S.clock++; if (S.noHeal > 0) S.noHeal--; if (S.rime > 0) S.rime--; if (S.muteP > 0) S.muteP--; if (S.muteA > 0) S.muteA--; if (S.chill > 0) S.chill--; if (S.noArm > 0) S.noArm--;
  if (S.dot > 0 && S.state === 'play') { direct(1); S.dot--; }                                                          // Poisoner: 1 each time passes
  for (let i = 0; i < 9 && S.state === 'play'; i++) {
    const t = S.tiles[i]; if (!t || !t.m || !present.has(t)) continue;
    t.age++; const a = ab(i);
    for (let r = 0; r < reps(i); r++) {
      if (a === 'thaw') healM(i, N(i, 1));
      else if (a === 'sister') near(i).filter(isMonster).forEach(j => healM(j, N(i, 1)));
      else if (a === 'squeeze' && middle() && near(4).every(isMonster)) direct(N(i, 1));
      else if (a === 'ambusher' && edge() && near(i).includes(S.hero)) direct(N(i, 1));
      else if (a === 'eddy') swapHero(c, i);
      if (X[a] && X[a].tick) { actor = i; const before = S.tiles.map((t, j) => t && t.m ? t.life : null); X[a].tick(c, i); const grew = S.tiles.map((t, j) => t && t.m && t === S.tiles[j] && before[j] !== null && t.life > before[j] ? j : -1).filter(j => j >= 0); if (grew.length) log('grow', {by: i, at: grew}); actor = -1; }
    }
  }
  settle();
}
// Eddy and Knockback: the hero's tile swaps places with another tile
function swapHero(c, i, to) {
  const hr = S.hero, row = (hr / 3 | 0), cand = to === undefined ? near(hr).filter(j => (j / 3 | 0) === row) : [to];
  const ok = cand.filter(j => S.tiles[j] && swappable(j)); if (!ok.length) return;
  const j = ok.length > 1 ? ok[rnd2() * ok.length | 0] : ok[0];
  S.tiles[hr] = S.tiles[j]; S.tiles[j] = null; S.hero = j; swapped(c);
}
const swappable = j => !(has('anchor') && (ab(j) === 'anchor' || touching(j, 'anchor').length));   // Anchor: it and the monsters touching it cannot be swapped
function swapped(c) { for (const x of owners('crossfire')) for (let r = 0; r < reps(x); r++) direct(N(x, 1)); }

// SECTION: TILES -- what a tile that is not a monster does
const GIVES = {gold: 1, poison: POISON};   // fists, gold, fists lost; BLASTS and SUPPLIES hold the other tiles' amounts
const amountOf = kind => BLASTS[kind] ?? (SUPPLIES[kind] ? SUPPLIES[kind][1] : GIVES[kind]);
function setAmount(kind, n) { if (kind in BLASTS) BLASTS[kind] = n; else if (kind in SUPPLIES) SUPPLIES[kind][1] = n; else GIVES[kind] = n; }   // the human test page
function effect(c, t, at) {
  if ((t.kind === 'food' || t.kind === 'heal') && monsters().some(o => hook(o, 'poisonFood', o))) t = {...t, kind: 'poison'};   // Poisoner: small and big healing tiles are poison
  if (t.kind in SUPPLIES) { const stat = SUPPLIES[t.kind][0]; let m = supplied(t.kind); for (const o of monsters()) m = hook(o, 'supply', o, at, stat, m, t.kind) ?? m; gain(stat, m); }
  else if (blastOf(t.kind)) blast(c, t.kind, at, t.dir);
  else if (t.kind === 'rest') gain('life', supplied('rest'));
  else if (t.kind === 'gold') {
    const g = has('shrine') ? 0 : GIVES.gold + (S.who === 'thieves' && passiveOn() ? 1 : 0);                              // Shrine: a gold tile gives no gold
    gain('gold', Math.max(0, g + (t.g || 0)));   // t.g: gold a Hoarder added to this tile
  }
  else if (t.kind === 'shrine') { if (!has('drought')) gainUse(); }
  else if (t.kind === 'poison') wound1(damageOf('poison'));
}
// what a healing, armor or rest tile gives this hero: Bastion double armor, Menders 1 more fist, Frostborn 1 fist from rest ground
function supplied(kind) { if (kind === 'rest') return S.who === 'frostborn' && passiveOn() ? 1 : 0; const [stat, n] = SUPPLIES[kind], on = passiveOn(); return stat === 'armor' ? n * (on && S.who === 'bastion' ? 2 : 1) : n + (on && S.who === 'menders' ? 1 : 0); }
function wound1(n) { if (!(n > 0)) return; S.life = Math.max(0, S.life - n); S.taken += n; S.lifeLost += n; if (!S.life) S.state = 'lost'; log('hurtHero', {n}); }   // the page's poison takes fists, not armor
// the damage tile a tile works as; null: it hits no monster. Rotborn's passive: poison works as dynamite
const blastOf = kind => kind in BLASTS ? kind : kind === 'poison' && S.who === 'rotborn' && passiveOn() ? 'dynamite' : null;
function reach(kind, at, dir) {
  kind = blastOf(kind);
  const all = [...Array(9).keys()], hit = at2 => ({at: at2, from: at});
  if (kind === 'dynamite') return all.filter(j => j !== at && isMonster(j)).map(hit);
  if (kind === 'fire') return lineFrom(at, dir).filter(isMonster).map(hit);
  if (kind === 'knife') { const j = toward(at, dir); return exists(j) && isMonster(j) ? [hit(j)] : []; }
  const out = near(at).filter(isMonster).map(hit);
  if (kind === 'bolt') for (const h of out) out.push(...near(h.at).filter(j => j !== at && isMonster(j) && !out.some(o => o.at === j)).map(j => ({at: j, from: h.at})));
  return out;
}
const uses = () => S.who === 'arcanists' && passiveOn() ? 2 : 1;   // how many times a tile that hits monsters works
// the damage a tile does each time it works: to each monster it hits, or for poison to the hero; 0 if it does none
const damageOf = kind => blastOf(kind) ? BLASTS[blastOf(kind)] : kind === 'poison' ? GIVES.poison + owners('fumes').length : 0;
// a damage tile the hero uses: it works at once; Arcanists: once more after the new tiles have come (endTurn)
function blast(c, kind, at, dir) { blastOnce(c, kind, at, dir); for (let r = 1; r < uses(); r++) (c.again ||= []).push([kind, at, dir]); }
const triggers = (kind, at, dir) => (kind === 'fire' ? lineFrom(at, dir) : kind === 'knife' ? [toward(at, dir)] : []).filter(j => S.tiles[j] && blastOf(S.tiles[j].kind));   // a fireball or knife sets off the damage tiles it hits
function blastOnce(c, kind, at, dir) {
  const set = triggers(kind, at, dir);
  log('blast', {kind, at, dir, hits: [...reach(kind, at, dir), ...set.map(j => ({at: j, from: at}))]});
  if (kind === 'fire' || kind === 'knife') {                                                                            // Backlash: each fireball or knife costs 1 fist; Siphon: it heals the monsters touching it
    for (const b of owners('backlash')) for (let r = 0; r < reps(b); r++) wound1(N(b, 1));
    for (const s of owners('siphon')) for (let r = 0; r < reps(s); r++) near(s).filter(isMonster).forEach(j => healM(j, N(s, 2)));
  }
  if (monsters().some(o => near(o).includes(at) && hook(o, 'jam', o, at, kind))) { direct(1); return; }   // a tool turned against the hero
  hurt(c, reach(kind, at, dir), damageOf(kind), 'tool');
  for (const o of monsters()) if (hook(o, 'backfire', o)) direct(damageOf(kind));   // Saboteur: the tool hurts the hero too
  for (const j of set) { const t = S.tiles[j]; if (!t || S.state !== 'play') continue; S.tiles[j] = null; c.emptied.push(j); blastOnce(c, t.kind, j, t.dir); }   // each works once from its own place and is used up
}

// SECTION: PLAY -- steps, buttons, taps
function legal(to) {
  if (!S.tiles[to]) return false;
  if (S.gold < near(to).filter(j => isMonster(j) && ab(j) === 'tollkeeper').length) return false;                       // Tollkeeper: 1 gold to step onto a tile touching it
  if (isMonster(to) && ab(to) !== 'provoke' && near(to).some(j => isMonster(j) && ab(j) === 'provoke')) return false;  // Provoke: no hit on any other monster touching it
  if (isMonster(to) && !hook(to, 'taunt', to) && near(S.hero).some(j => isMonster(j) && hook(j, 'taunt', j))) return false;   // taunt: a hero touching a Guard hits a Guard first
  return true;
}
function arrive(c, to) {                                                                                                // everything that happens as the hero steps onto `to`
  for (const k of near(to)) if (isMonster(k)) {
    const a = ab(k), t = S.tiles[k];
    if (a === 'sleeper') t.f = 1;                                                                                       // Sleeper wakes
    if (a === 'tollkeeper') S.gold--;
    if (a === 'burr') S.armor = Math.max(0, S.armor - N(k, 1));                                                         // Burr: 1 less armor
    if (a === 'gang_up') for (let r = 0; r < reps(k); r++) near(to).filter(j => j !== k && isMonster(j)).forEach(() => strike(c, k, N(k, 1)));   // Gang-up: each other monster touching that tile hits him for 1
    if (a === 'opportunist' && !isMonster(to)) for (let r = 0; r < reps(k); r++) strike(c, k, strengthOf(k));           // Opportunist: stepping onto a tile that is not a monster
  }
  for (const k of monsters()) hook(k, 'step', c, k, to);
  for (const k of owners('sentry')) if (k !== to && (ROWS(k).includes(to))) for (let r = 0; r < reps(k); r++) strike(c, k, strengthOf(k));   // Sentry: a tile in its row
}
// he now stands on `to`: each touching monster that acts when he steps next to it
function beside(c, to) { for (const k of near(to)) if (isMonster(k)) hook(k, 'near', c, k, to); }
function step(to) {
  const from = S.hero, c = newTurn(to, from), rampage = S.armed && S.who === 'legion', ticks = 1 + near(to).filter(j => isMonster(j) && ab(j) === 'tangle').length + near(to).filter(isMonster).reduce((n, j) => n + ((X[ab(j)] || {}).ticks || 0), 0);
  settle(); S.aim = S.rampage = false; S.firstTap = null; c.emptied.push(from); S.moves++;
  const sneaking = S.sneak; S.sneak = false;
  let killed = false;
  const t = S.tiles[to];
  if (!t.m) {                                                                                                           // the tile he steps on works first, then the monsters that act on his step
    S.tiles[to] = null; S.hero = to; log('move', {from, to}); band(); effect(c, t, to); band(); if (S.state !== 'play') return;
    arrive(c, to); if (S.state !== 'play') return;
    beside(c, to); if (S.state !== 'play') return;
    for (const i of owners('tidewatcher')) healM(i, 99);                                                                // Tidewatcher: heals fully when the hero steps onto a tile that is not a monster
    leave(c, from);
    if (S.state !== 'play') return;
  } else {
    arrive(c, to);
    if (S.state !== 'play') return;
    const a = ab(to), frozen = S.armed && S.who === 'frostborn', sneak = sneaking;
    if (a === 'quick' && !frozen && !sneak) strike(c, to, strengthOf(to));                                                                   // Quick: it hits him before his hit
    if (S.state !== 'play') return;
    let blow = power();
    const fists = blow, behind = 2 * to - from, through = () => {   // Collision: the same hit lands on the tile behind the one he hit: a monster is hurt, a damage tile goes off and is used up
      const b = S.tiles[behind]; if (S.who !== 'collision' || !passiveOn() || !near(to).includes(behind) || !b || S.state !== 'play') return;
      if (b.m) hurt(c, [{at: behind, from: to}], fists, 'behind'); else if (blastOf(b.kind)) { S.tiles[behind] = null; c.emptied.push(behind); blast(c, b.kind, behind, b.dir); }
    };
    if (X[a] && X[a].blow) blow = X[a].blow(blow, to);
    for (const o of monsters()) blow = hook(o, 'blowOn', o, to, blow) ?? blow;
    if (a === 'floe') blow = Math.max(0, blow - 2);                                                                     // Floe: his fists are 2 less in the fight with it
    let hits = a === 'twin' ? 2 : 1;
    for (const o of near(to)) if (isMonster(o)) hits += hook(o, 'hits', o, to) || 0;
    S.armed = false;
    t.was = t.life;
    const back = strengthOf(to);   // both hit at the same time: it hits with the fists it had before his hit
    const dealt = harm(c, to, blow, 'fist'); c.hit = true;
    if (a !== 'quick' && !frozen && !sneak) for (let h = 0; h < hits; h++) strike(c, to, back);
    if (S.state !== 'play') return;
    if (a === 'knockback' && S.tiles[to] && S.tiles[to].life > 0 && !frozen && !sneak) { const behind = 2 * from - to; if (near(from).includes(behind)) swapHero(c, to, behind); }   // Knockback: when it hits the hero, the hero's tile swaps with the tile opposite it
    if (a === 'pincer') { const side = (x, y) => isMonster(x) && isMonster(y); const [u, d, l, r] = [to - 3, to + 3, to % 3 ? to - 1 : -1, to % 3 < 2 ? to + 1 : -1]; if ((exists(u) && exists(d) && side(u, d)) || (exists(l) && exists(r) && side(l, r))) direct(N(to, 1)); }
    if (blow > 0) fistTriggers(c, to, dealt);
    if (S.state !== 'play') return;
    killed = blow > 0 && dealt > 0 && S.tiles[to] && S.tiles[to].life <= 0;
    if (!killed) { c.emptied = c.emptied.filter(at => at !== from); through(); if (S.state !== 'play') return; if (!S.tiles[to]) c.emptied.push(to); endTurn(c, ticks); return; }
    kill(c, to, 'hero'); S.hero = to; log('move', {from, to}); band(); through(); if (S.state !== 'play') return; beside(c, to);
    if (S.state !== 'play') return;
    leave(c, from);
  }
  if (S.state === 'won') return;
  endTurn(c, ticks);
  if (killed && rampage && S.state === 'play' && near(S.hero).some(isMonster)) S.aim = S.rampage = true;   // Legion: the second strike is from his new tile, at what touches him once the board is full again
}
function leave(c, from) { for (const p of monsters()) { if (near(p).includes(from)) hook(p, 'leave', c, p, from); hook(p, 'left', c, p, from); } for (const p of owners('pursuit')) if (near(p).includes(from)) for (let r = 0; r < reps(p); r++) strike(c, p, N(p, 1)); }   // Pursuit: the hero steps away from a tile touching it
// what a fist hit on a monster sets off
function fistTriggers(c, to, dealt) {
  const a = ab(to), t = S.tiles[to];
  hook(to, 'hitby', c, to, dealt);
  for (const o of near(to)) if (isMonster(o)) hook(o, 'nearHit', c, o, to, dealt);
  for (const s of touching(to, 'spikes')) for (let r = 0; r < reps(s); r++) direct(N(s, 1));                            // Spikes
  for (const s of touching(to, 'skirmisher')) for (let r = 0; r < reps(s); r++) strike(c, s, N(s, 1));                  // Skirmisher
  for (const g of owners('cornerstone')) if (corner()) for (let r = 0; r < reps(g); r++) direct(N(g, 1));               // Cornerstone
  if (a === 'slow_giant') t.f = 0;                                                                                      // Slow giant: strong again after the hero hits it
  if (a === 'gall') { const w = near(to).filter(isMonster).find(j => S.tiles[j].life < S.tiles[j].mx); if (w !== undefined) healM(w, N(to, 1)); }   // Gall: a touching monster is healed 1
  if (a === 'substitution' && t.life > 0) {                                                                             // Substitution: it swaps with the monster touching it on the opposite side from the hero
    const opp = 2 * to - S.hero;
    if (exists(opp) && near(to).includes(opp) && isMonster(opp) && swappable(opp) && swappable(to)) { [S.tiles[to], S.tiles[opp]] = [S.tiles[opp], S.tiles[to]]; swapped(c); }
  }
}
function endTurn(c, ticks) {
  if (S.state !== 'play') return;
  const present = new Set(S.tiles.filter(t => t && t.m));                                                                // a monster refilled now came after the hero's move: it does not act in this time
  finish(c); c.emptied = [];                                                                                             // the tile left behind is refilled at once, then time passes
  for (const again of c.again || []) if (S.state === 'play') { blastOnce(c, ...again); finish(c); c.emptied = []; }     // Arcanists' second time, on the board with its new tiles
  if (ticks === undefined) ticks = c.hit ? 1 : 0;                                                                        // an active: time passes if it hit
  for (let k = 0; k < ticks && S.state === 'play'; k++) tick(c, present);
  finish(c);
}
function finish(c) {
  if (S.state === 'play') for (const at of c.emptied) {
    if (S.sim) { S.tiles[at] = null; continue; }                                                                        // a look ahead does not know the refilled tile
    if (S.kills >= KILLS_FOR_BOSS && !S.bossCame) { S.bossCame = true; S.tiles[at] = tile('boss', at); }
    else { const t = fresh(at), named = monsters().map(j => hook(j, 'names', j, at, t)).find(k => k && k.length); S.tiles[at] = !named ? t : tile(named.every(k => cfg.pool.includes(k)) ? pickMonster(rnd2(), named) : named[rnd2() * named.length | 0], at); late(at); dress(at); }
    log('appear', {at});   // family rule 13: a standing monster names the refill's kind
    made(c, at);
  }
  settle();
}
// once the boss has come, no healing, armor, gold or damage tile comes any more: rest ground instead
function late(at) { const k = S.tiles[at].kind; if (S.bossCame && (k in BLASTS || k in SUPPLIES || k === 'gold')) S.tiles[at] = tile('rest', at); }
// Reedstalkers' passive: a rest ground is a damage tile instead, by the damage tiles' own chances; which one, a look ahead does not know
function dress(at) {
  if (S.who !== 'reedstalkers' || S.tiles[at].kind !== 'rest' || S.sim || !passiveOn()) return;
  const odds = tileOdds().filter(([k]) => k in BLASTS && (k !== 'fire' || aims('fire', at).length)), all = odds.reduce((n, [, o]) => n + o, 0); let r = rnd2() * all;
  const pick = odds.find(([, o]) => (r -= o) < 0); S.tiles[at] = tile(pick ? pick[0] : 'keg', at);
}
// a random pick of the monsters' turn; the player's preview must not tell it: -1 there, unless only one is possible
const chance = list => list.length === 1 ? list[0] : S.secret ? -1 : list[rnd2() * list.length | 0];
// a monster put onto the board, by the refill or by a unit (family rule 16): what reacts to a new monster
function made(c, at) { if (!isMonster(at)) return; hook(at, 'start', at); for (const o of monsters()) if (o !== at) hook(o, 'made', c, o, at); }
// family rule 16: a killed unit comes back onto the tile the hero just left (it is no longer refilled)
function put(c, at, kind) { if (S.sim || S.tiles[at]) return; const k = c.emptied.indexOf(at); if (k >= 0) c.emptied.splice(k, 1); S.tiles[at] = tile(kind, at); made(c, at); return S.tiles[at]; }

// the human test page: the player changes hero in the middle of a game; fists, armor, gold and kills stay
function switchHero(who) {
  if (S.band) { S.life = Math.max(1, S.life - S.band); S.band = 0; }   // the extra fists are Legion's
  HERO = HEROES[who].start; Object.assign(S, {who, uses: Math.max(1, S.uses), armed: false, aim: false, rampage: false, firstTap: null, life: Math.min(S.life, limitOf(who, 'life')), armor: Math.min(S.armor, limitOf(who, 'armor'))}); settle();
}
// what the hero hits for on a board that is not the one in play (a replayed moment)
function powerOf(board) { const keep = S; S = board; try { return power(); } finally { S = keep; } }
// the human test page: the board after the hero's move and the time that passes with it, without the move happening. S.sim: new tiles are unknown; S.secret: random picks of the monsters are not told
function preview(to, aiming) { const keep = S; S = clone(S); S.sim = S.secret = true; try { if (aiming) fire(to); else step(to); return snap(); } finally { S = keep; } }
const HITS = ['frostborn', 'legion', 'bastion'];   // their active is a hit on a touching monster: a step onto it with S.armed on
const turns = i => ['fire', 'knife'].includes(S.tiles[i].kind) ? aims(S.tiles[i].kind, i).filter(d => d !== S.tiles[i].dir) : [];   // the other ways a fireball or knife can point
function targets() {
  const h = S.hero, all = [...Array(9).keys()].filter(i => S.tiles[i]);
  if (S.rampage) return near(h).filter(isMonster);
  if (HITS.includes(S.who)) return near(h).filter(i => isMonster(i) && legal(i));
  if (S.who === 'arcanists') return all.filter(i => !isMonster(i));
  if (S.who === 'collision') { if (has('snare')) return []; return S.firstTap === null ? all.filter(i => swappable(i) && near(i).some(j => S.tiles[j] && swappable(j))) : near(S.firstTap).filter(j => S.tiles[j] && swappable(j)); }
  if (S.who === 'thieves') return has('gatekeeper') ? near(h).filter(i => S.tiles[i]) : all;
  if (S.who === 'reedstalkers') return S.firstTap === null ? all.filter(i => turns(i).length) : turns(S.firstTap).map(d => toward(S.firstTap, d));
  if (S.who === 'devourers') return near(h).filter(i => isMonster(i) && S.tiles[i].kind !== 'boss');
  if (S.who === 'rotborn') return all.filter(i => isMonster(i) && S.tiles[i].kind !== 'boss');
  return [];
}
function press() {
  const H = HEROES[S.who], c = newTurn();
  if (S.rampage) { S.aim = S.rampage = false; return; }                                                                  // Legion: no second strike
  if (S.aim) { S.aim = false; S.firstTap = null; return; }
  if (!S.uses || !activeOn()) return;                                                                                    // none left, or frozen
  if (H.kind === 'aim') { S.aim = true; return; }
  S.uses--;
  for (const j of monsters()) hook(j, 'used', c, j);
  if (S.who === 'menders') gain('life', capOf('life'));
}
function fire(cell) {
  const c = newTurn(), t = S.tiles[cell], was = S.rampage;
  if ((S.who === 'collision' || S.who === 'reedstalkers') && !was && S.firstTap === null) { S.firstTap = cell; return; }
  S.aim = S.rampage = false;
  if (was) { hurt(c, [{at: cell, from: S.hero}], power(), 'fist'); endTurn(c); return; }
  S.uses--;
  for (const j of monsters()) hook(j, 'used', c, j);
  if (!activeOn()) { S.firstTap = null; return; }
  if (HITS.includes(S.who)) { S.armed = true; step(cell); return; }
  if (S.who === 'thieves') { S.sneak = true; step(cell); return; }
  if (S.who === 'arcanists') { S.tiles[cell] = null; c.emptied.push(cell); effect(c, t, cell); }
  if (S.who === 'collision') { const a = S.firstTap; S.firstTap = null; [S.tiles[a], S.tiles[cell]] = [S.tiles[cell], S.tiles[a]]; swapped(c); }
  if (S.who === 'reedstalkers') { const a = S.firstTap; S.firstTap = null; S.tiles[a].dir = aims(S.tiles[a].kind, a).find(d => toward(a, d) === cell); log('turn', {at: a}); }
  if (S.who === 'rotborn') hurt(c, [{at: cell, from: S.hero}], monsters().length, 'active');
  if (S.who === 'devourers') { const n = t.was = t.life; kill(c, cell, 'hero'); S.life += n; log('gain', {stat: 'life', n}); c.hit = true; }   // eaten: its fists are his, past the limit
  endTurn(c);
}

// SECTION: PLAYER -- the plain look-ahead player of tools/simulate.py, on this engine
const value = () => {
  if (S.state === 'lost') return -1000; if (S.state === 'won') return 1000;
  let v = S.life * 3 + S.armor * 2 + S.kills * 6 + S.gold * 0.1 + S.uses * 0.5;
  for (let i = 0; i < 9; i++) if (isMonster(i)) v -= Math.max(1, S.tiles[i].life + S.tiles[i].arm) * 1.2 + (S.tiles[i].kind === 'boss' ? 2 : 0);
  return v;
};
let judge = value;   // what a board is worth to the hero when Shuffler looks ahead: the plain count, or what the smart player learned (worth.js)
function move(o) {
  const kills = S.kills;
  if (o.press) press();
  if (o.fire !== undefined) { if (!S.aim) press(); for (const t of [].concat(o.fire)) fire(t); }
  if (o.to !== undefined) step(o.to);
  S.idle = S.kills > kills ? 0 : S.idle + 1;
}
function options() {
  const pool = near(S.hero).filter(legal), kind = HEROES[S.who].kind, out = [];
  const hunting = pool.filter(i => isMonster(i) || blastOf(S.tiles[i].kind));
  for (const to of (S.idle >= 8 && hunting.length ? hunting : pool)) out.push({to});
  if (S.rampage) targets().forEach(fire => out.push({fire}));
  else if (S.uses && activeOn()) {
    if (kind === 'instant') out.push({press: true});
    if (kind === 'aim') {
      const ts = targets();
      if (S.who === 'collision') ts.flatMap(a => near(a).filter(b => S.tiles[b] && a < b && swappable(b)).map(b => [a, b])).forEach(fire => out.push({fire}));
      else if (S.who === 'reedstalkers') ts.flatMap(a => turns(a).map(d => [a, toward(a, d)])).forEach(fire => out.push({fire}));
      else ts.forEach(fire => out.push({fire}));
    }
  }
  return out;
}
function outlook(o, depth) {
  const before = clone(S); S.sim = true; move(o); let v = judge();
  if (depth > 1 && S.state === 'play') { const mid = clone(S); let best = -Infinity; for (const t of options()) { S = clone(mid); S.sim = true; const w = outlook(t, depth - 1); if (w > best) best = w; } if (best > -Infinity) v = v * 0.4 + best * 0.6; }
  S = before; return v;
}
// the best the hero can make of this board in `depth` moves, new tiles unknown and Shufflers still (S.still): for a monster that chooses against him
function bestFor(depth) {
  const keep = S, dice = rnd2, turn = actor; let best = -Infinity; S = clone(S); S.sim = S.still = true; S.log = null; rnd2 = rnd2.fork();
  try { for (const o of options()) best = Math.max(best, outlook(o, depth)); return best > -Infinity ? best : judge(); } finally { S = keep; rnd2 = dice; actor = turn; }
}
// runs f on a copy of the board with other dice, so real new tiles come but not the ones the game will bring; the game itself stays as it was
function tryOut(seed, f) {
  const keep = S, dice = [rnd, rnd2], turn = actor; S = clone(S); S.log = null; rnd = seeded(seed); rnd2 = seeded(seed + 1); actor = -1;
  try { return f(); } finally { S = keep; [rnd, rnd2] = dice; actor = turn; }
}
function pick(depth) {
  let best = null;
  for (const o of options()) { const v = outlook(o, depth); if (!best || v > best.v) best = {v, o}; }
  return best && best.o;
}
// a whole game: 400 moves at most
function play(who, seed, config, depth = 2) {
  start(who, seed, config);
  for (let n = 0; n < 400 && S.state === 'play'; n++) { const o = pick(depth); if (!o) break; move(o); }
  return {won: S.state === 'won', kills: S.kills, taken: S.taken, lifeLost: S.lifeLost, moves: S.moves};
}
const api = module.exports = {HEROES, CAP, limitOf, ACTIVE_KILLS, start, scene, step, press, fire, targets, near, play, options, pick, bestFor, move, state: () => S, set: s => { S = s; }, isMonster, monsters, strengthOf, ab, tile, seeded, legal, fists, power, config: () => cfg, TILE_ODDS, BLASTS};

Object.assign(api, {tryOut, supplied, blastOf, setJudge: f => { judge = f || value; }, learned: () => judge !== value, snap, emit: log, made: (c, at) => { made(c, at); log('appear', {at}); }, preview, powerOf, switchHero, KILLS_FOR_BOSS, rnd2: () => rnd2(), chance, reach, settle, wound1, ODDS, tileOdds, SUPPLIES, capOf, damageOf, amountOf, setAmount, unit: body, grow, put, tick, fists, passiveOn, activeOn, S: () => S, owners, touching, direct, swapHero, strike, healM, kill, harm, gain, wound, corner, edge, middle, ROWS, COLS, has, wounded, hook, X: () => X});
X = require('./ideas.js')(api);
