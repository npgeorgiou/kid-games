# Enemies and items (dungeon-solo)

Monster families are chosen by the owner; built from each faction's idea and mechanisms in `kernel_factions.md` (Three Bases). Rules 1-14 in `design.md` hold: tiles never move, no marks, no summons, nobody knows the next tile, every effect changes one thing.

A hit takes the attacker's strength off the other's health, and off the hero's armor first; a hit that lands takes at least 1. Monsters have no armor.

## Rules for families

1. A family is written in this order: its idea (the theme), what it does (its mechanics), then each monster and how it works with the others and against the hero. (owner)
2. A family is a team of 3 different units, with the boss on top, in which every unit works with every other, whose abilities help each other, make the hero's life hard, or build a trap on the grid. (owner)
3. The hero rules 1-14 hold for tiles: tiles never move and nothing pushes them (only the hero moves, and Collision's swap is his tap), no marks, no summons except by rule 13, no remains, nobody sees or picks the next tile except by rule 13; a monster keeps its damage until it dies. (owner)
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
19. Not allowed: previewing or picking the refill, moving or pushing tiles, a ground or terrain layer (the board holds only tiles), stealing gold or items, tiles that close or open the hero's item slots. (owner)

## Enemy families

| Family | Idea | Mechanics | Boss abilities (two of its monsters) |
|---|---|---|---|
| Arcanists | Scholars of the Lantern College who write their army in ink. | Copy the trick of a touching monster, silence the hero's active item. | A passive that works with any remaining unit. |
| Menders | The Salt Sisters, healers who will not let their own fall. | Heal a touching monster, survive the first deadly hit, heal itself by the damage it deals. | A passive that works with any remaining unit. |
| Legion | A levy that is brave only in ranks. | Lines and clusters give strength and toughness; a lone one is weak. | Shield bearer, Rank captain |
| Bastion | A wall that hurts to break. | A lot of hearts, hits back when struck. | A passive that works with any remaining unit. |
| Ascendants | Champions raised in the sheltered back courts. | +1 strength each time it takes a hit and survives. | A passive that works with any remaining unit. |
| Collision | A wrecking crew that uses the walls of the grid. | Punishes the hero for the tile he stands on (edge, middle, corner); swaps tiles. | A passive that works with any remaining unit. |
| Thieves | The Night Market guild of spies and pickpockets. | Silence the hero's passive item. | A passive that works with any remaining unit. |
| Rotborn and Devourers | Fungus folk of the drowned forests, who live from the dead, and fire worshippers who feed their own to the furnace. This is the family of death and coming back. | A death feeds the other monsters; strength from wounds; a tile survives its first deadly hit. | A passive that works with any remaining unit. |
| Reedstalkers | Marsh hunters who weaken before they strike. | While alive: lowers the hero's fists, lowers the hero's armor. | A passive that works with any remaining unit. |
| Frostborn | Ice clans who store everything and march with giants. | Very strong monsters; while one stands, healing tiles heal 1 less. | A passive that works with any remaining unit. |
| Growers | Terrace farmers who raise living walls. | Hard to hurt beside neighbours. | A passive that works with any remaining unit. |

### Monsters and how they work together

Old draft, 5 monsters per family; kept as reference. The process makes each family as 3 units and the boss on top. (owner)

| Family | Monster | Ability | Against the hero and with the team |
|---|---|---|---|
| Arcanists | Lector | While it stands, the hero's active item does nothing. | Kill it first, or from afar. |
|  | Apprentice | Monsters next to it have +1 strength. | Makes the Lector and the Scribe hit harder. |
|  | Scribe | +1 strength when a neighbouring monster dies. | Killing its neighbours feeds it. |
|  | Warden | Takes 1 less damage once the hero has used its active this level. | Punishes the hero for using the active. |
|  | Reader | +1 strength for each other Arcanist monster on the grid, at most +2. | Strong while the team is whole. |
| Menders | Sister | Neighbouring monsters take 1 less damage from the hero. | Beside the Unyielding tile it makes a long fight. |
|  | Drinker | Its hit heals it by 1. | Gets harder the longer the hero stays. |
|  | Unyielding | Survives its first deadly hit with 1 health. | Only a free kill beats that. |
|  | Nurse | After each fight of the hero, a wounded monster next to it heals 1. | Undoes the hero's work on the Sisters' side. |
|  | Pilgrim | Pays 1 more gold when killed. | Tempts the hero toward the healers. |
| Legion | Spearman | +1 strength for each monster of its family beside it, up to 2. | Punishes a late attack on the cluster. Any of its family makes it dangerous. |
|  | Shield bearer | Takes 1 less damage while a monster of its family is beside it. | The cluster is hard to open. Screens the Spearman and the Drummer. |
|  | Rank captain | +1 strength while it and two monsters of its family fill a row or column. | Makes full lines a threat. Three in a line arm it. |
|  | Captain | +2 strength while all its neighbours are monsters. | Strong in the middle of a full grid. |
|  | Drummer | Monsters next to it have +1 strength. | Kill it first. |
| Bastion | Palisade | Strength 0, a lot of health. | A wall that costs steps and pays little. |
|  | Gatekeeper | While it stands, the hero cannot jump onto a tile that is not a neighbour. | Shuts the Thieves hero and jump items. |
|  | Barrel shell | The first hit on it does no damage. | Wastes the first strike. Buys time beside its family. |
|  | Stake | The hero loses 1 health when fighting it. | Every fight with it costs. Its hurt softens the hero for the Shield pusher. |
|  | Shield pusher | Strikes with its remaining health instead of its strength. | Hits hard while unhurt. The Barrel shell and Stake stall and soften the hero before the hero gets to it. |
| Ascendants | Pupil | +1 strength each time it survives a hit. | Hit it hard or not at all. |
|  | Mentor | When it dies, a neighbouring monster gains +1 strength. | Kill it where its neighbours are weak. |
|  | Elder | +1 strength while it is not on an edge. | The sheltered middle is its place. |
|  | Heir | Takes 1 less damage after a neighbouring monster dies. | Killing around it makes it harder. |
|  | Granary | Pays 1 more gold while it is not on an edge. | Tempts the hero into the middle. |
| Collision | Rammer | +1 strength while the hero stands on an edge or corner. | Edges are dangerous. The Pinner weakens the same hero there. |
|  | Pinner | The hero takes 1 extra damage while on an edge and in its row or column. | Pins the hero to the wall. Makes the Rammer and Battering pair hit harder. |
|  | Wedge | Takes 1 less damage while monsters of its family stand on two opposite sides of it. | The centre of a line is tough. Any two of its family in a line with it. |
|  | Wrecker | When it dies, each neighbouring monster takes 1 damage. | Kill it among weak tiles. |
|  | Battering pair | +1 strength while a monster of its family is straight behind it, seen from the hero beside it. | The side of approach matters. One of its family in line pushes it. |
| Thieves | Pickpocket | Its hit takes 1 gold from the hero. | Hurts a rich hero. |
|  | Burglar | +2 strength while it is on an edge. | Dangerous at the edges, gentle in the middle. |
|  | Smuggler | While it stands, gold tiles pay 1 less. | With the Pickpocket the purse stays empty. |
|  | Lock-picker | Its hit ignores the hero's guard. | The guard item is weak against it. |
|  | Sneak | +1 strength while no monster is next to it. | Strong when alone. |
| Rotborn and Devourers | Blight | While it stands, every kill pays 1 less gold. | Starves the hero over a long level. |
|  | Spore | When it dies, each neighbouring monster gains +1 strength. | Kill it where no monster is next to it. |
|  | Risen | Survives its first deadly hit with half its health and pays no gold for that death. | It must be killed twice. |
|  | Mourner | When it dies, the hero loses 1 health. | Kill it with health to spare. |
|  | Carrion | When a neighbouring monster dies, it heals 1. | Killing around it feeds it. |
| Reedstalkers | Netter | Its hit lowers the hero's strength for the next fight. | The next fight is harder. |
|  | Hook | Its hit makes the hero take 1 extra damage in the next fight. | With the Netter, much harder. |
|  | Skulker | Takes 1 less damage while a monster is next to it. | Hides behind the Netter and the Hook. |
|  | Bait | Pays 1 more gold and has strength 0. | A free kill that pulls the hero toward the hunters. |
|  | Stalker | +1 strength while the hero is not at full health. | Finishes a wounded hero. |
| Frostborn | Giant | Large strength and health. | A long fight. |
|  | Hoarder | Pays double gold when killed. | Tempts the hero into a hard fight. |
|  | Icecaller | While it stands, healing tiles heal nothing. | With Giants, health only goes down. |
|  | Glacier | Strength 0, a great deal of health. | A wall of ice. |
|  | Ice giant | +1 strength while at full health. | The first fight is the worst. |
|  | Cultist | +1 strength for each 2 health it is missing. | A wounded Cultist is more dangerous. |
|  | Kindled | Its strength doubles while it is damaged. | A half kill is very dangerous. Kin around it tempt the hero to hit many. |
|  | Ash-priest | +1 strength while a monster next to it is wounded. | Hit its neighbours last. |
|  | Ember | +1 strength while another Devourer monster is next to it. | Strong in a pair. |
|  | Rekindler | When it dies, the most wounded monster next to it heals fully. | Kill it before the wounded. |
| Growers | Sprout | Takes 1 less damage while a monster is next to it. | A cluster of Sprouts is a wall. |
|  | Terrace Guard | +1 strength while a monster is next to it. | Strong in company. |
|  | Monolith | Strength 0, a great deal of health. | Shelters the others; it takes many fights. |
|  | Hedge | Takes 1 less damage while it is on an edge. | Strongest at the walls. |
|  | Orchard | +1 strength while 2 or more monsters are next to it. | Strong in a crowd. |

Doubts: the Warden, Reader, Mourner, Bait, Ember and Rekindler are the weakest fits with their factions. The Gatekeeper only matters against the Thieves hero and jump items.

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

## Evidence from the card library

For each mechanic used above, the keywords that library cards with it also carry, and how many times more often than the game's average (made with `keyword_lift.py` in Three Bases). Keywords are source labels only and are never used in the game.

| Mechanic | Monsters | Keywords |
|---|---|---|
| Lifts its neighbours | Apprentice, Drummer | Support (lifts the ally beside it): Runeterra x67 |
| Stronger in company | Spearman, Shield bearer, Rank captain, Captain, Wedge, Battering pair, Reader, Ember, Sprout, Terrace Guard, Orchard | Support: Runeterra x67; Flanking, Crew: Gwent x14 |
| A death does something | Scribe, Mentor, Heir, Wrecker, Spore, Mourner, Carrion, Rekindler | Last Breath (acts on death): Runeterra x34; Deathwish: Gwent x28 |
| Healing | Drinker, Nurse | Regeneration (heals by itself): Runeterra x37 |
| Takes less damage | Sister, Skulker, Barrel shell | Forcefield (stops the first damage): Duelyst x35; Tough (takes 1 less): Runeterra x29 |
| Survives a deadly hit | Unyielding, Risen | Rebirth (comes back once): Duelyst x74; Deathless: Runeterra x108 |
| Strikes with health | Shield pusher | Formidable (strikes with a stat other than strength): Runeterra x226 |
| Cannot be harmed some ways | none | Divine: Faeria x53; Veil, Immunity: Gwent x25 |
| Takes gold | Pickpocket, Smuggler, Blight | Devotion: Gwent x11 (few cards) |
| Turns off an ability | Lector, Gatekeeper, Icecaller | Fast: Runeterra x5 (weak link) |
| Hits many tiles | none | Frenzy (also hits the units beside the target): Duelyst x14 |
| Kills outright | none | Touch of Death: Inscryption x33; Deathtouch: Faeria x28 |
| Hits from afar | none | Overwhelm (extra damage goes past the target): Runeterra x7 (weak link) |
| Moves | none | Flying (moves over things): Duelyst x15 |

No clear keyword: lowering the hero's stat (Netter, Hook, Pinner), taking less or being hard to kill (Palisade, Glacier, Hedge, Monolith, Wedge), gold gain (Hoarder, Bait, Pilgrim, Granary).
