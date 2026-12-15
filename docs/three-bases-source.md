# Taking mechanics from Three Bases

Three Bases is the owner's other game, in the repo `npgeorgiou/three-bases`. Its card library and its 12 factions are the source of the mechanic families for abilities of heroes, enemies, tiles and items. Read this file only when a game's design asks for abilities.

## Reaching the repo

1. `add_repo` with owner `npgeorgiou`, repo `three-bases`, access `read`, or `push` when the owner asks for a change there. Push to it only when the owner asks; its own `CLAUDE.md` then applies for the commit (plain words, push to `main`).
2. Clone it whole, library included (about 121 MB, command timeout 10 minutes): `git clone --depth 1 https://github.com/npgeorgiou/three-bases /home/claude/three-bases`.
3. For the concept links run `gunzip -kf links.sqlite.gz` in `three-bases/library/cards_db`.
4. Its `CLAUDE.md` is for chats in that repo; its rules do not apply here. Only its data is used.

## Where the data is

| Need | File |
|---|---|
| The 12 factions: what each does and its concepts | `three-bases/factions/roster/work/kernel_factions.md` |
| Where the faction work stands | `three-bases/factions/roster/HANDOFF.md` |
| How to ask the card library (what a mechanic does, what feeds it, what works with it) | `three-bases/library/README.md`; commands run as `python3 ask.py ...` in `three-bases/library/cards_db` |
| Mechanic ideas grouped by when they act | `three-bases/factions/keyword-index.md` and `keyword-index-always.md` |
| Units: strength, defence, reach, shapes | `three-bases/summary/06-units-general.txt` |
| Order in which effects fire | `three-bases/summary/07-areas-resolution.txt` |
| Stat budget by value of a unit's abilities, wording of ability text | `three-bases/summary/09-card-design-rules.txt` |

## Rules for using it

- Take mechanics only, never names or wording of cards, factions or other games.
- Every ability written for a kid-games game names the mechanic family it comes from, in the design doc.
- Three Bases values (numbers, costs) are not copied; each game sets its own.
- Three Bases may have changed since this file was written: read the files in the clone, never from memory.
- Keywords that the cards of a concept also carry, against their game's average: `python3 library/cards_db/keyword_lift.py <faction letter or name> [concept ...]` in the Three Bases clone; the results for all 12 factions are in `docs/three-bases-keyword-lift.md`.
