# Reedstalkers (family record)

Feeling: A slow bleed: every step you take while they stand costs you something, so you are always in a hurry to clear them.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.121, synergy 0.026

Units: `tools/lab/families/reedstalkers.js`. Soup: `units/reedstalkers-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers.

Currency: time passing (makers Thicket, Stalk; users Sapper, Bleeder, Strangler, Wither, Venom, Hunter, Fog, Wade). No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Thicket | draw -> fires when drawn | maker | While Thicket stands, a monster put onto a tile touching the hero makes time pass once more. |
| Stalk | move -> fires when activated | maker | While Stalk stands, stepping onto a tile that touches no monster makes time pass once more. |
| Sapper | damage -> counts damaged of unit | user | Every 2nd time passes, the hero takes 1. |
| Bleeder | give_keyword -> fires when turn_end | user | Each time passes while Bleeder touches the hero, he loses 1 armor. |
| Strangler | move -> fires when attacks | user | Each time passes while Strangler touches the hero, it gains 1 fist. |
| Wither | discard -> fires when discarded | user | While Wither stands, potions and food heal 1 less for every 3 times passed since it came. |
| Venom | increase_effect -> fires when played | user | Each time passes while the hero has no armor, he takes 1. |
| Hunter | first_strike -> fires when strikes | user | Each time passes while the hero has no armor, Hunter gains 1 fist. |
| Fog | remove_keyword -> fires when played | user | While Fog stands, 1 armor of the hero does not count for every 3 times passed since it came, up to 3. |
| Wade | excess_damage -> counts damaged of unit | user | Every 3rd time passes, the monster touching the hero with the fewest hearts gains 1 heart. |

Solo harm: Sapper 33%, Venom 24%, Bleeder 10%, Strangler 10%, Wade 6%, Thicket 4%, Hunter 4%, Fog 2%, Wither 1%, Stalk 0%.
Strongest trios (harm, synergy): Thicket+Bleeder+Venom 28%, 15%; Stalk+Bleeder+Venom 22%, 11%; Thicket+Sapper+Wade 25%, 10%.
Strongest pairs (mean synergy): Bleeder+Venom 10%, Thicket+Venom 8%, Sapper+Thicket 8%, Bleeder+Thicket 6%.
Weakest pairs: Hunter+Wither 0%, Hunter+Stalk 0%, Hunter+Strangler -1%.
