# Ascendants (family record)

Feeling: Time and wounds feed them: a tile left alone or hit but not killed becomes a bigger problem, so you kill clean or not at all.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.135, synergy 0.013

Units: `tools/lab/families/ascendants.js`. Soup: `units/ascendants-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers. Family body: 4 hearts, 2 fists.

Fuses count steps (rule 18); no other unit uses time passing (rule 20).
Currency: hits on the hero (makers Zenith, Scar, Champion, Gladiator; users Patron, Crown, Matriarch, Ascender, Laurel, Victor). Zenith is the fuse. No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Zenith | give_keyword -> fires when attacks | maker, fuse | Every 5 steps on the board, Zenith hits the hero for its fists, wherever he is. |
| Scar | negate_damage -> fires when survives_damage | maker | When the hero's blow leaves a monster touching Scar alive, that monster hits him once more. |
| Champion | swap -> fires when turn_end | maker | When the hero kills a monster, the monster with the most fists on the board hits him for 1. |
| Gladiator | stat_change -> fires when strikes | maker | When the hero fights a monster touching Gladiator, the monster with the most fists touching him also hits him for 1. |
| Patron | copy -> counts stat_changed of unit | user | Each time a monster hits the hero, the monster touching Patron with the fewest fists gains 1 fist. |
| Crown | remove_keyword -> counts given_keyword | user | While Crown stands, each monster that hits the hero gains 1 fist. |
| Matriarch | copy_keywords -> counts given_keyword of unit | user | Each monster touching Matriarch has 1 more fist for every 3 hits on the hero since Matriarch came. |
| Ascender | mana_gain -> fires when resource_gained | user | Each time a monster hits the hero, Ascender heals fully. |
| Laurel | summon -> fires when stat_changed | user | When Laurel dies, each monster touching it gains 1 fist for every 2 hits on the hero since Laurel came. |
| Victor | move -> fires when damaged | user | Gains 1 heart each time a monster touching Victor hits the hero. |

Solo harm: Champion 40%, Zenith 31%, Ascender 21%, Crown 9%, Gladiator 7%, Patron 5%, Matriarch 3%, Scar 2%, Laurel 2%, Victor 1%.
Strongest trios (harm, synergy): Zenith+Patron+Matriarch 22%, 9%; Zenith+Patron+Crown 24%, 9%; Zenith+Patron+Victor 21%, 9%.
Strongest pairs (mean synergy): Patron+Zenith 7%, Victor+Zenith 5%, Crown+Zenith 5%, Matriarch+Zenith 5%.
Weakest pairs: Ascender+Matriarch -2%, Ascender+Gladiator -2%, Ascender+Scar -2%.
