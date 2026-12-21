# Enemies and items (dungeon-solo)

Monster families are chosen by the owner; built from each faction's idea and mechanisms in `kernel_factions.md` (Three Bases). Rules 1-14 in `design.md` hold: tiles never move, no marks, no summons, nobody knows the next tile, every effect changes one thing.

A hit takes the attacker's strength off the other's health, and off the hero's armor first; a hit that lands takes at least 1. Monsters have no armor.

## Rules for families

1. A family is written in this order: its idea (the theme), what it does (its mechanics), then each monster and how it works with the others and against the hero. (owner)
2. A family is 3 units that interact, with the boss on top; the interactions are mechanical and coded, and the lab finds the strongest ones. The abilities help each other, make the hero's life hard, or build a trap on the grid. (owner)
3. The hero rules 1-14 hold for tiles: tiles never move and nothing pushes them (only the hero moves, and Collision's swap is his tap), no marks, no summons except by rule 13 and the units of the owner's list that put units on the board, no remains, nobody sees or picks the next tile except by rule 13; a monster keeps its damage until it dies. (owner)
4. An ability can change: the tile's own stat or health, the hero's stat or health, or the hero's passive item or active item.
5. Every stat is 0-10. Bonuses stack with no limit other than the 10 max.
6. The hero's active item is used once per level, so an ability never counts it as a repeating trigger; at most it reads "the hero has used its active". (owner)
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
20. Only the hero's own kills (his blow, his tiles, his button) count toward the boss. Time passes with every step of the hero; a kill is not a step, the step happens after the kill. A unit may act each time time passes. (owner)
21. Empty tiles are rest ground tiles: a unit that puts units "on empty tiles" uses them. (owner)
22. A monster has no armor or defence; wherever the owner's list says a monster gains defence, it gains life. (owner)

## Enemy families

Theme is one short line that helps build units; a phrase that builds nothing is not kept. Feeling is how the player feels playing against the family (approved by the owner, 20 Dec); it is a start, and any group of the family's soup may still be used by a unit.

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


Ascendants are out (owner). Reedstalkers have no units (owner). Units of the owner's list; names given by Claude; strength and life the owner did not give are set by the lab. Healing and armor tiles are small and big healing (food, heal) and small and big armor (cloak, armor). Thorn's 2 is set for now; tests decide. Each boss is a passive that works with any remaining unit of its family (rule 10).

| Family | Unit | What it does |
|---|---|---|
| Arcanists | Mirror | Has the abilities of all monsters touching it. |
| Arcanists | Mage | Each time time passes, it hits the hero for 1 from anywhere. |
| Arcanists | Imp | Gains 1 fist each time the hero is hit. |
| Bastion | Retort | When the hero's blow leaves Retort alive, it hits him once more. |
| Bastion | Rampart | Each time time passes, every monster gains 1 life. |
| Bastion | Guard | A hero touching a Guard must hit a Guard first. |
| Collision | Cornerer | Appears only on corners. While two Cornerers make a line along an edge, each step of the hero into or out of the tile between them hits him for the fists of one of them. |
| Collision | Crusher | +3 fists and +3 life while it stands on the middle tile. |
| Collision | Shuffler | Each time time passes, it swaps two touching tiles (not the hero, not itself) in the way that is worst for the hero. |
| Frostborn | Frost Warden | While it stands, the hero's active item cannot be used. |
| Frostborn | Chill | While it stands, the hero has 1 fist less. |
| Frostborn | Glacier | Heals 1 life each time time passes. |
| Growers | Sprout | When it dies it leaves an apple, which gives the hero 1 heart; killed by the hero's blow, the apple appears on the tile he just left. |
| Growers | Gardener | Each time time passes, one tile that is good for the hero becomes a Sprout. |
| Growers | Root | Each time time passes, the monsters touching it, and all monsters joined to them, gain +1 fist and +1 life. |
| Legion | Recruiter | While it stands, every refilled tile is a Legion unit. |
| Legion | Phalanx | +1 fist and +1 life for each monster in its row and column. |
| Legion | Banner | Gives +1 life to the monsters touching it. |
| Menders | Sticker | Each time time passes, the monster with the least life gains 1 life. |
| Menders | Leech | Once each step while it touches the hero, he loses 1 heart. |
| Menders | Poisoner | While it stands, small and big healing tiles are poison. |
| Rotborn | Ghoul | 3 life. Gains 3 life each time a monster dies. |
| Rotborn | Bloat | After 3 steps it bursts: every tile, the hero included, is hit for 2, one after another, and it dies. |
| Rotborn | Maggot | 1 fist, 1 life. A Maggot killed by a burst comes back on its tile. |
| Thieves | Saboteur | While it stands, a tile that hurts monsters hurts the hero too, by its own damage. |
| Thieves | Hoarder | Appears only while a gold tile is on the board. Each time time passes while one is, it adds 1 gold to a gold tile and gains +1 fist and +1 life. |
| Thieves | Smuggler | While it stands, no refilled tile is a healing or armor tile. |

Neutral units (owner); how they appear in levels is open.

| Unit | What it does |
|---|---|
| Swarm | 0 fists, 1 life; +1 fist and +1 life for each other monster on the board. |
| Wrecker | Each time time passes, the healing and armor tiles touching it become rest ground. |
| Stoneskin | Takes no damage from tiles. |
| Spoiler | Small and big healing and armor tiles give 1 less. |
| Vulture | Gains 1 fist each time another monster dies. |
| Brood | Each time time passes, puts a unit of 1 fist and 1 life on a rest ground tile. |
| Herald | Gains +1 fist and +1 life each time a unit appears on the board. |
| Thorn | Hits the hero for 2 when he steps onto a tile touching it. |
| Brute | Gains +1 fist and +1 life each time time passes. |
| Hexer | While it stands, the hero's passive item does nothing. |
| Devourer | Each time time passes, it eats the touching unit with the most life and gains its life. |
| Spite | Gains 2 life each time it is hit and lives. |

## Items

Every item is passive (owner). Each changes which tile is the good one to step on. In the list (owner); amounts untested.

| Item | What it does | Tile it makes good | Test |
|---|---|---|---|
| Lone hunter | +1 fist against a monster touching no other monster | a monster standing alone | not tested |
| Wall breaker | +1 fist against a monster touching 2 or more | the middle of a group | not tested |
| Domino | when a monster dies, the monsters touching it lose 1 heart | a weak monster with neighbours | not tested |
| Trophy | killing a monster that was helping another pays 2 gold | the helper | not tested |
| Long fuse | the powder keg also hurts monsters touching the ones it hit | a keg next to a group | not tested |
| Copper ring | each monster lightning hits pays 1 gold | lightning next to joined monsters | not tested |
| Scrap collector | each kill by keg, fire or lightning gives 1 armor | a blast tile next to weak monsters | not tested |
| Doctor's bag | a potion at full hearts gives armor instead | a potion at full hearts | not tested |
| Spikes | while the hero has armor, a monster that survives his hit loses 1 more heart | a monster too strong for one hit | not tested |
| Second breath | once per level, a deadly hit leaves 1 heart | the risky fight | not tested |
