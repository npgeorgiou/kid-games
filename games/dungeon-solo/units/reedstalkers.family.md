# Reedstalkers (family record)

Feeling: A slow bleed: every step you take while they stand costs you something, so you are always in a hurry to clear them.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.140, synergy 0.012

Units: `tools/lab/families/reedstalkers.js`. Soup: `units/reedstalkers-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers.

Fuses count steps (rule 18); no other unit uses time passing (rule 20).
Currency: hits on the hero (makers Spearreed, Hunter, Thicket, Sapper; users Hamstring, Venom, Wither, Fog, Strangler, Wade). Thicket is the fuse. No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Spearreed | move -> fires when activated | maker | When the hero has no armor and steps onto a tile touching Spearreed, it hits him for 1. |
| Hunter | first_strike -> fires when strikes | maker | When the hero, with no armor, fights a monster touching Hunter, Hunter hits him for its fists too. |
| Thicket | draw -> fires when drawn | maker, fuse | Every 4 steps on the board, Thicket hits the hero for 2, wherever he is. |
| Sapper | damage -> counts damaged of unit | maker | When the hero kills a monster while he has no armor, Sapper hits him for 1. |
| Hamstring | give_keyword -> fires when turn_end | user | While Hamstring stands, the hero has 1 fist less for every 2 hits he took since it came, up to 2 less, but at least 1. |
| Venom | increase_effect -> fires when played | user | While Venom stands, each hit on the hero while he has no armor takes 1 heart more. |
| Wither | discard -> fires when discarded | user | While Wither stands, potions and food heal 1 less for each hit on the hero since it came. |
| Fog | remove_keyword -> fires when played | user | While Fog stands, 1 armor of the hero does not count for every 2 hits he took since it came, up to 3. |
| Strangler | move -> fires when attacks | user | Gains 1 fist each time a monster touching Strangler hits the hero. |
| Wade | excess_damage -> counts damaged of unit | user | Each time a monster hits the hero, the monster touching him with the fewest hearts gains 1 heart. |

Solo harm: Wade 54%, Thicket 32%, Sapper 10%, Hamstring 10%, Venom 9%, Spearreed 9%, Wither 2%, Fog 1%, Hunter 0%, Strangler 0%.
Strongest trios (harm, synergy): Thicket+Hamstring+Wade 42%, 10%; Thicket+Hamstring+Venom 26%, 9%; Thicket+Venom+Wade 39%, 7%.
Strongest pairs (mean synergy): Hamstring+Thicket 5%, Hamstring+Wade 5%, Thicket+Wade 5%, Thicket+Venom 5%.
Weakest pairs: Fog+Spearreed -1%, Fog+Hunter -1%, Hunter+Thicket -1%.
