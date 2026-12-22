# Corpus: what this game is built from

What is known, not what is decided. Read before designing; how things are made is in `../unit-design.md`. It tells what other games and cards do; a thing found here is in this game only if `../design.md` says so.

| File | What |
|---|---|
| `byzantine-border.md` | The setting: people, songs, armies, beings, Church, underground cities, look, with sources |
| `how-these-games-work.md` | The general idea of the games with two lines of ranks: fights, ranks, abilities, enemies, items, rooms, town, expedition |
| `games/` | One list per rank game, all in the form of `games/FORMAT.md`: characters, abilities with their ranks, passives, effects, items, rooms, town, expedition |
| `games/LEADS.md` | Which data files of the games fill what is missing |
| `asking.md` | Which question to ask at which step of the design; start here |
| `factions-in-tags.tsv` | The 12 factions in the words of the lists, for `ask.py faction` |
| `../tools/ask.py` | Asks the rank games and the card library, with short answers |
| `fights-darkest-dungeon-2.tsv` | 310 real fights of Darkest Dungeon II, who stands in which rank |
| `../tools/check_sources.py` | Refuses a hero, enemy or item that does not name what it takes from Three Bases and the rank games |
| `../tools/check_lists.py` | Checks the form of the lists and says how full each is |
| `asking-the-library.md` | How to ask the Three Bases library for cards that work together |
| `example-cards.md` | 20 groups of real cards that players put together |
| `cards-in-our-words.md` | The library's words in this game's words, the 12 factions, move-and-act cards, one-ability-per-row cards |
| `../tools/library.py` | Asks the library: `ideas`, `pairs`, `threes`, `around`, `same_decks`, `cards`, `proven` |

The game's rules, against which everything here is read: `../design.md`, "Core mechanics".

## The findings that matter most

1. Ranks are only interesting when they change. In Darkest Dungeon 24 of 135 hero abilities move the user, 20 of them while hitting, and 13 move the enemy.
2. Nobody is ever stuck. 71 of its 72 ordinary monsters have something to do from every rank; the usual form is a strong move from the right rank and a weak one from the wrong rank that steps toward the right one.
3. Pushing an enemy out of its rank is a defence: it does the weak move next. Here a push swaps two enemies, so when one steps home the other is home too.
4. Strong abilities come as set-up and pay-off: mark then hit the marked, weaken then finish, step back then leap forward.
5. Iratus is the best teacher for ranks: enemies that hit whoever moves, marks that go away by moving, enemies that work only from the first rank.

## Gaps

`python3 tools/check_lists.py --short` says for each list what is missing.

- Nothing here is tested with the child.
