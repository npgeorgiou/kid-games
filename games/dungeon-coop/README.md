# dungeon-coop

Room-by-room dungeon game with a party of two heroes on one screen, for one or two humans (working name), based on Darkest Dungeon. Not built: only the design doc exists.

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

The design process (`docs/design-rules.md`) is followed with two differences: the rules part of step 3 was written before step 2, the research of the period; and the first heroes and enemies are made and tested by the computer before the owner's review of the whole doc.

## Open

The open questions at the end of `design.md`, in the order they are asked.

## Task list

When the owner says to start designing: read `design.md`, `corpus/README.md` and `unit-design.md`; the other corpus files when their subject comes up. Then:

- Research the Byzantine border: the akrites and their songs, the peoples and armies they met, the beings of its folklore, the Orthodox side, the underground cities, the visual style. Written with its sources in `corpus/byzantine-border.md`.
- From it, propose who each of the 12 factions is here, humans and mythical beings; the owner approves.
- Agree the idea, the fantasy and the Greek name (open question 1).
- Write `tools/playtest.py` from those rules (`unit-design.md`, "Playtest").
- By `unit-design.md`: two heroes and one family of enemies; test; then one hero and one family from each of the 12 factions, and the items.
- Fill the other open rows of `design.md`; send the owner a one-screen summary for review.
