# Legion (family record)

Feeling: You watch a crowd build and feel the clock: the more of them stand together, the worse each hit is, so you break the group up before it is whole.
Owner yes: approve, go on and dont pause to ask me again, do all
Lab: trio harm 0.233, synergy 0.135

Units: `tools/lab/families/legion.js`. Soup: `units/legion-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios. `node memory.js 5 <ids>`: no unit reads what another remembers. They reach each other through rows and columns.

Currency: Legion monsters on the board (makers Recruiter, Vanguard; users the other eight). No unit names another.

| Unit | Soup group | Currency | What it does |
|---|---|---|---|
| Recruiter | summon -> counts played of card | makes Legion | While Recruiter stands, every refill in its row or column is a Legion monster. |
| Vanguard | summon -> counts given_keyword | makes Legion | While Vanguard stands, the tile the hero leaves after a kill is refilled with a Legion monster. |
| Spearman | stat_change -> counts created of unit | uses Legion | Gains 1 fist for each other Legion monster in its row or column. |
| Centurion | give_ability -> fires when given_keyword | uses Legion | Every other Legion monster in Centurion's row or column has 1 more fist. |
| Lockstep | strike -> fires when strikes | uses Legion | While Lockstep stands, when the hero steps between two Legion monsters in a line, each of them hits him for 1. |
| Banner | copy_keywords -> counts given_keyword of unit | uses Legion | While Banner stands, every Legion monster has 1 more fist for every 3 Legion monsters on the board. |
| Signifer | give_keyword -> counts stat_changed of unit | uses Legion | While Signifer stands, the hero has 1 fist less for each Legion monster touching his tile, but at least 1. |
| Aquilifer | excess_damage -> counts damaged of unit | uses Legion | While Aquilifer stands, 1 armor of the hero does not count for each Legion monster in his row or column. |
| Volley | strike -> counts damaged | uses Legion | When the hero steps onto a tile in Volley's row or column, Volley hits him for 1 for each other Legion monster in that line. |
| Tribune | stat_change -> fires when given_keyword | uses Legion | When the hero steps onto a tile in Tribune's row or column, each Legion monster in that line gains 1 fist. |

Solo harm: Signifer 30%, Banner 22%, Volley 16%, Aquilifer 11%, Tribune 8%, Spearman 5%, Centurion 5%, Lockstep 2%, Recruiter 0%, Vanguard 0%.
Strongest trios (harm, synergy): Recruiter+Vanguard+Signifer 52%, 42%; Recruiter+Vanguard+Banner 44%, 37%; Recruiter+Banner+Signifer 54%, 37%.
Strongest pairs (mean synergy): Recruiter+Signifer 33%, Vanguard+Signifer 32%, Recruiter+Vanguard 31%, Vanguard+Banner 27%.
