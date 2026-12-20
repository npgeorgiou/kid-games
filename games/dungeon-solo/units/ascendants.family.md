# Ascendants (family record)

Feeling: Time and wounds feed them: a tile left alone or hit but not killed becomes a bigger problem, so you kill clean or not at all.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.115, synergy 0.022

Units: `tools/lab/families/ascendants.js`. Soup: `units/ascendants-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers. Family body: 4 hearts, 2 fists.

Currency: time passing; a monster's age is the time it has stood (makers Hourglass, Sundial, Vesper; users Ripener, Elder, Zenith, Patron, Crown, Matriarch, Scar). No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Hourglass | swap -> fires when turn_end | maker | While Hourglass stands, each kill makes time pass once more. |
| Sundial | give_keyword -> fires when moves | maker | While Sundial stands, taking a potion, food, armor or cloak makes time pass once more. |
| Vesper | give_keyword -> counts stat_changed of unit | maker | While Vesper stands, each hit on the hero makes time pass once more. |
| Scar | negate_damage -> fires when survives_damage | user | Each time passes while Scar is wounded, it gains 1 fist. |
| Ripener | stat_change -> counts created of unit | user | Has 1 more fist for every 2 of its age. |
| Elder | move -> fires when damaged | user | Takes 1 less from each blow for every 3 of its age, up to 2 less; a blow takes at least 1. |
| Zenith | give_keyword -> fires when attacks | user | Each time its age reaches another 5, Zenith hits the hero for its fists. |
| Patron | copy -> counts stat_changed of unit | user | Each time its age reaches another 3, the monster touching Patron with the fewest fists gains 1 fist. |
| Crown | remove_keyword -> counts given_keyword | user | While Crown stands, the hero has 1 fist less for every 4 of its age, up to 2 less, but at least 1. |
| Matriarch | copy_keywords -> counts given_keyword of unit | user | Each monster touching Matriarch has 1 more fist for every 4 of Matriarch's age. |

Solo harm: Zenith 31%, Crown 21%, Ripener 11%, Matriarch 9%, Elder 8%, Patron 7%, Scar 7%, Hourglass 0%, Vesper 0%, Sundial 0%.
Strongest trios (harm, synergy): Vesper+Zenith+Patron 28%, 15%; Hourglass+Vesper+Zenith 26%, 15%; Sundial+Vesper+Zenith 25%, 15%.
Strongest pairs (mean synergy): Vesper+Zenith 14%, Hourglass+Zenith 7%, Crown+Vesper 6%, Sundial+Zenith 6%.
Weakest pairs: Patron+Ripener -1%, Matriarch+Scar -1%, Matriarch+Ripener -1%.
