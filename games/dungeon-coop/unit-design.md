# How heroes, enemies, items and bosses are made

It starts only when the owner says so, and after open questions 1 to 6 of `design.md` are answered. Each kind has its own steps below, done in order; the parts they share (cards, clean design, playtest) stand once, at the end.

Place 1 is the front, next to the other side. Heroes have places 1 and 2, enemies 1 to 4.

## The battle puzzle

A fight is a puzzle: 2 heroes against 4 enemies, all four places filled.

- Each enemy does its best thing only from its home place, so who stands where is the problem to solve.
- The heroes act once each, so they cannot answer everything: which enemy first, and what to leave.
- The order is known, highest Alert first: acting before a certain enemy, or before the other hero, is part of the solution.
- One hero's action changes what the other hero's action is worth. With 2 places, a hero who moves also moves his friend.

A hero is a way to solve it. An enemy is a problem in it. An item changes how a solution works. A boss changes the puzzle itself.

## A hero

1. **His place among the heroes.** Fill his row in `heroes.md`: the problem he solves better than anyone; his one verb (shove, block, poison ...); the place he wants; what he cannot do and needs the other hero for. Refused when another hero has the same problem with the same verb or the same place. Then read all rows together: which enemy problem has no hero?
2. **Feeling.** One sentence: what it feels like to play him. The owner approves the row and the sentence. Stop here and wait for his yes.
3. **Cards.** Three real cards played together ("Cards", below).
4. **Three abilities,** all used on his turn, no passives.
   - The owner's rules: they do different kinds of things; they help each other; one may depend on a condition.
   - For each: from which places he can use it, and which enemy places or friend it reaches. From both places he has something to do.
   - Using them well makes him change place: the set-up works from one, the pay-off from the other. Say what each move does to the friend, who is swapped.
   - His Alert: early or late, and why his abilities want that.
5. **Clean design,** all 8 questions.
6. **Playtest,** then his record.

## An enemy

1. **Its place among the enemies.** Fill its row in `enemies.md` (this folder): the problem it sets; its home place; two different ways to beat it, by different heroes. Refused when another enemy sets the same problem from the same home.
2. **Feeling.** One sentence: what it feels like to face it. The owner approves the row and the sentence. Stop and wait.
3. **Cards.** Two real cards played together.
4. **Three abilities,** all used on its turn, no passives.
   - First, from home: its problem (first card).
   - Second: helps the enemies beside it or uses what they did, or breaks the heroes' order (second card). If the card does nothing with the others, take another card.
   - Third, from any other place: a weak hit that steps one place toward home. This is the game's own form and needs no card (`corpus/enemies.md`, section 1).
   - A push swaps two enemies, so it spoils both, but one of them stepping home puts the other home too. Its Alert decides how long a push helps: say which.
5. **Clean design,** all 8 questions.
6. **Playtest,** as part of a group.

## A group of 4 enemies

1. Four rows of `enemies.md` with four different homes, or two alike when that is the problem.
2. Say in one sentence what the four do together that each alone does not.
3. Each has at least one other it is worse beside; name the pairs. Is there one that, killed or moved first, breaks the rest? There must be at least two good first moves, for different pairs of heroes.
4. The heroes cannot answer all four problems in one round: say which one they leave, and what it costs.
5. Playtest the group; its record goes under "Groups" in `enemies.md`.

## An item

Items are the passives. One item does one thing, and it may touch any part of a battle: hitting, being hit, moving, being moved, healing, shields, what lies on a place, who acts first, the friend's action, a kill.

1. **Its place among the items.** Fill its row in `items.md`: which part of the battle it touches; which heroes play differently with it, and how. Refused when another item touches the same part in the same way.
2. **Which kind.**
   - Raises a basic number (damage, health, Alert): allowed as it is. Say who would rather take something else, so taking it is a choice.
   - Gives a property ("being moved makes you hit"): at least one hero must be played differently with it, not only stronger. Say which of his choices changes.
3. **Card.** One real card, best one that works by itself (marked "(self)" in `corpus/example-cards.md`). No faction is needed.
4. **With the heroes.** Go through every hero: does it do nothing for him, help him, or break him? Refused when it is best for everyone, or when it makes one of his abilities pointless.
5. **Clean design,** questions 1, 3, 7 and 8. The owner approves it with its row.
6. **Playtest,** the item row, then its record.

## A boss

1. **Its rule.** Fill its row in `bosses.md`: one rule about places that changes the whole fight; what the players must do that no ordinary fight asks (`corpus/enemies.md`, section 4). Refused when another boss has the same rule.
2. **Feeling.** One sentence, approved with the row. Stop and wait.
3. **Cards.** Two or three real cards played together that make the rule.
4. **Three abilities,** all used on its turn: one makes the rule happen, one punishes ignoring it, one gives the heroes a chance to break it.
5. **Clean design,** all 8 questions, and: can the child say the rule after seeing it once?
6. **Playtest,** as a group.

## Cards

Ask the library as `corpus/asking-the-library.md` says; groups already looked at are in `corpus/example-cards.md`. Never an ability from the head: one without a card is said to be Claude's. A card that works by itself ("when I am moved, I hit") becomes an item, or a used ability with a condition ("hit; harder if I was moved this round"), or is dropped.

Faction, for heroes, enemies and bosses: the one of the 12 whose parts (`corpus/cards-in-our-words.md`, section 5) hold at least two of the abilities. If none does, keep the good group, name the nearest faction and tell the owner that it does not fit.

## Clean design

Each is answered yes, in writing, or the step it fails is done again:

1. Can what it does be said in one sentence, without "and also"?
2. Is each ability one act with at most one condition?
3. Can the child see it happen, without reading or counting: who does it, to whom, what changed?
4. Is no ability a bigger copy of another one of its own?
5. Take one ability away: do the other two lose something?
6. Is there a moment for each ability when it is the best of the three, and a moment when it is not?
7. Is every effect it uses in `effects.md`? That list holds each effect once: its name, what is seen, how long it lasts (counted in the order of Alert). A new effect is added only when no listed one can serve, with the reason.
8. Is anything left that could go without being missed? Then it goes.

## Playtest

First by the computer (`tools/playtest.py`), then by the owner with the child. The program plays whole fights on the rules of `design.md`: a good player who tries every choice of both heroes for this round and the next, and a random one. Enemies follow their rule for choosing. Starting health and damage are stand-ins, the same for all heroes and the same for all enemies, until the ideas pass.

| Question | How it is asked | Fails when |
|---|---|---|
| Is each ability needed? | Count how often the good player uses each | One is almost never used, or one is nearly all he does |
| Do places matter? | The same fights with moving and pushing switched off | The results stay the same |
| Does a push help? | How many good enemy abilities a push costs | None |
| Do the heroes need each other? | Every pair of heroes against every group | One hero wins as well whoever is beside him |
| Is the hero unique? (from 3 heroes on) | Swap him for each other hero in the same fights | Another gives the same results in every fight |
| Has each enemy two answers? | Which heroes and which order of kills beat it | Only one does |
| Is it a puzzle? | The good player against the random one | They do about as well |
| Does the item change play? | The good player's choices with and without it | He makes the same choices (for a number item: he takes it over every other item) |
| Does the boss's rule change play? | The good player's choices against the boss with the rule on and off | He makes the same choices |

What counts as "almost never" and "about as well" is set with the owner on the first fights. A character that fails goes back to the step that caused it; numbers are changed only when its idea passes.

Then the owner and the child play it: do they understand it without words, and do they want it again? Only that decides whether it is fun.

## Record

Under its row, in the file of its kind: the sentence; the abilities with their places, or the item's one thing; Alert and faction (not for items); the cards with the game and the number of decks; the answers of clean design; the playtest results. The owner approves it last.
