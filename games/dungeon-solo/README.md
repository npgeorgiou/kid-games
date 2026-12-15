# dungeon-solo

One-player tile dungeon game (working name). Not built: only the design doc exists.

## How to play

Not built. The design is in `design.md` (Status: draft).

## Files

| File | What |
|---|---|
| `design.md` | The design doc: sheet, full design, completeness check, prototype results, open questions |
| `WARNINGS.md` | Traps as instructions |
| `enemy-item-options.md` | The family rules, the 12 monster families (5 monsters each), and the item effects with their checks |
| `hero-brief.md` | Everything a fresh agent needs to write hero ideas for the 12 factions |
| `hero-agent-notes.md` | The fresh agent's hero ideas with evidence and doubts |
| `enemy-item-brief.md` | Everything a fresh agent needs to write monster families and item effects without seeing `enemy-item-options.md` |

Abilities come from Three Bases: read `docs/three-bases-source.md` first.

## Checks

None yet.

## Now

Design doc drafted from the owner's decisions; step 3 of the design process (`docs/design-rules.md`) is in progress. The 12 heroes are chosen and written in the hero table of `design.md` (rules 1-14 above it); Collision's passive is open. The monster families and item effects are written in `enemy-item-options.md` for the owner to mark. The setting and its research are still to do.

## Open

The open questions at the end of `design.md`.

## Task list

- Owner marks the monsters and items to change in `enemy-item-options.md`; change only those.
- Collision passive: the owner wants stats on the edges of the grid; ask which stat (one effect changes one thing, and Ascendants already has strength on edges).
- Start a fresh agent on `enemy-item-brief.md`; compare its `/home/claude/out/agent-enemies-items.md` with `enemy-item-options.md` in tables; the owner picks.
- Run `keyword_lift.py` on the enemy and item concepts (see `docs/three-bases-source.md`) and add what it finds to the evidence.
- Number of kills before the boss, and how many monster families are on the grid per level: the owner said "found in play" and set it aside; sources so far: Slay the Spire draws its first 3 fights of an act from an easy pool and the rest from a hard pool; Into the Breach asks for 5 or 7 kills and has about 7 enemies on the board; Claude's idea: 6, 8, 10 kills with 1, 2, 3 families.
- Ask the owner whether the sidebar has room for a fourth item (Arcanists' passive).
- Ask the owner for the setting, the Greek name and the idea, fantasy and look; research the setting's period and place and name the sources in `design.md`.
- Fill the open rows of `design.md`; send the owner a one-screen summary for review.
