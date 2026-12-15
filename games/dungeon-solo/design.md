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
   - Some killed tiles drop an item. The sidebar holds three items. An item gives a passive bonus, or an active ability used once per level. (owner) Tiles never move; they sit and wait. (owner)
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

Left out: faction ideas that need cards, a hand, a deck, supply, lanes, dots, unit shapes, remains, summons or tokens. Faction ideas that grow a unit for good are adapted to "until the level ends", because the hero never levels up.

**Heroes** (one per faction; one passive and one active, from that faction's "Who they are", "Mechanisms" and "Kernel" in KF). Faction names are source labels only and are never used in the game.

Hero rules (marks: owner, or new for review):
1. The passive and the active do different kinds of things and help each other. A passive may depend on a condition. (owner)
2. Every stat is from 0 to 10. (owner)
3. A hero's stat is never only growing over a level, because the sidebar has no room to show it. A bonus comes from a state the player already sees (health, the tiles next to the hero), or from an effect on tiles or fights, or it resets (a streak). (new)
4. Each effect changes one thing: one stat, or health, or gold. (new)
5. Every fight is a step onto a tile, so "when the hero steps onto a tile" is not a trigger by itself. (new)
6. The active is one tap on the hero's button in the sidebar. It may cost health. It may need a tap on a tile. It works at once or on the next fight. Once per level, like an item's active. (new)
7. The only new tiles are the refill's fresh random tiles: no remains, no summons. (owner)
8. Nothing strikes twice and nothing gives items for free. Effects are small; their sizes are set in the prototype. (new)

| Faction | Passive | Active | Help |
|---|---|---|---|
| Arcanists | Items cost 1 less in the shop. (Focus: cards cost less) | The last active item used this level can be used once more. (Reprise) | Cheaper items mean more items to reuse. |
| Menders | Whenever the hero is healed, every tile next to it takes a little damage. (Mending triggers) | The hero heals. (Restore health) | The heal also hurts the neighbours. |
| Legion | Strength rises with each kill in a row until a step is not a kill. (Momentum; the reset is open) | If the next strike kills, the hero strikes a neighbouring tile again without stepping. (Rampage) | The extra kill adds to the row of kills. |
| Bastion | The hero strikes with its defence instead of its strength. (Brace) | The next hit on the hero is absorbed. (Absorb one hit) | Defence is its damage, and the guard keeps it alive. |
| Ascendants | +1 strength while the hero's health is full. (Nurture: growth while protected) | The hero strikes a chosen tile in its row or column from afar; the tile does not strike back. (Far Reach: ranged attack) | A strike from afar keeps the health full, so the bonus stays. |
| Collision | When the hero fights a tile, the tile behind it in line takes a little damage. With no tile behind: nothing. (Impact) | The hero shoves a chosen neighbouring tile into the cell behind it: both tiles take damage equal to the hero's strength, and the hero is not hit. (Shove, Collision) | Both damage two tiles; the shove does it without a fight. |
| Thieves | The hero strikes first: a monster that dies from the hero's strike deals no damage. (Stealth: enemies cannot attack until I attack) | The hero jumps to any chosen tile and fights it, with extra damage. (Infiltrate: placed anywhere in the enemy camp, extra damage from behind) | The jump picks a tile the hero can kill in one strike, so it takes no damage. |
| Rotborn | Every tile on the grid has 1 less strength. (Blight: sours the enemy's soil) | The hero loses health; a chosen tile is destroyed at once. Whether it pays gold: open. (Sacrifice my own units, Destroy outright) | Weaker tiles make the health cost safer. |
| Reedstalkers | A tile that takes damage from the hero and survives loses 1 strength for the level. (Make a unit weaker) | Every tile next to the hero takes a little damage. (Damage to many at once) | One tap weakens every neighbour that survives. |
| Frostborn | The hero heals a little at each step. (Heal every turn) | The next monster the hero fights deals no damage. (Attack set to 0) | A fight with no damage leaves the healing ahead. |
| Devourers | +1 strength for each point of health missing. (Sacrifice, multiply stats) | The hero loses health; its strength doubles for the next fight. (Sacrifice, double or multiply stats) | Lost health raises both the passive and the doubled strength. |
| Growers | +1 defence for each tile next to the hero. (Foundations) | The hero's defence doubles for the next fight. (Double or multiply stats) | A hero in the middle (4 neighbours) has more to double than one in a corner (2). |

**Tiles** (monsters, and the other kinds). Tiles never move; they sit and wait. (owner)

| Family | In this game | Source |
|---|---|---|
| Lifesteal / drain | The damage a monster deals heals it. | KF "Lifesteal / drain" |
| Strike back when attacked | A monster hurts the hero when the hero strikes it. | KF "Concepts no faction has"; KI "When I'm attacked, or hit and survive" |
| Absorb one hit | A monster's first hit taken is stopped. | KF "Absorb one hit" |
| Grows again and again | A monster gets stronger at each step it stays on the grid. | KF "Grows again and again" |
| Make a unit weaker / stat loss | A hit lowers the hero's strength until the level ends. | KF "Make a unit weaker", "Stat loss" |
| Damage when it dies | A killed tile hurts the hero by a fixed amount. | KI "When I die, or an ally dies" |
| Attack set to 0 / can't attack | A tile that never strikes (healing, gold, item tiles). | KF "Attack set to 0", "Can't attack" |
| Restore health / gain resources / steal | Healing tile; gold tile; a tile that takes gold. | KF "Restore health", "Gain resources", "Steal from the opponent" |

Taken out because tiles sit and wait, and there are no marks: swap positions, act the turn it arrives, damage over time.

**Items.** An item gives a passive bonus, or an active ability that can be used once per level. (owner) Each row below says which.

| Family | Kind | In this game | Source |
|---|---|---|---|
| Take less damage | Passive | Each hit on the hero deals less. | KF "Take less damage" |
| Heal every turn | Passive | The hero heals a little at each step. | KF "Heal every turn" |
| Lifesteal / drain | Passive | Damage the hero deals heals it. | KF "Lifesteal / drain" |
| Attack gain / defence gain | Passive | The hero has more strength, or more defence. | KF "Attack gain", "Defence gain" |
| Restore health | Active | Heals the hero. | KF "Restore health" |
| Absorb one hit | Active | A guard stops the next hit on the hero. | KF "Absorb one hit" |
| Cheat death | Active | The hero survives one deadly hit. | KF "Cheat death" |
| Double or multiply stats | Active | The next strike has double strength. | KF "Double or multiply stats" |
| Ignore armour or defence | Active | The next strike ignores the tile's defence. | KF "Concepts no faction has" |
| Any damage kills | Active | The next strike kills any tile. | KF "Concepts no faction has" |
| Destroy outright | Active | The next monster the hero steps onto is destroyed at once. | KF "Destroy outright" |
| Attack set to 0 | Active | The next monster the hero fights deals no damage. | KF "Attack set to 0" |
| Board wipe | Active | Every tile except the hero's is replaced. | KF "Board wipe" |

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
10. Which families in "Mechanic families" go into the game, and when and how often a hero's active ability is used.
