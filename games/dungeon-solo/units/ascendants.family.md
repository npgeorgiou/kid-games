# Ascendants (family record)

Feeling: Time and wounds feed them: a tile left alone or hit but not killed becomes a bigger problem, so you kill clean or not at all.
Owner yes:
Lab: trio harm 0.055, synergy 0.010

Units: `tools/lab/families/ascendants.js`. Soup: `units/ascendants-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios.

| Unit | Soup group | What it does | Interacts with |
|---|---|---|---|
| Veteran | negate_damage -> fires when survives_damage | Gains 1 fist each time it survives a hit from the hero. | Rival, Breaker |
| Squire | give_keyword -> fires when attacks | When the hero hits Squire, each monster touching it gains 1 fist. | Rival, Breaker |
| Patient | stat_set -> counts moves of unit | Gains 1 fist for every 2 steps it has stood on the board. | Rival, Breaker |
| Heir | copy_keywords -> fires when summoned | When a monster is put onto a tile touching Heir, Heir gains that monster's extra fists. | Mentor |
| Trainer | give_keyword -> counts stat_changed of unit | Each time passes, the monster touching Trainer with the fewest fists gains 1 fist. | Rival, Mentor |
| Rival | copy -> counts stat_changed of unit | Has the extra fists of the most-grown monster touching it, on top of its own. | Veteran, Trainer |
| Mentor | stat_set -> fires when summoned | A monster put onto a tile touching Mentor starts with Mentor's extra fists. | Heir, Trainer |
| Stalwart | negate_damage -> fires when survives_damage | Each hit it survives makes it take 1 less from every later hit, but at least 1. | Squire |
| Breaker | remove_keyword -> counts given_keyword | Hits 1 harder for each monster touching it that has extra fists. | Trainer, Squire |
| Glory | copy -> fires when activated | When the hero uses his active item, every Ascendant gains 2 fists. | Rival, Breaker |

Solo harm: Trainer 19%, Patient 15%, Veteran 5%, Squire 4%, Glory 3%, Stalwart 0%, Heir 0%, Rival 0%, Mentor 0%, Breaker 0%.
Strongest trios (harm, synergy): Mentor+Trainer+Glory 14%, 7%; Rival+Mentor+Trainer 12%, 6%; Rival+Squire+Patient 9%, 3%.
Strongest pairs (mean synergy): Mentor+Trainer 3%, Mentor+Glory 3%, Rival+Patient 3%, Rival+Glory 2%.
