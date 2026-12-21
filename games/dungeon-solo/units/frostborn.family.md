# Frostborn (family record)

Feeling: A few enormous problems you cannot ignore: each is costly to fight and the board starves your recovery, so you choose which one to pay for.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.119, synergy 0.029

Units: `tools/lab/families/frostborn.js`. Soup: `units/frostborn-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers. Family body: 6 hearts, 3 fists.

Fuses count steps (rule 18); no other unit uses time passing (rule 20).
Currencies: new monsters (makers Hail, Calving; users Icewall, Frostbite, Mammoth, Rimeward); hits on the hero (makers Tusk, Rime; users Avalanche, Shiver). Rime is the fuse. No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Hail | cant -> fires when played | maker | While Hail stands, a refill that would be gold is a Frostborn instead. |
| Calving | obliterate -> fires when damaged | maker | When the hero's blow lands on Calving, each potion or food touching it is wiped away and refilled. |
| Tusk | first_strike -> fires when strikes | maker | When the hero fights a monster with more hearts than his fists, that monster hits him once more. |
| Rime | play_card -> fires when turn_end | maker, fuse | Every 4 steps on the board, Rime hits the hero for its fists, and his armor does not count for that hit. |
| Avalanche | damage -> counts damaged | user | Stores 1 fist each time any monster hits the hero, up to 6; its own hit uses them all, and the store empties. |
| Shiver | give_keyword -> counts killed of unit | user | While Shiver stands, the hero has 1 fist less for every 3 hits he took since his last kill, up to 2 less, but at least 1. |
| Icewall | damage -> counts damaged of unit | user | Takes 1 less from a blow for every 2 monsters put onto the board since it was last hit, up to 3 less; a blow takes at least 1. |
| Frostbite | keyword_action -> counts dies of unit | user | Stores 1 each time a monster is put onto the board, up to 5; when it dies, the hero takes what it stored. |
| Mammoth | summon -> counts damaged of unit | user | For every 3 monsters put onto the board, Mammoth gains 1 fist and 1 heart. |
| Rimeward | create -> counts stat_changed of unit | user | Each monster touching Rimeward has 1 more fist for every monster put onto a tile touching Rimeward since the hero last hit one of them, up to 3. |

Solo harm: Rime 32%, Tusk 15%, Frostbite 14%, Icewall 8%, Mammoth 8%, Rimeward 6%, Avalanche 5%, Calving 2%, Hail 0%, Shiver 0%.
Strongest trios (harm, synergy): Hail+Rime+Shiver 21%, 10%; Hail+Calving+Rime 21%, 10%; Hail+Rime+Rimeward 22%, 9%.
Strongest pairs (mean synergy): Hail+Rime 9%, Rime+Shiver 7%, Calving+Rime 7%, Rime+Rimeward 6%.
Weakest pairs: Avalanche+Icewall 1%, Icewall+Tusk 1%, Icewall+Mammoth 1%.
