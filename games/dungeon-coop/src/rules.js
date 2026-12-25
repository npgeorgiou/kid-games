'use strict';
// SECTION: FIGHT -- the fight of tools/fight.c (built in as WebAssembly), with names instead of numbers
// 1. DATA (tools/units.txt, read by build.py) says who is in the game. 2. fight.c alone decides what happens in a fight. 3. CAMPAIGN below is everything between fights.
const VERBS = 'hit heal burn regen strong next weak hard soft mark stun guard taunt answer root hide block late soon save cure strip steal share push pull shuffle forward back trade summon eat raise pay pierce bash doom infight ward watch wide burst'.split(' ');
const TIMED = 'burn regen strong weak hard soft mark guard taunt answer root hide late soon watch wide'.split(' ');
const HAPPENS = ['', 'hit', 'heal', 'state', 'swap', 'fall', 'new', 'nothing', 'lose', 'item', 'saved', 'stunned', 'round'];
const ON = ['foe', 'own', 'friend', 'me', 'foes', 'friends', 'team'];
const LOOK = 3, LUCK = 8;   // how many of their own moves ahead the enemies plan, with the heroes' answers between; critical hits in a hundred (tools/playtest.py uses the same)

function makeFight(DATA, instance) {
  const X = instance.exports, io = new Int32Array(X.memory.buffer, X.numbers(), 1200), log = new Int32Array(X.memory.buffer, X.happened(), 2000);
  const putUnit = (id, u) => { let p = 0; io[p++] = u.life; io[p++] = u.alert; io[p++] = u.abilities.length;
    for (const a of u.abilities) { for (const v of [a.from, a.on, a.reach, a.all, a.effects.length]) io[p++] = v; for (const e of a.effects) for (const v of e) io[p++] = v; }
    X.set_unit(id); };
  const readState = () => { let p = 0; const s = {round: io[p++], sides: [[], []]}, n = [io[p++], io[p++]];
    for (const d of [0, 1]) for (let r = 0; r < n[d]; r++) { const u = {side: d, rank: r, states: {}};
      for (const k of ['kind', 'id', 'life', 'max', 'acted', 'stun', 'next', 'block', 'save', 'free', 'ward', 'doom', 'doomt']) u[k] = io[p++];
      for (const k of TIMED) { const v = io[p++], t = io[p++]; if (t) u.states[k] = [v, t]; }
      s.sides[d].push(u); }
    return s; };
  // what a hero has on him, spread over the three places fight.c gives him, three effects of one moment in each, in their order
  const putGear = (hero, g) => { for (let k = 0; k < 3; k++) { let p = 0; for (const v of g.stats) io[p++] = k ? 0 : v; for (const h of g.hooks) { const part = h.slice(3 * k, 3 * k + 3); io[p++] = part.length; for (const e of part) for (const v of e) io[p++] = v; } X.set_item(3 * hero + k); } };
  return {
    // heroes: [{kind, lost, ward, gear}], enemies: [kind], both front first; units: how strong each kind is today
    begin(heroes, enemies, units, seed) { units.forEach((u, id) => putUnit(id, u)); heroes.forEach((h, i) => putGear(i, h.gear)); let p = 0; io[p++] = heroes.length;
      heroes.forEach((h, i) => { for (const v of [h.kind, h.lost || 0, h.ward || 0, 3, 3 * i, 3 * i + 1, 3 * i + 2]) io[p++] = v; });
      io[p++] = enemies.length; for (const e of enemies) io[p++] = e; X.begin(seed, LUCK); },
    state() { X.state_now(); return readState(); },
    next() { const n = X.next_turn(); return n < 0 ? null : {side: n >> 2, rank: n & 3}; },
    options(side, rank) { const n = X.may(side, rank), o = []; for (let i = 0; i < n; i++) o.push({ab: io[2 * i], to: io[2 * i + 1]}); return o; },
    would(side, rank, o) { X.would(side, rank, o.ab, o.to); return readState(); },
    play(side, rank, o) { X.play(side, rank, o.ab, o.to); },
    think(side, rank, look = LOOK) { const n = X.think(side, rank, look); return {ab: (n >> 3) - 2, to: n & 7}; },
    order() { const n = X.order(); return Array.from(io.subarray(0, n), v => ({side: v >> 4, id: v & 15})); },
    happened() { const n = X.happenings(), out = []; for (let i = 0; i < n; i += 5) out.push({what: HAPPENS[log[i]], side: log[i + 1], id: log[i + 2], a: log[i + 3], b: log[i + 4]}); return out; },
  };
}

// SECTION: CAMPAIGN -- the nine fires, the rooms, loot and training; nothing here draws
// The nine stations of the chain, Loulon first (corpus/byzantine-border.md, source 98). enemies: who holds the beacon; hero: who joins when it burns.
const BEACONS = [
  {name: 'Loulon', enemies: ['Devourers'], hero: 'Maximou', rooms: 3},
  {name: 'Argaios', enemies: ['Growers'], hero: 'Beauty', rooms: 3},
  {name: 'Samos', enemies: ['Reedstalkers'], hero: 'Kostantis', rooms: 3},
  {name: 'Aigilon', enemies: ['Rotborn'], hero: 'Veil bearer', rooms: 4},
  {name: 'Mamas', enemies: ['Ascendants'], hero: 'Monk', rooms: 4},
  {name: 'Kyrizos', enemies: ['Collision'], hero: 'Symeon', rooms: 4},
  {name: 'Mokilos', enemies: ['Arcanists', 'Bastion'], hero: 'Master builder', rooms: 4},
  {name: 'Saint Auxentius', enemies: ['Legion', 'Frostborn'], hero: 'Hardrada', rooms: 5},
  {name: 'Pharos', enemies: ['Menders'], hero: null, rooms: 5},
];
const FIRST_HEROES = ['Digenes', 'Healer', 'Skoutatos', 'Kallinikos'], ROAMING = ['Thieves'];   // the Kallikantzaroi can be met anywhere
const PLACES = ['tower', 'bridge', 'spring', 'cave', 'city'];
const COINS = {fallen: 1, jar: 5, flame: 3, swift: 3, dare: 6, pay: 5}, SWIFT = 5, DUSK = 25, MANY = 3, PRICE = [6, 9], MOST = 2, SLOTS = 3, SATCHEL = 4, FLAMES = 3, FIRST_ITEMS = ['Military belt', 'Horn', 'Pavise', 'Chain shirt', 'Honey bread'], FIRST_PACK = ['Fire pot', 'Planks'];
const STEP = {hit: 2, pierce: 2, bash: 2, heal: 2, burn: 1, regen: 1, strong: 1, next: 2, weak: 1, hard: 1, soft: 1, block: 3, answer: 2, doom: 3, infight: 2, ward: 1};
const SIDE = {'': 0, me: 1, friends: 2, foes: 3, front: 4};
const effects = text => text.split(', ').map(t => { const w = t.split(' '), who = w[0] in SIDE ? w.shift() : ''; return [SIDE[who], VERBS.indexOf(w[0]), +w[1] || 0, +w[2] || 0, 0]; });   // written as in tools/units.txt

// What a fight starts with. each: on both heroes; foes: on the enemies. The rule of a place holds for everyone in it.
const RULES = {
  tower: {name: 'Falling stones', says: 'At the end of the first round everyone, friend and enemy, loses 3 life.', each: 'me doom 3 1', foes: 'foes doom 3 1'},
  bridge: {name: 'Narrow bridge', says: 'Nobody can change place in the first two rounds.', each: 'me root 2', foes: 'foes root 2'},
  spring: {name: 'Healing water', says: 'Everyone heals 2 a round for three rounds.', each: 'me regen 2 3', foes: 'foes regen 2 3'},
  cave: {name: 'Darkness', says: 'The first hit on each one does nothing.', each: 'me ward 1', foes: 'foes ward 1'},
  city: {name: 'Narrow streets', says: 'Everyone hits for +2 in the first two rounds.', each: 'me strong 2 2', foes: 'foes strong 2 2'},
};
// Dangers of a road: how ready the enemies are when the heroes come in
const DANGERS = [
  {name: 'Ambush', says: 'the enemies act first in the first round', foes: 'foes soon 1'},
  {name: 'On guard', says: 'every enemy has a shield of 3', foes: 'foes block 3'},
  {name: 'Fury', says: 'the enemies hit for +1 for three rounds', foes: 'foes strong 1 3'},
  {name: 'Thorns', says: 'whoever hits an enemy loses 2 life, for two rounds', foes: 'foes answer 2 2'},
  {name: 'Hard skin', says: 'every hit on an enemy is 1 smaller for three rounds', foes: 'foes hard 1 3'},
  {name: 'Evil eye', says: 'every hit on the heroes is 1 bigger for three rounds', each: 'me soft 1 3'},
];
// Used up: one before a fight, when the enemies already stand there
const PACK = [
  {name: 'Fire pot', says: 'Every enemy burns for 1 a round, three rounds.', foes: 'foes burn 1 3', icon: '4-nature/fire'},
  {name: 'Planks', says: 'Each hero gets a shield of 5.', each: 'me block 5', icon: '4-nature/wood'},
  {name: 'Smoke', says: 'All enemies act last in the first round.', foes: 'foes late 1', icon: '4-nature/fog'},
  {name: 'Holy water', says: 'Takes every good thing from the enemies and every bad one from the heroes.', each: 'me cure', foes: 'foes strip', icon: '5-food/a-bottle-of-water'},
  {name: 'Strong wine', says: 'Both heroes hit for +2 for two rounds.', each: 'me strong 2 2', icon: '5-food/liquor'},
  {name: 'Cheese pie', says: 'Each hero heals 8.', each: 'me heal 8', icon: '5-food/plate'},
  {name: 'Dust', says: 'Every enemy hits for −2 for two rounds.', foes: 'foes weak 2 2', icon: '4-nature/wind'},
  {name: 'Rope', says: 'The front enemy is dragged to the last place.', foes: 'front push 3', icon: '2-items/attach'},
  {name: 'Catapult', says: 'A stone falls on the front enemy at the end of the first round: 7 damage.', foes: 'front doom 7 1', icon: '4-nature/meteor'},
  {name: 'Oil of the saint', says: 'The first hit on each hero does nothing.', each: 'me ward 1', icon: '5-food/potion'},
];
// Two items that belong together: worn by the party, by one hero or by both, they give both heroes more
const PAIRS = [
  {items: ['War drum', 'Horn'], stats: [0, 0, 1, 0, 0, 0]}, {items: ['Second shield', 'Shield boss'], stats: [0, 0, 0, 1, 0, 0]}, {items: ['Honey bread', 'Wineskin'], stats: [5, 0, 0, 0, 0, 0]}, {items: ['Net', 'Hook'], stats: [0, 0, 1, 0, 0, 0]},
  {items: ['Winged sandals', 'Riding crop'], stats: [0, 6, 0, 0, 0, 0]}, {items: ['Myrrh', 'Prayer rope'], stats: [0, 0, 0, 0, 0, 2]}, {items: ['Flint', 'Naphtha flask'], stats: [0, 0, 0, 0, 1, 0]}, {items: ['Lion skin', 'Fasting beads'], stats: [6, 0, 0, 0, 0, 0]},
];
// A lesson makes an ability stronger or, once, teaches it a trick: what the ability also does from then on
const TRICKS = {
  Kallinikos: ['soft 1 2', 'burn 2 2', 'cure'], Healer: ['block 4', 'weak 2 2', 'hard 1 2'], Skoutatos: ['me block 3', 'me strong 2 2', 'soft 2 2'], 'Veil bearer': ['me hard 2 2', 'heal 5', 'me block 5'],
  Monk: ['me heal 3', 'ward 1', 'strip'], Digenes: ['me heal 3', 'weak 2 2', 'soft 2 2'], Beauty: ['late 1', 'burn 1 3', 'weak 2 2'], Kostantis: ['me heal 3', 'me regen 2 2', 'burn 1 2'],
  Maximou: ['soft 2 2', 'weak 2 1', 'regen 3 2'], Hardrada: ['soft 3 2', 'me block 3', 'strong 2 2'], 'Master builder': ['push 1', 'soft 2 2', 'next 3'], Symeon: ['friends regen 2 3', 'late 2', 'hard 2 2'],
};
// What the heroes find after a fight; they take one of three, and one more for each danger of the room
// oil and feast cost coins, the grave and the master cost life, the dare makes the next room more dangerous
const FINDS = ['chest', 'jar', 'fountain', 'candle', 'basket', 'whetstone', 'grave', 'oil', 'feast', 'master', 'dare'];
const ROAD = [[0, 1], [0, 1], [0, 1], [0, 2], [1, 2], [1, 2], [1, 2], [1, 2], [1, 2]], GATE = [0, 0, 1, 1, 1, 1, 2, 2, 2];   // how many dangers stand behind the two doors of each beacon's rooms, and in its last room
const LONG_ROAD = 9;   // after the ninth fire: rooms without end, as far as one goes
const MARKET = {items: 3, pack: 3, item: 8, supply: 3};

function makeCampaign(DATA, random = Math.random) {
  const kind = name => DATA.units.findIndex(u => u.name === name), pick = a => a[Math.floor(random() * a.length)], itemId = name => DATA.items.findIndex(i => i.name === name);
  const mix = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const fresh = () => ({lit: 0, open: 0, heroes: FIRST_HEROES.slice(), party: ['Digenes', 'Healer'], coins: 0, items: FIRST_ITEMS.map(itemId), pack: FIRST_PACK.map(n => PACK.findIndex(p => p.name === n)), worn: {}, trained: {}, market: null, flames: {}, far: 0, road: null, fast: false});
  const levels = (s, hero) => ({ability: [0, 0, 0], trick: [0, 0, 0], ...s.trained[hero]});
  const taught = (s, hero, i) => { const t = levels(s, hero); return t.ability[i] + t.trick[i]; };
  function trainedUnit(u, t) {
    return {...u, abilities: u.abilities.map((a, i) => { const n = t.ability[i], list = a.effects.map(e => e.slice()); if (!n && !t.trick[i]) return a;
      if (n) { const k = list.findIndex(e => STEP[VERBS[e[1]]]); if (k >= 0) list[k][2] += n * STEP[VERBS[list[k][1]]]; else list.push([1, VERBS.indexOf('heal'), 4 * n, 0, 0]); }
      if (t.trick[i]) list.push(...effects(TRICKS[u.name][i]));
      return {...a, effects: list}; })};
  }
  // everyone as he is: heroes with what they learnt, enemies the same at every beacon
  const units = s => DATA.units.map(u => u.side === 'hero' ? trainedUnit(u, levels(s, u.name)) : u);
  const wornBy = (s, hero) => (s.worn[hero] || []).filter(i => i != null).map(i => DATA.items[i]);
  const pairs = s => { const on = s.party.flatMap(h => wornBy(s, h)).map(i => i.name); return PAIRS.filter(p => p.items.every(n => on.includes(n))); };
  const numbers = (s, hero) => wornBy(s, hero).concat(pairs(s)).reduce((sum, i) => sum.map((n, k) => n + i.stats[k]), [0, 0, 0, 0, 0, 0]);
  const fullLife = (s, hero) => DATA.units[kind(hero)].life + numbers(s, hero)[0];
  // everything both heroes bring into the fight, in the order it happens: the place, the dangers, their items, what they used
  function gear(s, e) {
    const out = s.party.map(h => { const stats = numbers(s, h); stats[2] += e.sharp; return {stats, hooks: wornBy(s, h).reduce((all, i) => all.map((x, k) => x.concat(i.hooks[k])), DATA.items[0].hooks.map(() => []))}; });
    const deep = 1 + Math.floor(e.at / 10), danger = e.room.danger.map(d => DANGERS[d]), used = e.use == null ? {} : PACK[s.pack[e.use]], rule = RULES[e.room.place] || {}, START = 3 * 3;
    const list = (x, k) => x[k] ? effects(x[k]) : [], worse = l => l.map(f => { const g = f.slice(); if (g[3]) g[2] *= deep; return g; });
    const each = [...list(rule, 'each'), ...danger.flatMap(d => worse(list(d, 'each')))], foes = [...list(rule, 'foes'), ...danger.flatMap(d => worse(list(d, 'foes')))], first = [each.slice(), each.slice()], last = [list(used, 'each'), [...list(used, 'foes'), ...list(used, 'each')]];
    for (const f of foes) { const i = first[0].length + out[0].hooks[0].length + last[0].length < START ? 0 : 1; first[i].push(f); }
    out.forEach((g, i) => { g.hooks[0] = [...first[i], ...g.hooks[0], ...last[i]]; if (g.hooks[0].length > START) throw Error('more than a hero can start with'); });
    return out;
  }
  // four different kinds of a family, each where most of its abilities work
  function group(faction) {
    const fam = mix(DATA.units.map((u, i) => i).filter(i => DATA.units[i].side === 'enemy' && DATA.units[i].faction === faction)).slice(0, 4), able = (i, r) => { const a = DATA.units[i].abilities; return a.filter(x => x.from >> r & 1).length / a.length; };
    let best = -1, out = fam;
    const walk = (left, line, n) => { if (!left.length) { if (n > best) { best = n; out = line; } return; } left.forEach((k, i) => walk(left.filter((_, j) => j !== i), [...line, k], n + able(k, line.length))); };
    walk(fam, [], 0); return out;
  }
  const known = b => [...new Set(BEACONS.slice(0, b + 1).flatMap(x => x.enemies).concat(ROAMING))];
  const dangers = n => mix(DANGERS.map((_, i) => i)).slice(0, n);
  function door(e, last, n) {
    const others = known(e.beacon).filter(f => f !== e.met), place = last ? 'beacon' : pick(PLACES.filter(p => p !== (e.room && e.room.place)));
    return {place, faction: last ? pick(BEACONS[e.beacon].enemies) : pick(others), danger: dangers(n)};
  }
  const chest = s => mix(DATA.items.map((_, i) => i).filter(i => !s.items.includes(i))).slice(0, 3);
  const give = (s, n) => { const got = []; while (got.length < n && s.pack.length < SATCHEL) { const p = pick(PACK.map((_, i) => i).filter(i => !s.pack.includes(i))); s.pack.push(p); got.push(p); } return got; };
  // the tricks an old master can teach today
  const masters = s => mix(s.party.flatMap(hero => [0, 1, 2].filter(i => taught(s, hero, i) < MOST && !levels(s, hero).trick[i]).map(i => ({hero, i})))).slice(0, 3);
  const restock = s => { s.market = {items: chest(s).slice(0, MARKET.items), pack: mix(PACK.map((_, i) => i)).slice(0, MARKET.pack)}; };
  return {
    fresh, levels, taught, units, fullLife, group, kind, pairs, chest, masters, restock, wornBy,
    setOut(s, beacon) {
      const long = beacon === LONG_ROAD, e = {beacon, long, at: 0, rooms: long ? 1e9 : BEACONS[beacon].rooms, flames: long ? 1 : FLAMES, step: 'fight', offer: null, left: 0, next: null, dared: false, life: s.party.map(h => fullLife(s, h)), ward: [0, 0], sharp: 0, use: null, met: null, room: null};
      e.room = door(e, false, 0); if (!long) e.room.faction = BEACONS[beacon].enemies[0]; e.met = e.room.faction; e.enemies = group(e.room.faction); restock(s); s.road = e; e.party = s.party.slice(); return e; },
    // the expedition of a game that was closed goes on where it was
    goOn(s) { s.party = s.road.party.slice(); s.road.life = s.party.map((h, i) => Math.max(1, Math.min(fullLife(s, h), s.road.life[i]))); return s.road; },
    leave(s) { s.road = null; },
    heroes(s, e) { const g = gear(s, e); return s.party.map((h, i) => ({kind: kind(h), lost: fullLife(s, h) - e.life[i], ward: e.ward[i], gear: g[i]})); },
    swap(s, e) { s.party.reverse(); e.life.reverse(); e.ward.reverse(); e.party = s.party.slice(); },
    spend(s, e) { if (e.use != null) s.pack.splice(e.use, 1); e.use = null; },   // once the fight has begun
    // after a won fight: the one who fell stands up again with a third of his life
    // whoever wins fast finds the enemies' purse before it is carried off
    won(s, e, lives, fallen, rounds) { const swift = rounds <= SWIFT ? COINS.swift : 0; s.coins += swift; e.step = this.isLast(e) ? 'light' : 'find'; e.offer = null; e.life = s.party.map((h, i) => lives[i] > 0 ? lives[i] : Math.ceil(fullLife(s, h) / 3)); e.ward = [0, 0]; s.coins += COINS.fallen * fallen; if (e.long) s.far = Math.max(s.far, e.at + 1); return swift; },
    // the same room again, rested: a hurt pair that must repeat a fight half alive only loses again (tools/campaign.js). It costs one of the flames they carry.
    canTry: e => e.flames > 1,
    again(s, e) { e.flames--; e.step = 'fight'; e.life = s.party.map(h => fullLife(s, h)); },
    finds(s, e) { if (!e.offer) { const can = {chest: chest(s).length, grave: chest(s).length, basket: s.pack.length < SATCHEL, oil: s.coins >= COINS.pay && e.flames < FLAMES, feast: s.coins >= COINS.pay && s.party.some((h, i) => e.life[i] < fullLife(s, h)), master: masters(s).length}; e.offer = mix(FINDS.filter(f => !(f in can) || can[f])).slice(0, 3); e.left = this.takes(e); } return e.offer; },
    takes: e => Math.min(3, 1 + e.room.danger.length),
    canPay: (s, find) => !['oil', 'feast'].includes(find) || s.coins >= COINS.pay,
    take(s, e, find, item) {   // item: the one chosen of those in the chest or the grave, or of what the master teaches
      const which = e.offer ? e.offer.indexOf(find) : -1; if (which >= 0) { e.offer = e.offer.map((f, k) => k === which ? null : f); e.left--; }
      if ((find === 'chest' || find === 'grave' || find === 'master') && item == null) find = 'jar';   // nothing is left to find
      const all = n => { e.life = s.party.map((h, i) => Math.max(1, Math.min(fullLife(s, h), e.life[i] + Math.ceil(fullLife(s, h) * n)))); };
      if (find === 'jar') { s.coins += COINS.jar; return {coins: COINS.jar}; }
      if (find === 'fountain') { all(.5); return {}; }
      if (find === 'oil') { s.coins -= COINS.pay; e.flames++; return {}; }
      if (find === 'feast') { s.coins -= COINS.pay; all(1); return {}; }
      if (find === 'dare') { e.dared = true; s.coins += COINS.dare; return {coins: COINS.dare}; }
      if (find === 'master') { const t = levels(s, item.hero), n = t.trick.slice(); n[item.i] = 1; s.trained[item.hero] = {...t, trick: n}; all(-.25); return {taught: item}; }
      if (find === 'candle') { e.ward = [1, 1]; return {}; }
      if (find === 'basket') return {pack: give(s, 2)};
      if (find === 'whetstone') { e.sharp++; return {}; }
      s.items.push(item); if (find === 'grave') { all(-.25); s.coins += COINS.jar; return {item, coins: COINS.jar}; }
      return {item};
    },
    doors(e) {
      if (e.next) return e.next; const more = e.dared ? 1 : 0, count = n => Math.min(MANY, n + more); e.dared = false; e.step = 'door';
      if (!e.long && e.at + 2 >= e.rooms) return e.next = [door(e, true, count(GATE[e.beacon]))];
      const n = e.long ? [Math.floor(e.at / 3), 1 + Math.floor(e.at / 3)] : ROAD[e.beacon], a = door(e, false, count(n[0])); let b; do b = door(e, false, count(n[1])); while (b.place === a.place || known(e.beacon).length > 2 && b.faction === a.faction); return e.next = mix([a, b]); },
    enter(e, room) { e.at++; e.next = null; e.step = 'fight'; e.room = room; e.met = room.faction; e.enemies = group(room.faction); },
    isLast: e => e.at + 1 >= e.rooms,
    // the fire is lit; every flame still carried is worth coins, the first time
    light(s, e) { s.road = null; const first = e.beacon === s.lit; let hero = null, coins = 0; if (first) { s.lit++; s.open = Math.max(s.open, s.lit); coins = COINS.flame * e.flames; s.coins += coins; hero = BEACONS[e.beacon].hero; if (hero && !s.heroes.includes(hero)) s.heroes.push(hero); else hero = null; } s.flames[e.beacon] = Math.max(s.flames[e.beacon] || 0, e.flames); return {first, hero, coins}; },
    price: (s, hero, i) => PRICE[taught(s, hero, i)] || 0,
    train(s, hero, i, trick) { const p = this.price(s, hero, i), t = levels(s, hero); if (!p || s.coins < p || trick && t.trick[i]) return false; const w = trick ? 'trick' : 'ability', n = t[w].slice(); n[i]++; s.trained[hero] = {...t, [w]: n}; s.coins -= p; return true; },
    buy(s, what, k) { const id = s.market[what][k], p = what === 'items' ? MARKET.item : MARKET.supply; if (id == null || s.coins < p || what === 'pack' && s.pack.length >= SATCHEL) return false; s.coins -= p; s.market[what][k] = null; (what === 'items' ? s.items : s.pack).push(id); return true; },
    wear(s, hero, slot, item) { for (const h in s.worn) s.worn[h] = s.worn[h].map(x => x === item ? null : x); const w = s.worn[hero] || Array(SLOTS).fill(null); w[slot] = item; s.worn[hero] = w; },
    bare(s, hero, slot) { if (s.worn[hero]) s.worn[hero][slot] = null; },
  };
}
if (typeof module !== 'undefined') module.exports = {makeFight, makeCampaign, effects, BEACONS, RULES, DANGERS, PACK, PAIRS, TRICKS, LONG_ROAD, VERBS, TIMED, ON, COINS, PRICE, MOST, SWIFT};
