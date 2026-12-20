# Legion (family record)

Feeling: You watch a crowd build and feel the clock: the more of them stand together, the worse each hit is, so you break the group up before it is whole.
Owner yes:
Lab: trio harm 0.008, synergy 0.004

Units: `tools/lab/families/legion.js`. Soup: `units/legion-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios.

| Unit | Soup group | What it does | Interacts with |
|---|---|---|---|
| Spearman | stat_change -> counts created of unit | Hits 1 harder for each other Legion monster in its row or column. | Recruiter, Sergeant |
| Recruiter | summon -> counts played of card | While Recruiter stands, every 2nd refill on a tile touching it is a Conscript or a Spearman. | Spearman, Mob, Conscript |
| Mob | stat_change -> fires when given_keyword | Hits 2 harder for each Spearman and Conscript on the board. | Recruiter, Spearman |
| Flanker | strike -> counts damaged | Hits 2 harder for each Spearman or Conscript touching the hero. | Recruiter, Spearman |
| Rearguard | strike -> fires when survives_damage | When the hero hits a Spearman or Mob in Rearguard's row or column and it survives, he takes 2. | Mob, Spearman |
| Banner | give_keyword -> counts stat_changed of unit | Spearman, Phalanx and Conscript hit 2 harder while they touch Banner. | Spearman, Conscript, Phalanx |
| Phalanx | strike -> fires when strikes | When Spearman or Mob touching Phalanx hits the hero, Phalanx hits him too, for 1. | Spearman, Mob |
| Sergeant | copy_keywords -> counts given_keyword of unit | Spearman and Mob hit twice while they touch Sergeant. | Spearman, Mob |
| Conscript | stat_change -> counts created of unit | Hits 3 harder for each Banner or Spearman touching it. | Spearman, Banner |
| Pincer | kill -> counts dies | When the hero steps onto a tile with Pincer on one side and a Spearman or Conscript on the opposite side, he takes 3. | Recruiter, Spearman |

Solo harm: Spearman 5%, Pincer 0%, Recruiter 0%, Mob 0%, Flanker 0%, Rearguard 0%, Banner 0%, Phalanx 0%, Sergeant 0%, Conscript 0%.
Strongest trios (harm, synergy): Spearman+Mob+Conscript 6%, 5%; Recruiter+Flanker+Conscript 2%, 2%; Spearman+Recruiter+Mob 3%, 2%.
Strongest pairs (mean synergy): Recruiter+Conscript 2%, Spearman+Mob 2%, Mob+Conscript 1%, Spearman+Recruiter 1%.
