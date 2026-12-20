# Rotborn (family record)

Feeling: Every kill has a price: death feeds the others and the dead return where you just stood, so you choose which kills you can afford and in what order.
Owner yes:
Lab: trio harm 0.050, synergy 0.002

Units: `tools/lab/families/rotborn.js`. Soup: `units/rotborn-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios.

| Unit | Soup group | What it does | Interacts with |
|---|---|---|---|
| Ghoul | kill -> counts dies | Gains 1 fist each time any monster dies while it stands. | Stoker, Riser |
| Stoker | sacrifice -> counts dies of unit | Each time passes, Stoker kills a monster touching it that has 1 heart, and gains 2 fists. | Ghoul, Feaster, Tollman |
| Gorger | give_keyword -> counts dies of unit | When a Rotborn dies, each monster touching it gains 1 fist. | Riser, Stoker |
| Husk | give_keyword -> counts dies of unit | Takes only 1 from each of the hero's fist hits until a monster touching it has died. | Stoker, Sacrificer |
| Tollman | kill -> fires when turn_end | Each time a monster touching Tollman dies, the hero takes 1. | Riser, Stoker |
| Riser | revive -> fires when turn_end | When the hero kills another Rotborn, it comes back once, with full hearts, onto the tile he just left. | Ghoul, Tollman |
| Bloater | kill -> fires when activated | When Bloater dies, the hero takes 1 for each monster touching it. | Ghoul, Feaster |
| Sacrificer | sacrifice -> counts moves | Every 4th time passes, Sacrificer kills the monster touching it with the fewest hearts, and the hero takes that monster's fists. | Ghoul, Gorger |
| Feaster | stat_change -> counts created of unit | When a monster touching Feaster dies, Feaster gains as many hearts as that monster had at most. | Stoker, Sacrificer |
| Ossuary | stat_change -> counts moves of anything | Has 1 more heart for every 2 monsters killed this level. | Stoker, Riser |

Solo harm: Husk 14%, Bloater 9%, Tollman 9%, Ossuary 8%, Feaster 5%, Sacrificer 4%, Stoker 0%, Gorger 0%, Riser 0%, Ghoul -1%.
Strongest trios (harm, synergy): Riser+Sacrificer+Tollman 13%, 8%; Riser+Gorger+Tollman 11%, 8%; Riser+Gorger+Feaster 9%, 7%.
Strongest pairs (mean synergy): Riser+Gorger 6%, Riser+Tollman 6%, Riser+Sacrificer 5%, Riser+Bloater 5%.
