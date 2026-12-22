# How heroes, enemies and items are made

The rules are the owner's and stand in `design.md`, "Core mechanics" and "Heroes, enemies and items". There are no others: the rest is a designer's judgement.

1. **Idea.** How its faction fights (`corpus/cards-in-our-words.md`, section 5). An enemy family is designed as one group, with a distinct identity and synergies (owner).
2. **Abilities or item effect** from real Three Bases cards that players put together (`corpus/asking-the-library.md`; groups already found are in `corpus/example-cards.md`). An idea without a card is said to be Claude's. Then check each against the rules for abilities in `design.md`, and against how the similar games do it, all of them (`corpus/games.md`, `corpus/abilities.md`, `corpus/enemies.md`). The names come last, from the theme.
3. **Playtest,** below.
4. **The owner sees** the whole family, the hero or the items at once, a line for each ability, and decides. Ranks are shown as `_* | **__`: heroes left, enemies right, both fronts at the bar; the user's side shows from where, the other side whom it reaches.

What he accepts goes into `heroes.md`, `enemies.md` or `items.md`.

## Playtest

First by the computer (`tools/playtest.py`), then by the owner with the child, which alone decides whether it is fun. The program plays whole fights on the rules of `design.md`, a good player against a random one, and shows:

- abilities almost never used, or used nearly always;
- places that do not matter;
- a hero, enemy or item that changes nothing about how the fight is played;
- fights where thinking does not pay: the good player does about as well as the random one.

These are signs to look at, not laws. Starting health and damage are stand-ins until the ideas work.
