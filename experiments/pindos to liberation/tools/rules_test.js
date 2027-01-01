// Checks the Coloretto rules on the engine alone: node tools/rules_test.js
const C = require('../src/core.js');
let fails = 0; const check = (ok, what) => { console.log((ok ? 'PASS ' : 'FAIL ') + what); if (!ok) fails++; };
let seed = 7; const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

// Scoring example from ultraboardgames.com's Coloretto rules: 1 joker, 1 "+2", 6 green, 4 yellow, 3 red, 2 blue;
// the joker goes to yellow: 21 + 15 + 6 - 3 + 2 = 41 (brown table).
const h = Array(9).fill(0); h[0] = 6; h[1] = 4; h[2] = 3; h[3] = 2; h[C.JOKER] = 1; h[C.PLUS2] = 1;
check(C.score(h, [0, 1, 2, 3, 4]).total === 41, 'the rulebook scoring example gives 41');

const s = C.newGame(0, rand), all = s.deck.length + 4;
check(all === 5 * 9 + 10 + 3 + 1, 'five colours of nine, ten +2, three jokers and the last round card');
check(s.deck.indexOf(C.LAST) === 15, 'the last round card has fifteen cards under it');
check(s.hands.every(x => x.reduce((a, b) => a + b) === 2 && x.filter(n => n).length === 2), 'each player starts with two cards of different colours');
check(new Set(s.colours.filter(c => s.hands[0][c] || s.hands[1][c])).size === 4, 'the four starting cards are four different colours');

// Seeded games of the computer against itself: rows never overfill, a round ends when both have taken, the game ends after the last round.
let ok = true, rounds = 0;
for (let g = 0; g < 200; g++) {
  const t = C.newGame(g % 2, rand); let guard = 0;
  while (!t.over && guard++ < 1000) {
    const a = C.decide(t);
    if (a.take !== undefined) { if (!C.canTake(t).includes(a.take)) ok = false; if (C.take(t, a.take)) rounds++; }
    else { const { card } = C.draw(t), i = C.bestPlace(t, card); C.place(t, card, i); if (t.rows[i].length > C.CAPACITY[i]) ok = false; }
  }
  if (!t.over || t.deck.length < 0) ok = false;
}
check(ok, '200 computer games end after the last round with no row overfilled (' + (rounds / 200).toFixed(1) + ' rounds a game)');
process.exit(fails ? 1 : 0);
