# Menders (family record)

Feeling: Chip damage is wasted: wounds close and tough ones hold on, so you must commit to one tile and finish it, and the dead may come back.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.138, synergy 0.022

Units: `tools/lab/families/menders.js`. Soup: `units/menders-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers. Family body: 5 hearts, 2 fists. Coming back is left to Rotborn.

Currencies: time passing (makers Vigil, Lull; users Stitcher, Leech, Grudge, Vine); Menders on the board (makers Matron, Shepherd; users Kin, Ward). No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Vigil | mana_gain -> counts moves | makes time | Each time the hero steps onto a tile touching Vigil, time passes once more. |
| Lull | damage -> counts damaged | makes time | When the hero's blow leaves a monster touching Lull alive, time passes once more. |
| Stitcher | heal -> fires when survives_damage | uses time | Each time passes, the most wounded monster touching Stitcher heals 1. |
| Leech | damage -> fires when turn_end | uses time | Each time passes while Leech is wounded and touches the hero, he takes 1 and Leech heals 1. |
| Grudge | damage -> fires when countdown_done | uses time | Every 3rd time passes, the hero takes 1 for each wounded monster touching Grudge. |
| Vine | draw -> fires when round_start | uses time | Every 2nd time passes, Vine gains 1 heart. |
| Matron | summon -> counts created of unit | makes Menders | While Matron stands, a refill that would be a potion or food is a Mender instead. |
| Shepherd | give_keyword -> fires when keyword_used | makes Menders | Each monster touching Shepherd survives its first deadly hit with 1 heart. |
| Kin | summon -> counts summoned of unit | uses Menders | Each time passes, Kin heals 1 for each Mender touching it. |
| Ward | give_ability -> counts given_keyword | uses Menders | A blow on a monster touching Ward takes 1 less for every 2 other Menders on the board, up to 2 less. |

Solo harm: Shepherd 23%, Leech 21%, Ward 21%, Vine 20%, Grudge 12%, Kin 10%, Stitcher 9%, Vigil 0%, Lull 0%, Matron 0%.
Strongest trios (harm, synergy): Vigil+Grudge+Matron 13%, 9%; Vigil+Vine+Matron 16%, 9%; Vigil+Lull+Matron 9%, 9%.
Strongest pairs (mean synergy): Matron+Vigil 8%, Matron+Grudge 7%, Matron+Lull 7%, Matron+Stitcher 7%.
Currency pairs (mean synergy): Vigil+Vine 3%, Vigil+Grudge 3%, Vigil+Stitcher 2%, Lull+Vine 2%, Matron+Kin 6%, Matron+Ward 6%, Shepherd+Kin 0%, Shepherd+Ward 0%.
