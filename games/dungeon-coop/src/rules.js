'use strict';
// SECTION: FIGHT -- the fight of tools/fight.c (built in as WebAssembly), with names instead of numbers
// 1. DATA (tools/units.txt, read by build.py) says who is in the game. 2. fight.c alone decides what happens in a fight. 3. CAMPAIGN below is everything between fights.
const VERBS = 'hit heal burn regen strong next weak hard soft mark stun guard taunt answer root hide block late soon save cure strip steal share push pull shuffle forward back trade summon eat raise pay pierce bash doom infight ward'.split(' ');
const TIMED = 'burn regen strong weak hard soft mark guard taunt answer root hide late soon'.split(' ');
const HAPPENS = ['', 'hit', 'heal', 'state', 'swap', 'fall', 'new', 'nothing', 'lose', 'item', 'saved', 'stunned', 'round'];
const ON = ['foe', 'own', 'friend', 'me', 'foes', 'friends', 'team'];
const LOOK = 6, LUCK = 8;   // how many actions ahead the enemies plan; critical hits in a hundred (tools/playtest.py uses the same)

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
  DATA.items.forEach((it, id) => { let p = 0; for (const v of it.stats) io[p++] = v; for (const h of it.hooks) { io[p++] = h.length; for (const e of h) for (const v of e) io[p++] = v; } X.set_item(id); });
  return {
    // heroes: [{kind, lost, ward, items}], enemies: [kind], both front first; units: how strong each kind is today
    begin(heroes, enemies, units, seed) { units.forEach((u, id) => putUnit(id, u)); let p = 0; io[p++] = heroes.length;
      for (const h of heroes) { io[p++] = h.kind; io[p++] = h.lost || 0; io[p++] = h.ward || 0; io[p++] = h.items.length; for (const i of h.items) io[p++] = i; }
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
  {name: 'Loulon', enemies: ['Legion'], hero: 'Maximou', rooms: 3},
  {name: 'Argaios', enemies: ['Growers'], hero: 'Beauty', rooms: 3},
  {name: 'Samos', enemies: ['Reedstalkers'], hero: 'Kostantis', rooms: 3},
  {name: 'Aigilon', enemies: ['Rotborn'], hero: 'Veil bearer', rooms: 4},
  {name: 'Mamas', enemies: ['Ascendants'], hero: 'Monk', rooms: 4},
  {name: 'Kyrizos', enemies: ['Collision'], hero: 'Symeon', rooms: 4},
  {name: 'Mokilos', enemies: ['Arcanists', 'Bastion'], hero: 'Master builder', rooms: 4},
  {name: 'Saint Auxentius', enemies: ['Devourers', 'Frostborn'], hero: 'Hardrada', rooms: 5},
  {name: 'Pharos', enemies: ['Menders'], hero: null, rooms: 5},
];
const FIRST_HEROES = ['Digenes', 'Healer', 'Skoutatos', 'Kallinikos'], ROAMING = ['Thieves'];   // the Kallikantzaroi can be met anywhere
const PLACES = ['tower', 'bridge', 'spring', 'cave', 'city'];
const FINDS = ['chest', 'jar', 'fountain', 'candle'];   // an item, coins, life, one hit less for each
const COINS = {fallen: 1, jar: 5}, PRICE = {life: 4, ability: 6}, MOST = {life: 3, ability: 2}, LIFE_STEP = 4, SLOTS = 3;
const STEP = {hit: 2, pierce: 2, bash: 2, heal: 2, burn: 1, regen: 1, strong: 1, next: 2, weak: 1, hard: 1, soft: 1, block: 3, answer: 2, doom: 3, infight: 2, ward: 1};
const HARDER = {life: 0.06, hit: 0.25};   // what each lit fire adds to the enemies

function makeCampaign(DATA, random = Math.random) {
  const kind = name => DATA.units.findIndex(u => u.name === name), pick = a => a[Math.floor(random() * a.length)];
  const mix = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const fresh = () => ({lit: 0, open: 0, heroes: FIRST_HEROES.slice(), party: ['Digenes', 'Healer'], coins: 0, items: [], worn: {}, trained: {}});
  const levels = (s, hero) => s.trained[hero] || {life: 0, ability: [0, 0, 0]};
  function trainedUnit(u, t) {
    return {...u, life: u.life + LIFE_STEP * t.life, abilities: u.abilities.map((a, i) => { const n = t.ability[i]; if (!n) return a;
      let k = a.effects.findIndex(e => STEP[VERBS[e[1]]]); const effects = a.effects.map(e => e.slice());
      if (k >= 0) effects[k][2] += n * STEP[VERBS[effects[k][1]]]; else effects.push([1, VERBS.indexOf('heal'), 4 * n, 0, 0]);
      return {...a, effects}; })};
  }
  function harderUnit(u, tier) {
    const more = Math.floor(HARDER.hit * tier);
    return {...u, life: Math.round(u.life * (1 + HARDER.life * tier)), abilities: u.abilities.map(a => ({...a, effects: a.effects.map(e => ['hit', 'pierce', 'doom', 'infight'].includes(VERBS[e[1]]) ? [e[0], e[1], e[2] + more, e[3] ? e[3] + more : 0, e[4]] : e)}))};
  }
  // everyone's strength today: heroes as trained, enemies by the beacon
  const units = (s, tier) => DATA.units.map(u => u.side === 'hero' ? trainedUnit(u, levels(s, u.name)) : harderUnit(u, tier));
  const fullLife = (s, hero) => trainedUnit(DATA.units[kind(hero)], levels(s, hero)).life + (s.worn[hero] || []).reduce((n, i) => n + (i == null ? 0 : DATA.items[i].stats[0]), 0);
  // four different kinds of a family, each where most of its abilities work
  function group(faction) {
    const fam = mix(DATA.units.map((u, i) => i).filter(i => DATA.units[i].side === 'enemy' && DATA.units[i].faction === faction)).slice(0, 4), able = (i, r) => { const a = DATA.units[i].abilities; return a.filter(x => x.from >> r & 1).length / a.length; };
    let best = -1, out = fam;
    const walk = (left, line, n) => { if (!left.length) { if (n > best) { best = n; out = line; } return; } left.forEach((k, i) => walk(left.filter((_, j) => j !== i), [...line, k], n + able(k, line.length))); };
    walk(fam, [], 0); return out;
  }
  const known = b => [...new Set(BEACONS.slice(0, b + 1).flatMap(x => x.enemies).concat(ROAMING))];
  function door(e, last) {
    const b = BEACONS[e.beacon], others = known(e.beacon).filter(f => f !== e.met);
    return {place: last ? 'beacon' : pick(PLACES.filter(p => p !== (e.room && e.room.place))), faction: last ? pick(b.enemies) : pick(others)};
  }
  return {
    fresh, levels, units, fullLife, group, kind,
    setOut(s, beacon) { const e = {beacon, at: 0, rooms: BEACONS[beacon].rooms, life: s.party.map(h => fullLife(s, h)), ward: [0, 0], met: null, room: null}; e.room = {...door(e, false), faction: BEACONS[beacon].enemies[0]}; e.met = e.room.faction; e.enemies = group(e.room.faction); return e; },
    heroes(s, e) { return s.party.map((h, i) => ({kind: kind(h), lost: fullLife(s, h) - e.life[i], ward: e.ward[i], items: (s.worn[h] || []).filter(x => x != null)})); },
    // after a won fight: the one who fell stands up again with a third of his life
    won(s, e, lives, fallen) { e.life = s.party.map((h, i) => lives[i] > 0 ? lives[i] : Math.ceil(fullLife(s, h) / 3)); e.ward = [0, 0]; s.coins += COINS.fallen * fallen; },
    // the same room again, rested: a hurt pair that must repeat a fight half alive only loses again (tools/campaign.js)
    again(s, e) { e.life = s.party.map(h => fullLife(s, h)); },
    finds(s) { const left = DATA.items.some((_, i) => !s.items.includes(i)); return mix(FINDS.filter(f => f !== 'chest' || left)).slice(0, 3); },
    take(s, e, find) {
      if (find === 'jar') { s.coins += COINS.jar; return {coins: COINS.jar}; }
      if (find === 'fountain') { e.life = s.party.map((h, i) => Math.min(fullLife(s, h), e.life[i] + Math.ceil(fullLife(s, h) / 2))); return {}; }
      if (find === 'candle') { e.ward = [1, 1]; return {}; }
      const item = pick(DATA.items.map((_, i) => i).filter(i => !s.items.includes(i))); s.items.push(item); return {item};
    },
    doors(e) { if (e.at + 2 >= e.rooms) return [door(e, true)]; const a = door(e, false); let b; do b = door(e, false); while (b.place === a.place || known(e.beacon).length > 2 && b.faction === a.faction); return [a, b]; },
    enter(e, room) { e.at++; e.room = room; e.met = room.faction; e.enemies = group(room.faction); },
    isLast: e => e.at + 1 >= e.rooms,
    light(s, e) { const first = e.beacon === s.lit; let hero = null; if (first) { s.lit++; s.open = Math.max(s.open, s.lit); hero = BEACONS[e.beacon].hero; if (hero && !s.heroes.includes(hero)) s.heroes.push(hero); else hero = null; } return {first, hero}; },
    price(s, hero, what) { const t = levels(s, hero); if (what === 'life') return t.life < MOST.life ? PRICE.life : 0; return t.ability[what] < MOST.ability ? PRICE.ability : 0; },
    train(s, hero, what) { const p = this.price(s, hero, what); if (!p || s.coins < p) return false; const t = JSON.parse(JSON.stringify(levels(s, hero))); if (what === 'life') t.life++; else t.ability[what]++; s.trained[hero] = t; s.coins -= p; return true; },
    wear(s, hero, slot, item) { for (const h in s.worn) s.worn[h] = s.worn[h].map(x => x === item ? null : x); const w = s.worn[hero] || Array(SLOTS).fill(null); w[slot] = item; s.worn[hero] = w; },
    bare(s, hero, slot) { if (s.worn[hero]) s.worn[hero][slot] = null; },
  };
}
if (typeof module !== 'undefined') module.exports = {makeFight, makeCampaign, BEACONS, VERBS, TIMED, ON, COINS, PRICE, MOST};
