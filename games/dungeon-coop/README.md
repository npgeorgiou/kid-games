# dungeon-coop

Room-by-room dungeon game with a party of two heroes on one screen, for one or two humans based on Darkest Dungeon. Greek name: Φρυκτωρίες. Not built: only the design doc and a fight simulator exist.

## How to play

Not built. The design is in `design.md` (Status: draft).

## Files

| File | What |
|---|---|
| `design.md` | The design doc: sheet, full design, completeness check, prototype results, open questions |
| `unit-design.md` | How heroes, enemy families and items are made |
| `corpus/` | What the game is built from: similar games, abilities, enemies, rooms and items, the Three Bases library; start at `corpus/README.md` |
| `tools/library.py` | Asks the Three Bases library which real cards work together; use it as `corpus/asking-the-library.md` says |
| `tools/playtest.py` | Plays whole fights by the rules and shows which abilities, ranks and characters matter; holds the characters being tested |
| `WARNINGS.md` | Traps as instructions |

## Checks

`python3 tools/playtest.py` (about 40 seconds): a sign to look at, not a test that passes or fails.

## Now

A design draft: the rules the owner decided are in `design.md`, the material to design from is in `corpus/`. The factions are chosen, each with its enemies and hero. The idea and the name are decided. Digenes, Kallinikos and the Saracen raiders are designed and tested by the computer, and wait for the owner's decision. No item, room or picture is designed.

The design process (`docs/design-rules.md`) is followed with two differences: the rules part of step 3 was written before step 2, the research of the period (now in `corpus/byzantine-border.md`); and the first heroes and enemies are made and tested by the computer before the owner's review of the whole doc.

## Open

The open questions at the end of `design.md`, in the order they are asked.

## Task list

Read `design.md`, `corpus/README.md` and `unit-design.md`; the other corpus files when their subject comes up. Then:

- Digenes, Kallinikos and the Saracen raiders: the owner decides; what he accepts goes into `heroes.md` and `enemies.md`.
- By `unit-design.md`: one hero and one family from each of the other factions, and the items.
- Fill the other open rows of `design.md`; send the owner a one-screen summary for review.
