# Collision (family record)

Feeling: The shape of the board is the enemy: where you step decides what hits you, so every step is chosen for where you land.
Owner yes:
Lab: trio harm 0.126, synergy 0.005

Units: `tools/lab/families/collision.js`. Soup: `units/collision-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios.

| Unit | Soup group | What it does | Interacts with |
|---|---|---|---|
| Rail | strike -> counts moves | When the hero steps onto an edge tile touching Rail, Rail hits him for its fists. | Ram |
| Clamp | move -> fires when moves_onto | When the hero steps onto a corner tile, each monster touching it hits him for 1. | Pinner, Shutter |
| Ram | give_keyword -> fires when moves | Every monster in the hero's row hits 1 harder. | Rail, Ricochet, Hub |
| Ricochet | damage -> fires when countdown_done | Every 3rd time passes, Ricochet hits the hero for its fists if he is in its row or column. | Ram |
| Brace | start_attack -> fires when damaged | When the hero hits Brace from a corner and it survives, Brace hits him again. | Pinner |
| Pinner | cant -> counts moves | While the hero stands in a corner, every monster's hit ignores his armor. | Clamp, Brace |
| Hub | repeat -> counts moves | Hits twice as hard while the hero stands in the middle. | Ram |
| Bumper | damage -> counts dies | When a monster in Bumper's row or column dies, Bumper hits the hero for its fists if he is in Bumper's row or column. | Ram |
| Wedge | cant -> fires when damaged | Takes only 1 from each of the hero's fist hits while he stands on an edge. | Pinner, Hub |
| Shutter | swap -> fires when turn_end | When the hero steps out of a corner, he takes 1 for each monster touching that corner. | Clamp |

Solo harm: Rail 28%, Ricochet 24%, Wedge 23%, Shutter 15%, Clamp 10%, Bumper 9%, Ram 5%, Hub 4%, Pinner 3%, Brace 2%.
Strongest trios (harm, synergy): Rail+Pinner+Ram 20%, 9%; Rail+Clamp+Ram 21%, 7%; Rail+Ram+Brace 18%, 7%.
Strongest pairs (mean synergy): Rail+Ram 6%, Clamp+Ram 4%, Rail+Pinner 4%, Ram+Shutter 3%.
