# How heroes, enemies and items are made

The rules are the owner's and stand in `design.md`, "Core mechanics" and "Heroes, enemies and items". There are no others: the rest is a designer's judgement.

1. **Idea.** How its faction fights (`corpus/cards-in-our-words.md`, section 5). An enemy family is designed as one group, with a distinct identity and synergies (owner).
2. **Look at the games:** `python3 tools/ask.py faction <name>`. It shows the characters, enemy groups, items and cards most like the faction. Then the questions for a hero, a family or an item, as the table in `corpus/asking.md` says. `corpus/how-these-games-work.md` gives the general idea.
3. **Abilities or item effect,** from both libraries. The rank games show an ability with its ranks (`find`, `like`, `price`, `counters`): take from at least two of them, not only Darkest Dungeon. Three Bases shows, mostly with cards, which things belong together (`threes`, `pairs`, `around`; `corpus/asking-the-library.md`; groups already found are in `corpus/example-cards.md`). An idea that is in neither is said to be Claude's. Check each against the rules for abilities in `design.md`. An item only raises numbers or answers a moment of the fight. The names come last, from the theme.
4. **Playtest,** below.
5. **The owner sees** the whole family, the hero or the items at once, a line for each ability, and decides. Ranks are shown as `_* | **__`: heroes left, enemies right, both fronts at the bar; the user's side shows from where, the other side whom it reaches. Beside each ability: the card and the games it comes from.

What he accepts goes into `heroes.md`, `enemies.md` or `items.md`. Each ability or item is a line starting with "- ", and under it a line `from: three bases: <name> (<game>); rank games: <game>: <who> / <name>, <game>: <who> / <name>`: at least one thing of Three Bases and abilities of at least two rank games. The commit is refused without it, and when what one character takes from Three Bases is not played together in real decks (`tools/check_sources.py`).

## Playtest

First by the computer (`tools/playtest.py`), then by the owner with the child, which alone decides whether it is fun. Write the heroes, enemies and items into `tools/units.txt` (`python3 tools/playtest.py words` says how) and ask:

| Question | Ask | Good sign |
|---|---|---|
| Is anything there twice? | `same` | No ability repeats in the game, no role in a family, at most 2 plain hits in a faction |
| Is the family a team? | `family <faction>` | Heroes win clearly less against the team than against each enemy for itself |
| Does it still work with one kind missing? | the same | The rows "fights without ..." do not fall apart |
| Does each enemy add something? | the same | "only a plain hit" makes it clearly easier |
| Does each ability of a hero matter? | `hero <name>` | Each is used, and missed when taken away |
| Does an item change how one plays? | `item <name>` | The turns are played differently, not only won more |
| Does thinking pay? | `family <faction>` | Heroes at random do much worse |
| Which pairs and families are too strong or too weak? | no question | No column or row of only 0 or 100 |

The simulator grows with the design. It knows only some effects; games have many more (bleed, poison, daze, critical and so on). When an ability needs one it lacks, add it to `tools/fight.c` and `tools/playtest.py`, with a line in its `test`; never change or drop an ability to suit the simulator.

When everything is won or lost, first change life and damage: at 0 or 100 nothing else can be read. These are signs to look at, not laws.
