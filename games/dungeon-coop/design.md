Status: draft

Working folder name `dungeon-coop`. The Greek name and the setting are open (Open questions).

Based on Darkest Dungeon (owner). Everything known about it, about games like it and about the Three Bases library for this game: `corpus/README.md`.

Marks: **owner** = decided by the owner. **new** = suggestion, not decided. **open** = not decided.

## Sources

Read: `docs/design-rules.md` (all); `docs/brief.txt` parts 1, 2, 3, 5, 7; `docs/proposals.md` "What Tower Builder taught"; `docs/sounds.md`; `tools/ui-design/README.md` (all).
Researched: the games in `corpus/games.md`. The setting is open, so nothing on period and place.
Abilities: the Three Bases card library, asked with `tools/library.py`.

## 1. Sheet

Two players share one screen. Each controls one hero of a party of two. The party goes through an expedition made of rooms, with no walking between them. In each room the heroes fight the room's enemies; when the fight ends they explore the room, take loot and go on to the next room. The last room is a boss. After it the heroes return to town and are upgraded. What gets in the way: enemies in ranks, abilities that work only from some ranks, and heroes that can fall. (owner; the last item is new)

| Row | Content |
|---|---|
| Fantasy | open |
| Toy | open |
| Seconds loop | In a round, every character acts once. A hero uses one of its 3 abilities or moves rank. (owner) |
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
   - Every character has 3 abilities, enemies too, all used on its turn. No character has passives.
   - Items are the passives. They raise a hero's basic numbers, such as damage, or give extra properties ("being moved makes you hit"), and they play with every part of a battle.
   - Characters stand in ranks, which are line positions, 1 being the front: 2 on the heroes' side, 4 on the enemies' side, and a fight starts with all 4 enemy places filled. Every ability is tied to ranks: where the user must stand, and which ranks it can hit.
   - On its turn a hero uses an ability or moves rank freely.
   - Moving into a taken place swaps the two who stand there.
   - Order in a round: every hero and enemy has an Alert, a basic number like health or damage, not one of its 3 abilities. The highest acts first. Equal: the heroes before the enemies; still equal: the one nearer the front of its line.
   - Some abilities change ranks, of their own team (heroes or enemies) or of the opposite one. An ability can combine an action with changing ranks.
   - A party of two is enough for every mechanic, also the ones that count allies or attacks.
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
2. Actions: each hero uses one of its 3 abilities or moves rank each round; the players explore rooms and upgrade in town. Part 2, core mechanics.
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

## Heroes, enemies and items

None yet, and their design has not started. The way they are made: `unit-design.md`.

Rules for the 3 abilities of a character (owner):
1. The 3 abilities do different kinds of things (for example not all heal, not all strike).
2. They help each other: one feeds another, or makes it worth more.
3. An ability may depend on a condition (the party, the ranks, who was healed or hit this round), not only work the same every time.

## Open questions

Asked one at a time, in this order. "New" = Claude's suggestion, not decided.

1. **Setting:** one Greek period and region. Everything seen in the game, and the research, waits for it.
2. **The idea, the fantasy, the look and the Greek name.**
3. **The heroes:** who they are, how many to choose from, and who plays the second one.
4. **The line:** when one falls, do those behind step forward or does its place stay empty? What does something left on a place, such as ice or fire, do to who stands there?
5. **How an enemy chooses** which of its 3 abilities it uses and whom it hits, and whether the heroes see it beforehand. New: from home it uses the first or the second by one fixed rule that can be seen, from any other place always the third; what it will do is shown before the heroes act.
6. **The boss:** alone and filling several places, or one among the four; and whether it acts once a round like everyone.
7. **Loot:** what it is and what it is used for; how many items a hero carries, and whether he keeps them. New: gold, spent in town to upgrade a hero; potions, healing a hero during an expedition.
8. **Exploring a room after a fight.** New: the room offers a few things (a chest, a trapped chest, a place to rest); the two players choose one together; each choice costs health or risk.
9. **Town:** how heroes are upgraded.
10. **The expedition:** how many rooms, and whether the players choose the next one.
11. **Failure and retry**, within the design rules: failure shows why, retry is immediate, progress is never erased; a parent override if levels unlock.
12. **Showing health, loot, strength and Alert** without numerals.
13. **How enemies look:** abstract and not frightening (design rules).
