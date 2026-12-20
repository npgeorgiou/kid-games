# Thieves (family record)

Feeling: You cannot trust your tools: copies appear, things you rely on go quiet, and what looks harmless turns out to be a copy of something else.
Owner yes:
Lab: trio harm 0.018, synergy 0.004

Units: `tools/lab/families/thieves.js`. Soup: `units/thieves-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios.

| Unit | Soup group | What it does | Interacts with |
|---|---|---|---|
| Hush | give_keyword -> fires when activated | When the hero uses his active item, his passive item goes off for 6 steps. | Ringleader |
| Mimic | copy -> fires when activated | While the hero's passive item is off, its fists are the hero's fists. | Ringleader, Informer |
| Lurker | kill -> fires when leaves_play | When a monster touching Lurker is killed, Lurker hits the hero for 1. | Fence, Ringleader |
| Shadow | create -> fires when countdown_done | After 5 steps on the board, Shadow takes the fists and the trick of the strongest monster touching it. | Ringleader, Lurker |
| Ringleader | give_ability -> fires when played | While the hero's passive item is off, or his active item is off or used, Mimic, Lurker and Jammer touching Ringleader hit 3 harder. | Lurker, Mimic |
| Gag | play_card -> fires when played | Each time the hero steps onto a potion, food, armor or cloak tile, his active item goes off for 3 steps. | Ringleader, Jammer |
| Fence | summon -> counts created of card | While Fence stands, every 4th refill is a Ringleader or a Lurker. | Ringleader, Lurker |
| Jammer | copy -> counts created of unit | While the hero's active item is off or used, a fireball, knife, lightning, keg or dynamite tile touching Jammer hurts him for 1 instead of hitting the monsters. | Mimic, Lurker |
| Saboteur | kill -> fires when played | When the hero steps onto a gold tile touching Saboteur, his passive item goes off for 3 steps. | Ringleader |
| Informer | play_card -> counts moves | While the hero touches Informer, his passive item is off. | Ringleader, Mimic |

Solo harm: Lurker 9%, Jammer 5%, Gag 0%, Informer 0%, Hush 0%, Saboteur 0%, Mimic 0%, Shadow 0%, Ringleader 0%, Fence 0%.
Strongest trios (harm, synergy): Fence+Lurker+Shadow 12%, 9%; Fence+Lurker+Saboteur 11%, 8%; Fence+Lurker+Informer 11%, 8%.
Strongest pairs (mean synergy): Fence+Lurker 6%, Fence+Ringleader 5%, Fence+Shadow 2%, Fence+Saboteur 2%.
