# Menders (family record)

Feeling: Chip damage is wasted: wounds close and tough ones hold on, so you must commit to one tile and finish it, and the dead may come back.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.110, synergy 0.023

Units: `tools/lab/families/menders.js`. Soup: `units/menders-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers. Family body: 5 hearts, 2 fists.

Fuses count steps (rule 18); no other unit uses time passing (rule 20). Coming back is left to Rotborn.
Currencies: hits on the hero (makers Lancet, Poultice; users Stitcher, Leech); Menders on the board (makers Matron, Shepherd; users Kin, Abbess, Ward). Cocoon is the fuse. No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Lancet | damage -> fires when survives_damage | maker: hits on the hero | When the hero's blow leaves a monster touching Lancet alive, Lancet hits him for 1. |
| Poultice | heal -> fires when healed | maker: hits on the hero | When a monster touching Poultice heals, Poultice hits the hero for 1. |
| Stitcher | heal -> fires when survives_damage | user: hits on the hero | Each time any monster hits the hero, the most wounded monster touching Stitcher heals 1. |
| Leech | damage -> counts nexus_damaged | user: hits on the hero | Leech heals as many hearts as the hero loses to monsters touching it. |
| Cocoon | revive -> fires when countdown_done | fuse | After 4 steps on the board, each Mender heals fully, once. |
| Matron | summon -> counts created of unit | maker: Menders on the board | While Matron stands, a refill that would be a potion or food is a Mender instead. |
| Shepherd | give_keyword -> fires when keyword_used | maker: Menders on the board | Each monster touching Shepherd survives its first deadly hit with 1 heart. |
| Kin | summon -> counts dies of unit | user: Menders on the board | When another Mender dies, Kin heals 1 for each Mender still on the board. |
| Abbess | create -> fires when created | user: Menders on the board | When a Mender is put onto the board, each Mender heals 1. |
| Ward | give_ability -> counts given_keyword | user: Menders on the board | A blow on a monster touching Ward takes 1 less for every 2 other Menders on the board, up to 2 less. |

Solo harm: Shepherd 23%, Ward 21%, Abbess 12%, Cocoon 11%, Kin 8%, Leech 8%, Stitcher 3%, Lancet 2%, Poultice 0%, Matron 0%.
Strongest trios (harm, synergy): Poultice+Matron+Abbess 17%, 13%; Poultice+Stitcher+Matron 11%, 10%; Poultice+Cocoon+Matron 13%, 9%.
Strongest pairs (mean synergy): Matron+Poultice 8%, Abbess+Matron 8%, Abbess+Poultice 7%, Cocoon+Matron 7%.
Weakest pairs: Kin+Leech 0%, Lancet+Leech 0%, Leech+Shepherd -1%.
