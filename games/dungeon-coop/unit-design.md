# How heroes, enemies, bosses and items are made

Steps in order, for one character or item at a time; nothing is skipped or merged. It starts only when the owner says so, and after the setting, the ranks and the order in a round are decided (`design.md`, open questions).

## The battle puzzle

A fight is a puzzle: 2 heroes against 4 enemies, all four places filled. What makes it one:

- Each enemy does its best thing only from some ranks, so who stands where is the problem to solve.
- The two heroes act once each, so they cannot answer everything: which enemy first, and what to leave.
- One hero's action changes what the other hero's action is worth.

Every hero is a different way to solve it. Every enemy is a different problem in it. Every item changes how a solution works.

## 1. Its place

Before any card is looked up, fill its row in the table of its kind (`heroes.md`, `enemies.md`, `items.md` in this folder, made with the first one):

| Kind | Columns |
|---|---|
| Hero | The problem he solves better than anyone; how he does it, in one verb; the rank he wants; what he cannot do and needs the other hero for |
| Enemy | The problem it sets; the rank it wants; two different ways to beat it, by different heroes; which enemies it is worse beside |
| Boss | One rule about ranks that changes the whole fight; what the players must do differently |
| Item | Which part of the battle it touches; which heroes it changes the play of |

Refused when another row has the same problem and the same verb, or the same problem and the same rank. Two heroes may both hurt; they may not both be "the one who hits the front hard". Read all the rows together after each new one: which problem has no hero, which hero has no problem?

## 2. Feeling

One sentence: what it feels like to play it, or to face it. The owner approves the row and the sentence before step 3.

## 3. Cards

Ask the library as `corpus/asking-the-library.md` says: real cards that players put together. Never an ability from the head; one without a card is said to be Claude's. Groups already looked at: `corpus/example-cards.md`.

Its faction is one of the 12, the one whose parts (`corpus/cards-in-our-words.md`, section 5) hold at least two of its three abilities.

## 4. Three abilities

- A hero, enemy or boss has exactly 3, all used on its turn. No passives: a card that works by itself ("when I am moved, I hit") becomes an item, or a used ability with a condition ("hit; harder if I was moved this round"), or is dropped.
- The owner's three rules: they do different kinds of things; they help each other; one may depend on a condition.
- Ranks: say for each where the user stands and what it hits. The set-up works from the safe rank, the pay-off from the other, so using them well moves him. From every rank there is something to do.
- Enemy: the first ability is its problem, from its home rank; the second helps or uses the enemies beside it; the third is what it does from the wrong rank, a weak hit that steps toward home (`corpus/enemies.md`, section 1).
- Boss: all three serve its one rule.

## 5. Items

Items are the passives. An item raises a hero's basic number (damage and the like) or gives an extra property ("being moved makes you hit"). Items may touch every part of a battle: hitting, being hit, moving, being moved, healing, shields, what lies on a rank, the first or last to act, the friend's action, a kill. One item does one thing. It is judged by step 1: with it, at least one hero is played differently, not only stronger.

## 6. Clean design

Each is answered yes, in writing, or the character goes back to the step it fails:

1. Can what it does be said in one sentence, without "and also"?
2. Is each ability one act with at most one condition?
3. Can the child see it happen, without reading or counting: who does it, to whom, what changed?
4. Is no ability a bigger copy of another one of its own?
5. Take one ability away: do the other two lose something?
6. Is there a moment for each ability when it is the best of the three, and a moment when it is not?
7. Does it use words and effects the game already has? A new effect needs a reason no old one can serve.
8. Is anything left that could go without being missed? Then it goes.

## 7. Playtest

First by the computer, then by the owner with the child. The test program plays whole fights on the game's own rules, with a player that looks ahead and one that acts at random. It is written once the rules it needs are decided, and is one file, `tools/playtest.py`.

| Question | How it is asked | Fails when |
|---|---|---|
| Is each ability needed? | Count how often the good player uses each | One is almost never used, or one is nearly all he does |
| Do ranks matter? | The same fights with moving switched off | The results stay the same |
| Do the heroes need each other? | Every pair of heroes against every enemy group | One hero wins as well whoever is beside him |
| Is the hero unique? | Swap him for each other hero in the same fights | Another hero gives the same results in every fight |
| Has each enemy two answers? | Which heroes and which order of kills beat it | Only one does |
| Is it a puzzle? | The good player against the random one | They do about as well |
| Does the item change play? | The good player's choices with and without it | He makes the same choices |

What counts as "almost never" and "about as well" is set with the owner on the first fights. A character that fails goes back to the step that caused it; its numbers are changed only when its idea passes.

Then the owner and the child play it: do they understand it without words, and do they want it again? Only that decides whether it is fun.

## 8. Record

Its row and its section in `heroes.md`, `enemies.md` or `items.md`: the sentence, the three abilities with their ranks, the cards with the game and the number of decks, the answers of step 6, the results of step 7. The owner approves it last.
