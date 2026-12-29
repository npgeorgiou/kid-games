# Enemies and items (dungeon-solo)

Monster families are chosen by the owner; built from each faction's idea and mechanisms in `kernel_factions.md` (Three Bases). Rules 1-14 in `design.md` hold: tiles never move, no marks, no summons, nobody knows the next tile, every effect changes one thing.

A hero or a monster has only fists: he hits with them and loses them. Both hit at the same time, each with the fists it had; the hero loses armor first. Monsters have no armor.

## Rules for families

1. A family is written in this order: its idea (the theme), what it does (its mechanics), then each monster and how it works with the others and against the hero. (owner)
2. A family is 3 units that interact, with the boss on top; the interactions are mechanical and coded, and the lab finds the strongest ones. The abilities help each other, make the hero's life hard, or build a trap on the grid. (owner)
3. The hero rules 1-14 hold for tiles: tiles never move and nothing pushes them (only the hero moves, and Collision's swap is his tap), no marks, no summons except by rule 13 and the units of the owner's list that put units on the board, no remains, nobody sees or picks the next tile except by rule 13; a monster keeps its damage until it dies. (owner)
4. An ability can change: the tile's own stat or health, the hero's stat or health, or the hero's passive item or active item.
5. The hero's fists and armor and a monster's fists stop at 5; the boss starts at 5 and stops at 7. A hero's bonus fists only hit.
6. The hero's ability gets one more use from every 10 counted kills and every shrine, so an ability never counts it as a repeating trigger; at most it reads "the hero has used its active". (owner)
7. A trigger is something the child can see on the grid or in the sidebar: neighbours, edge, middle, a kill, a death, a stat, the hero's health.
8. A monster that takes from the hero's stats does it as an aura: only while it is alive. Stat losses never come back by themselves.
9. In every team at least one monster can be answered by a hero tool (a far strike, a kill, an item), and at least two monsters work through their neighbours or through their presence on the board.
10. The boss has only a passive, bigger stats, and works with any remaining unit of its family; it does not stop the hero from winning.
11. Death and coming back are done only by what rules 3 and 4 allow: a death can trigger an effect, and a tile can survive its first deadly hit. A dead tile never returns, except by rule 16.
12. No monster has the same ability in essence as another monster, in its own family or in any other family.
13. Refill: while a monster stands, the next refill is always of a kind it names (or the kinds it names). It ends when the monster dies. Nobody previews the refill and the hero never picks it. (owner)
14. All hits of a fight are simultaneous; no monster hits before the hero, and none after. (owner)
15. Taunt is allowed: a tile the hero must deal with before others. Its exact form is decided with the unit. (owner)
16. Coming back: a unit may bring a killed unit of its family back onto the tile the hero just left, and only that. No other return, no banishing a tile for some steps. (owner)
17. A tile may copy the ability of a touching tile. (owner)
18. A tile may have an age (the steps it has stood on the board) and a fuse (a number of steps, then it acts). (owner)
19. Not allowed: previewing or picking the refill, moving or pushing tiles, a ground or terrain layer (the board holds only tiles), stealing gold or items, tiles that close or open the hero's item slots, one tile carried by another, stopping the hero from stepping on a tile, filler tiles that do nothing. Exception: Shuffler moves tiles. (owner)
20. Only the hero's own kills (his blow, his tiles, his ability) count toward the boss. Time passes with every step and every hit of the hero; a hit that kills and moves him in is one. A unit may act each time time passes. (owner)
21. Empty tiles are rest ground tiles: a unit that puts units "on empty tiles" uses them. (owner)
22. A monster has no armor or defence; wherever the owner's list says a monster gains defence, it gains fists. (owner)

## Enemy families

Theme is one short line that helps build units; a phrase that builds nothing is not kept. Feeling is how the player feels playing against the family (owner); any group of the family's soup may still be used by a unit.

| Family | Theme | Feeling |
|---|---|---|
| Arcanists | Scholars who copy and repeat. | A trick you leave alive spreads: it is copied and repeated, so you race to kill the original before the echo builds, and every kill or new tile sets something off. |
| Menders | Healers who will not let their own fall. | Chip damage is wasted: wounds close and tough ones hold on, so you must commit to one tile and finish it, and the dead may come back. |
| Legion | Soldiers who are strong only in ranks. | You watch a crowd build and feel the clock: the more of them stand together, the worse each hit is, so you break the group up before it is whole. |
| Bastion | A wall that hurts to break. | Fighting head-on costs you: they hold armor and hits back, and some tile must be dealt with first, so you plan what to hit and what to leave. |
| Collision | Brawlers who use the edges of the grid. | The shape of the board is the enemy: where you step decides what hits you, so every step is chosen for where you land. |
| Thieves | Spies who copy and disrupt. | You cannot trust your tools: copies appear, things you rely on go quiet, and what looks harmless turns out to be a copy of something else. |
| Rotborn and Devourers | Those who live from the dead and feed their own to the furnace. This is the family of death and coming back. | Every kill has a price: death feeds the others and the dead return where you just stood, so you choose which kills you can afford and in what order. |
| Reedstalkers | Hunters who weaken before they strike. | A slow bleed: every step you take while they stand costs you something, so you are always in a hurry to clear them. |
| Frostborn | Huge, slow monsters that store up. | A few enormous problems you cannot ignore: each is costly to fight and the board starves your recovery, so you choose which one to pay for. |
| Growers | Walls that grow. | They are safe together and grow when left: you must split them apart or hit what stands alone, and you feel punished for waiting. |


Ascendants are out (owner). Reedstalkers have no units (owner). Units of the owner's list; names given by Claude; fists the owner did not give are set by the lab. Healing and armor tiles are small and big healing (food, heal) and small and big armor (cloak, armor). Each boss is a passive that works with any remaining unit of its family (rule 10).

| Family | Unit | What it does |
|---|---|---|
| Arcanists | Mirror | Has the abilities of all monsters touching it, and those a touching Mirror has. Fists: 2. |
| Arcanists | Mage | Every step or hit: hits you for 1. Fists: 1. |
| Arcanists | Imp | +1 fist each time you are hit. Fists: 1. |
| Bastion | Retort | Survives your blow: hits you back. Fists: 3. |
| Bastion | Rampart | Every step or hit: every monster +1 fist. Fists: 1. |
| Bastion | Guard | While you touch it, you must hit it first. Fists: 2. |
| Collision | Cornerer | Edges and corners only. Two across each other in a row or column: stepping into or out of the tile between them hits you for its fists. Fists: 2. |
| Collision | Crusher | Each time you step next to it: hits you for its fists. Fists: 3. |
| Collision | Shuffler | Every step or hit: swaps two touching tiles, the worst way for you. Fists: 1. |
| Frostborn | Frost Warden | Your ability is frozen. Fists: 2. |
| Frostborn | Chill | You hit for 1 less, but at least 1. Fists: 2. |
| Frostborn | Glacier | Every step or hit: gets 1 lost fist back. Fists: 3. |
| Growers | Sprout | Its death is not counted. Fists: 1. |
| Growers | Gardener | Every step or hit: a good tile becomes a Sprout. Fists: 1. |
| Growers | Root | Every step or hit: monsters joined to it +1 fist. Fists: 1. |
| Legion | Recruiter | New tiles are Legion units. Fists: 1. |
| Legion | Phalanx | +1 fist per monster in its row and column. Fists: 1. |
| Legion | Banner | Touching monsters +1 fist. Fists: 2. |
| Menders | Sticker | Every step or hit: the monster with fewest fists +1 fist. Fists: 1. |
| Menders | Leech | Every step or hit while it touches you: you lose 1 fist. Fists: 1. |
| Menders | Poisoner | Healing tiles are poison. Fists: 2. |
| Rotborn | Ghoul | Any death: +3 fists, up to 10. Fists: 2. |
| Rotborn | Bloat | After 3 steps or hits it bursts: 2 to every tile, you too. Fists: 2. |
| Rotborn | Maggot | Killed by a burst: comes back. Fists: 1. |
| Thieves | Saboteur | Your blast tiles hurt you too. Fists: 2. |
| Thieves | Hoarder | Only with gold on the board. Every step or hit, if it has less than 10 fists: +1 gold on a gold tile with less than 5, and then +2 fists. Fists: 1. |
| Thieves | Smuggler | No new healing or armor tiles. Fists: 2. |

Neutral units (owner); how they appear in levels is open.

| Unit | What it does |
|---|---|
| Swarm | +1 fist per other monster. Fists: 1. |
| Wrecker | Every step or hit: touching healing and armor tiles become rest ground. Fists: 2. |
| Stoneskin | Tiles do not hurt it. Fists: 3. |
| Spoiler | Healing and armor tiles give 1 less. Fists: 2. |
| Vulture | Another monster dies: +1 fist. Fists: 1. |
| Brood | Every step or hit: a unit with 1 fist on a rest ground tile. Fists: 1. |
| Herald | A unit appears: +1 fist. Fists: 1. |
| Thorn | You step next to it: hits you for 2. Fists: 2. |
| Brute | Every step or hit: +1 fist. Fists: 1. |
| Hexer | Your passive is off. Fists: 2. |
| Devourer | Every step or hit: eats the touching unit with most fists, gains its fists. Fists: 1. |
| Spite | Survives a hit: +2 fists. Fists: 3. |

## Items

The items in the game are the table ITEMS in `tools/lab/engine.js`; every hero's two abilities are items too.

Suggested, not decided:

| Item | Kind | What it does |
|---|---|---|
| Last stand | passive | damage tiles keep coming after the boss has come |
| Chain fuse | passive | kegs, lightning and dynamite also set off the damage tiles they hit |
| Gloves | passive | your damage tiles and bursts never hurt you |
| Antidote | passive | a poison tile gives 1 fist instead of taking 1 |
| Bare chest | passive | you hit for 1 more while you have no armor |
| Clean kill | passive | killing a monster that had exactly as many fists as you gives 1 armor |
| Big game | passive | killing a monster with 5 or more fists gives one more use of your ability |
| Breathing room | passive | 1 armor after a step that leaves no monster touching you |
| Corner stone | passive | hits on you are 1 smaller while you stand in a corner |
| Smith | passive | armor tiles give fists when your armor is full |
| Harvest | active | tap a good tile: you use every tile of that kind on the board |
| Hush | active | tap a monster: it loses its ability until it dies |
| Cut down | active | every monster drops back to the fists it came with |
| Frozen moment | active | step onto a touching tile without time passing |
| Bribe | active | tap a touching monster: pay its fists in gold collected this battle, and it becomes rest ground |
