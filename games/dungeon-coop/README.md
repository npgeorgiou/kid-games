# dungeon-coop

Two-player room-by-room dungeon game on one screen (working name), based on Darkest Dungeon. Not built: only the design doc exists.

## How to play

Not built. The design is in `design.md` (Status: draft).

## Files

| File | What |
|---|---|
| `design.md` | The design doc: sheet, full design, completeness check, prototype results, open questions |
| `unit-design.md` | How a hero, an enemy, a group of enemies and an item are made, each with its own steps |
| `corpus/` | What the game is built from: similar games, abilities, enemies, rooms and items, the Three Bases library; start at `corpus/README.md` |
| `tools/library.py` | Asks the Three Bases library which real cards work together; use it as `corpus/asking-the-library.md` says |
| `WARNINGS.md` | Traps as instructions |

## Checks

None yet: nothing is built.

## Now

A design draft: the rules the owner decided are in `design.md`, the material to design from is in `corpus/`. No hero, enemy, item, room or picture is designed.

The design process (`docs/design-rules.md`) is followed with two differences: its step 2, research of the period, waits for the setting, so the rules part of step 3 is written first; and the first heroes and enemies are made and tested by the computer before the owner's review of the whole doc.

## Open

The open questions at the end of `design.md`, in the order they are asked.

## Task list

When the owner says to start designing: read `design.md`, `corpus/README.md` and `unit-design.md`; the other corpus files when their subject comes up. Then:

- Ask the owner for the setting (open question 1), then the idea, look and Greek name (2) and how many heroes (3).
- Ask the four points of the fight (4) and the items (5); write the answers into `design.md`.
- Research the setting's period and place; name the sources in `design.md`.
- Write `tools/playtest.py` from those rules (`unit-design.md`, "Playtest").
- By `unit-design.md`: two heroes and one group of 4 enemies; test; then the other heroes, enemies and items.
- Fill the other open rows of `design.md`; send the owner a one-screen summary for review.
