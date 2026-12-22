Status: draft

Working folder name `dungeon-coop`. The Greek name is open (Open questions).

Based on Darkest Dungeon (owner). Everything known about it, about games like it and about the Three Bases library for this game: `corpus/README.md`.

Marks: **owner** = decided by the owner. **new** = suggestion, not decided. **open** = not decided.

## Sources

Read: `docs/design-rules.md` (all); `docs/brief.txt` parts 1, 2, 3, 5, 7; `docs/proposals.md` "What Tower Builder taught"; `docs/sounds.md`; `tools/ui-design/README.md` (all).
Researched: the games in `corpus/games.md`. The setting: `corpus/byzantine-border.md`.
Abilities: the Three Bases card library, asked with `tools/library.py`.

## Setting (owner)

The Byzantine border in the East: the akrites, the fighters of the frontier, in Cappadocia with its underground cities.

Why this one:
- It is a wide period, so it gives many kinds of enemies.
- It is tied to folklore, so mythical beings belong in it. They are needed: the 12 factions are not all humans.
- Byzantium was Orthodox, and the game can use that side too.
- It has a great visual style, which is the guide for the look of the screens and buttons.

The setting may be as real and gruesome as it was. How it is made fit for the child is the owner's decision, so no design is softened or refused for it; this comes before the general rule about conflict in `docs/design-rules.md`.

## 1. Sheet

A party of two heroes, played by the human or humans in front of one screen: one player plays both, or two agree who touches the mouse. The party goes through an expedition made of rooms, with no walking between them. In each room the heroes fight the room's enemies; when the fight ends they explore the room, take loot and go on to the next room. After the last room the heroes return to town and are upgraded. What gets in the way: enemies in ranks, abilities that work only from some ranks, and heroes that can fall. (owner; the last item is new)

| Row | Content |
|---|---|
| Fantasy | open |
| Toy | open |
| Seconds loop | In a round, every character acts once. A hero uses one of its 3 abilities or moves rank. (owner) |
| Minutes loop | One expedition: room, fight, explore, next room, back to town. Failure and retry: open. (owner) |
| Days loop | Heroes are upgraded in town between expeditions; how: open. (owner) |
| Mechanics | See part 2, core mechanics. |
| Dynamics | open; found in the prototype. |
| Kinds of fun | open |
| Competence | open |
| Autonomy | Which hero does what in a round, and which 3 items each wears. |
| Relatedness | Two humans can play the party together, deciding each turn. |
| Mastery | open |
| What would kill the fun | open |
| Prototype must answer | Whether abilities tied to ranks are understood by the child. Whether three abilities per character give real choices. Whether a round can be followed. (new) |

## 2. Full design

1. **Player role and fantasy.** The human or humans lead a party of two heroes, akrites of the Byzantine border.
2. **Core loop.** Fight a room, explore it, go on; then town. (owner)
3. **Core mechanics.** (owner unless marked)
   - Two heroes, one screen. The game does not know or care how many humans play: one can play both heroes, two can share as they agree. Nothing ties a hero to a player.
   - No walking between rooms. An expedition is a series of rooms.
   - The scene is seen from the side, like a platformer. (owner; the exact look is open)
   - There is no stress mechanic.
   - In every round every character acts once, friendly and enemy. Nothing lets anyone act twice in a round; some abilities take a turn or a part of it away (stun, disable and the like), and enemies use them on the heroes in full: enemies are capable adversaries.
   - A fight is lost when both heroes have fallen.
   - A group of 4 enemies is all of one faction.
   - Every character has 3 abilities, enemies too, all used on its turn. No character has passives.
   - Items are the passives. They raise a hero's basic numbers, such as damage, or give extra properties ("being moved makes you hit"), and they play with every part of a battle. Each hero wears 3; items stay with the hero and are put on and taken off freely in town.
   - Characters stand in ranks, which are line positions, 1 being the front: 2 on the heroes' side, 4 on the enemies' side, and a fight starts with all 4 enemy places filled. Every ability, of heroes and enemies, is tied to ranks both ways, as in Darkest Dungeon: FROM which ranks it can be used, and TO which ranks it reaches (of the other side, or of its own when it helps).
   - On its turn a hero or an enemy either uses an ability or moves to any rank of its side; moving takes the turn. An enemy moves to improve its position.
   - Moving into a taken place swaps the two who stand there.
   - When someone falls, those behind step forward by themselves.
   - What an enemy does is decided at its turn, from its group's strategy and the situation then. It is not shown beforehand.
   - Order in a round: every hero and enemy has an Alert, a basic number like health or damage, not one of its 3 abilities. The highest acts first. Equal: the heroes before the enemies; still equal: the one nearer the front of its line.
   - Some abilities change ranks, of their own team (heroes or enemies) or of the opposite one. An ability can combine an action with changing ranks.
   - A party of two is enough for every mechanic, also the ones that count allies or attacks.
   - Monsters leave loot. When a fight ends, the players explore the room. What loot is, what exploring offers, and what loot is used for: open.
   - There are no bosses. After the last room of an expedition the heroes return to town and are upgraded; how: open.
   - Every hero and enemy is built on one of the 12 Three Bases factions and has 3 abilities from what that faction does. One hero and one family of 5 enemies from each faction is the aim. (owner)
4. **Objective and success.** Get through the rooms and back to town. (owner)
5. **Level structure.** An expedition: rooms, then town. Number of rooms and whether the players choose the next room: open.
6. **Difficulty curve.** open
7. **Game elements.** Heroes, enemies, ranks, abilities, loot, rooms, town. Their pictures: open.
8. **Player feedback.** open
9. **Failure, retry and recovery.** open
10. **Session length and replayability.** open
- **Quantities.** No numerals for health, strength, loot or gold, by the rules in `docs/design-rules.md`: open.
- **Screens, buttons, cues, voice lines, sounds:** open; screens and buttons follow the Byzantine visual style.

## 3. Completeness check

1. First minute: open.
2. Actions: each hero uses one of its 3 abilities or moves rank each round; the players explore rooms and upgrade in town. Part 2, core mechanics.
3. Rules for the result of each action: open per ability.
4. Objective: get through the rooms of an expedition. Part 2, objective.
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

## Factions (the owner picks)

One family of 5 enemies and one hero per faction. Where each comes from: `corpus/byzantine-border.md`. (1) or (3) = the source has only that many beings, so the rest of the 5 must be found.

Chosen (owner):

| # | Faction | Enemies | Hero |
|---|---|---|---|
| 1 | Arcanists | witches with the Solomoniki | Kallinikos with the Greek fire |
| 2 | Menders | Knights Hospitaller | healer of the Agioi Anargyroi |
| 3 | Legion | Saracen raiders | Greek foot soldier (skoutatos) |
| 8 | Rotborn | vrykolakes, the undecayed dead | Kostantis, the Dead Brother |

Still open. All options stand until the owner picks or rejects them. Digenes Akritas and the Kallikantzaroi must be in the game, in whichever faction (owner).

| # | Faction | Enemies | Hero |
|---|---|---|---|
| 4 | Bastion | A Paulicians of Tephrike; C the iron riders (cataphracts); D Telonia, the toll takers; E the golden machines of the Magnaura | X door-keeper of the underground city; Y the Fair Maiden of the Castle; Z bearer of the Mandylion; W bearer of the veil of the Theotokos |
| 5 | Ascendants | A ghulams, slave boys raised as warriors; C the Fates (3) | X the son of Andronikos; Y monk on the Ladder; Z Leo the Mathematician |
| 6 | Collision | A giant Saracens of the Euphrates; B man-shaped ogres; C wild beasts; D Blues and Greens; E demons of the Ladder | X Digenes Akritas with his club; Y Kostantis who breaks the chains; Z Kyr Andrias, the captain |
| 7 | Thieves | A Apelatai; C the Iconoclasts; D Kallikantzaroi; E sorcerers with lead idols | X the disguised man of the Castle song; Y Philopappous; Z exorcist with Solomon's seal |
| 9 | Reedstalkers | A Turkish horse archers; B Neraides; C the train of Charos | X night scout; Y Maximou; Z village captain of the akrites |
| 10 | Frostborn | D Varangians with the long axes; E Gog and Magog behind the bronze gate; F the Rus of Sviatoslav; G Magissa, the witches of the exile songs | X Meliton, one of the Forty; Y Aglaios, the guard; W Daniel the Stylite; V the Marble King; U Harald Hardrada |
| 11 | Devourers | D Lamia and her brood (1); E the monsters of Hell in the rock churches; F the healing beasts of the Physiologus; G the Seljuk camel hospital | X the master builder of Arta; Z Theophilos of Adana; W nurse of the Basileias; V gravedigger |
| 12 | Growers | A Stoicheia; B the dragon of the well (1); C statues with demons inside | X the builder's wife, walled into the bridge; Y hermit of the rock cells; Z Symeon the Stylite |

Rejected, never offer again (owner): Telonia as Arcanists; as Menders the Gelloudes, demons dressed as saints, the Gorgona, the mother of the Dead Brother and Irene (Menders heal and protect); the nine dead brothers (only their death is known); the serpent of the spring and the widow's child as Ascendants; Nereids and Maximou as Collision; Kallikantzaroi as Frostborn; Kyr Vorias and the cold months; ogres, the giant Crab, Strigla, Strigla's brother and the man who wagered with Charos as Devourers.

## Open questions

Asked one at a time, in this order.

1. **The idea, the fantasy and the Greek name.**
2. **Loot:** what else there is, and what it is used for.
3. **Exploring a room** after a fight: what the players find and choose.
4. **Town:** how heroes are upgraded.
5. **The expedition:** how many rooms, and whether the players choose the next one.
6. **Failure and retry**, within the design rules: failure shows why, retry is immediate, progress is never erased; a parent override if levels unlock.
7. **Showing health, loot, strength and Alert** without numerals.
8. **How enemies look.**
