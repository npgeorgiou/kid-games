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
    // heroes: [{kind, lost, gear}], enemies: [kind], both front first; units: how strong each kind is today
    begin(heroes, enemies, units, seed) { units.forEach((u, id) => putUnit(id, u)); heroes.forEach((h, i) => putGear(i, h.gear)); let p = 0; io[p++] = heroes.length;
      heroes.forEach((h, i) => { for (const v of [h.kind, h.lost || 0, 0, 3, 3 * i, 3 * i + 1, 3 * i + 2]) io[p++] = v; });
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

// SECTION: CAMPAIGN -- the nine fires, the ten battles to each, healing, gold and training; nothing here draws
// The nine stations of the chain, Loulon first (corpus/byzantine-border.md, source 98). enemies: who holds the beacon; hero: who joins when it burns.
const BEACONS = [
  {name: 'Loulon', enemies: ['Devourers'], hero: 'Maximou'},
  {name: 'Argaios', enemies: ['Growers', 'Thieves'], hero: 'Beauty'},
  {name: 'Samos', enemies: ['Reedstalkers'], hero: 'Kostantis'},
  {name: 'Aigilon', enemies: ['Rotborn'], hero: 'Veil bearer'},
  {name: 'Mamas', enemies: ['Ascendants'], hero: 'Monk'},
  {name: 'Kyrizos', enemies: ['Collision'], hero: 'Symeon'},
  {name: 'Mokilos', enemies: ['Arcanists', 'Bastion'], hero: 'Master builder'},
  {name: 'Saint Auxentius', enemies: ['Legion', 'Frostborn'], hero: 'Hardrada'},
  {name: 'Pharos', enemies: ['Menders'], hero: null},
];
const FIRST_HEROES = ['Digenes', 'Healer', 'Skoutatos', 'Kallinikos'];
const PLACES = ['tower', 'bridge', 'spring', 'cave', 'city'];
const BATTLES = 10, COINS = {battle: 3, flame: 3, swift: 3}, SWIFT = 5, DUSK = 25, PRICE = [6, 9], MOST = 2, SLOTS = 3, FLAMES = 3, FIRST_ITEMS = ['Military belt', 'Horn', 'Pavise', 'Chain shirt', 'Honey bread'];
const STEP = {hit: 2, pierce: 2, bash: 2, heal: 2, burn: 1, regen: 1, strong: 1, next: 2, weak: 1, hard: 1, soft: 1, block: 3, answer: 2, doom: 3, infight: 2, ward: 1};
const SIDE = {'': 0, me: 1, friends: 2, foes: 3, front: 4};
const effects = text => text.split(', ').map(t => { const w = t.split(' '), who = w[0] in SIDE ? w.shift() : ''; return [SIDE[who], VERBS.indexOf(w[0]), +w[1] || 0, +w[2] || 0, 0]; });   // written as in tools/units.txt

// Two items that belong together: worn by the party, by one hero or by both, they give both heroes more
const PAIRS = [
  {items: ['War drum', 'Horn'], stats: [0, 0, 1, 0, 0, 0]}, {items: ['Second shield', 'Shield boss'], stats: [0, 0, 0, 1, 0, 0]}, {items: ['Honey bread', 'Wineskin'], stats: [5, 0, 0, 0, 0, 0]}, {items: ['Net', 'Hook'], stats: [0, 0, 1, 0, 0, 0]},
  {items: ['Winged sandals', 'Riding crop'], stats: [0, 6, 0, 0, 0, 0]}, {items: ['Myrrh', 'Prayer rope'], stats: [0, 0, 0, 0, 0, 2]}, {items: ['Flint', 'Naphtha flask'], stats: [0, 0, 0, 0, 1, 0]}, {items: ['Lion skin', 'Fasting beads'], stats: [6, 0, 0, 0, 0, 0]},
];
// A lesson makes an ability stronger or, once, teaches it a trick: what the ability also does from then on
const TRICKS = {
  Kallinikos: ['soft 1 2', 'burn 2 2', 'cure'], Healer: ['block 4', 'weak 2 2', 'soft 1 2'], Skoutatos: ['me block 3', 'me strong 2 2', 'weak 2 2'], 'Veil bearer': ['me hard 2 2', 'heal 5', 'push 1'],
  Monk: ['me heal 3', 'ward 1', 'strip'], Digenes: ['me heal 3', 'weak 2 2', 'soft 2 2'], Beauty: ['late 1', 'burn 1 3', 'weak 2 2'], Kostantis: ['me heal 3', 'me regen 2 2', 'block 4'],
  Maximou: ['soft 2 2', 'weak 2 1', 'regen 3 2'], Hardrada: ['soft 3 2', 'me block 3', 'strong 2 2'], 'Master builder': ['push 1', 'soft 2 2', 'next 3'], Symeon: ['friends regen 2 3', 'late 2', 'weak 2 2'],
};
// Between two battles lie these healing items; the heroes take one. part: how much of the full life comes back; both: to both heroes, else to the one they choose
const HEALING = {bread: {both: true, part: 1 / 4}, herbs: {both: false, part: 1 / 2}};
const LONG_ROAD = 9;   // after the ninth fire: battles without end, another family after every ten
const MARKET = {items: 3, item: 8};

function makeCampaign(DATA, random = Math.random) {
  const kind = name => DATA.units.findIndex(u => u.name === name), pick = a => a[Math.floor(random() * a.length)], itemId = name => DATA.items.findIndex(i => i.name === name);
  const mix = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const fresh = () => ({lit: 0, open: 0, heroes: FIRST_HEROES.slice(), party: ['Digenes', 'Healer'], coins: 0, items: FIRST_ITEMS.map(itemId), worn: {}, trained: {}, market: null, flames: {}, far: 0, march: null, fast: false});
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
  // everything both heroes bring into the fight
  const gear = s => s.party.map(h => ({stats: numbers(s, h), hooks: wornBy(s, h).reduce((all, i) => all.map((x, k) => x.concat(i.hooks[k])), DATA.items[0].hooks.map(() => []))}));
  // who stands in a battle: one of the groups made by hand for the family, front first, with the same enemy twice or more
  const group = (faction, before = []) => pick(DATA.groups[faction].filter(g => new Set(g).size < g.length && g.join() !== before.join())).slice();
  const FAMILIES = Object.keys(DATA.groups);
  // the next battle of an expedition: another place, the same family from the first battle to the last
  function battle(e) {
    const last = e.at + 1 >= e.battles; e.step = 'fight'; if (e.long && e.at % BATTLES === 0) e.family = pick(FAMILIES.filter(f => f !== e.family));
    e.place = last ? 'beacon' : pick(PLACES.filter(p => p !== e.place)); e.enemies = group(e.family, e.enemies);
  }
  const chest = s => mix(DATA.items.map((_, i) => i).filter(i => !s.items.includes(i))).slice(0, 3);
  const restock = s => { s.market = {items: chest(s).slice(0, MARKET.items)}; };
  return {
    fresh, levels, taught, units, fullLife, group, kind, pairs, restock, wornBy,
    setOut(s, beacon) {
      const long = beacon === LONG_ROAD, e = {beacon, long, at: 0, battles: long ? 1e9 : BATTLES, flames: long ? 1 : FLAMES, life: s.party.map(h => fullLife(s, h)), family: long ? null : pick(BEACONS[beacon].enemies)};
      battle(e); restock(s); s.march = e; e.party = s.party.slice(); return e; },
    // the expedition of a game that was closed goes on where it was
    goOn(s) { s.party = s.march.party.slice(); s.march.life = s.party.map((h, i) => Math.max(1, Math.min(fullLife(s, h), s.march.life[i]))); return s.march; },
    leave(s) { s.march = null; },
    heroes(s, e) { const g = gear(s); return s.party.map((h, i) => ({kind: kind(h), lost: fullLife(s, h) - e.life[i], gear: g[i]})); },
    // after a won battle: the one who fell stands up again with a third of his life. The gold is found once, at the end, and more for a swift win
    won(s, e, lives, rounds) {
      const gold = COINS.battle, swift = rounds <= SWIFT ? COINS.swift : 0; s.coins += gold + swift; e.step = this.isLast(e) ? 'light' : 'find';
      e.life = s.party.map((h, i) => lives[i] > 0 ? lives[i] : Math.ceil(fullLife(s, h) / 3)); if (e.long) s.far = Math.max(s.far, e.at + 1); return {gold, swift};
    },
    // the same room again, rested: a hurt pair that must repeat a fight half alive only loses again (tools/campaign.js). It costs one of the flames they carry.
    canTry: e => e.flames > 1,
    again(s, e) { e.flames--; e.step = 'fight'; e.life = s.party.map(h => fullLife(s, h)); },
    // the healing item is used at once: by both heroes, or by the one chosen; then they go on
    heal(s, e, item, hero) { const {both, part} = HEALING[item]; e.life = s.party.map((h, i) => both || i === hero ? Math.min(fullLife(s, h), e.life[i] + Math.ceil(fullLife(s, h) * part)) : e.life[i]); e.at++; battle(e); },
    isLast: e => e.at + 1 >= e.battles,
    // the fire is lit; every flame still carried is worth coins, the first time
    light(s, e) { s.march = null; const first = e.beacon === s.lit; let hero = null, coins = 0; if (first) { s.lit++; s.open = Math.max(s.open, s.lit); coins = COINS.flame * e.flames; s.coins += coins; hero = BEACONS[e.beacon].hero; if (hero && !s.heroes.includes(hero)) s.heroes.push(hero); else hero = null; } s.flames[e.beacon] = Math.max(s.flames[e.beacon] || 0, e.flames); return {first, hero, coins}; },
    price: (s, hero, i) => PRICE[taught(s, hero, i)] || 0,
    train(s, hero, i, trick) { const p = this.price(s, hero, i), t = levels(s, hero); if (!p || s.coins < p || trick && t.trick[i]) return false; const w = trick ? 'trick' : 'ability', n = t[w].slice(); n[i]++; s.trained[hero] = {...t, [w]: n}; s.coins -= p; return true; },
    buy(s, k) { const id = s.market.items[k]; if (id == null || s.coins < MARKET.item) return false; s.coins -= MARKET.item; s.market.items[k] = null; s.items.push(id); return true; },
    wear(s, hero, slot, item) { for (const h in s.worn) s.worn[h] = s.worn[h].map(x => x === item ? null : x); const w = s.worn[hero] || Array(SLOTS).fill(null); w[slot] = item; s.worn[hero] = w; },
    bare(s, hero, slot) { if (s.worn[hero]) s.worn[hero][slot] = null; },
  };
}
if (typeof module !== 'undefined') module.exports = {makeFight, makeCampaign, effects, BEACONS, PAIRS, TRICKS, LONG_ROAD, VERBS, TIMED, ON, COINS, HEALING, BATTLES, PRICE, MOST, SWIFT};
