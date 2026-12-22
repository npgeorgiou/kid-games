// Plays the whole campaign, nothing drawn, with good players: how often each beacon's fights are won, how much life is left, what is bought.
//   node tools/campaign.js [games] [hero,hero]      two fixed heroes, or a new pair for every beacon
const {execFileSync} = require('child_process'), path = require('path');
const R = require('../src/rules.js'), here = path.join(__dirname, '..');
const {data, wasm} = JSON.parse(execFileSync('python3', [path.join(here, 'build.py'), 'data'], {maxBuffer: 1 << 26}));
const games = +(process.argv[2] || 10), fixed = process.argv[3] && process.argv[3].split(',');
let x = 7; const random = () => (x = (x * 16807) % 2147483647) / 2147483647;
WebAssembly.instantiate(Buffer.from(wasm, 'base64')).then(({instance}) => {
  const F = R.makeFight(data, instance), C = R.makeCampaign(data, random), rows = R.BEACONS.map(() => ({fights: 0, won: 0, rounds: 0, life: 0, tries: 0, ends: 0, coins: 0, items: 0}));
  for (let g = 0; g < games; g++) {
    const s = C.fresh();
    while (s.lit < 9) { const b = s.lit, row = rows[b];
      if (fixed) s.party = fixed.slice(); else { const h = s.heroes.slice().sort(() => random() - .5); s.party = h.slice(0, 2); }
      if (fixed) s.heroes = [...new Set([...s.heroes, ...fixed])];
      const free = s.items.slice(); s.party.forEach(h => [0, 1, 2].forEach(k => { if (free.length) C.wear(s, h, k, free.splice(Math.floor(random() * free.length), 1)[0]); }));
      for (let k = 0, bought = 1; bought && k < 40; k++) bought = s.party.some(h => C.train(s, h, ['life', 0, 1, 2].sort(() => random() - .5)[0]));
      row.coins += s.coins; row.items += s.items.length;
      const e = C.setOut(s, b); let lost = 0, first = true;
      for (;;) {
        F.begin(C.heroes(s, e), e.enemies, C.units(s, b), 1 + Math.floor(random() * 1e6)); let t;
        while ((t = F.next())) F.play(t.side, t.rank, F.think(t.side, t.rank));
        const st = F.state(); row.rounds += st.round; row.fights++; if (first) row.tries++;
        if (!st.sides[0].length || st.sides[1].length) { if (++lost > 3) break; first = false; C.again(s, e); continue; }
        const lives = [0, 0]; st.sides[0].forEach(u => { lives[u.id] = u.life; }); C.won(s, e, lives, 4); row.won++; if (first) row.ends0 = (row.ends0 || 0) + 1; first = true; row.life += (e.life[0] + e.life[1]) / (C.fullLife(s, s.party[0]) + C.fullLife(s, s.party[1]));
        if (C.isLast(e)) { C.light(s, e); break; }
        const f = C.finds(s), hurt = e.life[0] + e.life[1] < .6 * (C.fullLife(s, s.party[0]) + C.fullLife(s, s.party[1]));
        C.take(s, e, hurt && f.includes('fountain') ? 'fountain' : f.includes('chest') ? 'chest' : f[0]);
        const d = C.doors(e); C.enter(e, d[Math.floor(random() * d.length)]);
      }
      row.ends++; if (lost > 3) { row.stuck = (row.stuck || 0) + 1; if (row.stuck > 6 * games) break; }
    } }
  rows.forEach((r, i) => console.log(`${i + 1} ${R.BEACONS[i].name.padEnd(16)} won at the first try ${(100 * r.ends0 / r.tries).toFixed(0)}%  rounds ${(r.rounds / r.fights).toFixed(1)}  life left ${(100 * r.life / r.won).toFixed(0)}%  lost per expedition ${((r.fights - r.won) / r.ends).toFixed(1)}  items ${(r.items / r.ends).toFixed(1)}  coins unspent ${(r.coins / r.ends).toFixed(0)}  went back to town ${((r.stuck || 0) / games).toFixed(1)}`));
});
