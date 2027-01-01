// Coloretto for two players, copied as is: Michael Schacht, Abacusspiele 2003; rulebook with its "For two players" part.
// 1. Cards: five of the seven colours, nine each, ten "+2" cards and three jokers; the "last round" card has fifteen cards under it.
// 2. A turn: draw the top card and put it beside a row with room, or take a row with at least one card and sit out the round.
//    Rows hold 1, 2 and 3 cards; once both players have taken a row, the third row is thrown away.
// 3. Score: 1, 3, 6, 10, 15, 21 points for 1 to 6 or more cards of a colour; the best three colours count plus, the others minus;
//    each "+2" card is worth 2; each joker becomes the colour that scores most; most points wins, a tie stays a tie.
const COLOURS = 7, JOKER = 7, PLUS2 = 8, LAST = 9, CAPACITY = [1, 2, 3], TABLE = [0, 1, 3, 6, 10, 15, 21];

function shuffle(a, rand) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
const emptyHand = () => Array(PLUS2 + 1).fill(0);

function newGame(starter, rand) {
  const colours = shuffle([...Array(COLOURS).keys()], rand).slice(0, 5).sort((a, b) => a - b);
  let cards = [];
  for (const c of colours) for (let n = 0; n < 9; n++) cards.push(c);
  const hands = [emptyHand(), emptyHand()];
  shuffle(colours.slice(), rand).slice(0, 4).forEach((c, n) => { hands[n % 2][c]++; cards.splice(cards.indexOf(c), 1); });
  for (let n = 0; n < 10; n++) cards.push(PLUS2);
  for (let n = 0; n < 3; n++) cards.push(JOKER);
  shuffle(cards, rand);
  const deck = [...cards.slice(0, 15), LAST, ...cards.slice(15)]; // drawn from the end: the last round card has 15 cards under it
  return { colours, deck, hands, rows: [[], [], []], gone: [false, false, false], out: [false, false], turn: starter, lastRound: false, over: false };
}

const openRows = s => [0, 1, 2].filter(i => !s.gone[i]);
const rowsWithRoom = s => openRows(s).filter(i => s.rows[i].length < CAPACITY[i]);
const canDraw = s => !s.over && rowsWithRoom(s).length > 0;
const canTake = s => s.over ? [] : openRows(s).filter(i => s.rows[i].length > 0);
const otherIn = s => !s.out[1 - s.turn];

function draw(s) { let card = s.deck.pop(); const last = card === LAST; if (last) { s.lastRound = true; card = s.deck.pop(); } return { card, last }; }
function place(s, card, i) { s.rows[i].push(card); if (otherIn(s)) s.turn = 1 - s.turn; }

// Returns true when the take ended the round.
function take(s, i) {
  const p = s.turn;
  for (const c of s.rows[i]) s.hands[p][c]++;
  s.rows[i] = []; s.gone[i] = true; s.out[p] = true;
  if (otherIn(s)) { s.turn = 1 - p; return false; }
  s.rows = [[], [], []]; s.gone = [false, false, false]; s.out = [false, false]; // the untaken row's cards leave the game; the last taker starts
  if (s.lastRound) s.over = true;
  return true;
}

function score(hand, colours) {
  let best = null;
  const tryJokers = (counts, left) => {
    if (left > 0) { for (const c of colours) { counts[c]++; tryJokers(counts, left - 1); counts[c]--; } return; }
    const order = colours.filter(c => counts[c] > 0).sort((a, b) => counts[b] - counts[a]);
    const plus = order.slice(0, 3), minus = order.slice(3), value = c => TABLE[Math.min(counts[c], 6)];
    const total = plus.reduce((t, c) => t + value(c), 0) - minus.reduce((t, c) => t + value(c), 0) + 2 * hand[PLUS2];
    if (!best || total > best.total) best = { total, counts: counts.slice(), plus, minus, value: colours.map(value) };
  };
  tryJokers(hand.slice(0, COLOURS), hand[JOKER]);
  return best;
}
const winner = s => { const [a, b] = s.hands.map(h => score(h, s.colours).total); return a === b ? null : a > b ? 0 : 1; };

// Computer player: greedy on points, standard for set collection: what a row adds to my score against what it adds to the rival's.
const gain = (s, p, cards) => { const h = s.hands[p].slice(); cards.forEach(c => h[c]++); return score(h, s.colours).total - score(s.hands[p], s.colours).total; };
function decide(s) {
  const p = s.turn, takes = canTake(s).map(i => ({ i, mine: gain(s, p, s.rows[i]), theirs: otherIn(s) ? gain(s, 1 - p, s.rows[i]) : 0 }));
  if (!canDraw(s)) return { take: takes.sort((a, b) => b.mine - a.mine)[0].i };
  const best = takes.sort((a, b) => b.mine - a.mine)[0];
  if (best && (best.mine >= 4 || (best.mine >= 2 && Math.max(...takes.map(t => t.theirs)) >= 4))) return { take: best.i };
  return { draw: true };
}
function bestPlace(s, card) {
  const p = s.turn, worth = i => {
    const row = s.rows[i], more = [...row, card];
    const mine = gain(s, p, more) - gain(s, p, row), theirs = otherIn(s) ? gain(s, 1 - p, more) - gain(s, 1 - p, row) : 0;
    return mine - theirs;
  };
  return rowsWithRoom(s).sort((a, b) => worth(b) - worth(a))[0];
}
if (typeof module !== 'undefined') module.exports = { newGame, draw, place, take, score, winner, decide, bestPlace, canDraw, canTake, rowsWithRoom, CAPACITY, JOKER, PLUS2, LAST };
