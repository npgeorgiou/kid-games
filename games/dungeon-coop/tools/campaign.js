// Plays the whole campaign, nothing drawn, with good players: how often each beacon's fights are won, how much life is left, what is bought.
//   node tools/campaign.js [games] [hero,hero] [bold|safe]      two fixed heroes, or a new pair (-) for every beacon; which door they take: any, the one with more dangers, or with fewer
//   node tools/campaign.js things [fights] [item|supply|danger|place|lesson]   what each of them changes: fights won in a hundred, life left
const {execFileSync} = require('child_process'), path = require('path');
const R = require('../src/rules.js'), here = path.join(__dirname, '..');
const {data, wasm} = JSON.parse(execFileSync('python3', [path.join(here, 'build.py'), 'data'], {maxBuffer: 1 << 26}));
let x = 7; const random = () => (x = (x * 16807) % 2147483647) / 2147483647, pick = a => a[Math.floor(random() * a.length)], shuffled = a => a.map(v => [random(), v]).sort((p, q) => p[0] - q[0]).map(p => p[1]);
const share = (n, of) => (100 * n / Math.max(1, of)).toFixed(0).padStart(3) + '%';

function play(F, C, s, e, seed = 1 + Math.floor(random() * 1e6)) {   // one fight; the lives left, or null when it is lost
  F.begin(C.heroes(s, e), e.enemies, C.units(s), seed); let t;
  while ((t = F.next())) F.play(t.side, t.rank, F.think(t.side, t.rank));
  const st = F.state(); if (!st.sides[0].length || st.sides[1].length) return {rounds: st.round};
  const lives = [0, 0]; st.sides[0].forEach(u => { lives[u.id] = u.life; }); return {rounds: st.round, lives};
}
const part = (C, s, e) => (e.life[0] + e.life[1]) / (C.fullLife(s, s.party[0]) + C.fullLife(s, s.party[1]));

function campaign(F, C, games, fixed, door) {
  const rows = R.BEACONS.map(() => ({fights: 0, won: 0, rounds: 0, life: 0, tries: 0, first: 0, out: 0, back: 0, swift: 0, items: 0, coins: 0, dangers: 0})); let far = 0;
  const prepare = s => {
    for (const h of s.heroes) for (const k of [0, 1, 2]) C.bare(s, h, k);
    if (!fixed) s.party = shuffled(s.heroes).slice(0, 2);
    if (s.market) for (const k of [0, 1, 2]) { if (random() < .5) C.buy(s, 'items', k); if (random() < .4) C.buy(s, 'pack', k); }
    for (let k = 0; k < 40; k++) C.train(s, pick(s.party), pick([0, 1, 2]), random() < .5);
    const free = shuffled(s.items); s.party.forEach(h => [0, 1, 2].forEach(k => { if (free.length) C.wear(s, h, k, free.pop()); }));
  };
  const expedition = (s, b, row) => {   // true when its fire is lit
    const e = C.setOut(s, b); let first = true; row.out++; row.items += s.items.length; row.coins += s.coins;
    for (;;) {
      if (s.pack.length && (e.room.danger.length || C.isLast(e) || !first)) e.use = Math.floor(random() * s.pack.length);
      const r = play(F, C, s, e); C.spend(s, e); row.fights++; row.rounds += r.rounds; row.tries += first;
      if (!r.lives) { first = false; if (!C.canTry(e)) { row.back++; return false; } C.again(s, e); continue; }
      row.swift += C.won(s, e, r.lives, 4, r.rounds) > 0; row.won++; row.first += first; row.life += part(C, s, e); row.dangers += e.room.danger.length; first = true;
      if (C.isLast(e)) { C.light(s, e); return true; }
      let f = C.finds(s, e); for (let k = C.takes(e); k; k--) { const hurt = part(C, s, e) < .6, want = [...(hurt ? ['fountain', 'feast'] : []), 'chest', ...(hurt ? [] : ['master', 'grave']), 'basket', 'whetstone', 'candle', 'jar', 'dare', 'oil', 'feast', 'master', 'fountain', 'grave'].find(n => f.includes(n) && C.canPay(s, n)); if (!want) break; const offer = want === 'master' ? C.masters(s) : C.chest(s); f = f.filter(n => n !== want); if ((want === 'chest' || want === 'grave') && !offer.length) continue; C.take(s, e, want, pick(offer)); }
      const d = C.doors(e).sort((p, q) => p.danger.length - q.danger.length); C.enter(e, door === 'bold' ? d[d.length - 1] : door === 'safe' ? d[0] : pick(d));
    }
  };
  for (let g = 0; g < games; g++) { const s = C.fresh(); if (fixed) { s.party = fixed.slice(); s.heroes = [...new Set([...s.heroes, ...fixed])]; }
    for (let n = 0; s.lit < 9 && n < 60; n++) { prepare(s); expedition(s, s.lit, rows[s.lit]); }
    if (s.lit === 9) { prepare(s); expedition(s, R.LONG_ROAD, {}); far += s.far; } }
  rows.forEach((r, i) => console.log(`${i + 1} ${R.BEACONS[i].name.padEnd(16)} won at the first try ${share(r.first, r.tries)}  life left ${share(r.life, r.won)}  rounds ${(r.rounds / r.fights).toFixed(1)}  swift ${share(r.swift, r.won)}  dangers ${(r.dangers / r.won).toFixed(1)}  back to town without the fire ${(r.back / games).toFixed(1)}  items ${(r.items / r.out).toFixed(0)}  coins unspent ${(r.coins / r.out).toFixed(0)}`));
  console.log(`rooms won on the long road ${(far / games).toFixed(1)}`);
}

function things(F, C, n, only) {   // the same fights with and without one thing
  const heroes = data.units.filter(u => u.side === 'hero').map(u => u.name), foes = [...new Set(data.units.filter(u => u.side === 'enemy').map(u => u.faction))];
  const some = with1 => Array.from({length: n}, (_, i) => { const party = shuffled(heroes).slice(0, 2); if (with1 && !party.includes(with1)) party[i % 2] = with1; return {party, enemies: C.group(foes[i % foes.length]), seed: 1 + Math.floor(random() * 1e6)}; });
  const measure = (fights, change) => { let won = 0, life = 0; for (const f of fights) { const s = {...C.fresh(), lit: 9, heroes, party: f.party.slice(), items: []}, e = C.setOut(s, 0); e.enemies = f.enemies; e.room = {place: 'beacon', faction: '', danger: []}; change(s, e, f); e.life = s.party.map(h => C.fullLife(s, h)); const r = play(F, C, s, e, f.seed); if (r.lives) { won++; e.life = r.lives; life += part(C, s, e); } } return [100 * won / n, 100 * life / n]; };
  const table = (kind, fights, rows) => { if (only && only !== kind) return; const zero = measure(fights, () => {}), sign = d => (d >= 0 ? '+' : '') + d.toFixed(0); console.log(`${kind}, plain: won ${zero[0].toFixed(0)}  life ${zero[1].toFixed(0)}`); for (const [what, change] of rows) { const r = measure(fights, change); console.log(`  ${what.padEnd(30)} won ${sign(r[0] - zero[0])}  life ${sign(r[1] - zero[1])}`); } };
  const all = some();
  table('item', all, data.items.map((it, i) => [it.name, (s, e, f) => { s.worn[s.party[f.seed % 2]] = [i]; }]));
  table('supply', all, R.PACK.map((p, i) => [p.name, (s, e) => { s.pack = [i]; e.use = 0; }])); table('danger', all, R.DANGERS.map((p, i) => [p.name, (s, e) => { e.room.danger = [i]; }])); table('place', all, Object.keys(R.RULES).map(p => [p, (s, e) => { e.room.place = p; }]));
  if (!only || only === 'lesson') for (const h of heroes) { console.log(h); table('lesson', some(h), [0, 1, 2].flatMap(k => ['ability', 'trick'].map(w => [`${k + 1} ${w === 'trick' ? R.TRICKS[h][k] : 'stronger'}`, s => { const t = {ability: [0, 0, 0], trick: [0, 0, 0]}; t[w][k] = 1; s.trained[h] = t; }]))); }
}

WebAssembly.instantiate(Buffer.from(wasm, 'base64')).then(({instance}) => {
  const F = R.makeFight(data, instance), C = R.makeCampaign(data, random), a = process.argv.slice(2);
  if (a[0] === 'things') return things(F, C, +(a[1] || 240), a[2]);
  campaign(F, C, +(a[0] || 10), a[1] && a[1] !== '-' ? a[1].split(',') : null, a[2]);
});
