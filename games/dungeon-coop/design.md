Status: draft

Greek name: **Φρυκτωρίες**, the beacon fires (owner). Folder: `dungeon-coop`.

Based on Darkest Dungeon (owner). Everything known about it, about games like it and about the Three Bases library for this game: `corpus/README.md`.

Marks: **owner** = decided by the owner. **new** = suggestion, not decided. **open** = not decided.

## Sources

Read: `docs/design-rules.md` (all); `docs/brief.txt` parts 1, 2, 3, 5, 7; `docs/proposals.md` "What Tower Builder taught"; `docs/sounds.md`; `tools/ui-design/README.md` (all).
Researched: the rank games (`corpus/how-these-games-work.md`, `corpus/games/`). The setting: `corpus/byzantine-border.md`.
Abilities: the rank games and the Three Bases library, asked with `tools/ask.py`.

## Setting (owner)

The Byzantine border in the East: the akrites, the fighters of the frontier, in Cappadocia with its underground cities.

Why this one:
- It is a wide period, so it gives many kinds of enemies.
- It is tied to folklore, so mythical beings belong in it. They are needed: the 12 factions are not all humans.
- Byzantium was Orthodox, and the game can use that side too.
- It has a great visual style, which is the guide for the look of the screens and buttons.

The setting may be as real and gruesome as it was. How it is made fit for the child is the owner's decision, so no design is softened or refused for it; this comes before the general rule about conflict in `docs/design-rules.md`.

## Idea (owner)

Nine beacons carried the alarm from the border to Constantinople. They have gone out. Each expedition crosses dangerous country, room by room (ruined tower, bridge, spring, cave), to light the next one. The town is the border fortress Loulon, where the chain starts.

From the sources: the nine stations, Loulon first; and the story that Michael III had the fires stopped (`corpus/byzantine-border.md`, source 98).

The beacons are the reason to travel to different places. A level ends when its fire is lit. (owner)

## 1. Sheet

A party of two heroes, played by the human or humans in front of one screen: one player plays both, or two agree who touches the mouse. They set out from the fortress Loulon to light the beacons that have gone out, one after the other, as far as Constantinople. An expedition is made of rooms, with no walking between them, and ends at a beacon. In each room the heroes fight the room's enemies; when the fight ends they explore the room, take loot and go on to the next room. After the last room the heroes return to town and are upgraded. What gets in the way: enemies in ranks, abilities that work only from some ranks, and heroes that can fall. (owner; the last item is new)

| Row | Content |
|---|---|
| Fantasy | We light the fires again, so the City knows the border still stands. (owner) |
| Toy | Pushing, pulling and swapping the painted figures and seeing them hop, fall and burn. (new) |
| Seconds loop | In a round, every character acts once. A hero uses one of its 3 abilities or moves rank. (owner) |
| Minutes loop | One expedition: get ready, fight, take what is found, choose a door, back to town. (owner; getting ready: new) Both fallen: the same room again for one of the 3 flames they carry, or back to town. (new) |
| Days loop | The chain of lit fires grows toward Constantinople. (owner) Heroes are upgraded in town between expeditions. (owner) Each new fire brings a new hero. (new) |
| Mechanics | See part 2, core mechanics. |
| Dynamics | Break the enemies' order so that their strong abilities do not reach; keep our own order; choose who falls first. (new) |
| Kinds of fun | Challenge, fantasy, fellowship, discovery. Not expression, not pastime. (new) |
| Competence | Before the tap, what each enemy would lose blinks on its life; after it, the chain of fires grows. (new) |
| Autonomy | Which hero does what in a round, and which 3 items each has in his slots. |
| Relatedness | Two humans can play the party together, deciding each turn. |
| Mastery | Any pair of the 12 heroes; flames left under each fire, up to 3; the long road without end after the ninth fire. (new) |
| What would kill the fun | Fights that take long; enemies' turns that cannot be followed; a hurt pair that must repeat a fight it cannot win. (new) |
| Prototype must answer | Whether abilities tied to ranks are understood by the child. Whether three abilities per hero give real choices. Whether a round can be followed. (new) |

## 2. Full design

1. **Player role and fantasy.** The human or humans lead a party of two heroes of the Byzantine border who light its beacons again.
2. **Core loop.** Fight a room, explore it, go on; then town. (owner)
3. **Core mechanics.** (owner unless marked)
   - Two heroes, one screen. The game does not know or care how many humans play: one can play both heroes, two can share as they agree. Nothing ties a hero to a player.
   - No walking between rooms. An expedition is a series of rooms.
   - The scene is seen from the side, like a platformer. (owner; the exact look is open)
   - There is no stress mechanic.
   - In every round every character acts once, friendly and enemy. Nothing lets anyone act twice in a round; some abilities take a turn or a part of it away (stun, disable and the like), and enemies use them on the heroes in full: enemies are capable adversaries.
   - A fight is lost when both heroes have fallen.
   - A group of 4 enemies is all of one faction. Each family fights in groups chosen by hand, often with the same enemy twice or three times. (owner)
   - A hero has 3 abilities; an enemy has 2 or 3 (owner). All are used on their turn. No character has passives.
   - Items are the passives. An item never gives an ability. It does one or both of: raise a hero's basic numbers (life, damage and the like), or answer a moment of the fight ("being moved makes you hit"). Items play with every part of a battle. Nothing is worn: each hero has 3 item slots in a bar at the bottom of the screen; items stay with the hero and are changed freely in town. The bar's details: later.
   - Characters stand in ranks, which are line positions, 1 being the front: 2 on the heroes' side, 4 on the enemies' side, and a fight starts with all 4 enemy places filled. Every ability, of heroes and enemies, is tied to ranks both ways, as in Darkest Dungeon: FROM which ranks it can be used, and TO which ranks it reaches (of the other side, or of its own when it helps).
   - On its turn a hero or an enemy either uses an ability or moves to any rank of its side; moving takes the turn. An enemy moves to improve its position.
   - Moving into a taken place on one's own turn swaps the two who stand there. An ability that pushes, pulls or steps sends one through the line; the others close up and keep their order. (owner)
   - When someone falls, those behind step forward by themselves.
   - The enemies play as a team: at its turn an enemy does what is best for its whole group, counting on what the others can do after it. It is not shown beforehand.
   - Order in a round: every hero and enemy has an Alert, a basic number like health or damage, not one of its abilities. The highest acts first. Equal: the heroes before the enemies; still equal: the one nearer the front of its line.
   - Some abilities change ranks, of their own team (heroes or enemies) or of the opposite one. An ability can combine an action with changing ranks.
   - Critical hits exist and are luck: a hit may by chance be critical. 8 in a hundred, half as much again (new). Nothing else is left to chance.
   - A party of two is enough for every mechanic, also the ones that count allies or attacks.
   - Monsters leave loot. When a fight ends, the players explore the room. Every fallen enemy leaves a coin. The room then shows three things and the players take one, and one more for each danger of the room: a chest (one of three items), a jar (5 coins), a fountain (half of each hero's life), a candle stand (the first hit on each hero in the next fight does nothing), a basket (two supplies), a whetstone (+1 damage until the fire), a grave (an item and 5 coins for a quarter of the life), oil (one more flame for 5 coins), a feast (full life for 5 coins), an old master (a trick for a quarter of the life), a dare (6 coins, and the next room has one more danger). (new)
   - A win by the fifth round is swift and brings 3 more coins; after round 25 night falls and the fight is lost. The round is shown. (new)
   - Getting ready: the enemies already stand there. The heroes may change who stands in front and use one supply from the satchel (4 places). What it does shows at once. (new)
   - Each kind of place has one rule that holds for both sides: stones fall in the tower, nobody moves on the bridge, the spring heals, the first hit in the dark does nothing, everyone hits harder in the narrow streets. (new)
   - Dangers: how ready the enemies are (ambush, on guard, fury, thorns, hard skin, evil eye). Doors show the place, its rule, the family, the dangers and how much may be taken; one door is usually more dangerous and richer. Enemies' life and abilities never change. (new)
   - Items that belong together, worn by one hero or one each, give both heroes more. (new)
   - There are no bosses. After the last room of an expedition the heroes return to town and are upgraded: coins better an ability of a hero, each twice: stronger, or once a trick the ability also does. A market sells three items and three supplies, others after each expedition. (owner; how: new) Life is always what it is: no level, beacon or lesson changes it, for heroes or enemies. (owner)
   - Whoever lost a turn to a stun cannot be stunned until the end of the next round. (new)
   - Life carries over from room to room. A hero who fell in a won fight stands up with a third of his life. (new)
   - Every hero and enemy is built on one of the 12 Three Bases factions, and its abilities come from what that faction does. One hero and one family of 5 enemies from each faction is the aim. An enemy family is a group with a distinct identity and synergies. (owner)
4. **Objective and success.** Get through the rooms, light the beacon and go back to town; the whole game: light all nine. (owner)
5. **Level structure.** An expedition: rooms, then town. 3 rooms at the first beacons, 5 at the last; between rooms two doors show what waits there. The Kallikantzaroi can be met anywhere, the other families from their own beacon on. (new)

   | Beacon | Its enemies | The hero it brings |
   |---|---|---|
   | Loulon | Lamia and her brood | Maximou |
   | Argaios | Stoicheia | the Beauty |
   | Samos | Neraides | Kostantis |
   | Aigilon | vrykolakes | bearer of the veil |
   | Mamas | demons of the Ladder | monk |
   | Kyrizos | ogres | Symeon |
   | Mokilos | witches, Paulicians | master builder |
   | St Auxentius | Saracen raiders, the Rus | Hardrada |
   | Pharos | Hospitallers | |

   The first four heroes: Digenes, the healer, the skoutatos, Kallinikos. (new)
6. **Difficulty curve.** Each beacon brings one new family (the 7th and 8th two); enemies are the same at every beacon. (owner) They plan 3 of their own moves ahead, with the heroes' answers between. (owner)
7. **Game elements.** Heroes, enemies, ranks, abilities, loot, rooms, town. Pictures drawn in code in the manner of Byzantine wall painting; any can be replaced. (new)
8. **Player feedback.** The one who acts stands on gold light and swings; each result has its own burst and sound; lives and signs change at once; the order of turns is dots above the heads (owner); numbers and words rise from whoever is hit, healed or changed; the name of the ability stands above who acts. A tap on a character shows its abilities and states. All words are English. (owner)
9. **Failure, retry and recovery.** Both fallen: the same room starts again, both rested, for one flame; without a flame to spare back to town with all loot. Flames still carried at the beacon bring 3 coins each. Nothing won is lost. A grown-up can open every beacon. (new)
10. **Session length and replayability.** An expedition is 3 to 5 fights. Every step of an expedition is saved: a closed game goes on where it was; leaving by the arrow ends the expedition. After the ninth fire the long road: rooms without end, more dangers every third room, one flame, the farthest room is kept. (new)
- **Quantities.** Damage, healing, the size of a state and prices are numbers (owner: damage). Life is a bar without a number; coins lie in piles of five and bags of ten, in town with their number; the order of turns is dots above the heads: one acts next. (owner)
- **Screens, buttons, cues, voice lines, sounds:** map, town, room (`src/page.js`); no cues or voice lines yet (new); screens and buttons follow the Byzantine visual style.

## 3. Completeness check

1. First minute: the first beacon glows; tap it, tap the torch, and the first fight starts with Digenes and the healer.
2. Actions: each hero uses one of its 3 abilities or moves rank each round; the players explore rooms and upgrade in town. Part 2, core mechanics.
3. Rules for the result of each action: `design/`, `items.md`, numbers in `tools/units.txt`.
4. Objective: get through the rooms of an expedition and light its beacon. Part 2, objective.
5. Interesting decisions: which ability, from which rank, on which enemy rank; which find, which door, which lesson.
6. What goes wrong and recovery: part 2, failure.
7. Later levels: part 2, level structure.
8. Success, failure, cause and effect: part 2, player feedback.
9. Why another attempt: coins and items are kept, the next hero waits.
10. What to build: built; the rows marked "new" wait for the owner.

## 4. Prototype results

None yet.

## Heroes, enemies and items

Heroes and enemies: `design/`, made only through `tools/design.py`; stand-ins (`tools/bench.txt`) play for the factions he has not approved. Items: `items.md`, not accepted yet. The way they are made: `unit-design.md`.

Rules for abilities (owner, agreed); 1, 2 and 6 are for a character with more than one:
1. They do different kinds of things (for example not all heal, not all strike).
2. They are pieces of a synergy puzzle.
3. The ranks an ability works from and reaches never change.
4. An ability always does something by itself. It may hit harder on someone who is marked, burning, held, stunned, weakened, softened or slowed. (owner)
5. Stay close to the mechanics of Darkest Dungeon and games like it.
6. No strong and weak version: each ability is the useful one in a different situation.
7. The mechanics come first, from the Three Bases library and the rank games. The theme only gives the abilities their names; it is never the source of a mechanic.
8. No ability is there twice in the whole game, among heroes and enemies together. Plain hits (a hit and nothing else) do not count as repeats, but a faction has at most 2 of them; every other hit comes with an effect.
9. In a family no two enemies have the same role.

## Factions (owner)

One family of 5 enemies and one hero per faction. Where each comes from: `corpus/byzantine-border.md`.

| # | Faction | Enemies | Hero |
|---|---|---|---|
| 1 | Arcanists | witches with the Solomoniki | Kallinikos with the Greek fire |
| 2 | Menders | Knights Hospitaller | healer of the Agioi Anargyroi |
| 3 | Legion | Saracen raiders | Greek foot soldier (skoutatos) |
| 4 | Bastion | Paulicians of Tephrike | bearer of the veil of the Theotokos |
| 5 | Ascendants | demons of the Ladder | monk on the Ladder |
| 6 | Collision | man-shaped ogres (drakoi) | Digenes Akritas with his club |
| 7 | Thieves | Kallikantzaroi | the Beauty who robbed the drakos |
| 8 | Rotborn | vrykolakes, the undecayed dead | Kostantis, the Dead Brother |
| 9 | Reedstalkers | Neraides | Maximou, on foot |
| 10 | Frostborn | the Rus of Sviatoslav | Harald Hardrada |
| 11 | Devourers | Lamia and her brood | the master builder of Arta |
| 12 | Growers | Stoicheia | Symeon the Stylite |

Lamia's other 4 are found (new): Mormo and Gello, one kin with Lamia in the Suda and the scholia to Theocritus; Empousa, of the same class of beings; Akko, who frightens children in Plutarch.

Units of 7 from the named Kallikantzaroi: Mandrakoukos, Malaganas, Malaperdas, Kolovelonis, Stravolaimis or Kopsomesitis.

Rejected, never offer again (owner): the Apelatai and Philopappous, and for the Thieves anything from the akritic songs, the Telonia, Iconoclasts, sorcerers with lead idols, Neraides, train of Charos, Blues and Greens, Crusaders of 1204, relic thieves, Catalans, spies, tax collectors, the disguised man of the Castle, Theophilos, the silk monk, Symeon the Fool, Karagiozis, the Good Thief, the palace court, the Antichrist and his false prophets, the eight evil thoughts, the animals of the Byzantine tales, the demons of Psellos, Aesop, Kallo, Spanos, the Momogeros, the priest with the holy water, Kassiani, Theodora, Nasreddin Hodja, the Honoured Donkey and Poor Prodromos; Telonia as Arcanists; as Menders the Gelloudes, demons dressed as saints, the Gorgona, the mother of the Dead Brother and Irene (Menders heal and protect); the nine dead brothers (only their death is known); the serpent of the spring and the widow's child as Ascendants; Nereids and Maximou as Collision; Kallikantzaroi as Frostborn; Kyr Vorias and the cold months; ogres, the giant Crab, Strigla, Strigla's brother and the man who wagered with Charos as Devourers. Invented by Claude, so out: the exorcist, the gravedigger, the nurse who gives her strength, the camel hospital that cuts limbs.

## Open questions

The game is built with an answer to each; the owner confirms or changes them: loot, finds, town, rooms and doors, failure, showing amounts, the look (part 2, marked "new").
