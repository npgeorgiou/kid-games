# How heroes, enemies and items are made

The rules are the owner's and stand in `design.md`, "Core mechanics" and "Heroes, enemies and items". There are no others: the rest is a designer's judgement.

1. **Idea.** How its faction fights (`corpus/cards-in-our-words.md`, section 5). An enemy family is designed as one group, with a distinct identity and synergies (owner).
2. **Look at the games:** `python3 tools/ask.py faction <name>`. It shows the characters, enemy groups, items and cards most like the faction. Then the questions for a hero, a family or an item, as the table in `corpus/asking.md` says. `corpus/how-these-games-work.md` gives the general idea.
3. **Abilities or item effect** from real Three Bases cards that players put together (`threes`, `pairs`, `around`; `corpus/asking-the-library.md`; groups already found are in `corpus/example-cards.md`). An idea without a card is said to be Claude's. For each ability, ask the rank games how they do it with ranks (`find`, `like`, `price`, `counters`), and take from at least two of them, not only Darkest Dungeon. Check each against the rules for abilities in `design.md`. The names come last, from the theme.
4. **Playtest,** below.
5. **The owner sees** the whole family, the hero or the items at once, a line for each ability, and decides. Ranks are shown as `_* | **__`: heroes left, enemies right, both fronts at the bar; the user's side shows from where, the other side whom it reaches. Beside each ability: the card and the games it comes from.

What he accepts goes into `heroes.md`, `enemies.md` or `items.md`. Each ability or item is a line starting with "- ", and under it a line `from: cards: <card> (<game>); games: <game>: <who> / <name>, <game>: <who> / <name>`: the cards and the abilities of at least two rank games it comes from. The commit is refused without it, and when the cards of one character are not played together in real decks (`tools/check_sources.py`).

## Playtest

First by the computer (`tools/playtest.py`), then by the owner with the child, which alone decides whether it is fun. The program plays whole fights on the rules of `design.md`, a good player against a random one, and shows:

- abilities almost never used, or used nearly always;
- places that do not matter;
- a hero, enemy or item that changes nothing about how the fight is played;
- fights where thinking does not pay: the good player does about as well as the random one.

These are signs to look at, not laws. Starting health and damage are stand-ins until the ideas work.
