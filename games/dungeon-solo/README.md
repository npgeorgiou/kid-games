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
| `units/*-soup.md` | The family's soup (made by `tools/soup/soup.py`; the old ones still hold ten monster ideas); `units/network.py` builds `units-network.html` from them (`cd units && python3 network.py`; it also reads `units/lab-results.json` and `units/combos.py`) |
| `units/rule-check.md` | The rule check of all monster ideas against WARNINGS and the family rules |
| `units/combos.py` | Written combos between units of one family, drawn on the network page |
| `units/overlap.py` | Checks that no two monster ideas share an effect and a trigger |
| `units-network.html` | Open in a browser: dots are the monster ideas, arrows are their interactions |
| `enemy-item-options.md` | The family rules, the 11 families (Rotborn and Devourers are one family; idea, mechanics, boss abilities; units are made by the process, 3 and the boss on top), and the item list |
| `heroes.md` | The heroes as the game has them now: start, passive, active; copied from the game's hero table |
| `enemy-item-brief.md` | Everything a fresh agent needs to write monster families and item effects without seeing `enemy-item-options.md` |

Abilities come from Three Bases: read `docs/three-bases-source.md` first.

## Checks

`python3 tools/harness.py flows`. A page address with `?seed=` repeats a game, `?board=` sets a scene. `python3 tools/simulate.py <unit>` plays the test games of a unit record; `python3 tools/balance.py 400` plays whole games. The push check also checks every unit record (`.githooks/unit_records.py`).

## Now
Ten heroes (Frostborn, Arcanists, Menders, Legion, Bastion, Collision, Thieves, Rotborn, Reedstalkers, Devourers); each starts with his own fists, life and armor; fists, life, armor stop at 10. Menders heal 3 hearts with the button. Powder keg, dynamite, knife, lightning and fireball take 3 hearts; a fireball sits on an edge tile and hits its whole line; knives and fireballs spawn pointing at a monster when they can. Active reset (shrine) chance 2%. Starts (fists/life/armor): Frostborn 3/6/5, Arcanists 3/8/5, Menders 3/4/4, Legion 3/6/6, Bastion 3/3/3, Collision 3/8/7, Thieves 3/6/5, Rotborn 3/3/3, Reedstalkers 3/5/4, Devourers 3/8/7. Win rates, 100 games each, dedicated players: Frostborn 73, Arcanists 71, Menders 69, Legion 72, Bastion 83, Collision 69, Thieves 56, Rotborn 95, Reedstalkers 76, Devourers 71.

## Open
Heroes win 55 to 75% (200 games each; Thieves 55%, Frostborn 75%). Drummer and Skirmisher change the pick in 1 to 2% of positions; the commit check needs 5%.

## Task list

- Redo every family of `units/*-soup.md` from step 1 of `docs/design-rules.md` (Units, heroes and items), one whole family at a time, starting with arcanists: units that interact, built from the soup's `Links:` lines and cards (a soup that lists no interactions is redone), any board element allowed; test with `node tools/lab/family.js <games> <ids>` (synergy above 0, real harm); write `units/<family>.family.md`; the held-back soup wording changes (arcanists, frostborn, thieves) and `units-network.html` go in with that record.
- Lab: measure each black arrow (B alone against A and B), kill-order tests through `tools/simulate.py`, and draw black arrows from coded effects, not from `units/combos.py`.

- Arcanists hero active (reuses an active item) has nothing to reuse: owner picks another.
- Extend the unit record check to heroes when they are built.
- Boss: thematic and working with the board; made by the process; `tools/simulate.py` cannot play "without" for the boss yet.
- The board is almost full of monsters: fewer monster tiles, and he picks which tiles from `tiles.md` fill the rest; test with `tools/simulate.py`.
- The 10 items in `enemy-item-options.md`: test each by the process; extend the record check to items.
- Each unit in `units/legacy.txt`: redo it by the process, then delete its line.
- Owner picks new tile kinds from `inspiration.md` (the grid has monsters, potions and armor); no weapons that wear out.
- Owner tries the rough version with the child; write what it shows into "Prototype results".
- Collision passive: the owner wants stats on the edges of the grid; ask which stat (one effect changes one thing).
- Ask the owner for the setting, the Greek name and the idea, fantasy and look; research the setting's period and place and name the sources in `design.md`.
- Fill the open rows of `design.md`; send the owner a one-screen summary for review.
