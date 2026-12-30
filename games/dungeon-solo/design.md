Status: draft

Working folder name `dungeon-solo`. The Greek name and the setting are open (Open questions).

Marks: **owner** = decided by the owner. **new** = suggestion, not decided. **open** = not decided.

## Sources

Read: `docs/design-rules.md` (all); `docs/brief.txt` parts 1, 2, 3, 5, 7; `docs/proposals.md` "What Tower Builder taught"; `docs/sounds.md`; `tools/ui-design/README.md` (all).
Researched: nothing; the setting is open.
Mechanic families for abilities: Three Bases (`docs/three-bases-source.md`), listed in the section "Mechanic families". Files read in the Three Bases clone: `factions/roster/work/kernel_factions.md` (KF), `factions/keyword-index.md` (KI), `factions/keyword-index-always.md` (KIA), `summary/06-units-general.txt`, `summary/09-card-design-rules.txt`. The card library queries were not needed.

## 1. Sheet

You stand on one tile of a 3x3 grid of tiles. Each step moves you onto the tile next to you: up, down, left or right, never diagonally. A step onto a monster starts a fight in which you and the monster hit each other at the same time. The tile you leave is at once filled with a random new tile. After 20 kills the boss comes; the level is won when no enemy is left. What gets in the way: monsters hit back, your fists run out, and you cannot skip a tile you step on. (owner)

| Row | Content |
|---|---|
| Fantasy | open |
| Toy | open |
| Seconds loop | Step onto a neighbouring tile; it happens (fight, gold, healing, item); the tile you left is refilled. (owner) |
| Minutes loop | One level: steps and kills until the boss comes; the level is won when no enemy is left. The run ends when his fists reach 0. (owner) |
| Days loop | See "The journey". |
| Mechanics | See part 2, core mechanics. |
| Dynamics | open; found in the prototype. |
| Kinds of fun | open |
| Competence | open |
| Autonomy | Which neighbouring tile to step onto; which items to buy. (owner) |
| Relatedness | open |
| Mastery | Finishing the journeys of all heroes. |
| What would kill the fun | open |
| Prototype must answer | Whether four sides give enough choice. Whether a fight where both hit at once is understood by the child. (new) |

Games this one takes after: `inspiration.md`.

Here there are no trap tiles (owner).

## 2. Full design

1. **Player role and fantasy.** One hero. The setting and who the hero is are open.
2. **Core loop.** Step, resolve the tile, refill. (owner)
3. **Core mechanics.** (owner unless marked)
   - The board is a 3x3 grid of tiles. There are no cards.
   - The hero stands on one tile. A step goes to a tile next to it: up, down, left or right. Diagonal steps do not exist.
   - The tile the hero leaves is refilled at once with a random tile. Nothing knows or shows which tile comes next. (owner)
   - A step onto a monster tile is a mutual strike: hero and tile strike each other at the same time, each losing as many fists as the other has. Fists are both what one hits with and what one loses. Every hero starts with 5 fists and 5 armor; a hit takes armor first, then fists; monsters have no armor, the boss has 5. Armor tiles fill armor, healing tiles fill fists. (owner) If the monster survives, the hero does not move onto it. (owner)
   - There are no trap tiles.
   - Tiles that hurt monsters when stepped on: powder keg (each touching monster), fireball (the line it points along), lightning (each touching monster and all joined to them), knife (the monster it points at), dynamite (every monster). Their amounts are in `tools/lab/numbers.json`. (owner)
   - Cheese gives fists past the limit. A protection potion: nothing hurts the hero until time has passed 3 times. An unholy gem: each monster touching it gets 2 fists. An overdrive generator: each touching tile has 2 more on its number for as long as it stands. (owner)
   - All other tiles in their own words: `tools/lab/tips.json`.
   - Each level has one monster family. (owner) No weapon wears out. (owner)
   - The hero does not level up. The hero's fists and armor are on his own tile, as a monster's are; he is drawn nowhere else. (owner) His passive, his active item and his items are in one place: one column of slots at the left of the screen. (owner)
   - Every hero is built on one of the 12 Three Bases factions and has one passive and one active ability from it. (owner) Those two abilities are items only he has, always held. (owner) Abilities of tiles and items are mechanic families from the same factions' kernels. The number of heroes is open; there are several.
   - The tile kinds and what each pays: open. (new, for the review: monster, healing, gold, item, boss)
4. **Objective and success.** The boss has come and no enemy is left. (owner)
5. **Level structure.** The boss comes through the refill: after 20 kills the next refilled tile is the boss. Each level is harder than the one before: the random refill draws more dangerous tiles. (owner)
6. **Difficulty curve.** One new rule at a time: open.
7. **Game elements.** Hero, tiles, boss, items, gold, sidebar. Their pictures: open.
8. **Player feedback.** open
9. **Failure, retry and recovery.** The run ends when the hero's fists reach 0; he gets no gold and plays the same battle again. (owner)
10. **Session length and replayability.** open
- **Quantities.** Health, strength and gold are shown without numerals, by the rules in `docs/design-rules.md`: open.
- **Screens, buttons, cues, voice lines, sounds, period and place:** open.

## 3. Completeness check

1. First minute: open (needs the setting and tile kinds).
2. Actions: step onto a neighbouring tile; buy and carry items. "The journey"; part 2, core mechanics.
3. Rules for the result of each action: the mutual strike; the rest is open per tile kind.
4. Objective: no enemy left after the boss has come. Part 2, objective.
5. Interesting decisions: which neighbour to step onto; which items to buy. Depth: open.
6. What goes wrong and recovery: fists reach 0; part 2, failure.
7. Later levels: more dangerous refill. Part 2, level structure.
8. Success, failure, cause and effect: open.
9. Why another attempt: the next battle, and gold for an item. "The journey".
10. What to build: open until the rows above are filled.

## 4. The journey

(owner, on trial)
- He picks a hero and starts a journey of 9 battles, free, one against each family but the neutrals. They go from the easiest to the hardest for that hero, as measured. A battle must be won to go to the next; a lost one is played again.
- Only a won battle pays: the gold collected in it. Kills pay none.
- Before any battle he buys items and puts them on or takes them off, at most 4 besides the hero's own two abilities.
- Gold and bought items are shared by all heroes. He can go to another hero's journey at any point.
- A finished journey puts that hero's two abilities in the shop. It can be started again.

Set by Claude, open to change: every item costs the same, 5 gold, changeable in the shop; Hexer turns off and Warden freezes the items too.

## Mechanic families

Each row is taken from Three Bases, written in this game's terms; the source is the concept, mechanism or section in the file named. The hero table holds the owner's picks; the rest of the section is a suggestion until the owner says so. No numbers are taken; each game value is set in the prototype.

Left out: faction ideas that need cards, a hand, a deck, supply, lanes, dots, unit shapes, remains, summons or tokens. Faction ideas that grow a unit for good are adapted to "until the level ends", because the hero never levels up.

**Heroes** (one per faction; one passive and one active, from that faction's "Who they are", "Mechanisms" and "Kernel" in KF). Faction names are source labels only and are never used in the game.

Hero rules (marks: owner, or new for review):
1. The passive and the active do different kinds of things and help each other. A passive may depend on a condition. (owner)
2. Fists and armor stop at 5, except where a hero's own words say otherwise. (owner)
3. A hero's stat is never only growing over a level, because the sidebar has no room to show it. A bonus comes from a state the player already sees (health, the tiles next to the hero), or from an effect on tiles or fights, or it resets (a streak). (new)
4. Each effect changes one thing: one stat, or health, or gold. (new)
5. Every fight is a step onto a tile, so "when the hero steps onto a tile" is not a trigger by itself. (new)
6. The active is one tap on the hero's button in the sidebar. It may cost health. It may need a tap on a tile. One use at the start, one more from every 10 kills and every shrine. (owner)
7. The only new tiles are the refill's fresh random tiles: no remains, no summons. (owner)
8. Nothing strikes twice and nothing gives items for free. Effects are small. (new)
9. A passive that stays on adds at most +2 to a stat; Legion's may add more. (new)
10. A passive never takes away a monster's strike in a fight. An active may. (new)
11. The refill is random and decided only when it happens: nothing in the game knows or shows the next tile, so no ability can see, pick or use it. (owner)
12. A hit on a tile the hero did not step on is not struck back. The killed tile is refilled as normal. (owner)
13. A monster keeps its damage until it dies. (owner)
14. A step onto a tile that is not a neighbour is a normal step: the fight follows and the cell the hero left is refilled. (owner)


The heroes, their passives and abilities are the table HEROES in `tools/lab/engine.js`.

**Tiles and items.** Tiles never move; they sit and wait. (owner) The 11 monster families (3 units that interact and the boss on top, one family per faction, except that Rotborn and Devourers are one family; the units are made by the process), the rules for families, and the item list are in `enemy-item-options.md`. The tiles that are not monsters (healing, gold and item tiles): open.

## Suggestions (new, not decided)

- A rule gives each tile its strength and health by what it pays and what its ability is worth, as Three Bases does for units (`docs/three-bases-source.md`, the stat budget).

## Open questions

1. Setting and period (one Greek period and region), the Greek name of the game, and who the hero is.
2. How the sidebar shows gold and items without numerals.
3. The monsters: the design rules say conflict is abstract and not frightening, so how a monster looks and what "kill" looks like.
4. Whether a parent override applies (the rules require one for level unlocks).
5. The idea, the fantasy and the look of the game.
