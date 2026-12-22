# How heroes, enemies and items are made

It starts only when the owner says so, and after the setting is researched and open question 1 of `design.md` is answered. Each kind has its own steps below, done in order; the parts they share (cards, clean design, playtest) stand once, at the end. Where it says to stop and wait for the owner, that comes before the general rule to work in one go; the rows and sentences of one faction are sent to him together.

The owner's rules are in `design.md`, "Core mechanics" and "Heroes, enemies and items". The checks here are Claude's, to serve them.

Files made here with the first row each: `heroes.md`, `enemies.md`, `items.md`, `effects.md`.

Place 1 is the front, next to the other side. Heroes have places 1 and 2, enemies 1 to 4.

## The battle puzzle

A fight is a puzzle: 2 heroes against 4 enemies, all four places filled.

- Each enemy does its best thing only from its home place, so who stands where is the problem to solve.
- When an enemy falls, those behind step forward, out of the places they want: whom to kill first also decides where the others stand.
- The heroes act once each, so they cannot answer everything: which enemy first, and what to leave.
- The order is known, highest Alert first: acting before a certain enemy, or before the other hero, is part of the solution.
- One hero's action changes what the other hero's action is worth. With 2 places, a hero who moves also moves his friend.

A hero is a way to solve it. An enemy is a problem in it. An item changes how a solution works.

## A hero

1. **His place among the heroes.** Fill his row in `heroes.md`: the problem he solves better than anyone (while there are no enemies yet, one of the jobs in `corpus/enemies.md`, section 2); his one verb (shove, block, poison ...); the place he wants; what he cannot do and needs the other hero for. Refused when another hero has the same problem with the same verb or the same place. Then read all rows together: which enemy problem has no hero?
2. **Feeling.** One sentence: what it feels like to play him. The owner approves the row and the sentence. Stop here and wait for his yes.
3. **Cards.** Three real cards played together ("Cards", below).
4. **Three abilities,** all used on his turn, no passives.
   - The owner's rules: they do different kinds of things; they help each other; one may depend on a condition.
   - Each is written with its places both ways: FROM (1, 2 or both) and TO (which enemy places, or which friend place; one of them or all of them at once). From both places he has something to do, and his three abilities together do not reach every enemy place equally well: which he cannot reach is what the other hero is for.
   - Everyone acts once a round, so his set-up and his pay-off are two rounds: his own set-up lasts until the end of his next turn. A condition on "this round" is one the friend must fulfil.
   - Place matters to him: his abilities move him between the two as they are used, or staying costs him something. Say what each move does to the friend, who is swapped.
   - His Alert: early or late, and why his abilities want that.
5. **Clean design,** all 8 questions.
6. **Playtest,** then his record.

## An enemy

Each faction has 5 enemies. Before the first of a faction: one sentence on how that faction fights here, from its parts in `corpus/cards-in-our-words.md`, section 5, approved by the owner. Its enemies are different parts of that sentence.

1. **Its place among the enemies.** Fill its row in `enemies.md` (this folder): its faction; the problem it sets; its home place; two different ways to beat it, by different heroes. Refused when another enemy, of any faction, sets the same problem from the same home. Then read the faction's rows together: does each do something the others of its faction do not, and does each make another of them better?
2. **Feeling.** One sentence: what it feels like to face it. The owner approves the row and the sentence. Stop and wait.
3. **Cards.** One real card for each ability, played together ("Cards", below).
4. **One, two or at most three abilities,** all used on its turn, no passives (owner).
   - The owner's rules: with more than one, they do different kinds of things and help each other; one may depend on a condition.
   - One of them is its problem. If it has another, one helps the enemies beside it or uses what they did.
   - Each is written with its places both ways: FROM (which of 1 to 4) and TO (hero place 1, 2 or both, or which friend places). Where none of its abilities works, it moves.
   - Its places: a push swaps two enemies, and a death moves those behind it forward. Say what it can still do then.
   - Its Alert: early or late, and why its abilities want that.
5. **Clean design,** all 8 questions.
6. **Playtest,** as part of a group.

## A group of 4 enemies

1. Four rows of `enemies.md`, all of one faction, with four different homes. The same enemy may stand twice when that is the problem.
2. **The strategy.** One sentence: what the four try to do together, that each alone does not. Then how each one chooses at its turn: a list for each enemy, "if this is so, use this ability on that target" or "move there", read from the top, the first line that fits is done; the last line always fits. The lists serve the strategy and look at the situation (a hero is hurt, a friend is hurt, it stands in the wrong place, a friend has fallen). Nothing of it is shown to the players beforehand.
3. Each has at least one other that makes it more dangerous; name the pairs. There are at least two good first moves against the group, and from 3 heroes on they differ by which heroes are there.
4. The heroes cannot answer all four problems in one round: say which one they leave, and what it costs.
5. Playtest the group; its record goes under "Groups" in `enemies.md`.

## An item

Items are the passives. One item does one thing, and it may touch any part of a battle: hitting, being hit, moving, being moved, healing, shields, who acts first, the friend's action, a kill.

1. **Its place among the items.** Fill its row in `items.md`: which part of the battle it touches; which heroes play differently with it, and how (a number item: which hero wants it most, and which would rather have another). Refused when another item touches the same part in the same way.
2. **Which kind.**
   - Raises a basic number (damage, health, Alert): allowed as it is, without a card.
   - Gives a property ("being moved makes you hit"): at least one hero must be played differently with it, not only stronger. Say which of his choices changes.
3. **Card,** for a property. One real card, best one that works by itself (marked "(self)" in `corpus/example-cards.md`). No faction is needed.
4. **With the heroes and the other items.** A hero wears 3. Go through every hero: does it do nothing for him, help him, or break him? Refused when it is best for everyone, or when it makes one of his abilities pointless. Name one other item it works with.
5. **Clean design,** questions 1, 3, 7 and 8. The owner approves it with its row.
6. **Playtest,** the item row, then its record.

## Cards

Ask the library as `corpus/asking-the-library.md` says; groups already looked at are in `corpus/example-cards.md`. Never an ability from the head: one without a card is said to be Claude's. A card that works by itself ("when I am moved, I hit") becomes an item, or a used ability with a condition ("hit; harder if I was moved this round"), or is dropped.

Faction, for heroes and enemies: the one of the 12 whose parts (`corpus/cards-in-our-words.md`, section 5) hold at least two of the abilities (the only one, when an enemy has one). If none does, keep the good group, name the nearest faction and tell the owner that it does not fit.

## Clean design

Each is answered yes, in writing, or the step it fails is done again:

1. Can what it does be said in one sentence, without "and also"?
2. Is each ability one act with at most one condition?
3. Can the child see it happen, without reading or counting: who does it, to whom, what changed?
4. Is no ability a bigger copy of another one of its own?
5. With more than one: take one ability away: do the others lose something?
6. With more than one: do its abilities differ in FROM or TO places, and is there a moment for each when it is the best of them, and a moment when it is not?
7. Is every effect it uses in `effects.md`? That list holds each effect once: its name, what is seen, how long it lasts (counted in the order of Alert). A new effect is added only when no listed one can serve, with the reason.
8. Is anything left that could go without being missed? Then it goes.

## Playtest

First by the computer (`tools/playtest.py`), then by the owner with the child. The program plays whole fights on the rules of `design.md`: a good player who tries every choice of both heroes for this round and the next, and a random one. Enemies choose by their group's strategy. Starting health and damage are stand-ins, the same for all heroes and the same for all enemies, set first so that the good player wins some fights and loses some, then left alone until the ideas pass. The good player knows the enemies' abilities but not their lists.

| Question | How it is asked | Fails when |
|---|---|---|
| Is each ability needed? | Count how often the good player uses each | One is almost never used, or one is nearly all he does |
| Does every place get used? | Count the FROM and TO places of the abilities used | A place is never acted from, or never reached |
| Do places matter? | The same fights with moving and pushing switched off | The results stay the same |
| Does a push help? | The same fights with pushes left out | The results stay the same |
| Do the heroes need each other? (from 3 heroes on) | Every pair of heroes against every group | One hero wins as well whoever is beside him |
| Is the hero unique? (from 3 heroes on) | Swap him for each other hero in the same fights | Another gives the same results in every fight |
| Has each enemy two answers? | Which heroes and which order of kills beat it | Only one does |
| Is it a puzzle? | The good player against the random one | They do about as well |
| Does the item change play? | The good player's choices with and without it | He makes the same choices (for a number item: he takes it over every other item) |

What counts as "almost never" and "about as well" is set with the owner on the first fights. A character that fails goes back to the step that caused it; numbers are changed only when its idea passes.

Then the owner and the child play it: do they understand it without words, and do they want it again? Only that decides whether it is fun.

## Record

Under its row, in the file of its kind: the sentence; the abilities, each with FROM and TO places, or the item's one thing; Alert and faction (not for items); the cards with the game and the number of decks; the answers of clean design; the playtest results. The owner approves it last.
