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
   - The tile the hero leaves is refilled at once with a random tile. Nothing knows or shows which tile comes next. (owner)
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
9. A passive that stays on adds at most +2 to a stat. A streak (Legion) or health missing (Devourers) can add more, up to the limit of 10. (new)
10. A passive never takes away a monster's strike in a fight. An active may, once per level. (new)
11. The refill is random and decided only when it happens: nothing in the game knows or shows the next tile, so no ability can see, pick or use it. (owner)
12. A hit on a tile the hero did not step on is not struck back. A kill by it pays gold, and the killed tile is refilled as normal. (owner)
13. A monster keeps its damage until it dies. (owner)
14. A step onto a tile that is not a neighbour is a normal step: the fight follows and the cell the hero left is refilled. (owner)

The "Idea" column is the faction's one-line idea from KF. The last column is what the card library says: for the concepts of the faction's kernel, the keywords that the cards with the concept also carry, compared with the average of their game (`library/cards_db/keyword_lift.py` in Three Bases; all results in `docs/three-bases-keyword-lift.md`). Games not in the library are read for ideas only.

| Faction | Idea | Passive | Active | Help | Keywords the concept's cards also carry (x = how many times more often than the game average) |
|---|---|---|---|---|---|
| Arcanists | Spell engines; spells get cheaper, stronger, copied and repeated. | +1 item slot: the sidebar holds one more item. | The last active item used this level can be used once more. | A fourth item is often an active, and the refresh uses it again. | Cost reduction: Piltover & Zaun 19%. Repeat trigger: Defect 35%. |
| Menders | Units refuse to die and grow tougher from healing; every restore also hurts the enemy. | Whenever the hero is healed, every tile next to it takes a little damage. (Mending triggers) | The hero heals. (Restore health) | The heal also hurts the neighbours. | Heal: Awoken 27%, Shadowfen 24%. Lifesteal: Shadowfen 21%. |
| Legion | Many cheap bodies that are strong together. | Strength rises with each kill in a row until a step is not a kill. (Momentum; the reset is open) | If the next strike kills, the hero strikes a neighbouring tile again without stepping. (Rampage) | The extra kill adds to the row of kills. | Buff: Noxus 64%, Freljord 61%. |
| Bastion | You can't break through it, and trying hurts. | Each hit on the hero deals 1 less. | The next fight is struck with the hero's defence instead of its strength. | The less-damage keeps the hero alive, and its defence is also its damage. | Damage reduction and shield: Scoiatael 67%, R.S.T. Corporation 33%. Defence gain: Northern Realms 56%. |
| Ascendants | Units grow while protected and step forward when they are big. | +1 strength while the hero stands on an edge tile, +2 on a corner tile, nothing in the middle. | Tap a monster in the hero's row or column that is not next to it: the hero strikes it from where it stands and it does not strike back. | Edges and corners give the bonus and give long lines for the far strike. | Permanent growth: Monster 25%, Wurmkin 19%. Shield: Umbra 15%. |
| Collision | Shoves enemies into each other, where they take damage. | +stats while the hero stands on an edge of the grid. (owner: "+ stats when on the edges") | Tap a neighbouring monster that has another monster behind it in line: both take damage equal to the hero's strength; the hero is not hit. | Two tiles take damage at once. | Forced movement: Archive, Inc. 67%, Ironclad 24%. |
| Thieves | Plays with the enemy's resources: hand, deck, units and camp. | Every kill pays 1 more gold. | The hero steps onto any chosen tile, not only a neighbour; a fight follows as usual. | The step reaches a rich tile, and the kill there pays more. | Information: Syndicate/Nilfgaard 33%. Strike first and backstab: Ionia 14%, Piltover & Zaun 16%; Songhai Empire's top keyword is Backstab 9%. |
| Rotborn | Masses spread through the camp and the enemy starves. | Every tile on the grid has 1 less strength. (Blight: sours the enemy's soil) | The hero loses health; a chosen tile is destroyed at once. Whether it pays gold: open. (Sacrifice my own units, Destroy outright) | Weaker tiles make the health cost safer. | Sacrifice: Umbra 26%, Melting Remnant 26%. Debuff: Stygian Guard 39%. |
| Reedstalkers | Sweeps whole banks of enemies, weakening them. | +1 strength against a monster that has no other monster next to it. | The hero hits every monster in its row once, without stepping; they do not strike back. | The sweep thins the row, and the lone survivors are easy prey. | Debuff: Stygian Guard 39%, Silent 17%. Area damage: Stygian Guard 39%, Awoken 24%. |
| Frostborn | Freezes enemies so they deal no damage and mends in the cold. | The hero heals a little at each step. (Heal every turn) | The next monster the hero fights deals no damage. (Attack set to 0) | A fight with no damage leaves the healing ahead. | Attack set to 0: Freljord 13%. Regeneration: Freljord 12%, Awoken 10%. |
| Devourers | Sacrifices its own, multiplies the rest, banishes enemies. | +1 strength for each point of health missing. (Sacrifice, multiply stats) | The hero loses health; its strength doubles for the next fight. (Sacrifice, double or multiply stats) | Lost health raises both the passive and the doubled strength. | Sacrifice: Syndicate/Monster 33%, Umbra 26%. Permanent growth: Monster 25%. |
| Growers | Strengthens and toughens its units; the foes in front of them are rooted. | +1 defence while 3 or more tiles are next to the hero (everywhere but a corner). (Foundations: bonus for each immobile neighbour, capped by rule 9) | The hero's defence doubles for the next fight. (Double or multiply stats) | The doubled defence is what the passive built. | Defence gain: Northern Realms 56%, Monster 50%, Faeria Green 49% (its top keywords Taunt 11%, Dash 10%). |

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

0. Whether the sidebar has room for a fourth item (Arcanists). Which stats the Collision passive adds on an edge (the owner wrote "+ stats"; one stat per effect, and Ascendants already has strength on edges).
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
