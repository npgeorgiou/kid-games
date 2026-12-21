# Collision (family record)

Feeling: The shape of the board is the enemy: where you step decides what hits you, so every step is chosen for where you land.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.121, synergy 0.022

Units: `tools/lab/families/collision.js`. Soup: `units/collision-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers.

Fuses count steps (rule 18); no other unit uses time passing (rule 20).
Currency: hits on the hero, by where he stands (makers Cornerer, Crusher, Railer, Rimrunner, Wallbanger, Ricochet; users Pitfighter, Hemmer, Railguard, Pinner, Ricochet). No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Cornerer | strike -> counts moves | maker | When the hero steps onto a corner tile, Cornerer hits him for 1. |
| Crusher | damage -> counts dies | maker | When the hero steps onto the middle tile, Crusher hits him for 1 for each monster touching it. |
| Railer | move -> fires when moves_onto | maker | When the hero steps onto an edge tile touching Railer, Railer hits him for its fists. |
| Rimrunner | move -> fires when moves | maker | When the hero steps from one outer tile to another, Rimrunner hits him for 1. |
| Wallbanger | kill -> fires when leaves_play | maker | When the hero kills a monster on an outer tile, Wallbanger hits him for 1. |
| Ricochet | copy -> fires when strikes | maker and user | While Ricochet stands, when a monster touching the hero hits him, the monster on the opposite side of him hits him for 1. |
| Pitfighter | summon -> fires when damaged | user | Gains 1 heart each time a monster hits the hero while he stands in the middle. |
| Hemmer | start_attack -> fires when damaged | user | Gains 1 fist each time a monster hits the hero while he stands in a corner. |
| Railguard | strike -> counts damaged of unit | user | While Railguard stands, 1 armor of the hero does not count for each hit he took on an edge tile since it came, up to 2. |
| Pinner | swap -> fires when damaged | user | While Pinner stands, each hit on the hero while he stands in a corner takes 1 more armor. |

Solo harm: Wallbanger 27%, Rimrunner 25%, Railer 21%, Cornerer 17%, Pinner 5%, Crusher 3%, Railguard 1%, Pitfighter 1%, Hemmer 0%, Ricochet 0%.
Strongest trios (harm, synergy): Crusher+Rimrunner+Ricochet 21%, 11%; Cornerer+Crusher+Rimrunner 26%, 11%; Crusher+Rimrunner+Pinner 22%, 11%.
Strongest pairs (mean synergy): Crusher+Rimrunner 10%, Cornerer+Crusher 8%, Ricochet+Rimrunner 6%, Railguard+Rimrunner 6%.
Weakest pairs: Pinner+Wallbanger -1%, Hemmer+Wallbanger -1%, Railer+Wallbanger -2%.
