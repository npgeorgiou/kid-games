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
| `tools/balance.py` | Whole games for the smart player (`simulate.py`'s) with numbers given as JSON; prints how often Frostborn wins and loses |
| `units/` | One record per unit made by the design process; `legacy.txt` names the units made before it |
| `enemy-item-options.md` | The family rules, the 12 chosen monster families (5 monsters each), and the item list |
| `hero-brief.md` | Everything a fresh agent needs to write hero ideas for the 12 factions |
| `hero-agent-notes.md` | The fresh agent's hero ideas with evidence and doubts |
| `enemy-item-brief.md` | Everything a fresh agent needs to write monster families and item effects without seeing `enemy-item-options.md` |

Abilities come from Three Bases: read `docs/three-bases-source.md` first.

## Checks

`python3 tools/harness.py flows`. A page address with `?seed=` repeats a game, `?board=` sets a scene. `python3 tools/simulate.py <unit>` plays the test games of a unit record; `python3 tools/balance.py 400` plays whole games. The push check also checks every unit record (`.githooks/unit_records.py`).

## Now
Eleven heroes (Frostborn, Arcanists, Menders, Legion, Bastion, Ascendants, Collision, Thieves, Rotborn, Reedstalkers, Devourers); each starts with his own life, armor and fists; life, armor, fists and Bastion's defence stop at 10. Menders heal 3 hearts with the button; Ascendants heal 1 heart for each step that is not a fight, and the button turns a tile's numbers into hearts. Monster fists: Drummer 2, Guard 3, Skirmisher 3, Quartermaster 2, boss 4. Active reset (shrine) chance 2%. Win rates, 100 games each, dedicated players: Frostborn 13, Arcanists 16, Menders 6, Legion 8, Bastion 65, Ascendants 22, Collision 6, Thieves 11, Rotborn 28, Reedstalkers 20, Devourers 5.

## Open
Unit record check: Drummer, Guard, Skirmisher and Quartermaster now change the pick in 6 to 10% of positions. Most heroes win under 25%: stats or monster fists need retuning; Bastion is far above the rest.

## Task list

- Arcanists hero active (reuses an active item) has nothing to reuse: owner picks another.
- Extend the unit record check to heroes when they are built.
- Boss: thematic and working with the board; made by the process; `tools/simulate.py` cannot play "without" for the boss yet.
- The board is almost full of monsters: fewer monster tiles, and he picks which tiles from `tiles.md` fill the rest; test with `tools/simulate.py`.
- The 10 items in `enemy-item-options.md`: test each by the process; extend the record check to items.
- Each unit in `units/legacy.txt`: redo it by the process, then delete its line.
- Owner picks new tile kinds from `inspiration.md` (the grid has monsters, potions and armor); no weapons that wear out.
- Owner tries the rough version with the child; write what it shows into "Prototype results".
- Collision passive: the owner wants stats on the edges of the grid; ask which stat (one effect changes one thing, and Ascendants already has strength on edges).
- Ask the owner for the setting, the Greek name and the idea, fantasy and look; research the setting's period and place and name the sources in `design.md`.
- Fill the open rows of `design.md`; send the owner a one-screen summary for review.
