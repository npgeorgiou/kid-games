# Bastion (family record)

Feeling: Fighting head-on costs you: they hold armor and hits back, and some tile must be dealt with first, so you plan what to hit and what to leave.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.174, synergy 0.018

Units: `tools/lab/families/bastion.js`. Soup: `units/bastion-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers. Family body: 5 hearts, 2 fists.

Currency: hits on the hero (makers Spiker, Retort, Crossguard, Sallyport, Ballista; users Mason, Rampart, Spite, Grind, Embrasure, Ballista). No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Spiker | give_keyword -> fires when strikes_nexus | makes hits | When the hero's blow lands on a monster touching Spiker, Spiker hits him for 1. |
| Retort | negate_damage -> fires when survives_damage | makes hits | When the hero's blow leaves Retort alive, it hits him once more. |
| Crossguard | move -> fires when activated | makes hits | When the hero steps onto a tile touching Crossguard that is not a monster, Crossguard hits him for 1. |
| Sallyport | kill -> fires when leaves_play | makes hits | When the hero kills a monster touching Sallyport, Sallyport hits him for its fists. |
| Mason | stat_change -> counts healed of unit | uses hits | Each time any monster hits the hero, each monster touching Mason gains 1 armor, up to 2. |
| Rampart | summon -> fires when damaged | uses hits | Gains 1 heart each time any monster hits the hero. |
| Spite | kill -> fires when countdown_done | uses hits | When Spite dies, the hero takes 1 for each time a monster hit him while it stood, up to 3. |
| Grind | stat_set -> counts damaged of unit | uses hits | While Grind stands, each hit on the hero takes 1 more armor. |
| Ballista | move -> fires when damaged | uses and makes hits | Each time another monster hits the hero while he stands in Ballista's row or column, Ballista hits him for 1. |
| Embrasure | stat_change -> counts created of unit | uses hits | While Embrasure stands, armor tiles give 1 less for every 2 hits on the hero since it came. |

Solo harm: Spite 32%, Sallyport 27%, Crossguard 25%, Rampart 22%, Grind 17%, Spiker 11%, Embrasure 8%, Mason 7%, Retort 7%, Ballista 0%.
Strongest trios (harm, synergy): Crossguard+Grind+Ballista 24%, 10%; Crossguard+Mason+Ballista 20%, 10%; Crossguard+Ballista+Embrasure 19%, 8%.
Strongest pairs (mean synergy): Ballista+Crossguard 7%, Ballista+Grind 6%, Ballista+Spiker 5%, Ballista+Mason 5%.
Weakest pairs: Retort+Sallyport -3%, Retort+Embrasure -1%, Sallyport+Spite -1%.
