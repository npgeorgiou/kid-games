# Arcanists (family record)

Feeling: A trick you leave alive spreads: it is copied and repeated, so you race to kill the original before the echo builds, and every kill or new tile sets something off.
Owner yes: yes, continue
Lab: trio harm 0.122, synergy 0.082

Units: `tools/lab/families/arcanists.js`. Soup: `units/arcanists-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers.

Currencies: new monsters (makers Caller, Smudge; users Mirror, Tome, Herald, Echo); hits on the hero (makers Doubler, Proctor; users Tally, Archivist). No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Caller | create -> fires when created | makes new monsters | While Caller stands, every refill is an Arcanist other than Caller. |
| Smudge | obliterate -> fires when leaves_play | makes new monsters | Each time passes, one potion, food, armor or cloak tile touching Smudge is wiped away and refilled. |
| Mirror | copy -> fires when created | uses new monsters | Each monster put onto a tile touching Mirror gives Mirror its trick while that kind still touches Mirror, until the next one comes. |
| Tome | draw -> counts drawn | uses new monsters | Gains 1 fist each time a monster is put onto a tile touching it. |
| Herald | create -> fires when created | uses new monsters | Gains 1 heart each time a monster is put onto the board. |
| Echo | copy -> fires when drawn | uses new monsters | When a monster is put onto a tile touching Echo, Echo's fists become those of the strongest monster touching it, if that is more. |
| Doubler | repeat -> fires when played | makes hits | A monster touching Doubler hits the hero twice when he fights it. |
| Proctor | create -> fires when created | makes hits | Hits the hero for 1 each time a monster is put onto a tile touching Proctor. |
| Tally | damage -> counts nexus_damaged | uses hits | Gains 1 fist each time any monster hits the hero. |
| Archivist | damage -> counts nexus_damaged | uses hits | Takes 1 less from each blow for each time a monster hit the hero while it stood, up to 2 less; a blow takes at least 1. |

Solo harm: Proctor 14%, Smudge 8%, Herald 8%, Doubler 7%, Archivist 3%, Tome 0%, Caller 0%, Mirror 0%, Echo 0%, Tally 0%.
Strongest trios (harm, synergy): Caller+Smudge+Proctor 43%, 35%; Caller+Doubler+Proctor 39%, 32%; Caller+Mirror+Proctor 36%, 31%.
Strongest pairs (mean synergy): Caller+Smudge 31%, Caller+Proctor 30%, Caller+Doubler 29%, Caller+Mirror 28%.
Currency pairs (mean synergy): Proctor+Archivist 4%, Proctor+Tally 3%, Smudge+Herald 4%, Smudge+Tome 4%, Doubler+Archivist 3%, Doubler+Tally 2%.
