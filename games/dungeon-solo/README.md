# dungeon-solo

One-player tile dungeon game (working name). A rough test version exists.

## How to play

Open `dungeon-solo.html`. Tap a tile next to the hero to step or fight; the snowflake button makes the next monster do no damage; after 20 kills the boss arrives. The design is in `design.md` (Status: draft).

## Files

| File | What |
|---|---|
| `dungeon-solo.html` | The rough test version, one file, edited directly |
| `tools/flows.py`, `tools/harness.py` | Play tests |
| `design.md` | The design doc: sheet, full design, completeness check, prototype results, open questions |
| `inspiration.md` | The games this one takes after: loop, mechanics, heroes, enemies, tiles, compared |
| `WARNINGS.md` | Traps as instructions |
| `enemy-item-options.md` | The family rules, the 12 chosen monster families (5 monsters each), and the item effects with their checks |
| `hero-brief.md` | Everything a fresh agent needs to write hero ideas for the 12 factions |
| `hero-agent-notes.md` | The fresh agent's hero ideas with evidence and doubts |
| `enemy-item-brief.md` | Everything a fresh agent needs to write monster families and item effects without seeing `enemy-item-options.md` |

Abilities come from Three Bases: read `docs/three-bases-source.md` first.

## Checks

`python3 tools/harness.py flows`. A page address with `?seed=` repeats a game, `?board=` sets a scene.

## Now

Rough version: Frostborn hero against the Legion family, healing tiles, boss after 20 kills, plain look, no sound, items, shop or gold. The 12 heroes, 12 monster families and the item effects are written in `design.md` and `enemy-item-options.md`. Design step 3 (`docs/design-rules.md`) is still open: setting, tile pay, prices, retry.

## Open

The open questions at the end of `design.md`.

## Task list

- Owner picks new tile kinds (the grid has only monsters and healing).
- Owner tries the rough version with the child; write what it shows into "Prototype results".
- Collision passive: the owner wants stats on the edges of the grid; ask which stat (one effect changes one thing, and Ascendants already has strength on edges).
- How many monster families are on the grid per level: the owner said "found in play" and set it aside; sources so far: Slay the Spire draws its first 3 fights of an act from an easy pool and the rest from a hard pool; Into the Breach asks for 5 or 7 kills and has about 7 enemies on the board; Claude's idea: 6, 8, 10 kills with 1, 2, 3 families.
- Ask the owner for the setting, the Greek name and the idea, fantasy and look; research the setting's period and place and name the sources in `design.md`.
- Fill the open rows of `design.md`; send the owner a one-screen summary for review.
