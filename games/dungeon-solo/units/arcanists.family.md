# Arcanists (family record)

Feeling: A trick you leave alive spreads: it is copied and repeated, so you race to kill the original before the echo builds, and every kill or new tile sets something off.
Owner yes: yes, continue
Lab: trio harm 0.111, synergy 0.078

Units: `tools/lab/families/arcanists.js`. Soup: `units/arcanists-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers.

Fuses count steps (rule 18); no other unit uses time passing (rule 20).
Currencies: new monsters (makers Caller, Smudge; users Mirror, Tome, Herald, Echo); hits on the hero (makers Doubler, Proctor; users Tally, Archivist). No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Caller | create -> fires when created | maker: new monsters | While Caller stands, every refill is an Arcanist other than Caller. |
| Smudge | obliterate -> fires when leaves_play | maker: new monsters | When the hero kills a monster touching Smudge, one potion, food, armor or cloak tile touching Smudge is wiped away and refilled. |
| Mirror | copy -> fires when created | user: new monsters | Each monster put onto a tile touching Mirror gives Mirror its trick while that kind still touches Mirror, until the next one comes. |
| Tome | draw -> counts drawn | user: new monsters | Gains 1 fist each time a monster is put onto a tile touching it. |
| Herald | create -> fires when created | user: new monsters | Gains 1 heart each time a monster is put onto the board. |
| Echo | copy -> fires when drawn | user: new monsters | When a monster is put onto a tile touching Echo, Echo's fists become those of the strongest monster touching it, if that is more. |
| Doubler | repeat -> fires when played | maker: hits on the hero | A monster touching Doubler hits the hero twice when he fights it. |
| Proctor | create -> fires when created | maker: hits on the hero | Hits the hero for 1 each time a monster is put onto a tile touching Proctor. |
| Tally | damage -> counts nexus_damaged | user: hits on the hero | Gains 1 fist each time any monster hits the hero. |
| Archivist | damage -> counts nexus_damaged | user: hits on the hero | Takes 1 less from each blow for each time a monster hit the hero while it stood, up to 2 less; a blow takes at least 1. |

Solo harm: Proctor 14%, Herald 8%, Doubler 7%, Archivist 3%, Smudge 1%, Tome 0%, Caller 0%, Mirror 0%, Echo 0%, Tally 0%.
Strongest trios (harm, synergy): Caller+Smudge+Proctor 38%, 33%; Caller+Doubler+Proctor 39%, 32%; Caller+Mirror+Proctor 36%, 31%.
Strongest pairs (mean synergy): Caller+Proctor 30%, Caller+Smudge 29%, Caller+Doubler 28%, Caller+Mirror 27%.
Weakest pairs: Doubler+Echo 2%, Doubler+Tome 2%, Doubler+Tally 2%.
