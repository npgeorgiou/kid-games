# Menders (family record)

Feeling: Chip damage is wasted: wounds close and tough ones hold on, so you must commit to one tile and finish it, and the dead may come back.
Owner yes:
Lab: trio harm 0.202, synergy 0.044

Units: `tools/lab/families/menders.js`. Soup: `units/menders-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios.

| Unit | Soup group | What it does | Interacts with |
|---|---|---|---|
| Salve | heal -> fires when survives_damage | When the hero hits a monster touching Salve and it survives, it heals 2 at once. | Bloom, Shepherd |
| Shepherd | give_keyword -> fires when keyword_used | Each monster touching Shepherd survives its first deadly hit with 1 heart. | Grudge, Leech |
| Kin | mana_gain -> fires when resource_gained | Each time the hero gains hearts, every Mender heals 1. | Bloom, Shepherd |
| Matron | summon -> counts dies of unit | While Matron stands, the refill after a Mender dies is a Mender. | Gravekeeper, Mourner |
| Stitcher | mana_gain -> counts moves | Each time the hero steps, the most wounded monster touching Stitcher heals 1. | Bloom, Shepherd |
| Bloom | heal -> fires when healed | Gains 1 fist each time a monster touching it is healed. | Salve, Stitcher, Leech |
| Gravekeeper | revive -> fires when turn_end | Every 4th time the hero moves, the last Mender killed comes back onto the tile he just left. | Mourner, Matron |
| Leech | damage -> fires when turn_end | Each time passes while Leech touches the hero, he takes 1 and Leech heals 1. | Bloom |
| Grudge | damage -> fires when countdown_done | Every 3rd time passes, the hero takes 1 for each wounded monster touching Grudge. | Shepherd |
| Mourner | give_keyword -> counts dies of unit | For each other Mender that dies while Mourner stands, Mourner survives one more deadly hit with 1 heart. | Gravekeeper |

Solo harm: Leech 42%, Shepherd 23%, Matron 23%, Gravekeeper 22%, Mourner 21%, Grudge 12%, Stitcher 10%, Salve 3%, Kin 3%, Bloom 0%.
Strongest trios (harm, synergy): Bloom+Matron+Stitcher 20%, 9%; Bloom+Gravekeeper+Matron 24%, 9%; Bloom+Matron+Grudge 20%, 9%.
Strongest pairs (mean synergy): Bloom+Matron 8%, Matron+Stitcher 8%, Matron+Grudge 8%, Salve+Matron 8%.
