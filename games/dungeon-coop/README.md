# dungeon-coop

Room-by-room dungeon game with a party of two heroes on one screen, for one or two humans based on Darkest Dungeon. Greek name: Φρυκτωρίες. Built and playable from the first fire to the last.

## How to play

Tap the next beacon on the map. In the fortress choose two heroes and who stands in front, put items in their slots, pay coins to learn, and buy in the market. Then room after room: get ready (who stands in front, one supply), fight, take what is found, choose a door; a more dangerous door lets you take more. Both fallen costs one of three flames. In the last room tap the wood to light the fire; a new hero comes.

In a fight the lit hero acts: tap an ability, then whom (what they would lose blinks on their life). The dots on an ability: gold = from where, red = which enemies, green = which of ours; the red number is its damage. The dots above a character: one acts next, two after him, and so on; no dot has acted. Tap a character for its abilities and states. Hold the lock on the map to open every beacon and hero, or to start over.

## Files

| File | What |
|---|---|
| `design.md` | The design doc: sheet, full design, completeness check, prototype results, open questions |
| `unit-design.md` | How heroes, enemy families and items are made |
| `design/<Faction>/` | The design of each hero and family, step by step; `sheet.md` is what the owner reads |
| `items.md` | The items and what they come from |
| `dungeon-coop.html` | The built game, one file |
| `build.py` | Builds it from `src/`, `tools/units.txt`, `src/icons.txt`, `art/fx/` and the icons |
| `src/index.html`, `src/page.js` | The style; the screens, touch and how a fight is shown |
| `src/rules.js` | The fight for the page, and everything between fights: beacons, places, dangers, supplies, loot, lessons, market, the long road |
| `src/figures.js`, `src/places.js`, `src/sound.js` | The drawn characters; the rooms, found things and map; the sounds |
| `src/icons.txt` | Which icon each hero ability and item has |
| `src/fight.wasm.txt` | `tools/fight.c` compiled for the page by `tools/make_wasm.py` |
| `art/fx/` | Effect strips |
| `tools/campaign.js` | Plays the whole campaign undrawn: how hard each beacon is; what each item, supply, danger, place and lesson changes |
| `tools/harness.py`, `tools/flows.py` | The game's tests |
| `corpus/` | What the game is built from: the rank games in searchable lists, the Three Bases library, the setting; start at `corpus/README.md` |
| `tools/library.py` | Asks the Three Bases library which real cards work together; use it as `corpus/asking-the-library.md` says |
| `tools/playtest.py` | Plays whole fights by the rules; shows whether a family is a team, what each ability, enemy and item changes, and what is there twice |
| `tools/units.txt` | The heroes, enemies and items it plays with; made by `tools/design.py` |
| `tools/design.py`, `tools/design_cards.py` | The process every hero and enemy goes through; `tools/test_design.py` tries the ways around it |
| `tools/bench.txt`, `tools/items.txt` | The stand-ins, also the fixed measure of the tests; the items |
| `src/words.js` | What abilities, states and items do, in words |
| `tools/fight.c` | The fight itself: rules, effects, moments, the players that plan ahead |
| `tools/ask.py` | Every question to the rank games and the card library, with short answers; which one when: `corpus/asking.md` |
| `tools/lists.py` | Makes the game lists into a database for `ask.py` |
| `tools/check_lists.py` | Checks the form of the game lists and says how full each is |
| `tools/check_sources.py` | The commit check: every hero, enemy and item names its sources |
| `WARNINGS.md` | Traps as instructions |

## Checks

`python3 tools/harness.py flows`: the game played through the screen (the push check runs it).

`node tools/campaign.js`: how hard the beacons are; `node tools/campaign.js things 200 item`: what each item is worth (also supply, danger, place, lesson); signs to look at.

`python3 tools/playtest.py test`: the simulated fight keeps the rules of `design.md`. Run after changing `fight.c` or `playtest.py`; both need gcc.

`python3 tools/playtest.py`: how the heroes do against every family; a sign to look at, not a test that passes or fails.

`python3 tools/ask.py test`: every question to the libraries still answers, shortly. Run after changing `ask.py`, a list or `corpus/asking.md`.

## Now

The whole game plays: nine beacons, 12 heroes, 12 families of 5 enemies, 60 items and 8 pairs of them, 10 supplies, 5 places with a rule, 6 dangers, 36 tricks, a market, flames, the long road, saving. All pictures are drawn in code, all sounds are made in code, and there is no music. The page and the simulator run the same fight (`tools/fight.c`).

Heroes and enemies come into the game only through a process that cannot be skipped (`unit-design.md`). All 12 heroes and their families are through it, approved by the owner, and in the game. Everything else he had not decided is marked "new" in `design.md` and waits for him, as does `items.md`. It is not on the library page.

## Open

- A supply can be used only before a fight. Using it during a fight, without the turn, needs a change of the fight itself (`tools/fight.c`), and then all 12 heroes and families must be tested again and get the owner's yes again: he says if he wants it.
- Lamia's brood holds the first beacon and the Saracens the eighth, because the Saracens beat the first heroes too often (`node tools/campaign.js`): the owner says if it stays.
- How hard the new heroes and enemies are for people: the owner plays them; life never changes by level (owner).
- The owner's review of the rows marked "new" in `design.md`, and of the items.
- The questions under "Prototype must answer", with the child.
- Music, voice and real sounds: the owner's files.

## Task list

- An expedition goes on where it was after the game is closed.
- Fights that last 9 rounds or more: find which families and heroes make them, and shorten them without touching heroes or enemies.
- A way to hurry the enemies' turns.
- Measure pairs of items and the long road; the weakest items (Olive branch, Smelling salts, Myrrh, Silver bell) get stronger.
- More kinds of finds, with a choice and a price, asked from the library.
- What the owner changes in the review.
- When he says the game is done: its icon and its line on the library page (`library/README.md`).
