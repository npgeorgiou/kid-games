# Reedstalkers (family record)

Feeling: A slow bleed: every step you take while they stand costs you something, so you are always in a hurry to clear them.
Owner yes:
Lab: trio harm 0.029, synergy 0.005

Units: `tools/lab/families/reedstalkers.js`. Soup: `units/reedstalkers-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios.

| Unit | Soup group | What it does | Interacts with |
|---|---|---|---|
| Thornreed | remove_keyword -> fires when played | While Stalker is on the board and the hero touches Thornreed, his fists are 1 lower. | Stalker |
| Bleeder | damage -> counts damaged of unit | While Rustreed or Drainer is on the board, Bleeder's hit makes the hero take 1 each time passes for the next 3 times. | Snare |
| Hamstring | increase_effect -> fires when played | When the hero steps onto a tile touching Hamstring, his fists are 1 lower for the next 3 times time passes. | Stalker, Ambusher |
| Marsh | discard -> fires when played | Armor and cloak tiles touching Marsh give no armor. | Harrier |
| Drainer | give_keyword -> fires when turn_end | Each time passes while Drainer touches the hero, he loses 1 armor. | Harrier, Snare |
| Rustreed | damage -> counts given_keyword of unit | While Rustreed stands, 1 of the hero's armor does not stop hits. | Ambusher, Bleeder |
| Stalker | damage -> fires when activated | Hits 3 harder for each fist the hero has below his own. | Thornreed, Hamstring |
| Ambusher | move -> fires when attacks | When the hero, with his fists lowered, steps onto a tile touching Ambusher without fighting, Ambusher hits him for its fists. | Rustreed, Hamstring |
| Harrier | excess_damage -> counts damaged of unit | Hits 2 harder for each Drainer and Marsh on the board. | Drainer, Marsh |
| Snare | shuffle_into_deck -> fires when shuffled | A step onto a tile touching Snare counts as time passing three times. | Drainer, Bleeder |

Solo harm: Drainer 10%, Hamstring 7%, Rustreed 4%, Marsh 3%, Snare 0%, Thornreed 0%, Bleeder 0%, Stalker 0%, Ambusher 0%, Harrier 0%.
Strongest trios (harm, synergy): Rustreed+Bleeder+Drainer 9%, 5%; Bleeder+Harrier+Drainer 8%, 4%; Bleeder+Marsh+Drainer 9%, 4%.
Strongest pairs (mean synergy): Bleeder+Drainer 4%, Thornreed+Stalker 2%, Harrier+Drainer 2%, Rustreed+Drainer 2%.
