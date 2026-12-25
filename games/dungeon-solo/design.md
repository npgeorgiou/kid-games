Status: draft

Working folder name `dungeon-solo`. The Greek name and the setting are open (Open questions).

Marks: **owner** = decided by the owner. **new** = suggestion, not decided. **open** = not decided.

## Sources

Read: `docs/design-rules.md` (all); `docs/brief.txt` parts 1, 2, 3, 5, 7; `docs/proposals.md` "What Tower Builder taught"; `docs/sounds.md`; `tools/ui-design/README.md` (all).
Researched: nothing; the setting is open.
Mechanic families for abilities: Three Bases (`docs/three-bases-source.md`), listed in the section "Mechanic families". Files read in the Three Bases clone: `factions/roster/work/kernel_factions.md` (KF), `factions/keyword-index.md` (KI), `factions/keyword-index-always.md` (KIA), `summary/06-units-general.txt`, `summary/09-card-design-rules.txt`. The card library queries were not needed.

## 1. Sheet

You stand on one tile of a 3x3 grid of tiles. Each step moves you onto the tile next to you: up, down, left or right, never diagonally. A step onto a monster starts a fight in which you and the monster hit each other at the same time. The tile you leave is at once filled with a random new tile. After a fixed number of kills the boss tile appears; killing it ends the level. What gets in the way: monsters hit back, your health runs out, and you cannot skip a tile you step on. (owner)

| Row | Content |
|---|---|
| Fantasy | open |
| Toy | open |
| Seconds loop | Step onto a neighbouring tile; it happens (fight, gold, healing, item); the tile you left is refilled. (owner) |
| Minutes loop | One level: steps and kills until the boss appears, then the boss fight; killing the boss ends the level. The run ends when health reaches 0. Retry: open (see Open questions). (owner) |
| Days loop | Gold carries to the next level, where items are bought before it starts; the score of a run is the gold collected. Progress across sessions: open. (owner) |
| Mechanics | See part 2, core mechanics. |
| Dynamics | open; found in the prototype. |
| Kinds of fun | open |
| Competence | open |
| Autonomy | Which neighbouring tile to step onto; which items to buy. (owner) |
| Relatedness | open |
| Mastery | A higher score, which is more gold collected. (owner) |
| What would kill the fun | open |
| Prototype must answer | How many kills before the boss feels right. Whether four sides give enough choice. Whether a fight where both hit at once is understood by the child. (new) |

Games this one takes after: `inspiration.md`.

Here there are no trap tiles (owner).

## 2. Full design

1. **Player role and fantasy.** One hero. The setting and who the hero is are open.
2. **Core loop.** Step, resolve the tile, refill. (owner)
3. **Core mechanics.** (owner unless marked)
   - The board is a 3x3 grid of tiles. There are no cards.
   - The hero stands on one tile. A step goes to a tile next to it: up, down, left or right. Diagonal steps do not exist.
   - The tile the hero leaves is refilled at once with a random tile. Nothing knows or shows which tile comes next. (owner)
   - A step onto a monster tile is a mutual strike: hero and tile strike each other at the same time, each losing health equal to the other's strength. The hero has 5 hearts and 5 armor; a hit takes armor first, then hearts; monsters have no armor. Armor tiles fill armor, potions fill hearts. (owner) If the monster survives, the hero does not move onto it. (owner)
   - Tried in the test version: no hearts; fists are both what one hits with and what one loses, at most 5, armor at most 5. (owner, on trial)
   - There are no trap tiles.
   - Tiles that hurt monsters when stepped on: powder keg (each touching monster loses 2 hearts), fireball (row and column lose 1), lightning (each touching monster and all joined to them lose 1). (owner; amounts new)
   - Each level has one monster family. (owner) A run has 12 levels, and items are hard to find. (owner) No weapon wears out. (owner)
   - The hero does not level up. The hero's health (hearts) and strength (fists) are on his own tile, as a monster's are; he is drawn nowhere else. (owner) His passive, his active item and his items are in one place: one column of slots at the left of the screen. (owner)
   - Some killed tiles drop an item. The sidebar holds three items, four for the Arcanists hero. An item gives a passive bonus, never an active; a tile works at once when stepped on. (owner) Tiles never move; they sit and wait. (owner)
   - Killed tiles pay gold. Gold carries to the next level; at the start of a level the hero buys items with it.
   - Every hero is built on one of the 12 Three Bases factions and has one passive and one active ability from it. (owner) Those two abilities are items: the hero's passive item and active item, always held, in the first two of five item slots; the other three slots are empty on level 1 and are not filled by the tests. (owner) Abilities of tiles and items are mechanic families from the same factions' kernels. The number of heroes is open; there are several.
   - The tile kinds and what each pays: open. (new, for the review: monster, healing, gold, item, boss)
4. **Objective and success.** Kill the boss to finish a level. (owner)
5. **Level structure.** The boss comes through the refill: after a fixed number of killed tiles, the next refilled tile is the boss and stays on the grid until killed. The number is found in play. Each level is harder than the one before: the random refill draws more dangerous tiles. (owner)
6. **Difficulty curve.** One new rule at a time: open.
7. **Game elements.** Hero, tiles, boss, items, gold, sidebar. Their pictures: open.
8. **Player feedback.** open
9. **Failure, retry and recovery.** The run ends when the hero's health reaches 0. What the player sees and how retry works: open.
10. **Session length and replayability.** open
- **Quantities.** Health, strength and gold are shown without numerals, by the rules in `docs/design-rules.md`: open.
- **Screens, buttons, cues, voice lines, sounds, period and place:** open.

## 3. Completeness check

1. First minute: open (needs the setting and tile kinds).
2. Actions: step onto a neighbouring tile; buy items at the start of a level. Part 2, core mechanics.
3. Rules for the result of each action: the mutual strike; the rest is open per tile kind.
4. Objective: kill the boss. Part 2, objective.
5. Interesting decisions: which neighbour to step onto; which items to buy. Depth: open.
6. What goes wrong and recovery: health reaches 0; recovery open.
7. Later levels: more dangerous refill. Part 2, level structure.
8. Success, failure, cause and effect: open.
9. Why another attempt: a higher gold score. Detail: open.
10. What to build: open until the rows above are filled.

## 4. Prototype results

A rough version (`dungeon-solo.html`) has one hero (the Frostborn row), the Legion family, healing tiles and the boss after 20 kills; no items, shop or gold. Life and strength of hero and monsters were set by simulating games. Not tested with the child yet.

## Mechanic families

Each row is taken from Three Bases, written in this game's terms; the source is the concept, mechanism or section in the file named. The hero table holds the owner's picks; the rest of the section is a suggestion until the owner says so. No numbers are taken; each game value is set in the prototype.

Left out: faction ideas that need cards, a hand, a deck, supply, lanes, dots, unit shapes, remains, summons or tokens. Faction ideas that grow a unit for good are adapted to "until the level ends", because the hero never levels up.

**Heroes** (one per faction; one passive and one active, from that faction's "Who they are", "Mechanisms" and "Kernel" in KF). Faction names are source labels only and are never used in the game.

Hero rules (marks: owner, or new for review):
1. The passive and the active do different kinds of things and help each other. A passive may depend on a condition. (owner)
2. Every stat is from 0 to 10. (owner)
3. A hero's stat is never only growing over a level, because the sidebar has no room to show it. A bonus comes from a state the player already sees (health, the tiles next to the hero), or from an effect on tiles or fights, or it resets (a streak). (new)
4. Each effect changes one thing: one stat, or health, or gold. (new)
5. Every fight is a step onto a tile, so "when the hero steps onto a tile" is not a trigger by itself. (new)
6. The active is one tap on the hero's button in the sidebar. It may cost health. It may need a tap on a tile. It works at once or on the next fight. Once per level. (new)
7. The only new tiles are the refill's fresh random tiles: no remains, no summons. (owner)
8. Nothing strikes twice and nothing gives items for free. Effects are small; their sizes are set in the prototype. (new)
9. A passive that stays on adds at most +2 to a stat. A streak (Legion) or health missing (Devourers) can add more, up to the limit of 10. (new)
10. A passive never takes away a monster's strike in a fight. An active may, once per level. (new)
11. The refill is random and decided only when it happens: nothing in the game knows or shows the next tile, so no ability can see, pick or use it. (owner)
12. A hit on a tile the hero did not step on is not struck back. A kill by it pays gold, and the killed tile is refilled as normal. (owner)
13. A monster keeps its damage until it dies. (owner)
14. A step onto a tile that is not a neighbour is a normal step: the fight follows and the cell the hero left is refilled. (owner)


The heroes, their stats, passives and actives are in `heroes.md` (copied from the game's hero table).

**Tiles and items.** Tiles never move; they sit and wait. (owner) The 11 monster families (3 units that interact and the boss on top, one family per faction, except that Rotborn and Devourers are one family; the units are made by the process), the rules for families, and the item list are in `enemy-item-options.md`. The tiles that are not monsters (healing, gold and item tiles): open.

## Suggestions (new, not decided)

- Every monster tile pays when killed (gold, healing or an item); a harder tile pays more.
- A rule gives each tile its strength and health by what it pays and what its ability is worth, as Three Bases does for units (`docs/three-bases-source.md`, the stat budget).

## Open questions

0. Which stats the Collision passive adds on an edge (the owner wrote "+ stats"; one stat per effect, and Ascendants already has strength on edges).
1. Setting and period (one Greek period and region), the Greek name of the game, and who the hero is.
2. How the sidebar shows health, strength, gold and items without numerals.
3. The monsters: the design rules say conflict is abstract and not frightening, so how a monster looks and what "kill" looks like.
4. The run ends at health 0: the design rules say failure is informative, retry is immediate and unrelated progress is never erased. What a retry keeps.
5. Whether a parent override applies (the rules require one for level unlocks).
6. Number of kills before the boss: 20 (owner).
7. The heroes are chosen; Collision's passive is open (item 0).
8. What each tile pays, and what items cost.
9. The idea, the fantasy and the look of the game.
10. The sizes of every monster and item value are set in the prototype.
