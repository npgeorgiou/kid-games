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

A design draft: the rules the owner decided are in `design.md`, the material to design from is in `corpus/`. The factions are chosen, each with its enemies and hero. The idea and the name are decided. The rules for abilities (`design.md`) are agreed. The lists of the eight rank games are in `corpus/games/`: `python3 tools/check_lists.py --short` says how full each is, `corpus/games/LEADS.md` which data files hold the rest. Both Darkest Dungeons and WARSAW are complete, and design does not wait for the others. Digenes, Kallinikos and the Saracen raiders in `tools/units.txt` are only trials, and break the rule that nothing is there twice. No item, room or picture is designed.

The design process (`docs/design-rules.md`) is followed with two differences: the rules part of step 3 was written before step 2, the research of the period (now in `corpus/byzantine-border.md`); and the first heroes and enemies are made and tested by the computer before the owner's review of the whole doc.

## Open

The open questions at the end of `design.md`, in the order they are asked.

## Task list

Read `design.md`, `corpus/README.md`, `unit-design.md` and `corpus/asking.md`; the other corpus files when their subject comes up. Then:

- When he says so, by `unit-design.md`: one hero and one family from each of the 12 factions, and the items.
- Fill the other open rows of `design.md`; send the owner a one-screen summary for review.
