# dungeon-solo

One-player tile dungeon game (working name). A rough test version exists.

## How to play

Open `dungeon-solo.html`. Tap a tile next to the hero to step or fight; with the mouse over a tile its ability shows, and if he can go there, the board as it would be; the column at the left holds the hero's passive (heals 1 each step), his active (round snowflake button: the next monster does no damage) and empty item slots; fists are strength; after 20 kills the boss arrives. The design is in `design.md` (Status: draft).

## Files

| File | What |
|---|---|
| `dungeon-solo.html` | The rough test version, one file, edited directly; its EFFECTS section (what tiles do to monsters) is also built into `test.html` |
| `tools/flows.py`, `tools/harness.py` | Play tests |
| `test.html` | The human test version: the owner's families as levels (easiest first), any hero, changeable mid-game; each unit's fists and share and each tile's damage or gift and share, editable while playing, exported as JSON. Built by `node tools/lab/build-test.js` from `tools/lab/test-page.html`, the lab engine, the families and the effect strips in `tools/lab/fx/` (cut by `tools/particle-effects/strip.py`); rebuild after any family or engine change |
| `design.md` | The design doc: sheet, full design, completeness check, prototype results, open questions |
| `inspiration.md` | The games this one takes after: loop, mechanics, heroes, enemies, tiles, compared |
| `unit-design.md` | How a family, hero or item is made here, step by step |
| `WARNINGS.md` | Traps as instructions |
| `tiles.md` | Tiles from other games, and whether each fits ours |
| `tools/simulate.py` | Test games for one unit on the game's own rules; prints the lines of its record |
| `tools/balance.py` | Whole games for the smart player (`simulate.py`'s) with numbers given as JSON; prints how often Frostborn wins and loses |
| `units/` | The soups and the family records (`<family>.family.md`) |
| `units/*-soup.md` | The family's soup, made by `tools/soup/soup.py` (checked by `tools/check_soup.py`) |
| `translation.md` | What each card word of the soups is in this game, and which are refused |
| `units-network.html` | The units as dots and their coded interactions as arrows, with the lab's trios; drawn by `node tools/lab/network.js` from `tools/lab/families/` (template `units/network_page.html.in`) |
| `tools/lab/numbers.json` | The owner's numbers (heroes, families, tiles) from his Export all; built into `test.html` as what it starts with |
| `tools/lab/worth.js` | What a board is worth to the hero, by the weights the smart player learned; Shuffler chooses its swaps with it, on the page too |
| `tools/lab/player.js` | The smart player: learns from its own games what a board is worth, looks 2 or 3 moves ahead |
| `tools/lab/matrix.js` | Wins of every hero against every family but the neutrals with the smart player and the owner's numbers: `node matrix.js > families/matrix.json` (about an hour) |
| `tools/lab/families/matrix.json` | Its last results, and what the player learned against Shuffler's family (built into `test.html`) |
| `tools/lab/memory.js` | What each unit remembers that is not drawn on its tile, and whether it reads what another unit remembers (`node memory.js <games> <ids>`) |
| `tools/lab/families/<family>.lab.json` | The family's lab results: `node family.js 30 <ids> > families/<family>.lab.json` |
| `tools/lab/families/<family>.js` | The family's units as code: text, body, hooks, and `interacts` (with, reason) |
| `enemy-item-options.md` | The family rules 1 to 19 (what is allowed and refused), the 11 families (Rotborn and Devourers are one family; idea, mechanics, boss abilities; each is 3 units that interact and the boss on top; the owner's units and the neutral units), and the item list |
| `heroes.md` | The heroes as the rough version has them (the test version's are START in `tools/lab/engine.js`): start, passive, active; copied from the game's hero table |

Abilities come from Three Bases: read `docs/three-bases-source.md` first.

## Checks

`python3 tools/harness.py flows`. A page address with `?seed=` repeats a game, `?board=` sets a scene. `python3 tools/balance.py 400` plays whole games.

## Now
The test version (`test.html`) has fists only, no hearts: one number for hitting and for living, with armor on top; numbers and texts are in `tools/lab/engine.js`. The rough version still has hearts and the old Legion units.
Monster families: the owner's list in `enemy-item-options.md`, 3 units per family (Ascendants out, Reedstalkers none) and 11 neutral units, coded in `tools/lab/families/` and labbed (records in `units/<family>.family.md`); not in the page yet. The page still plays the old Legion units (drummer, bearer, skirmisher, quartermaster, boss). Only the hero's own kills count toward the boss and the active (one more use every 10; a shrine gives one too), Sprouts never. The level is won when the boss has come and no enemy is left.
Ten heroes (Frostborn, Arcanists, Menders, Legion, Bastion, Collision, Thieves, Rotborn, Reedstalkers, Devourers); starts in `heroes.md`.

## Open
Unit harm and synergy are to be talked through with the owner before the units go into the page.
The engine in `tools/lab/engine.js` still holds the old units' named rules (scribe, apprentice, bellringer and others); they go when the page gets the new units.

Vulture and Ghoul do the same with fists only, but for the amount; the owner says if one gets a new trick.

## Task list

- Code the owner's units (`enemy-item-options.md`) in `tools/lab/families/<family>.js`, 3 per family, replacing the 10-unit families; lab them; then put them in the page in place of the old Legion units. Ask him the items marked open first.
- Lab: measure each black arrow (B alone against A and B), kill-order tests through `tools/simulate.py`, and draw black arrows from the `interacts` of `tools/lab/families/`; rewrite the page generator (`units/network_page.html.in` is its template).


Later, none of it blocks making units:

- Boss: thematic and working with the board; made by the process; `tools/simulate.py` cannot play "without" for the boss yet.
- The board is almost full of monsters: fewer monster tiles, and he picks which tiles from `tiles.md` fill the rest; test with `tools/simulate.py`.
- The 10 items in `enemy-item-options.md`: test each by the process.
- Owner picks new tile kinds from `inspiration.md` (the grid has monsters, potions and armor); no weapons that wear out.
- Owner tries the rough version with the child; write what it shows into "Prototype results".
- Ask the owner for the setting, the Greek name and the idea, fantasy and look; research the setting's period and place and name the sources in `design.md`.
- Fill the open rows of `design.md`; send the owner a one-screen summary for review.
