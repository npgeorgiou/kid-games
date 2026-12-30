# dungeon-solo

One-player tile dungeon game (working name).

## How to play

Open `dungeon-solo.html`. In the Journey tab pick a hero at the left (his battles open beside him), buy and carry items, and tap Battle: a journey is 9 battles, one enemy family each (rules: `design.md`, "The journey"). The Test tab (also `dungeon-solo.html#test`) opens any level, the neutrals too, with any hero and without items. In a battle tap a tile next to the hero to step or fight. With the mouse over a tile its words show and, if he can go there, the board as it would be. The hero's passive and ability are in the slots at the left. After 20 kills the boss comes; the level is won when no enemy is left. Each unit's fists and share and each tile's amount and share can be changed while playing; Export all gives them as text.

## Files

| File | What |
|---|---|
| `dungeon-solo.html` | The game, one offline file. Never edited: built by `node tools/lab/build-test.js`; rebuild after any change in `tools/lab/` |
| `tools/lab/engine.js` | The rules without pictures; heroes, items, tile odds and limits are in its NUMBERS section |
| `tools/lab/families/<family>.js` | The family's units as code: text, fists, hooks, and `interacts` (with, reason) |
| `tools/lab/test-page.html` | The page: the map and shop (JOURNEY section), drawing, taps, the number panels |
| `tools/lab/numbers.json` | The owner's numbers (families, tiles) from his Export all; what the game starts with |
| `tools/lab/icons.json`, `tips.json`, `effects.js`, `fx/`, `sounds/` | Tile and hero icons; tiles' words; what tiles do to monsters, drawn; effect strips (cut by `tools/particle-effects/strip.py`); sounds, all at -16 LUFS (`VOLUME` in the page sets how loud each plays) |
| `tools/make-sounds.py` | Makes the sounds that are not recordings |
| `tools/flows.py`, `tools/harness.py` | The tests |
| `tools/lab/player.js`, `worth.js` | The smart player: learns from its own games what a board is worth, looks 2 or 3 moves ahead; Shuffler chooses its swaps with `worth.js` |
| `tools/lab/matrix.js` | Wins of every hero against every family, with the smart player; decides the order of each hero's battles. `node matrix.js` measures only what changed, 100 games a pair (`measured.js` knows what changed), then rebuild |
| `tools/lab/families/matrix.json`, `brains.json` | Its results; what the player learned with each hero (built into the game for Shuffler) |
| `tools/lab/families/<family>.lab.json` | How much each unit and trio harms the hero: `node family.js 30 <ids> > families/<family>.lab.json` |
| `tools/lab/memory.js` | What each unit remembers that is not drawn on its tile (`node memory.js <games> <ids>`) |
| `units-network.html` | The units as dots and their interactions as arrows; drawn by `node tools/lab/network.js` (template `units/network_page.html.in`) |
| `design.md` | The design doc |
| `enemy-item-options.md` | The rules for families, the families and their units, the items |
| `unit-design.md` | How a family, hero or item is made, step by step |
| `units/<family>-soup.md`, `translation.md` | Each family's soup (`tools/soup/soup.py`, checked by `tools/check_soup.py`), and what its card words are in this game |
| `inspiration.md`, `tiles.md` | The games this one takes after, and their tiles that could fit ours |
| `WARNINGS.md` | Traps as instructions |

Abilities come from Three Bases: read `docs/three-bases-source.md` first.

## Checks

`python3 tools/harness.py flows`

## Now

10 heroes, 9 families, playable; the neutrals only in the Test tab, with sounds; the journey, the shop and its items, and every hero's two abilities as items.

## Open

- The owner tries the journey: is the price right.
- Icons that only stand in, as the packs have none: Cheese (rice ball), Mushroom (umbrella), Blood altar (crystal ball).
- The order of the battles is from before the last change of the tiles' chances and of the abilities (time passes, shared uses); it is measured again when the owner asks.
- Heroes and families out of line in `tools/lab/families/matrix.json`: the owner decides what changes.

## Task list

- The boss: a theme, and abilities that work with the board.
- Fewer monsters on the board: the owner picks from `tiles.md` which tiles fill the rest.
- The owner tries the game with the child.
- The setting, the Greek name, the idea and the look; then research the period and fill the open rows of `design.md`.
