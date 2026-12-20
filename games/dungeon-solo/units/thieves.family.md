# Thieves (family record)

Feeling: You cannot trust your tools: copies appear, things you rely on go quiet, and what looks harmless turns out to be a copy of something else.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.071, synergy 0.011

Units: `tools/lab/families/thieves.js`. Soup: `units/thieves-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers.

Copying is left to Arcanists. Harm is below the 10% aim.
Currency: hits on the hero (makers Cutthroat, Fence, Backstab; users Hush, Gag, Jammer, Ringleader, Ghost, Informant, Snoop). No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Cutthroat | play_card -> fires when played | maker | When the hero steps onto a keg, fireball, lightning, knife or dynamite touching Cutthroat, it hits him for 1. |
| Fence | kill -> fires when played | maker | When the hero picks up gold or rests anywhere, Fence hits him for 1. |
| Backstab | give_keyword -> fires when activated | maker | When the hero steps away from a tile touching Backstab, it hits him for 1. |
| Hush | remove_keyword -> fires when played | user | Each time a monster hits the hero, his passive item is off until time passes 4 times. |
| Gag | give_ability -> fires when played | user | Each time a monster hits the hero, his active item is off until time passes 4 times. |
| Jammer | copy -> fires when activated | user | After each hit on the hero, until time passes 4 times, a keg, fireball, lightning, knife or dynamite touching Jammer hurts him instead. |
| Ringleader | summon -> counts created of unit | user | Each time a monster hits the hero, each Thief touching him gains 1 fist. |
| Ghost | give_keyword -> fires when damaged | user | After each hit on the hero, Ghost takes no damage until time passes 3 times. |
| Informant | create -> fires when activated | user | After each hit on the hero, he has 1 fist less until time passes 4 times, but at least 1. |
| Snoop | obliterate -> fires when leaves_play | user | After each hit on the hero, until time passes 4 times, potions and food heal him 2 less. |

Solo harm: Backstab 25%, Fence 14%, Informant 9%, Cutthroat 5%, Ghost 3%, Jammer 2%, Snoop 1%, Gag 1%, Hush 0%, Ringleader 0%.
Strongest trios (harm, synergy): Fence+Hush+Informant 14%, 6%; Fence+Ringleader+Informant 13%, 5%; Fence+Informant+Snoop 13%, 5%.
Strongest pairs (mean synergy): Fence+Informant 4%, Fence+Ringleader 3%, Informant+Ringleader 3%, Hush+Informant 3%.
Weakest pairs: Backstab+Jammer 0%, Backstab+Ghost 0%, Backstab+Cutthroat -1%.
