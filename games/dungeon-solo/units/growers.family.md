# Growers (family record)

Feeling: They are safe together and grow when left: you must split them apart or hit what stands alone, and you feel punished for waiting.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.224, synergy 0.070

Units: `tools/lab/families/growers.js`. Soup: `units/growers-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers. Family body: 4 hearts, 2 fists.

Fuses count steps (rule 18); no other unit uses time passing (rule 20).
Currencies: Growers on the board and touching (makers Seeder, Spreader; users Rootwall, Canopy, Thornbush, Ivy, Snarlroot); new monsters (makers Seeder, Spreader; users Overgrowth, Strangleweed). Bloomtime is the fuse. No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Seeder | stat_change -> counts created of unit | maker | While Seeder stands, every refill on a tile touching it is a Grower. |
| Spreader | copy_keywords -> fires when summoned | maker | While Spreader stands, a refill on a tile touching both the hero and Spreader is a Grower. |
| Overgrowth | grow -> fires when summoned | user | When a Grower is put onto the board, each Grower touching it gains 1 heart. |
| Bloomtime | give_keyword -> fires when summoned | fuse | Every 4 steps on the board, each Grower touching Bloomtime gains 1 fist. |
| Rootwall | give_ability -> fires when given_keyword | user | Takes 1 less from each blow for each Grower touching it, up to 2 less; a blow takes at least 1. |
| Canopy | stat_set -> fires when summoned | user | Each monster touching Canopy has 1 more fist for each Grower touching Canopy. |
| Thornbush | grow -> fires when survives_damage | user | When the hero's blow lands on Thornbush, it hits him for 1 for each Grower touching it. |
| Ivy | kill -> fires when turn_end | user | Has 1 more fist for each other Grower on the board, up to 3. |
| Strangleweed | create -> fires when created | user | While Strangleweed stands, a Grower put onto a tile touching the hero hits him for 1. |
| Snarlroot | kill -> fires when leaves_play | user | While Snarlroot stands, when the hero kills a Grower, each Grower touching it hits him for 1. |

Solo harm: Strangleweed 38%, Ivy 33%, Snarlroot 31%, Canopy 18%, Thornbush 10%, Rootwall 10%, Overgrowth 10%, Bloomtime 5%, Seeder 0%, Spreader 0%.
Strongest trios (harm, synergy): Seeder+Spreader+Snarlroot 41%, 31%; Seeder+Spreader+Strangleweed 42%, 30%; Seeder+Spreader+Canopy 34%, 28%.
Strongest pairs (mean synergy): Seeder+Spreader 26%, Seeder+Strangleweed 18%, Seeder+Snarlroot 18%, Spreader+Strangleweed 17%.
Weakest pairs: Ivy+Snarlroot -2%, Ivy+Overgrowth -3%, Canopy+Ivy -4%.
