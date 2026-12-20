# Arcanists (family record)

Feeling: A trick you leave alive spreads: it is copied and repeated, so you race to kill the original before the echo builds, and every kill or new tile sets something off.
Owner yes:
Lab: trio harm 0.103, synergy 0.076

Units: `tools/lab/families/arcanists.js`. Soup: `units/arcanists-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios.

| Unit | Soup group | What it does | Interacts with |
|---|---|---|---|
| Caller | create -> fires when created | While Caller stands, every refill is an Arcanist other than Caller. | Herald, Mirror, Echo, Smudge, Archivist |
| Mirror | copy -> fires when created | The first monster put onto a tile touching Mirror gives Mirror its trick for good. | Doubler, Caller |
| Tome | draw -> counts drawn | Gains 1 fist each time a monster is put onto a tile touching it. | Caller, Smudge, Echo |
| Doubler | repeat -> fires when played | When the hero steps onto a monster touching Doubler, that monster hits him twice. | Tally, Echo |
| Tally | damage -> counts nexus_damaged | Gains 1 fist each time any monster hits the hero. | Doubler, Echo |
| Herald | create -> fires when created | Gains 1 heart each time a monster is put onto the board. | Caller, Smudge |
| Echo | copy -> fires when drawn | When a monster is put onto a tile touching Echo, Echo's fists become those of the strongest monster touching it, if that is more. | Caller, Tally, Rote |
| Archivist | keyword_action -> counts dies of unit | Takes 1 less from each hit for each Arcanist that died while it stood, but at least 1. | Caller |
| Smudge | obliterate -> fires when leaves_play | Each time passes, one potion, food, armor or cloak tile touching Smudge is wiped away and refilled. | Caller, Herald |
| Rote | play_card -> counts played | Gains 1 fist each time the hero steps onto a tile touching it. | Doubler, Echo |

Solo harm: Smudge 8%, Herald 8%, Doubler 7%, Archivist 4%, Rote 1%, Tome 0%, Caller 0%, Mirror 0%, Echo 0%, Tally 0%.
Strongest trios (harm, synergy): Caller+Mirror+Smudge 34%, 31%; Caller+Mirror+Doubler 33%, 31%; Caller+Echo+Smudge 32%, 30%.
Strongest pairs (mean synergy): Caller+Smudge 28%, Caller+Doubler 28%, Caller+Mirror 27%, Caller+Echo 26%.
