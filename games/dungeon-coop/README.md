# dungeon-coop

Room-by-room dungeon game with a party of two heroes on one screen, for one or two humans based on Darkest Dungeon. Greek name: Φρυκτωρίες. Not built: only the design doc and a fight simulator exist.

## How to play

Not built. The design is in `design.md` (Status: draft).

## Files

| File | What |
|---|---|
| `design.md` | The design doc: sheet, full design, completeness check, prototype results, open questions |
| `unit-design.md` | How heroes, enemy families and items are made |
| `corpus/` | What the game is built from: the rank games in searchable lists, the Three Bases library, the setting; start at `corpus/README.md` |
| `tools/library.py` | Asks the Three Bases library which real cards work together; use it as `corpus/asking-the-library.md` says |
| `tools/playtest.py` | Plays whole fights by the rules; shows whether a family is a team, what each ability, enemy and item changes, and what is there twice |
| `tools/units.txt` | The heroes, enemies and items it plays with |
| `tools/fight.c` | The fight itself: rules, effects, moments, the players that plan ahead |
| `tools/ask.py` | Every question to the rank games and the card library, with short answers; which one when: `corpus/asking.md` |
| `tools/lists.py` | Makes the game lists into a database for `ask.py` |
| `tools/check_lists.py` | Checks the form of the game lists and says how full each is |
| `tools/check_sources.py` | The commit check: every hero, enemy and item names its sources |
| `WARNINGS.md` | Traps as instructions |

## Checks

`python3 tools/playtest.py test`: the simulated fight keeps the rules of `design.md`. Run after changing `fight.c` or `playtest.py`; both need gcc.

`python3 tools/playtest.py`: how the heroes do against every family; a sign to look at, not a test that passes or fails.

`python3 tools/ask.py test`: every question to the libraries still answers, shortly. Run after changing `ask.py`, a list or `corpus/asking.md`.

## Now

The rules of the fight, the rules for abilities, the items' rule, the factions with their enemies and heroes, the idea and the name are decided (`design.md`). The libraries are ready (`corpus/README.md`; how full each list is: `python3 tools/check_lists.py --short`). The simulator is ready and grows with the design (`unit-design.md`, "Playtest"). No hero, enemy or item is accepted: those in `tools/units.txt` are trials that break the rule against repeats and are replaced.

The design process (`docs/design-rules.md`) is followed with two differences: the rules part of step 3 was written before step 2; and the heroes and enemies are made and tested by the computer before the owner's review of the whole doc.

## Open

The open questions at the end of `design.md`, in the order they are asked. The item bar's details wait.

## Task list

Read `design.md`, `corpus/README.md`, `unit-design.md` and `corpus/asking.md`; the other corpus files when their subject comes up. Then:

- When he says so, by `unit-design.md`, in one chat and reported once at the end: a hero and a family of 5 for each of the 12 factions, and the items. Keep one list of all abilities and roles made so far, and run `python3 tools/playtest.py same` after each faction.
- Critical hits in the simulator, before the first hero or enemy: by luck, so each fight is played several times, and the players plan without knowing the luck to come.
- The other 4 of Lamia's family and the units of the Kallikantzaroi: found in sources, never invented.
- Fill the other open rows of `design.md`; send the owner a one-screen summary for review.
