# Rotborn and Devourers (family record)

Feeling: Every kill has a price: death feeds the others and the dead return where you just stood, so you choose which kills you can afford and in what order.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.144, synergy 0.015

Units: `tools/lab/families/rotborn.js`. Soup: `units/rotborn-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers. Family body: 4 hearts, 2 fists.

A death by another monster counts as a kill toward the boss, so no unit here kills; the makers bring the dead round again instead.
Currency: deaths (makers Broodpit, Gravecaller; users Sexton, Ghoul, Bloat, Wail, Carrion, Pyre, Glutton, Mourner). No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Broodpit | summon -> fires when turn_start | maker | When the hero kills a monster touching Broodpit, the tile he leaves is refilled with one of the same kind. |
| Sexton | kill -> fires when activated | user | When a monster touching Sexton dies, Sexton hits the hero for 2. |
| Gravecaller | revive -> fires when turn_end | maker | When the hero kills a Rotborn monster that has not come back before, it comes back onto the tile he just left. |
| Ghoul | kill -> counts dies | user | Gains 1 fist each time any monster dies. |
| Bloat | give_keyword -> counts dies of unit | user | Gains 2 hearts each time a monster touching it dies. |
| Wail | kill -> fires when turn_end | user | Each time a monster dies, the hero takes 1. |
| Carrion | stat_change -> counts created of unit | user | When a monster touching Carrion dies, Carrion gains its fists. |
| Pyre | summon -> fires when stat_changed | user | When Pyre dies, each monster touching it gains 2 fists. |
| Glutton | mana_gain -> fires when resource_gained | user | Each time a monster dies, Glutton heals fully. |
| Mourner | sacrifice -> counts moves | user | While Mourner stands, the hero has 1 armor less for each 2 monsters that died since it came, up to 3. |

Solo harm: Wail 40%, Sexton 27%, Broodpit 22%, Gravecaller 13%, Glutton 7%, Mourner 6%, Bloat 6%, Ghoul 4%, Carrion 2%, Pyre 2%.
Strongest trios (harm, synergy): Gravecaller+Carrion+Pyre 12%, 6%; Gravecaller+Bloat+Carrion 13%, 6%; Gravecaller+Glutton+Mourner 14%, 6%.
Strongest pairs (mean synergy): Carrion+Gravecaller 5%, Gravecaller+Pyre 5%, Gravecaller+Mourner 5%, Glutton+Gravecaller 5%.
Weakest pairs: Sexton+Wail 0%, Ghoul+Sexton -1%, Ghoul+Wail -1%.
