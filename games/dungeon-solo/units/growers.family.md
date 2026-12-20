# Growers (family record)

Feeling: They are safe together and grow when left: you must split them apart or hit what stands alone, and you feel punished for waiting.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.200, synergy 0.101

Units: `tools/lab/families/growers.js`. Soup: `units/growers-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers. Family body: 4 hearts, 2 fists.

Currencies: Growers touching each other (makers Seeder, Spreader; users Rootwall, Canopy, Thornbush, Sapling); time passing (makers Overgrowth, Bloomtime; users Sapling, Ivy, Strangleweed). No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Seeder | stat_change -> counts created of unit | maker | While Seeder stands, every refill on a tile touching it is a Grower. |
| Spreader | copy_keywords -> fires when summoned | maker | While Spreader stands, a refill on a tile touching both the hero and Spreader is a Grower. |
| Overgrowth | kill -> fires when leaves_play | maker | When the hero steps away from a tile touching Overgrowth, time passes once more. |
| Bloomtime | give_keyword -> fires when summoned | maker | While Bloomtime stands, each Grower put onto the board makes time pass once more. |
| Rootwall | give_ability -> fires when given_keyword | user | Takes 1 less from each blow for each Grower touching it, up to 2 less; a blow takes at least 1. |
| Canopy | stat_set -> fires when summoned | user | Each monster touching Canopy has 1 more fist for each Grower touching Canopy. |
| Thornbush | grow -> fires when survives_damage | user | When the hero's blow lands on Thornbush, it hits him for 1 for each Grower touching it. |
| Sapling | stat_change -> counts summoned of unit | user | Every 2nd time passes, Sapling gains 1 heart for each Grower touching it. |
| Ivy | kill -> fires when turn_end | user | Has 1 more fist for every 2 times passed since the hero last stepped beside it, up to 3. |
| Strangleweed | revive -> counts stat_changed of unit | user | Every 3rd time passes, the hero takes 1 for each Grower on the board, up to 3. |

Solo harm: Strangleweed 48%, Canopy 18%, Sapling 11%, Thornbush 10%, Rootwall 10%, Ivy 3%, Seeder 0%, Overgrowth 0%, Spreader 0%, Bloomtime 0%.
Strongest trios (harm, synergy): Seeder+Spreader+Strangleweed 46%, 31%; Seeder+Bloomtime+Strangleweed 45%, 29%; Spreader+Bloomtime+Strangleweed 44%, 29%.
Strongest pairs (mean synergy): Seeder+Spreader 26%, Seeder+Strangleweed 22%, Spreader+Strangleweed 21%, Bloomtime+Seeder 18%.
Weakest pairs: Canopy+Ivy 3%, Canopy+Rootwall 2%, Canopy+Thornbush 1%.
