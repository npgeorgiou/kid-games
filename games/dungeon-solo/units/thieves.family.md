# Thieves (family record)

Feeling: You cannot trust your tools: copies appear, things you rely on go quiet, and what looks harmless turns out to be a copy of something else.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.076, synergy 0.012

Units: `tools/lab/families/thieves.js`. Soup: `units/thieves-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers.

Fuses count steps (rule 18); no other unit uses time passing (rule 20). Copying is left to Arcanists. Harm is below the 10% aim.
Currency: hits on the hero (makers Cutthroat, Fence, Backstab; users Hush, Gag, Jammer, Ringleader, Ghost, Informant, Snoop). No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Cutthroat | play_card -> fires when played | maker | When the hero steps onto a keg, fireball, lightning, knife or dynamite touching Cutthroat, it hits him for 1. |
| Fence | kill -> fires when played | maker | When the hero picks up gold or rests anywhere, Fence hits him for 1. |
| Backstab | give_keyword -> fires when activated | maker | When the hero steps away from a tile touching Backstab, it hits him for 1. |
| Hush | remove_keyword -> fires when played | user | Once a monster has hit the hero while Hush stands, his passive item is off until Hush dies. |
| Gag | give_ability -> fires when played | user | Once a monster has hit the hero while Gag stands, his active item is off until Gag dies. |
| Jammer | copy -> fires when activated | user | Once a monster has hit the hero while Jammer stands, a keg, fireball, lightning, knife or dynamite touching Jammer hurts him instead. |
| Ringleader | summon -> counts created of unit | user | Each time a monster hits the hero, each Thief touching him gains 1 fist. |
| Ghost | give_keyword -> fires when damaged | user | Once a monster has hit the hero while Ghost stands, Ghost takes no damage from kegs, fireballs, lightning, knives or dynamite. |
| Informant | create -> fires when activated | user | Once a monster has hit the hero while Informant stands, he has 1 fist less until Informant dies, but at least 1. |
| Snoop | obliterate -> fires when leaves_play | user | Once a monster has hit the hero while Snoop stands, potions and food heal him 2 less until Snoop dies. |

Solo harm: Backstab 25%, Fence 14%, Informant 13%, Cutthroat 5%, Jammer 3%, Ghost 2%, Snoop 2%, Hush 0%, Gag 0%, Ringleader 0%.
Strongest trios (harm, synergy): Fence+Ringleader+Informant 14%, 5%; Hush+Ringleader+Informant 9%, 4%; Fence+Jammer+Ringleader 10%, 4%.
Strongest pairs (mean synergy): Fence+Informant 3%, Informant+Ringleader 3%, Fence+Ringleader 3%, Hush+Informant 3%.
Weakest pairs: Backstab+Hush 0%, Backstab+Gag 0%, Backstab+Cutthroat -1%.
