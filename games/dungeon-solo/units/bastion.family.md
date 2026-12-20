# Bastion (family record)

Feeling: Fighting head-on costs you: they hold armor and hits back, and some tile must be dealt with first, so you plan what to hit and what to leave.
Owner yes:
Lab: trio harm 0.054, synergy 0.002

Units: `tools/lab/families/bastion.js`. Soup: `units/bastion-soup.md`. Lab: `node family.js 30 <the 10 ids>`, all 120 trios; the Lab line is the mean over all trios.

| Unit | Soup group | What it does | Interacts with |
|---|---|---|---|
| Guard | give_keyword -> counts stat_changed of unit | Every 2nd time passes, each monster touching Guard gains 1 armor, up to 1. | Ironclad, Mason |
| Rampart | negate_damage -> fires when survives_damage | Takes at most 3 from each hit. | Guard |
| Retaliator | stat_change -> fires when killed | When the hero hits a monster touching Retaliator, Retaliator hits him for 1. | Rampart, Guard |
| Mason | stat_change -> counts healed of unit | Each time passes, Mason gains 1 heart for each monster touching it that has armor. | Guard |
| Sentinel | keyword_action -> counts moves | When the hero steps away from a tile touching Sentinel, he takes 1 for each armor Sentinel has. | Guard |
| Spiker | stat_set -> counts damaged of unit | When the hero hits Spiker and it survives, he takes 1 for each heart Spiker is missing. | Shieldbearer, Bannerman |
| Shieldbearer | negate_damage -> fires when targeted | Monsters touching Shieldbearer take at most 1 from a fireball, knife, lightning, keg or dynamite. | Spiker, Ironclad |
| Bannerman | give_keyword -> fires when strikes_nexus | When a monster touching Bannerman hits the hero, that monster gains 1 heart. | Spiker, Rampart |
| Ironclad | give_ability -> fires when keyword_used | When the hero hits Ironclad, he takes 1 for each armor the blow broke. | Guard |
| Warden | negate_damage -> fires when targeted | While the hero touches Warden, his fist hits on monsters touching Warden deal 1 less. | Rampart, Spiker |

Solo harm: Guard 15%, Retaliator 11%, Shieldbearer 9%, Spiker 9%, Bannerman 7%, Rampart 3%, Mason 0%, Sentinel 0%, Ironclad 0%, Warden 0%.
Strongest trios (harm, synergy): Guard+Mason+Sentinel 14%, 9%; Guard+Rampart+Sentinel 15%, 9%; Guard+Shieldbearer+Sentinel 16%, 8%.
Strongest pairs (mean synergy): Guard+Sentinel 7%, Guard+Mason 6%, Guard+Rampart 4%, Guard+Shieldbearer 3%.
