Status: draft

Working folder name `dungeon-coop`. The Greek name and the setting are open (Open questions).

Marks: **owner** = decided by the owner. **new** = suggestion, not decided. **open** = not decided.

## Sources

Read: `docs/design-rules.md` (all); `docs/brief.txt` parts 1, 2, 3, 5, 7; `docs/proposals.md` "What Tower Builder taught"; `docs/sounds.md`; `tools/ui-design/README.md` (all).
Researched: nothing; the setting is open.
Mechanic families for abilities: Three Bases (`docs/three-bases-source.md`), listed in the section "Mechanic families". Files read in the Three Bases clone: `factions/roster/work/kernel_factions.md` (KF), `factions/keyword-index.md` (KI), `factions/keyword-index-always.md` (KIA), `summary/06-units-general.txt`, `summary/09-card-design-rules.txt`. The card library queries were not needed.

## 1. Sheet

Two players share one screen. Each controls one hero of a party of two. The party goes through an expedition made of rooms, with no walking between them. In each room the heroes fight the room's enemies; when the fight ends they explore the room, take loot and go on to the next room. The last room is a boss. After it the heroes return to town and are upgraded. What gets in the way: enemies in ranks, abilities that work only from some ranks, and heroes that can fall. (owner; the last item is new)

| Row | Content |
|---|---|
| Fantasy | open |
| Toy | open |
| Seconds loop | In a round, every character acts once, with one of its 3 abilities. (owner) |
| Minutes loop | One expedition: room, fight, explore, next room, boss room, back to town. Failure and retry: open. (owner) |
| Days loop | Heroes are upgraded in town between expeditions; how: open. (owner) |
| Mechanics | See part 2, core mechanics. |
| Dynamics | open; found in the prototype. |
| Kinds of fun | Fellowship is aimed at (two players, one screen). Others: open. (new) |
| Competence | open |
| Autonomy | The two players choose together what to do in a room after a fight (new) and which hero does what in a round (owner: each controls one hero). |
| Relatedness | The two players act as one party. (owner) |
| Mastery | open |
| What would kill the fun | open |
| Prototype must answer | Whether abilities tied to ranks are understood by the child. Whether three abilities per character give real choices. Whether two players on one screen can follow a round. (new) |

## 2. Full design

1. **Player role and fantasy.** Each player is one hero of a party of two. The setting is open.
2. **Core loop.** Fight a room, explore it, go on; boss room; town. (owner)
3. **Core mechanics.** (owner unless marked)
   - Two players, one screen, one hero each.
   - No walking between rooms. An expedition is a series of rooms.
   - The scene is seen from the side, like a platformer. (owner; the exact look is open)
   - There is no stress mechanic.
   - In every round every character acts once, friendly and enemy.
   - Every character has 3 abilities, enemies too.
   - Characters stand in ranks, which are line positions. Every ability is tied to ranks: where the user must stand, and which ranks it can hit. The exact form is open.
   - Monsters leave loot. When a fight ends, the players explore the room. What loot is, what exploring offers, and what loot is used for: open.
   - The last room of an expedition is a boss. After it the heroes return to town and are upgraded; how: open.
   - Every hero and enemy is built on one of the 12 Three Bases factions and has 3 abilities from what that faction does. (owner)
4. **Objective and success.** Get through the rooms and beat the boss. (owner)
5. **Level structure.** An expedition: rooms, then a boss room, then town. Number of rooms and whether the players choose the next room: open.
6. **Difficulty curve.** open
7. **Game elements.** Heroes, enemies, ranks, abilities, loot, rooms, town. Their pictures: open.
8. **Player feedback.** open
9. **Failure, retry and recovery.** open
10. **Session length and replayability.** open
- **Quantities.** No numerals for health, strength, loot or gold, by the rules in `docs/design-rules.md`: open.
- **Screens, buttons, cues, voice lines, sounds, period and place:** open.

## 3. Completeness check

1. First minute: open.
2. Actions: each hero uses one of its 3 abilities each round; the players explore rooms and upgrade in town. Part 2, core mechanics.
3. Rules for the result of each action: open per ability.
4. Objective: beat the boss at the end of an expedition. Part 2, objective.
5. Interesting decisions: which ability, from which rank, on which enemy rank. Depth: open.
6. What goes wrong and recovery: open.
7. Later levels: open.
8. Success, failure, cause and effect: open.
9. Why another attempt: upgrades in town. Detail: open.
10. What to build: open until the rows above are filled.

## 4. Prototype results

None yet.

## Mechanic families (new, not decided)

Each hero and enemy is built on one of the 12 Three Bases factions and has 3 abilities taken from what that faction does (its "Who they are", "Mechanisms" and "Kernel" in KF); each ability is tied to ranks (rank 1 is the front; 3 ranks per side as in the Suggestions). Faction names are source labels only, never used in the game. Which rows go into the game, how many heroes there are and the exact ranks: open (Open questions 2 and 5). No numbers are taken.

Left out: faction ideas that need cards, a hand, a deck, supply, lanes, dots or unit shapes, and ideas that charge a cost per action, because there is no energy or supply pool.

**Heroes**

| Faction | Ability 1 | Ability 2 | Ability 3 |
|---|---|---|---|
| Arcanists | From rank 2 or 3: damages every enemy in one rank. (Kernel: damage to many at once) | From rank 2: the next ability this round is stronger. (Spell Power, Chain) | From rank 3: repeats the last ability used this round. (Reprise) |
| Menders | From rank 2 or 3: restores health of the ally in front. (Back-line healers) | From rank 1: strikes enemy rank 1; the damage heals the most hurt ally. (Lifebond) | From any rank: an ally survives one deadly hit this round. (Last Stand) |
| Legion | From rank 1: strikes with more strength for each attack the party made this round. (Momentum) | From rank 1: after it attacks it swaps with the ally behind it. (Fall Back) | From any rank: every ally gains strength and defence this round. (Rally) |
| Bastion | From rank 1: strikes enemy rank 1 with its defence. (Brace) | From rank 1: an enemy that came into the rank facing it cannot attack this round. (Hold) | From rank 2: an enemy leaves the fight for good with no death effect. (Exile) |
| Ascendants | From rank 3: hits the enemy in the mirrored rank. (Far Reach) | From rank 2: the ally in front gains strength and defence for good. (Mentors) | From rank 1 or 2: gains strength and defence when it kills or survives damage. (Veteran) |
| Collision | From rank 1: pushes an enemy one rank back; if the rank is taken both take damage. (Shove, Collision) | From rank 1: moves forward and pushes the first enemy in the way. (Rams) | From any rank: swaps two units in different ranks. (Swap) |
| Thieves | From rank 2 or 3: shows the enemy's next ability. (Foresight) | From rank 1: strikes an enemy not in rank 1 for more. (Infiltrate) | From rank 2: takes an item or loot from an enemy. (Theft) |
| Rotborn | From any rank: a dying unit leaves a small remains in its rank. (Remains) | From rank 2: a mass spreads into a free rank. (Spreading) | From rank 3: lowers the strength an enemy rank can use. (Blight) |
| Reedstalkers | From rank 1: strikes the same enemy rank twice. (Attack more than once) | From rank 2: lowers one enemy's strength for good. (Make a unit weaker) | From rank 3: hits every enemy in one rank a little, many times. (Damage to many at once, damage over time) |
| Frostborn | From rank 1: an enemy deals no damage this round. (Attack set to 0) | From rank 3: heals an ally every round. (Heal every turn) | From rank 1: a plain, very strong strike with no extras. (Big buys: plain strong stats) |
| Devourers | From any rank: an ally gives up health; another ally's strength doubles. (Sacrifice, double or multiply stats) | From rank 2: an enemy leaves the fight for good. (Banish) | From rank 3: brings a fallen ally back. (Bring back dead units) |
| Growers | From rank 1: gains defence and strength by standing still. (Defence gain, attack gain) | From rank 1: enemies that can reach it must attack it. (Taunt) | From rank 2: strikes every enemy in one column of ranks. (Column Reach) |

**Enemies and boss** (built the same way; the factions most fit for enemies are the ones whose idea is hostile or monstrous)

| Character | Faction | Ability 1 | Ability 2 | Ability 3 |
|---|---|---|---|---|
| Swarm | Legion | From rank 1: puts small plain enemies into free ranks. (Recruit) | From rank 2: strength for each other enemy in the room. (Muster) | From rank 1: when it dies a neighbour gains its strength. (Vow) |
| Rot | Rotborn | From rank 1: marks a hero; it loses health each round. (Damage over time) | From rank 2: lowers the strength of a hero rank. (Blight) | From rank 1: leaves a remains when it dies. (Remains) |
| Cold one | Frostborn | From rank 1: one hero deals no damage this round. (Attack set to 0) | From rank 3: heals itself every round. (Heal every turn) | From rank 2: hits every hero in one rank. (Damage to many at once) |
| Pickpocket | Thieves | From rank 2: takes loot from the heroes. (Theft) | From any rank: swaps places with an ally. (Swap) | From rank 1: hits a hero not in rank 1 for more. (Infiltrate) |
| Boss | Devourers | From rank 1: hits every hero in one rank. (Kernel: row-wide effects, damage) | From rank 2: an ally dies and the boss's strength doubles. (Sacrifice, double or multiply stats) | From any rank: comes back once when it dies. (Bring back dead units) |

## Suggestions (new, not decided)

- 3 ranks per side, as Three Bases camps have 3 rows. Example: one ability works only from rank 1 and hits ranks 1 and 2 of the enemy; a second works from rank 3 and hits any enemy rank; a third moves an ally one rank back.
- Loot: gold, spent in town to upgrade a hero; items, carried by a hero during one expedition; potions, healing a hero during an expedition.
- Exploring a room after a fight: the room offers a few things (a chest, a trapped chest, a place to rest); the two players choose one together; each choice costs health or risk.
- Each hero and enemy is built from one mechanic family of the 12 factions, with 3 abilities that differ in which ranks they use and hit.

## Open questions

1. Setting and period (one Greek period and region), the Greek name of the game, who the heroes are, and who plays the second hero.
2. How ranks look and work: how many ranks per side, and how an ability names where it is used from and what it hits.
3. What loot is and what it is used for; how heroes are upgraded in town.
4. What exploring a room offers.
5. The heroes: how many to choose from and their 3 abilities each. The enemies and the boss with their 3 abilities each.
6. Who acts first inside a round.
7. Number of rooms in an expedition and whether the players choose the next room.
8. How health, loot and strength are shown without numerals.
9. Enemies and conflict must be abstract and not frightening (design rules); how an enemy looks.
10. Failure and retry within the design rules (informative failure, immediate retry, progress never erased); parent override if levels unlock.
11. The idea, the fantasy and the look of the game.
12. Which characters in "Mechanic families" go into the game, and what each ability is worth.
