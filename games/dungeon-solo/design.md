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

## 2. Full design

1. **Player role and fantasy.** One hero. The setting and who the hero is are open.
2. **Core loop.** Step, resolve the tile, refill. (owner)
3. **Core mechanics.** (owner unless marked)
   - The board is a 3x3 grid of tiles. There are no cards.
   - The hero stands on one tile. A step goes to a tile next to it: up, down, left or right. Diagonal steps do not exist.
   - The tile the hero leaves is refilled at once with a random tile.
   - A step onto a monster tile is a mutual strike: hero and tile strike each other at the same time, each with its own strength against the other's defence.
   - There are no trap tiles.
   - The hero does not level up. The hero's strength, defence, health and items are shown in a sidebar; how they are shown without numerals is open.
   - Some killed tiles drop an item. The sidebar holds three items.
   - Killed tiles pay gold. Gold carries to the next level; at the start of a level the hero buys items with it.
   - Every hero is built on one of the 12 Three Bases factions and has one passive and one active ability from it. (owner) Abilities of tiles and items are mechanic families from the same factions' kernels. The number of heroes is open; there are several.
   - The tile kinds and what each pays: open. (new, for the review: monster, healing, gold, item, boss)
4. **Objective and success.** Kill the boss to finish a level. (owner)
5. **Level structure.** The boss comes through the refill: after a fixed number of killed tiles, the next refilled tile is the boss and stays on the grid until killed. The number is found in play. Each level is harder than the one before: the random refill draws more dangerous tiles. (owner)
6. **Difficulty curve.** One new rule at a time: open.
7. **Game elements.** Hero, tiles, boss, items, gold, sidebar. Their pictures: open.
8. **Player feedback.** open
9. **Failure, retry and recovery.** The run ends when the hero's health reaches 0. What the player sees and how retry works: open.
10. **Session length and replayability.** open
- **Quantities.** Health, strength, defence and gold are shown without numerals, by the rules in `docs/design-rules.md`: open.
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

None yet.

## Mechanic families (new, not decided)

Each row is taken from Three Bases, written in this game's terms; the source is the concept, mechanism or section in the file named. Which rows go into the game: open (Open questions 7, 8 and 10). No numbers are taken; each game value is set in the prototype.

Left out: faction ideas that need cards, a hand, a deck, supply, lanes, dots or unit shapes (draw cards, discard, supply, row bonuses). Faction ideas that grow a unit for good are adapted to "until the level ends", because the hero never levels up.

**Heroes** (one per faction; each has one passive and one active ability, both from that faction's "Who they are", "Mechanisms" and "Kernel" in KF)

Passive: always holds, or fires by itself at its trigger. Active: the player uses it by choice; when and how often: open. Faction names are source labels only and are never used in the game.

Hero rules (owner):
1. The passive and the active of a hero do different kinds of things (for example not both heal, not both add strength).
2. They help each other: the active feeds the passive, or the passive makes the active worth more. The "Help" column says how.
3. A passive may depend on a condition (the hero's state or the grid), not only hold all the time.

| Faction | Passive | Active | Help |
|---|---|---|---|
| Arcanists | The strike right after using an item has more strength. (Chain) | An item in the sidebar is copied into a free slot. (Twins: copy cards; create new cards) | More items mean more chances for the chain bonus. |
| Menders | Whenever the hero is healed, a neighbouring tile takes a small fixed damage. (Mending triggers) | The hero heals; healing beyond full becomes a guard. (Overheal: restore health) | Each use of the active also hurts a tile. |
| Legion | Strength rises with each kill in a row until a step is not a kill. (Momentum; the reset is open) | If the next strike kills, the hero strikes a neighbouring tile again without stepping. (Rampage) | The extra kill adds to the row of kills. |
| Bastion | Each step taken with no damage gives defence until the level ends. (Unbroken) | The next fight is struck with defence instead of strength. (Brace) | The passive builds defence; the active turns it into damage. |
| Ascendants | Each kill, or damage survived, gives strength until the level ends, not for good. (Veteran, adapted: the hero never levels up) | A strike on a tile in the hero's row or column, without stepping. (Far Reach: ranged attack) | A ranged kill grows strength without a hit taken. |
| Collision | A shove that damages two tiles pays gold. (Push draw, adapted) | Push a neighbouring tile into the next one; both take damage equal to the hero's strength. (Shove, Collision) | The shove is what earns the passive's pay. |
| Thieves | A kill pays more gold when the tile was shown in advance. (Fence, adapted) | Shows the next tiles that will fill the grid. (Foresight) | The player steps toward the shown tiles it wants to kill. |
| Rotborn | Strength rises by 1 for each tile on the grid that is weakened. (Grows again and again) | A chosen tile loses strength for good. (Blight, stat loss) | Each use of the active grows the hero. |
| Reedstalkers | The hero strikes a marked tile twice. (Attack more than once) | A mark on a tile: it loses health at each step of the hero. (Damage over time) | The mark makes the double strike possible. |
| Frostborn | The hero heals a little at each step while a tile is frozen. (Heal every turn) | A chosen neighbouring tile deals no damage until it is killed. (Attack set to 0) | The frozen tile turns on the healing. |
| Devourers | Once per level the hero comes back from a deadly hit. (Bring back dead units) | The hero gives up health; the next strike has double strength. (Sacrifice, double or multiply stats) | The comeback covers the risk of giving up health. |
| Growers | Strength and defence +1 for each tile next to the hero that cannot move. (Foundations) | Chosen tiles cannot move or swap until they are killed. (Lock) | The active makes the tiles the passive counts. |

**Tiles** (monsters, and the other kinds)

| Family | In this game | Source |
|---|---|---|
| Lifesteal / drain | The damage a monster deals heals it. | as above |
| Strike back when attacked | A monster hurts the hero when the hero strikes it. | as above |
| Absorb one hit | A monster's first hit taken is stopped. | as above |
| Grows again and again | A monster gets stronger at each step it stays. | KF concept "Grows again and again" |
| Act the turn it arrives | A monster hits the hero as it appears in a refill. | KF "Concepts no faction has" |
| Make a unit weaker / stat loss | A hit lowers the hero's strength for the next fight. | KF concepts "Make a unit weaker", "Stat loss" |
| Damage over time | A mark on the hero: it loses a little health at each step until healed. | KF concept "Damage over time"; KIA "lasting effects on an enemy" |
| Attack set to 0 / can't attack | A tile that never strikes (healing, gold, item tiles). | KF concepts "Attack set to 0", "Can't attack" |
| Swap positions / move units | A tile swaps places with a neighbour at its trigger. | KF concepts "Swap positions", "Move enemy units"; KI "When I move" |
| Damage when it dies | A killed tile hurts the hero by a fixed amount. | KI "When I die, or an ally dies" |
| Restore health / gain resources / steal | Healing tile; gold tile; a tile that takes gold. | KF concepts "Restore health", "Gain resources", "Steal from the opponent" |

**Items**

| Family | In this game | Source |
|---|---|---|
| Restore health | Heals the hero once. | KF concept "Restore health" |
| Absorb one hit | A guard that stops the next hit. | as above |
| Cheat death | Once, the hero survives a deadly hit. | as above |
| Temporary bonus | Strength or defence until the level ends. | as above |
| Double or multiply stats | The next strike has double strength. | KF concept "Double or multiply stats" |
| Ignore armour or defence | The next strike ignores the tile's defence. | KF "Concepts no faction has"; KI "When I attack or strike" |
| Any damage kills | The next strike kills any tile. | KF "Concepts no faction has"; KI "When I attack or strike" |
| Destroy outright | Removes a chosen tile; it is refilled. | KF concept "Destroy outright" |
| Swap positions | Swaps two tiles. | as above |
| Attack set to 0 | A chosen tile cannot strike until killed. | as above; KIA "lasting effects on an enemy" |
| Board wipe | Every tile except the hero's is replaced. | KF concept "Board wipe" |
| Reuse | The item can be used once more. | KF "Concepts no faction has" ("Reuse my cards", "Ready a used unit again") |

When an item is used (at once on pickup, or by touch at a chosen moment): open.

## Suggestions (new, not decided)

- Every monster tile pays when killed (gold, healing or an item); a harder tile pays more.
- A tile ability can fire when the hero steps onto it, when it is killed, when it appears in a refill, or after each step of the hero.
- A tile ability can hurt the hero by a fixed amount, heal the hero, give gold, give the hero a guard that stops the next hit, swap places with a neighbouring tile, or lower the hero's strength for the next fight.
- A rule gives each tile its strength and defence by what it pays and what its ability is worth, as Three Bases does for units (`docs/three-bases-source.md`, the stat budget).

## Open questions

1. Setting and period (one Greek period and region), the Greek name of the game, and who the hero is.
2. How the sidebar shows health, strength, defence, gold and items without numerals.
3. The monsters: the design rules say conflict is abstract and not frightening, so how a monster looks and what "kill" looks like.
4. The run ends at health 0: the design rules say failure is informative, retry is immediate and unrelated progress is never erased. What a retry keeps.
5. Whether a parent override applies (the rules require one for level unlocks).
6. Number of kills before the boss.
7. The heroes: how many and what each does.
8. The tile kinds, what each pays, and what items do and cost.
9. The idea, the fantasy and the look of the game.
10. Which families in "Mechanic families" go into the game, and when an item is used.
