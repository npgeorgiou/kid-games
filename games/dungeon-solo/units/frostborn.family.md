# Frostborn (family record)

Feeling: A few enormous problems you cannot ignore: each is costly to fight and the board starves your recovery, so you choose which one to pay for.
Owner yes:
Lab: trio harm 0.209, synergy 0.055

Units: `tools/lab/families/frostborn.js`. Soup: `units/frostborn-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios.

| Unit | Soup group | What it does | Interacts with |
|---|---|---|---|
| Glacier | mana_gain -> fires when resource_gained | While Glacier stands, potion and food tiles heal 1 less. | Frostbite, Hailstorm |
| Avalanche | play_card -> fires when turn_end | Gains 1 fist each time passes; after it hits the hero, its fists go back to its start. | Hailstorm, Hoarfrost |
| Hoarfrost | give_keyword -> fires when strikes_nexus | When Hoarfrost hits the hero, his armor stops nothing until time has passed twice. | Avalanche, Colossus, Frostmaw |
| Mammoth | damage -> counts damaged of unit | Its fists are its hearts. | Permafrost |
| Snowdrift | create -> counts stat_changed of unit | While Snowdrift stands, a refill that would be a potion or food tile is a Frostborn. | Hailstorm, Colossus |
| Colossus | cant -> fires when round_end | Hits twice as hard, but after it hits the hero it has no fists until time has passed twice. | Hailstorm, Frostmaw |
| Permafrost | damage -> fires when targeted | Monsters touching Permafrost take 1 less from each fist hit, but at least 1. | Colossus, Mammoth |
| Frostbite | mana_gain -> fires when activated | When the hero uses his active item, he heals nothing until time has passed 5 times. | Glacier, Hailstorm |
| Hailstorm | damage -> counts damaged | Each time passes while the hero has no armor, he takes 1. | Colossus, Avalanche |
| Frostmaw | excess_damage -> counts damaged | When Frostmaw's hit gets past the hero's armor to his hearts, he loses 1 more heart. | Hoarfrost |

Solo harm: Mammoth 40%, Avalanche 38%, Hailstorm 26%, Snowdrift 11%, Colossus 11%, Glacier 8%, Permafrost 6%, Frostmaw 5%, Hoarfrost 5%, Frostbite 3%.
Strongest trios (harm, synergy): Colossus+Avalanche+Mammoth 50%, 20%; Mammoth+Hailstorm+Snowdrift 45%, 19%; Mammoth+Hailstorm+Frostmaw 43%, 19%.
Strongest pairs (mean synergy): Colossus+Mammoth 17%, Mammoth+Hailstorm 17%, Mammoth+Snowdrift 16%, Mammoth+Frostmaw 14%.
