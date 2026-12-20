# Frostborn (family record)

Feeling: A few enormous problems you cannot ignore: each is costly to fight and the board starves your recovery, so you choose which one to pay for.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.147, synergy 0.004

Units: `tools/lab/families/frostborn.js`. Soup: `units/frostborn-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers. Family body: 6 hearts, 3 fists.

The makers add little to the users (pairs 0 to 4%).
Currency: time passing (makers Blizzard, Hail; users Avalanche, Icewall, Rime, Frostbite, Shiver, Mammoth, Rimeward, Floe). No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Blizzard | mana_gain -> fires when resource_gained | maker | While Blizzard stands, each time the hero gains hearts, time passes once more. |
| Hail | cant -> fires when played | maker | While Hail stands, stepping onto gold or a rest tile makes time pass once more. |
| Avalanche | play_card -> fires when turn_end | user | Stores 1 fist each time passes, up to 6; its hit uses them all, and the store empties. |
| Icewall | damage -> counts damaged | user | Takes 1 less from each blow for every 2 times passed since it was last hit, up to 3; a blow takes at least 1. |
| Rime | first_strike -> fires when strikes | user | Every 4th time passes, the hero's armor does not count until time passes again. |
| Frostbite | keyword_action -> counts dies of unit | user | Stores 1 each time passes, up to 5; when it dies, the hero takes what it stored. |
| Shiver | give_keyword -> counts killed of unit | user | While Shiver stands, the hero has 1 fist less for every 3 times passed since his last kill, up to 2, but at least 1. |
| Mammoth | summon -> counts damaged of unit | user | Every 3rd time passes, Mammoth gains 1 fist and 1 heart. |
| Rimeward | create -> counts stat_changed of unit | user | Each monster touching Rimeward has 1 more fist for every 2 times passed since the hero last hit one of them, up to 3. |
| Floe | excess_damage -> counts damaged of unit | user | Every 2nd time passes while the hero stands in Floe's row or column, Floe gains 1 fist. |

Solo harm: Floe 26%, Frostbite 26%, Shiver 20%, Mammoth 18%, Avalanche 15%, Rime 15%, Icewall 15%, Rimeward 9%, Blizzard 0%, Hail 0%.
Strongest trios (harm, synergy): Hail+Shiver+Mammoth 19%, 6%; Blizzard+Shiver+Mammoth 19%, 6%; Blizzard+Hail+Shiver 12%, 6%.
Strongest pairs (mean synergy): Hail+Shiver 4%, Blizzard+Shiver 4%, Mammoth+Shiver 3%, Rimeward+Shiver 3%.
Weakest pairs: Floe+Icewall -3%, Floe+Rimeward -3%, Floe+Rime -3%.
