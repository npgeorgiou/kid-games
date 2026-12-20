# Growers (family record)

Feeling: They are safe together and grow when left: you must split them apart or hit what stands alone, and you feel punished for waiting.
Owner yes:
Lab: trio harm 0.030, synergy 0.002

Units: `tools/lab/families/growers.js`. Soup: `units/growers-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios.

| Unit | Soup group | What it does | Interacts with |
|---|---|---|---|
| Moss | stat_change -> counts moves of anything | Takes 1 less from each hit for each monster touching it, but at least 1. | Spreader |
| Sapling | grow -> fires when survives_damage | Takes nothing from fists while two or more monsters touch it. | Spreader |
| Spreader | copy_keywords -> fires when summoned | While Spreader stands, a refill on a tile touching two or more Growers is a Vine or a Moss. | Moss, Sapling, Strangler |
| Shoot | stat_set -> fires when summoned | When Shoot is put onto the board, its hearts become those of the toughest Grower touching it, if that is more. | Vine, Sprout |
| Sprout | stat_set -> counts given_keyword | After 6 steps on the board, Sprout gains 4 hearts and 2 fists, once. | Graft, Shoot |
| Vine | stat_change -> counts summoned of unit | Every 2nd time passes while a Grower touches Vine, Vine gains 1 heart. | Graft, Shoot |
| Strangler | stat_set -> fires when round_end | Every 2nd time passes, the hero takes 1 if Strangler and another Grower both touch him. | Spreader |
| Rootwall | give_ability -> fires when keyword_used | Vine, Sprout and Graft touching Rootwall take only 1 from each fist hit while Rootwall has all its hearts. | Vine, Graft |
| Briar | kill -> fires when leaves_play | When the hero kills a Grower touching Briar, he takes 1 for each Grower still touching the dead one's tile. | Spreader |
| Graft | copy -> fires when stat_changed | When a Grower touching Graft gains hearts, Graft gains the same. | Vine, Sprout |

Solo harm: Briar 12%, Moss 9%, Vine 5%, Sprout 2%, Strangler 1%, Spreader 0%, Shoot 0%, Rootwall 0%, Graft 0%, Sapling 0%.
Strongest trios (harm, synergy): Vine+Spreader+Graft 8%, 7%; Vine+Spreader+Rootwall 8%, 6%; Vine+Spreader+Shoot 7%, 6%.
Strongest pairs (mean synergy): Vine+Spreader 5%, Moss+Spreader 2%, Vine+Graft 2%, Vine+Rootwall 1%.
