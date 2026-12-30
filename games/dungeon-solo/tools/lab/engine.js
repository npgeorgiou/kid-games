'use strict';
// The game's rules without pictures, so thousands of games run in seconds; dungeon-solo.html is built on them.
// 1. One number: a hero or a monster has only fists (field life): what he hits with and what he can lose; drawn as fists. The hero has armor on top, lost first.
// 2. Limits: the hero's fists and armor (limitOf: Bastion and Devourers have their own) and every monster's fists stop at CAP, the boss at BOSS_CAP.
// 3. An ability hangs on one hook: harm, strike, tick, step hooks, death hooks, heal hooks; each unit's text is quoted at its code. A hero's bonus fists only hit; they are never lost and never keep him alive.
// Time: every hero action that is a step or a hit counts as one time passing; a step onto a tile touching a Tangle counts as one more per Tangle.
// SECTION: NUMBERS -- sizes, heroes, tile odds
const BRIBE = 2, CAP = 5, BOSS = 5, BOSS_ARMOR = 5, BOSS_CAP = 7, BASTION = {life: 3, armor: 10}, ACTIVE_KILLS = 10, KILLS_FOR_BOSS = 20;   // BRIBE: gold; ACTIVE_KILLS: the active is ready again after every so many counted kills
const START = {life: 5, armor: 5};   // every hero's fists and armor at the start; Bastion and Devourers hold less (limitOf)
const LINES = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8]];
// kind: instant = the ability works at once; aim = the ability, then a tap on a tile. p and a: the icons of passive and active (icons.json)
const HEROES = {
  frostborn: {name: 'Frostborn', kind: 'aim', p: 'health', a: 'snow', passive: 'Rest ground gives you 1 fist.', active: 'Tap a touching monster: you hit it, and it does not hit back.'},
  arcanists: {name: 'Arcanists', kind: 'aim', p: 'wand', a: 'wand2', passive: 'Powder kegs, fireballs, lightning, knives and dynamite you use work twice: the second time after the new tiles have come.', active: 'Tap any tile that is not a monster, anywhere: you get its effect, and a new tile comes in its place.'},
  menders: {name: 'Menders', kind: 'instant', p: 'heart', a: 'health', passive: 'Healing tiles give you 1 more fist.', active: 'You refill your fists.'},
  legion: {name: 'Legion', kind: 'aim', p: 'horn', a: 'sword', passive: 'You have 1 more fist for each monster touching you.', active: 'Tap a touching monster: you hit it. If it dies, tap one touching you: you hit again.'},
  bastion: {name: 'Bastion', kind: 'aim', p: 'shield', a: 'shield2', passive: 'You never have more than 3 fists, but can have 10 armor. Armor tiles give you double armor, and anything that gives you fists also gives you double that much armor.', active: 'Tap a touching monster: you hit it with the armor you have above 5 instead of your fists.'},
  collision: {name: 'Collision', kind: 'aim', p: 'mace', a: 'swap', passive: 'You also hit the tile behind your target. Damage tiles are triggered this way.', active: 'Tap two touching tiles: they swap places.'},
  thieves: {name: 'Thieves', kind: 'aim', p: 'ring', a: 'trident', passive: 'A gold tile gives 1 more gold.', active: 'Step onto any tile, not only a touching one. On a monster nothing hits back.'},
  rotborn: {name: 'Rotborn', kind: 'aim', p: 'heart', a: 'skull', passive: 'A poison tile works like dynamite.', active: 'Tap any monster but the boss: it takes 1 damage for each monster on the board.'},
  reedstalkers: {name: 'Reedstalkers', kind: 'aim', p: 'spear', a: 'bat', passive: 'No rest ground: every rest ground is a damage tile instead.', active: 'Tap a fireball or knife, then the tile it should point at.'},
  devourers: {name: 'Devourers', kind: 'aim', p: 'helmet', a: 'skull', passive: 'You have no armor. Killing a monster that had 2 fists gives you 1 fist.', active: 'Eat a monster touching you, not the boss: you get its fists, and can hold more than 5.'},
};
// the chance a refilled tile is each of these; the rest of the chance is a monster
const TILE_ODDS = {bonfire: 0.01, mushroom: 0.01, chest: 0.01, execution: 0.01, swap: 0.01, lantern: 0.01, altar: 0.01, cheese: 0.02, ward: 0.02, gem: 0.02, overdrive: 0.02, heal: 0.08, armor: 0.08, food: 0.08, cloak: 0.08, keg: 0.03, fire: 0.03, bolt: 0.03, knife: 0.04, dynamite: 0.02, gold: 0.08, shrine: 0.02, rest: 0.05, poison: 0.04};
const BLASTS = {keg: 2, fire: 2, bolt: 2, knife: 2, dynamite: 2}, SUPPLIES = {heal: ['life', 2], food: ['life', 1], cheese: ['life', 2], armor: ['armor', 2], cloak: ['armor', 1]};
// what a hero can carry besides his own two abilities. kind: as for heroes; without a kind it is a passive. pic: its icon. make: the damage tile it makes. Every hero's two abilities are items as well: '<hero>:p' and '<hero>:a'
const MAKES = {keg: 'Powder keg', fire: 'Fireball', bolt: 'Lightning', knife: 'Knife', dynamite: 'Dynamite'};
const ITEMS = {
  plate: {name: 'Armor refill', kind: 'instant', pic: 'armor', text: 'Your armor is full again.'},
  reroll: {name: 'New tile', kind: 'aim', pic: 'random-dice', text: 'Tap a monster, not the boss: a new random tile comes in its place.'},
  duel: {name: 'Quarrel', kind: 'aim', pic: 'axe', text: 'Tap two touching monsters: they hit each other, each as hard as its fists.'},
  trade: {name: 'Trade', kind: 'instant', pic: 'trade', text: 'Your fists and your armor swap.'},
  blast_keg: {name: 'Blast', kind: 'instant', pic: 'keg', text: 'Works like a powder keg where you stand.'},
  blast_fire: {name: 'Fire throw', kind: 'aim', pic: 'fire', text: 'Tap a touching tile: works like a fireball flying from you that way.'},
  blast_bolt: {name: 'Lightning strike', kind: 'aim', pic: 'bolt', text: 'Tap a monster: works like lightning on it and all monsters joined to it.'},
  blast_knife: {name: 'Knife throw', kind: 'aim', pic: 'knife', text: 'Tap a touching tile: works like a knife thrown at it.'},
  blast_dynamite: {name: 'Big blast', kind: 'instant', pic: 'dynamite', text: 'Works like dynamite where you stand.'},
  ...Object.fromEntries(Object.entries(MAKES).map(([k, name]) => ['make_' + k, {name: name + ' maker', kind: 'aim', pic: k, make: k, text: 'Tap a healing, armor, gold, shrine or rest ground tile: it becomes a ' + name.toLowerCase() + ' tile.'}])),
  armor1: {name: 'Bigger armor', pic: 'bulletproof-vest', text: 'You can have 1 more armor, and start with it.'},
  fist1: {name: 'Stronger arm', pic: 'dumbbell', text: 'You can have 1 more fist, and start with it.'},
  doctor: {name: "Doctor's bag", pic: 'doctor', text: 'A healing tile gives armor instead when your fists are full.'},
  smith: {name: 'Smith', pic: 'hammer-02', text: 'An armor tile gives fists instead when your armor is full.'},
  antidote: {name: 'Antidote', pic: 'pill', text: 'A poison tile gives you fists instead of taking them.'},
  bare: {name: 'Bare chest', pic: 'shirt', text: 'You hit for 1 more while you have no armor.'},
  big: {name: 'Big game', pic: 'trophy', text: 'Killing a monster that has more than 5 fists gives you one more use of your own ability.'},
  harvest: {name: 'Harvest', kind: 'aim', pic: 'sickle', text: 'Tap a healing, armor, gold, shrine or rest ground tile: you use every tile of that kind on the board.'},
  hush: {name: 'Hush', kind: 'aim', pic: 'mute', text: 'Tap a monster, not the boss: it loses its ability until it dies.'},
  cut: {name: 'Cut down', kind: 'instant', pic: 'scissors', text: 'You and every monster lose all golden fists.'},
  moment: {name: 'Frozen moment', kind: 'aim', pic: 'clock', text: 'Tap a touching tile: you step onto it or hit it, and no time passes.'},
  bribe: {name: 'Bribe', kind: 'aim', pic: 'star-coin', text: 'Tap a touching monster, not the boss: pay 2 gold collected in this battle, and it becomes rest ground.'},
  grenade: {name: 'Holy grenade', kind: 'instant', pic: 'missile', text: 'Each monster touching you loses 2 fists, and you get 1 fist for each one hit.'},
  equal: {name: 'Equality', kind: 'instant', pic: 'ruler', text: 'Each monster touching you drops to 1 fist.'},
  frost: {name: 'Frost', kind: 'instant', pic: 'frost', text: 'Monsters have no abilities until time has passed 3 times.'},
  echo: {name: 'Echo stone', kind: 'instant', pic: 'audio-waves', text: 'Works as the last tile you used, where you stand.'},
  bash: {name: 'Shield bash', kind: 'aim', pic: 'shield-03', text: 'Tap a touching monster: it loses as many fists as you have armor. It does not hit back.'},
  spiked: {name: 'Spiked armor', pic: 'cactus', text: 'A monster whose hit takes armor from you loses 1 fist.'},
  ironskin: {name: 'Iron skin', pic: 'warrior-chestplate-lv1', text: 'While you have armor, monsters hit you for 1 less.'},
  overplate: {name: 'Heavy plates', pic: 'warrior-chestplate-lv4', text: 'Armor tiles give you armor past your limit too.'},
  lastplate: {name: 'Last plate', pic: 'hit-effect', text: 'When a hit takes your last armor, each monster touching you loses 2 fists.'},
  scrap: {name: 'Scrap collector', pic: 'wrench', text: 'Each monster killed by a damage tile gives you 1 armor.'},
  copper: {name: 'Copper ring', pic: 'coin', text: 'Each monster that lightning hits gives you 1 gold.'},
  ...Object.fromEntries(Object.entries(HEROES).flatMap(([k, h]) => [[k + ':p', {name: h.name + ' passive', hero: k, pic: h.p, text: h.passive}], [k + ':a', {name: h.name + ' ability', hero: k, act: k, kind: h.kind, pic: h.a, text: h.active}]])),
};
const ODDS = Object.entries(TILE_ODDS);
const ROWS = i => [(i / 3 | 0) * 3, (i / 3 | 0) * 3 + 1, (i / 3 | 0) * 3 + 2], COLS = i => [i % 3, i % 3 + 3, i % 3 + 6];

// SECTION: STATE -- the board and what is on it
let S, cfg, rnd, rnd2, X = {};   // X: the hooks of the newer ideas (ideas.js), by unit id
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
  if (kind === 'knife' || kind === 'fire') aim(t, at); if (kind === 'chest') t.n = 1;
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
// The page's refill, pure chance: 1. a monster by the monsters' chance. 2. Which one: by the shares. 3. When the drawn unit may not stand here, the tile is not a monster: the shares are never bent by what fits.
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
const dark = i => { if (S.frost) return true; for (const j of near(i)) if (S.tiles[j] && S.tiles[j].kind === 'lantern') return true; return false; };   // beside a lantern, or in a Frost: no ability
function ab(i) {
  const t = S.tiles[i]; if (!t || t.hushed || t.life <= 0 || t.m && dark(i)) return 'hushed';   // a killed monster has no ability any more; only what its death sets off (kill)
  const cp = X[t.kind] && X[t.kind].copy && X[t.kind].copy(i); if (cp) return cp;   // a copier (family rule 17) uses the trick it copied
  return t.kind;
}
const clone = s => ({...s, tiles: s.tiles.map(t => t && {...t})});
// the hero's passive and active are his two items (always held); three more slots are empty on level 1
const passiveOn = () => !monsters().some(j => hook(j, 'muteP', j)), activeOn = () => !monsters().some(j => hook(j, 'muteA', j));
const newTurn = (to = -1, from = -1) => ({emptied: [], to, from, hit: false});

// his items (cfg.items): the ones he carries, own abilities not among them
const carries = id => S.items.includes(id);
const passive = who => passiveOn() && (S.who === who || carries(who + ':p')), gift = id => passiveOn() && carries(id);   // a passive that works now: a hero's, or another item's
const actOf = id => ITEMS[id].act || id, acts = () => [S.who, ...S.items.filter(id => ITEMS[id].kind).map(actOf)];   // the actives he has, his own first
const kindOf = act => (HEROES[act] || ITEMS[act]).kind, usesOf = act => act === S.who ? S.uses : S.more[act] || 0;
const spend = act => { if (act === S.who) S.uses--; else S.more = {...S.more, [act]: S.more[act] - 1}; };
const freshState = who => { S = {who, items: cfg.items || []}; const born = k => Math.min(START[k] + (carries(k === 'life' ? 'fist1' : 'armor1') ? 1 : 0), limitOf(k)); return {tiles: [], hero: 4, who, items: S.items, more: Object.fromEntries(S.items.filter(id => ITEMS[id].kind).map(id => [actOf(id), 1])), using: who, life: born('life'), armor: born('armor'), gold: 0, armed: false, aim: false, rampage: false, firstTap: null, uses: 1, kills: 0, deaths: 0, bossCame: false,
  state: 'play', sneak: false, idle: 0, sim: false, clock: 0, taken: 0, lifeLost: 0, moves: 0, ward: 0, frost: 0, shroom: 0, shroomNew: false, last: null, band: 0, bandCut: 0, born: born('life')}; };   // more: the uses left of each active he carries; using: the active being used.   // band: the fists he has from monsters touching him (Legion); shroom: the golden fists a mushroom gave that he still has (shroomNew: eaten in this step); frost: how many more times time passes before the monsters have their abilities again; last: the last tile he used; ward: how many more times time passes before he can be hurt again; bandCut: how many of those Cut down took; born: the fists he began with
function start(who, seed, config) {
  configure(config); rnd = seeded(seed); rnd2 = seeded(seed + 7777);
  S = freshState(who);
  firstBoard(); settle();   // settle: what the monsters give each other counts from the first look
  return S;
}
// a scene for tests: codes like the page's ?board=; "hero" for the hero's cell, "kind:life" for a wounded monster
function scene(who, codes, config, over = {}) {
  configure(config); rnd = seeded(1); rnd2 = seeded(2);
  S = freshState(who);
  codes.split(',').forEach((code, i) => {
    const [kind, life] = code.split(':');
    if (kind === 'hero') { S.hero = i; S.tiles[i] = null; return; }
    S.tiles[i] = tile(kind, i); if (life) { const t = S.tiles[i]; t.life = t.birth = +life; t.mx = Math.max(t.mx, t.life); t.raw = Math.max(t.raw, t.life); }
  });
  S.tiles.forEach((t, i) => { if (t && (t.kind === 'knife' || t.kind === 'fire')) S.tiles[i] = tile(t.kind, i); });
  Object.assign(S, over); settle(); return S;
}

// the event log for the page: each event with the board right after it (event sourcing: the page replays them one by one); off in look-aheads
const snap = () => ({...S, log: undefined, tiles: S.tiles.map(t => t && {...t})});
let actor = -1;   // the monster whose turn of time is running (-1: the hero is acting)
function log(type, data) { if (S.log && !S.sim) S.log.push(Object.assign({type, by: actor < 0 ? S.hero : actor, turn: actor >= 0}, data, {board: snap()})); }   // turn: it comes from a monster's own turn of time

// SECTION: HERO -- hits on the hero, healing, gold
function wound(n, opts) {
  if (S.ward) return 0;                                                                                                   // Protection potion
  const eff = opts && opts.pierce ? 0 : Math.max(0, S.armor - monsters().reduce((n, j) => n + (hook(j, 'armorOff', j) || 0), 0));
  const removed = Math.min(eff, n), left = Math.max(0, n - removed);
  S.armor -= removed; S.shroom -= Math.min(S.shroom, left); S.life = Math.max(0, S.life - left); S.taken += removed + left; S.lifeLost += left;
  if (!S.life) S.state = 'lost';
  return removed + left;
}
const direct = n => { if (!(n > 0 && S.state === 'play')) return 0; const lost = wound(n); log('hurtHero', {n: lost}); return lost; };   // a price or an effect on the hero: armor first, no monster's hit
// the most fists or armor he can hold. Devourers' never having armor holds even when his passive is off
const limitOf = (stat, on = true) => {
  const is = who => S.who === who || carries(who + ':p');
  if (stat === 'armor' && is('devourers')) return 0;
  return (on && is('bastion') ? BASTION[stat] : CAP) + (on && carries(stat === 'life' ? 'fist1' : 'armor1') ? 1 : 0);
};
const capOf = stat => limitOf(stat, passiveOn()) + (stat === 'life' ? S.band + S.shroom : 0);   // the same now; Legion's and a mushroom's fists come on top
const own = () => Math.max(1, S.life - S.band - S.shroom);   // his fists without those
// Legion's passive: a fist for each monster touching him, for as long as it does. As with Phalanx, losing them never takes his last fist
function band() {
  if (S.state !== 'play') return; const all = passive('legion') ? near(S.hero).filter(isMonster).length : 0;
  S.bandCut = Math.min(S.bandCut, all); const n = all - S.bandCut;
  if (n !== S.band) { S.life = Math.max(1, S.life + n - S.band); S.band = n; }
}
function gain(stat, amount, past) {   // past: also above his limit (cheese)
  if (stat === 'gold') { S.gold += amount; if (amount > 0) log('gain', {stat, n: amount}); return amount; }
  const n = past ? amount : Math.max(0, Math.min(capOf(stat), S[stat] + amount) - S[stat]); S[stat] += n; if (n > 0) log('gain', {stat, n}); if (n > 0 && (stat === 'life' || stat === 'armor')) for (const j of monsters()) hook(j, 'gain', j, stat, n);
  if (stat === 'life' && passive('bastion')) gain('armor', amount * 2);
  return n;
}
// fists a monster has from where it stands (extra), from a touching monster (lifeAura) or from one anywhere (lifeBoost); the boss has 1 more in a full line. Losing them never kills, the monster keeps 1
// what the Overdrive generators touching a tile add to its number, for as long as they stand; a generator between generators adds more, but only once
const generators = i => near(i).filter(j => S.tiles[j] && S.tiles[j].kind === 'overdrive');
const powered = i => generators(i).reduce((n, j) => n + GIVES.overdrive * (1 + (S.tiles[i].kind === 'overdrive' ? 0 : generators(j).length)), 0);
const extraLife = i => powered(i) + (hook(i, 'extra', i) || 0) + (S.tiles[i].kind === 'boss' && !dark(i) && LINES.some(l => l.includes(i) && l.every(isMonster)) ? 1 : 0) + near(i).filter(isMonster).reduce((n, o) => n + (hook(o, 'lifeAura', i, o) || 0), 0) + monsters().reduce((n, o) => n + (hook(o, 'lifeBoost', o, i) || 0), 0);
const mostOf = t => t.kind === 'boss' ? BOSS_CAP : (X[t.kind] && X[t.kind].cap) || CAP;   // the most fists a monster can have: its own cap if it has one
function settle() {
  S.tiles.forEach((t, i) => { if (t && (t.kind === 'knife' || t.kind === 'fire') && aims(t.kind, i).length && !aims(t.kind, i).includes(t.dir)) aim(t, i); if (t) dress(i); if (S.tiles[i] && !S.tiles[i].m) S.tiles[i].plus = numbered(S.tiles[i].kind) ? powered(i) : 0; });   // a swap moved it: it points onto the board from where it stands
  for (const i of monsters()) {
    const t = S.tiles[i], all = extraLife(i); t.cut = Math.min(t.cut || 0, all); const d = all - t.cut - (t.xl || 0); if (!d) continue;   // cut: how many of these Cut down took; only new ones come back
    t.xl = (t.xl || 0) + d; t.raw += d; const mx = Math.min(mostOf(t), t.raw); t.life = Math.max(1, t.life + mx - t.mx); t.mx = mx;
  }
  band(); cleared();
}
// the level is won when the boss has come and no monster is left, the boss included
function cleared() { if (S.state === 'play' && S.bossCame && !monsters().length) S.state = 'won'; }
// a monster gains n fists for good, up to the limit; one at the limit but hurt gets lost ones back
function grow(i, n) { const t = S.tiles[i]; for (let k = 0; k < n; k++) { if (t.raw < mostOf(t)) { t.raw++; t.mx++; } t.life = Math.min(t.mx, t.life + 1); } }
// what the hero hits for: his fists and his passive's bonus, less Chill, at least 1; an armed active changes it, with no limit
function fists() {
  let f = S.life;
  for (const j of monsters()) f = hook(j, 'fists', f, j) ?? f;
  return Math.max(1, f) + (gift('bare') && !S.armor ? 1 : 0);
}
function power() { const f = fists(); return (S.armed || S.aim) && S.using === 'bastion' ? Math.max(1, S.armor - CAP) : f; }

// SECTION: MONSTERS -- hits, damage taken, healing
const strengthOf = i => !S.tiles[i] ? 0 : S.tiles[i].life;   // a monster hits with the fists it has

// a monster's hit on the hero, the numbers after what stands on the board; returns what the hero lost
function strike(c, i, hit, how) {   // how: 'magic' when it is thrown (the page draws it)
  if (S.state !== 'play' || !S.tiles[i]) return 0;                                                                        // Spiked armor or Last plate killed it between two hits
  const plates = S.armor; if (plates && gift('ironskin')) hit = Math.max(0, hit - 1);
  const lost = wound(hit, {pierce: !!hook(i, 'pierce', i) || monsters().some(j => hook(j, 'pierceAll', j))});
  if (hit > 0) log('struck', {from: i, n: lost, how});
  if (hit > 0) {
    if (S.state === 'play') {
      hook(i, 'hit', c, i, lost, hit);
      for (const j of monsters()) hook(j, 'anyHit', c, j, i, lost);
      const alive = j => isMonster(j) && S.tiles[j].life > 0;   // the one he just killed is dealt with by the step itself
      if (S.armor < plates && gift('spiked') && alive(i)) hurt(c, [{at: i, from: S.hero}], 1, 'armor');
      if (plates && !S.armor && gift('lastplate')) hurt(c, near(S.hero).filter(alive).map(at => ({at, from: S.hero})), 2, 'armor');
    }
  }
  return lost;
}
// healing of a monster: up to its fists; returns the fists healed
function healM(i, n) {
  const t = S.tiles[i]; if (!t || !t.m || n <= 0 || t.life <= 0) return 0;
  const h = Math.min(n, t.mx - t.life); if (!h) return 0; t.life += h; log('mheal', {at: i, h});
  for (const o of monsters()) hook(o, 'healed', o, i, h);
  return h;
}
// damage to a monster tile: what each defence takes off; returns the fists it lost. src: fist | tool | active
function harm(c, at, n, src) {
  const t = S.tiles[at]; if (!t || !t.m) return 0;
  const a = ab(at); t.was = t.life; let d = n;
  if (d <= 0) return 0;
  if (X[a] && X[a].take) d = X[a].take(at, d, src, t);
  for (const o of near(at)) if (isMonster(o) && d > 0) d = hook(o, 'nearTake', o, at, d, src) ?? d;
  if (d <= 0) return 0;
  const taken = Math.min(t.arm, d); t.arm -= taken; d -= taken;                                                         // its armor goes first (the boss)
  t.life -= d; if (d + taken > 0) log('hurt', {at, d, src}); if (d > 0 && t.life > 0) { t.surv++; hook(at, 'struck', at); }   // struck: a unit that survives a hit
  return d;
}
function hurt(c, list, n, src) {
  if (!list.length) return;
  c.hit = true;
  const hits = list.map(h => ({at: h.at, d: harm(c, h.at, n, src)}));
  hits.filter(h => h.d && S.tiles[h.at] && S.tiles[h.at].life <= 0).forEach(h => { kill(c, h.at, 'hero'); if (src === 'tool' && gift('scrap') && S.state === 'play') gain('armor', 1); });
}

const gainUse = () => { S.uses++; S.more = Object.fromEntries(Object.entries(S.more).map(([k, n]) => [k, n + 1])); log('gain', {stat: 'active', n: 1}); };   // one more use of each of his actives

// SECTION: DEATHS -- what a death sets off
function kill(c, at, by) {
  const t = S.tiles[at]; if (!t || !t.m) return;
  S.tiles[at] = null; if (at !== c.to) c.emptied.push(at); log('die', {at, kind: t.kind});
  const own = !t.hushed && !dark(at) && X[t.kind] || {};
  S.deaths++; if (t.kind !== 'boss' && by === 'hero' && !own.uncounted) { S.kills++; if (S.kills % ACTIVE_KILLS === 0) gainUse(); }   // only the hero's own kills count, toward the boss and the active
  if (passive('devourers') && by === 'hero' && t.was === 2) gain('life', 1);                           // Devourers: a monster that had 2 fists before the blow that kills it gives 1 fist
  if (by === 'hero' && t.was > 5 && gift('big')) { S.uses++; log('gain', {stat: 'active', n: 1}); }
  if (S.state !== 'play') return;
  if (own.die) own.die(c, at, t, by);
  for (const o of monsters()) hook(o, 'any', c, o, at, t, by);
  cleared();
}

// SECTION: TIME -- what happens each time passes
function tick(c, present = new Set(S.tiles)) {   // present: the tiles on the board when time began to pass; only they act
  S.clock++;
  for (let i = 0; i < 9 && S.state === 'play'; i++) {
    const t = S.tiles[i]; if (!t || !present.has(t)) continue; if (t.kind === 'chest') t.n = Math.min(CHEST, t.n + 1); if (!t.m) continue;
    t.age++; const a = ab(i);
    if (X[a] && X[a].tick) { actor = i; const before = S.tiles.map((t, j) => t && t.m ? t.life : null); X[a].tick(c, i); const grew = S.tiles.map((t, j) => t && t.m && t === S.tiles[j] && before[j] !== null && t.life > before[j] ? j : -1).filter(j => j >= 0); if (grew.length) log('grow', {by: i, at: grew}); actor = -1; }
  }
  if (S.ward) S.ward--; if (S.frost) S.frost--;
  if (S.shroomNew) S.shroomNew = false; else if (S.shroom) { S.shroom--; S.life = Math.max(1, S.life - 1); }                                      // a mushroom's fists go one at a time
  settle();
}

// SECTION: TILES -- what a tile that is not a monster does
const CHEST = 5;   // the turns a chest grows
const FROST = 3;   // the turns the Frost item lasts
const GIVES = {chest: 1, execution: 2, mushroom: 3, altar: 2, gold: 1, poison: 1, ward: 3, gem: 2, overdrive: 2};   // fists, gold, fists lost; BLASTS and SUPPLIES hold the other tiles' amounts
const amountOf = kind => BLASTS[kind] ?? (SUPPLIES[kind] ? SUPPLIES[kind][1] : GIVES[kind]);
function setAmount(kind, n) { if (kind in BLASTS) BLASTS[kind] = n; else if (kind in SUPPLIES) SUPPLIES[kind][1] = n; else GIVES[kind] = n; }   // the page
const beasts = at => near(at).filter(isMonster), chestOf = t => ({gold: GIVES.chest * t.n + (t.plus || 0), harm: 2 * GIVES.chest * t.n + (t.plus || 0)});   // what a chest holds now, and what opening it costs him
function effect(c, t, at) {
  if (!c.echo && t.kind !== 'rest' && t.kind !== 'lantern') S.last = {kind: t.kind, dir: t.dir, plus: t.plus, n: t.n, g: t.g};
  if ((t.kind === 'bonfire' || SUPPLIES[t.kind] && SUPPLIES[t.kind][0] === 'life') && monsters().some(o => hook(o, 'poisonFood', o))) t = {...t, kind: 'poison'};   // Poisoner: every healing tile is poison
  if (t.kind in SUPPLIES) { const stat = SUPPLIES[t.kind][0]; let m = supplied(t.kind, t.plus); for (const o of monsters()) m = hook(o, 'supply', o, at, stat, m, t.kind) ?? m; const past = stat === 'armor' ? gift('overplate') && capOf('armor') > 0 : t.kind === 'cheese' && !passive('bastion'), full = !past && capOf(stat) > 0 && S[stat] >= capOf(stat); gain(stat, m, past); if (full && gift(stat === 'life' ? 'doctor' : 'smith')) gain(stat === 'life' ? 'armor' : 'life', m); }
  else if (blastOf(t.kind)) { blast(c, t.kind, at, t.dir, t.plus); if (t.kind === 'poison') gain('life', supplied('poison', t.plus)); }
  else if (t.kind === 'rest') gain('life', supplied('rest', t.plus));
  else if (t.kind === 'gold') {
    const g = GIVES.gold + (passive('thieves') ? 1 : 0);
    gain('gold', Math.max(0, g + (t.g || 0) + (t.plus || 0)));   // t.g: gold a Hoarder added to this tile
  }
  else if (t.kind === 'shrine') { gainUse(); if (c.echo) S.more.echo--; }                                                  // an Echo stone never gives itself back
  else if (t.kind === 'poison') { wound1(damageOf('poison', t.plus)); gain('life', supplied('poison', t.plus)); }
  else if (t.kind === 'bonfire') { if (!beasts(at).length) gain('life', capOf('life')); }
  else if (t.kind === 'mushroom') { const n = GIVES.mushroom + (t.plus || 0), got = passive('bastion') ? Math.max(0, Math.min(n, capOf('life') - S.life)) : n; S.shroom += got; S.life += got; S.shroomNew = true; if (got) log('gain', {stat: 'life', n: got}); }
  else if (t.kind === 'execution') hurt(c, beasts(at).filter(j => S.tiles[j].life + S.tiles[j].arm <= GIVES.execution + (t.plus || 0)).map(j => ({at: j, from: at})), 99, 'tool');
  else if (t.kind === 'chest') { gain('gold', chestOf(t).gold); direct(chestOf(t).harm); }
  else if (t.kind === 'altar') { const n = GIVES.altar + (t.plus || 0); wound1(n); if (S.state === 'play') { S.uses += n; log('gain', {stat: 'active', n}); } }
  else if (t.kind === 'swap') {   // with the strongest monster touching it
    const [j] = beasts(at).sort((a, b) => S.tiles[b].life - S.tiles[a].life); if (j === undefined) return;
    const m = S.tiles[j], mine = own(), his = m.life; m.life = mine; if (m.mx < mine) m.mx = m.raw = mine;
    S.life += (passive('bastion') ? Math.min(limitOf('life'), his) : his) - mine; log('trade', {});
  }
  else if (t.kind === 'ward') S.ward = Math.max(S.ward, GIVES.ward + (t.plus || 0));
  else if (t.kind === 'gem') {
    const n = GIVES[t.kind] + (t.plus || 0), hit = near(at).filter(isMonster);
    for (const j of hit) grow(j, n);
    if (hit.length) log('grow', {by: at, at: hit});
  }
}
// what a healing, armor or rest tile gives this hero: Bastion double armor, Menders 1 more fist, Frostborn 1 fist from rest ground
const numbered = kind => amountOf(kind) !== undefined || supplied(kind) > 0;   // has a number an Overdrive can raise
const supplied = (kind, plus = 0) => { const n = supply1(kind); return n > 0 ? n + plus : 0; };   // plus: what an Overdrive added to this tile
function supply1(kind) { if (kind === 'poison') return gift('antidote') ? GIVES.poison : 0; if (kind === 'rest') return passive('frostborn') ? 1 : 0; if (!SUPPLIES[kind]) return 0; const [stat, n] = SUPPLIES[kind]; return stat === 'armor' ? n * (passive('bastion') ? 2 : 1) : n + (passive('menders') ? 1 : 0); }
function wound1(n) { if (!(n > 0) || S.ward) return; S.shroom -= Math.min(S.shroom, n); S.life = Math.max(0, S.life - n); S.taken += n; S.lifeLost += n; if (!S.life) S.state = 'lost'; log('hurtHero', {n}); }   // the page's poison takes fists, not armor
// the damage tile a tile works as; null: it hits no monster. Rotborn's passive: poison works as dynamite
const blastOf = kind => kind in BLASTS ? kind : kind === 'poison' && passive('rotborn') ? 'dynamite' : null;
function reach(kind, at, dir) {
  kind = blastOf(kind);
  const all = [...Array(9).keys()], hit = at2 => ({at: at2, from: at});
  if (kind === 'dynamite') return all.filter(j => j !== at && isMonster(j)).map(hit);
  if (kind === 'fire') return lineFrom(at, dir).filter(isMonster).map(hit);
  if (kind === 'knife') { const j = toward(at, dir); return exists(j) && isMonster(j) ? [hit(j)] : []; }
  const out = kind === 'bolt' && dir >= 0 ? [hit(dir)] : near(at).filter(isMonster).map(hit);   // dir: the monster a Lightning strike was aimed at
  if (kind === 'bolt') for (const h of out) out.push(...near(h.at).filter(j => j !== at && isMonster(j) && !out.some(o => o.at === j)).map(j => ({at: j, from: h.at})));
  return out;
}
const uses = () => passive('arcanists') ? 2 : 1;   // how many times a tile that hits monsters works
// the damage a tile does each time it works: to each monster it hits, or for poison to the hero; 0 if it does none
const damageOf = (kind, plus = 0) => blastOf(kind) ? BLASTS[blastOf(kind)] + plus : kind === 'poison' && !gift('antidote') ? GIVES.poison + plus : 0;
// a damage tile the hero uses: it works at once; Arcanists: once more after the new tiles have come (endTurn)
function blast(c, kind, at, dir, plus) { blastOnce(c, kind, at, dir, plus); for (let r = 1; r < uses(); r++) (c.again ||= []).push([kind, at, dir, plus]); }
const triggers = (kind, at, dir) => (kind === 'fire' ? lineFrom(at, dir) : kind === 'knife' ? [toward(at, dir)] : []).filter(j => S.tiles[j] && blastOf(S.tiles[j].kind));   // a fireball or knife sets off the damage tiles it hits
function blastOnce(c, kind, at, dir, plus) {
  const set = triggers(kind, at, dir);
  log('blast', {kind, at, dir, hits: [...reach(kind, at, dir), ...set.map(j => ({at: j, from: at}))]});
  if (monsters().some(o => near(o).includes(at) && hook(o, 'jam', o, at, kind))) { direct(1); return; }   // a tool turned against the hero
  const struck = reach(kind, at, dir); if (kind === 'bolt' && struck.length && gift('copper')) gain('gold', struck.length);
  hurt(c, struck, damageOf(kind, plus), 'tool');
  for (const o of monsters()) if (hook(o, 'backfire', o)) direct(damageOf(kind, plus));   // Saboteur: the tool hurts the hero too
  for (const j of set) { const t = S.tiles[j]; if (!t || S.state !== 'play') continue; S.tiles[j] = null; c.emptied.push(j); blastOnce(c, t.kind, j, t.dir, t.plus); }   // each works once from its own place and is used up
}

// SECTION: PLAY -- steps, buttons, taps
function legal(to) {
  if (!S.tiles[to]) return false;
  if (isMonster(to) && !hook(to, 'taunt', to) && near(S.hero).some(j => isMonster(j) && hook(j, 'taunt', j))) return false;   // taunt: a hero touching a Guard hits a Guard first
  return true;
}
function arrive(c, to) {   // everything that happens as the hero steps onto `to`
  for (const k of monsters()) hook(k, 'step', c, k, to);
}
// he now stands on `to`: each touching monster that acts when he steps next to it
function beside(c, to) { for (const k of near(to)) if (isMonster(k)) hook(k, 'near', c, k, to); }
function step(to) {
  const from = S.hero, c = newTurn(to, from), rampage = S.armed && S.using === 'legion', ticks = 1 + near(to).filter(isMonster).reduce((n, j) => n + ((X[ab(j)] || {}).ticks || 0), 0);
  settle(); S.aim = S.rampage = false; S.firstTap = null; c.emptied.push(from); S.moves++;
  const sneaking = S.sneak; S.sneak = false;
  let killed = false;
  const t = S.tiles[to];
  if (!t.m) {                                                                                                           // the tile he steps on works first, then the monsters that act on his step
    S.tiles[to] = null; S.hero = to; log('move', {from, to}); band(); effect(c, t, to); band(); if (S.state !== 'play') return;
    arrive(c, to); if (S.state !== 'play') return;
    beside(c, to); if (S.state !== 'play') return;
    leave(c, from);
    if (S.state !== 'play') return;
  } else {
    arrive(c, to);
    if (S.state !== 'play') return;
    const a = ab(to), frozen = S.armed && S.using === 'frostborn', sneak = sneaking;
    let blow = power();
    const fists = blow, behind = 2 * to - from, through = () => {   // Collision: the same hit lands on the tile behind the one he hit: a monster is hurt, a damage tile goes off and is used up
      const b = S.tiles[behind]; if (!passive('collision') || !near(to).includes(behind) || !b || S.state !== 'play') return;
      if (b.m) hurt(c, [{at: behind, from: to}], fists, 'behind'); else if (blastOf(b.kind)) { S.tiles[behind] = null; c.emptied.push(behind); blast(c, b.kind, behind, b.dir, b.plus); }
    };
    if (X[a] && X[a].blow) blow = X[a].blow(blow, to);
    for (const o of monsters()) blow = hook(o, 'blowOn', o, to, blow) ?? blow;
    let hits = 1;
    for (const o of near(to)) if (isMonster(o)) hits += hook(o, 'hits', o, to) || 0;
    S.armed = false;
    t.was = t.life;
    const back = strengthOf(to);   // both hit at the same time: it hits with the fists it had before his hit
    const dealt = harm(c, to, blow, 'fist'); c.hit = true;
    if (!frozen && !sneak) for (let h = 0; h < hits && S.tiles[to]; h++) strike(c, to, back);
    if (S.state !== 'play') return;
    if (blow > 0 && S.tiles[to]) fistTriggers(c, to, dealt);
    if (S.state !== 'play') return;
    killed = blow > 0 && dealt > 0 && S.tiles[to] && S.tiles[to].life <= 0;
    if (!killed) { c.to = -1; c.emptied = c.emptied.filter(at => at !== from); through(); if (S.state !== 'play') return; if (!S.tiles[to]) c.emptied.push(to); endTurn(c, ticks); return; }
    kill(c, to, 'hero'); S.hero = to; log('move', {from, to}); band(); through(); if (S.state !== 'play') return; beside(c, to);
    if (S.state !== 'play') return;
    leave(c, from);
  }
  if (S.state === 'won') return;
  endTurn(c, ticks);
  if (killed && rampage && S.state === 'play' && near(S.hero).some(isMonster)) S.aim = S.rampage = true;   // Legion: the second strike is from his new tile, at what touches him once the board is full again
}
function leave(c, from) { for (const p of monsters()) { if (near(p).includes(from)) hook(p, 'leave', c, p, from); hook(p, 'left', c, p, from); } }
// what a fist hit on a monster sets off
function fistTriggers(c, to, dealt) {
  hook(to, 'hitby', c, to, dealt);
  for (const o of near(to)) if (isMonster(o)) hook(o, 'nearHit', c, o, to, dealt);
}
function endTurn(c, ticks) {
  if (S.state !== 'play') return;
  const present = new Set(S.tiles);                                                                // a monster refilled now came after the hero's move: it does not act in this time
  finish(c); c.emptied = [];                                                                                             // the tile left behind is refilled at once, then time passes
  for (const again of c.again || []) if (S.state === 'play') { blastOnce(c, ...again); finish(c); c.emptied = []; }     // Arcanists' second time, on the board with its new tiles
  if (S.moment) { ticks = 0; S.moment = false; }                                                                         // Frozen moment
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
const ENDED = ['gold', 'chest', 'bonfire', 'mushroom', 'execution'];
function late(at) { const k = S.tiles[at].kind; if (S.bossCame && (k in BLASTS || k in SUPPLIES || ENDED.includes(k))) S.tiles[at] = tile('rest', at); }
// Reedstalkers' passive: a rest ground is a damage tile instead, by the damage tiles' own chances; which one, a look ahead does not know
function dress(at) {
  if (!passive('reedstalkers') || S.tiles[at].kind !== 'rest' || S.sim) return;
  const odds = tileOdds().filter(([k]) => k in BLASTS && (k !== 'fire' || aims('fire', at).length)), all = odds.reduce((n, [, o]) => n + o, 0); let r = rnd2() * all;
  const pick = odds.find(([, o]) => (r -= o) < 0); S.tiles[at] = tile(pick ? pick[0] : 'keg', at);
}
// a random pick of the monsters' turn; the player's preview must not tell it: -1 there, unless only one is possible
const chance = list => list.length === 1 ? list[0] : S.secret ? -1 : list[rnd2() * list.length | 0];
// a monster put onto the board, by the refill or by a unit (family rule 16): what reacts to a new monster
function made(c, at) { if (!isMonster(at)) return; hook(at, 'start', at); for (const o of monsters()) if (o !== at) hook(o, 'made', c, o, at); }
// family rule 16: a killed unit comes back onto the tile the hero just left (it is no longer refilled)
function put(c, at, kind) { if (S.sim || S.tiles[at]) return; const k = c.emptied.indexOf(at); if (k >= 0) c.emptied.splice(k, 1); S.tiles[at] = tile(kind, at); made(c, at); return S.tiles[at]; }

// the page: the player changes hero in the middle of a game; fists, armor, gold and kills stay
function switchHero(who) {
  S.life = own(); S.band = S.shroom = 0;   // the extra fists are Legion's
  Object.assign(S, {who, using: who, uses: Math.max(1, S.uses), armed: false, aim: false, rampage: false, firstTap: null}); S.born = Math.min(START.life, limitOf('life')); S.life = Math.min(S.life, limitOf('life')); S.armor = Math.min(S.armor, limitOf('armor')); settle();
}
// back to a battle left for a while: its board and what was set for it
function resume(s, config) { configure(config); S = s; }
// what the hero hits for on a board that is not the one in play (a replayed moment)
function powerOf(board) { const keep = S; S = board; try { return power(); } finally { S = keep; } }
// the page: the board after the hero's move and the time that passes with it, without the move happening. S.sim: new tiles are unknown; S.secret: random picks of the monsters are not told
function preview(to, aiming) { const keep = S; S = clone(S); S.sim = S.secret = true; try { if (aiming) fire(to); else step(to); return snap(); } finally { S = keep; } }
const HITS = ['frostborn', 'legion', 'bastion'];   // their active is a hit on a touching monster: a step onto it with S.armed on
const turns = i => ['fire', 'knife'].includes(S.tiles[i].kind) ? aims(S.tiles[i].kind, i).filter(d => d !== S.tiles[i].dir) : [];   // the other ways a fireball or knife can point
const GOOD = i => S.tiles[i].kind in SUPPLIES || ['gold', 'shrine', 'rest'].includes(S.tiles[i].kind);   // a tile a maker can change
const heading = i => [0, 1, 2, 3].find(d => toward(S.hero, d) === i);   // the way from the hero to a touching tile
// the tiles an active can be tapped on; act: the one he is using, else his own
function targets(act = S.aim || S.rampage ? S.using : S.who) {
  const h = S.hero, all = [...Array(9).keys()].filter(i => S.tiles[i]), second = S.firstTap !== null, make = (ITEMS[act] || {}).make;
  if (S.rampage) return near(h).filter(isMonster);
  if (HITS.includes(act)) return near(h).filter(i => isMonster(i) && legal(i));
  if (make) return all.filter(i => !isMonster(i) && GOOD(i) && (make !== 'fire' || aims('fire', i).length));
  switch (act) {
    case 'arcanists': return all.filter(i => !isMonster(i));
    case 'collision': return second ? near(S.firstTap).filter(j => S.tiles[j]) : all.filter(i => near(i).some(j => S.tiles[j]));
    case 'thieves': return all;
    case 'reedstalkers': return second ? turns(S.firstTap).map(d => toward(S.firstTap, d)) : all.filter(i => turns(i).length);
    case 'bash': return near(h).filter(isMonster);
    case 'devourers': case 'bribe': return near(h).filter(i => isMonster(i) && S.tiles[i].kind !== 'boss');
    case 'rotborn': case 'reroll': return all.filter(i => isMonster(i) && S.tiles[i].kind !== 'boss');
    case 'duel': return second ? near(S.firstTap).filter(isMonster) : all.filter(i => isMonster(i) && near(i).some(isMonster));
    case 'hush': return all.filter(i => isMonster(i) && S.tiles[i].kind !== 'boss' && !S.tiles[i].hushed);
    case 'harvest': return all.filter(i => !isMonster(i) && GOOD(i));
    case 'moment': return near(h).filter(legal);
    case 'blast_bolt': return all.filter(isMonster);
    case 'blast_fire': case 'blast_knife': { const kind = act.slice(6); return near(h).filter(i => reach(kind, h, heading(i)).length || triggers(kind, h, heading(i)).length); }
  }
  return [];
}
const TWO_TAPS = ['collision', 'reedstalkers', 'duel'];
// why an active cannot be used now, though he has a use left: what it takes from him is not there
const lacks = act => act === 'trade' && !S.armor ? 'No armor' : act === 'bribe' && S.gold < BRIBE ? 'No gold' : act === 'bash' && !S.armor ? 'No armor' : act === 'echo' && !S.last ? 'No tile' : '';
function press(act = S.who) {
  if (S.rampage) { S.aim = S.rampage = false; return; }                                                                  // Legion: no second strike
  if (S.aim) { S.aim = false; S.firstTap = null; if (act === S.using) return; }                                          // the same one again: taken back; another one: that one instead
  if (!usesOf(act) || !activeOn() || lacks(act)) return;                                                                   // none left, or frozen
  S.using = act;
  if (kindOf(act) === 'aim') { S.aim = true; return; }
  const c = newTurn(); spend(act);
  for (const j of monsters()) hook(j, 'used', c, j);
  if (act === 'menders') gain('life', capOf('life'));
  if (act === 'plate') gain('armor', capOf('armor'));
  if (act === 'grenade') { const at = beasts(S.hero); hurt(c, at.map(j => ({at: j, from: S.hero})), 2, 'active'); if (S.state === 'play') gain('life', at.length); endTurn(c); }
  if (act === 'frost') { S.frost = FROST; settle(); log('hush', {at: S.hero}); }
  if (act === 'equal') { for (const j of beasts(S.hero)) S.tiles[j].life = 1; log('cut', {}); }
  if (act === 'echo') { const t = {...S.last}, ways = ['fire', 'knife'].includes(t.kind) ? aims(t.kind, S.hero) : [t.dir]; c.echo = true; if (!ways.includes(t.dir)) t.dir = ways[0]; if (t.dir !== undefined) effect(c, t, S.hero); endTurn(c); }
  if (act === 'cut') {   // golden fists: all past what he or it began with, grown or given from where a monster stands
    for (const i of monsters()) { const t = S.tiles[i]; t.raw = t.mx = t.birth ?? BOSS; t.life = Math.min(t.life, t.mx); t.cut = (t.cut || 0) + (t.xl || 0); t.xl = 0; }
    S.life = Math.min(own(), S.born); S.bandCut += S.band; S.band = S.shroom = 0; log('cut', {});
  }
  if (act === 'trade') { const mine = own(); S.life += Math.min(limitOf('life', passiveOn()), S.armor) - mine; S.armor = Math.min(capOf('armor'), mine); log('trade', {}); }
  if (act === 'blast_keg' || act === 'blast_dynamite') { blast(c, act.slice(6), S.hero, -1); endTurn(c); }
}
function fire(cell) {
  const c = newTurn(), t = S.tiles[cell], was = S.rampage, act = S.using, first = S.firstTap;
  if (TWO_TAPS.includes(act) && !was && first === null) { S.firstTap = cell; return; }
  S.aim = S.rampage = false; S.firstTap = null;
  if (was) { hurt(c, [{at: cell, from: S.hero}], power(), 'fist'); endTurn(c); return; }
  spend(act);
  for (const j of monsters()) hook(j, 'used', c, j);
  if (!activeOn()) return;
  if (HITS.includes(act)) { S.armed = true; step(cell); return; }
  if (act === 'moment') { S.moment = true; step(cell); S.moment = false; return; }
  if (act === 'thieves') { S.sneak = true; step(cell); return; }
  if (act === 'arcanists') { S.tiles[cell] = null; c.emptied.push(cell); effect(c, t, cell); }
  if (act === 'collision') [S.tiles[first], S.tiles[cell]] = [S.tiles[cell], S.tiles[first]];
  if (act === 'reedstalkers') { S.tiles[first].dir = aims(S.tiles[first].kind, first).find(d => toward(first, d) === cell); log('turn', {at: first}); }
  if (act === 'rotborn') hurt(c, [{at: cell, from: S.hero}], monsters().length, 'active');
  if (act === 'devourers') { const n = t.was = t.life; kill(c, cell, 'hero'); S.life += n; log('gain', {stat: 'life', n}); c.hit = true; }   // eaten: its fists are his, past the limit
  if (act === 'reroll') { S.tiles[cell] = null; c.emptied.push(cell); }
  if (act === 'bash') hurt(c, [{at: cell, from: S.hero}], S.armor, 'active');
  if (act === 'hush') { t.hushed = true; log('hush', {at: cell}); }
  if (act === 'bribe') { S.gold -= BRIBE; S.tiles[cell] = tile('rest', cell); log('appear', {at: cell}); }
  if (act === 'harvest') for (let i = 0; i < 9; i++) { const g = S.tiles[i]; if (g && !g.m && g.kind === t.kind) { S.tiles[i] = null; c.emptied.push(i); effect(c, g, i); } }
  if (act === 'duel') { const hit = [[first, strengthOf(cell)], [cell, strengthOf(first)]].map(([at, n]) => [at, harm(c, at, n, 'active')]); c.hit = true; for (const [at, d] of hit) if (d && S.tiles[at] && S.tiles[at].life <= 0) kill(c, at, 'hero'); }
  if (act === 'blast_bolt') blast(c, 'bolt', S.hero, cell);
  if (act === 'blast_fire' || act === 'blast_knife') blast(c, act.slice(6), S.hero, heading(cell));
  if (ITEMS[act] && ITEMS[act].make) { S.tiles[cell] = S.sim ? null : tile(ITEMS[act].make, cell); log('appear', {at: cell}); }
  endTurn(c);
}

// SECTION: PLAYER -- a plain look-ahead player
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
      if (S.who === 'collision') ts.flatMap(a => near(a).filter(b => S.tiles[b] && a < b).map(b => [a, b])).forEach(fire => out.push({fire}));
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
const api = module.exports = {HEROES, ITEMS, acts, actOf, usesOf, lacks, resume, chestOf, dark, beasts, CAP, ACTIVE_KILLS, start, scene, step, press, fire, targets, near, play, options, pick, bestFor, move, state: () => S, set: s => { S = s; }, isMonster, monsters, strengthOf, ab, tile, seeded, legal, fists, power, config: () => cfg, TILE_ODDS, BLASTS};

Object.assign(api, {tryOut, supplied, blastOf, setJudge: f => { judge = f || value; }, learned: () => judge !== value, snap, emit: log, made: (c, at) => { made(c, at); log('appear', {at}); }, preview, powerOf, switchHero, KILLS_FOR_BOSS, rnd2: () => rnd2(), chance, reach, settle, wound1, ODDS, tileOdds, SUPPLIES, capOf, damageOf, amountOf, setAmount, unit: body, grow, put, tick, fists, passiveOn, activeOn, S: () => S, direct, strike, healM, kill, harm, ROWS, COLS, hook, X: () => X});
X = require('./ideas.js')(api);
