# dungeon-solo

One-player tile dungeon game (working name). A rough test version exists.

## How to play

Open `dungeon-solo.html`. Tap a tile next to the hero to step or fight; with the mouse over a monster its ability shows; the column at the left holds the hero's passive (heals 1 each step), his active (round snowflake button: the next monster does no damage) and empty item slots; fists are strength; after 20 kills the boss arrives. The design is in `design.md` (Status: draft).

## Files

| File | What |
|---|---|
| `dungeon-solo.html` | The rough test version, one file, edited directly |
| `tools/flows.py`, `tools/harness.py` | Play tests |
| `design.md` | The design doc: sheet, full design, completeness check, prototype results, open questions |
| `inspiration.md` | The games this one takes after: loop, mechanics, heroes, enemies, tiles, compared |
| `WARNINGS.md` | Traps as instructions |
| `tiles.md` | Tiles from other games, and whether each fits ours |
| `tools/simulate.py` | Test games for one unit on the game's own rules; prints the lines of its record |
| `units/` | One record per unit made by the design process; `legacy.txt` names the units made before it |
| `enemy-item-options.md` | The family rules, the 12 chosen monster families (5 monsters each), and the item list |
| `hero-brief.md` | Everything a fresh agent needs to write hero ideas for the 12 factions |
| `hero-agent-notes.md` | The fresh agent's hero ideas with evidence and doubts |
| `enemy-item-brief.md` | Everything a fresh agent needs to write monster families and item effects without seeing `enemy-item-options.md` |

Abilities come from Three Bases: read `docs/three-bases-source.md` first.

## Checks

`python3 tools/harness.py flows`. A page address with `?seed=` repeats a game, `?board=` sets a scene. `python3 tools/simulate.py <unit>` plays the test games of a unit record. The push check also checks every unit record (`.githooks/unit_records.py`).

## Now

Rough version: Frostborn hero against the Legion family (spearman, shield bearer, banner, captain, horn, and an 8-heart boss), with 65% monster tiles, 10% potions, 10% armor and 5% each of powder keg, fireball and lightning; hero with 5 hearts and 5 armor, boss after 20 kills, icons from `tools/icons`, no sound, items, shop or gold. The units are the old ones, named in `units/legacy.txt`; none was made by the design process. `tiles.md` lists every tile of the library games in our terms; the 10 items in `enemy-item-options.md` are a first draft, untested.

## Open

Which units the Legion gets (no feeling sentence approved yet), the boss, how many tiles are monsters, which of the other tile kinds in `tiles.md` come in, and the open questions at the end of `design.md`.

## Task list

- Arcanists hero active (reuses an active item) has nothing to reuse: owner picks another.
- Extend the unit record check to heroes when they are built.
- Legion units by the process in `docs/design-rules.md`, "Units, heroes and items": feeling and situation (a full line of monsters side by side, far stronger than the same monsters apart) are approved, step 2 research is done; go on at step 4 (`npgeorgiou/three-bases` must be cloned for any new research). A trick may depend on neighbours, on which tiles are on the grid or on the hero's items; no unit only gains fists.
- Boss: thematic and working with the board; made by the process; `tools/simulate.py` cannot play "without" for the boss yet.
- The board is almost full of monsters: fewer monster tiles, and he picks which tiles from `tiles.md` fill the rest; test with `tools/simulate.py`.
- The 10 items in `enemy-item-options.md`: test each by the process; extend the record check to items.
- Each unit in `units/legacy.txt`: redo it by the process, then delete its line.
- Owner picks new tile kinds from `inspiration.md` (the grid has monsters, potions and armor); no weapons that wear out.
- Owner tries the rough version with the child; write what it shows into "Prototype results".
- Collision passive: the owner wants stats on the edges of the grid; ask which stat (one effect changes one thing, and Ascendants already has strength on edges).
- Ask the owner for the setting, the Greek name and the idea, fantasy and look; research the setting's period and place and name the sources in `design.md`.
- Fill the open rows of `design.md`; send the owner a one-screen summary for review.
