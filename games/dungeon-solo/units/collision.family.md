# Collision (family record)

Feeling: The shape of the board is the enemy: where you step decides what hits you, so every step is chosen for where you land.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.110, synergy 0.018

Units: `tools/lab/families/collision.js`. Soup: `units/collision-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers.

Currencies: hits on the hero (makers Cornerer, Crusher, Railer, Ambusher; users Pitfighter, Hemmer, Railguard); time passing (makers Mire, Drift; users Ambusher, Pinner). No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Cornerer | strike -> counts moves | maker | When the hero steps onto a corner tile, Cornerer hits him for 1. |
| Crusher | damage -> counts dies | maker | When the hero steps onto the middle tile, Crusher hits him for 1 for each monster touching it. |
| Railer | move -> fires when moves_onto | maker | When the hero steps onto an edge tile touching Railer, Railer hits him for its fists. |
| Ambusher | give_keyword -> fires when turn_start | maker and user | Each time passes while the hero stands on an edge tile touching Ambusher, it hits him for 1. |
| Mire | cant -> counts moves | maker | While Mire stands, stepping onto a corner tile makes time pass once more. |
| Drift | repeat -> counts moves of unit | maker | While Drift stands, a step from one outer tile to another makes time pass once more. |
| Pitfighter | summon -> fires when damaged | user | Gains 1 heart each time a monster hits the hero while he stands in the middle. |
| Hemmer | start_attack -> fires when damaged | user | Gains 1 fist each time a monster hits the hero while he stands in a corner. |
| Railguard | strike -> counts damaged of unit | user | While Railguard stands, 1 armor of the hero does not count for each hit he took on an edge tile since it came, up to 2. |
| Pinner | swap -> fires when turn_end | user | Each time passes while the hero stands in a corner, he loses 1 armor. |

Solo harm: Ambusher 41%, Railer 21%, Cornerer 17%, Pinner 8%, Crusher 3%, Railguard 1%, Pitfighter 1%, Hemmer 0%, Mire 0%, Drift 0%.
Strongest trios (harm, synergy): Cornerer+Crusher+Railguard 16%, 9%; Cornerer+Crusher+Hemmer 15%, 8%; Ambusher+Drift+Pinner 24%, 8%.
Strongest pairs (mean synergy): Cornerer+Crusher 8%, Ambusher+Drift 5%, Ambusher+Mire 5%, Ambusher+Pinner 4%.
Weakest pairs: Drift+Railer 0%, Mire+Railer 0%, Pitfighter+Railer 0%.
