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
| `units/` | The soups, the family records (`<family>.family.md`), one record per unit made by the process, `legacy.txt` (units in the page made before the process) |
| `units/*-soup.md` | The family's soup, made by `tools/soup/soup.py` (checked by `tools/check_soup.py`) |
| `translation.md` | What each card word of the soups is in this game, and which are refused |
| `units-network.html` | The units as dots and their coded interactions as arrows, with the lab's trios; drawn by `node tools/lab/network.js` from `tools/lab/families/` (template `units/network_page.html.in`) |
| `tools/lab/memory.js` | What each unit remembers that is not drawn on its tile, and whether it reads what another unit remembers (`node memory.js <games> <ids>`) |
| `tools/lab/families/<family>.lab.json` | The family's lab results: `node family.js 30 <ids> > families/<family>.lab.json` |
| `tools/lab/families/<family>.js` | The family's 10 units as code: text, body, hooks, and `interacts` (with, reason) |
| `enemy-item-options.md` | The family rules 1 to 19 (what is allowed and refused), the 11 families (Rotborn and Devourers are one family; idea, mechanics, boss abilities; each is 10 units that interact and the boss on top), and the item list |
| `heroes.md` | The heroes as the game has them now: start, passive, active; copied from the game's hero table |

Abilities come from Three Bases: read `docs/three-bases-source.md` first.

## Checks

`python3 tools/harness.py flows`. A page address with `?seed=` repeats a game, `?board=` sets a scene. `python3 tools/simulate.py <unit>` plays the test games of a unit record; `python3 tools/balance.py 400` plays whole games. The push check also checks every unit record (`.githooks/unit_records.py`).

## Now
Monster families: 11 families of 10 units each, built on currencies (deaths, new monsters, hits on the hero, time passing, the count of family monsters); each unit makes a currency or grows from it, and no unit names another.
Ten heroes (Frostborn, Arcanists, Menders, Legion, Bastion, Collision, Thieves, Rotborn, Reedstalkers, Devourers); each starts with his own fists, life and armor; fists, life, armor stop at 10. Menders heal 3 hearts with the button. Powder keg, dynamite, knife, lightning and fireball take 3 hearts; a fireball sits on an edge tile and hits its whole line; knives and fireballs spawn pointing at a monster when they can. Active reset (shrine) chance 2%. Starts (fists/life/armor): Frostborn 3/6/5, Arcanists 3/8/5, Menders 3/4/4, Legion 3/6/6, Bastion 3/3/3, Collision 3/8/7, Thieves 3/6/5, Rotborn 3/3/3, Reedstalkers 3/5/4, Devourers 3/8/7. Win rates, 100 games each, dedicated players: Frostborn 73, Arcanists 71, Menders 69, Legion 72, Bastion 83, Collision 69, Thieves 56, Rotborn 95, Reedstalkers 76, Devourers 71.

## Open
Heroes win 55 to 75% (200 games each; Thieves 55%, Frostborn 75%).

All 11 families are built the currency way in `tools/lab/families/` with records in `units/<family>.family.md` (Owner yes given); none is in the page yet.
- Thieves harm is 8%, below the 10% aim. No unit uses time passing except one fuse in Menders, Ascendants, Reedstalkers, Frostborn and Growers.
- The rule "a unit never depends on what another unit remembers" waits for his "Owner approved" before it goes into `docs/design-rules.md`.

## Task list

- Lab: measure each black arrow (B alone against A and B), kill-order tests through `tools/simulate.py`, and draw black arrows from the `interacts` of `tools/lab/families/`; rewrite the page generator (`units/network_page.html.in` is its template).


Later, none of it blocks making units:

- Extend the unit record check to heroes when they are built.
- Boss: thematic and working with the board; made by the process; `tools/simulate.py` cannot play "without" for the boss yet.
- The board is almost full of monsters: fewer monster tiles, and he picks which tiles from `tiles.md` fill the rest; test with `tools/simulate.py`.
- The 10 items in `enemy-item-options.md`: test each by the process; extend the record check to items.
- The page plays with 5 units made before the process (`units/legacy.txt`: drummer, bearer, skirmisher, quartermaster, boss); a built family replaces them in the page, and their lines and records go then.
- Owner picks new tile kinds from `inspiration.md` (the grid has monsters, potions and armor); no weapons that wear out.
- Owner tries the rough version with the child; write what it shows into "Prototype results".
- Ask the owner for the setting, the Greek name and the idea, fantasy and look; research the setting's period and place and name the sources in `design.md`.
- Fill the open rows of `design.md`; send the owner a one-screen summary for review.
